"""Tests for skills/setup/check_config.py, run as a command on fixture repos.

Each fixture under maintainer/fixtures/check_config/ is the root of a repo that
holds one i2c.yaml. The expected values come from the change
project-config-and-setup: its spec of the project config and its design.

The tests of a linked worktree build their repos with git in a temporary folder: a
primary checkout, a linked worktree of it in another folder (`git worktree add`), and
the i2c.yaml of the workspace in the folder that holds the primary checkout.

The tests of fix slice S12 build a git submodule (`git submodule add`) and a repo made with
`git init --separate-git-dir` the same way. They run the lines of Find the run folder in
skills/grilling/RUN.md in those repos for `M`, the root of the checkout, whose folder above is
the folder that the owner gate reads, and run the check script with `--root` at that root.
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

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_CONFIG = REPO_ROOT / "skills" / "setup" / "check_config.py"
FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "check_config"


def run_check(root, env=None):
    """Run the check script on a repo root; return the exit code and all output."""
    result = subprocess.run(
        [sys.executable, str(CHECK_CONFIG), "--root", str(root)],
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

# The i2c.yaml of the folder that holds the primary checkout. Each holds a `workspace`
# block only, the one block that is read there.
# Scenario Another key in the block: a `workspace` block holds a `gates` key.
WORKSPACE_WITH_GATES = "workspace:\n  plannotator: on\n  gates:\n    plan: off\n"
# Plannotator is `on` or `off`: this value is neither (scenario Plannotator is no tool name).
WORKSPACE_WITH_MISSPELT_TOOL = "workspace:\n  plannotator: none\n"
# Scenario The workspace wins: a block that is well formed.
WORKSPACE_WELL_FORMED = "workspace:\n  plannotator: off\n"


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


class CheckConfigTestCase(unittest.TestCase):
    def assert_passes(self, fixture):
        code, output = run_check(FIXTURES / fixture)
        self.assertEqual(code, 0, output)
        return output

    def assert_fails_naming(self, root, key):
        code, output = run_check(root)
        self.assertEqual(code, 1, output)
        self.assertIn(key, output)
        self.assertIn("i2c.yaml", output)
        return output


class TestWellFormedFile(CheckConfigTestCase):
    def test_parts_and_gates_alone_pass(self):
        self.assert_passes("valid")

    def test_example_file_passes(self):
        # Task 1.3 and the Done when line of slice S1.
        self.assertTrue((REPO_ROOT / "examples" / "i2c.yaml").is_file(),
                        "examples/i2c.yaml is missing")
        code, output = run_check(REPO_ROOT / "examples")
        self.assertEqual(code, 0, output)


class TestNoFile(CheckConfigTestCase):
    def test_root_without_file_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            code, output = run_check(root)
        self.assertEqual(code, 2, output)


class TestTopLevelBlocks(CheckConfigTestCase):
    def test_a_sixth_block_fails_and_is_named(self):
        # Scenario: A sixth block.
        self.assert_fails_naming(FIXTURES / "sixth_block", "extras")


class TestRulesBlock(CheckConfigTestCase):
    def test_rules_text_is_refused(self):
        # Scenario: Text rules stay in the repo guide (the check).
        self.assert_fails_naming(FIXTURES / "rules_text", "rules.text")

    def test_an_added_rule_passes(self):
        # Scenario: An added rule (the check).
        self.assert_passes("added_rule")

    def test_a_section_of_the_projects_own_passes(self):
        # Scenario: A section of the project's own (the check).
        self.assert_passes("own_section")

    def test_a_key_with_a_typing_error_fails_and_is_named(self):
        # Scenario: A key with a typing error.
        self.assert_fails_naming(FIXTURES / "key_typo", "rules.pull_request.wordcap")

    def test_word_cap_that_is_no_number_fails(self):
        # Scenario: A wrong kind of value (design: word_cap is a number).
        self.assert_fails_naming(FIXTURES / "wrong_kind_word_cap",
                                 "rules.pull_request.word_cap")


class TestSwitches(CheckConfigTestCase):
    def test_a_missing_switch_fails_and_is_named(self):
        # Scenario: A switch is missing.
        self.assert_fails_naming(FIXTURES / "switch_missing", "parts.side_steps")

    def test_a_key_of_a_part_that_is_off_is_reported_and_passes(self):
        # Scenario: A switch disagrees with a value (the report).
        output = self.assert_passes("switch_disagrees")
        self.assertIn("commands.slice_check", output)

    def test_a_key_of_a_part_that_is_on_is_not_reported(self):
        # Scenario: A switch disagrees with a value: the report is for an off part only.
        output = self.assert_passes("switch_on_with_value")
        self.assertNotIn("commands.slice_check", output)


class TestCompactionHooksSwitch(CheckConfigTestCase):
    """Slice S2 of the change compaction-hooks: the optional switch `parts.compaction_hooks`.

    Requirement The switch of the compaction hooks is optional: `on` or `off`, not required,
    and an absent key means `on`. Each fixture `compaction_hooks_*` is fixture `valid`, or
    fixture `switch_missing` or `plannotator_missing`, with one `compaction_hooks` line added
    to its `parts` block.
    """

    KEY = "parts.compaction_hooks"

    def line_naming(self, output, key):
        """The one finding line that names `key`, or an empty text."""
        return next((l for l in output.splitlines() if key in l), "")

    def test_the_switch_absent_passes(self):
        # Scenario The switch of the compaction hooks is absent: each required key of the
        # `parts` block and no `parts.compaction_hooks`.
        text = (FIXTURES / "valid" / "i2c.yaml").read_text(encoding="utf-8")
        self.assertNotIn("compaction_hooks", text)
        self.assert_passes("valid")

    def test_the_switch_stated_off_passes(self):
        # Scenario The switch of the compaction hooks is stated: `parts.compaction_hooks: off`.
        output = self.assert_passes("compaction_hooks_off")
        self.assertNotIn(self.KEY, output)

    def test_the_switch_stated_on_passes(self):
        # Done when line of slice S2: the check script passes on a file with `on`.
        output = self.assert_passes("compaction_hooks_on")
        self.assertNotIn(self.KEY, output)

    def test_the_switch_with_another_value_fails_and_names_the_key(self):
        # Scenario The switch of the compaction hooks holds another value: `sometimes`.
        # The finding names the key and what it accepts, `on` or `off`; the key is known.
        output = self.assert_fails_naming(FIXTURES / "compaction_hooks_sometimes", self.KEY)
        line = self.line_naming(output, self.KEY)
        self.assertNotIn("not a known key", line, output)
        self.assertRegex(line, r"\bon\b", output)
        self.assertRegex(line, r"\boff\b", output)

    def test_a_missing_side_steps_still_fails_with_the_switch_stated(self):
        # Done when line of slice S2, and scenario A switch is missing: the file holds
        # `parts.compaction_hooks: on` and no `parts.side_steps`. Only the missing key is named.
        output = self.assert_fails_naming(FIXTURES / "compaction_hooks_side_steps_missing",
                                          "parts.side_steps")
        self.assertNotIn(self.KEY, output)

    def test_a_missing_plannotator_still_fails_with_the_switch_stated(self):
        # Done when line of slice S2, and scenario The switch of Plannotator is missing: the
        # file holds `parts.compaction_hooks: on` and no `parts.plannotator`.
        output = self.assert_fails_naming(FIXTURES / "compaction_hooks_plannotator_missing",
                                          "parts.plannotator")
        self.assertNotIn(self.KEY, output)

    def test_the_example_file_states_the_switch_on_and_passes(self):
        # Done when line of slice S2 and task 2.3: examples/i2c.yaml shows every key with its
        # default, so its `parts` block holds `compaction_hooks: on`, and the script passes on it.
        example = REPO_ROOT / "examples" / "i2c.yaml"
        parts = re.search(r"(?ms)^parts:\n(.*?)^\S", example.read_text(encoding="utf-8"))
        self.assertIsNotNone(parts, "no parts block in %s" % example)
        self.assertRegex(parts.group(1), r"(?m)^  compaction_hooks: on\s*(#.*)?$")
        code, output = run_check(example.parent)
        self.assertEqual(code, 0, output)


class TestRunLadderKeys(CheckConfigTestCase):
    """Slice S1 of the change run-ladder: parts.plannotator, the old keys and the agents block."""

    def line_naming(self, output, key):
        """The one finding line that names `key`, or an empty text."""
        return next((l for l in output.splitlines() if key in l), "")

    # Requirement One config file with six blocks

    def test_a_fresh_clone_file_with_six_blocks_passes(self):
        # Scenario A fresh clone: the file holds the switches, the gates, the commands, the
        # rules sections and the agents block, and the script needs no other file.
        self.assert_passes("fresh_clone")

    # Requirement The parts block holds one switch per optional part

    def test_the_switch_of_plannotator_missing_fails_and_is_named(self):
        # Scenario The switch of Plannotator is missing: every other key of `parts` is there.
        output = self.assert_fails_naming(FIXTURES / "plannotator_missing", "parts.plannotator")
        self.assertNotIn("parts.side_steps", output)

    # Requirement The old keys are refused

    def test_old_keys_of_the_parts_block_fail_and_name_the_new_keys_and_setup(self):
        # Scenario An old key of the parts block: review_tool and chief_of_staff.
        output = self.assert_fails_naming(FIXTURES / "old_parts_keys", "parts.plannotator")
        self.assertIn("agents.autonomy", output)
        self.assertIn("/idea-to-code:setup", output)
        review = self.line_naming(output, "parts.review_tool")
        chief = self.line_naming(output, "parts.chief_of_staff")
        self.assertIn("parts.plannotator", review, output)
        self.assertIn("/idea-to-code:setup", review, output)
        self.assertIn("agents.autonomy", chief, output)
        self.assertIn("/idea-to-code:setup", chief, output)

    def test_an_old_key_of_the_workspace_block_in_the_workspace_file_fails(self):
        # Scenario An old key of the workspace block: the file of the workspace holds
        # `review_tool: plannotator`; the finding names that file and `workspace.plannotator`.
        text = "workspace:\n  review_tool: plannotator\n"
        with tempfile.TemporaryDirectory() as tmp:
            _, linked = make_checkouts(tmp, text)
            code, output = run_check(linked, env=git_env())
        self.assertEqual(code, 1, output)
        lines = [l for l in output.splitlines()
                 if "workspace.plannotator" in l and WORKSPACE_FILE in l]
        self.assertTrue(lines, output)
        self.assertIn("/idea-to-code:setup", " ".join(lines), output)

    def test_an_old_key_of_the_workspace_block_in_the_repo_file_fails(self):
        # Scenario An old key of the workspace block: `workspace.review_tool` in the file.
        output = self.assert_fails_naming(FIXTURES / "old_workspace_key", "workspace.plannotator")
        self.assertIn("/idea-to-code:setup", output)

    # Requirement Plannotator is one switch

    def test_plannotator_that_is_no_switch_fails_and_names_on_and_off(self):
        # Scenario Plannotator is no tool name: `parts.plannotator: none`.
        output = self.assert_fails_naming(FIXTURES / "plannotator_none", "parts.plannotator")
        line = self.line_naming(output, "parts.plannotator")
        self.assertRegex(line, r"\bon\b")
        self.assertRegex(line, r"\boff\b")

    # Requirement A workspace may override the switch of Plannotator

    # Requirement The agents block is optional

    def test_a_default_autonomy_of_run_passes(self):
        # Scenario The project sets a default autonomy.
        self.assert_passes("agents_autonomy_run")

    def test_an_autonomy_that_is_none_of_the_three_fails_and_names_them(self):
        # Scenario A value that is no autonomy: `agents.autonomy: gate`.
        output = self.assert_fails_naming(FIXTURES / "agents_autonomy_gate", "agents.autonomy")
        line = self.line_naming(output, "agents.autonomy")
        for value in ("step", "run", "chief"):
            self.assertRegex(line, r"\b%s\b" % value)

    def test_one_model_and_no_autonomy_passes(self):
        # Scenario One model and no autonomy: only `agents.models.large`.
        self.assert_passes("agents_model_large")

    def test_an_unknown_size_fails_and_is_named(self):
        # Scenario An unknown size: `agents.models.huge`.
        self.assert_fails_naming(FIXTURES / "agents_model_huge", "agents.models.huge")

    def test_another_key_in_the_agents_block_fails_and_is_named(self):
        # Requirement The agents block is optional: "fail and name the key on any other key".
        self.assert_fails_naming(FIXTURES / "agents_other_key", "agents.speed")

    # Requirement Chief with Plannotator off is reported

    def test_chief_with_plannotator_off_passes_and_is_reported_as_run(self):
        # Scenario Chief with Plannotator off.
        output = self.assert_passes("chief_plannotator_off")
        line = self.line_naming(output, "agents.autonomy")
        self.assertRegex(line, r"\bchief\b", output)
        self.assertRegex(line, r"\bacts as run\b", output)

    def test_chief_with_plannotator_on_is_not_reported(self):
        # Same scenario: the report is for Plannotator off only.
        output = self.assert_passes("chief_plannotator_on")
        self.assertNotIn("acts as run", output)

    # Requirement An absent key keeps its default

    def test_no_word_cap_in_the_file_passes(self):
        # Scenario No word cap in the file: a `rules.pull_request` with no `word_cap` is
        # well formed; the default of 250 is the pull request skill's, not the file's.
        self.assert_passes("no_word_cap")

    # Done when line of slice S1: the example file and the repo

    def assert_new_keys_only(self, path):
        text = path.read_text(encoding="utf-8")
        self.assertNotIn("review_tool", text)
        self.assertNotIn("chief_of_staff", text)
        self.assertRegex(text, r"(?m)^  plannotator:", "no parts.plannotator in %s" % path)

    def test_the_example_file_passes_and_holds_the_new_keys(self):
        example = REPO_ROOT / "examples" / "i2c.yaml"
        self.assert_new_keys_only(example)
        self.assertRegex(example.read_text(encoding="utf-8"), r"(?m)^agents:")
        code, output = run_check(example.parent)
        self.assertEqual(code, 0, output)

    def test_the_repo_file_passes_and_holds_the_new_keys(self):
        self.assert_new_keys_only(REPO_ROOT / "i2c.yaml")
        code, output = run_check(REPO_ROOT)
        self.assertEqual(code, 0, output)


# The text tests of the setup skill (mending the old keys) are in test_setup_choices.py.


class TestGlossarySwitchOff(CheckConfigTestCase):
    """Scenario A switch disagrees with a value, for the part glossary and decision records.

    Fixture `glossary_off_decision_keys`: `parts.glossary_and_decision_records` is `off`
    and every key of `rules.decision_records` is set. Only the capture of the
    domain-modeling skill reads `decision_home`, `cross_repo_decisions` and
    `term_backing`; other skills still read `adr_folder`, so the switch leaves it read.
    """

    FIXTURE = "glossary_off_decision_keys"
    SWITCH = "because parts.glossary_and_decision_records is off"

    def report_lines(self, output, dotted):
        """The lines that report the key `dotted` itself as not read."""
        pattern = re.compile(r": %s: not read, " % re.escape(dotted))
        return [line for line in output.splitlines() if pattern.search(line)]

    def test_guard_the_check_passes(self):
        # Guard: exit 0 holds today; a key of a part that is off never fails the check.
        self.assert_passes(self.FIXTURE)

    def test_the_keys_of_the_capture_are_reported_as_not_read(self):
        output = self.assert_passes(self.FIXTURE)
        for key in ("decision_home", "cross_repo_decisions", "term_backing"):
            dotted = "rules.decision_records." + key
            lines = self.report_lines(output, dotted)
            self.assertEqual(len(lines), 1, "%s is not reported once:\n%s" % (dotted, output))
            self.assertIn(self.SWITCH, lines[0])
            self.assertIn("i2c.yaml", lines[0])

    def test_the_block_as_a_whole_is_not_reported(self):
        output = self.assert_passes(self.FIXTURE)
        self.assertEqual(self.report_lines(output, "rules.decision_records"), [], output)

    def test_guard_the_adr_folder_is_not_reported(self):
        # Guard: holds today, as only the block as a whole is reported; it keeps the
        # narrowed entry from taking in `adr_folder`, which other skills still read.
        output = self.assert_passes(self.FIXTURE)
        self.assertNotIn("rules.decision_records.adr_folder", output)


class TestGates(CheckConfigTestCase):
    def test_a_wrong_kind_of_value_names_the_key_and_the_values(self):
        # Scenario: A wrong kind of value.
        # Design: one line per finding, with the file, the key and what it accepts.
        output = self.assert_fails_naming(FIXTURES / "wrong_kind_gate", "gates.plan")
        lines = [line for line in output.splitlines() if "gates.plan" in line]
        self.assertTrue(
            any(re.search(r"\bon\b", line) and re.search(r"\boff\b", line)
                for line in lines),
            output,
        )

    def test_yaml_true_and_false_pass_for_a_gate(self):
        # Design: the script also accepts the YAML values true and false for on and off.
        self.assert_passes("gate_true_false")


class TestWorkspaceBlock(CheckConfigTestCase):
    def test_another_key_in_the_block_fails_and_is_named(self):
        # Scenario: Another key in the block (the block in the repo's own file).
        self.assert_fails_naming(FIXTURES / "workspace_other_key", "workspace.gates")

    def test_another_key_in_the_block_one_folder_above_fails(self):
        # Scenario: Another key in the block (the file in the folder above the root).
        self.assert_fails_naming(FIXTURES / "workspace_above_other_key" / "repo",
                                 "workspace.gates")


class TestWorkspaceBlockAndLinkedWorktree(CheckConfigTestCase):
    """Requirement A workspace may override the switch of Plannotator: the owner gate reads the
    `workspace` block of the i2c.yaml in the folder that holds the main (primary) checkout
    of the repo, and the check script fails on any other key in that block. A step command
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
        # Scenario: A wrong kind of value, in the block that the owner gate reads: the
        # script names the key and the values that it accepts.
        with tempfile.TemporaryDirectory() as tmp:
            _, linked = make_checkouts(tmp, WORKSPACE_WITH_MISSPELT_TOOL)
            lines = self.assert_fails_on_the_workspace_file(linked, "workspace.plannotator")
        self.assertTrue(
            any(re.search(r"\bon\b", line) and re.search(r"\boff\b", line)
                for line in lines),
            lines,
        )

    def test_guard_the_block_is_checked_from_the_primary_checkout(self):
        # Guard: from the primary checkout, the script reads the same file as today.
        cases = [(WORKSPACE_WITH_GATES, "workspace.gates"),
                 (WORKSPACE_WITH_MISSPELT_TOOL, "workspace.plannotator")]
        for text, key in cases:
            with self.subTest(key=key), tempfile.TemporaryDirectory() as tmp:
                primary, _ = make_checkouts(tmp, text)
                self.assert_fails_on_the_workspace_file(primary, key)

    def test_guard_a_well_formed_block_passes_from_both_checkouts(self):
        # Guard, scenario The workspace wins: the file of the workspace holds its block
        # and no other key, and the script reads no other key of that file.
        with tempfile.TemporaryDirectory() as tmp:
            for name, root in zip(("primary", "linked"),
                                  make_checkouts(tmp, WORKSPACE_WELL_FORMED)):
                with self.subTest(root=name):
                    code, output = run_check(root, env=git_env())
                    self.assertEqual(code, 0, output)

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

