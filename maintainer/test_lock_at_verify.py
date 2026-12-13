"""Tests for the test lock at verify (change testing-optimization, slice S5).

Seam: the build rule for text-only slices, at the code that holds it: the `sh` block of the
section `## Test lock at verify` in `skills/slice-build/CHECKS.md`. The test takes that block
from the file, fills its placeholders (`B`, the test-file patterns, the change name) and runs
it with `sh` in a temporary git repo: a base commit on `main` with two test files and a change
folder that holds a `build-report.md`, then one commit on a working branch that deletes a test
file. Expected values come from the requirement "The test lock accepts the commit of a
text-only slice" of the slice-build delta spec of the change.
"""

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECKS_MD = REPO_ROOT / "skills" / "slice-build" / "CHECKS.md"
CHANGE = "the-change"
PATTERN = ":(glob)maintainer/test_*.py"


def lock_block() -> str:
    """The `sh` block of the section Test lock at verify, with its placeholders filled."""
    text = CHECKS_MD.read_text(encoding="utf-8")
    section = text.split("## Test lock at verify", 1)[1].split("\n## ", 1)[0]
    match = re.search(r"```sh\n(.*?)```", section, re.S)
    assert match, "CHECKS.md: Test lock at verify holds no sh block"
    block = match.group(1)
    block = block.replace("B=<default branch>", "B=main")
    block = block.replace("set -- <test-file patterns>", "set -- '%s'" % PATTERN)
    return block.replace("<change>", CHANGE)


def git_env() -> dict:
    """No `GIT_*` variable of the caller and no config file of the user or the machine."""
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


class LockRepo:
    """A temporary git repo: a base commit on `main`, then a working branch."""

    def __init__(self, test: unittest.TestCase):
        self.root = Path(tempfile.mkdtemp(prefix="test-lock-"))
        test.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.git("init", "-q", "-b", "main")
        (self.root / "maintainer").mkdir()
        for name in ("test_one.py", "test_two.py"):
            (self.root / "maintainer" / name).write_text("import unittest\n")
        report = self.root / "openspec" / "changes" / CHANGE / "build-report.md"
        report.parent.mkdir(parents=True)
        report.write_text("# Build report\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "chore: base")
        self.git("checkout", "-q", "-b", "work")

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], cwd=self.root, env=git_env(), check=True,
                              capture_output=True, text=True).stdout

    def delete_in_commit(self, path: str, message: str) -> str:
        """Delete a test file in one commit; return its short hash."""
        self.git("rm", "-q", path)
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "--short", "HEAD").strip()

    def run_lock(self) -> str:
        result = subprocess.run(["sh", "-c", lock_block()], cwd=self.root, env=git_env(),
                                capture_output=True, text=True, timeout=60)
        return result.stdout + result.stderr


class TheLockAcceptsACommitWithTheTextOnlyTrailer(unittest.TestCase):
    """Scenario The test lock accepts a commit with the Text-Only trailer."""

    def test_a_commit_with_text_only_s4_that_deletes_a_test_file_draws_no_offence(self):
        """Fails when: the lock reports an offence for a commit that carries `Text-Only: S4`
        and deletes a test file."""
        repo = LockRepo(self)
        repo.delete_in_commit("maintainer/test_one.py",
                              "docs(skills): build the text-only slice\n\nText-Only: S4\n")
        output = repo.run_lock()
        self.assertNotIn("SETUP FAILED", output, output)
        self.assertNotRegex(output, r"(?m)^OFFENCE ", "the lock reports an offence:\n" + output)


class TheLockStillReportsACommitWithNeitherTrailer(unittest.TestCase):
    """Scenario The test lock still reports a commit with neither trailer.

    Guard: the lock already reports such a commit; this test keeps that behaviour."""

    def test_a_commit_with_no_trailer_that_deletes_a_test_file_draws_an_offence(self):
        """Fails when: the lock reports no offence for a commit with no `Tests-For` and no
        `Text-Only` trailer that deletes a test file, or does not list the deleted file."""
        repo = LockRepo(self)
        short = repo.delete_in_commit("maintainer/test_two.py", "docs(skills): drop a test")
        output = repo.run_lock()
        self.assertNotIn("SETUP FAILED", output, output)
        lines = output.splitlines()
        offence = "OFFENCE %s docs(skills): drop a test" % short
        self.assertIn(offence, lines, "the lock reports no offence for the commit:\n" + output)
        after = lines[lines.index(offence) + 1:]
        self.assertTrue(after and after[0].split() == ["D", "maintainer/test_two.py"],
                        "the deleted test file is not listed under the offence:\n" + output)


if __name__ == "__main__":
    unittest.main()
