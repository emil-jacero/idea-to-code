"""Tests for skills/setup/migrate_config.py, run as a command on old example files.

Each fixture under maintainer/fixtures/migrate_config/ is the root of a repo that holds one
i2c.yaml of the old form. Each passes the check script of release 0.7.0, apart from
`older_keys`: it holds `parts.review_tool` and `parts.chief_of_staff`, which release 0.7.0
refuses, and it passes the check script of release 0.5.0. The two workspace files,
`workspace_only` and `workspace_agents`, are files above a repo: the check script of release
0.7.0 reads them for the repo below, and accepts them there. The tests of an old file that
misses a switch write their file from `every_part_off`: no release accepts such a file. A test
copies a fixture into a temporary folder, runs the program on the copy, and reads the exit code,
the output and the bytes of the file. The check script of the kit judges each migrated file.

The change wider-research-rule raised the current version to 3 (its delta spec of the config
migration: The third step changes only the line of the version). Its fixtures version_2 and
version_2_comments are files of version 2 that pass the check script of release 0.10.0.

The change workspace raised the current version to 4 (its delta spec of the config migration:
The step to version 4). Its fixtures version_3, version_3_comments and workspace_version_3 are
files of version 3 that pass the check script of release 0.11.0; workspace_version_3 is a
workspace file that holds `workspace: {}`.

Slice S2 of the change workspace gave the program the options `--kind`, `--keep-openspec` and
`--yes`. Its fixture workspace_set_up_as_repo copies what an earlier setup wrote into a
workspace (evidence/01-workspace-inventory of the change, workspace A): an `i2c.yaml` of the old
form, `openspec/` with its config and `verify.md`, the twelve folders `openspec-*` and the file
`.openspec-target` under `.agents/skills/`, the same twelve folders under `.claude/skills/`,
`.claude/settings.json`, an `AGENTS.md` with the build line, the verify line, a line of the
owner's own and `## Text rules`, and a `CLAUDE.md` with the line `@AGENTS.md`. Each folder
`openspec-*` holds a `README.md` in place of the `SKILL.md` of a generated skill, so that no
harness finds a skill in the fixture; the cleanup removes the folder whole, whatever it holds.
The child folder `orders-service` stands for a repo below the workspace, with its own guide and
`openspec/`: nothing of it is on the list. Its fixture workspace_file_in_repo is a workspace file
of version 4 that names its store, in the folder of a repo. The expected values come from the
delta spec config-migration of the change and the block "The migration program" of the
interface sheet in its design.

The change build-stages-and-tests raised the current version to 5 (its delta spec of the config
migration: The fifth step changes only the line of the version, and the block "The migration
step to version 5" of the interface sheet in its design). Its fixtures version_4,
version_4_comments and workspace_version_4 are files of version 4 that pass the check script as
the change workspace left it; workspace_version_4 is a workspace file that names its store. The
fixture version_4_comments holds two comment lines above `version: 4`, a comment on the line of
`global.plannotator` and of `repo.gates.plan`, and a comment line between the blocks `global` and
`repo`. Git keeps it with Unix line ends; the test of Windows line ends writes a copy of it with
`\\r\\n` at each line end, so that no setting of git changes the bytes that the test compares.

The change tracking-item raised the current version to 6 (its delta spec of the config migration:
The step to version 6, and the block "The migration program" of the interface sheet in its
design: the step changes no key and needs no value, `--kind workspace` moves `repo.tracker` to
`workspace.tracker`, and `--kind repo` moves it back, each printed as a move). Its fixtures
version_5 and workspace_version_5 are files of version 5 that pass the check script as the
change build-stages-and-tests left it. version_5 is a repo file with a store, a tracker, keys
that version 5 added, a comment line above `version: 5`, comments on the lines of two keys and a
comment line between the blocks; workspace_version_5 is a workspace file that names its store,
with a comment line above `version: 5` and a comment on the line of `global.plannotator`.

The change verify-passes-and-findings raised the current version to 7 (its delta spec of the
config migration: The step to version 7, and the block "The config check and the migration" of
the interface sheet in its design: on a file of version 6, exit 0, and the file differs only in
the digit of the line of the version; the step needs no `--set` value). Its fixtures version_6 and
workspace_version_6 are files of version 6 that pass the check script as the change
tracking-item left it. version_6 is a repo file with a store, a tracker, keys that version 5
added, a comment line above `version: 6`, comments on the lines of two keys and a comment line
between the blocks; workspace_version_6 is a workspace file that names its store and its
tracker, the key that version 6 added, with a comment line above `version: 6` and a comment on
the line of `global.plannotator`.

The change context-reconcile raised the current version to 8 (its delta spec of the config
migration: The capture step changes only the line of the version). The tests here read the
current version from `CURRENT_VERSION` of the check script, so that a later step changes no test
that means the current version; a test of one step keeps the number of that step.

The expected values come from the change config-form: its delta spec of the config migration,
and the table "What the first step does with each key" in its design. The command line and the
exit codes come from the design, "A program migrates the file, and a guide holds the rest".
The words of the report are not fixed: a test looks for the keys, the values and the words
that a scenario names, not for the form of a line.
"""

import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MIGRATE_CONFIG = REPO_ROOT / "skills" / "setup" / "migrate_config.py"
CHECK_CONFIG = REPO_ROOT / "skills" / "setup" / "check_config.py"
FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "migrate_config"
CHECK_FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "check_config"


def load_check_script():
    """The check script as a module, for its loader of the config file."""
    spec = importlib.util.spec_from_file_location("check_config_for_migrate_tests", CHECK_CONFIG)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CHECK_SCRIPT = load_check_script()
YAML = CHECK_SCRIPT.load_yaml_module()
LOADER = CHECK_SCRIPT.make_loader(YAML)

# The two values that the first step can need, with the values that the tests give.
STORE = "platform-enhancements"
PLACE = "example-org/.github"
SET_BOTH = ["--set", "repo.openspec_store=%s" % STORE, "--set", "repo.tracker.place=%s" % PLACE]

# The fixtures that need no value: the program migrates each with no `--set`.
NO_VALUE_FIXTURES = ["every_part_off", "older_keys", "many_repos", "comments",
                     "adr_folder_missing", "workspace_only", "glossary_off_decision_rules",
                     "release_rules_off", "adr_folder_default", "adr_folder_below_docs",
                     "adr_folder_one_word", "workspace_agents"]

# The current version, as the check script holds it: 8 since the change context-reconcile (delta
# spec config-migration: scenarios A file from before the version, A workspace file, A file of
# version 1 to A file of version 6, and A file of the version before). A file from before the
# version goes through every step and ends at it.
CURRENT_VERSION = CHECK_SCRIPT.CURRENT_VERSION
CURRENT_LINE = "version: %d" % CURRENT_VERSION
# The words of a line of the output that names the current version.
CURRENT_WORDS = re.compile(r"\bversion %d\b" % CURRENT_VERSION)

# A file of a version above the current one.
AHEAD_TEXT = "version: %d\n" % (CURRENT_VERSION + 1) + """global:
  plannotator: on
repo:
  specs: on
  side_steps: on
  gates:
    plan: on
    result: on
"""

# The texts of the fixture every_part_off, word for word.
MERGE_WITH_MARKS = "The owner merges: run `gh pr merge --squash` and say \"done\"."
SLICE_CHECK = "make slice-check --all"
RELEASES = "A feat cuts a minor release, and a fix cuts a patch release."
TRACKING_OFF = "Work items live as issues in the repo of the team."

# The three rules of the fixture glossary_off_decision_rules that the old switch
# parts.glossary_and_decision_records covers, word for word.
DECISION_RULES = {
    "decision_home": "`docs/decisions.md`: one entry per decision, the newest last.",
    "cross_repo_decisions": "A decision that binds several repos is not written into this repo. "
                            "Name it to the owner as an open next step.",
    "term_backing": "A term of the glossary links the decision that settled it.",
}
GLOSSARY_OFF = "glossary_and_decision_records: off"
GLOSSARY_ON = "glossary_and_decision_records: on"

# The rules of the fixture release_rules_off, word for word. The first three are the values of
# the old switch parts.commit_type_releases (OFF_KEYS of the check script of release 0.7.0).
# The other three are no values of that part: the old script read them with the switch off.
RELEASE_PART_RULES = {
    "releases": RELEASES,
    "title_check": "A check of the pull request reads its title as a commit title.",
    "typing": "The type of the squash commit picks the release.",
}
RELEASE_OTHER_RULES = {
    "release_tool": "release-please, run by the workflow of the repo.",
    "squash_commit": "The squash commit takes the title of the pull request.",
    "tags": "Only the release tool creates tags.",
}
RELEASES_OFF = "commit_type_releases: off"
RELEASES_ON = "commit_type_releases: on"

# The fixture every_part_off after the first step, by the table of the design. Its store and
# its tracker are off, so its sentence on tracking is removed (third fix round), and its empty
# rules.own stays empty.
EVERY_PART_OFF_MIGRATED = {
    "version": CURRENT_VERSION,
    "global": {"plannotator": False},
    "repo": {
        "specs": False,
        "side_steps": True,
        "gates": {"plan": True, "result": False},
        "commands": {
            "check": "make check",
            "test": "make test",
            "test_files": ["**/*_test.go", "tests/**/*.py"],
        },
        "rules": {
            "commit": {"types": ["feat", "fix", "docs"]},
            "release": {"tags": "Only the release tool creates tags."},
            "merge": MERGE_WITH_MARKS,
            "written_standards": ["docs/style.md"],
            "own": {},
        },
    },
}

# The fixture every_part_on after the first step, with the two values given.
EVERY_PART_ON_MIGRATED = {
    "version": CURRENT_VERSION,
    "global": {
        "plannotator": True,
        "compaction_hooks": True,
        "autonomy": "run",
        "models": {"small": "haiku", "medium": "sonnet", "large": "opus"},
    },
    "repo": {
        "specs": True,
        "glossary": "GLOSSARY.md",
        "adr_folder": "adr/",
        "openspec_store": STORE,
        "tracker": {"kind": "issues", "place": PLACE},
        "side_steps": True,
        "gates": {"plan": True, "result": True},
        "commands": {
            "check": "make check",
            "test": "make test",
            "test_files": ["**/*_test.go"],
            "slice_check": "make slice-check",
            "test_check": "make test-check",
        },
        "rules": {
            "release": {"releases": RELEASES},
            "pull_request": {"word_cap": 300},
            "decision_records": {
                "decision_home": "`docs/decisions.md`: one entry per decision, the newest last.",
            },
            "own": {"tracking": "The store holds the enhancements, and the issues hold the bugs."},
        },
    },
}


def run_migrate(root, *args):
    """Run the migration program on a folder; return the exit code and all output."""
    result = subprocess.run(
        [sys.executable, str(MIGRATE_CONFIG), "--root", str(root), *args],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
    )
    return result.returncode, result.stdout + result.stderr


def run_check(root):
    """Run the check script of the kit on a folder; return the exit code and all output."""
    result = subprocess.run(
        [sys.executable, str(CHECK_CONFIG), "--root", str(root)],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
    )
    return result.returncode, result.stdout + result.stderr


def read_config(path):
    """Read a config file with the loader of the check script."""
    return YAML.load(path.read_text(encoding="utf-8"), Loader=LOADER)


def names(line, word):
    """True when the line names `word` as a whole word or a whole dotted key."""
    return re.search(r"(?<![\w.])%s(?![\w])" % re.escape(word), line) is not None


def lines_naming(output, *words):
    """The lines of the output that name each of `words`."""
    return [line for line in output.splitlines() if all(names(line, word) for word in words)]


class MigrateTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def copy_fixture(self, name):
        """Copy a fixture into the temporary folder; return its root."""
        root = Path(self.tmp.name) / name
        shutil.copytree(FIXTURES / name, root)
        return root

    def config(self, root):
        return root / "i2c.yaml"

    def copy_with(self, name, old, new):
        """Copy a fixture and replace one text of its file; return its root."""
        root = self.copy_fixture(name)
        path = self.config(root)
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")
        return root

    def migrate(self, name, *args):
        """Copy a fixture and migrate it; on exit 0 return its root and the output."""
        root = self.copy_fixture(name)
        code, output = run_migrate(root, *args)
        self.assertEqual(code, 0, output)
        return root, output

    def assert_check_passes(self, root):
        code, output = run_check(root)
        self.assertEqual(code, 0, "the check script fails on the migrated file:\n%s\n%s"
                         % (output, self.config(root).read_text(encoding="utf-8")))

    def assert_unchanged(self, root, before):
        self.assertEqual(self.config(root).read_bytes(), before, "the program changed the file")

    def assert_move(self, output, old, new):
        self.assertTrue(lines_naming(output, old, new),
                        "no line names %s with %s:\n%s" % (old, new, output))

    def assert_removed(self, output, old):
        self.assertTrue(lines_naming(output, old, "removed"),
                        "no line names %s as removed:\n%s" % (old, output))


# Requirement A migration program takes a config file to the current version.


class TestAProgramTakesAFileToTheCurrentVersion(MigrateTestCase):
    """Requirement A migration program takes a config file to the current version."""

    def test_a_file_from_before_the_version_gets_version_global_and_repo(self):
        # Scenario: A file from before the version
        # Fails when: a file of the old form ends at version 6, below the current version,
        # or misses the block `global` or `repo`
        # The blocks `parts` and `gates`, no value needed.
        root, _ = self.migrate("every_part_off")
        data = read_config(self.config(root))
        self.assertEqual(sorted(data), ["global", "repo", "version"])
        self.assertEqual(data["version"], CURRENT_VERSION)
        self.assertEqual(self.config(root).read_text(encoding="utf-8").splitlines()[0],
                         CURRENT_LINE)

    def test_the_check_script_passes_on_a_file_from_before_the_version(self):
        # Scenario A file from before the version: the check script passes on it.
        root, _ = self.migrate("every_part_off")
        self.assert_check_passes(root)

    def test_no_config_file_exits_2_and_names_the_file(self):
        # Scenario No config file.
        root = Path(self.tmp.name) / "empty"
        root.mkdir()
        code, output = run_migrate(root)
        self.assertEqual(code, 2, output)
        self.assertIn("i2c.yaml", output)

    def test_a_file_that_is_ahead_exits_1_writes_nothing_and_names_the_update(self):
        # Scenario: A file that is ahead
        # Fails when: a file one version above the current version is written or migrated
        # down, or the output does not name the update of the plugin
        root = Path(self.tmp.name) / "ahead"
        root.mkdir()
        self.config(root).write_text(AHEAD_TEXT, encoding="utf-8")
        before = self.config(root).read_bytes()
        code, output = run_migrate(root)
        self.assertEqual(code, 1, output)
        self.assert_unchanged(root, before)
        self.assertTrue(lines_naming(output, "update", "plugin"),
                        "no line names the update of the plugin:\n%s" % output)


# Requirement The program writes the whole file or nothing.


class TestTheProgramWritesTheWholeFileOrNothing(MigrateTestCase):
    """Requirement The program writes the whole file or nothing."""

    def test_a_value_is_needed_exits_3_and_names_the_store(self):
        # Scenario A value is needed: `parts.enhancement_store: on` and no `--set`.
        root = self.copy_fixture("store_on")
        before = self.config(root).read_bytes()
        code, output = run_migrate(root)
        self.assertEqual(code, 3, output)
        self.assert_unchanged(root, before)
        self.assertTrue(lines_naming(output, "repo.openspec_store"),
                        "the output does not name repo.openspec_store:\n%s" % output)

    def test_the_value_is_given_and_the_file_holds_it(self):
        # Scenario The value is given: `--set repo.openspec_store=platform-enhancements`.
        root, _ = self.migrate("store_on", "--set", "repo.openspec_store=%s" % STORE)
        self.assertEqual(read_config(self.config(root))["repo"]["openspec_store"], STORE)

    def test_the_check_script_passes_when_the_value_is_given(self):
        # Scenario The value is given: the check script passes on the file.
        root, _ = self.migrate("store_on", "--set", "repo.openspec_store=%s" % STORE)
        self.assert_check_passes(root)

    def test_a_given_value_of_the_wrong_kind_writes_nothing_and_names_the_key(self):
        # Scenario A given value of the wrong kind: an empty value is no id of a store.
        root = self.copy_fixture("store_on")
        before = self.config(root).read_bytes()
        code, output = run_migrate(root, "--set", "repo.openspec_store=")
        self.assertEqual(code, 1, output)
        self.assert_unchanged(root, before)
        self.assertTrue(lines_naming(output, "repo.openspec_store"),
                        "the output does not name repo.openspec_store:\n%s" % output)

    def assert_one_note_on_the_store(self, output):
        notes = [line for line in lines_naming(output, "repo.openspec_store")
                 if line.startswith("note:")]
        self.assertEqual(len(notes), 1,
                         "not one line starts with note: and names repo.openspec_store:\n%s"
                         % output)

    def test_a_value_that_a_file_from_before_the_version_does_not_need_gets_a_note(self):
        # Scenario A value that the file does not need: a file from before the version whose
        # migration needs no value (`parts.enhancement_store: off`), with `--set`.
        root = self.copy_fixture("every_part_off")
        code, output = run_migrate(root, "--set", "repo.openspec_store=%s" % STORE)
        self.assertEqual(code, 0, output)
        self.assert_one_note_on_the_store(output)
        self.assertNotIn("openspec_store", read_config(self.config(root))["repo"])

    def test_a_value_that_a_file_of_version_1_does_not_need_gets_a_note(self):
        # Scenario A value that the file does not need: a file of version 1, with `--set`. The
        # new file differs from the old one only in the line of the version.
        root = self.copy_fixture("version_1")
        old = self.config(root).read_bytes().splitlines(keepends=True)
        code, output = run_migrate(root, "--set", "repo.openspec_store=%s" % STORE)
        self.assertEqual(code, 0, output)
        self.assert_one_note_on_the_store(output)
        new = self.config(root).read_bytes().splitlines(keepends=True)
        self.assertEqual(len(new), len(old), "the program changed the number of lines:\n%s"
                         % b"".join(new).decode("utf-8"))
        changed = [i for i, (a, b) in enumerate(zip(old, new)) if a != b]
        self.assertEqual(changed, [old.index(b"version: 1\n")],
                         "the lines that differ are not only the line of the version:\n%s"
                         % b"".join(new).decode("utf-8"))
        self.assertEqual(new[changed[0]], b"version: %d\n" % CURRENT_VERSION)


