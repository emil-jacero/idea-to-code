"""Tests of the config version for the capture key, for slice S10 of the change context-reconcile.

The expected values come from the delta spec config-migration of the change (requirement The
capture step changes only the line of the version) and from the block "The config key" of the
interface sheet in its design. The seam is the config key: the command line of the migration
program on fixture `i2c.yaml` files, the command line of the check script, and the record of the
version under `maintainer/fixtures/setup-version/`.

The capture version is 8. The base of the branch, origin/main at 91cb192, holds version 7: the
last entry of `STEPS` in `skills/setup/migrate_config.py` and `CURRENT_VERSION` of the check
script. No branch and no change folder in flight claims version 8 (task 10.2), so the next free
version is 8.

The fixture `maintainer/fixtures/migrate_config/version_7/` is a repo file of version 7 that passes
the check script as the change verify-passes-and-findings left it. It holds a comment line above
`version: 7`, comments on the lines of `global.plannotator` and `repo.gates.result`, and a comment
line between the blocks `global` and `repo`.

The scenario "The guide holds the section" is held by check h of the tree check (the last heading
of the guide) and by the reader of verify (its six parts): no test here reads the guide (task
10.1).
"""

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
RECORDS = REPO_ROOT / "maintainer" / "fixtures" / "setup-version"

# The version that the base of the branch holds, and the capture version one above it.
BASE_VERSION = 7
CAPTURE_VERSION = 8
CAPTURE_KEY = "global.capture.proposals"

# The fixture of the version before the capture version.
VERSION_BEFORE = "version_7"

PROGRAM_REL = "skills/setup/migrate_config.py"
CHECK_REL = "skills/setup/check_config.py"
GUIDE_REL = "skills/setup/MIGRATE.md"
EXAMPLE_REL = "examples/i2c.yaml"


def run_migrate(root, *args):
    """Run the migration program on a folder; return the exit code and all output."""
    result = subprocess.run(
        [sys.executable, str(MIGRATE_CONFIG), "--root", str(root), *args],
        capture_output=True, text=True, cwd=REPO_ROOT, check=False,
    )
    return result.returncode, result.stdout + result.stderr


def run_check(root):
    """Run the check script of the kit on a folder; return the exit code and all output."""
    result = subprocess.run(
        [sys.executable, str(CHECK_CONFIG), "--root", str(root)],
        capture_output=True, text=True, cwd=REPO_ROOT, check=False,
    )
    return result.returncode, result.stdout + result.stderr


def lines_starting(output, word):
    return [line for line in output.splitlines() if line.startswith(word)]


def version_line(data):
    """The value of the line `version: <n>` of a file, as bytes, or None."""
    m = re.search(rb"(?m)^version: (\d+)(?=\r?$)", data)
    return m.group(1) if m else None


class CaptureVersionCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def copy_fixture(self, name=VERSION_BEFORE):
        root = self.tmp / name
        shutil.copytree(FIXTURES / name, root)
        return root


class TestAFileOfTheVersionBefore(CaptureVersionCase):
    """Requirement The capture step changes only the line of the version."""

    def test_the_program_takes_the_file_to_the_capture_version_and_exits_0(self):
        # Scenario: A file of the version before
        # Fails when: the program leaves a file of version 7 as current, writes a line of the
        # version other than `version: 8`, or exits with a code other than 0, such as 3 for a
        # value
        # The run gives no `--set`: the step needs no value.
        root = self.copy_fixture()
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(version_line((root / "i2c.yaml").read_bytes()),
                         str(CAPTURE_VERSION).encode(), output)

    def test_the_migrated_file_passes_the_check_script_with_no_news(self):
        # Scenario: A file of the version before
        # Fails when: the migrated file fails the check script, or the check script still
        # prints a line that starts with `news:` for it
        root = self.copy_fixture()
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(version_line((root / "i2c.yaml").read_bytes()),
                         str(CAPTURE_VERSION).encode(), output)
        code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(lines_starting(output, "news:"), [], output)


class TestAFileWithComments(CaptureVersionCase):
    """Requirement The capture step changes only the line of the version."""

    def test_the_new_file_differs_only_in_the_line_of_the_version(self):
        # Scenario: A file with comments
        # Fails when: the step rewrites the file in place of its line of the version, so that
        # a comment, a key, a value, a quote or a blank line changes, or the line of the
        # version does not become `version: 8`
        root = self.copy_fixture()
        path = root / "i2c.yaml"
        old = path.read_bytes()
        self.assertIn(b"on    # the owner reads the Inbox", old)
        self.assertIn(b"\n# The repo block", old)
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        new = path.read_bytes()
        old_lines = old.split(b"\n")
        new_lines = new.split(b"\n")
        self.assertEqual(len(new_lines), len(old_lines), "the count of lines changed:\n%r" % new)
        differ = [i for i, (a, b) in enumerate(zip(old_lines, new_lines)) if a != b]
        index = old_lines.index(b"version: %d" % BASE_VERSION)
        self.assertEqual(differ, [index], "the lines that differ are not only the line of the "
                         "version:\n%r" % new)
        self.assertEqual(new_lines[index], b"version: %d" % CAPTURE_VERSION)

    def test_the_output_holds_no_comment_line(self):
        # Scenario: A file with comments
        # Fails when: the run on a file of version 7 with comments prints a line that starts
        # with `comment:`, or does not take the file to version 8
        root = self.copy_fixture()
        code, output = run_migrate(root)
        self.assertEqual(code, 0, output)
        self.assertEqual(version_line((root / "i2c.yaml").read_bytes()),
                         str(CAPTURE_VERSION).encode(), output)
        self.assertEqual(lines_starting(output, "comment:"), [], output)


