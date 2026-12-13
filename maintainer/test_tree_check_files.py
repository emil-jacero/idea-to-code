"""Tests for the files that maintainer/check_tree.py reads (change testing-optimization, slice S1).

Requirement of the tree-check spec: "The tree check reads the files that git would commit".
Run with no `--tree`, the check reads the files that
`git ls-files --cached --others --exclude-standard` lists from the root of the repo, and no
file that git ignores; the checks that look for a folder on disk use the same list. Run with
`--tree <folder>`, it reads every file of that folder, as before.

The tests run `maintainer/check_tree.py` as a command. A run with no option goes on a temporary
git repo: a copy of the files git would commit in this repo, committed, with a planted
untracked or ignored file, and the copy's own `maintainer/check_tree.py` (the script takes its
repo root from its own place). A run with `--tree` goes on a copied folder that is no git repo.
"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

# A line that the leak check finds: a local path (spec, "a file ... that holds a local path").
LEAK_LINE = "The notes stand in /home/someone/notes.txt on the laptop."


def repo_files(root: Path) -> list[str]:
    """The files that git would commit in `root`, as paths relative to it."""
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=root, capture_output=True, text=True, check=True,
    ).stdout
    return [rel for rel in out.split("\0") if rel and (root / rel).is_file()]


def copy_files(src: Path, dst: Path) -> None:
    for rel in repo_files(src):
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / rel, target, follow_symlinks=False)


def git(cwd: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
         "-c", "commit.gpgsign=false", "-c", "init.defaultBranch=main", *args],
        cwd=cwd, capture_output=True, text=True, check=True,
    )


def plant(root: Path, rel: str, leak_at: int) -> None:
    """Write a file whose line `leak_at` (from 1) holds a local path."""
    lines = ["# Scratch notes", ""] + ["Some text."] * max(0, leak_at - 3) + [LEAK_LINE]
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_check(script_root: Path, tree: Path | None = None) -> subprocess.CompletedProcess[str]:
    args = [sys.executable, "-I", "-B", str(script_root / "maintainer" / "check_tree.py")]
    if tree is not None:
        args += ["--tree", str(tree)]
    return subprocess.run(args, cwd=script_root, capture_output=True, text=True, check=False,
                          timeout=600)


def fail_lines(output: str) -> list[str]:
    return [line for line in output.splitlines() if line.startswith("FAIL")]


class GitRepoCopy:
    """A temporary git repo: the files git would commit here, committed, and `.i2c/` ignored."""

    def __init__(self, test: unittest.TestCase):
        tmp = tempfile.TemporaryDirectory()
        test.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "repo"
        self.root.mkdir()
        copy_files(REPO_ROOT, self.root)
        ignore = self.root / ".gitignore"
        text = ignore.read_text(encoding="utf-8") if ignore.exists() else ""
        if text and not text.endswith("\n"):
            text += "\n"
        ignore.write_text(text + ".i2c/\n", encoding="utf-8")
        git(self.root, "init", "-q")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "copy")

    def ignored(self, rel: str) -> bool:
        done = subprocess.run(["git", "check-ignore", "-q", rel], cwd=self.root, check=False)
        return done.returncode == 0

    def untracked(self, rel: str) -> bool:
        out = subprocess.run(["git", "ls-files", "--others", "--exclude-standard", "--", rel],
                             cwd=self.root, capture_output=True, text=True, check=True).stdout
        return out.strip() == rel


class TestRunWithNoOptionReadsTheGitList(unittest.TestCase):
    """The tree check with no option, on a temporary git repo."""

    def test_an_ignored_file_is_not_read(self):
        """Scenario: An ignored file is not read.

        Fails when: the check with no option walks the disk and reads a file under an
        ignored folder, so the local path in `.i2c/` gives a FAIL line.
        """
        repo = GitRepoCopy(self)
        rel = ".i2c/runs/scratch/notes.md"
        plant(repo.root, rel, leak_at=3)
        self.assertTrue(repo.ignored(rel), "the fixture is wrong: git does not ignore %s" % rel)
        res = run_check(repo.root)
        named = [line for line in fail_lines(res.stdout) if ".i2c/" in line]
        self.assertEqual(named, [], "the check reads an ignored file:\n%s" % "\n".join(named))

    def test_an_ignored_folder_under_skills_is_no_skill_folder(self):
        """Requirement: the checks that look for a folder on disk use the same list.

        Fails when: the skill-folder check lists the folders on disk, so an ignored folder
        under `skills/` gives a FAIL line.
        """
        repo = GitRepoCopy(self)
        ignore = repo.root / ".gitignore"
        ignore.write_text(ignore.read_text(encoding="utf-8") + "skills/scratch-notes/\n",
                          encoding="utf-8")
        git(repo.root, "add", ".gitignore")
        git(repo.root, "commit", "-q", "-m", "ignore a scratch folder")
        rel = "skills/scratch-notes/notes.md"
        plant(repo.root, rel, leak_at=3)
        self.assertTrue(repo.ignored(rel), "the fixture is wrong: git does not ignore %s" % rel)
        res = run_check(repo.root)
        named = [line for line in fail_lines(res.stdout) if "scratch-notes" in line]
        self.assertEqual(named, [], "the check reads an ignored folder:\n%s" % "\n".join(named))
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_an_untracked_file_is_read(self):
        """Scenario: An untracked file is read. A guard: the walk reads it today too.

        Fails when: the file list leaves out a file that git does not track yet and does
        not ignore, so a new file with a local path passes the check.
        """
        repo = GitRepoCopy(self)
        rel = "skills/tdd/scratch-notes.md"
        plant(repo.root, rel, leak_at=4)
        self.assertTrue(repo.untracked(rel), "the fixture is wrong: %s is not untracked" % rel)
        res = run_check(repo.root)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        named = [line for line in fail_lines(res.stdout) if "%s:4" % rel in line]
        self.assertTrue(
            any("/home/" in line for line in named),
            "no FAIL line names %s:4 with the local path; FAIL lines:\n%s"
            % (rel, "\n".join(fail_lines(res.stdout))),
        )


class TestRunWithTreeWalksTheFolder(unittest.TestCase):
    """The tree check with `--tree`, on a copied folder that is no git repo."""

    def test_a_copied_folder_is_walked(self):
        """Scenario: A copied folder is walked. A guard: the walk stays for `--tree`.

        Fails when: `--tree` reads a git list in place of every file of the folder, so a
        file of a folder that is no git repo goes unread.
        """
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        tree = Path(tmp.name) / "tree"
        tree.mkdir()
        copy_files(REPO_ROOT, tree)
        self.assertFalse((tree / ".git").exists())
        rel = ".i2c/runs/scratch/notes.md"
        plant(tree, rel, leak_at=3)
        res = run_check(REPO_ROOT, tree)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        named = [line for line in fail_lines(res.stdout) if "%s:3" % rel in line]
        self.assertTrue(
            named,
            "no FAIL line names %s; FAIL lines:\n%s" % (rel, "\n".join(fail_lines(res.stdout))),
        )


if __name__ == "__main__":
    unittest.main()