# Requirement A second run changes nothing.


class TestASecondRunChangesNothing(MigrateTestCase):
    """Requirement A second run changes nothing."""

    def test_a_second_run_keeps_the_bytes(self):
        # Scenario A second run: the file holds the same bytes as after the first run.
        root, _ = self.migrate("every_part_off")
        after_first = self.config(root).read_bytes()
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, after_first)

    def test_a_second_run_says_that_the_file_is_current(self):
        # Scenario A second run: the output says that the file is current.
        root, _ = self.migrate("every_part_off")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assertTrue(lines_naming(output, "current"),
                        "the output does not say that the file is current:\n%s" % output)

    def test_a_current_file_that_the_program_did_not_write_is_left_as_it_is(self):
        # The requirement: on a file of the current version the program writes nothing,
        # says that the file is current, and exits 0. The file is the fixture `valid` of the
        # check script, written by hand.
        root = Path(self.tmp.name) / "current"
        shutil.copytree(CHECK_FIXTURES / "valid", root)
        before = self.config(root).read_bytes()
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, before)
        self.assertTrue(lines_naming(output, "current"),
                        "the output does not say that the file is current:\n%s" % output)


# Requirement The program can show its moves without a write.


class TestATrialRun(MigrateTestCase):
    """Requirement The program can show its moves without a write."""

    def test_a_trial_run_writes_nothing(self):
        # Scenario A trial run: `--dry-run` on an old file that needs no value.
        root = self.copy_fixture("every_part_off")
        before = self.config(root).read_bytes()
        code, output = run_migrate(root, "--dry-run")
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, before)

    def test_a_trial_run_prints_each_move(self):
        # Scenario A trial run: the output holds each move. The pairs come from the table of
        # the design; a switch of a part that is off gives no key, so it is removed. The store
        # and the tracker are off, so rules.tracking is removed too (third fix round).
        root = self.copy_fixture("every_part_off")
        code, output = run_migrate(root, "--dry-run")
        self.assertEqual(code, 0, output)
        moves = [
            ("parts.plannotator", "global.plannotator"),
            ("parts.specs", "repo.specs"),
            ("parts.side_steps", "repo.side_steps"),
            ("gates.plan", "repo.gates.plan"),
            ("gates.result", "repo.gates.result"),
            ("commands.check", "repo.commands.check"),
            ("commands.test", "repo.commands.test"),
            ("commands.test_files", "repo.commands.test_files"),
            ("rules.merge", "repo.rules.merge"),
            ("rules.written_standards", "repo.rules.written_standards"),
        ]
        for old, new in moves:
            with self.subTest(old=old):
                self.assert_move(output, old, new)
        removed = [
            "parts.enhancement_store",
            "parts.tracker_issues",
            "parts.many_repos",
            "parts.commit_type_releases",
            "parts.glossary_and_decision_records",
            "parts.check_scripts",
            "commands.slice_check",
            "commands.test_check",
            "rules.release.releases",
            "rules.tracking",
        ]
        for old in removed:
            with self.subTest(old=old):
                self.assert_removed(output, old)


# Requirement The program reports each move.


class TestTheProgramReportsEachMove(MigrateTestCase):
    """Requirement The program reports each move."""

    def test_a_key_that_moves_is_named_with_its_new_key(self):
        # Scenario A key that moves: one line with `commands.check` and `repo.commands.check`.
        _, output = self.migrate("every_part_off")
        self.assertEqual(len(lines_naming(output, "commands.check", "repo.commands.check")), 1,
                         output)

    def test_a_removed_command_is_not_in_the_new_file(self):
        # Scenario A value is removed: `parts.check_scripts: off` and `commands.slice_check`.
        root, _ = self.migrate("every_part_off")
        self.assertNotIn("slice_check", read_config(self.config(root))["repo"]["commands"])

    def test_a_removed_command_is_printed_in_full(self):
        # Scenario A value is removed: the output holds the command in full.
        _, output = self.migrate("every_part_off")
        self.assertIn(SLICE_CHECK, output)

    def test_a_comment_between_two_blocks_is_printed_with_its_line_and_key(self):
        # Scenario A comment between two blocks: the comment stands on line 18 of the fixture,
        # between the block `gates` and the block `rules`.
        _, output = self.migrate("comments")
        lines = [line for line in output.splitlines()
                 if "No commands block: the repo has no build." in line]
        self.assertTrue(lines, "the output does not hold the comment:\n%s" % output)
        self.assertTrue(any(names(line, "rules") and names(line, "18") for line in lines),
                        "no line of the comment names line 18 and the key rules:\n%s" % output)

    def test_a_comment_on_the_line_of_a_key_is_printed_with_its_line_and_key(self):
        # The requirement: each other comment is printed with its line and the old key that it
        # stood at. The comment stands on line 4 of the fixture, on `parts.enhancement_store`.
        _, output = self.migrate("comments")
        lines = [line for line in output.splitlines() if "the team keeps no store" in line]
        self.assertTrue(lines, "the output does not hold the comment:\n%s" % output)
        self.assertTrue(any(names(line, "parts.enhancement_store") and names(line, "4")
                            for line in lines),
                        "no line of the comment names line 4 and parts.enhancement_store:\n%s"
                        % output)

    def test_the_comments_at_the_top_stay_below_the_version(self):
        # The requirement: the comment lines above the first key of the old file stay, below
        # the version.
        root, _ = self.migrate("comments")
        lines = self.config(root).read_text(encoding="utf-8").splitlines()
        self.assertEqual(lines[0], "version: %d" % CURRENT_VERSION)
        top = ["# The config of the team repo.", "# Ask the lead before a change."]
        self.assertIn("global:", lines)
        head = lines[1:lines.index("global:")]
        kept = [line for line in head if line in top]
        self.assertEqual(kept, top, "the comments at the top are not kept below the version:\n%s"
                         % "\n".join(lines))


# Requirement No value is lost without a word.


class TestNoValueIsLostWithoutAWord(MigrateTestCase):
    """Requirement No value is lost without a word."""

    def test_a_text_with_marks_keeps_each_character(self):
        # Scenario A text with marks: `rules.merge` holds a colon, a backtick and a double
        # quote. The old value is read from the fixture with the same loader.
        old = read_config(FIXTURES / "every_part_off" / "i2c.yaml")["rules"]["merge"]
        for mark in (":", "`", '"'):
            self.assertIn(mark, old)
        root, _ = self.migrate("every_part_off")
        self.assertEqual(read_config(self.config(root))["repo"]["rules"]["merge"], old)

    def test_a_switch_written_as_a_yaml_boolean_is_written_as_on(self):
        # Scenario A switch written as a YAML boolean: `gates.plan: true`.
        root, _ = self.migrate("every_part_off")
        text = self.config(root).read_text(encoding="utf-8")
        self.assertRegex(text, re.compile(r"^ +plan: on *$", re.MULTILINE))
        self.assertIs(read_config(self.config(root))["repo"]["gates"]["plan"], True)

    def test_every_value_of_a_file_with_every_part_off_stands_at_its_new_key(self):
        # Each value stands unchanged at its new key, or is removed: the whole file after the
        # step, by the table of the design.
        root, _ = self.migrate("every_part_off")
        self.assertEqual(read_config(self.config(root)), EVERY_PART_OFF_MIGRATED)

    def test_every_value_of_a_file_with_every_part_on_stands_at_its_new_key(self):
        # The same for a file with every part on, with the two needed values given.
        root, _ = self.migrate("every_part_on", *SET_BOTH)
        self.assertEqual(read_config(self.config(root)), EVERY_PART_ON_MIGRATED)


# Requirement The first step moves each key to its home.


class TestTheFirstStepMovesEachKeyToItsHome(MigrateTestCase):
    """Requirement The first step moves each key to its home."""

    def test_the_version_is_the_first_line(self):
        root, _ = self.migrate("every_part_off")
        first = self.config(root).read_text(encoding="utf-8").splitlines()[0]
        self.assertEqual(first, "version: %d" % CURRENT_VERSION)

    def test_the_keys_of_a_session_move_to_global(self):
        # Scenario The keys of a session: `parts.plannotator: on` and `agents.autonomy: run`.
        root, _ = self.migrate("every_part_on", *SET_BOTH)
        block = read_config(self.config(root))["global"]
        self.assertIs(block["plannotator"], True)
        self.assertEqual(block["autonomy"], "run")

    def test_the_older_keys_become_plannotator_off_and_chief(self):
        # Scenario The older keys: `parts.review_tool: none` and `parts.chief_of_staff: on`.
        root, _ = self.migrate("older_keys")
        block = read_config(self.config(root))["global"]
        self.assertIs(block["plannotator"], False)
        self.assertEqual(block["autonomy"], "chief")

    def test_the_older_keys_are_gone(self):
        # Scenario The older keys: the new file holds neither old key.
        root, _ = self.migrate("older_keys")
        text = self.config(root).read_text(encoding="utf-8")
        self.assertNotIn("review_tool", text)
        self.assertNotIn("chief_of_staff", text)

    def test_a_workspace_file_gets_global_plannotator_and_an_empty_workspace_block(self):
        # Scenario: A workspace file
        # Fails when: an old workspace file that holds only `workspace.plannotator: on` gets a
        # first line other than the line of the current version
        # The first line is the line of the current version, `version: <n>`.
        root, _ = self.migrate("workspace_only")
        path = self.config(root)
        self.assertEqual(path.read_text(encoding="utf-8").splitlines()[0], CURRENT_LINE)
        self.assertEqual(read_config(path),
                         {"version": CURRENT_VERSION, "global": {"plannotator": True},
                          "workspace": {}})

    def test_a_file_set_up_for_many_repos_becomes_a_repo_file(self):
        # Scenario A file that was set up for many repos: the new file is a repo file.
        root, _ = self.migrate("many_repos")
        data = read_config(self.config(root))
        self.assertIn("repo", data)
        self.assertNotIn("workspace", data)

    def test_a_file_set_up_for_many_repos_names_the_switch_as_removed(self):
        # Scenario A file that was set up for many repos: the output names `parts.many_repos`
        # as removed.
        _, output = self.migrate("many_repos")
        self.assert_removed(output, "parts.many_repos")


# Requirement The first step turns five switches into places.


class TestTheFirstStepTurnsFiveSwitchesIntoPlaces(MigrateTestCase):
    """Requirement The first step turns five switches into places."""

    def test_the_glossary_on_gives_the_path_of_the_glossary(self):
        # Scenario The glossary is on.
        root, _ = self.migrate("every_part_on", *SET_BOTH)
        self.assertEqual(read_config(self.config(root))["repo"]["glossary"], "GLOSSARY.md")

    def test_the_glossary_off_gives_no_key(self):
        # Scenario The glossary is off.
        root, _ = self.migrate("every_part_off")
        self.assertNotIn("glossary", read_config(self.config(root))["repo"])

    def test_an_adr_folder_that_exists_gives_its_path(self):
        # Scenario An ADR folder that exists: the old rule names `adr/`, and the repo holds a
        # folder `adr`.
        root, _ = self.migrate("every_part_on", *SET_BOTH)
        self.assertTrue((root / "adr").is_dir())
        self.assertEqual(read_config(self.config(root))["repo"]["adr_folder"], "adr/")

    def test_an_adr_folder_that_does_not_exist_gives_no_key(self):
        # Scenario An ADR folder that does not exist: the old rule names `adr/`, and the repo
        # holds no such folder.
        root, _ = self.migrate("adr_folder_missing")
        self.assertFalse((root / "adr").exists())
        self.assertNotIn("adr_folder", read_config(self.config(root))["repo"])

    def test_the_tracker_on_with_no_value_writes_nothing_and_names_the_place(self):
        # Scenario The tracker is on: `parts.tracker_issues: on`, and the call gives no value.
        root = self.copy_fixture("every_part_on")
        before = self.config(root).read_bytes()
        code, output = run_migrate(root)
        self.assertEqual(code, 3, output)
        self.assert_unchanged(root, before)
        self.assertTrue(lines_naming(output, "repo.tracker.place"),
                        "the output does not name repo.tracker.place:\n%s" % output)

    def test_releases_from_commit_types_off_removes_the_rule(self):
        # Scenario Releases from commit types are off: no `repo.rules.release.releases`.
        root, _ = self.migrate("every_part_off")
        release = read_config(self.config(root))["repo"]["rules"]["release"]
        self.assertNotIn("releases", release)

    def test_releases_from_commit_types_off_prints_the_rule_in_full(self):
        # Scenario Releases from commit types are off: the output holds the text in full.
        _, output = self.migrate("every_part_off")
        self.assertIn(RELEASES, output)


class TestTheSentenceOnTrackingFollowsTheStoreAndTheTracker(MigrateTestCase):
    """Third fix round of config-form, finding 7 and gap 7 of the audit
    evidence/07-migration-audit/finding.md. Requirement The sentence on tracking follows the
    store and the tracker: the sentence of rules.tracking moves to repo.rules.own.tracking when
    the switch of the store or of the tracker was on, and is removed and printed when both were
    off. The fixture every_part_off holds the sentence with both switches off.
    """

    def test_the_sentence_on_tracking_moves_to_the_rules_of_the_project(self):
        # Scenario The sentence on tracking: `rules.tracking` with a text and
        # `parts.tracker_issues: on`, and the call gives the place of the tracker. Changed in
        # the third fix round: it ran on every_part_off with both switches off.
        root = self.copy_with("every_part_off", "tracker_issues: off", "tracker_issues: on")
        code, output = run_migrate(root, "--set", "repo.tracker.place=%s" % PLACE)
        self.assertEqual(code, 0, output)
        own = read_config(self.config(root))["repo"]["rules"]["own"]
        self.assertEqual(own["tracking"], TRACKING_OFF)

    def test_the_sentence_on_tracking_moves_with_the_store_on(self):
        # Guard: the requirement: the store on alone moves the sentence too.
        root = self.copy_with("every_part_off", "enhancement_store: off",
                              "enhancement_store: on")
        code, output = run_migrate(root, "--set", "repo.openspec_store=%s" % STORE)
        self.assertEqual(code, 0, output)
        own = read_config(self.config(root))["repo"]["rules"]["own"]
        self.assertEqual(own["tracking"], TRACKING_OFF)

    def test_the_store_and_the_tracker_off_give_no_sentence_on_tracking(self):
        # Scenario The sentence on tracking with the store and the tracker off: the new file
        # holds no repo.rules.own.tracking.
        root, _ = self.migrate("every_part_off")
        own = read_config(self.config(root))["repo"].get("rules", {}).get("own") or {}
        self.assertNotIn("tracking", own,
                         "repo.rules.own.tracking is written although the store and the tracker "
                         "were off")

    def test_the_store_and_the_tracker_off_print_the_sentence_in_full_as_removed(self):
        # Scenario The sentence on tracking with the store and the tracker off: the output
        # holds the text in full, on the line that names rules.tracking as removed.
        _, output = self.migrate("every_part_off")
        lines = lines_naming(output, "rules.tracking", "removed")
        self.assertTrue([line for line in lines if TRACKING_OFF in line],
                        "no line names rules.tracking as removed with its text in full:\n%s"
                        % output)


class TestASectionOfTheProjectsOwnNamedTracking(MigrateTestCase):
    """Third fix round of config-form, finding 8 and gap 6 of the audit. Requirement The
    sentence on tracking follows the store and the tracker: a key rules.own.tracking of the old
    file keeps its value, the sentence of rules.tracking is then printed as removed, and one
    line says that the track question now reads repo.rules.own.tracking. The fixture
    own_tracking holds the tracker on, rules.tracking and a section rules.own.tracking.
    """

    FIXTURE = "own_tracking"
    SENTENCE = "Each enhancement and each bug is an issue in the repo of the team."
    SENTENCE_LINE = '  tracking: "%s"\n' % SENTENCE
    OWN = {"labels": "Each issue carries one label for its kind of work."}

    def run_own(self, root):
        code, output = run_migrate(root, "--set", "repo.tracker.place=%s" % PLACE)
        self.assertEqual(code, 0, output)
        return output

    def track_question_lines(self, output):
        return [line for line in lines_naming(output, "repo.rules.own.tracking")
                if "track question" in line.lower()]

    def test_the_own_key_keeps_its_value(self):
        # Scenario A section of the project's own that is named tracking: the new file holds
        # the value of rules.own.tracking unchanged. Guard.
        root = self.copy_fixture(self.FIXTURE)
        self.run_own(root)
        own = read_config(self.config(root))["repo"]["rules"]["own"]
        self.assertEqual(own["tracking"], self.OWN)

    def test_the_sentence_is_printed_in_full_as_removed(self):
        # Scenario A section of the project's own that is named tracking: the output holds the
        # text of rules.tracking in full as removed. Guard.
        output = self.run_own(self.copy_fixture(self.FIXTURE))
        lines = lines_naming(output, "rules.tracking", "removed")
        self.assertTrue([line for line in lines if self.SENTENCE in line],
                        "no line names rules.tracking as removed with its text in full:\n%s"
                        % output)

    def test_one_line_says_that_the_track_question_reads_the_own_key(self):
        # Scenario A section of the project's own that is named tracking: one line says that
        # the track question now reads repo.rules.own.tracking.
        output = self.run_own(self.copy_fixture(self.FIXTURE))
        self.assertEqual(len(self.track_question_lines(output)), 1,
                         "not one line says that the track question now reads "
                         "repo.rules.own.tracking:\n%s" % output)

    def test_an_own_key_with_no_sentence_moves(self):
        # The second case of the audit (gap 6, t08): rules.own.tracking and no rules.tracking.
        # The own key moves. Guard.
        root = self.copy_with(self.FIXTURE, self.SENTENCE_LINE, "")
        self.run_own(root)
        own = read_config(self.config(root))["repo"]["rules"]["own"]
        self.assertEqual(own["tracking"], self.OWN)

    def test_an_own_key_with_no_sentence_says_that_the_track_question_reads_it(self):
        # The second case of the audit: the same line is printed.
        root = self.copy_with(self.FIXTURE, self.SENTENCE_LINE, "")
        output = self.run_own(root)
        self.assertEqual(len(self.track_question_lines(output)), 1,
                         "not one line says that the track question now reads "
                         "repo.rules.own.tracking:\n%s" % output)