class TestATrialRun(CaptureVersionCase):
    """Requirement The capture step changes only the line of the version."""

    def test_a_trial_run_says_the_capture_version_and_writes_nothing(self):
        # Scenario: A trial run
        # Fails when: `--dry-run` on a file of version 7 prints no line that says the file
        # would be at version 8, or changes a byte of the file
        root = self.copy_fixture()
        path = root / "i2c.yaml"
        before = path.read_bytes()
        code, output = run_migrate(root, "--dry-run")
        self.assertEqual(code, 0, output)
        self.assertTrue([line for line in output.splitlines()
                         if re.search(r"\bwould\b", line)
                         and re.search(r"\bversion %d\b" % CAPTURE_VERSION, line)],
                        "no line says that the file would be at version %d:\n%s"
                        % (CAPTURE_VERSION, output))
        self.assertEqual(path.read_bytes(), before, "the trial run changed the file")


def read_keys(version):
    path = RECORDS / str(version) / "keys.txt"
    if not path.is_file():
        raise AssertionError("%s does not exist: the kit holds no record of version %d"
                             % (path.relative_to(REPO_ROOT), version))
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()]


class TestTheRecordListsTheKey(unittest.TestCase):
    """Requirement The capture step changes only the line of the version."""

    def test_the_record_of_the_capture_version_holds_the_key(self):
        # Scenario: The record lists the key
        # Fails when: the record `maintainer/fixtures/setup-version/8/` is missing, or its
        # `keys.txt` does not hold `global.capture.proposals`
        self.assertIn(CAPTURE_KEY, read_keys(CAPTURE_VERSION))

    def test_the_capture_key_is_the_one_key_that_the_record_adds(self):
        # Scenario: The record lists the key
        # Done when: the record of the version lists `global.capture.proposals`
        # Fails when: the record of version 8 drops a key of version 7, or adds a key other
        # than `global.capture.proposals`
        # The step changes no key and no value: the one new key that the check script accepts
        # is the capture key.
        keys_before = read_keys(BASE_VERSION)
        keys = read_keys(CAPTURE_VERSION)
        self.assertEqual(sorted(set(keys) - set(keys_before)), [CAPTURE_KEY])
        self.assertEqual(sorted(set(keys_before) - set(keys)), [])


def read(rel):
    path = REPO_ROOT / rel
    return path.read_text(encoding="utf-8") if path.is_file() else ""


class TestTheVersionIsTheNextFreeOne(unittest.TestCase):
    """Requirement The capture step changes only the line of the version."""

    def steps(self):
        m = re.search(r"^STEPS = \[(.*?)^\]", read(PROGRAM_REL), re.M | re.S)
        self.assertIsNotNone(m, "%s holds no list STEPS" % PROGRAM_REL)
        return [int(n) for n in re.findall(r"^\s*\((\d+),", m.group(1), re.M)]

    def test_the_last_step_is_one_above_the_version_of_the_base(self):
        # Scenario: The version is the next free one
        # Fails when: the last step of the program is not 8, one above the version 7 that the
        # program holds on the base of the branch, or the step of version 7 is gone
        steps = self.steps()
        self.assertIn(BASE_VERSION, steps)
        self.assertEqual(steps[-1], BASE_VERSION + 1)
        self.assertEqual(steps[-1], CAPTURE_VERSION)

    def test_the_four_places_hold_the_capture_version(self):
        # Scenario: The version is the next free one
        # Done when: the four places of the version agree
        # Fails when: `CURRENT_VERSION` of the check script, the last entry of `STEPS`, the last
        # heading `## Version <n>` of the migration guide or the first line of
        # examples/i2c.yaml is not 8
        # The tree check holds that the four places agree (maintainer/test_setup_version.py);
        # this test holds that they agree on the capture version.
        check = re.search(r"^CURRENT_VERSION = (\d+)\s*$", read(CHECK_REL), re.M)
        guide = re.findall(r"^## Version (\d+)\s*$", read(GUIDE_REL), re.M)
        example = read(EXAMPLE_REL).splitlines()
        places = {
            CHECK_REL: int(check.group(1)) if check else None,
            PROGRAM_REL: self.steps()[-1],
            GUIDE_REL: int(guide[-1]) if guide else None,
            EXAMPLE_REL: example[0] if example else None,
        }
        self.assertEqual(places, {CHECK_REL: CAPTURE_VERSION, PROGRAM_REL: CAPTURE_VERSION,
                                  GUIDE_REL: CAPTURE_VERSION,
                                  EXAMPLE_REL: "version: %d" % CAPTURE_VERSION})

    def test_no_version_above_the_capture_version_is_taken(self):
        # Scenario: The version is the next free one
        # Fails when: the build writes a record of a version above 8, so that the version it
        # took is not the next free one
        taken = sorted(int(p.name) for p in RECORDS.iterdir() if p.name.isdigit())
        self.assertEqual(taken[-1], CAPTURE_VERSION, "the records hold %s" % taken)


if __name__ == "__main__":
    unittest.main()
