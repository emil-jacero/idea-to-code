"""Tests for skills/setup/migrate_config.py, run as a command on old example files.

Each fixture under maintainer/fixtures/migrate_config/ is the root of a repo that holds one
i2c.yaml of the old form. Each passes the check script of release 0.7.0, apart from
`older_keys`: it holds `parts.review_tool` and `parts.chief_of_staff`, which release 0.7.0
refuses, and it passes the check script of release 0.5.0. A test copies a fixture into a
temporary folder, runs the program on the copy, and reads the exit code, the output and the
bytes of the file. The check script of the kit judges each migrated file.

The expected values come from the change config-form: its delta spec of the config migration,
and the table "What the first step does with each key" in its design. The command line and the
exit codes come from the design, "A program migrates the file, and a guide holds the rest".
The words of the report are not fixed: a test looks for the keys, the values and the words
that a scenario names, not for the form of a line.
"""

import importlib.util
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
                     "release_rules_off"]

# A file of a version above the current one, which is 1 in this change.
AHEAD_TEXT = """version: 2
global:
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

# The fixture every_part_off after the first step, by the table of the design.
EVERY_PART_OFF_MIGRATED = {
    "version": 1,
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
            "own": {"tracking": TRACKING_OFF},
        },
    },
}

# The fixture every_part_on after the first step, with the two values given.
EVERY_PART_ON_MIGRATED = {
    "version": 1,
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
        # Scenario A file from before the version: the blocks `parts` and `gates`, no value
        # needed.
        root, _ = self.migrate("every_part_off")
        data = read_config(self.config(root))
        self.assertEqual(sorted(data), ["global", "repo", "version"])
        self.assertEqual(data["version"], 1)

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
        # Scenario A file that is ahead: version 2, above the current version 1.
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
        # the design; a switch of a part that is off gives no key, so it is removed.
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
            ("rules.tracking", "repo.rules.own.tracking"),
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
        self.assertEqual(lines[0], "version: 1")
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
        self.assertEqual(first, "version: 1")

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
        # Scenario A workspace file: the old file holds only `workspace.plannotator: on`.
        root, _ = self.migrate("workspace_only")
        path = self.config(root)
        self.assertEqual(path.read_text(encoding="utf-8").splitlines()[0], "version: 1")
        self.assertEqual(read_config(path),
                         {"version": 1, "global": {"plannotator": True}, "workspace": {}})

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

    def test_the_sentence_on_tracking_moves_to_the_rules_of_the_project(self):
        # Scenario The sentence on tracking.
        root, _ = self.migrate("every_part_off")
        own = read_config(self.config(root))["repo"]["rules"]["own"]
        self.assertEqual(own["tracking"], TRACKING_OFF)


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


if __name__ == "__main__":
    unittest.main()