class TestTheGlossaryOffRemovesTheRulesOfDecisions(MigrateTestCase):
    """Second verify finding of config-form, with the owner's answer. Requirement The first step
    turns five switches into places: a switch that was off gives no key, and the values of its
    part are removed. The old switch parts.glossary_and_decision_records covers three rules:
    rules.decision_records.decision_home, cross_repo_decisions and term_backing (the old
    skills/setup/CONFIG.md of release 0.7.0, and the row of that switch in the table of the
    design). Requirement No value is lost without a word: each removed value is printed in full.
    The fixture glossary_off_decision_rules holds that switch off and the three rules.
    """

    FIXTURE = "glossary_off_decision_rules"

    def decision_records(self, root):
        rules = read_config(self.config(root))["repo"].get("rules") or {}
        return rules.get("decision_records") or {}

    def old_decision_records(self):
        return read_config(FIXTURES / self.FIXTURE / "i2c.yaml")["rules"]["decision_records"]

    def test_the_glossary_off_gives_no_rule_of_decisions(self):
        # The new file holds no repo.rules.decision_records.decision_home, cross_repo_decisions
        # or term_backing.
        root, _ = self.migrate(self.FIXTURE)
        records = self.decision_records(root)
        for key in DECISION_RULES:
            with self.subTest(key=key):
                self.assertNotIn(key, records,
                                 "repo.rules.decision_records.%s is written although the old "
                                 "switch of the glossary was off" % key)

    def test_the_glossary_off_names_each_rule_of_decisions_as_removed(self):
        _, output = self.migrate(self.FIXTURE)
        for key in DECISION_RULES:
            with self.subTest(key=key):
                self.assert_removed(output, "rules.decision_records.%s" % key)

    def test_the_glossary_off_prints_each_rule_of_decisions_in_full(self):
        _, output = self.migrate(self.FIXTURE)
        for key, text in DECISION_RULES.items():
            with self.subTest(key=key):
                self.assertIn(text, output,
                              "the output does not hold the removed text of "
                              "rules.decision_records.%s in full" % key)

    def test_a_trial_run_names_each_rule_of_decisions_as_removed(self):
        # The repro of the finding: --dry-run on the old file. It writes nothing.
        root = self.copy_fixture(self.FIXTURE)
        before = self.config(root).read_bytes()
        code, output = run_migrate(root, "--dry-run")
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, before)
        for key in DECISION_RULES:
            with self.subTest(key=key):
                self.assert_removed(output, "rules.decision_records.%s" % key)
                self.assertFalse(lines_naming(output, "rules.decision_records.%s" % key,
                                              "repo.rules.decision_records.%s" % key),
                                 "the trial run moves rules.decision_records.%s:\n%s"
                                 % (key, output))

    def test_the_glossary_on_moves_each_rule_of_decisions(self):
        # Guard: with the switch on, the three rules move as they stand. The fixture with its
        # one switch turned on.
        root = self.copy_fixture(self.FIXTURE)
        path = self.config(root)
        text = path.read_text(encoding="utf-8")
        self.assertIn(GLOSSARY_OFF, text)
        path.write_text(text.replace(GLOSSARY_OFF, GLOSSARY_ON), encoding="utf-8")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        records = self.decision_records(root)
        for key, old in DECISION_RULES.items():
            with self.subTest(key=key):
                self.assertEqual(records.get(key), old)
                self.assert_move(output, "rules.decision_records.%s" % key,
                                 "repo.rules.decision_records.%s" % key)
        self.assert_check_passes(root)

    def test_the_lists_of_the_rules_of_decisions_are_kept_or_printed(self):
        # Guard: the spec does not say whether `added` and `read` of rules.decision_records
        # belong to the part of the switch. It says that no value is lost without a word: each
        # list stands unchanged at repo.rules.decision_records, or the output names it as
        # removed with each of its items.
        root, output = self.migrate(self.FIXTURE)
        records = self.decision_records(root)
        old = self.old_decision_records()
        for key in ("added", "read"):
            with self.subTest(key=key):
                if key in records:
                    self.assertEqual(records[key], old[key])
                    continue
                dotted = "rules.decision_records.%s" % key
                self.assert_removed(output, dotted)
                lines = lines_naming(output, dotted, "removed")
                items = old["added"] if key == "added" else \
                    [word for item in old["read"] for word in item.values()]
                for item in items:
                    self.assertTrue(any(item in line for line in lines),
                                    "the removed %s does not print %r:\n%s"
                                    % (dotted, item, output))

    def test_the_glossary_off_still_writes_an_adr_folder_that_exists(self):
        # Guard: the design ("What the first step does with each key"): with the old switch of
        # the glossary off, the migration still writes repo.adr_folder when the folder exists,
        # and the report says that the offer of a decision is now on.
        root, output = self.migrate(self.FIXTURE)
        self.assertTrue((root / "adr").is_dir())
        self.assertEqual(read_config(self.config(root))["repo"]["adr_folder"], "adr/")
        notes = lines_naming(output, "note", "repo.adr_folder")
        self.assertTrue([line for line in notes if "offer" in line.lower()],
                        "no note names repo.adr_folder and the offer of a decision:\n%s"
                        % output)


class TestReleasesOffRemovesTheRulesOfReleases(MigrateTestCase):
    """Second verify finding of config-form, the same rule for a second switch. Requirement The
    first step turns five switches into places: a switch that was off gives no key, and the
    values of its part are removed. The old switch parts.commit_type_releases covers three
    rules: rules.release.releases, title_check and typing (OFF_KEYS of the check script of
    release 0.7.0, and the row of that switch in the table of the design). Requirement No value
    is lost without a word: each removed value is printed in full. The fixture
    release_rules_off holds that switch off, the three rules and three other rules of releases.
    The scenario Releases from commit types are off holds rules.release.releases on the fixture
    every_part_off; these tests add title_check and typing.
    """

    FIXTURE = "release_rules_off"
    REMOVED = ("title_check", "typing")

    def release(self, root):
        rules = read_config(self.config(root))["repo"].get("rules") or {}
        return rules.get("release") or {}

    def test_releases_off_gives_no_title_check_and_no_typing(self):
        root, _ = self.migrate(self.FIXTURE)
        release = self.release(root)
        for key in self.REMOVED:
            with self.subTest(key=key):
                self.assertNotIn(key, release,
                                 "repo.rules.release.%s is written although the old switch "
                                 "parts.commit_type_releases was off" % key)

    def test_releases_off_names_title_check_and_typing_as_removed(self):
        _, output = self.migrate(self.FIXTURE)
        for key in self.REMOVED:
            with self.subTest(key=key):
                self.assert_removed(output, "rules.release.%s" % key)

    def test_releases_off_prints_title_check_and_typing_in_full(self):
        _, output = self.migrate(self.FIXTURE)
        for key in self.REMOVED:
            with self.subTest(key=key):
                self.assertIn(RELEASE_PART_RULES[key], output,
                              "the output does not hold the removed text of "
                              "rules.release.%s in full" % key)

    def test_a_trial_run_names_title_check_and_typing_as_removed(self):
        root = self.copy_fixture(self.FIXTURE)
        before = self.config(root).read_bytes()
        code, output = run_migrate(root, "--dry-run")
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, before)
        for key in self.REMOVED:
            with self.subTest(key=key):
                self.assert_removed(output, "rules.release.%s" % key)
                self.assertFalse(lines_naming(output, "rules.release.%s" % key,
                                              "repo.rules.release.%s" % key),
                                 "the trial run moves rules.release.%s:\n%s" % (key, output))

    def test_releases_on_moves_each_rule_of_releases(self):
        # Guard: with the switch on, the three rules of the part move as they stand. The
        # fixture with its one switch turned on.
        root = self.copy_fixture(self.FIXTURE)
        path = self.config(root)
        text = path.read_text(encoding="utf-8")
        self.assertIn(RELEASES_OFF, text)
        path.write_text(text.replace(RELEASES_OFF, RELEASES_ON), encoding="utf-8")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        release = self.release(root)
        for key, old in RELEASE_PART_RULES.items():
            with self.subTest(key=key):
                self.assertEqual(release.get(key), old)
                self.assert_move(output, "rules.release.%s" % key, "repo.rules.release.%s" % key)
        self.assert_check_passes(root)

    def test_releases_off_moves_the_other_rules_of_releases(self):
        # Guard: the release tool, the squash commit and the tags are no values of the part.
        # The old script read them with the switch off, so they move as they stand.
        root, output = self.migrate(self.FIXTURE)
        release = self.release(root)
        for key, old in RELEASE_OTHER_RULES.items():
            with self.subTest(key=key):
                self.assertEqual(release.get(key), old)
                self.assert_move(output, "rules.release.%s" % key, "repo.rules.release.%s" % key)


def adr_folder(data):
    """The folder that repo.adr_folder of a new file names, with no slash at its end; None when
    the file holds no such key."""
    value = data.get("repo", {}).get("adr_folder")
    return value.rstrip("/") if isinstance(value, str) else value


def offer_off_lines(output):
    """The lines that say that the offer to record a decision is off, and name the two keys
    that turn it on."""
    return [line for line in lines_naming(output, "repo.adr_folder",
                                          "repo.rules.decision_records.decision_home")
            if "offer" in line.lower() and names(line, "off")]


def folder_lines(output, folder):
    """The lines of the output that name repo.adr_folder with the folder, with or without a
    slash at its end, as a whole path: `docs` is not named by `docs/adr`."""
    pattern = re.compile(r"(?<![\w./-])%s/?(?![\w/-])" % re.escape(folder))
    return [line for line in lines_naming(output, "repo.adr_folder") if pattern.search(line)]


class TestTheFirstStepFindsTheAdrFolderOfTheOldRule(MigrateTestCase):
    """Third and fourth fix rounds of config-form, findings 1 to 3 and the gaps 2 to 4 of the
    audit evidence/07-migration-audit/finding.md, and the owner's answers after the third
    verify pass. Requirement The first step finds the ADR folder of the old rule: the old rule
    is the text of rules.decision_records.adr_folder, or, with no such key, the old default
    `adr/`. The step takes a folder only as a name in backticks, as a word that holds a slash, or
    as the whole text of the rule: never a part of a name, and never another word of a sentence.
    The output names the folder that the step took. A test reads the new value with the parser,
    with or without a slash at its end.
    """

    GLOSSARY_ON = "glossary_and_decision_records: on"
    GLOSSARY_OFF = "glossary_and_decision_records: off"
    BELOW_DOCS_RULE = 'adr_folder: "docs/adr"'
    ONE_WORD_RULE = 'adr_folder: "decisions"'
    SENTENCE = "Decision records go to docs/adr, beside the other docs"
    ONE_WORD_SENTENCE = "Decision records go to decisions, beside the other docs"
    BACKTICK_SENTENCE = "Decision records go to `decisions`, beside the other docs"

    def migrate_copy(self, root):
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        return output

    def sentence_in_docs_only(self):
        """adr_folder_below_docs with the sentence as its rule, in a repo that holds the folder
        `docs` and no folder `docs/adr`."""
        root = self.copy_with("adr_folder_below_docs", self.BELOW_DOCS_RULE,
                              'adr_folder: "%s"' % self.SENTENCE)
        shutil.rmtree(root / "docs" / "adr")
        self.assertTrue((root / "docs").is_dir())
        return root

    def test_a_word_of_a_sentence_is_no_folder(self):
        # Scenario A word of a sentence is no folder: the new file holds no repo.adr_folder,
        # never the folder `docs` that the sentence names as a word.
        root = self.sentence_in_docs_only()
        self.migrate_copy(root)
        self.assertIsNone(adr_folder(read_config(self.config(root))),
                          "repo.adr_folder is written from a word of the sentence")

    def test_a_word_of_a_sentence_is_no_folder_and_the_sentence_is_printed_as_removed(self):
        # Scenario A word of a sentence is no folder: the output holds the sentence in full as
        # removed.
        output = self.migrate_copy(self.sentence_in_docs_only())
        lines = lines_naming(output, "rules.decision_records.adr_folder", "removed")
        self.assertTrue([line for line in lines if self.SENTENCE in line],
                        "no line names rules.decision_records.adr_folder as removed with the "
                        "sentence in full:\n%s" % output)

    def test_a_word_with_no_slash_and_no_backticks_is_no_folder(self):
        # The requirement: never another word of a sentence. The rule names `decisions` as a
        # plain word of a sentence, and the repo holds a folder `decisions`: no key.
        root = self.copy_with("adr_folder_one_word", self.ONE_WORD_RULE,
                              'adr_folder: "%s"' % self.ONE_WORD_SENTENCE)
        self.assertTrue((root / "decisions").is_dir())
        self.migrate_copy(root)
        self.assertIsNone(adr_folder(read_config(self.config(root))),
                          "repo.adr_folder is written from a plain word of the sentence")

    def test_a_word_with_a_slash_in_a_sentence_is_a_folder(self):
        # Guard: a word that holds a slash counts. The same sentence, in a repo that holds the
        # folder `docs/adr`, gives `docs/adr`, and the output names it.
        root = self.copy_with("adr_folder_below_docs", self.BELOW_DOCS_RULE,
                              'adr_folder: "%s"' % self.SENTENCE)
        output = self.migrate_copy(root)
        self.assertEqual(adr_folder(read_config(self.config(root))), "docs/adr")
        self.assertTrue(folder_lines(output, "docs/adr"),
                        "no line names repo.adr_folder with docs/adr:\n%s" % output)

    def test_a_name_in_backticks_in_a_sentence_is_a_folder(self):
        # Guard: a name in backticks counts, also with no slash. The sentence names
        # `decisions` in backticks, and the repo holds a folder `decisions`.
        root = self.copy_with("adr_folder_one_word", self.ONE_WORD_RULE,
                              'adr_folder: "%s"' % self.BACKTICK_SENTENCE)
        self.migrate_copy(root)
        self.assertEqual(adr_folder(read_config(self.config(root))), "decisions")

    def test_the_output_names_the_folder_of_the_rule(self):
        # Scenario The output names the folder: the old rule `docs/adr`. One line names
        # repo.adr_folder with the folder docs/adr. Guard: built in the third round.
        _, output = self.migrate("adr_folder_below_docs")
        self.assertEqual(len(folder_lines(output, "docs/adr")), 1,
                         "not one line names repo.adr_folder with docs/adr:\n%s" % output)

    def test_the_output_names_the_folder_of_the_old_default(self):
        # Scenario The output names the folder: the old default, and the repo holds a folder
        # `adr`. One line names repo.adr_folder with the folder adr. Guard: built in the third
        # round.
        _, output = self.migrate("adr_folder_default")
        self.assertEqual(len(folder_lines(output, "adr")), 1,
                         "not one line names repo.adr_folder with adr:\n%s" % output)

    def test_the_old_default_gives_the_folder_adr(self):
        # Scenario The ADR folder of the old default: no rule on the ADR folder, and the repo
        # holds a folder `adr`. The fixture adr_folder_default has the glossary on.
        root, _ = self.migrate("adr_folder_default")
        self.assertTrue((root / "adr").is_dir())
        self.assertEqual(adr_folder(read_config(self.config(root))), "adr")

    def test_the_old_default_gives_the_folder_adr_with_the_glossary_off(self):
        # The same with the old switch of the glossary off (finding 1, gap 2 of the audit, case
        # g13).
        root = self.copy_with("adr_folder_default", self.GLOSSARY_ON, self.GLOSSARY_OFF)
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(adr_folder(read_config(self.config(root))), "adr")

    def test_the_old_default_with_the_glossary_off_notes_that_the_offer_is_on(self):
        # With the glossary off, the note on the offer of a decision stays, as the guard
        # test_the_glossary_off_still_writes_an_adr_folder_that_exists holds for a rule that
        # names the folder.
        root = self.copy_with("adr_folder_default", self.GLOSSARY_ON, self.GLOSSARY_OFF)
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        notes = lines_naming(output, "note", "repo.adr_folder")
        self.assertTrue([line for line in notes if "offer" in line.lower()],
                        "no note names repo.adr_folder and the offer of a decision:\n%s"
                        % output)

    def test_the_old_default_with_no_folder_gives_no_key(self):
        # Guard: the old default names `adr/` where it exists. With no folder `adr`, no key.
        root = self.copy_fixture("adr_folder_default")
        shutil.rmtree(root / "adr")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assertIsNone(adr_folder(read_config(self.config(root))))

    def test_a_folder_below_another_folder_is_named_whole(self):
        # Scenario An ADR folder below another folder: the rule is `docs/adr`, with no backticks
        # and no slash at its end, and the repo holds the folder `docs/adr`.
        root, _ = self.migrate("adr_folder_below_docs")
        self.assertTrue((root / "docs" / "adr").is_dir())
        self.assertEqual(adr_folder(read_config(self.config(root))), "docs/adr",
                         "repo.adr_folder does not name the folder docs/adr")

    def test_a_folder_below_another_folder_that_is_missing_gives_no_key(self):
        # Finding 2: the repo holds the folder `docs` and no `docs/adr`. The repo holds no
        # folder that the rule names: no key, never the folder `docs`.
        root = self.copy_fixture("adr_folder_below_docs")
        shutil.rmtree(root / "docs" / "adr")
        self.assertTrue((root / "docs").is_dir())
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assertIsNone(adr_folder(read_config(self.config(root))),
                          "repo.adr_folder is written from a part of the name docs/adr")

    def test_a_folder_below_another_folder_that_is_missing_is_printed_as_removed(self):
        # Finding 2: the old text is printed in full as removed.
        root = self.copy_fixture("adr_folder_below_docs")
        shutil.rmtree(root / "docs" / "adr")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        lines = lines_naming(output, "rules.decision_records.adr_folder", "removed")
        self.assertTrue([line for line in lines if "docs/adr" in line],
                        "no line names rules.decision_records.adr_folder as removed with its "
                        "text docs/adr:\n%s" % output)

    def test_a_folder_named_by_one_word_is_found(self):
        # Scenario An ADR folder named by one word: the rule is `decisions`, and the repo holds
        # a folder `decisions`.
        root, _ = self.migrate("adr_folder_one_word")
        self.assertTrue((root / "decisions").is_dir())
        self.assertEqual(adr_folder(read_config(self.config(root))), "decisions")

    def test_a_folder_named_by_one_word_is_not_removed(self):
        # Finding 3: the program said that the repo holds no folder that the rule names.
        _, output = self.migrate("adr_folder_one_word")
        self.assertFalse(lines_naming(output, "rules.decision_records.adr_folder", "removed"),
                         "rules.decision_records.adr_folder is removed although the repo holds "
                         "the folder decisions:\n%s" % output)


