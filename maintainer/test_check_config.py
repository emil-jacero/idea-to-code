"""Tests for skills/setup/check_config.py, run as a command on fixture repos.

Each fixture under maintainer/fixtures/check_config/ is the root of a repo that
holds one i2c.yaml. The expected values come from the change
project-config-and-setup: its spec of the project config and its design. The change
config-form gave the file its new form: `version`, the block `global` and one kind block. Its
expected values come from its delta spec of the project config and its design.

The fixtures `before_the_version` and `before_the_version_example` hold the old form on
purpose: `before_the_version_example` is a copy of examples/i2c.yaml from before config-form.
The fixtures `compaction_hooks_on` and `compaction_hooks_off` keep the old form for the tests
of hooks/compaction.py.

The tests of a linked worktree build their repos with git in a temporary folder: a
primary checkout, a linked worktree of it in another folder (`git worktree add`), and
the workspace file in the folder that holds the primary checkout. Slice S2 of config-form
gave the workspace file its new form: `version`, the block `global` and the block `workspace`
with no key.

The tests of slice S2 that need a version above the current one run a copy of the check
script. The copy changes only the line `CURRENT_VERSION = <n>` (and, for a file that no longer
works, the line `OLDEST_WORKING_VERSION = <n>`) at the top level of the script.

The tests of fix slice S12 build a git submodule (`git submodule add`) and a repo made with
`git init --separate-git-dir` the same way. They run the lines of Find the run folder in
skills/grilling/RUN.md in those repos for `M`, the root of the checkout, whose folder above is
the folder that the owner gate reads, and run the check script with `--root` at that root.

The change build-stages-and-tests raised the current version to 5 (its delta spec
config-migration: The fifth step changes only the line of the version) and gave the block `repo`
the optional keys `commands.test_scope`, `property_tool`, `test_strategy` and `program_design`
(its delta spec project-config, and the block "The config check" of the interface sheet in its
design). The fixtures test_scope_*, property_tool_*, test_strategy_outside and program_design_*
are repo files with one of those keys each; version_5_new_keys holds all four.

The change tracking-item raised the current version to 6 (its delta spec config-migration: The
step to version 6) and gave the block `workspace` the optional key `tracker`, with `kind` and
`place` as `repo.tracker` holds them (its delta spec project-config: The block workspace names
the OpenSpec store and the tracker, and the block "The check script" of the interface sheet in
its design). The fixtures workspace_tracker, workspace_tracker_files and
workspace_tracker_no_place are workspace files, each with its folder as the root of the check.

The change verify-passes-and-findings raised the current version to 7 (its delta spec
config-migration: The step to version 7) and gave the block `repo` four optional keys of verify:
`commands.coverage`, `commands.planted_bugs` and `commands.doc_examples`, each a command as text
that is not empty, and `verify.full_pass_at`, a whole number of 1 or more (its delta spec
project-config: The keys of verify, and the block "The config check and the migration" of the
interface sheet in its design). The fixtures verify_commands, verify_full_pass_at_zero and
verify_coverage_list are repo files with the values of the scenarios.

The change context-reconcile raised the current version to 8 (its delta spec config-migration:
The capture step changes only the line of the version) and gave the block `global` the optional
key `capture.proposals`. A test that reads a fixture as a file of the current version, one that
passes with no line of news, reads that version from `CURRENT_VERSION` of the check script; the
fixtures it reads so hold `version: 8`: valid, version_5_new_keys, program_design_libraries_off,
workspace_store, workspace_no_store, workspace_tracker, test_scope_python,
property_tool_and_document and verify_commands. The other fixtures of the new form hold version 7
or below, a version that still works.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_CONFIG = REPO_ROOT / "skills" / "setup" / "check_config.py"
FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "check_config"


def run_check(root, env=None, script=CHECK_CONFIG):
    """Run the check script (or a copy of it) on a repo root; return the exit code and all
    output."""
    result = subprocess.run(
        [sys.executable, str(script), "--root", str(root)],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        env=env,
    )
    return result.returncode, result.stdout + result.stderr


def git_env():
    """The environment of a git call on a scratch repo.

    No `GIT_*` variable of the caller reaches it (a hook sets `GIT_DIR`), and no config
    file of the user or of the machine (a signing rule would stop the commit).
    """
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update({
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "test",
        "GIT_AUTHOR_EMAIL": "test@localhost",
        "GIT_COMMITTER_NAME": "test",
        "GIT_COMMITTER_EMAIL": "test@localhost",
    })
    return env


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, env=git_env(), check=True,
                   capture_output=True, text=True)


# The name of the folder that holds the primary checkout. A finding on the file of the
# workspace names this folder in its path.
WORKSPACE_FOLDER = "the-workspace"
WORKSPACE_FILE = str(Path(WORKSPACE_FOLDER) / "i2c.yaml")

# The workspace files of the folder that holds the primary checkout, in the new form.
# Scenario Another key in the block: a `workspace` block holds a `gates` key.
WORKSPACE_WITH_GATES = "version: 7\nglobal:\n  plannotator: on\nworkspace:\n  gates:\n    plan: off\n"
# Plannotator is `on` or `off`: this value is neither (scenario Plannotator is no tool name).
WORKSPACE_WITH_MISSPELT_TOOL = "version: 7\nglobal:\n  plannotator: none\nworkspace: {}\n"
# Scenario The workspace wins: a workspace file that is well formed.
WORKSPACE_WELL_FORMED = "version: 7\nglobal:\n  plannotator: off\nworkspace: {}\n"


def assert_one_line_names(test, output, key, value, file):
    """One line of the output names `key`, and that line names `value` and the file `file`.

    The line of a key that the workspace file states (requirement The check script checks the
    workspace file: one line for each such key, with the key, its value and the file)."""
    lines = [line for line in output.splitlines() if names(line, key)]
    test.assertEqual(len(lines), 1, "not one line names %s:\n%s" % (key, output))
    test.assertTrue(names(lines[0], value), "the line of %s does not name %s:\n%s"
                    % (key, value, output))
    test.assertIn(str(file), lines[0], "the line of %s does not name %s:\n%s"
                  % (key, file, output))


def make_checkouts(tmp, workspace_text):
    """Build a primary checkout and a linked worktree of it; return their two roots.

    <tmp>/the-workspace/i2c.yaml    the file of the workspace, when `workspace_text` is given
    <tmp>/the-workspace/repo/       the primary checkout, with the i2c.yaml of fixture `valid`
    <tmp>/elsewhere/repo-linked/    a linked worktree of it: its folder above holds no i2c.yaml
    """
    workspace = Path(tmp) / WORKSPACE_FOLDER
    primary = workspace / "repo"
    primary.mkdir(parents=True)
    if workspace_text is not None:
        (workspace / "i2c.yaml").write_text(workspace_text, encoding="utf-8")
    shutil.copy(FIXTURES / "valid" / "i2c.yaml", primary / "i2c.yaml")
    git(primary, "init", "-q")
    git(primary, "add", "i2c.yaml")
    git(primary, "commit", "-q", "-m", "add the config file")
    linked = Path(tmp) / "elsewhere" / "repo-linked"
    linked.parent.mkdir()
    git(primary, "worktree", "add", "-q", "--detach", str(linked))
    return primary, linked


def run_keys(cwd):
    """Run the check script with `--keys` in `cwd`; return the exit code and all output."""
    result = subprocess.run(
        [sys.executable, str(CHECK_CONFIG), "--keys"],
        capture_output=True,
        text=True,
        cwd=cwd,
    )
    return result.returncode, result.stdout + result.stderr


def key_of(line):
    """The key that a line of `--keys` names: its first word, with no colon after it."""
    return line.split()[0].rstrip(":")


def names(line, word):
    """True when the line names `word` as a whole word or a whole dotted key."""
    return re.search(r"(?<![\w.])%s(?!\w)" % re.escape(word), line) is not None


def news_lines(output):
    return [line for line in output.splitlines() if line.startswith("news:")]


class CheckConfigTestCase(unittest.TestCase):
    def assert_passes(self, fixture):
        code, output = run_check(FIXTURES / fixture)
        self.assertEqual(code, 0, output)
        return output

    def assert_fails_on(self, fixture, key, *words):
        """Exit 1 on a fixture whose one fault is `key`.

        Every line of the output names the key: the rest of the file is well formed, so
        no finding names another key. One line names each of `words` too, such as the
        values that the key accepts. The path of the file is taken out of each line
        before the words are looked for. Return the lines.
        """
        path = FIXTURES / fixture / "i2c.yaml"
        code, output = run_check(path.parent)
        self.assertEqual(code, 1, output)
        self.assertIn("i2c.yaml", output)
        lines = [line.replace(str(path), "i2c.yaml") for line in output.splitlines()
                 if line.strip()]
        self.assertTrue(lines, output)
        for line in lines:
            self.assertTrue(names(line, key), "a line does not name %s:\n%s" % (key, output))
        if words:
            self.assertTrue(any(all(names(line, word) for word in words) for line in lines),
                            "no line names %s:\n%s" % (", ".join(words), output))
        return lines


# Change config-form, slice S1: the check script reads the new form.


class TestAFileHoldsAVersionGlobalAndOneKindBlock(CheckConfigTestCase):
    """Requirement A config file holds a version, the block global and one kind block."""

    def test_a_repo_file_passes(self):
        # Scenario A repo file: `version`, `global` and `repo`, each with its required keys.
        self.assert_passes("valid")

    def test_the_layout_of_the_design_passes(self):
        # Scenario A repo file, with each key of the layout in design.md ("Each key stands
        # with its subject").
        self.assert_passes("full_layout")

    def test_both_kinds_in_one_file_fail_and_name_workspace(self):
        # Scenario Both kinds in one file.
        self.assert_fails_on("both_kinds", "workspace")

    def test_neither_kind_fails_and_names_both_blocks(self):
        # Scenario Neither kind: the finding names `repo` and `workspace` as the blocks that
        # the script accepts.
        self.assert_fails_on("neither_kind", "repo", "workspace")

    def test_a_block_that_the_file_does_not_know_fails_and_is_named(self):
        # Scenario: A block that the file does not know
        # Fails when: a top-level block `parts` in a file of version 7 passes or goes unnamed
        # The fixture holds `version: 7`, a version that still works, and a top-level `parts`.
        self.assert_fails_on("unknown_block_parts", "parts")


class TestTheSwitchesOfARepoFile(CheckConfigTestCase):
    """Requirement The switches of a repo file."""

    def test_a_missing_switch_fails_and_is_named(self):
        # Scenario A switch is missing: no `repo.side_steps`.
        self.assert_fails_on("switch_missing", "repo.side_steps")

    def test_the_switch_of_plannotator_missing_fails_and_is_named(self):
        # Scenario The switch of Plannotator is missing: every other required key is there.
        self.assert_fails_on("plannotator_missing", "global.plannotator")

    def test_a_gate_that_is_no_switch_fails_and_names_on_and_off(self):
        # Scenario A wrong kind of value (requirement A check script checks the config file):
        # `repo.gates.plan: maybe`. The finding names the key and the values that it accepts.
        self.assert_fails_on("wrong_kind_gate", "repo.gates.plan", "on", "off")

    def test_yaml_true_and_false_pass_for_a_gate(self):
        # Design of project-config-and-setup: the script also accepts true and false for on
        # and off.
        self.assert_passes("gate_true_false")


class TestTheKeysOfTheGlobalBlock(CheckConfigTestCase):
    """Requirement The keys of the global block."""

    def test_no_autonomy_in_the_file_passes(self):
        # Scenario No autonomy in the file.
        text = (FIXTURES / "valid" / "i2c.yaml").read_text(encoding="utf-8")
        self.assertNotIn("autonomy", text)
        self.assert_passes("valid")

    def test_the_project_sets_a_default_autonomy(self):
        # Scenario The project sets a default autonomy: `global.autonomy: run`.
        self.assert_passes("global_autonomy_run")

    def test_a_value_that_is_no_autonomy_fails_and_names_the_three(self):
        # Scenario A value that is no autonomy: `global.autonomy: gate`.
        self.assert_fails_on("global_autonomy_gate", "global.autonomy", "step", "run", "chief")

    def test_one_model_and_no_autonomy_passes(self):
        # Scenario One model and no autonomy: only `global.models.large`.
        self.assert_passes("global_model_large")

    def test_an_unknown_size_fails_and_is_named(self):
        # Scenario An unknown size: `global.models.huge`.
        self.assert_fails_on("global_model_huge", "global.models.huge")

    def test_another_key_of_the_global_block_fails_and_is_named(self):
        # Requirement text: the check script fails and names any other key of `global`.
        self.assert_fails_on("global_other_key", "global.speed")


class TestThePlacesOfARepo(CheckConfigTestCase):
    """Requirement The places of a repo."""

    def test_the_four_places_pass(self):
        # A glossary, an ADR folder, a store and a tracker of the kind issues, as in the
        # layout of design.md.
        self.assert_passes("places")

    def test_a_path_outside_the_repo_fails_and_is_named(self):
        # Scenario A path outside the repo: `repo.glossary: "../GLOSSARY.md"`.
        self.assert_fails_on("glossary_outside", "repo.glossary")

    def test_a_tracker_of_another_kind_fails_and_names_issues(self):
        # Scenario A tracker of another kind: `repo.tracker.kind: files`.
        self.assert_fails_on("tracker_files", "repo.tracker.kind", "issues")

    def test_a_tracker_with_no_place_fails_and_is_named(self):
        # Scenario A tracker with no place.
        self.assert_fails_on("tracker_no_place", "repo.tracker.place")


class TestTheConfigFileHoldsAVersion(CheckConfigTestCase):
    """Requirement The config file holds a version, and two scenarios of The check script
    acts on the version."""

    def test_the_first_version_passes(self):
        # Scenario The first version: `version: 1` and each required key. The fixture `valid`
        # holds the current version, so the test writes it at version 1.
        text = repo_text_of_version(1)
        self.assertEqual(text.splitlines()[0], "version: 1")
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, None, text)
            code, output = run_check(root)
        self.assertEqual(code, 0, output)

    def test_a_version_that_is_no_whole_number_fails(self):
        # Scenario A version that is no whole number: `version: v1alpha1`. The finding names
        # the key and that it accepts a whole number of 1 or more.
        self.assert_fails_on("version_not_whole", "version", "whole number", "1 or more")

    def test_a_current_file_passes_with_no_news(self):
        # Scenario: A current file
        # Fails when: a file of the current version is refused as ahead, or still gets a line
        # of news, as if the version before were current
        # The fixture `valid` holds the current version of the check script, 8 since the change
        # context-reconcile. The design's table: exit 0, and no line that starts with `news:`.
        output = self.assert_passes("valid")
        self.assertEqual((FIXTURES / "valid" / "i2c.yaml").read_text(encoding="utf-8")
                         .splitlines()[0], "version: %d" % current_version_of_script())
        self.assertEqual(news_lines(output), [], output)

    def assert_one_finding_that_names_setup(self, fixture):
        code, output = run_check(FIXTURES / fixture)
        self.assertEqual(code, 1, output)
        lines = [line for line in output.splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, "not one finding:\n%s" % output)
        self.assertIn("/idea-to-code:setup", lines[0])
        self.assertIn("i2c.yaml", lines[0])

    def test_a_file_from_before_the_version_gives_one_finding_that_names_setup(self):
        # Scenario A file from before the version: the blocks `parts` and `gates`, no version.
        self.assert_one_finding_that_names_setup("before_the_version")

    def test_the_old_example_file_gives_one_finding_that_names_setup(self):
        # Done when line of slice S1: on the example file of the old form, which holds every
        # block of the old form, the script exits 1 with one finding that names setup. It
        # checks no key of the old form.
        self.assert_one_finding_that_names_setup("before_the_version_example")


class TestTheRulesBlock(CheckConfigTestCase):
    """Requirements The form of a rule in the file and A check script checks the config file,
    and the scenario Text rules stay in the repo guide (the part on the check script)."""

    def test_rules_text_is_refused(self):
        # Scenario Text rules stay in the repo guide: the script fails on `repo.rules.text`.
        self.assert_fails_on("rules_text", "repo.rules.text")

    def test_an_added_rule_passes(self):
        # Scenario An added rule: `repo.rules.pull_request.added` holds one rule.
        self.assert_passes("added_rule")

    def test_a_section_of_the_projects_own_passes(self):
        # Scenario A section of the project's own: a section under `repo.rules.own`.
        self.assert_passes("own_section")

    def test_a_key_with_a_typing_error_fails_and_is_named(self):
        # Scenario A key with a typing error: `repo.rules.pull_request.wordcap`.
        self.assert_fails_on("key_typo", "repo.rules.pull_request.wordcap")

    def test_word_cap_that_is_no_number_fails(self):
        # Scenario A wrong kind of value (design of project-config-and-setup: word_cap is a
        # number).
        self.assert_fails_on("wrong_kind_word_cap", "repo.rules.pull_request.word_cap")

    def test_no_word_cap_in_the_file_passes(self):
        # Scenario No word cap in the file (slice S8 owns the skill part): a
        # `repo.rules.pull_request` with no `word_cap` is well formed.
        self.assert_passes("no_word_cap")


class TestPlannotatorIsOneSwitch(CheckConfigTestCase):
    """Requirement Plannotator is one switch."""

    def test_plannotator_that_is_no_switch_fails_and_names_on_and_off(self):
        # Scenario Plannotator is no tool name: `global.plannotator: none`.
        self.assert_fails_on("plannotator_none", "global.plannotator", "on", "off")


class TestCompactionHooksSwitch(CheckConfigTestCase):
    """Requirement The switch of the compaction hooks is optional: `global.compaction_hooks`,
    `on` or `off`, not required, and an absent key means `on`.

    The fixtures `compaction_hooks_on` and `compaction_hooks_off` hold the old form: the
    tests of hooks/compaction.py read them, and slice S5 moves the hook to the new form.
    """

    KEY = "global.compaction_hooks"

    def test_the_switch_absent_passes(self):
        # Scenario The switch of the compaction hooks is absent.
        text = (FIXTURES / "valid" / "i2c.yaml").read_text(encoding="utf-8")
        self.assertNotIn("compaction_hooks", text)
        self.assert_passes("valid")

    def test_the_switch_stated_off_passes(self):
        # Scenario The switch of the compaction hooks is stated: `global.compaction_hooks: off`.
        output = self.assert_passes("compaction_hooks_stated_off")
        self.assertNotIn(self.KEY, output)

    def test_the_switch_stated_on_passes(self):
        output = self.assert_passes("compaction_hooks_stated_on")
        self.assertNotIn(self.KEY, output)

    def test_the_switch_with_another_value_fails_and_names_the_key(self):
        # Scenario The switch of the compaction hooks holds another value: `sometimes`.
        # The finding names the key and what it accepts, `on` or `off`; the key is known.
        lines = self.assert_fails_on("compaction_hooks_sometimes", self.KEY, "on", "off")
        self.assertFalse(any("not a known key" in line for line in lines), lines)

    def test_a_missing_side_steps_still_fails_with_the_switch_stated(self):
        # Scenario A switch is missing, with `global.compaction_hooks: on` stated.
        self.assert_fails_on("compaction_hooks_side_steps_missing", "repo.side_steps")

    def test_a_missing_plannotator_still_fails_with_the_switch_stated(self):
        # Scenario The switch of Plannotator is missing, with `global.compaction_hooks: on`.
        self.assert_fails_on("compaction_hooks_plannotator_missing", "global.plannotator")

    def test_the_example_file_states_the_switch_on_and_passes(self):
        # examples/i2c.yaml shows every key with its default, so its `global` block holds
        # `compaction_hooks: on`, and the script passes on it.
        example = REPO_ROOT / "examples" / "i2c.yaml"
        block = re.search(r"(?ms)^global:\n(.*?)^\S", example.read_text(encoding="utf-8"))
        self.assertIsNotNone(block, "no global block in %s" % example)
        self.assertRegex(block.group(1), r"(?m)^  compaction_hooks: on\s*(#.*)?$")
        code, output = run_check(example.parent)
        self.assertEqual(code, 0, output)


class TestOneConfigFileAtTheRoot(CheckConfigTestCase):
    """Requirement One config file at the root of a repo, and the Done when line of S1."""

    EXAMPLE = REPO_ROOT / "examples" / "i2c.yaml"

    def test_the_example_file_passes_in_the_new_form(self):
        # Scenario: none of its own; requirement The version stands in four places that agree
        # Fails when: the example file that setup reads its defaults from keeps a version below
        # the current version of the check script
        # Done when line of slice S1 of config-form: the check script passes on
        # examples/i2c.yaml in the new form. Each new version (8 since the change
        # context-reconcile) puts its line `version: <n>` on its first line.
        self.assertTrue(self.EXAMPLE.is_file(), "examples/i2c.yaml is missing")
        text = self.EXAMPLE.read_text(encoding="utf-8")
        self.assertEqual(text.splitlines()[0], "version: %d" % current_version_of_script())
        code, output = run_check(self.EXAMPLE.parent)
        self.assertEqual(code, 0, output)

    def test_a_fresh_clone_needs_only_its_config_file(self):
        # Scenario A fresh clone: a folder that holds only a copy of examples/i2c.yaml, with no
        # i2c.yaml above it, passes. The file holds the version, the switches, the gates, the
        # commands and the six rules sections.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "clone"
            root.mkdir()
            shutil.copy(self.EXAMPLE, root / "i2c.yaml")
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        data = yaml.safe_load(self.EXAMPLE.read_text(encoding="utf-8"))
        self.assertIsInstance(data.get("version"), int)
        self.assertIn("plannotator", data["global"])
        repo = data["repo"]
        for key in ("specs", "side_steps", "commands"):
            self.assertIn(key, repo)
        self.assertEqual(sorted(repo["gates"]), ["plan", "result"])
        for section in ("commit", "release", "pull_request", "merge", "decision_records",
                        "written_standards"):
            with self.subTest(section=section):
                self.assertIn(section, repo["rules"])


# The keys of the layout in design.md, each with no key under it.
LAYOUT_KEYS = [
    "version",
    "global.plannotator", "global.compaction_hooks", "global.autonomy",
    "global.models.small", "global.models.medium", "global.models.large",
    "repo.specs", "repo.glossary", "repo.adr_folder", "repo.openspec_store",
    "repo.tracker.kind", "repo.tracker.place",
    "repo.side_steps", "repo.gates.plan", "repo.gates.result",
    "repo.commands.check", "repo.commands.test", "repo.commands.test_files",
    "repo.commands.slice_check", "repo.commands.test_check",
    "repo.rules.commit.subject", "repo.rules.release.releases",
    "repo.rules.pull_request.word_cap", "repo.rules.merge",
    "repo.rules.decision_records.decision_home", "repo.rules.written_standards",
    "repo.rules.own",
]
# The switches that a repo file must state, under `repo` (design, The keys that a file must state).
REQUIRED_REPO_SWITCHES = ["repo.specs", "repo.side_steps", "repo.gates.plan", "repo.gates.result"]
# Keys that no file must state.
OPTIONAL_KEYS = ["global.autonomy", "global.compaction_hooks", "repo.glossary",
                 "repo.openspec_store", "repo.commands.test"]

# The four switches of the topics of Program design (delta spec project-config of the change
# build-stages-and-tests: Each topic of Program design has a switch).
PROGRAM_DESIGN_SWITCHES = ["repo.program_design.interfaces", "repo.program_design.libraries",
                           "repo.program_design.errors", "repo.program_design.layout_and_names"]
# The keys that version 5 adds, each with a pattern of the kind that its line of `--keys` names
# (the block "The config check" of the interface sheet: a list of text, `path` or `folder`,
# text, a path, and a switch).
NEW_KEYS_OF_VERSION_5 = {
    "repo.commands.test_scope.command": r"\blist\b",
    "repo.commands.test_scope.each": r"\bpath\b.*\bfolder\b|\bfolder\b.*\bpath\b",
    "repo.property_tool": r"\btext\b",
    "repo.test_strategy": r"\bpath\b",
}
NEW_KEYS_OF_VERSION_5.update({key: r"\bswitch\b" for key in PROGRAM_DESIGN_SWITCHES})
# A line of `--keys` that says that its key is not required: the word `optional` of the lines of
# today, or the words `not required` of the interface sheet.
NOT_REQUIRED = r"\boptional\b|\bnot required\b"
# The four keys of verify that version 7 adds, each with a pattern of the kind that its line of
# `--keys` names (delta spec project-config of the change verify-passes-and-findings: The keys of
# verify; the block "The config check and the migration" of the interface sheet in its design:
# three commands, each text, and a whole number of 1 or more).
KEYS_OF_VERIFY = {
    "repo.commands.coverage": r"\btext\b",
    "repo.commands.planted_bugs": r"\btext\b",
    "repo.commands.doc_examples": r"\btext\b",
    "repo.verify.full_pass_at": r"\bwhole number\b.*\b1 or more\b",
}


class TestTheCheckScriptListsItsKeys(unittest.TestCase):
    """Requirement The check script lists the keys that it accepts."""

    def keys_output(self, cwd):
        code, output = run_keys(cwd)
        self.assertEqual(code, 0, output)
        return [line for line in output.splitlines() if line.strip()]

    def line_of(self, lines, key):
        found = [line for line in lines if key_of(line) == key]
        self.assertEqual(len(found), 1, "not one line for %s:\n%s" % (key, "\n".join(lines)))
        return found[0]

    def test_the_list_on_request(self):
        # Scenario The list on request: exit 0, and a line for `repo.gates.plan` that names a
        # switch and says required.
        with tempfile.TemporaryDirectory() as tmp:
            line = self.line_of(self.keys_output(tmp), "repo.gates.plan")
        self.assertRegex(line, r"\bswitch\b")
        self.assertRegex(line, r"\brequired\b")

    def test_each_key_of_the_layout_has_a_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            lines = self.keys_output(tmp)
        listed = [key_of(line) for line in lines]
        missing = [key for key in LAYOUT_KEYS if key not in listed]
        self.assertEqual(missing, [], "\n".join(lines))

    def test_required_and_optional_keys_say_so(self):
        with tempfile.TemporaryDirectory() as tmp:
            lines = self.keys_output(tmp)
        for key in REQUIRED_REPO_SWITCHES:
            with self.subTest(key=key):
                self.assertRegex(self.line_of(lines, key), r"\brequired\b")
        for key in OPTIONAL_KEYS:
            with self.subTest(key=key):
                self.assertRegex(self.line_of(lines, key), r"\boptional\b")

    def test_the_list_names_the_store_of_a_workspace_as_optional_text(self):
        # Requirement (project-config) The block workspace names the OpenSpec store: one
        # optional key, `openspec_store`, as text. Task 1.2: the script lists it in `--keys`.
        with tempfile.TemporaryDirectory() as tmp:
            lines = self.keys_output(tmp)
        line = self.line_of(lines, "workspace.openspec_store")
        self.assertRegex(line, r"\btext\b")
        self.assertRegex(line, r"\boptional\b")
        # The block holds a key now: no line says that it holds none.
        self.assertFalse([found for found in lines if re.search(r"\bholds no key\b", found)],
                         "\n".join(lines))

    def test_the_list_names_the_tracker_of_a_workspace_as_the_tracker_of_a_repo(self):
        # Scenario: none of its own; requirement The block workspace names the OpenSpec store
        # and the tracker, and the block "The check script" of the interface sheet
        # Fails when: `--keys` has no line for `workspace.tracker.kind` or
        # `workspace.tracker.place`, the kind accepts another value than `issues`, or the place
        # is not text
        # The change tracking-item: `tracker` holds `kind` and `place` as `repo.tracker` does,
        # and `--keys` lists the two keys as it lists `repo.tracker.kind` and
        # `repo.tracker.place`.
        with tempfile.TemporaryDirectory() as tmp:
            lines = self.keys_output(tmp)
        kind = self.line_of(lines, "workspace.tracker.kind")
        self.assertTrue(names(kind, "issues"), kind)
        self.assertFalse(names(kind, "files"), kind)
        self.assertRegex(self.line_of(lines, "workspace.tracker.place"), r"\btext\b")

    def test_the_list_holds_each_switch_of_program_design_as_a_switch_not_required(self):
        # Scenario: The keys are listed
        # Fails when: a switch of a topic of Program design is missing from `--keys`, is not a
        # switch there, or is listed as required
        with tempfile.TemporaryDirectory() as tmp:
            lines = self.keys_output(tmp)
        for key in PROGRAM_DESIGN_SWITCHES:
            with self.subTest(key=key):
                line = self.line_of(lines, key)
                self.assertRegex(line, r"\bswitch\b")
                self.assertRegex(line, NOT_REQUIRED)

    def test_the_list_holds_each_new_key_of_version_5_with_its_kind_not_required(self):
        # Scenario: The keys are listed
        # Fails when: a key of the test list, the property tool or the document is missing
        # from `--keys`, names another kind, or is listed as required
        # The interface sheet: `--keys` lists each new key with its kind and `not required`.
        with tempfile.TemporaryDirectory() as tmp:
            lines = self.keys_output(tmp)
        for key, kind in NEW_KEYS_OF_VERSION_5.items():
            with self.subTest(key=key):
                line = self.line_of(lines, key)
                self.assertRegex(line, kind)
                self.assertRegex(line, NOT_REQUIRED)

    def test_the_list_holds_each_key_of_verify_with_its_kind_and_optional(self):
        # Scenario: The keys of verify are listed
        # Fails when: `--keys` has no line, or more than one, for one of the four keys of
        # verify, a command is not listed as text, `repo.verify.full_pass_at` is not listed as a
        # whole number of 1 or more, or the line of one of the four lacks the word `optional`
        # or says `not required`
        # The scenario and the interface sheet say `optional`, not the `not required` of
        # NOT_REQUIRED, which holds for the keys of earlier versions only.
        with tempfile.TemporaryDirectory() as tmp:
            lines = self.keys_output(tmp)
        for key, kind in KEYS_OF_VERIFY.items():
            with self.subTest(key=key):
                line = self.line_of(lines, key)
                self.assertRegex(line, kind)
                self.assertRegex(line, r"\boptional\b")
                self.assertNotRegex(line, r"\bnot required\b")

    def test_the_list_reads_no_config_file(self):
        # Requirement text: with `--keys` the script reads no config file. In a folder with no
        # i2c.yaml, and in one whose i2c.yaml is no valid YAML, it still lists the keys.
        for name, text in (("no file", None), ("a broken file", "version: [\n")):
            with self.subTest(folder=name), tempfile.TemporaryDirectory() as tmp:
                if text is not None:
                    (Path(tmp) / "i2c.yaml").write_text(text, encoding="utf-8")
                self.line_of(self.keys_output(tmp), "repo.gates.plan")


class TestNoFile(CheckConfigTestCase):
    def test_root_without_file_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            code, output = run_check(root)
        self.assertEqual(code, 2, output)


# Change config-form, slice S2: the check script reads the workspace file and acts on the
# version. Each test builds a temporary folder that holds a workspace file and a repo below
# it, and runs the check script with the root of that repo.


def make_workspace(tmp, above_text, below_text):
    """Build a folder with a file above and a repo below it; return the repo and the file above.

    <tmp>/the-workspace/i2c.yaml         the file above, when `above_text` is given
    <tmp>/the-workspace/repo/i2c.yaml    the repo file, `below_text`
    The repo is no git checkout, so the script counts it as the main checkout itself.
    """
    workspace = Path(tmp).resolve() / WORKSPACE_FOLDER
    repo = workspace / "repo"
    repo.mkdir(parents=True)
    if above_text is not None:
        (workspace / "i2c.yaml").write_text(above_text, encoding="utf-8")
    (repo / "i2c.yaml").write_text(below_text, encoding="utf-8")
    return repo, workspace / "i2c.yaml"


def chief_reports(output):
    """The lines that report that `chief` acts as `run` (requirement Chief with Plannotator off
    is reported)."""
    return [line for line in output.splitlines() if re.search(r"\bacts as\b", line)]


class TestWorkspaceBlock(CheckConfigTestCase):
    def test_another_key_in_the_block_one_folder_above_fails(self):
        # Scenario: Another key in the block
        # Fails when: `workspace.gates` in a workspace file of version 7 one folder above the
        # root goes unnamed, or its finding does not name that file
        # The file in the folder above the root (fixture workspace_above_other_key, at version
        # 7): the script fails and names the key in a line that names the workspace file.
        root = FIXTURES / "workspace_above_other_key" / "repo"
        above = (FIXTURES / "workspace_above_other_key" / "i2c.yaml").resolve()
        code, output = run_check(root)
        self.assertEqual(code, 1, output)
        lines = [line for line in output.splitlines()
                 if names(line, "workspace.gates") and str(above) in line]
        self.assertTrue(lines, "no line names workspace.gates in %s:\n%s" % (above, output))


class TestTheCheckScriptChecksTheWorkspaceFile(CheckConfigTestCase):
    """Requirement The check script checks the workspace file, and the scenario The file above
    is a repo file of the requirement The workspace file wins for each key of global."""

    def test_the_keys_that_win_are_named(self):
        # Scenario: The keys that win are named
        # Fails when: a workspace file of version 7 with `global.autonomy: run` gets no line
        # with the key, its value and the file
        # The Done when line of slice S2 of config-form: on a repo below a workspace file that
        # holds `global.autonomy: run`, the check script passes and prints one line that names
        # `global.autonomy`, the value `run` and the workspace file.
        with tempfile.TemporaryDirectory() as tmp:
            root, above = make_workspace(
                tmp, "version: 7\nglobal:\n  autonomy: run\nworkspace: {}\n", repo_text("on"))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        assert_one_line_names(self, output, "global.autonomy", "run", above)

    def test_one_line_for_each_key_that_the_workspace_file_states(self):
        # Scenario: The keys that win are named
        # Fails when: a workspace file of version 7 that states two keys of `global` gets
        # fewer or more than one line for each, or a line for a key that it leaves out
        # Requirement text: one line for each key of `global` that the workspace file
        # states. Two keys give two lines, each with its value and the file. A key that the
        # workspace file leaves out (`global.compaction_hooks`) gets no line.
        text = "version: 7\nglobal:\n  plannotator: off\n  autonomy: step\nworkspace: {}\n"
        with tempfile.TemporaryDirectory() as tmp:
            root, above = make_workspace(tmp, text, repo_text("on"))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        assert_one_line_names(self, output, "global.plannotator", "off", above)
        assert_one_line_names(self, output, "global.autonomy", "step", above)
        self.assertFalse([line for line in output.splitlines()
                          if names(line, "global.compaction_hooks")], output)

    def test_another_key_in_the_block_fails_and_names_the_key_and_the_file(self):
        # Scenario: Another key in the block
        # Fails when: a `gates` key in the block `workspace` of a file of version 7 above a
        # repo passes, or its finding does not name the file
        # The `workspace` block of a file of the current version, 7, holds a `gates` key. The
        # script fails and names the key and the file.
        with tempfile.TemporaryDirectory() as tmp:
            root, above = make_workspace(tmp, WORKSPACE_WITH_GATES, repo_text("on"))
            code, output = run_check(root)
        self.assertEqual(code, 1, output)
        lines = [line for line in output.splitlines()
                 if names(line, "workspace.gates") and str(above) in line]
        self.assertTrue(lines, "no line names workspace.gates in %s:\n%s" % (above, output))

    def test_a_workspace_file_from_before_the_version_fails_and_names_setup(self):
        # Scenario A workspace file from before the version: the file above the main checkout
        # holds `workspace.plannotator: on` and no `version`. The check script fails with one
        # finding (design: one finding for the file, no key of the old form is checked) that
        # names that file and `/idea-to-code:setup`. The repo file is well formed.
        with tempfile.TemporaryDirectory() as tmp:
            root, above = make_workspace(tmp, "workspace:\n  plannotator: on\n", repo_text("on"))
            code, output = run_check(root)
        self.assertEqual(code, 1, output)
        lines = [line for line in output.splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, "not one finding:\n%s" % output)
        self.assertIn(str(above), lines[0])
        self.assertIn("/idea-to-code:setup", lines[0])

    def test_guard_the_file_above_is_a_repo_file(self):
        # Scenario The file above is a repo file, as far as the check script shows it: the
        # file above holds the block `repo` and `global.plannotator: off`, and the repo below
        # holds `global.plannotator: on` with `global.autonomy: chief`. Plannotator is on for
        # the repo below, so the script reports no `chief` acting as `run`, and no line names
        # the file above. Guard: the script of today reads only the block `workspace` above.
        above_text = repo_text("off").replace("  plannotator: off\n",
                                              "  plannotator: off\n  autonomy: run\n")
        with tempfile.TemporaryDirectory() as tmp:
            root, above = make_workspace(tmp, above_text, repo_text("on", autonomy="chief"))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(chief_reports(output), [], output)
        self.assertNotIn(str(above), output)


class TestChiefWithPlannotatorOffIsReported(CheckConfigTestCase):
    """Requirement Chief with Plannotator off is reported. The design (task 2.5): the report
    counts the value of the workspace file first, for `global.plannotator` and for
    `global.autonomy`."""

    def assert_reports_chief_as_run(self, output):
        reports = chief_reports(output)
        self.assertEqual(len(reports), 1, "not one report of chief acting as run:\n%s" % output)
        line = reports[0]
        self.assertTrue(names(line, "chief") and names(line, "run"), output)
        self.assertRegex(line, r"(?i)plannotator")
        self.assertTrue(names(line, "off"), output)

    def test_guard_chief_with_plannotator_off_in_the_repo_file(self):
        # Scenario Chief with Plannotator off: the repo file holds `global.autonomy: chief` and
        # `global.plannotator: off`, with no file above. The script passes and reports that
        # `chief` acts as `run` while Plannotator is off. Guard: slice S1 built this report.
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, None, repo_text("off", autonomy="chief"))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assert_reports_chief_as_run(output)

    def test_the_workspace_file_turns_plannotator_off(self):
        # Scenario Chief with Plannotator off, with the value of the workspace file first:
        # the repo file holds `chief` and `global.plannotator: on`, the workspace file holds
        # `global.plannotator: off`. Plannotator is off for the repo, so the report is made.
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, WORKSPACE_WELL_FORMED, repo_text("on", autonomy="chief"))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assert_reports_chief_as_run(output)

    def test_the_workspace_file_turns_plannotator_on(self):
        # Scenario: Chief with Plannotator off
        # Fails when: `chief` is reported as `run` though a workspace file of version 7 turns
        # Plannotator on
        # The repo file holds `chief` and `global.plannotator: off`, the workspace file holds
        # `global.plannotator: on`. Plannotator is on for the repo: no report.
        text = "version: 7\nglobal:\n  plannotator: on\nworkspace: {}\n"
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, text, repo_text("off", autonomy="chief"))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(chief_reports(output), [], output)

    def test_the_workspace_file_sets_chief(self):
        # Scenario: Chief with Plannotator off
        # Fails when: `chief` set by a workspace file of version 7 over a repo with Plannotator
        # off gets no report
        # The workspace file holds `global.autonomy: chief`, the repo file
        # `global.plannotator: off` and no autonomy. The run has `chief`, so the report is made.
        text = "version: 7\nglobal:\n  autonomy: chief\nworkspace: {}\n"
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, text, repo_text("off"))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assert_reports_chief_as_run(output)


# The line of the current version in the check script, and the line of the oldest version
# whose file still works. A test that needs another current version runs a copy of the script
# in which only these lines change. While the script holds no such line, the copy is the
# script as it is.
CURRENT_VERSION_LINE = re.compile(r"(?m)^CURRENT_VERSION = (\d+)$")
OLDEST_VERSION_LINE = re.compile(r"(?m)^OLDEST_WORKING_VERSION = (\d+)$")


def script_copy(folder, raise_oldest=False):
    """Write a copy of the check script into `folder` with its current version raised by one.

    With `raise_oldest`, the oldest version that still works is raised to the same number.
    Return the copy and the current version of the script itself (1 when it names none).
    """
    text = CHECK_CONFIG.read_text(encoding="utf-8")
    match = CURRENT_VERSION_LINE.search(text)
    current = int(match.group(1)) if match else 1
    text = CURRENT_VERSION_LINE.sub("CURRENT_VERSION = %d" % (current + 1), text, count=1)
    if raise_oldest:
        text = OLDEST_VERSION_LINE.sub("OLDEST_WORKING_VERSION = %d" % (current + 1), text,
                                       count=1)
    copy = Path(folder) / "script" / "check_config.py"
    copy.parent.mkdir()
    copy.write_text(text, encoding="utf-8")
    return copy, current


def repo_text_of_version(version):
    """The repo file of fixture `valid`, with its `version` set to the given number."""
    text = repo_text("on")
    first = re.match(r"version: \d+\n", text)
    assert first, "fixture valid no longer starts with its line of the version"
    return "version: %d\n" % version + text[first.end():]


def current_version_of_script():
    """The current version that the check script holds (1 when it names none)."""
    match = CURRENT_VERSION_LINE.search(CHECK_CONFIG.read_text(encoding="utf-8"))
    return int(match.group(1)) if match else 1


class TestTheCheckScriptActsOnTheVersion(CheckConfigTestCase):
    """Requirement The check script acts on the version: the scenarios A file that is behind
    and still works and A file that is ahead, and the file whose version no longer works."""

    def test_a_file_that_is_behind_and_still_works_gives_a_line_of_news(self):
        # Scenario A file that is behind and still works: a copy of the script whose current
        # version is one above the file, and whose oldest version that still works is the
        # version of the file. The script exits 0 and prints one line that starts with
        # `news:` and names `/idea-to-code:setup`.
        with tempfile.TemporaryDirectory() as tmp:
            copy, current = script_copy(tmp)
            root, _ = make_workspace(tmp, None, repo_text_of_version(current))
            code, output = run_check(root, script=copy)
        self.assertEqual(code, 0, output)
        news = news_lines(output)
        self.assertEqual(len(news), 1, "not one line of news:\n%s" % output)
        self.assertIn("/idea-to-code:setup", news[0])

    def test_a_file_whose_version_no_longer_works_fails_and_names_setup(self):
        # Requirement text: on a file whose version no longer works, the script exits 1 and
        # names `/idea-to-code:setup`. A copy of the script whose current version and oldest
        # version that still works are both one above the file.
        with tempfile.TemporaryDirectory() as tmp:
            copy, current = script_copy(tmp, raise_oldest=True)
            root, _ = make_workspace(tmp, None, repo_text_of_version(current))
            code, output = run_check(root, script=copy)
        self.assertEqual(code, 1, output)
        self.assertIn("/idea-to-code:setup", output)
        self.assertEqual(news_lines(output), [], output)

    def assert_names_the_update_of_the_plugin(self, output, file):
        lines = [line for line in output.splitlines()
                 if str(file) in line and re.search(r"(?i)\bupdate\b", line)
                 and re.search(r"(?i)\bplugin\b", line)]
        self.assertTrue(lines, "no line names the update of the plugin for %s:\n%s"
                        % (file, output))

    def test_a_repo_file_that_is_ahead_fails_and_names_the_update_of_the_plugin(self):
        # Scenario A file that is ahead: the repo file holds a version one above the current
        # version of the script. Exit 1, and a line names the update of the plugin.
        ahead = current_version_of_script() + 1
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, None, repo_text_of_version(ahead))
            code, output = run_check(root)
        self.assertEqual(code, 1, output)
        self.assert_names_the_update_of_the_plugin(output, (root / "i2c.yaml").resolve())

    def test_a_workspace_file_that_is_ahead_fails_and_names_the_update_of_the_plugin(self):
        # Scenario A file that is ahead, for the workspace file (task 2.4: the script checks
        # its `version`): the finding names the workspace file and the update of the plugin.
        text = ("version: %d\nglobal:\n  plannotator: on\nworkspace: {}\n"
                % (current_version_of_script() + 1))
        with tempfile.TemporaryDirectory() as tmp:
            root, above = make_workspace(tmp, text, repo_text("on"))
            code, output = run_check(root)
        self.assertEqual(code, 1, output)
        self.assert_names_the_update_of_the_plugin(output, above)


class TestAFileOfVersion1StillWorks(CheckConfigTestCase):
    """Requirement (config-migration) The second step changes only the line of the version:
    a file of version 1 still works."""

    def test_a_file_of_version_1_before_its_migration_gives_one_line_of_news(self):
        # Scenario A file of version 1 before its migration: the check script, as it is, on a
        # file of version 1 that holds each required key. Exit 0, and one line that starts
        # with `news:` and names `/idea-to-code:setup`.
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, None, repo_text_of_version(1))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        news = news_lines(output)
        self.assertEqual(len(news), 1, "not one line of news:\n%s" % output)
        self.assertIn("/idea-to-code:setup", news[0])


class TestAFileOfVersion2StillWorks(CheckConfigTestCase):
    """Requirement (config-migration) The third step changes only the line of the version: a
    file of version 1 or 2 still works."""

    def test_a_file_of_version_2_before_its_migration_gives_one_line_of_news(self):
        # Scenario A file of version 2 before its migration: the check script, as it is, on a
        # file of version 2 that holds each required key. Exit 0, and one line that starts
        # with `news:` and names `/idea-to-code:setup`.
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, None, repo_text_of_version(2))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        news = news_lines(output)
        self.assertEqual(len(news), 1, "not one line of news:\n%s" % output)
        self.assertIn("/idea-to-code:setup", news[0])


class TestAFileOfVersion3StillWorks(CheckConfigTestCase):
    """Requirement (config-migration) The step to version 4: a file of version 1, 2 or 3 still
    works (change workspace)."""

    def test_a_file_of_version_3_before_its_migration_gives_one_line_of_news(self):
        # Scenario A file of version 3 before its migration: the check script, as it is, on a
        # file of version 3 that holds each required key. Exit 0, and one line that starts
        # with `news:` and names `/idea-to-code:setup`.
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, None, repo_text_of_version(3))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        news = news_lines(output)
        self.assertEqual(len(news), 1, "not one line of news:\n%s" % output)
        self.assertIn("/idea-to-code:setup", news[0])

    def test_a_workspace_file_of_version_3_above_a_repo_still_works(self):
        # The requirement: a file of version 1, 2 or 3 still works, the workspace file too. A
        # workspace file of version 3 that holds `workspace: {}` above a repo of the current
        # version: exit 0, and one line of news that names the workspace file and setup.
        text = "version: 3\nglobal:\n  plannotator: on\nworkspace: {}\n"
        with tempfile.TemporaryDirectory() as tmp:
            root, above = make_workspace(tmp, text, repo_text("on"))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        news = news_lines(output)
        self.assertEqual(len(news), 1, "not one line of news:\n%s" % output)
        self.assertIn(str(above), news[0])
        self.assertIn("/idea-to-code:setup", news[0])


class TestAFileOfVersion4StillWorks(CheckConfigTestCase):
    """Requirement (config-migration) The fifth step changes only the line of the version: a
    file of version 1 to 4 still works (change build-stages-and-tests)."""

    def test_a_file_of_version_4_before_its_migration_gives_one_line_of_news(self):
        # Scenario: A file of version 4 before its migration
        # Fails when: the check script treats version 4 as current and prints no line of news,
        # or refuses a file of version 4
        # The check script, as it is, on a file of version 4 that holds each required key. Exit
        # 0, and one line that starts with `news:` and names `/idea-to-code:setup`.
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, None, repo_text_of_version(4))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        news = news_lines(output)
        self.assertEqual(len(news), 1, "not one line of news:\n%s" % output)
        self.assertIn("/idea-to-code:setup", news[0])

    def test_a_workspace_file_of_version_4_above_a_repo_still_works(self):
        # Scenario: A file of version 4 before its migration
        # Fails when: a workspace file of version 4 that names its store, above a repo of
        # version 7, fails or gets no line of news that names it
        # The requirement: a file of version 1 to 4 still works, the workspace file too.
        text = ("version: 4\nglobal:\n  plannotator: on\nworkspace:\n  openspec_store: %s\n"
                % "platform-enhancements")
        with tempfile.TemporaryDirectory() as tmp:
            root, above = make_workspace(tmp, text, repo_text("on"))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        news = news_lines(output)
        self.assertEqual(len(news), 1, "not one line of news:\n%s" % output)
        self.assertIn(str(above), news[0])
        self.assertIn("/idea-to-code:setup", news[0])


class TestAFileOfVersion5StillWorks(CheckConfigTestCase):
    """Requirement (config-migration) The step to version 6: a file of version 1 to 5 still
    works (change tracking-item)."""

    def test_a_file_of_version_5_before_its_migration_gives_one_line_of_news(self):
        # Scenario: A file of version 5 before its migration
        # Fails when: the check script treats version 5 as current and prints no line of news,
        # or refuses a file of version 5
        # The check script, as it is, on a file of version 5 that holds each required key. Exit
        # 0, and one line that starts with `news:` and names `/idea-to-code:setup`.
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, None, repo_text_of_version(5))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        news = news_lines(output)
        self.assertEqual(len(news), 1, "not one line of news:\n%s" % output)
        self.assertIn("/idea-to-code:setup", news[0])

    def test_a_workspace_file_of_version_5_above_a_repo_still_works(self):
        # Scenario: A file of version 5 before its migration
        # Fails when: a workspace file of version 5 that names its store, above a repo of
        # version 7, fails or gets no line of news that names it
        # The requirement: a file of version 1 to 5 still works, the workspace file too.
        text = ("version: 5\nglobal:\n  plannotator: on\nworkspace:\n  openspec_store: %s\n"
                % "platform-enhancements")
        with tempfile.TemporaryDirectory() as tmp:
            root, above = make_workspace(tmp, text, repo_text("on"))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        news = news_lines(output)
        self.assertEqual(len(news), 1, "not one line of news:\n%s" % output)
        self.assertIn(str(above), news[0])
        self.assertIn("/idea-to-code:setup", news[0])


class TestAFileOfVersion6StillWorks(CheckConfigTestCase):
    """Requirement (config-migration) The step to version 7: a file of version 1 to 6 still
    works (change verify-passes-and-findings)."""

    def test_a_file_of_version_6_before_its_migration_gives_one_line_of_news(self):
        # Scenario: A file of version 6 before its migration
        # Fails when: the check script treats version 6 as current and prints no line of news,
        # prints more than one, or refuses a file of version 6
        # The check script, as it is, on a file of version 6 that holds each required key. Exit
        # 0, and one line that starts with `news:` and names `/idea-to-code:setup`.
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, None, repo_text_of_version(6))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        news = news_lines(output)
        self.assertEqual(len(news), 1, "not one line of news:\n%s" % output)
        self.assertIn("/idea-to-code:setup", news[0])

    def test_a_workspace_file_of_version_6_above_a_repo_still_works(self):
        # Scenario: A file of version 6 before its migration
        # Fails when: a workspace file of version 6 that names its store and its tracker, above
        # a repo of version 7, fails or gets no line of news that names it
        # The requirement: a file of version 1 to 6 still works, the workspace file too. The
        # file holds `workspace.tracker`, the key that version 6 added.
        text = ("version: 6\nglobal:\n  plannotator: on\nworkspace:\n  openspec_store: %s\n"
                "  tracker:\n    kind: issues\n    place: \"example-org/.github\"\n"
                % "platform-enhancements")
        with tempfile.TemporaryDirectory() as tmp:
            root, above = make_workspace(tmp, text, repo_text("on"))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        news = news_lines(output)
        self.assertEqual(len(news), 1, "not one line of news:\n%s" % output)
        self.assertIn(str(above), news[0])
        self.assertIn("/idea-to-code:setup", news[0])


# Change workspace, slice S1: the block `workspace` names the OpenSpec store (delta spec
# project-config: The block workspace names the OpenSpec store; The check script checks the
# workspace file). The fixtures workspace_store, workspace_no_store, workspace_glossary and
# workspace_store_not_text are workspace files of the current version, 7 since the change
# verify-passes-and-findings; the check script runs on each with its folder as the root. The store
# id `platform-enhancements` is the example of the kit.

STORE = "platform-enhancements"


class TestTheBlockWorkspaceNamesTheOpenSpecStore(CheckConfigTestCase):
    """Requirement (project-config) The block workspace names the OpenSpec store."""

    def test_a_workspace_with_a_store_passes(self):
        # Scenario: A workspace with a store
        # Fails when: a workspace file of the current version with `workspace.openspec_store`
        # fails or gets a line of news
        # `workspace.openspec_store: platform-enhancements`. The Done when line of slice S1 of
        # the change workspace: the check script passes on a workspace file of the current
        # version that names its store.
        text = (FIXTURES / "workspace_store" / "i2c.yaml").read_text(encoding="utf-8")
        self.assertEqual(text.splitlines()[0], "version: %d" % current_version_of_script())
        self.assertIn("  openspec_store: %s\n" % STORE, text)
        output = self.assert_passes("workspace_store")
        self.assertEqual(news_lines(output), [], output)

    def test_a_workspace_with_no_store_passes(self):
        # Scenario: A workspace with no store
        # Fails when: a workspace file of the current version with `workspace: {}` fails or
        # gets a line of news
        output = self.assert_passes("workspace_no_store")
        self.assertEqual(news_lines(output), [], output)

    def test_a_glossary_in_the_workspace_block_fails_and_is_named(self):
        # Scenario A glossary in the workspace block: `workspace.glossary: "GLOSSARY.md"`. The
        # check script fails and names `workspace.glossary`. The Done when line of slice S1:
        # it fails on `workspace.glossary`.
        self.assert_fails_on("workspace_glossary", "workspace.glossary")

    def test_a_store_that_is_no_text_fails_and_says_that_it_accepts_text(self):
        # Scenario A store that is no text: `workspace.openspec_store: [a, b]`. The check
        # script fails, and names the key and that it accepts text.
        self.assert_fails_on("workspace_store_not_text", "workspace.openspec_store", "text")

    def test_a_store_in_the_workspace_file_above_a_repo_passes(self):
        # Scenario: A workspace with a store
        # Fails when: a repo below a workspace file of the current version that names its store
        # fails or gets a line of news
        # Requirement The check script checks the workspace file: a repo below a workspace
        # file of the current version that names its store passes, and no finding names the
        # file above.
        text = ("version: %d\nglobal:\n  plannotator: on\nworkspace:\n  openspec_store: %s\n"
                % (current_version_of_script(), STORE))
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, text, repo_text("on"))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(news_lines(output), [], output)

    def test_a_glossary_in_the_workspace_file_above_a_repo_fails_and_names_the_file(self):
        # Scenario: A glossary in the workspace block
        # Fails when: `workspace.glossary` in a workspace file of version 7 above a repo passes,
        # or a finding on it does not name that file
        # Requirement The check script checks the workspace file: it names that file in each
        # finding on it. The workspace file above a repo holds `workspace.glossary`.
        text = ("version: 7\nglobal:\n  plannotator: on\nworkspace:\n"
                "  glossary: \"GLOSSARY.md\"\n")
        with tempfile.TemporaryDirectory() as tmp:
            root, above = make_workspace(tmp, text, repo_text("on"))
            code, output = run_check(root)
        self.assertEqual(code, 1, output)
        lines = [line for line in output.splitlines() if names(line, "workspace.glossary")]
        self.assertTrue(lines, "no line names workspace.glossary:\n%s" % output)
        for line in lines:
            self.assertIn(str(above), line)


# Change tracking-item, slice S1: the block `workspace` names the tracker (delta spec
# project-config: The block workspace names the OpenSpec store and the tracker; the block "The
# check script" of the interface sheet in its design: `tracker` is a mapping of `kind` and
# `place`, `kind` accepts `issues` only, `place` is text, both are required with `tracker`, and a
# finding names `workspace.tracker.kind` or `workspace.tracker.place` as the findings on
# `repo.tracker` name its keys). The place `example-org/.github` is the example of the scenarios.

PLACE = "example-org/.github"


class TestTheBlockWorkspaceNamesTheTracker(CheckConfigTestCase):
    """Requirement (project-config) The block workspace names the OpenSpec store and the
    tracker: the scenarios of the tracker."""

    def test_a_workspace_with_a_tracker_passes(self):
        # Scenario: A workspace with a tracker
        # Fails when: a workspace file of the current version with `workspace.tracker` of kind
        # `issues` and a place fails, or gets a line of news
        # The first part of the Done when line of slice S1 of the change tracking-item: the
        # check script passes on a workspace file with `workspace.tracker` of kind `issues` and a
        # place, at the current version, 8 since the change context-reconcile.
        text = (FIXTURES / "workspace_tracker" / "i2c.yaml").read_text(encoding="utf-8")
        self.assertEqual(text.splitlines()[0], "version: %d" % current_version_of_script())
        self.assertEqual(yaml.safe_load(text)["workspace"],
                         {"tracker": {"kind": "issues", "place": PLACE}})
        output = self.assert_passes("workspace_tracker")
        self.assertEqual(news_lines(output), [], output)

    def test_a_workspace_tracker_of_another_kind_fails_and_names_issues(self):
        # Scenario: A workspace tracker of another kind
        # Fails when: `workspace.tracker.kind: files` passes, or its finding does not name the
        # key `workspace.tracker.kind` and the value `issues`
        # The second part of the Done when line of slice S1: the check script fails and names
        # the key on kind `files`.
        self.assert_fails_on("workspace_tracker_files", "workspace.tracker.kind", "issues")

    def test_a_workspace_tracker_with_no_place_fails_and_is_named(self):
        # Scenario: A workspace tracker with no place
        # Fails when: `workspace.tracker.kind: issues` with no `workspace.tracker.place` passes,
        # or its finding names another key than `workspace.tracker.place`
        self.assert_fails_on("workspace_tracker_no_place", "workspace.tracker.place")

    def test_a_tracker_in_the_workspace_file_above_a_repo_passes(self):
        # Scenario: A workspace with a tracker
        # Fails when: a repo below a workspace file of the current version that names its
        # tracker fails, or gets a line of news
        # Requirement The check script checks the workspace file: the tracker of the file above
        # the main checkout is checked there, and a well-formed one gives no finding.
        text = ("version: %d\nglobal:\n  plannotator: on\nworkspace:\n  tracker:\n"
                "    kind: issues\n    place: \"%s\"\n" % (current_version_of_script(), PLACE))
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, text, repo_text("on"))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(news_lines(output), [], output)

    def test_a_tracker_of_another_kind_in_the_workspace_file_above_a_repo_names_the_file(self):
        # Scenario: A workspace tracker of another kind
        # Fails when: `workspace.tracker.kind: files` in a workspace file above a repo passes,
        # or a finding on it does not name that file
        # Requirement The check script checks the workspace file: it names that file in each
        # finding on it.
        text = ("version: 7\nglobal:\n  plannotator: on\nworkspace:\n  tracker:\n"
                "    kind: files\n    place: \"%s\"\n" % PLACE)
        with tempfile.TemporaryDirectory() as tmp:
            root, above = make_workspace(tmp, text, repo_text("on"))
            code, output = run_check(root)
        self.assertEqual(code, 1, output)
        lines = [line for line in output.splitlines() if names(line, "workspace.tracker.kind")]
        self.assertTrue(lines, "no line names workspace.tracker.kind:\n%s" % output)
        for line in lines:
            self.assertIn(str(above), line)


# Change build-stages-and-tests, slice S2: the keys of the test list, the property tool and the
# test strategy document, and the switches of the topics of Program design (delta spec
# project-config: The keys of the test list, the property tool and the test strategy document;
# Each topic of Program design has a switch). Each fixture is a repo file of version 7; the check
# script runs on each with its folder as the root. A finding names the key and the kind that it
# accepts (the block "The config check" of the interface sheet).


class TestTheKeysOfTheTestListThePropertyToolAndTheDocument(CheckConfigTestCase):
    """Requirement (project-config) The keys of the test list, the property tool and the test
    strategy document."""

    def test_a_test_list_of_a_python_repo_passes(self):
        # Scenario: A test list of a Python repo
        # Fails when: a test list whose command is a list of words and that has no `each` is
        # refused, as if `each` were required or the key unknown
        # `repo.commands.test_scope.command: [python3, -m, pytest]` and no `each`. The part of
        # the scenario on the runner, which passes each test as its path, is slice S3.
        text = (FIXTURES / "test_scope_python" / "i2c.yaml").read_text(encoding="utf-8")
        self.assertIn("      command: [python3, -m, pytest]\n", text)
        self.assertNotIn("each:", text)
        output = self.assert_passes("test_scope_python")
        self.assertEqual(news_lines(output), [], output)

    def test_a_command_given_as_one_string_fails_and_asks_for_a_list_of_words(self):
        # Scenario: A command given as one string
        # Fails when: `repo.commands.test_scope.command: "pytest -q"` passes, or its finding
        # does not say that the key accepts a list of words
        # The Done when line of slice S2: the check script fails on this value.
        self.assert_fails_on("test_scope_one_string", "repo.commands.test_scope.command",
                             "list", "words")

    def test_an_empty_command_fails_and_is_named(self):
        # Scenario: A test list with no command
        # Fails when: an empty list passes as the command of the test list
        # The requirement: `command` is a list of words that is required and not empty, so
        # `command: []` is no command either.
        self.assert_fails_on("test_scope_empty_command", "repo.commands.test_scope.command")

    def test_an_unknown_way_to_pass_a_test_fails_and_names_path_and_folder(self):
        # Scenario: An unknown way to pass a test
        # Fails when: `repo.commands.test_scope.each: file` passes, or its finding does not name
        # `path` and `folder` as the values that the key accepts
        self.assert_fails_on("test_scope_each_file", "repo.commands.test_scope.each",
                             "path", "folder")

    def test_a_test_list_with_no_command_fails_and_names_the_command(self):
        # Scenario: A test list with no command
        # Fails when: a test list with `each: folder` and no `command` passes, or its finding
        # names another key than `repo.commands.test_scope.command`
        self.assert_fails_on("test_scope_no_command", "repo.commands.test_scope.command")

    def test_the_property_tool_and_the_document_pass(self):
        # Scenario: The property tool and the document
        # Fails when: `repo.property_tool: hypothesis` or `repo.test_strategy:
        # docs/test-strategy.md` is refused as an unknown key or a wrong kind
        output = self.assert_passes("property_tool_and_document")
        self.assertEqual(news_lines(output), [], output)

    def test_a_property_tool_that_is_no_text_fails_and_is_named(self):
        # Scenario: The property tool and the document
        # Fails when: a property tool given as a list of names passes
        # The requirement: the check script fails and names a key whose value has the wrong
        # kind; the property tool is the name of a tool, as text.
        self.assert_fails_on("property_tool_not_text", "repo.property_tool", "text")

    def test_a_document_outside_the_repo_fails_and_is_named(self):
        # Scenario: The property tool and the document
        # Fails when: a path of the test strategy document that leaves the repo with `..` passes
        # The requirement: `repo.test_strategy` is the path of the document from the root of
        # the repo, a path as `repo.glossary` is.
        self.assert_fails_on("test_strategy_outside", "repo.test_strategy", "path")

    def test_a_file_of_today_passes(self):
        # Scenario: A file of today
        # Fails when: a repo file of the current version that holds none of the three keys
        # fails, as if one of them were required
        # The fixture `valid` holds none of the three keys. Only the part of the check script
        # is tested here: what a slice, the test writer and the repo then do is in later slices.
        text = (FIXTURES / "valid" / "i2c.yaml").read_text(encoding="utf-8")
        for key in ("test_scope", "property_tool", "test_strategy"):
            with self.subTest(key=key):
                self.assertNotIn(key, text)
        output = self.assert_passes("valid")
        self.assertEqual(news_lines(output), [], output)


class TestEachTopicOfProgramDesignHasASwitch(CheckConfigTestCase):
    """Requirement (project-config) Each topic of Program design has a switch."""

    def test_one_topic_off_passes(self):
        # Scenario: One topic off
        # Fails when: `repo.program_design.libraries: off` is refused, or the three switches
        # that the file leaves out are reported as missing
        # The other three topics are on because their switches are absent: the check script
        # names none of them.
        output = self.assert_passes("program_design_libraries_off")
        self.assertEqual([line for line in output.splitlines() if "program_design" in line], [],
                         output)

    def test_a_switch_with_another_value_fails_and_is_named(self):
        # Scenario: A switch with another value
        # Fails when: `repo.program_design.errors: maybe` passes, or its finding does not name
        # the key with `on` and `off`
        self.assert_fails_on("program_design_errors_maybe", "repo.program_design.errors",
                             "on", "off")

    def test_a_topic_that_does_not_exist_fails_and_is_named(self):
        # Scenario: A topic that does not exist
        # Fails when: a key `tests` under `repo.program_design` passes as if it were a fifth
        # topic
        self.assert_fails_on("program_design_tests_off", "repo.program_design.tests")


class TestAFileOfVersion5WithTheFourNewKeys(CheckConfigTestCase):
    """The Done when line of slice S2 of the change build-stages-and-tests: the check script
    passes on a file with the four new keys of version 5, at version 7 since the change
    verify-passes-and-findings (its failure on
    `repo.commands.test_scope.command: "pytest -q"` is the test of the scenario A command given
    as one string)."""

    def test_a_file_of_version_5_with_the_four_new_keys_passes(self):
        # Scenario: none of its own; the Done when line of slice S2
        # Fails when: a repo file of the current version that holds the four new keys together
        # fails or gets a line of news
        text = (FIXTURES / "version_5_new_keys" / "i2c.yaml").read_text(encoding="utf-8")
        self.assertEqual(text.splitlines()[0], "version: %d" % current_version_of_script())
        for key in ("test_scope:", "property_tool:", "test_strategy:", "program_design:"):
            with self.subTest(key=key):
                self.assertIn(key, text)
        output = self.assert_passes("version_5_new_keys")
        self.assertEqual(news_lines(output), [], output)


# Change verify-passes-and-findings, slice S5: the four keys of verify (delta spec project-config:
# The keys of verify; the block "The config check and the migration" of the interface sheet in
# its design). Each key is optional. Each of the three commands is text that is not empty, and
# `repo.verify.full_pass_at` is a whole number of 1 or more; the block `repo.verify` holds no
# other key. A wrong value gives one finding per key, which names the key and the kind that it
# accepts. The fixtures verify_commands, verify_full_pass_at_zero and verify_coverage_list hold
# the values of the scenarios. The tests of the edges of each rule write the repo file of fixture
# `valid`, a file of the current version, with the lines of the keys added at the end of its
# block `repo`.

# The three commands of verify, as keys under `repo.commands`.
COMMANDS_OF_VERIFY = ["coverage", "planted_bugs", "doc_examples"]


def repo_text_with(lines):
    """The repo file of fixture `valid` with `lines` added at the end of its block `repo`, the
    last block of the file."""
    text = repo_text("on")
    assert text.endswith("    result: on\n"), "fixture valid no longer ends with its block repo"
    return text + lines


class TestTheKeysOfVerify(CheckConfigTestCase):
    """Requirement (project-config) The keys of verify."""

    def check_text(self, text):
        """Run the check script on a repo whose i2c.yaml is `text`; return the exit code and the
        lines of the output, each with the path of the file written as `i2c.yaml`."""
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, None, text)
            code, output = run_check(root)
        path = str(root / "i2c.yaml")
        return code, [line.replace(path, "i2c.yaml") for line in output.splitlines()
                      if line.strip()]

    def assert_text_passes(self, text):
        code, lines = self.check_text(text)
        self.assertEqual(code, 0, "\n".join(lines))
        self.assertEqual(news_lines("\n".join(lines)), [], "\n".join(lines))

    def assert_one_finding(self, code, lines, key, *words):
        """Exit 1 and one finding, which names `key` and each of `words`."""
        shown = "\n".join(lines)
        self.assertEqual(code, 1, shown)
        self.assertEqual(len(lines), 1, "not one finding:\n%s" % shown)
        self.assertTrue(names(lines[0], key), "the finding does not name %s:\n%s" % (key, shown))
        for word in words:
            self.assertTrue(names(lines[0], word),
                            "the finding does not name %s:\n%s" % (word, shown))

    def test_a_repo_with_the_three_commands_passes(self):
        # Scenario: A repo with the three commands
        # Fails when: `repo.commands.coverage`, `repo.commands.planted_bugs` or
        # `repo.commands.doc_examples` with the commands of the scenario is refused as an
        # unknown key or a wrong kind, or the file gets a line of news
        text = (FIXTURES / "verify_commands" / "i2c.yaml").read_text(encoding="utf-8")
        for line in ('    coverage: "sh scripts/coverage.sh"\n',
                     '    planted_bugs: "gremlins unleash --diff"\n',
                     '    doc_examples: "python3 -m doctest README.md"\n'):
            with self.subTest(line=line.strip()):
                self.assertIn(line, text)
        output = self.assert_passes("verify_commands")
        self.assertEqual(news_lines(output), [], output)

    def test_a_count_of_zero_fails_and_names_a_whole_number_of_1_or_more(self):
        # Scenario: A count of zero
        # Fails when: `repo.verify.full_pass_at: 0` passes, gives more than one finding, or its
        # finding does not name the key and a whole number of 1 or more
        lines = self.assert_fails_on("verify_full_pass_at_zero", "repo.verify.full_pass_at",
                                     "whole number", "1 or more")
        self.assertEqual(len(lines), 1, "not one finding:\n%s" % "\n".join(lines))

    def test_a_count_of_one_passes(self):
        # Scenario: A count of zero
        # Fails when: the least count that the rule holds, `repo.verify.full_pass_at: 1`, is
        # refused, as if the count started above 1 or the block `repo.verify` were unknown
        # The edge of the rule "a whole number of 1 or more" on its other side: 0 is the first
        # value out of it, 1 the last value in it.
        self.assert_text_passes(repo_text_with("  verify:\n    full_pass_at: 1\n"))

    def test_a_count_that_is_no_whole_number_fails_and_names_the_key(self):
        # Scenario: A count of zero
        # Fails when: a count of 2.5, a count given as the text "3", or a switch passes as a
        # whole number, or its finding does not name the key and a whole number
        # The rule: a whole number of 1 or more. YAML reads `on` as a boolean, which is no
        # number of the file, as `version: on` is none.
        for value in ("2.5", '"3"', "on"):
            with self.subTest(value=value):
                code, lines = self.check_text(
                    repo_text_with("  verify:\n    full_pass_at: %s\n" % value))
                self.assert_one_finding(code, lines, "repo.verify.full_pass_at", "whole number")

    def test_another_key_in_the_block_verify_fails_and_is_named(self):
        # Scenario: none of its own; the block "The config check and the migration" of the
        # interface sheet: the block `repo.verify` holds no other key
        # Fails when: a key of `repo.verify` other than `full_pass_at` passes, or its finding
        # names another key
        code, lines = self.check_text(repo_text_with("  verify:\n    full_pass_after: 3\n"))
        self.assert_one_finding(code, lines, "repo.verify.full_pass_after")

    def test_a_command_that_is_no_text_fails_and_names_text(self):
        # Scenario: A command that is no text
        # Fails when: `repo.commands.coverage` given as a list passes, gives more than one
        # finding, or its finding does not name the key and text
        lines = self.assert_fails_on("verify_coverage_list", "repo.commands.coverage", "text")
        self.assertEqual(len(lines), 1, "not one finding:\n%s" % "\n".join(lines))

    def test_each_command_of_verify_given_as_a_list_fails_and_names_text(self):
        # Scenario: A command that is no text
        # Fails when: `repo.commands.planted_bugs` or `repo.commands.doc_examples` given as a
        # list passes, or its finding does not name the key and text
        # The requirement: each of the three commands is a command as text.
        for name in COMMANDS_OF_VERIFY:
            key = "repo.commands.%s" % name
            with self.subTest(key=key):
                code, lines = self.check_text(
                    repo_text_with("  commands:\n    %s: [make, %s]\n" % (name, name)))
                self.assert_one_finding(code, lines, key, "text")

    def test_an_empty_command_of_verify_fails_and_is_named(self):
        # Scenario: A command that is no text
        # Fails when: one of the three commands of verify given as the empty text `""` passes,
        # or its finding names another key or does not name text
        # The requirement: each command is text that is not empty. The empty text is the first
        # value out of the rule.
        for name in COMMANDS_OF_VERIFY:
            key = "repo.commands.%s" % name
            with self.subTest(key=key):
                code, lines = self.check_text(repo_text_with('  commands:\n    %s: ""\n' % name))
                self.assert_one_finding(code, lines, key, "text")

    def test_a_command_of_one_character_passes(self):
        # Scenario: A repo with the three commands
        # Fails when: a command of verify of one character is refused, as if the rule asked for
        # more than a text that is not empty
        # The edge of the rule "text that is not empty" on its other side: the empty text is
        # the first value out of it, a text of one character the last value in it.
        self.assert_text_passes(repo_text_with(
            '  commands:\n    coverage: "c"\n    planted_bugs: "p"\n    doc_examples: "d"\n'))

    def test_one_finding_for_each_wrong_key_of_verify(self):
        # Scenario: none of its own; the block "The config check and the migration" of the
        # interface sheet: exit 1 with one finding per key
        # Fails when: a file with two wrong keys of verify gives one finding for both, more
        # than one finding for one key, or a finding that names neither key
        code, lines = self.check_text(repo_text_with(
            "  commands:\n    coverage: [sh, scripts/coverage.sh]\n"
            "  verify:\n    full_pass_at: 0\n"))
        shown = "\n".join(lines)
        self.assertEqual(code, 1, shown)
        self.assertEqual(len(lines), 2, "not two findings:\n%s" % shown)
        for key in ("repo.commands.coverage", "repo.verify.full_pass_at"):
            with self.subTest(key=key):
                self.assertEqual(len([line for line in lines if names(line, key)]), 1, shown)


class TestWorkspaceBlockAndLinkedWorktree(CheckConfigTestCase):
    """Requirement The check script checks the workspace file: the script reads the workspace
    file in the folder that holds the main (primary) checkout of the repo. A step command
    that runs in a linked worktree calls the script with the root of that worktree."""

    def assert_fails_on_the_workspace_file(self, root, key):
        """Exit 1, and one line names the key together with the file of the workspace."""
        code, output = run_check(root, env=git_env())
        self.assertEqual(code, 1, output)
        lines = [line for line in output.splitlines()
                 if key in line and WORKSPACE_FILE in line]
        self.assertTrue(lines, "no line names %s with %s:\n%s" % (key, WORKSPACE_FILE, output))
        return lines

    def test_another_key_in_the_block_fails_from_a_linked_worktree(self):
        # Scenario: Another key in the block. The root is a linked worktree in another
        # folder than the primary checkout.
        with tempfile.TemporaryDirectory() as tmp:
            _, linked = make_checkouts(tmp, WORKSPACE_WITH_GATES)
            self.assert_fails_on_the_workspace_file(linked, "workspace.gates")

    def test_a_value_that_is_no_switch_fails_from_a_linked_worktree(self):
        # Scenario Plannotator is no tool name, in the workspace file (requirement The check
        # script checks the workspace file): `global.plannotator: none`. The script names the
        # key, the values that it accepts and the workspace file.
        with tempfile.TemporaryDirectory() as tmp:
            _, linked = make_checkouts(tmp, WORKSPACE_WITH_MISSPELT_TOOL)
            lines = self.assert_fails_on_the_workspace_file(linked, "global.plannotator")
        self.assertTrue(
            any(re.search(r"\bon\b", line) and re.search(r"\boff\b", line)
                for line in lines),
            lines,
        )

    def test_the_workspace_file_is_checked_from_the_primary_checkout(self):
        # From the primary checkout, the script reads the same workspace file. The case of
        # `workspace.gates` passes before slice S2; the case of `global.plannotator` does not.
        cases = [(WORKSPACE_WITH_GATES, "workspace.gates"),
                 (WORKSPACE_WITH_MISSPELT_TOOL, "global.plannotator")]
        for text, key in cases:
            with self.subTest(key=key), tempfile.TemporaryDirectory() as tmp:
                primary, _ = make_checkouts(tmp, text)
                self.assert_fails_on_the_workspace_file(primary, key)

    def test_a_well_formed_workspace_file_passes_and_is_named_from_both_checkouts(self):
        # Scenario The workspace wins: the workspace file is well formed. The script passes,
        # and its line of `global.plannotator` names the value `off` and the workspace file,
        # which shows that it found the file above the primary checkout.
        with tempfile.TemporaryDirectory() as tmp:
            for name, root in zip(("primary", "linked"),
                                  make_checkouts(tmp, WORKSPACE_WELL_FORMED)):
                with self.subTest(root=name):
                    code, output = run_check(root, env=git_env())
                    self.assertEqual(code, 0, output)
                    assert_one_line_names(self, output, "global.plannotator", "off",
                                          (Path(tmp) / WORKSPACE_FOLDER / "i2c.yaml").resolve())

    def test_guard_a_lone_clone_passes_from_both_checkouts(self):
        # Guard, scenario A lone clone: the folder above the repo holds no i2c.yaml.
        with tempfile.TemporaryDirectory() as tmp:
            for name, root in zip(("primary", "linked"), make_checkouts(tmp, None)):
                with self.subTest(root=name):
                    code, output = run_check(root, env=git_env())
                    self.assertEqual(code, 0, output)


# Fix slice S12: a submodule and a repo made with `--separate-git-dir`.

RUN_MD = REPO_ROOT / "skills" / "grilling" / "RUN.md"
RUN_NAME = "the-run"

# Scenario The workspace wins: the repo says `off`, the workspace file `on`.
WORKSPACE_PLANNOTATOR = "version: 7\nglobal:\n  plannotator: on\nworkspace: {}\n"


def repo_text(plannotator, autonomy=None):
    """The i2c.yaml of fixture `valid`, with its `global.plannotator` set to the given value,
    and with `global.autonomy` when `autonomy` is given."""
    text = (FIXTURES / "valid" / "i2c.yaml").read_text(encoding="utf-8")
    old = "  plannotator: on\n"
    assert old in text, "fixture valid no longer sets global.plannotator: on"
    new = "  plannotator: %s\n" % plannotator
    if autonomy is not None:
        new += "  autonomy: %s\n" % autonomy
    return text.replace(old, new)


def find_the_run_folder_lines():
    """The lines of the `sh` block of the section Find the run folder in RUN.md."""
    text = RUN_MD.read_text(encoding="utf-8")
    section = text.split("## Find the run folder", 1)[1].split("\n## ", 1)[0]
    match = re.search(r"```sh\n(.*?)```", section, re.S)
    assert match, "RUN.md: Find the run folder holds no sh block"
    return match.group(1).replace("<name>", RUN_NAME)


def project_of(main):
    """The project part of the run folder: the full path of the main checkout, `/` -> `-`."""
    return str(Path(main).resolve()).replace("/", "-")


def run_lines(cwd, home):
    """Run the lines of Find the run folder (the run is RUN_NAME) in cwd with HOME set to `home`;
    return the result."""
    env = git_env()
    env["HOME"] = str(home)
    return subprocess.run(["sh", "-c", find_the_run_folder_lines()],
                          cwd=cwd, env=env, capture_output=True, text=True)


def printed(result, label="Run folder: "):
    return [line[len(label):] for line in result.stdout.splitlines() if line.startswith(label)]


def run_folder_of(cwd, home):
    """Run the lines in cwd; return the path of the one `Run folder:` line."""
    result = run_lines(cwd, home)
    lines = printed(result)
    assert result.returncode == 0 and len(lines) == 1, (
        "the lines of Find the run folder did not print one Run folder line:\n%s%s"
        % (result.stdout, result.stderr))
    return Path(lines[0])


def run_folder_root(cwd, main):
    """Run the lines in cwd with a temporary HOME; check that they name the run folder of the
    main checkout `main` under that home; return `main`."""
    with tempfile.TemporaryDirectory() as home:
        home = Path(home).resolve()
        got = run_folder_of(cwd, home)
        want = home / ".i2c" / "runs" / project_of(main) / RUN_NAME
        assert got == want, "run folder %s, expected %s" % (got, want)
    return Path(main).resolve()


def make_submodule(tmp, workspace_text, text):
    """Build a superproject with a submodule; return the superproject and the submodule.

    <tmp>/upstream/                  the repo that the submodule clones, with i2c.yaml `text`
    <tmp>/the-workspace/             the superproject, that holds the checkout of the submodule
    <tmp>/the-workspace/i2c.yaml     the file of the workspace, when `workspace_text` is given
    <tmp>/the-workspace/sub/         the checkout of the submodule; its git folder is
                                     <tmp>/the-workspace/.git/modules/sub
    """
    upstream = Path(tmp) / "upstream"
    upstream.mkdir(parents=True)
    (upstream / "i2c.yaml").write_text(text, encoding="utf-8")
    git(upstream, "init", "-q")
    git(upstream, "add", "i2c.yaml")
    git(upstream, "commit", "-q", "-m", "add the config file")
    workspace = Path(tmp) / WORKSPACE_FOLDER
    workspace.mkdir()
    git(workspace, "init", "-q")
    git(workspace, "commit", "-q", "--allow-empty", "-m", "start")
    git(workspace, "-c", "protocol.file.allow=always", "submodule", "add", "-q",
        str(upstream), "sub")
    if workspace_text is not None:
        (workspace / "i2c.yaml").write_text(workspace_text, encoding="utf-8")
    return workspace.resolve(), (workspace / "sub").resolve()


def make_separate_git_dir(tmp, workspace_text, text):
    """Build a repo made with `--separate-git-dir`; return its checkout and its git folder.

    <tmp>/the-workspace/i2c.yaml     the file of the workspace, when `workspace_text` is given
    <tmp>/the-workspace/repo/        the checkout, with i2c.yaml `text`
    <tmp>/git-folders/repo.git/      the git folder of the checkout
    """
    workspace = Path(tmp) / WORKSPACE_FOLDER
    checkout = workspace / "repo"
    checkout.mkdir(parents=True)
    git_folder = Path(tmp) / "git-folders" / "repo.git"
    git_folder.parent.mkdir(parents=True)
    if workspace_text is not None:
        (workspace / "i2c.yaml").write_text(workspace_text, encoding="utf-8")
    (checkout / "i2c.yaml").write_text(text, encoding="utf-8")
    git(checkout, "init", "-q", "--separate-git-dir", str(git_folder))
    git(checkout, "add", "i2c.yaml")
    git(checkout, "commit", "-q", "-m", "add the config file")
    return checkout.resolve(), git_folder.resolve()


class TestFindTheRunFolderGivesTheCheckout(unittest.TestCase):
    """Fix slice S12, Done when: the lines of Find the run folder give the root of the
    checkout as `M` in a submodule and in a repo made with `--separate-git-dir`, and the run
    folder stands in the checkout and not inside a git folder; a normal clone and a linked
    worktree give the same `M` as today."""

    def test_the_minimised_repro_names_the_submodule(self):
        # Done when, the minimised repro: after `git submodule add <repo> sub`, the first line
        # of `git -C sub worktree list --porcelain` names a folder under `.git/modules/`, and
        # the corrected lines name `sub`.
        with tempfile.TemporaryDirectory() as tmp:
            workspace, sub = make_submodule(tmp, None, repo_text("on"))
            listing = subprocess.run(["git", "-C", str(sub), "worktree", "list", "--porcelain"],
                                     env=git_env(), capture_output=True, text=True, check=True)
            first = listing.stdout.splitlines()[0]
            self.assertIn("/.git/modules/", first)
            self.assertEqual(run_folder_root(sub, sub), sub)

    def test_a_subfolder_of_the_submodule_gives_the_submodule(self):
        # Done when: RUN.md runs the lines from any folder of the checkout.
        with tempfile.TemporaryDirectory() as tmp:
            _, sub = make_submodule(tmp, None, repo_text("on"))
            deep = sub / "deep" / "er"
            deep.mkdir(parents=True)
            self.assertEqual(run_folder_root(deep, sub), sub)

    def test_the_run_folder_of_a_submodule_is_not_inside_a_git_folder(self):
        # Delivers: the run folder stands outside the checkout, so the lines write nothing inside a
        # `.git` folder or in the submodule.
        with tempfile.TemporaryDirectory() as tmp:
            workspace, sub = make_submodule(tmp, None, repo_text("on"))
            run_folder_root(sub, sub)
            self.assertFalse((workspace / ".git" / "modules" / "sub" / ".i2c").exists(),
                             "the lines wrote .i2c/ inside the git folder of the submodule")
            self.assertFalse((sub / ".i2c").exists(),
                             "the lines wrote .i2c/ in the submodule")

    def test_a_separate_git_dir_gives_the_checkout(self):
        # Done when: a repo made with `--separate-git-dir`, from its root and a subfolder.
        with tempfile.TemporaryDirectory() as tmp:
            checkout, git_folder = make_separate_git_dir(tmp, None, repo_text("on"))
            deep = checkout / "deep"
            deep.mkdir()
            for cwd in (checkout, deep):
                with self.subTest(cwd=cwd.name):
                    self.assertEqual(run_folder_root(cwd, checkout), checkout)
            self.assertFalse((git_folder / ".i2c").exists(),
                             "the lines wrote .i2c/ inside the separate git folder")

    def test_guard_a_normal_clone_and_a_linked_worktree_give_the_primary_checkout(self):
        # Guard, Done when: a normal clone and a linked worktree give the same `M` as today,
        # the root of the primary checkout (requirement One run folder per run, scenario
        # Session in a linked worktree).
        with tempfile.TemporaryDirectory() as tmp:
            primary, linked = make_checkouts(tmp, None)
            for name, cwd in (("primary", primary), ("linked", linked)):
                with self.subTest(root=name):
                    self.assertEqual(run_folder_root(cwd, primary), primary.resolve())


class TestGateAndCheckScriptReadOneFile(unittest.TestCase):
    """Fix slice S12, Done when: the owner gate takes the folder above `M`, and
    `check_config.py --root <M>` checks the `workspace` block of the i2c.yaml in that same
    folder, in a submodule and in a repo made with `--separate-git-dir`."""

    def builds(self):
        """Each kind of repo: its name and a builder that returns the root of its checkout."""
        return [
            ("submodule", lambda tmp, ws, text: make_submodule(tmp, ws, text)[1]),
            ("separate-git-dir", lambda tmp, ws, text: make_separate_git_dir(tmp, ws, text)[0]),
        ]

    def test_another_key_in_the_block_fails_on_the_file_above_m(self):
        # Scenario Another key in the block: a `workspace` block holds a `gates` key, in the
        # file of the folder that the owner gate reads; the check script, called with `M` as
        # its root, fails and names the key in that file.
        for name, build in self.builds():
            with self.subTest(repo=name), tempfile.TemporaryDirectory() as tmp:
                root = build(tmp, WORKSPACE_WITH_GATES, repo_text("on"))
                m = run_folder_root(root, root)
                gate_file = m.parent / "i2c.yaml"
                code, output = run_check(m, env=git_env())
                self.assertEqual(code, 1, "check_config.py --root %s:\n%s" % (m, output))
                self.assertTrue(
                    [line for line in output.splitlines()
                     if "workspace.gates" in line and str(gate_file) in line],
                    "no line names workspace.gates in %s:\n%s" % (gate_file, output))

    def test_the_workspace_wins_from_the_file_above_m(self):
        # Scenario The workspace wins: the repo's i2c.yaml holds `global.plannotator: off`,
        # the workspace file one folder above holds `global.plannotator: on`. The gate
        # reads the file in the folder above `M`, so that file must be the workspace file,
        # and the check script, called with `M` as its root, passes and names its value.
        for name, build in self.builds():
            with self.subTest(repo=name), tempfile.TemporaryDirectory() as tmp:
                root = build(tmp, WORKSPACE_PLANNOTATOR, repo_text("off"))
                workspace_file = (Path(tmp) / WORKSPACE_FOLDER / "i2c.yaml").resolve()
                m = run_folder_root(root, root)
                self.assertEqual(m.parent / "i2c.yaml", workspace_file,
                                 "the owner gate would read the folder above %s" % m)
                self.assertIn("plannotator: off", (m / "i2c.yaml").read_text(encoding="utf-8"))
                code, output = run_check(m, env=git_env())
                self.assertEqual(code, 0, output)
                assert_one_line_names(self, output, "global.plannotator", "on", workspace_file)


class TestCheckScriptFromSubmoduleAndSeparateGitDir(CheckConfigTestCase):
    """Fix slice S12, task 12.1: the check script, run with the root of a submodule or of a
    repo made with `--separate-git-dir`, checks the workspace file in the folder above that
    root."""

    assert_fails_on_the_workspace_file = (
        TestWorkspaceBlockAndLinkedWorktree.assert_fails_on_the_workspace_file)

    def roots(self, tmp, workspace_text):
        """Each kind of repo: its name, its root and the workspace file above it."""
        workspace, sub = make_submodule(Path(tmp) / "a", workspace_text, repo_text("on"))
        checkout, _ = make_separate_git_dir(Path(tmp) / "b", workspace_text,
                                            repo_text("on"))
        return [("submodule", sub, workspace / "i2c.yaml"),
                ("separate-git-dir", checkout, checkout.parent / "i2c.yaml")]

    def test_guard_another_key_in_the_block_fails_from_both_roots(self):
        # Guard, scenario Another key in the block, in a submodule and in a repo made with
        # `--separate-git-dir`: the script already reads the folder above the root there.
        with tempfile.TemporaryDirectory() as tmp:
            for name, root, _ in self.roots(tmp, WORKSPACE_WITH_GATES):
                with self.subTest(repo=name):
                    self.assert_fails_on_the_workspace_file(root, "workspace.gates")

    def test_the_workspace_wins_file_passes_and_is_named_from_both_roots(self):
        # Scenario The workspace wins, in a submodule and in a repo made with
        # `--separate-git-dir`: a workspace file that holds only `global.plannotator: on`
        # passes, and the line of that key names the value and the workspace file.
        with tempfile.TemporaryDirectory() as tmp:
            for name, root, above in self.roots(tmp, WORKSPACE_PLANNOTATOR):
                with self.subTest(repo=name):
                    code, output = run_check(root, env=git_env())
                    self.assertEqual(code, 0, output)
                    assert_one_line_names(self, output, "global.plannotator", "on",
                                          above.resolve())


# Fix slice S13: a linked worktree of a submodule.


def make_submodule_linked_worktree(tmp, workspace_text, text):
    """Build a submodule as make_submodule does, and a linked worktree of it in another folder.

    Return the superproject, the checkout of the submodule and the linked worktree.

    <tmp>/the-workspace/sub/         the checkout of the submodule (`git submodule add`)
    <tmp>/elsewhere/sub-linked/      `git -C sub worktree add`: its folder above holds no i2c.yaml
    """
    workspace, sub = make_submodule(tmp, workspace_text, text)
    linked = Path(tmp) / "elsewhere" / "sub-linked"
    linked.parent.mkdir()
    git(sub, "worktree", "add", "-q", str(linked))
    return workspace, sub, linked.resolve()


class TestLinkedWorktreeOfASubmodule(CheckConfigTestCase):
    """Fix slice S13, Done when: in a superproject, after `git submodule add <repo> sub` and
    `git -C sub worktree add <lw>`, the lines of Find the run folder run in `<lw>` name `sub` as
    `M`, not `<lw>`, and `check_config.py --root <lw>` checks the `workspace` block of the
    i2c.yaml in the folder above `sub`."""

    def test_the_lines_name_the_submodule_and_not_the_linked_worktree(self):
        # Done when: the lines of Find the run folder run in `<lw>`, from its root and from a
        # subfolder, name `sub` as `M`.
        with tempfile.TemporaryDirectory() as tmp:
            _, sub, linked = make_submodule_linked_worktree(tmp, None, repo_text("on"))
            deep = linked / "deep"
            deep.mkdir()
            for cwd in (linked, deep):
                with self.subTest(cwd=cwd.name):
                    self.assertEqual(run_folder_root(cwd, sub), sub)

    def test_the_linked_worktree_and_the_submodule_share_one_run_folder(self):
        # Delivers: every worktree of the submodule finds the same run folder, and the lines
        # write nothing in the checkout of the submodule or in the linked worktree.
        with tempfile.TemporaryDirectory() as tmp:
            _, sub, linked = make_submodule_linked_worktree(tmp, None, repo_text("on"))
            with tempfile.TemporaryDirectory() as home:
                self.assertEqual(run_folder_of(linked, home), run_folder_of(sub, home))
            self.assertFalse((sub / ".i2c").exists(),
                             "the lines wrote .i2c/ in the submodule")
            self.assertFalse((linked / ".i2c").exists(),
                             "the lines wrote .i2c/ in the linked worktree")

    def test_another_key_in_the_block_fails_from_the_linked_worktree(self):
        # Scenario Another key in the block: the i2c.yaml in the folder above `sub` holds a
        # `workspace` block with a `gates` key; `check_config.py --root <lw>` fails and names
        # the key in that file.
        with tempfile.TemporaryDirectory() as tmp:
            workspace, _, linked = make_submodule_linked_worktree(
                tmp, WORKSPACE_WITH_GATES, repo_text("on"))
            gate_file = workspace / "i2c.yaml"
            code, output = run_check(linked, env=git_env())
            self.assertEqual(code, 1, "check_config.py --root %s:\n%s" % (linked, output))
            self.assertTrue(
                [line for line in output.splitlines()
                 if "workspace.gates" in line and str(gate_file) in line],
                "no line names workspace.gates in %s:\n%s" % (gate_file, output))

    def test_the_workspace_wins_from_the_linked_worktree(self):
        # Scenario The workspace wins: the repo's i2c.yaml holds `global.plannotator: off`, the
        # workspace file one folder above `sub` holds `global.plannotator: on`. The gate
        # reads the file in the folder above `M`, so from `<lw>` that file must be the
        # workspace file, and the check script, called with `<lw>` as its root, passes and
        # names its value.
        with tempfile.TemporaryDirectory() as tmp:
            workspace, sub, linked = make_submodule_linked_worktree(
                tmp, WORKSPACE_PLANNOTATOR, repo_text("off"))
            m = run_folder_root(linked, sub)
            self.assertEqual(m.parent / "i2c.yaml", workspace / "i2c.yaml",
                             "the owner gate would read the folder above %s" % m)
            self.assertIn("plannotator: off", (m / "i2c.yaml").read_text(encoding="utf-8"))
            code, output = run_check(linked, env=git_env())
            self.assertEqual(code, 0, output)
            assert_one_line_names(self, output, "global.plannotator", "on",
                                  (workspace / "i2c.yaml").resolve())

    def test_guard_the_s12_layouts_give_the_same_m(self):
        # Guard, Done when: a submodule, a repo made with `--separate-git-dir`, a normal clone
        # and a linked worktree of a normal clone give the same `M` as after S12.
        with tempfile.TemporaryDirectory() as tmp:
            _, sub = make_submodule(Path(tmp) / "a", None, repo_text("on"))
            checkout, _ = make_separate_git_dir(Path(tmp) / "b", None, repo_text("on"))
            (Path(tmp) / "c").mkdir()
            primary, linked = make_checkouts(Path(tmp) / "c", None)
            cases = [("submodule", sub, sub),
                     ("separate-git-dir", checkout, checkout),
                     ("normal clone", primary, primary.resolve()),
                     ("linked worktree of a normal clone", linked, primary.resolve())]
            for name, cwd, expected in cases:
                with self.subTest(repo=name):
                    self.assertEqual(run_folder_root(cwd, expected), expected)


# Slice S2: the run folder in the home folder. The lines of Find the run folder run in a
# temporary repo with a temporary home folder; nothing of the real home folder is read or written.

OLD_RUN_TEXT = "name: the-run\ncreated: old\n"


def old_run(main, name=RUN_NAME, text=OLD_RUN_TEXT):
    """Make a run folder in the old place under the main checkout; return it."""
    old = Path(main) / ".i2c" / "runs" / name
    old.mkdir(parents=True)
    (old / "run.yaml").write_text(text, encoding="utf-8")
    return old


RESEARCH_SKILL = REPO_ROOT / "skills" / "research" / "SKILL.md"


def no_run_lines_of_the_research_skill():
    """The `sh` block of the No run item of skills/research/SKILL.md (with its indent removed).

    The block must stand on its own: it computes the main checkout and the project itself, and
    makes the folder. A pointer to lines of RUN.md in the prose is not run by this test, so a
    skill that keeps only such a pointer, with no block that makes the folder, fails here."""
    text = RESEARCH_SKILL.read_text(encoding="utf-8")
    item = text.split("**No run:**", 1)[1].split("\nBrief the agent", 1)[0]
    match = re.search(r"^[ \t]*```sh\n(.*?)^[ \t]*```", item, re.S | re.M)
    assert match, "research/SKILL.md: the No run item holds no sh block"
    return textwrap.dedent(match.group(1))


class TestRunFolderInTheHomeFolder(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.primary, self.linked = make_checkouts(self.tmp / "repos", None)
        self.primary = self.primary.resolve()
        self.linked = self.linked.resolve()

    def new_place(self, main, name=RUN_NAME):
        return self.home / ".i2c" / "runs" / project_of(main) / name

    def test_the_idea_phase_starts_a_run_in_the_home_folder(self):
        # Scenario The Idea phase starts a run: the lines print a path under the home folder; the
        # documented next step (mkdir -p, then `context-record add event --kind started`) makes
        # the run folder hold log.jsonl; the checkout stays clean (task 9.5 of context-reconcile:
        # the run starts with the context command, not the old ledger tool).
        path = run_folder_of(self.primary, self.home)
        self.assertEqual(path, self.new_place(self.primary))
        env = git_env()
        env["HOME"] = str(self.home)
        path.mkdir(parents=True, exist_ok=True)
        done = subprocess.run([sys.executable, str(REPO_ROOT / "skills" / "context" / "context-record.py"),
                               "add", "event", "--run", str(path), "--kind", "started",
                               "--step", "idea"],
                              cwd=self.primary, env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue((path / "log.jsonl").is_file())
        self.assertFalse((path / "run.yaml").exists(), "the run started with the old ledger tool")
        self.assertFalse((self.primary / ".i2c").exists(), "the lines wrote .i2c/ in the checkout")
        status = subprocess.run(["git", "status", "--porcelain", "--ignored"], cwd=self.primary,
                                env=git_env(), capture_output=True, text=True, check=True)
        self.assertEqual(status.stdout, "")

    def test_a_linked_worktree_uses_the_same_run_folder(self):
        # Scenario Session in a linked worktree.
        from_primary = run_folder_of(self.primary, self.home)
        from_linked = run_folder_of(self.linked, self.home)
        self.assertEqual(from_linked, from_primary)
        self.assertEqual(from_linked, self.new_place(self.primary))

    def test_two_checkouts_with_one_folder_name_get_two_paths(self):
        # Scenario Two checkouts with one folder name.
        other, _ = make_checkouts(self.tmp / "other-repos", None)
        self.assertEqual(other.name, self.primary.name)
        one = run_folder_of(self.primary, self.home)
        two = run_folder_of(other, self.home)
        self.assertNotEqual(one, two)
        self.assertEqual(two, self.new_place(other.resolve()))

    def test_the_run_folder_is_outside_the_checkout_and_the_worktree(self):
        # Scenario The run folder is outside the checkout.
        for cwd in (self.primary, self.linked):
            path = run_folder_of(cwd, self.home)
            for root in (self.primary, self.linked):
                with self.subTest(cwd=cwd.name, root=root.name):
                    self.assertNotIn(root, [path, *path.parents])
            self.assertIn(self.home, path.parents)

    def test_a_research_with_no_run_stands_in_the_research_folder_of_the_project(self):
        # Scenario A research run with no run: the No-run lines of skills/research/SKILL.md, run
        # in the repo with a temporary HOME and the research name `the-research`, make a folder
        # under `<home>/.i2c/research/<project>/` and write nothing under the checkout. The
        # lines are the first `sh` block between the No run item and the brief of that skill.
        lines = no_run_lines_of_the_research_skill()
        env = git_env()
        env["HOME"] = str(self.home)
        for name, cwd in (("primary", self.primary), ("linked", self.linked)):
            with self.subTest(cwd=name):
                result = subprocess.run(["sh", "-c", lines.replace("<name>", "the-research-" + name)],
                                        cwd=cwd, env=env, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                folder = (self.home / ".i2c" / "research" / project_of(self.primary)
                          / ("the-research-" + name))
                self.assertTrue(folder.is_dir(), "no folder %s after the lines:\n%s%s"
                                % (folder, result.stdout, result.stderr))
        self.assertFalse((self.primary / ".i2c").exists())
        self.assertFalse((self.linked / ".i2c").exists())
        status = subprocess.run(["git", "status", "--porcelain", "--ignored"], cwd=self.primary,
                                env=git_env(), capture_output=True, text=True, check=True)
        self.assertEqual(status.stdout, "")

    def test_a_run_from_before_the_update_is_brought_over(self):
        # Scenario A run from before the update: the run folder in the new place holds the
        # run.yaml of the run, the old folder is moved, and both paths are named.
        old = old_run(self.primary)
        result = run_lines(self.primary, self.home)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        new = self.new_place(self.primary)
        self.assertEqual((new / "run.yaml").read_text(encoding="utf-8"), OLD_RUN_TEXT)
        self.assertFalse(old.exists(), "the old folder was not moved")
        self.assertIn(str(old), result.stdout + result.stderr)
        self.assertIn(str(new), result.stdout + result.stderr)

    def test_a_run_from_a_linked_worktree_session_is_brought_over(self):
        # Scenario A run from before the update, from a linked worktree: the old place is
        # under the main checkout.
        old_run(self.primary)
        run_lines(self.linked, self.home)
        self.assertEqual((self.new_place(self.primary) / "run.yaml").read_text(encoding="utf-8"),
                         OLD_RUN_TEXT)

    @unittest.skipIf(os.geteuid() == 0, "root can write a folder with no write mode")
    def test_an_old_run_is_copied_when_the_checkout_cannot_be_written(self):
        # Requirement A run folder in the old place is brought over: copy, leave the old one.
        old = old_run(self.primary)
        # The session cannot write the main checkout: the root, `.i2c` and `.i2c/runs` are
        # read-only, so a write check on the root and a failed move both lead to the copy.
        for folder in (old.parent, old.parent.parent, self.primary):
            folder.chmod(0o555)
            self.addCleanup(folder.chmod, 0o755)
        result = run_lines(self.primary, self.home)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        new = self.new_place(self.primary)
        self.assertEqual((new / "run.yaml").read_text(encoding="utf-8"), OLD_RUN_TEXT)
        self.assertEqual((old / "run.yaml").read_text(encoding="utf-8"), OLD_RUN_TEXT)
        self.assertIn(str(old), result.stdout + result.stderr)
        self.assertIn(str(new), result.stdout + result.stderr)

    def test_both_places_hold_the_run_and_the_new_place_wins(self):
        # Scenario Both places hold the run.
        old = old_run(self.primary)
        new = self.new_place(self.primary)
        new.mkdir(parents=True)
        (new / "run.yaml").write_text("name: the-run\ncreated: new\n", encoding="utf-8")
        path = run_folder_of(self.primary, self.home)
        self.assertEqual(path, new)
        self.assertEqual((new / "run.yaml").read_text(encoding="utf-8"),
                         "name: the-run\ncreated: new\n")
        self.assertEqual((old / "run.yaml").read_text(encoding="utf-8"), OLD_RUN_TEXT)
        self.assertEqual(sorted(p.name for p in old.iterdir()), ["run.yaml"])


# Change context-reconcile, slice S10: the capture key (delta spec project-config: The capture key
# sets what a proposal does; The key is listed and the workspace file wins). The files are built
# from fixture `valid` at the current version of the check script, with the block `capture` under
# `global`. The value `off` stands in quotes,
# as docs/reference/setup.md writes it: an unquoted `off` is read as false.

CAPTURE_KEY = "global.capture.proposals"
CAPTURE_VALUES = ["confirm", "direct", "off"]


def repo_text_with_capture(capture_lines):
    """The repo file of fixture `valid` at the current version of the check script, with
    `capture_lines` added at the end of its block `global`, right after `plannotator: on`."""
    text = repo_text_of_version(current_version_of_script())
    old = "  plannotator: on\n"
    assert old in text, "fixture valid no longer sets global.plannotator: on"
    return text.replace(old, old + capture_lines, 1)


class TestTheCaptureKeySetsWhatAProposalDoes(CheckConfigTestCase):
    """Requirement (project-config) The capture key sets what a proposal does."""

    def check_text(self, text):
        """Run the check script on a repo whose i2c.yaml is `text`; return the exit code and the
        lines of the output, each with the path of the file written as `i2c.yaml`."""
        with tempfile.TemporaryDirectory() as tmp:
            root, _ = make_workspace(tmp, None, text)
            code, output = run_check(root)
        path = str(root / "i2c.yaml")
        return code, [line.replace(path, "i2c.yaml") for line in output.splitlines()
                      if line.strip()]

    def assert_fails_naming(self, text, key, *words):
        """Exit 1, and a line that names `key` and each of `words`."""
        code, lines = self.check_text(text)
        shown = "\n".join(lines)
        self.assertEqual(code, 1, shown)
        self.assertTrue([line for line in lines
                         if names(line, key) and all(names(line, word) for word in words)],
                        "no line names %s with %s:\n%s" % (key, ", ".join(words), shown))

    def test_each_value_passes(self):
        # Scenario: Each value passes
        # Fails when: the check script refuses `global.capture.proposals` set to `confirm`,
        # `direct` or `off`, as an unknown key, an unknown block or a wrong value
        for value in ("confirm", "direct", '"off"'):
            with self.subTest(value=value):
                code, lines = self.check_text(
                    repo_text_with_capture("  capture:\n    proposals: %s\n" % value))
                self.assertEqual(code, 0, "\n".join(lines))

    def test_the_key_is_absent(self):
        # Scenario: The key is absent
        # Fails when: the check script makes `global.capture` required, and fails on a file with
        # each required key and no `global.capture`
        # A guard, delivered early: the check script passes on such a file today, and the slice
        # keeps it so.
        text = repo_text("on")
        self.assertNotIn("capture", text)
        code, lines = self.check_text(text)
        self.assertEqual(code, 0, "\n".join(lines))

    def test_another_value_fails_and_names_the_key_and_the_three_values(self):
        # Scenario: Another value
        # Fails when: `global.capture.proposals: sometimes` passes, or no line names the key
        # with `confirm`, `direct` and `off`
        self.assert_fails_naming(repo_text_with_capture("  capture:\n    proposals: sometimes\n"),
                                 CAPTURE_KEY, *CAPTURE_VALUES)

    def test_another_value_is_refused_for_the_value_not_for_the_key(self):
        # Scenario: Another value
        # Fails when: the check script refuses `global.capture.proposals: sometimes` with no
        # line that names the three values it accepts, so that the key itself goes unknown
        # The one finding of the file names the full key and the three values on one line: a
        # finding that names only `global.capture` as an unknown key does not hold it.
        code, lines = self.check_text(
            repo_text_with_capture("  capture:\n    proposals: sometimes\n"))
        shown = "\n".join(lines)
        self.assertEqual(code, 1, shown)
        self.assertEqual(len(lines), 1, "not one finding:\n%s" % shown)
        self.assertTrue(names(lines[0], CAPTURE_KEY), shown)
        for value in CAPTURE_VALUES:
            self.assertTrue(names(lines[0], value), "the finding does not name %s:\n%s"
                            % (value, shown))

    def test_another_key_under_capture_fails_and_names_it(self):
        # Scenario: Another key under capture
        # Fails when: `global.capture.transcripts: on` passes, or no line names
        # `global.capture.transcripts`
        self.assert_fails_naming(repo_text_with_capture("  capture:\n    transcripts: on\n"),
                                 "global.capture.transcripts")

    def test_another_key_beside_the_key_fails_and_names_it(self):
        # Scenario: Another key under capture
        # Fails when: a well-formed `proposals` lets another key under `global.capture` pass
        self.assert_fails_naming(
            repo_text_with_capture("  capture:\n    proposals: confirm\n    transcripts: on\n"),
            "global.capture.transcripts")

    def test_capture_that_is_no_mapping_is_refused_as_capture(self):
        # Scenario: Capture is no mapping
        # Fails when: `global.capture: on` passes, no line names `global.capture`, or the check
        # script refuses it as an unknown key of `global` in place of a `capture` that is not a
        # mapping
        # One finding, and it names `global.capture` with the word mapping, as the check script
        # words each block that is no mapping ("accepts a mapping of keys").
        code, lines = self.check_text(repo_text_with_capture("  capture: on\n"))
        shown = "\n".join(lines)
        self.assertEqual(code, 1, shown)
        self.assertEqual(len(lines), 1, "not one finding:\n%s" % shown)
        self.assertTrue(names(lines[0], "global.capture"), shown)
        self.assertRegex(lines[0], r"\bmapping\b")


class TestTheCaptureKeyIsListedAndTheWorkspaceFileWins(CheckConfigTestCase):
    """Requirement (project-config) The key is listed and the workspace file wins."""

    def test_the_key_is_in_the_list_as_optional_with_its_three_values(self):
        # Scenario: The key is in the list
        # Fails when: `--keys` has no line for `global.capture.proposals`, more than one, or a
        # line that does not say optional or leaves out one of the three values
        with tempfile.TemporaryDirectory() as tmp:
            code, output = run_keys(tmp)
        self.assertEqual(code, 0, output)
        found = [line for line in output.splitlines()
                 if line.strip() and key_of(line) == CAPTURE_KEY]
        self.assertEqual(len(found), 1, "not one line for %s:\n%s" % (CAPTURE_KEY, output))
        self.assertRegex(found[0], NOT_REQUIRED)
        for value in CAPTURE_VALUES:
            self.assertTrue(names(found[0], value), "the line does not name %s:\n%s"
                            % (value, found[0]))

    def test_the_workspace_file_states_the_key(self):
        # Scenario: The workspace file states the key
        # Fails when: a workspace file with `global.capture.proposals: direct` above a repo is
        # refused, or gets no line, or not one line, that names the key, `direct`, the file and
        # says that the workspace file wins
        text = ("version: %d\nglobal:\n  capture:\n    proposals: direct\nworkspace: {}\n"
                % current_version_of_script())
        with tempfile.TemporaryDirectory() as tmp:
            root, above = make_workspace(tmp, text, repo_text("on"))
            code, output = run_check(root)
        self.assertEqual(code, 0, output)
        assert_one_line_names(self, output, CAPTURE_KEY, "direct", above)
        line = [line for line in output.splitlines() if names(line, CAPTURE_KEY)][0]
        self.assertRegex(line, r"\bwins\b")


if __name__ == "__main__":
    unittest.main()