# Scenario The workspace wins: the repo says `off`, the file of the workspace `on`.
WORKSPACE_PLANNOTATOR = "workspace:\n  plannotator: on\n"


def repo_text(plannotator):
    """The i2c.yaml of fixture `valid`, with its `parts.plannotator` set to the given value."""
    text = (FIXTURES / "valid" / "i2c.yaml").read_text(encoding="utf-8")
    old = "  plannotator: on\n"
    assert old in text, "fixture valid no longer sets parts.plannotator: on"
    return text.replace(old, "  plannotator: %s\n" % plannotator)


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
        # Scenario The workspace wins: the repo's i2c.yaml holds `parts.plannotator: off`,
        # the i2c.yaml one folder above holds `workspace.plannotator: on`. The gate
        # reads the file in the folder above `M`, so that file must be the one of the
        # workspace, and the check script, called with `M` as its root, passes on it.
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


class TestCheckScriptFromSubmoduleAndSeparateGitDir(CheckConfigTestCase):
    """Fix slice S12, task 12.1: the check script, run with the root of a submodule or of a
    repo made with `--separate-git-dir`, checks the `workspace` block of the i2c.yaml in the
    folder above that root."""

    assert_fails_on_the_workspace_file = (
        TestWorkspaceBlockAndLinkedWorktree.assert_fails_on_the_workspace_file)

    def roots(self, tmp, workspace_text):
        _, sub = make_submodule(Path(tmp) / "a", workspace_text, repo_text("on"))
        checkout, _ = make_separate_git_dir(Path(tmp) / "b", workspace_text,
                                            repo_text("on"))
        return [("submodule", sub), ("separate-git-dir", checkout)]

    def test_guard_another_key_in_the_block_fails_from_both_roots(self):
        # Guard, scenario Another key in the block, in a submodule and in a repo made with
        # `--separate-git-dir`: the script already reads the folder above the root there.
        with tempfile.TemporaryDirectory() as tmp:
            for name, root in self.roots(tmp, WORKSPACE_WITH_GATES):
                with self.subTest(repo=name):
                    self.assert_fails_on_the_workspace_file(root, "workspace.gates")

    def test_guard_the_workspace_wins_block_passes_from_both_roots(self):
        # Guard, scenario The workspace wins, in a submodule and in a repo made with
        # `--separate-git-dir`: a block that holds only `plannotator` passes.
        with tempfile.TemporaryDirectory() as tmp:
            for name, root in self.roots(tmp, WORKSPACE_PLANNOTATOR):
                with self.subTest(repo=name):
                    code, output = run_check(root, env=git_env())
                    self.assertEqual(code, 0, output)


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
        # Scenario The workspace wins: the repo's i2c.yaml holds `parts.plannotator: off`, the
        # i2c.yaml one folder above `sub` holds `workspace.plannotator: on`. The gate
        # reads the file in the folder above `M`, so from `<lw>` that file must be the one of
        # the workspace, and the check script, called with `<lw>` as its root, passes on it.
        with tempfile.TemporaryDirectory() as tmp:
            workspace, sub, linked = make_submodule_linked_worktree(
                tmp, WORKSPACE_PLANNOTATOR, repo_text("off"))
            m = run_folder_root(linked, sub)
            self.assertEqual(m.parent / "i2c.yaml", workspace / "i2c.yaml",
                             "the owner gate would read the folder above %s" % m)
            self.assertIn("plannotator: off", (m / "i2c.yaml").read_text(encoding="utf-8"))
            code, output = run_check(linked, env=git_env())
            self.assertEqual(code, 0, output)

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
        # documented next step (mkdir -p, then ledger.py event --event started) makes the run
        # folder hold run.yaml; the checkout stays clean.
        path = run_folder_of(self.primary, self.home)
        self.assertEqual(path, self.new_place(self.primary))
        env = git_env()
        env["HOME"] = str(self.home)
        path.mkdir(parents=True, exist_ok=True)
        done = subprocess.run([sys.executable, str(REPO_ROOT / "skills" / "ledger" / "ledger.py"),
                               "event", "--run", str(path), "--step", "idea",
                               "--event", "started"],
                              cwd=self.primary, env=env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue((path / "run.yaml").is_file())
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


class TestNoSkillNamesTheOldPlace(unittest.TestCase):
    # Only skills/grilling/RUN.md may name the old place, and only where the text is about
    # bringing a run folder over from it. Decided by words, never by a variable name: the
    # section heading, the sentence around the path, the comment of a shell line, or, for a
    # shell line in a fenced block, the sentence just before the block, says "old", "before the
    # update", "brought" or "bring".
    OLD_PLACE_FILE = Path("skills") / "grilling" / "RUN.md"
    OLD_PLACE_WORDS = re.compile(
        r"\bold place\b|\bold runs?\b|before the update|\bbrought\b|\bbring\b|\bbrings\b", re.I)
    PATTERN = re.compile(r"\.i2c/(runs|research)(?![\w-])")
    HOME_PREFIX = re.compile(r"(~|<home>|\$HOME|\$\{HOME\})/$")

    @classmethod
    def sentence_has_words(cls, line, match):
        starts = [m.end() for m in re.finditer(r"[.!?:]\s", line[:match.start()])]
        start = starts[-1] if starts else 0
        end_match = re.search(r"[.!?:]\s|[.!?:]$", line[match.end():])
        end = match.end() + end_match.start() if end_match else len(line)
        return bool(cls.OLD_PLACE_WORDS.search(line[start:end]))

    def hits_of(self, relative, text):
        hits = []
        heading = ""
        in_block = False
        block_intro = ""
        last_prose = ""
        for number, line in enumerate(text.splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_block = not in_block
                if in_block:
                    block_intro = last_prose
                continue
            if not in_block:
                if line.startswith("#"):
                    heading = line
                if line.strip():
                    last_prose = line
            for match in self.PATTERN.finditer(line):
                if self.HOME_PREFIX.search(line[:match.start()]):
                    continue
                if relative == self.OLD_PLACE_FILE:
                    if self.OLD_PLACE_WORDS.search(heading):
                        continue
                    if in_block:
                        if (self.OLD_PLACE_WORDS.search(block_intro)
                                or ("#" in line and self.OLD_PLACE_WORDS.search(line.split("#", 1)[1]))):
                            continue
                    elif self.sentence_has_words(line, match):
                        continue
                hits.append("%s:%d: %s" % (relative, number, line.strip()))
        return hits

    def test_no_skill_file_names_the_run_folder_under_the_checkout(self):
        # Task 2.4: no file under skills/ names `.i2c/runs` or `.i2c/research` as a place under
        # the checkout, with or without a trailing slash. A path under the home folder
        # (`~/.i2c/`, `<home>/.i2c/`, `$HOME/.i2c/`) is the new place and passes.
        hits = []
        for path in sorted((REPO_ROOT / "skills").rglob("*")):
            if not path.is_file():
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            hits += self.hits_of(path.relative_to(REPO_ROOT), text)
        self.assertEqual(hits, [], "skill text names the old place:\n" + "\n".join(hits))

    def test_the_old_place_is_named_only_as_the_place_to_bring_a_run_over_from(self):
        # Guard of the scan and of the allowance.
        def hits(text, relative=self.OLD_PLACE_FILE):
            return self.hits_of(relative, text)
        other = Path("skills") / "research" / "SKILL.md"
        self.assertTrue(hits('mkdir -p "$M/.i2c/research"', other))
        self.assertTrue(hits('ls "$M/.i2c/runs"', other))
        self.assertFalse(hits('ls "$HOME/.i2c/runs"', other))
        self.assertTrue(hits('echo "Run folder: $M/.i2c/runs/<name>"'))
        self.assertTrue(hits("The run folder is `$M/.i2c/runs/<name>`. An old run is brought over."))
        self.assertTrue(hits("A run is brought over. Use `$M/.i2c/runs/<name>` as the run folder."))
        self.assertFalse(hits("A run at the old place `.i2c/runs/<name>/` is brought over."))
        # The word `old` alone does not allow the path: RUN.md, the rename of the run folder.
        self.assertTrue(hits("Done when the run folder is `.i2c/runs/<change>/`, and no folder of "
                             "the old name is left."))
        self.assertTrue(hits("## The rename at the write stage\n\nThe old name goes. The folder is "
                             "`.i2c/runs/<change>/`.\n"))
        # A shell line in the block that brings an old run over: any variable name passes.
        block = "To bring an old run over, run:\n\n```sh\n%s\n```\n"
        self.assertFalse(hits(block % '[ -d "$M/.i2c/runs/<name>" ] && mv "$M/.i2c/runs/<name>" "$R"'))
        self.assertFalse(hits(block % 'O="$M/.i2c/runs/<name>"'))
        # The same line in a block that is not about the old place fails, and so does a file
        # other than RUN.md.
        self.assertTrue(hits("Run these lines:\n\n```sh\n"
                             'mv "$M/.i2c/runs/<name>" "$R"\n```\n'))
        self.assertTrue(hits(block % 'mv "$M/.i2c/runs/<name>" "$R"', other))
        # A section about the old place passes; another section does not.
        self.assertFalse(hits("## Bring an old run over\n\nThe folder is `.i2c/runs/<name>/`.\n"))
        self.assertTrue(hits("## The layout\n\nThe folder is `.i2c/runs/<name>/`.\n"))


if __name__ == "__main__":
    unittest.main()