class TestTheFirstStepSaysWhenTheOfferOfADecisionIsLost(MigrateTestCase):
    """Third fix round of config-form, finding 4 and gap 1 of the audit. Requirement The first
    step says when the offer of a decision is lost: with the old switch of the glossary on, and
    neither repo.adr_folder nor the rule of a decision home in the new file, one line says that
    the offer to record a decision is off, and names the two keys that turn it on.
    """

    DECISION_HOME_LINE = ('    decision_home: "`docs/decisions.md`: one entry per decision, '
                          'the newest last."\n')

    def assert_offer_off_said_once(self, root):
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        repo = read_config(self.config(root))["repo"]
        self.assertNotIn("adr_folder", repo)
        records = (repo.get("rules") or {}).get("decision_records") or {}
        self.assertNotIn("decision_home", records)
        self.assertEqual(len(offer_off_lines(output)), 1,
                         "not one line says that the offer to record a decision is off and "
                         "names repo.adr_folder and repo.rules.decision_records.decision_home:"
                         "\n%s" % output)

    def test_the_glossary_on_with_no_rule_and_no_folder_says_that_the_offer_is_off(self):
        # Scenario The glossary was on and the repo has no place for a decision: no rule on the
        # ADR folder (the old default) and no folder `adr`, and no rule of a decision home.
        root = self.copy_fixture("adr_folder_default")
        shutil.rmtree(root / "adr")
        self.assert_offer_off_said_once(root)

    def test_the_glossary_on_with_a_removed_adr_rule_says_that_the_offer_is_off(self):
        # The same scenario with a rule on the ADR folder whose folder is missing: the fixture
        # adr_folder_missing with no rule of a decision home.
        root = self.copy_with("adr_folder_missing", self.DECISION_HOME_LINE, "")
        self.assert_offer_off_said_once(root)

    def test_a_decision_home_keeps_the_offer_and_says_nothing(self):
        # Guard: adr_folder_missing holds a rule of a decision home, so the offer stays on.
        _, output = self.migrate("adr_folder_missing")
        self.assertEqual(offer_off_lines(output), [], output)

    def test_an_adr_folder_keeps_the_offer_and_says_nothing(self):
        # Guard: the old default finds the folder `adr`, so the offer stays on.
        _, output = self.migrate("adr_folder_default")
        self.assertEqual(offer_off_lines(output), [], output)

    def test_the_glossary_off_says_nothing_of_a_lost_offer(self):
        # Guard: with the glossary off the offer was off before, so nothing is lost.
        _, output = self.migrate("every_part_off")
        self.assertEqual(offer_off_lines(output), [], output)


class TestAWorkspaceFileWithAnAgentsBlock(MigrateTestCase):
    """Third fix round of config-form, finding 9 and gap 5 of the audit. Requirement The first
    step moves each key to its home: a block `agents` in a file that holds the block `workspace`
    and no block of a repo is removed and printed, because the old form did not read it there.
    The fixture workspace_agents holds `workspace.plannotator: on`, `agents.autonomy: run` and
    `agents.models.small: haiku`.
    """

    FIXTURE = "workspace_agents"

    def test_the_workspace_file_holds_no_key_of_agents(self):
        # Scenario A workspace file with an agents block: the new file holds no
        # global.autonomy, and no global.models.
        root, _ = self.migrate(self.FIXTURE)
        self.assertEqual(read_config(self.config(root)),
                         {"version": CURRENT_VERSION, "global": {"plannotator": True},
                          "workspace": {}})

    def test_the_autonomy_is_printed_as_removed_with_its_value(self):
        # Scenario A workspace file with an agents block: the output names agents.autonomy as
        # removed, with its value.
        _, output = self.migrate(self.FIXTURE)
        lines = lines_naming(output, "agents.autonomy", "removed")
        self.assertTrue([line for line in lines if names(line, "run")],
                        "no line names agents.autonomy as removed with its value run:\n%s"
                        % output)

    def test_the_models_are_printed_as_removed_with_their_values(self):
        # Finding 9: the keys of agents are removed and printed, the models too.
        _, output = self.migrate(self.FIXTURE)
        lines = lines_naming(output, "agents.models", "removed")
        self.assertTrue([line for line in lines if "haiku" in line],
                        "no line names agents.models as removed with its value haiku:\n%s"
                        % output)

    def test_a_repo_file_still_moves_agents_to_global(self):
        # Guard: a file with the blocks of a repo keeps its move of agents to global.
        _, output = self.migrate("every_part_on", *SET_BOTH)
        self.assert_move(output, "agents.autonomy", "global.autonomy")
        self.assert_move(output, "agents.models.small", "global.models.small")


class TestTheProgramRefusesAnOldFileThatMissesASwitch(MigrateTestCase):
    """Third fix round of config-form, finding 10 and gap 9 of the audit. Requirement The
    program refuses an old file that misses a switch: a file from before the version that misses
    a switch of the block parts which the check script of its own release required is refused.
    The program writes nothing, exits 1 and names each missing switch.

    The required switches, read from skills/setup/check_config.py at each tag:

    - v0.3.0: the eight switches of BASE_SWITCHES, and parts.review_tool.
    - v0.5.0: the eight, parts.chief_of_staff, and parts.review_tool.
    - v0.7.0: the eight, and parts.plannotator. It refuses review_tool and chief_of_staff.

    Every release required the eight, so a file that misses one is refused whatever its release.
    A file with parts.plannotator is of release 0.7.0 (the releases before refused that key).
    A file with neither parts.plannotator nor parts.review_tool fits no release; the test holds
    that the program names parts.plannotator, the switch of the latest release. A file that
    misses parts.chief_of_staff is still a file of release 0.3.0. Each file is every_part_off
    with lines taken out.
    """

    BASE_SWITCHES = ["enhancement_store", "tracker_issues", "many_repos", "commit_type_releases",
                     "specs", "side_steps", "glossary_and_decision_records", "check_scripts"]

    def without(self, name, *keys):
        """Copy a fixture and take the line of each switch of parts out of its file. Each copy
        has a folder of its own, so a loop can make several."""
        root = Path(self.tmp.name) / ("%s-without-%s" % (name, "-".join(keys)))
        shutil.copytree(FIXTURES / name, root)
        path = self.config(root)
        text = path.read_text(encoding="utf-8")
        for key in keys:
            text, count = re.subn(r"(?m)^  %s: .*\n" % re.escape(key), "", text, count=1)
            self.assertEqual(count, 1, "%s holds no switch %s" % (name, key))
        path.write_text(text, encoding="utf-8")
        return root

    def assert_refused(self, root, *keys):
        before = self.config(root).read_bytes()
        code, output = run_migrate(root)
        self.assertEqual(code, 1, output)
        self.assert_unchanged(root, before)
        for key in keys:
            self.assertTrue(lines_naming(output, "parts.%s" % key),
                            "the output does not name parts.%s:\n%s" % (key, output))

    def test_a_file_that_misses_commit_type_releases_is_refused(self):
        # Scenario An old file that misses a switch: parts holds no commit_type_releases.
        root = self.without("every_part_off", "commit_type_releases")
        self.assert_refused(root, "commit_type_releases")

    def test_a_file_that_misses_a_switch_of_every_release_is_refused(self):
        # Each of the eight switches that every release required (gap 9, cases x01 to x04).
        for key in self.BASE_SWITCHES:
            with self.subTest(switch=key):
                root = self.without("every_part_off", key)
                self.assert_refused(root, key)

    def test_a_file_that_misses_two_switches_names_each(self):
        root = self.without("every_part_off", "check_scripts", "glossary_and_decision_records")
        self.assert_refused(root, "check_scripts", "glossary_and_decision_records")

    def test_a_file_with_no_plannotator_and_no_review_tool_is_refused(self):
        # Release 0.7.0 required parts.plannotator; the releases before required
        # parts.review_tool in its place. A file with neither fits no release.
        root = self.without("every_part_off", "plannotator")
        self.assert_refused(root, "plannotator")

    def test_a_file_of_release_0_5_0_still_migrates(self):
        # Guard: older_keys holds parts.review_tool and parts.chief_of_staff and no
        # parts.plannotator. It passes the check script of release 0.5.0.
        root, _ = self.migrate("older_keys")
        self.assert_check_passes(root)

    def test_a_file_of_release_0_3_0_still_migrates(self):
        # Guard: older_keys with no parts.chief_of_staff is a file of release 0.3.0: it passes
        # the check script of that release, which knew no chief_of_staff.
        root = self.without("older_keys", "chief_of_staff")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assertIs(read_config(self.config(root))["global"]["plannotator"], False)
        self.assert_check_passes(root)


# Requirement Each step of the program has a test on an old file.


class TestEachStepHasATestOnAnOldFile(MigrateTestCase):
    """Requirement Each step of the program has a test on an old file."""

    def test_the_step_to_version_1(self):
        # Scenario The step to version 1, and the Done when line of slice S3: two runs on an
        # old file that needs no value. The check script passes after the first run, and the
        # second run changes no byte.
        root, _ = self.migrate("every_part_off")
        self.assert_check_passes(root)
        after_first = self.config(root).read_bytes()
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, after_first)

    def test_each_old_file_that_needs_no_value_passes_and_stays(self):
        # The same two runs on each fixture that needs no value.
        for name in NO_VALUE_FIXTURES:
            with self.subTest(fixture=name):
                root, _ = self.migrate(name)
                self.assert_check_passes(root)
                after_first = self.config(root).read_bytes()
                code, output = run_migrate(root)
                self.assertEqual(code, 0, output)
                self.assert_unchanged(root, after_first)

    def test_the_step_to_version_2(self):
        # Scenario The step to version 2: two runs on an example file of version 1. The first
        # run takes it to the current version, the check script passes, and the second run
        # changes no byte.
        root, _ = self.migrate("version_1")
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        self.assert_check_passes(root)
        after_first = self.config(root).read_bytes()
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, after_first)

    def test_the_step_to_version_3(self):
        # Scenario The step to version 3: two runs on an example file of version 2. The first
        # run takes it to the current version, the check script passes, and the second run
        # changes no byte.
        root, _ = self.migrate("version_2")
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        self.assert_check_passes(root)
        after_first = self.config(root).read_bytes()
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, after_first)

    def test_the_step_to_version_4(self):
        # Scenario: The step to version 4
        # Fails when: a file of version 3 stops below the current version, fails the check
        # script, or changes again on a second run
        # Two runs on an example file of version 3. The first run takes it to the current
        # version, the check script passes, and the second run changes no byte.
        root, _ = self.migrate("version_3")
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        self.assert_check_passes(root)
        after_first = self.config(root).read_bytes()
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, after_first)

    def test_the_step_to_version_5(self):
        # Scenario: The step to version 5
        # Fails when: the example file of version 4 is not taken to the current version, fails
        # the check script after its migration, or changes again on a second run
        # Two runs on the example file of version 4. The first run takes it to the current
        # version, the check script passes, and the second run changes no byte.
        root, _ = self.migrate("version_4")
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        self.assert_check_passes(root)
        after_first = self.config(root).read_bytes()
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, after_first)

    def test_the_step_to_version_6(self):
        # Scenario: The step to version 6
        # Fails when: the example file of version 5 is not taken to the current version, fails
        # the check script after its migration, or changes again on a second run
        # Two runs on the example file of version 5. The first run takes it to the current
        # version, the check script passes, and the second run changes no byte.
        root, _ = self.migrate("version_5")
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        self.assert_check_passes(root)
        after_first = self.config(root).read_bytes()
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, after_first)

    def test_the_step_to_version_7(self):
        # Scenario: The step to version 7
        # Fails when: the example file of version 6 is not taken to the current version, fails
        # the check script after its migration, or changes again on a second run
        # Two runs on the example file of version 6. The first run takes it to the current
        # version, the check script passes, and the second run changes no byte.
        root, _ = self.migrate("version_6")
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        self.assert_check_passes(root)
        after_first = self.config(root).read_bytes()
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, after_first)


# Requirement The second step changes only the line of the version. The fixtures version_1 and
# version_1_comments are files of version 1 that pass the check script of release 0.9.0.
# version_1_comments holds two comment lines above `version: 1`, a comment on the line of
# `global.plannotator` and of `repo.gates.plan`, and a comment line between the blocks `global`
# and `repo`.


def news_lines(output):
    return [line for line in output.splitlines() if line.startswith("news:")]


class TestTheSecondStepChangesOnlyTheLineOfTheVersion(MigrateTestCase):
    """Requirement The second step changes only the line of the version."""

    def test_a_file_of_version_1_holds_the_current_version_and_exits_0(self):
        # Scenario: A file of version 1
        # Fails when: a file of version 1 ends with a line of the version other than the line
        # of the current version, or the program does not exit 0
        # The file holds the current version, and the program exits 0.
        root = self.copy_fixture("version_1")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        lines = self.config(root).read_text(encoding="utf-8").splitlines()
        self.assertIn(CURRENT_LINE, lines)
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)

    def test_a_file_of_version_1_passes_the_check_script_with_no_news(self):
        # Scenario: A file of version 1
        # Fails when: the migrated file of version 1 still gets a line of news, because the
        # program stopped below the current version
        # The check script passes on the file with no line that starts with `news:`.
        root, _ = self.migrate("version_1")
        code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(news_lines(output), [], output)
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)

    def test_a_file_of_version_1_keeps_each_key_and_value(self):
        # The requirement: the step changes no key and no value.
        root = self.copy_fixture("version_1")
        before = read_config(self.config(root))
        run_migrate(root)
        after = read_config(self.config(root))
        self.assertEqual(after["version"], CURRENT_VERSION)
        before["version"] = CURRENT_VERSION
        self.assertEqual(after, before)

    def test_a_file_of_version_1_with_comments_differs_only_in_the_line_of_the_version(self):
        # Scenario A file of version 1 with comments: the new file differs from the old one
        # only in the line of the version. The bytes are compared line by line.
        root = self.copy_fixture("version_1_comments")
        old = self.config(root).read_bytes().splitlines(keepends=True)
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        new = self.config(root).read_bytes().splitlines(keepends=True)
        self.assertEqual(len(new), len(old), "the program changed the number of lines:\n%s"
                         % b"".join(new).decode("utf-8"))
        changed = [i for i, (a, b) in enumerate(zip(old, new)) if a != b]
        self.assertEqual(changed, [old.index(b"version: 1\n")],
                         "the lines that differ are not only the line of the version:\n%s"
                         % b"".join(new).decode("utf-8"))
        self.assertEqual(new[changed[0]], b"version: %d\n" % CURRENT_VERSION)

    def test_a_file_of_version_1_with_comments_prints_no_comment(self):
        # Scenario A file of version 1 with comments: the output holds no line that starts
        # with `comment:`.
        root = self.copy_fixture("version_1_comments")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        self.assertEqual([line for line in output.splitlines() if line.startswith("comment:")],
                         [], output)

    def test_a_trial_run_on_a_file_of_version_1_says_the_current_version_and_writes_nothing(self):
        # Scenario: A trial run on a file of version 1
        # Fails when: the trial run on a file of version 1 names another version than the
        # current one, or writes the file
        # The output says that the file would be at the current version, and the bytes of the
        # file are unchanged.
        root = self.copy_fixture("version_1_comments")
        before = self.config(root).read_bytes()
        code, output = run_migrate(root, "--dry-run")
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, before)
        self.assertTrue([line for line in output.splitlines()
                         if names(line, "would") and CURRENT_WORDS.search(line)],
                        "no line says that the file would be at version %d:\n%s"
                        % (CURRENT_VERSION, output))


# Requirement The third step changes only the line of the version (change wider-research-rule).
# The fixtures version_2 and version_2_comments are files of version 2 that pass the check
# script of release 0.10.0. version_2_comments holds two comment lines above `version: 2`, a
# comment on the line of `global.plannotator` and of `repo.gates.result`, and a comment line
# between the blocks `global` and `repo`.


class TestTheThirdStepChangesOnlyTheLineOfTheVersion(MigrateTestCase):
    """Requirement The third step changes only the line of the version."""

    def test_a_file_of_version_2_holds_the_current_version_and_exits_0(self):
        # Scenario: A file of version 2
        # Fails when: a file of version 2 ends with a line of the version other than the line
        # of the current version, or the program exits with another code than 0
        # The file holds the current version, the program exits 0.
        root = self.copy_fixture("version_2")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        lines = self.config(root).read_text(encoding="utf-8").splitlines()
        self.assertIn(CURRENT_LINE, lines)
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)

    def test_a_file_of_version_2_passes_the_check_script_with_no_news(self):
        # Scenario: A file of version 2
        # Fails when: the migrated file of version 2 still gets a line of news, because the
        # program stopped below the current version
        # The check script passes on the file with no line that starts with `news:`.
        root, _ = self.migrate("version_2")
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(news_lines(output), [], output)

    def test_a_file_of_version_2_keeps_each_key_and_value(self):
        # Scenario: A file of version 2
        # Fails when: the steps from version 2 to the current version change a key or a value
        # of the file
        # The requirement: the step changes no key and no value, and needs no value.
        root = self.copy_fixture("version_2")
        before = read_config(self.config(root))
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        after = read_config(self.config(root))
        self.assertEqual(after["version"], CURRENT_VERSION)
        before["version"] = CURRENT_VERSION
        self.assertEqual(after, before)

    def assert_only_the_line_of_the_version_differs(self, name):
        root = self.copy_fixture(name)
        old = self.config(root).read_bytes().splitlines(keepends=True)
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        new = self.config(root).read_bytes().splitlines(keepends=True)
        self.assertEqual(len(new), len(old), "the program changed the number of lines:\n%s"
                         % b"".join(new).decode("utf-8"))
        changed = [i for i, (a, b) in enumerate(zip(old, new)) if a != b]
        self.assertEqual(changed, [old.index(b"version: 2\n")],
                         "the lines that differ are not only the line of the version:\n%s"
                         % b"".join(new).decode("utf-8"))
        self.assertEqual(new[changed[0]], b"version: %d\n" % CURRENT_VERSION)

    def test_a_file_of_version_2_differs_only_in_the_line_of_the_version(self):
        # Scenario: A file of version 2
        # Fails when: the program changes a line of a file of version 2 other than the line of
        # the version, or writes a number there other than the current version
        # The Done when line of slice S2 of wider-research-rule: the program takes a file of
        # version 2 to the current version with no other byte changed.
        self.assert_only_the_line_of_the_version_differs("version_2")

    def test_a_file_of_version_2_with_comments_differs_only_in_the_line_of_the_version(self):
        # Scenario: A file of version 2 with comments
        # Fails when: the program drops or moves a comment of a file of version 2, or writes a
        # number on the line of the version other than the current version
        # The new file differs from the old one only in the line of the version. The bytes are
        # compared line by line.
        self.assert_only_the_line_of_the_version_differs("version_2_comments")

    def test_a_file_of_version_2_with_comments_prints_no_comment(self):
        # Scenario: A file of version 2 with comments
        # Fails when: the migration of a file of version 2 with comments prints a line that
        # starts with `comment:`, or stops below the current version
        # The output holds no line that starts with `comment:`.
        root = self.copy_fixture("version_2_comments")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        self.assertEqual([line for line in output.splitlines() if line.startswith("comment:")],
                         [], output)

    def test_a_trial_run_on_a_file_of_version_2_says_the_current_version_and_writes_nothing(self):
        # Scenario: A trial run on a file of version 2
        # Fails when: the trial run on a file of version 2 names another version than the
        # current one, or writes the file
        # The output says that the file would be at the current version, and the bytes of the
        # file are unchanged.
        root = self.copy_fixture("version_2_comments")
        before = self.config(root).read_bytes()
        code, output = run_migrate(root, "--dry-run")
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, before)
        self.assertTrue([line for line in output.splitlines()
                         if names(line, "would") and CURRENT_WORDS.search(line)],
                        "no line says that the file would be at version %d:\n%s"
                        % (CURRENT_VERSION, output))


# Requirement The step to version 4 (change workspace). The fixture version_3 is a repo file of
# version 3. version_3_comments holds two comment lines above `version: 3`, a comment on the line
# of `global.plannotator` and of `repo.side_steps`, and a comment line between the blocks
# `global` and `repo`. workspace_version_3 is a workspace file of version 3 with a comment line
# above `version: 3`, a comment on the line of `global.plannotator`, and `workspace: {}`.


class TestTheStepToVersion4(MigrateTestCase):
    """Requirement The step to version 4."""

    def assert_only_the_line_of_the_version_differs(self, name):
        root = self.copy_fixture(name)
        old = self.config(root).read_bytes().splitlines(keepends=True)
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        new = self.config(root).read_bytes().splitlines(keepends=True)
        self.assertEqual(len(new), len(old), "the program changed the number of lines:\n%s"
                         % b"".join(new).decode("utf-8"))
        changed = [i for i, (a, b) in enumerate(zip(old, new)) if a != b]
        self.assertEqual(changed, [old.index(b"version: 3\n")],
                         "the lines that differ are not only the line of the version:\n%s"
                         % b"".join(new).decode("utf-8"))
        self.assertEqual(new[changed[0]], b"version: %d\n" % CURRENT_VERSION)
        return root, output

    def test_a_file_of_version_3_holds_the_current_version_and_exits_0(self):
        # Scenario: A file of version 3
        # Fails when: a repo file of version 3 ends with a line of the version other than the
        # line of the current version, or the program exits with a code other than 0
        # The repo file holds the current version, and the program exits 0.
        root = self.copy_fixture("version_3")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        lines = self.config(root).read_text(encoding="utf-8").splitlines()
        self.assertIn(CURRENT_LINE, lines)
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)

    def test_a_file_of_version_3_passes_the_check_script_with_no_news(self):
        # Scenario: A file of version 3
        # Fails when: the migrated file of version 3 still gets a line of news, because the
        # program stopped at version 4
        # The check script passes on the file with no line that starts with `news:`.
        root, _ = self.migrate("version_3")
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(news_lines(output), [], output)

    def test_a_file_of_version_3_keeps_each_key_and_value(self):
        # Scenario: A file of version 3
        # Fails when: the steps from version 3 to the current version change a key or a value
        # of the file
        # The requirement: the step changes no key and no value.
        root = self.copy_fixture("version_3")
        before = read_config(self.config(root))
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        after = read_config(self.config(root))
        self.assertEqual(after["version"], CURRENT_VERSION)
        before["version"] = CURRENT_VERSION
        self.assertEqual(after, before)

    def test_a_file_of_version_3_differs_only_in_the_line_of_the_version(self):
        # Scenario: A file of version 3
        # Fails when: the program changes a line of a file of version 3 other than the line of
        # the version, or writes a number there other than the current version
        # The Done when line of slice S1 of the change workspace: the program takes a file of
        # version 3 to the current version with no other byte changed.
        self.assert_only_the_line_of_the_version_differs("version_3")

    def test_a_workspace_file_of_version_3_holds_the_current_version_and_an_empty_block(self):
        # Scenario: A workspace file of version 3
        # Fails when: a workspace file of version 3 loses `workspace: {}`, gets a line of the
        # version other than the current one, or changes another byte
        # The program runs on a workspace file of version 3 that holds `workspace: {}`. The file
        # holds the line of the current version and `workspace: {}`, and each other byte is
        # unchanged.
        root, _ = self.assert_only_the_line_of_the_version_differs("workspace_version_3")
        lines = self.config(root).read_text(encoding="utf-8").splitlines()
        self.assertIn(CURRENT_LINE, lines)
        self.assertIn("workspace: {}", lines)

    def test_a_file_of_version_3_with_comments_differs_only_in_the_line_of_the_version(self):
        # Scenario: A file of version 3 with comments
        # Fails when: the program drops or moves a comment of a file of version 3, or writes a
        # number on the line of the version other than the current version
        # A comment on the line of a key and a comment line between two blocks. The new file
        # differs from the old one only in the line of the version.
        self.assert_only_the_line_of_the_version_differs("version_3_comments")

    def test_a_file_of_version_3_with_comments_prints_no_comment(self):
        # Scenario: A file of version 3 with comments
        # Fails when: the migration of a file of version 3 with comments prints a line that
        # starts with `comment:`, or stops below the current version
        # The step keeps each byte of the file, so it prints no comment as removed: the output
        # holds no line that starts with `comment:`.
        root = self.copy_fixture("version_3_comments")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        self.assertEqual([line for line in output.splitlines() if line.startswith("comment:")],
                         [], output)

    def test_a_file_of_version_3_needs_no_value(self):
        # Scenario: A file of version 3
        # Fails when: a file of version 3 with no `--set` exits 3 for a value, or ends below
        # the current version
        # The requirement: the step needs no value. Without `--set`, the program exits 0, not
        # 3, and writes the current version.
        root = self.copy_fixture("version_3")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)

    def test_a_trial_run_on_a_file_of_version_3_says_the_current_version_and_writes_nothing(self):
        # Scenario: A trial run
        # Fails when: the trial run on a file of version 3 names another version than the
        # current one, or writes the file
        # The program can show its moves without a write: on a file of version 3, `--dry-run`
        # says that the file would be at the current version, and the bytes of the file are
        # unchanged.
        root = self.copy_fixture("version_3_comments")
        before = self.config(root).read_bytes()
        code, output = run_migrate(root, "--dry-run")
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, before)
        self.assertTrue([line for line in output.splitlines()
                         if names(line, "would") and CURRENT_WORDS.search(line)],
                        "no line says that the file would be at version %d:\n%s"
                        % (CURRENT_VERSION, output))


# Requirement The fifth step changes only the line of the version (change build-stages-and-tests),
# and the block "The migration step to version 5" of the interface sheet in its design: on a file
# of version 4, exit 0, and the file differs only in the digit of the line of the version; on a
# file of the current version, exit 0 with the line that the file is current, and no byte
# changed. The fixture version_4 is a repo file of version 4, workspace_version_4 a workspace file
# of version 4 that names its store, and version_4_comments a file of version 4 with comments,
# which the test of Windows line ends copies with `\r\n` at each line end. The bytes are compared
# one by one.

STORE_OF_THE_WORKSPACE = {"openspec_store": "platform-enhancements"}


def with_windows_line_ends(data):
    """The bytes of a file with `\\r\\n` at the end of each line."""
    return data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")


class TestTheFifthStepChangesOnlyTheLineOfTheVersion(MigrateTestCase):
    """Requirement The fifth step changes only the line of the version."""

    def assert_only_the_digit_of_the_version_differs(self, root):
        """Run the program on a folder whose file holds the line `version: 4`. The new bytes
        differ from the old ones only in that digit, which is now the current version. Return
        the output."""
        path = self.config(root)
        old = path.read_bytes()
        line = re.search(rb"(?m)^version: 4(?=\r?$)", old)
        self.assertIsNotNone(line, "the file holds no line `version: 4`")
        digit = line.end() - 1
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        new = path.read_bytes()
        self.assertEqual(len(new), len(old), "the program changed the length of the file:\n%r"
                         % new)
        changed = [i for i in range(len(old)) if old[i] != new[i]]
        self.assertEqual(changed, [digit], "the bytes that differ are not only the digit of the "
                         "line of the version:\n%r" % new)
        self.assertEqual(new[digit:digit + 1], str(CURRENT_VERSION).encode())
        return output

    def test_a_repo_file_of_version_4_holds_the_current_version_and_exits_0(self):
        # Scenario: A repo file of version 4
        # Fails when: the program leaves a repo file of version 4 as current, or writes a line
        # of the version other than the current one, or exits with a code other than 0
        root = self.copy_fixture("version_4")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        lines = self.config(root).read_text(encoding="utf-8").splitlines()
        self.assertIn(CURRENT_LINE, lines)
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)

    def test_a_repo_file_of_version_4_passes_the_check_script_with_no_news(self):
        # Scenario: A repo file of version 4
        # Fails when: the migrated repo file of version 4 fails the check script or still gets
        # a line that starts with `news:`
        root, _ = self.migrate("version_4")
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(news_lines(output), [], output)

    def test_a_repo_file_of_version_4_differs_only_in_the_digit_of_the_version(self):
        # Scenario: none of its own; the Done when line of slice S2 and the requirement
        # Fails when: the step to version 5 rewrites the file of version 4 in place of its one
        # digit, so that a key, a value, a quote or a blank line changes
        # The Done when line: the program takes a file of version 4 to the current version,
        # with no other byte changed.
        self.assert_only_the_digit_of_the_version_differs(self.copy_fixture("version_4"))

    def test_a_workspace_file_of_version_4_keeps_its_store_and_each_other_byte(self):
        # Scenario: A workspace file of version 4
        # Fails when: a workspace file of version 4 loses or changes
        # `workspace.openspec_store`, gets a line of the version other than the current one, or
        # changes a byte other than the digit of the version
        root = self.copy_fixture("workspace_version_4")
        self.assert_only_the_digit_of_the_version_differs(root)
        self.assertIn(CURRENT_LINE,
                      self.config(root).read_text(encoding="utf-8").splitlines())
        self.assertEqual(read_config(self.config(root))["workspace"], STORE_OF_THE_WORKSPACE)

    def test_a_file_of_version_4_with_comments_and_windows_line_ends_differs_only_in_the_digit(
            self):
        # Scenario: A file of version 4 with comments and line ends of its own
        # Fails when: the step to version 5 drops a comment or turns a `\r\n` line end into
        # `\n`
        # The copy holds a comment on the line of `global.plannotator`, a comment line between
        # the blocks `global` and `repo`, and `\r\n` at the end of each line.
        root = self.copy_fixture("version_4_comments")
        path = self.config(root)
        data = with_windows_line_ends(path.read_bytes())
        self.assertIn(b"  plannotator: on    # the owner reads the Inbox\r\n", data)
        self.assertIn(b"\r\n# The repo block: the switches, the gates and the commands.\r\n",
                      data)
        self.assertEqual(data.count(b"\n"), data.count(b"\r\n"))
        path.write_bytes(data)
        self.assert_only_the_digit_of_the_version_differs(root)

    def test_a_second_run_says_that_the_file_is_current_and_changes_no_byte(self):
        # Scenario: A second run
        # Fails when: a second run on the file that the program took to the current version
        # writes a byte, exits with a code other than 0, or does not say that the file is current
        root, _ = self.migrate("version_4")
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        after_first = self.config(root).read_bytes()
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, after_first)
        self.assertTrue(lines_naming(output, "current"),
                        "the output does not say that the file is current:\n%s" % output)

    def test_a_trial_run_on_a_file_of_version_4_says_the_current_version_and_writes_nothing(self):
        # Scenario: A trial run
        # Fails when: the trial run on a file of version 4 says nothing of the current version,
        # or writes the file
        root = self.copy_fixture("version_4")
        before = self.config(root).read_bytes()
        code, output = run_migrate(root, "--dry-run")
        self.assertEqual(code, 0, output)
        self.assert_unchanged(root, before)
        self.assertTrue([line for line in output.splitlines()
                         if names(line, "would") and CURRENT_WORDS.search(line)],
                        "no line says that the file would be at version %d:\n%s"
                        % (CURRENT_VERSION, output))


# Requirement The step to version 6 (change tracking-item), and the block "The migration program"
# of the interface sheet in its design: the step changes no key and needs no value; on a file of
# version 5, the program writes the current version on the line of the version and keeps each
# other byte. The fixture version_5 is a repo file of version 5 with comments, workspace_version_5
# a workspace file of version 5 that names its store. The bytes are compared one by one.


class TestTheStepToVersion6(MigrateTestCase):
    """Requirement The step to version 6."""

    def assert_only_the_digit_of_the_version_differs(self, root):
        """Run the program on a folder whose file holds the line `version: 5`. The new bytes
        differ from the old ones only in that digit, which is now the current version. Return
        the output."""
        path = self.config(root)
        old = path.read_bytes()
        line = re.search(rb"(?m)^version: 5(?=\r?$)", old)
        self.assertIsNotNone(line, "the file holds no line `version: 5`")
        digit = line.end() - 1
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        new = path.read_bytes()
        self.assertEqual(len(new), len(old), "the program changed the length of the file:\n%r"
                         % new)
        changed = [i for i in range(len(old)) if old[i] != new[i]]
        self.assertEqual(changed, [digit], "the bytes that differ are not only the digit of the "
                         "line of the version:\n%r" % new)
        self.assertEqual(new[digit:digit + 1], str(CURRENT_VERSION).encode())
        return output

    def test_a_file_of_version_5_holds_the_current_version_and_exits_0(self):
        # Scenario: A file of version 5
        # Fails when: the program leaves a repo file of version 5 as current, writes a line of
        # the version other than the current one, or exits with a code other than 0, such as 3 for
        # a value
        # The run gives no `--set`: the requirement says that the step needs no value.
        root = self.copy_fixture("version_5")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        lines = self.config(root).read_text(encoding="utf-8").splitlines()
        self.assertIn(CURRENT_LINE, lines)
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)

    def test_a_file_of_version_5_passes_the_check_script_with_no_news(self):
        # Scenario: A file of version 5
        # Fails when: the migrated repo file of version 5 fails the check script, or still gets
        # a line that starts with `news:`, because the program stopped below the current version
        root, _ = self.migrate("version_5")
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(news_lines(output), [], output)

    def test_a_file_of_version_5_differs_only_in_the_digit_of_the_version(self):
        # Scenario: none of its own; the Done when line of slice S1 and the requirement
        # Fails when: the steps from version 5 rewrite the file of version 5 in place of its one
        # digit, so that a key, a value, a comment, a quote or a blank line changes
        # The Done when line of slice S1 of the change tracking-item: the migration program
        # takes a version 5 file to the current version with each other byte kept.
        self.assert_only_the_digit_of_the_version_differs(self.copy_fixture("version_5"))

    def test_a_workspace_file_of_version_5_keeps_its_store_and_each_other_byte(self):
        # Scenario: A workspace file of version 5
        # Fails when: a workspace file of version 5 loses or changes
        # `workspace.openspec_store: platform-enhancements`, gets a line of the version other
        # than the line of the current version, or changes another byte
        root = self.copy_fixture("workspace_version_5")
        self.assert_only_the_digit_of_the_version_differs(root)
        self.assertIn(CURRENT_LINE,
                      self.config(root).read_text(encoding="utf-8").splitlines())
        self.assertEqual(read_config(self.config(root))["workspace"], STORE_OF_THE_WORKSPACE)


# Requirement The step to version 7 (change verify-passes-and-findings), and the block "The config
# check and the migration" of the interface sheet in its design: the step changes no key and no
# value, and needs no `--set` value; on a file of version 6, the program exits 0 and the file
# differs only in the digit of the line of the version. The fixture version_6 is a repo file of
# version 6 with comments, workspace_version_6 a workspace file of version 6 that names its store
# and its tracker. The bytes are compared one by one.

# The block `workspace` of the fixture workspace_version_6.
STORE_AND_TRACKER_OF_THE_WORKSPACE = {"openspec_store": STORE,
                                      "tracker": {"kind": "issues", "place": PLACE}}


class TestTheStepToVersion7(MigrateTestCase):
    """Requirement The step to version 7."""

    def assert_only_the_digit_of_the_version_differs(self, root):
        """Run the program on a folder whose file holds the line `version: 6`. The new bytes
        differ from the old ones only in that digit, which is now the current version. Return the
        output."""
        path = self.config(root)
        old = path.read_bytes()
        line = re.search(rb"(?m)^version: 6(?=\r?$)", old)
        self.assertIsNotNone(line, "the file holds no line `version: 6`")
        digit = line.end() - 1
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        new = path.read_bytes()
        self.assertEqual(len(new), len(old), "the program changed the length of the file:\n%r"
                         % new)
        changed = [i for i in range(len(old)) if old[i] != new[i]]
        self.assertEqual(changed, [digit], "the bytes that differ are not only the digit of the "
                         "line of the version:\n%r" % new)
        self.assertEqual(new[digit:digit + 1], str(CURRENT_VERSION).encode())
        return output

    def test_a_file_of_version_6_holds_the_current_version_and_exits_0(self):
        # Scenario: A file of version 6
        # Fails when: the program leaves a repo file of version 6 as current, writes a line of
        # the version other than the current one, or exits with a code other than 0, such as 3 for
        # a value
        # The run gives no `--set`: the requirement says that the step needs no value.
        root = self.copy_fixture("version_6")
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        lines = self.config(root).read_text(encoding="utf-8").splitlines()
        self.assertIn(CURRENT_LINE, lines)
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)

    def test_a_file_of_version_6_passes_the_check_script_with_no_news(self):
        # Scenario: A file of version 6
        # Fails when: the migrated repo file of version 6 fails the check script, or still gets
        # a line that starts with `news:`
        root, _ = self.migrate("version_6")
        self.assertEqual(read_config(self.config(root))["version"], CURRENT_VERSION)
        code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(news_lines(output), [], output)

    def test_a_file_of_version_6_differs_only_in_the_digit_of_the_version(self):
        # Scenario: A file of version 6
        # Fails when: the step to version 7 rewrites the file of version 6 in place of its one
        # digit, so that a key, a value, a comment, a quote or a blank line changes
        # The requirement: the program writes the current version on the line of the version
        # and keeps each other byte of the file; the interface sheet: the file differs only in
        # the digit of the line of the version.
        self.assert_only_the_digit_of_the_version_differs(self.copy_fixture("version_6"))

    def test_a_workspace_file_of_version_6_keeps_its_store_and_each_other_byte(self):
        # Scenario: A workspace file of version 6
        # Fails when: a workspace file of version 6 loses or changes
        # `workspace.openspec_store: platform-enhancements` or its tracker, gets a line of the
        # version other than the current one, or changes another byte
        root = self.copy_fixture("workspace_version_6")
        self.assert_only_the_digit_of_the_version_differs(root)
        self.assertIn(CURRENT_LINE,
                      self.config(root).read_text(encoding="utf-8").splitlines())
        self.assertEqual(read_config(self.config(root))["workspace"],
                         STORE_AND_TRACKER_OF_THE_WORKSPACE)


# Slice S2 of the change workspace: the two kinds of the migration program. The expected values
# come from the delta spec config-migration of the change: The program turns a file into the
# kind of its folder, The program removes what an earlier setup wrote into a workspace, The
# cleanup waits for one yes, The program keeps an openspec folder that holds work, and The repo
# kind turns a workspace file into a repo file. The form of a line of the list is not fixed: a
# test looks for the path of each item as a whole path on a line, and for each line of a guide
# by its text or by the words `build line` or `verify line` on a line that names its file.

WORKSPACE_AS_REPO = "workspace_set_up_as_repo"
WORKSPACE_FILE_IN_REPO = "workspace_file_in_repo"

# The twelve folders that `openspec init` generates under `.agents/skills/` and `.claude/skills/`
# (skills/setup/SKILL.md, The unused OpenSpec skills: the seven that setup deletes and the five
# that it keeps).
OPENSPEC_SKILLS = [
    "openspec-apply-change", "openspec-ff-change", "openspec-onboard",
    "openspec-bulk-archive-change", "openspec-new-change", "openspec-continue-change",
    "openspec-update-change", "openspec-explore", "openspec-propose", "openspec-verify-change",
    "openspec-archive-change", "openspec-sync-specs",
]

# The build line and the verify line of the repo guide, word for word as skills/setup/SKILL.md
# writes them.
BUILD_LINE = ("A request in words to build, apply or implement an OpenSpec change, or to work "
              "through its tasks, loads `idea-to-code:build` and never `openspec-apply-change`.")
VERIFY_LINE = ("A verify run on an OpenSpec change also applies `openspec/verify.md`, because "
               "the generated verify skill does not name that file.")
# The line of the owner's own in the AGENTS.md of the fixture: it mentions
# `openspec-apply-change`, and it is not the build line.
OWNER_LINE = ("Never run `openspec-apply-change` at this root: each repo below runs its own "
              "changes.")

# Each item of the cleanup list of the fixture workspace_set_up_as_repo, as a path: `openspec/`,
# the file `.openspec-target` and the twelve folders under `.agents/skills/`, the twelve folders
# under `.claude/skills/`, and the three folders that the removal leaves empty. `.claude` holds
# `.claude/settings.json`, so it is not empty and not on the list.
LISTED_PATHS = (["openspec", ".agents/skills/.openspec-target"]
                + [".agents/skills/%s" % name for name in OPENSPEC_SKILLS]
                + [".claude/skills/%s" % name for name in OPENSPEC_SKILLS]
                + [".agents/skills", ".agents", ".claude/skills"])

# What the fixture holds after `--kind workspace --yes`: each path that is not on the list.
PATHS_AFTER = {
    "i2c.yaml", "AGENTS.md", "CLAUDE.md", ".claude", ".claude/settings.json",
    "orders-service", "orders-service/AGENTS.md", "orders-service/openspec",
    "orders-service/openspec/config.yaml",
}
# The files that the cleanup keeps byte for byte.
KEPT_FILES = ["CLAUDE.md", ".claude/settings.json", "orders-service/AGENTS.md",
              "orders-service/openspec/config.yaml"]
# The lines of the AGENTS.md of the fixture that are not blank, after the cleanup: the build
# line and the verify line are gone, and every other line stays in its order.
AGENTS_LINES_AFTER = ["# The platform workspace", OWNER_LINE, "## Text rules",
                      "- Write each rule in one sentence."]

# The old file of the fixture workspace_set_up_as_repo as a workspace file: the step to version 1
# moves `parts.plannotator` and `agents.autonomy` to `global`, and the kind workspace removes
# each value of `repo`. The old file names no store, so the block `workspace` holds no key.
WORKSPACE_AS_REPO_MIGRATED = {
    "version": CURRENT_VERSION,
    "global": {"plannotator": True, "autonomy": "run"},
    "workspace": {},
}

# A repo file of the current version, for the scenario A repo file in a workspace: the block
# `repo` holds gates, commands and rules.
REPO_FILE_TEXT = CURRENT_LINE + """

global:
  plannotator: on
  autonomy: step

repo:
  specs: on
  openspec_store: "platform-enhancements"
  side_steps: on
  gates:
    plan: on
    result: off
  commands:
    check: "make check"
    test: "make test"
  rules:
    merge: "The owner merges after a review."
"""
# That file as a workspace file: `global` stays, `repo.openspec_store` becomes
# `workspace.openspec_store`.
REPO_FILE_AS_WORKSPACE = {
    "version": CURRENT_VERSION,
    "global": {"plannotator": True, "autonomy": "step"},
    "workspace": {"openspec_store": STORE},
}
# Each value of the block `repo` of that file that the kind workspace removes, with the texts
# that the output prints in full.
REPO_FILE_REMOVED_KEYS = ["repo.specs", "repo.side_steps", "repo.gates", "repo.commands",
                          "repo.rules"]
REPO_FILE_REMOVED_TEXTS = ["make check", "make test", "The owner merges after a review."]

# Change tracking-item: the tracker moves with the kind (delta spec config-migration: scenarios A
# repo file with a tracker in a workspace and A workspace file with a tracker in a repo). The
# repo file is of version 5, a version at which `repo.tracker` is a key already, so that the
# test before the code fails on the move of the tracker, not on a version that is ahead. The
# workspace file is of version 6, the first version whose block `workspace` holds `tracker`.
TRACKER = {"kind": "issues", "place": PLACE}
REPO_FILE_WITH_TRACKER_TEXT = """version: 5

global:
  plannotator: on

repo:
  specs: on
  tracker:
    kind: issues
    place: "example-org/.github"
  side_steps: on
  gates:
    plan: on
    result: on
"""
WORKSPACE_FILE_WITH_TRACKER_TEXT = """version: 6

global:
  plannotator: on

workspace:
  tracker:
    kind: issues
    place: "example-org/.github"
"""

# A folder that holds nothing of a repo: a current workspace file, and the files that setup
# writes into a workspace.
WORKSPACE_FOLDER = {
    "i2c.yaml": CURRENT_LINE + ("\n\nglobal:\n  plannotator: on\n\nworkspace:\n"
                                "  openspec_store: platform-enhancements\n"),
    "AGENTS.md": "# The platform workspace\n\n## Text rules\n\n- Write each rule in one sentence.\n",
    "CLAUDE.md": "@AGENTS.md\n",
    ".claude/settings.json": '{\n  "enabledPlugins": {\n    "idea-to-code@idea-to-code": true\n'
                             '  }\n}\n',
}


def snapshot(root):
    """Each path below a folder with what it is: a folder, the target of a link, or the bytes of
    a file."""
    found = {}
    for folder, folders, files in os.walk(str(root)):
        for name in folders + files:
            path = Path(folder) / name
            rel = path.relative_to(root).as_posix()
            if path.is_symlink():
                found[rel] = ("link", os.readlink(str(path)))
            elif path.is_dir():
                found[rel] = ("folder",)
            else:
                found[rel] = ("file", path.read_bytes())
    return found


def path_lines(output, rel):
    """The lines of the output that name `rel` as a whole path: a path that ends in it, with or
    without a last slash, and not a path that goes on below it."""
    pattern = re.compile(r"(?<![\w.-])%s/?(?![\w./-])" % re.escape(rel))
    return [line for line in output.splitlines() if pattern.search(line)]


def needs_yes_lines(output):
    return [line for line in output.splitlines() if line.strip().startswith("needs: --yes")]


class CleanupCase(MigrateTestCase):
    def write_folder(self, name, files):
        """Write a folder of files into the temporary folder; return its root."""
        root = Path(self.tmp.name) / name
        for rel, text in files.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        return root

    def add_file(self, root, rel, text="x\n"):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def trial_run(self, root, *args):
        """Run `--kind workspace --dry-run`; it lists, so it exits 0 or 3. Return the output."""
        code, output = run_migrate(root, "--kind", "workspace", "--dry-run", *args)
        self.assertIn(code, (0, 3), "the trial run did not run:\n%s" % output)
        return output

    def cleanup(self, root, *args):
        """Run `--kind workspace --yes`; it exits 0. Return the output."""
        code, output = run_migrate(root, "--kind", "workspace", "--yes", *args)
        self.assertEqual(code, 0, output)
        return output

    def assert_listed(self, output, rel):
        self.assertTrue(path_lines(output, rel), "the list does not name %s:\n%s" % (rel, output))

    def assert_not_listed(self, output, rel):
        self.assertEqual(path_lines(output, rel), [],
                         "the list names %s, which is not on it:\n%s" % (rel, output))

    def assert_guide_line_listed(self, output, guide, line, label):
        found = [out for out in output.splitlines()
                 if names(out, guide) and (line in out or re.search(r"\b%s\b" % label, out, re.I))]
        self.assertTrue(found, "the list does not name the %s of %s:\n%s" % (label, guide, output))

    def assert_each_item_listed(self, output):
        for rel in LISTED_PATHS:
            with self.subTest(item=rel):
                self.assert_listed(output, rel)
        with self.subTest(item="the build line"):
            self.assert_guide_line_listed(output, "AGENTS.md", BUILD_LINE, "build line")
        with self.subTest(item="the verify line"):
            self.assert_guide_line_listed(output, "AGENTS.md", VERIFY_LINE, "verify line")

    def assert_same_paths(self, before, after, prefix=""):
        """The paths that start with `prefix` are the same, with the same bytes."""
        keep = {rel: item for rel, item in before.items() if rel.startswith(prefix)}
        self.assertEqual({rel: item for rel, item in after.items() if rel.startswith(prefix)},
                         keep, "the program changed the folder below %r" % (prefix or "."))

    def non_blank_lines(self, path):
        return [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


class TestTheProgramTurnsAFileIntoTheKindOfItsFolder(CleanupCase):
    """Requirement The program turns a file into the kind of its folder."""

    def test_a_repo_file_in_a_workspace_becomes_a_workspace_file(self):
        # Scenario: A repo file in a workspace
        # Fails when: `--kind workspace --yes` on a repo file of the current version gives a
        # workspace file of another version, or one that keeps `repo` or loses the store
        # The file holds the current version, `global.plannotator: on` and the
        # block `workspace`; `repo.openspec_store` becomes `workspace.openspec_store`.
        root = self.write_folder("repo_file", {"i2c.yaml": REPO_FILE_TEXT})
        self.cleanup(root)
        self.assertEqual(read_config(self.config(root)), REPO_FILE_AS_WORKSPACE)
        self.assertEqual(self.config(root).read_text(encoding="utf-8").splitlines()[0],
                         CURRENT_LINE)
        self.assert_check_passes(root)

    def test_a_repo_file_in_a_workspace_names_each_value_of_the_block_repo_as_removed(self):
        # Scenario A repo file in a workspace: the output names each value of the block `repo`
        # as removed, and prints each text in full.
        root = self.write_folder("repo_file", {"i2c.yaml": REPO_FILE_TEXT})
        output = self.cleanup(root)
        for key in REPO_FILE_REMOVED_KEYS:
            with self.subTest(key=key):
                self.assert_removed(output, key)
        for text in REPO_FILE_REMOVED_TEXTS:
            with self.subTest(text=text):
                self.assertTrue([line for line in output.splitlines()
                                 if text in line and names(line, "removed")],
                                "no line prints %r as removed:\n%s" % (text, output))
        self.assertEqual(lines_naming(output, "repo.openspec_store", "removed"), [],
                         "the output names the store as removed:\n%s" % output)

    def test_a_file_from_before_the_version_in_a_workspace_becomes_a_workspace_file(self):
        # Scenario A file from before the version in a workspace: a file with the blocks
        # `parts`, `gates` and `rules` and `agents.autonomy: run` becomes a workspace file of
        # the current version that holds `global.autonomy: run`.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        self.cleanup(root)
        self.assertEqual(read_config(self.config(root)), WORKSPACE_AS_REPO_MIGRATED)
        self.assert_check_passes(root)

    def test_the_kind_is_already_right(self):
        # Scenario The kind is already right: a current workspace file in a folder that holds
        # nothing of a repo; the program exits 0 and changes no byte.
        root = self.write_folder("workspace", WORKSPACE_FOLDER)
        before = snapshot(root)
        code, output = run_migrate(root, "--kind", "workspace")
        self.assertEqual(code, 0, output)
        self.assertEqual(snapshot(root), before, "the program changed the folder:\n%s" % output)

    def test_without_kind_the_file_keeps_its_kind_and_nothing_else_changes(self):
        # Guard of the requirement: without `--kind`, the kind of the file stays, and there is
        # no cleanup list. The old file becomes a repo file, and no other path changes.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        before = snapshot(root)
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        data = read_config(self.config(root))
        self.assertIn("repo", data)
        self.assertNotIn("workspace", data)
        after = snapshot(root)
        del before["i2c.yaml"], after["i2c.yaml"]
        self.assertEqual(after, before, "the program changed a path other than i2c.yaml")

    def test_a_repo_file_with_a_tracker_in_a_workspace_keeps_the_tracker(self):
        # Scenario: A repo file with a tracker in a workspace
        # Fails when: `--kind workspace --yes` on a repo file with `repo.tracker` of kind
        # `issues` and place `example-org/.github` drops the tracker, changes its kind or its
        # place, or leaves a block `repo`
        # The file holds `workspace.tracker` with the same kind and place, and no
        # `repo.tracker`; the check script passes on it.
        root = self.write_folder("repo_file_with_tracker",
                                 {"i2c.yaml": REPO_FILE_WITH_TRACKER_TEXT})
        self.cleanup(root)
        data = read_config(self.config(root))
        self.assertNotIn("repo", data)
        self.assertEqual(data.get("workspace"), {"tracker": TRACKER})
        self.assert_check_passes(root)

    def test_a_repo_file_with_a_tracker_in_a_workspace_prints_the_tracker_as_a_move(self):
        # Scenario: A repo file with a tracker in a workspace
        # Fails when: the output names `repo.tracker` as removed, or names no move of
        # `repo.tracker` to `workspace.tracker`
        # The block "The migration program" of the interface sheet: `--kind workspace` moves
        # `repo.tracker` to `workspace.tracker`, printed as a move, as `openspec_store` is.
        root = self.write_folder("repo_file_with_tracker",
                                 {"i2c.yaml": REPO_FILE_WITH_TRACKER_TEXT})
        output = self.cleanup(root)
        self.assert_move(output, "repo.tracker", "workspace.tracker")
        self.assertEqual(lines_naming(output, "repo.tracker", "removed"), [],
                         "the output names the tracker as removed:\n%s" % output)


class TestTheProgramRemovesWhatAnEarlierSetupWroteIntoAWorkspace(CleanupCase):
    """Requirement The program removes what an earlier setup wrote into a workspace."""

    def test_a_trial_run_lists_each_item(self):
        # Scenario A trial run on a workspace set up as a repo: the output lists `openspec/`,
        # the twelve folders `openspec-*` under `.agents/skills/` and under `.claude/skills/`,
        # `.openspec-target`, the folders that the removal leaves empty, and the build line and
        # the verify line of `AGENTS.md`.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        self.assert_each_item_listed(self.trial_run(root))

    def test_a_trial_run_prints_each_value_of_the_old_file_as_removed(self):
        # Scenario A trial run on a workspace set up as a repo: the repo file is on the list;
        # each value of the block `repo` is printed as removed.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        output = self.trial_run(root)
        for text in ["The owner merges after a review.", "docs/decisions.md"]:
            with self.subTest(text=text):
                self.assertTrue([line for line in output.splitlines()
                                 if text in line and names(line, "removed")],
                                "no line prints %r as removed:\n%s" % (text, output))

    def test_a_trial_run_changes_no_byte(self):
        # Scenario A trial run on a workspace set up as a repo: no byte of the folder changes.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        before = snapshot(root)
        output = self.trial_run(root)
        self.assertEqual(snapshot(root), before, "the trial run changed the folder:\n%s" % output)

    def test_a_trial_run_lists_nothing_else(self):
        # The requirement: the list holds nothing else. `.claude` and `.claude/settings.json`
        # stay, and so does each path of a repo below the workspace.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        output = self.trial_run(root)
        for rel in [".claude", ".claude/settings.json", "CLAUDE.md"]:
            with self.subTest(path=rel):
                self.assert_not_listed(output, rel)
        self.assertNotIn("orders-service", output,
                         "the list names the repo below the workspace:\n%s" % output)

    def test_a_line_of_the_owners_own_is_not_listed(self):
        # Scenario A line of the owner's own: a line of AGENTS.md that mentions
        # `openspec-apply-change` and is not the build line word for word is not on the list.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        output = self.trial_run(root)
        self.assert_guide_line_listed(output, "AGENTS.md", BUILD_LINE, "build line")
        self.assertNotIn("at this root: each repo below", output,
                         "the list names the line of the owner's own:\n%s" % output)

    def test_a_line_of_the_owners_own_stays(self):
        # Scenario A line of the owner's own: the line is not on the list, so `--yes` keeps it.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        self.cleanup(root)
        self.assertIn(OWNER_LINE, (root / "AGENTS.md").read_text(encoding="utf-8").splitlines())

    def test_a_line_that_holds_the_build_line_and_more_stays(self):
        # Scenario A line of the owner's own: a line that holds the build line and words of the
        # owner after it is not the build line word for word, so it stays.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        longer = BUILD_LINE + " Ask the owner first."
        guide = root / "AGENTS.md"
        guide.write_text(guide.read_text(encoding="utf-8").replace(OWNER_LINE, longer),
                         encoding="utf-8")
        self.cleanup(root)
        lines = guide.read_text(encoding="utf-8").splitlines()
        self.assertIn(longer, lines)
        self.assertNotIn(BUILD_LINE, lines)

    def test_the_build_line_and_the_verify_line_in_claude_md_are_removed(self):
        # The requirement: the build line and the verify line word for word in `CLAUDE.md` are
        # on the list; the line `@AGENTS.md` stays.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        (root / "CLAUDE.md").write_text("@AGENTS.md\n\n%s\n\n%s\n" % (BUILD_LINE, VERIFY_LINE),
                                        encoding="utf-8")
        output = self.trial_run(root)
        self.assert_guide_line_listed(output, "CLAUDE.md", BUILD_LINE, "build line")
        self.cleanup(root)
        self.assertEqual(self.non_blank_lines(root / "CLAUDE.md"), ["@AGENTS.md"])

    def test_a_skill_of_the_owners_own_and_its_folder_stay(self):
        # The requirement: a folder goes only when the removal leaves it empty. A skill of the
        # owner's own under `.agents/skills/` keeps that folder.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        self.add_file(root, ".agents/skills/team-notes/README.md", "Notes of the team.\n")
        output = self.trial_run(root)
        self.assert_not_listed(output, ".agents/skills")
        self.assert_not_listed(output, ".agents/skills/team-notes")
        self.cleanup(root)
        self.assertEqual(sorted(p.name for p in (root / ".agents" / "skills").iterdir()),
                         ["team-notes"])
        self.assertEqual((root / ".agents/skills/team-notes/README.md").read_text(
            encoding="utf-8"), "Notes of the team.\n")

    def test_a_link_under_claude_skills_goes_and_its_target_outside_stays(self):
        # The requirement: each folder or link `openspec-*` under `.claude/skills/`. Setup links
        # each to its folder under `.agents/skills/`; a link to a folder outside the root goes,
        # and the folder that it points at stays.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        outside = Path(self.tmp.name) / "shared-skills" / "openspec-explore"
        outside.mkdir(parents=True)
        (outside / "README.md").write_text("A shared skill.\n", encoding="utf-8")
        skills = root / ".claude" / "skills"
        for name in OPENSPEC_SKILLS:
            shutil.rmtree(str(skills / name))
            target = outside if name == "openspec-explore" \
                else Path("..") / ".." / ".agents" / "skills" / name
            try:
                os.symlink(str(target), str(skills / name))
            except OSError as error:
                self.skipTest("no symbolic link here: %s" % error)
        self.assert_listed(self.trial_run(root), ".claude/skills/openspec-explore")
        self.cleanup(root)
        self.assertFalse(os.path.lexists(str(skills / "openspec-explore")))
        self.assertFalse(os.path.lexists(str(skills)))
        self.assertEqual((outside / "README.md").read_text(encoding="utf-8"), "A shared skill.\n")

    def copy_with_dangling_link(self):
        """Copy the fixture workspace_set_up_as_repo, and turn `.claude/skills/openspec-explore`
        into a link whose target does not exist (the owner removed the target by hand). Git
        keeps no dangling link well in a fixture folder, so the link is made here."""
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        link = root / ".claude" / "skills" / "openspec-explore"
        shutil.rmtree(str(link))
        try:
            os.symlink(str(Path("..") / ".." / ".agents" / "skills" / "openspec-gone"), str(link))
        except OSError as error:
            self.skipTest("no symbolic link here: %s" % error)
        self.assertTrue(os.path.islink(str(link)) and not link.exists())
        return root, link

    def test_a_trial_run_lists_a_dangling_link_under_claude_skills(self):
        # The requirement: each folder or link `openspec-*` under `.claude/skills/` is on the
        # list, a link whose target is gone included (W2 of verify pass 1).
        root, _ = self.copy_with_dangling_link()
        self.assert_listed(self.trial_run(root), ".claude/skills/openspec-explore")

    def test_the_cleanup_removes_a_dangling_link_under_claude_skills(self):
        # The requirement: the items of the list go after one yes; the dangling link goes, and
        # so does `.claude/skills`, which the removal leaves empty.
        root, link = self.copy_with_dangling_link()
        self.cleanup(root)
        self.assertFalse(os.path.lexists(str(link)), "the dangling link stays")
        self.assertFalse(os.path.lexists(str(root / ".claude" / "skills")),
                         "`.claude/skills` stays, though the removal leaves it empty")

    def test_a_trial_run_does_not_list_a_dangling_link_under_agents_skills(self):
        # The requirement: under `.agents/skills/` the list holds each folder `openspec-*`, and
        # a link only under `.claude/skills/`; the list holds nothing else. A link
        # `openspec-*` under `.agents/skills/` whose target is gone is no folder, so it is not
        # on the list (F1 of verify pass 2; the owner kept the spec).
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        link = root / ".agents" / "skills" / "openspec-retired"
        try:
            os.symlink(str(Path("..") / ".." / "shared-skills" / "openspec-retired"), str(link))
        except OSError as error:
            self.skipTest("no symbolic link here: %s" % error)
        self.assertTrue(os.path.islink(str(link)) and not link.exists())
        output = self.trial_run(root)
        self.assert_listed(output, ".agents/skills/openspec-explore")
        self.assert_not_listed(output, ".agents/skills/openspec-retired")

    def add_links_under_agents_skills(self, root):
        """Add two links `openspec-*` under `.agents/skills/` of the copy: `openspec-team` to a
        folder that exists, `shared-skills/team-review` of the copy, which is no folder
        `openspec-*` itself, and `openspec-retired` to nothing. Return the live link, the
        dangling link and the target folder."""
        target = root / "shared-skills" / "team-review"
        target.mkdir(parents=True)
        (target / "README.md").write_text("A skill of the team.\n", encoding="utf-8")
        skills = root / ".agents" / "skills"
        live = skills / "openspec-team"
        dangling = skills / "openspec-retired"
        try:
            os.symlink(str(Path("..") / ".." / "shared-skills" / "team-review"), str(live))
            os.symlink(str(Path("..") / ".." / "shared-skills" / "openspec-retired"),
                       str(dangling))
        except OSError as error:
            self.skipTest("no symbolic link here: %s" % error)
        self.assertTrue(os.path.islink(str(live)) and live.is_dir())
        self.assertTrue(os.path.islink(str(dangling)) and not dangling.exists())
        return live, dangling, target

    def test_a_trial_run_does_not_list_a_link_to_a_folder_under_agents_skills(self):
        # Scenario A link under the generated skills: a link `openspec-*` under
        # `.agents/skills/` to a folder that exists is not on the list of
        # `--kind workspace --dry-run` (O1 of verify pass 3).
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        self.add_links_under_agents_skills(root)
        output = self.trial_run(root)
        self.assert_listed(output, ".agents/skills/openspec-explore")
        self.assert_not_listed(output, ".agents/skills/openspec-team")
        self.assert_not_listed(output, "shared-skills/team-review")

    def test_the_cleanup_keeps_each_link_under_agents_skills(self):
        # Scenario A link under the generated skills: `--yes` keeps a link `openspec-*` under
        # `.agents/skills/`, to a folder or to nothing, and the folder that the live link
        # points at; the folders `openspec-*` there go.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        live, dangling, target = self.add_links_under_agents_skills(root)
        self.cleanup(root)
        self.assertEqual([link.name for link in (live, dangling) if os.path.islink(str(link))],
                         ["openspec-team", "openspec-retired"],
                         "a link `openspec-*` under `.agents/skills/` is gone")
        self.assertEqual(os.readlink(str(live)),
                         str(Path("..") / ".." / "shared-skills" / "team-review"))
        self.assertEqual((target / "README.md").read_text(encoding="utf-8"),
                         "A skill of the team.\n")
        self.assertFalse(os.path.lexists(str(root / ".agents" / "skills" / "openspec-explore")),
                         "the folder `.agents/skills/openspec-explore` stays")


class TestTheCleanupWaitsForOneYes(CleanupCase):
    """Requirement The cleanup waits for one yes."""

    def run_without_yes(self, root):
        code, output = run_migrate(root, "--kind", "workspace")
        self.assertEqual(code, 3, output)
        return output

    def test_no_yes_exits_3_with_the_line_needs_yes(self):
        # Scenario No yes: it exits 3 and prints `needs: --yes`.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        output = self.run_without_yes(root)
        self.assertTrue(needs_yes_lines(output), "no line `needs: --yes`:\n%s" % output)

    def test_no_yes_prints_the_list(self):
        # Scenario No yes: it prints the list.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        self.assert_each_item_listed(self.run_without_yes(root))

    def test_no_yes_changes_no_byte(self):
        # Scenario No yes: no byte of the folder changes.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        before = snapshot(root)
        output = self.run_without_yes(root)
        self.assertEqual(snapshot(root), before, "the program changed the folder:\n%s" % output)

    def test_the_yes_removes_exactly_the_list(self):
        # Scenario The yes, and the Done when line of slice S2: each listed item is gone, and
        # each path that is not on the list stays.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        self.cleanup(root)
        self.assertEqual(set(snapshot(root)), PATHS_AFTER)

    def test_the_yes_keeps_the_settings_and_each_other_file(self):
        # Scenario The yes: `.claude/settings.json` and the line `@AGENTS.md` are unchanged, and
        # so is each file of the repo below.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        before = snapshot(root)
        self.cleanup(root)
        after = snapshot(root)
        for rel in KEPT_FILES:
            with self.subTest(path=rel):
                self.assertEqual(after.get(rel), before[rel], "the program changed %s" % rel)

    def test_the_yes_keeps_the_text_rules_and_every_other_line_of_the_guide(self):
        # Scenario The yes: the section `## Text rules` is unchanged; the requirement: every
        # other line stays.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        self.cleanup(root)
        self.assertEqual(self.non_blank_lines(root / "AGENTS.md"), AGENTS_LINES_AFTER)

    def test_a_second_run_lists_nothing(self):
        # Scenario The yes: a second run lists nothing; with an empty list it needs no yes,
        # exits 0 and changes no byte.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        self.cleanup(root)
        before = snapshot(root)
        code, output = run_migrate(root, "--kind", "workspace")
        self.assertEqual(code, 0, output)
        self.assertEqual(needs_yes_lines(output), [], output)
        for rel in ["openspec", ".agents", ".agents/skills", ".claude/skills"]:
            with self.subTest(path=rel):
                self.assert_not_listed(output, rel)
        self.assertEqual(snapshot(root), before, "the second run changed the folder:\n%s"
                         % output)


class TestTheProgramKeepsAnOpenspecFolderThatHoldsWork(CleanupCase):
    """Requirement The program keeps an openspec folder that holds work."""

    def test_a_change_in_the_folder(self):
        # Scenario A change in the folder: it exits 1, names `add-login`, and no byte of the
        # folder changes.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        self.add_file(root, "openspec/changes/add-login/proposal.md", "# Add login\n")
        before = snapshot(root)
        code, output = run_migrate(root, "--kind", "workspace", "--yes")
        self.assertEqual(code, 1, output)
        self.assertTrue(lines_naming(output, "add-login"), "no line names add-login:\n%s" % output)
        self.assertEqual(snapshot(root), before, "the program changed the folder:\n%s" % output)

    def test_each_change_and_each_spec_are_named(self):
        # The requirement: it names each change and each spec.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        self.add_file(root, "openspec/changes/add-login/proposal.md", "# Add login\n")
        self.add_file(root, "openspec/changes/fix-typo/proposal.md", "# Fix a typo\n")
        self.add_file(root, "openspec/specs/billing/spec.md", "# Billing\n")
        code, output = run_migrate(root, "--kind", "workspace", "--yes")
        self.assertEqual(code, 1, output)
        for name in ["add-login", "fix-typo", "billing"]:
            with self.subTest(name=name):
                self.assertTrue(lines_naming(output, name), "no line names %s:\n%s"
                                % (name, output))

    def test_the_owner_keeps_the_folder(self):
        # Scenario The owner keeps the folder: with `--keep-openspec --yes`, `openspec/` with
        # its change stays, and each other item of the list is gone.
        root = self.copy_fixture(WORKSPACE_AS_REPO)
        self.add_file(root, "openspec/changes/add-login/proposal.md", "# Add login\n")
        before = snapshot(root)
        self.cleanup(root, "--keep-openspec")
        after = snapshot(root)
        self.assert_same_paths(before, after, "openspec")
        openspec = {rel for rel in after if rel == "openspec" or rel.startswith("openspec/")}
        self.assertEqual(set(after) - openspec, PATHS_AFTER)
        self.assertEqual(self.non_blank_lines(root / "AGENTS.md"), AGENTS_LINES_AFTER)


class TestTheRepoKindTurnsAWorkspaceFileIntoARepoFile(CleanupCase):
    """Requirement The repo kind turns a workspace file into a repo file."""

    def test_a_workspace_file_in_a_repo_becomes_a_repo_file(self):
        # Scenario A workspace file in a repo: the file is a repo file that holds the five
        # switches of a repo, at the defaults of examples/i2c.yaml, and
        # `repo.openspec_store: platform-enhancements`.
        root = self.copy_fixture(WORKSPACE_FILE_IN_REPO)
        code, output = run_migrate(root, "--kind", "repo", "--yes")
        self.assertEqual(code, 0, output)
        data = read_config(self.config(root))
        self.assertNotIn("workspace", data)
        self.assertEqual(data["version"], CURRENT_VERSION)
        self.assertEqual(data["global"]["plannotator"], True)
        repo = data["repo"]
        self.assertEqual(
            {"specs": repo.get("specs"), "side_steps": repo.get("side_steps"),
             "gates": repo.get("gates"), "openspec_store": repo.get("openspec_store")},
            {"specs": True, "side_steps": True, "gates": {"plan": True, "result": True},
             "openspec_store": STORE})

    def test_the_check_script_passes_on_the_repo_file(self):
        # Scenario A workspace file in a repo: the check script passes on it.
        root = self.copy_fixture(WORKSPACE_FILE_IN_REPO)
        code, output = run_migrate(root, "--kind", "repo", "--yes")
        self.assertEqual(code, 0, output)
        self.assertIn("repo", read_config(self.config(root)))
        self.assert_check_passes(root)

    def test_a_workspace_file_with_a_tracker_in_a_repo_keeps_the_tracker(self):
        # Scenario: A workspace file with a tracker in a repo
        # Fails when: `--kind repo --yes` on a workspace file with `workspace.tracker` of kind
        # `issues` and place `example-org/.github` drops the tracker, changes its kind or its
        # place, or leaves a block `workspace`
        # The repo file holds `repo.tracker` with the same kind and place.
        root = self.write_folder("workspace_file_with_tracker",
                                 {"i2c.yaml": WORKSPACE_FILE_WITH_TRACKER_TEXT})
        code, output = run_migrate(root, "--kind", "repo", "--yes")
        self.assertEqual(code, 0, output)
        data = read_config(self.config(root))
        self.assertNotIn("workspace", data)
        self.assertEqual(data["repo"].get("tracker"), TRACKER)

    def test_the_check_script_passes_on_the_repo_file_with_the_tracker(self):
        # Scenario: A workspace file with a tracker in a repo
        # Fails when: the repo file that `--kind repo --yes` writes from a workspace file with a
        # tracker fails the check script
        root = self.write_folder("workspace_file_with_tracker",
                                 {"i2c.yaml": WORKSPACE_FILE_WITH_TRACKER_TEXT})
        code, output = run_migrate(root, "--kind", "repo", "--yes")
        self.assertEqual(code, 0, output)
        self.assertIn("repo", read_config(self.config(root)))
        self.assert_check_passes(root)


# Slice S3 of the change workspace: the kind repo removes the two sections that setup writes
# into the guide of a workspace (delta spec config-migration: The repo kind removes what setup
# writes only into a workspace). The match rule is the block "The migration program" of the
# interface sheet, line `--kind repo`: a section counts as written by setup when its heading is
# one of the two headings of examples/workspace-guide.md and it holds each fixed line of that
# section of the template; the rows of the table of repos are not compared.
#
# The fixture repo_set_up_as_workspace is a repo whose file is a workspace file of version 4
# that names its store, with an AGENTS.md of the owner's own (a title, the section
# `## Local development` and `## Text rules`) and a CLAUDE.md with the line `@AGENTS.md`. The
# tests build the two sections at run time from the template, with the table of repos filled
# with two rows of their own, and write them into a copy of the fixture, so that the tests
# follow the template and its fixed lines are never copied into a test.

REPO_AS_WORKSPACE = "repo_set_up_as_workspace"
GUIDE_TEMPLATE_REL = "examples/workspace-guide.md"
GUIDE_TEMPLATE = REPO_ROOT / GUIDE_TEMPLATE_REL
# The heading of the owner's own section in the AGENTS.md of the fixture.
OWNER_HEADING = "## Local development"
# The two child repos of the rows that the tests fill into the table of repos.
TABLE_REPOS = ["orders-service", "billing-service"]
TABLE_LINE = re.compile(r"^\s*\|.*\|\s*$")
TABLE_SEPARATOR = re.compile(r"^\s*\|(\s*:?-{3,}:?\s*\|)+\s*$")


class RepoKindCase(CleanupCase):
    def template_sections(self):
        """The `## ` sections of the template, as (heading line, body): the body runs to the
        next `## ` heading or the end of the file. Fails when the template is missing."""
        self.assertTrue(GUIDE_TEMPLATE.is_file(), "%s does not exist" % GUIDE_TEMPLATE_REL)
        parts = re.split(r"^(## .*)$", GUIDE_TEMPLATE.read_text(encoding="utf-8"), flags=re.M)
        found = [(parts[i].rstrip(), parts[i + 1]) for i in range(1, len(parts) - 1, 2)]
        headings = [heading for heading, _ in found]
        self.assertEqual(len(found), 2, "%s holds the headings %s" % (GUIDE_TEMPLATE_REL,
                                                                      headings))
        self.assertIn("## Workspace", headings)
        return found

    def table_of(self, lines):
        """The index of the header row and the index after the last row of the table."""
        rows = [n for n, line in enumerate(lines) if TABLE_LINE.match(line)]
        self.assertTrue(len(rows) >= 2 and TABLE_SEPARATOR.match(lines[rows[1]]),
                        "the section `## Workspace` of %s holds no table with a header and a "
                        "separator row" % GUIDE_TEMPLATE_REL)
        end = rows[1] + 1
        while end < len(lines) and TABLE_LINE.match(lines[end]):
            end += 1
        return rows[0], end

    def filled(self, heading, body):
        """A section of the template as setup writes it: in `## Workspace`, the rows of the
        table of repos are two rows of the tests' own, with as many cells as the header."""
        lines = body.split("\n")
        if heading == "## Workspace":
            header, end = self.table_of(lines)
            cells = len(lines[header].strip().strip("|").split("|"))
            rows = ["| " + " | ".join([name] + ["%s, cell %d" % (name, n)
                                                for n in range(2, cells + 1)]) + " |"
                    for name in TABLE_REPOS]
            lines = lines[:header + 2] + rows + lines[end:]
        return heading + "\n".join(lines).rstrip("\n") + "\n\n"

    def guide_sections_text(self):
        """The two sections of a workspace guide, as setup writes them."""
        return "".join(self.filled(heading, body) for heading, body in self.template_sections())

    def workspace_without_a_fixed_line(self):
        """The section `## Workspace`, filled, with its first fixed line that is no row of the
        table left out; the header of the table when the section holds no other line."""
        heading, body = next(s for s in self.template_sections() if s[0] == "## Workspace")
        lines = body.split("\n")
        fixed = [n for n, line in enumerate(lines)
                 if line.strip() and not TABLE_LINE.match(line)]
        drop = fixed[0] if fixed else self.table_of(lines)[0]
        return self.filled(heading, "\n".join(lines[:drop] + lines[drop + 1:]))

    def with_guide(self, sections, guide="AGENTS.md"):
        """Copy the fixture and write `sections` into its guide: into AGENTS.md before the
        owner's section, or into CLAUDE.md after the line `@AGENTS.md`. Return the root."""
        root = self.copy_fixture(REPO_AS_WORKSPACE)
        path = root / guide
        text = path.read_text(encoding="utf-8")
        if guide == "AGENTS.md":
            self.assertIn(OWNER_HEADING, text)
            text = text.replace(OWNER_HEADING, sections + OWNER_HEADING, 1)
        else:
            text = text + "\n" + sections
        path.write_text(text, encoding="utf-8")
        return root

    def fixture_lines(self, rel):
        return self.non_blank_lines(FIXTURES / REPO_AS_WORKSPACE / rel)

    def section_lines(self, output, guide, heading):
        """The lines of the output that name the guide and the words of a heading."""
        words = heading[3:].strip()
        return [line for line in output.splitlines() if names(line, guide) and words in line]


class TestTheRepoKindRemovesTheSectionsOfAWorkspaceGuide(RepoKindCase):
    """Requirement The repo kind removes what setup writes only into a workspace."""

    def test_a_folder_set_up_as_a_workspace_by_mistake_loses_the_two_sections(self):
        # Scenario A folder set up as a workspace by mistake, and the Done when line of slice
        # S3: with `--kind repo --yes`, the section `## Workspace` and the section on shared
        # terms and decisions are gone, and the owner's section and every other line stay.
        root = self.with_guide(self.guide_sections_text())
        code, output = run_migrate(root, "--kind", "repo", "--yes")
        self.assertEqual(code, 0, output)
        self.assertEqual(self.non_blank_lines(root / "AGENTS.md"), self.fixture_lines("AGENTS.md"),
                         "AGENTS.md after the run:\n%s" % (root / "AGENTS.md").read_text(
                             encoding="utf-8"))

    def test_a_folder_set_up_as_a_workspace_by_mistake_holds_a_repo_file(self):
        # Scenario A folder set up as a workspace by mistake: the file `i2c.yaml` is a repo file.
        root = self.with_guide(self.guide_sections_text())
        code, output = run_migrate(root, "--kind", "repo", "--yes")
        self.assertEqual(code, 0, output)
        data = read_config(self.config(root))
        self.assertNotIn("workspace", data)
        self.assertEqual(data["repo"].get("openspec_store"), STORE)
        self.assert_check_passes(root)

    def test_the_trial_run_lists_the_two_sections_and_changes_no_byte(self):
        # The requirement: `--dry-run` lists the two sections, and writes nothing.
        root = self.with_guide(self.guide_sections_text())
        before = snapshot(root)
        code, output = run_migrate(root, "--kind", "repo", "--dry-run")
        self.assertIn(code, (0, 3), output)
        for heading, _ in self.template_sections():
            with self.subTest(section=heading):
                self.assertTrue(self.section_lines(output, "AGENTS.md", heading),
                                "the list does not name the section %r of AGENTS.md:\n%s"
                                % (heading, output))
        self.assertEqual(self.section_lines(output, "AGENTS.md", OWNER_HEADING), [],
                         "the list names the owner's section:\n%s" % output)
        self.assertEqual(snapshot(root), before, "the trial run changed the folder:\n%s"
                         % output)

    def test_no_yes_exits_3_and_changes_no_byte(self):
        # The requirement: without `--yes`, exit 3 with `needs: --yes`, and nothing written.
        root = self.with_guide(self.guide_sections_text())
        before = snapshot(root)
        code, output = run_migrate(root, "--kind", "repo")
        self.assertEqual(code, 3, output)
        self.assertTrue(needs_yes_lines(output), "no line `needs: --yes`:\n%s" % output)
        self.assertEqual(snapshot(root), before, "the program changed the folder:\n%s" % output)

    def test_the_two_sections_in_claude_md_are_removed(self):
        # The requirement: where `AGENTS.md` or `CLAUDE.md` holds them. The line `@AGENTS.md`
        # stays, and AGENTS.md, which holds no section of the template, is unchanged.
        root = self.with_guide(self.guide_sections_text(), guide="CLAUDE.md")
        agents = (root / "AGENTS.md").read_bytes()
        code, output = run_migrate(root, "--kind", "repo", "--yes")
        self.assertEqual(code, 0, output)
        self.assertEqual(self.non_blank_lines(root / "CLAUDE.md"), ["@AGENTS.md"])
        self.assertEqual((root / "AGENTS.md").read_bytes(), agents)

    def test_a_workspace_section_that_lacks_a_fixed_line_stays(self):
        # The interface sheet, line `--kind repo`: a section of the same heading that lacks a
        # fixed line of the template is the owner's, and stays (task 3.1, the second test).
        root = self.with_guide(self.workspace_without_a_fixed_line())
        before = (root / "AGENTS.md").read_bytes()
        code, output = run_migrate(root, "--kind", "repo", "--yes")
        self.assertEqual(code, 0, output)
        self.assertEqual((root / "AGENTS.md").read_bytes(), before,
                         "the program changed the owner's section `## Workspace`:\n%s" % output)

    def test_a_second_run_lists_nothing(self):
        # The requirement: the kind repo treats its list as the kind workspace does; after the
        # yes, a second run lists nothing, needs no yes, and changes no byte.
        root = self.with_guide(self.guide_sections_text())
        code, output = run_migrate(root, "--kind", "repo", "--yes")
        self.assertEqual(code, 0, output)
        self.assertNotIn("## Workspace", self.non_blank_lines(root / "AGENTS.md"),
                         "the first run kept the section `## Workspace`:\n%s" % output)
        before = snapshot(root)
        code, output = run_migrate(root, "--kind", "repo")
        self.assertEqual(code, 0, output)
        self.assertEqual(needs_yes_lines(output), [], output)
        self.assertEqual(snapshot(root), before, "the second run changed the folder:\n%s"
                         % output)


# Fix round 2 after verify of the change tracking-item, finding O1: the requirement The repo kind
# removes what setup writes only into a workspace lists the two sections "where `AGENTS.md` or
# `CLAUDE.md` holds them as setup wrote them", and a guide that setup wrote at version 5 or before
# holds the sections of the template of that time. The change tracking-item edited the template
# (the third place of the work in `## Workspace`, and "a tracking issue" in the section on shared
# terms and decisions), and the owner decided that the program also knows the old lines.
#
# The fixture workspace_guide_v5_in_repo is the workspace file of workspace_file_in_repo with an
# AGENTS.md that holds a title, the two sections of examples/workspace-guide.md at version 5
# (commit 84e30c5) with two rows in the table of repos, and the owner's section
# `## Local development`. Its sections are copied on purpose: they are the frozen old form, which
# no later edit of the template changes.

GUIDE_V5_IN_REPO = "workspace_guide_v5_in_repo"
GUIDE_HEADINGS = ["## Workspace", "## Shared terms and decisions"]
# The lines of the fixture's AGENTS.md that are not setup's: the title and the owner's section.
GUIDE_V5_OWNER_LINES = ["# The orders service", OWNER_HEADING,
                        "Run `make dev` to start the service and its database."]


class TestTheRepoKindRemovesTheSectionsOfAnOlderWorkspaceGuide(RepoKindCase):
    """Requirement The repo kind removes what setup writes only into a workspace, for a guide
    that setup wrote from the template of version 5."""

    def test_the_trial_run_lists_the_two_sections_of_a_version_5_guide(self):
        # Fails when: `--kind repo --dry-run` on a folder whose AGENTS.md holds the two sections
        # as setup wrote them at version 5 does not list `## Workspace` or the section on shared
        # terms and decisions, lists the owner's section, or changes a byte
        root = self.copy_fixture(GUIDE_V5_IN_REPO)
        before = snapshot(root)
        code, output = run_migrate(root, "--kind", "repo", "--dry-run")
        self.assertIn(code, (0, 3), output)
        for heading in GUIDE_HEADINGS:
            with self.subTest(section=heading):
                self.assertTrue(self.section_lines(output, "AGENTS.md", heading),
                                "the list does not name the section %r of AGENTS.md:\n%s"
                                % (heading, output))
        self.assertEqual(self.section_lines(output, "AGENTS.md", OWNER_HEADING), [],
                         "the list names the owner's section:\n%s" % output)
        self.assertEqual(snapshot(root), before, "the trial run changed the folder:\n%s"
                         % output)

    def test_the_two_sections_of_a_version_5_guide_are_removed(self):
        # Fails when: `--kind repo --yes` on a folder whose AGENTS.md holds the two sections as
        # setup wrote them at version 5 keeps a line of either section, or drops the title or a
        # line of the owner's section
        root = self.copy_fixture(GUIDE_V5_IN_REPO)
        code, output = run_migrate(root, "--kind", "repo", "--yes")
        self.assertEqual(code, 0, output)
        self.assertEqual(self.non_blank_lines(root / "AGENTS.md"), GUIDE_V5_OWNER_LINES,
                         "AGENTS.md after the run:\n%s" % (root / "AGENTS.md").read_text(
                             encoding="utf-8"))

    def test_no_yes_on_a_version_5_workspace_section_alone_exits_3_and_changes_no_byte(self):
        # Fails when: `--kind repo` without `--yes` on a folder whose AGENTS.md holds only the
        # section `## Workspace` as setup wrote it at version 5 (the fixture with its section on
        # shared terms and decisions cut out) exits other than 3, prints no line
        # `needs: --yes`, or changes a byte
        root = self.copy_fixture(GUIDE_V5_IN_REPO)
        path = root / "AGENTS.md"
        text = path.read_text(encoding="utf-8")
        start, end = text.index(GUIDE_HEADINGS[1]), text.index(OWNER_HEADING)
        path.write_text(text[:start] + text[end:], encoding="utf-8")
        before = snapshot(root)
        code, output = run_migrate(root, "--kind", "repo")
        self.assertEqual(code, 3, output)
        self.assertTrue(needs_yes_lines(output), "no line `needs: --yes`:\n%s" % output)
        self.assertEqual(snapshot(root), before, "the program changed the folder:\n%s" % output)

    def test_guard_the_trial_run_lists_the_two_sections_of_the_current_guide(self):
        # Guard, green before the fix: knowing the old lines must not cost the current ones.
        # Fails when: `--kind repo --dry-run` on the folder workspace_file_in_repo whose AGENTS.md
        # holds the two sections of the current examples/workspace-guide.md, as setup writes
        # them, does not list `## Workspace` or the section on shared terms and decisions
        root = self.copy_fixture(WORKSPACE_FILE_IN_REPO)
        self.add_file(root, "AGENTS.md", "# The orders service\n\n" + self.guide_sections_text()
                      + OWNER_HEADING + "\n\nRun `make dev` to start the service and its "
                      "database.\n")
        code, output = run_migrate(root, "--kind", "repo", "--dry-run")
        self.assertIn(code, (0, 3), output)
        for heading, _ in self.template_sections():
            with self.subTest(section=heading):
                self.assertTrue(self.section_lines(output, "AGENTS.md", heading),
                                "the list does not name the section %r of AGENTS.md:\n%s"
                                % (heading, output))


if __name__ == "__main__":
    unittest.main()
