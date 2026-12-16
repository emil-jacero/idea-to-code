"""Tests for the overview of docs/reference/ and the base rules of the reference documents.

The tests run maintainer/check_tree.py with `--tree` on copies of the repo with one planted
fault each.
"""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"
REFERENCE = Path("docs") / "reference"
OVERVIEW = REFERENCE / "README.md"

# The four phases and their 23 stages, in order (spec of idea-stages-and-ledger, "Each
# phase document holds its stages in order"; the change build-stages-and-tests gave Build its
# stage 5 Whole suite and docs, and made Trouble a branch and no stage; the change
# phases-review-ship gave Verify five stages, with no stage Result gate and hand-off, and Ship
# four, from Final review to Ready and merge).
PHASES = (
    ("Idea", ("Intake", "Facts", "Product design", "Architecture design", "Program design",
              "Slices and tests", "Write", "Checks and gate")),
    ("Build", ("Intake", "Set-up", "Tests first", "Code", "Whole suite and docs",
               "Report and hand-off")),
    ("Verify", ("Intake", "Mechanical checks", "Reading checks", "Report and verdict",
                "Fix round")),
    ("Ship", ("Final review", "Push and checks", "Archive", "Ready and merge")),
)

STAGES_HEADING = "## The phases and their stages"

# Used only while the real repo has no overview: a minimal overview with the full list.
FIXTURE_OVERVIEW = (
    "# The idea-to-code flow\n"
    "\n"
    "The flow has three levels: a phase, a stage and a step.\n"
    "\n"
    + STAGES_HEADING + "\n"
    "\n"
    + "".join(
        "%d. %s\n" % (number, phase)
        + "".join("   %d. %s\n" % (index, stage) for index, stage in enumerate(stages, 1))
        for number, (phase, stages) in enumerate(PHASES, 1)
    )
)


def run_check_tree(tree: Path | None = None) -> subprocess.CompletedProcess[str]:
    args = [sys.executable, "-I", "-B", str(CHECK_TREE)]
    if tree is not None:
        args += ["--tree", str(tree)]
    return subprocess.run(args, cwd=REPO_ROOT, capture_output=True, text=True, check=False)


def fail_lines(output: str) -> list[str]:
    return [line for line in output.splitlines() if line.startswith("FAIL")]


def committed_files(root: Path) -> list[str]:
    """The files that git would commit in `root`: tracked, and untracked but not ignored."""
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        cwd=root, capture_output=True, text=True, check=True,
    ).stdout
    return [rel for rel in out.split("\0") if rel and (root / rel).is_file()]


class TreeCopy:
    """A copy of the repo tree in a temporary folder, for one planted fault.

    The copy holds the files that git would commit, less `maintainer/`: a folder that git
    ignores (`.claude/worktrees/`, `.i2c/`) is no part of the tree, and `--tree` walks every
    file of the copy (change testing-optimization, "The tree check reads the files that git
    would commit").
    """

    def __init__(self, test: unittest.TestCase):
        self._tmp = tempfile.TemporaryDirectory()
        test.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "tree"
        self.root.mkdir()
        for rel in committed_files(REPO_ROOT):
            parts = Path(rel).parts
            if parts[0] == "maintainer" or "__pycache__" in parts:
                continue
            target = self.root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / rel, target, follow_symlinks=False)

    def path(self, rel: Path | str) -> Path:
        return self.root / rel

    def ensure_overview(self) -> Path:
        """The overview of the copy; the fixture overview when the repo has none yet."""
        path = self.path(OVERVIEW)
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(FIXTURE_OVERVIEW, encoding="utf-8")
        return path

    def append(self, rel: Path | str, title: str, fault: list[str]) -> int:
        """Append the fault lines to a reference document (made when absent).

        Returns the line number of the first fault line.
        """
        path = self.path(rel)
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# %s\n\nSome text.\n" % title, encoding="utf-8")
        text = path.read_text(encoding="utf-8")
        if not text.endswith("\n"):
            text += "\n"
        text += "\n"
        first = text.count("\n") + 1
        path.write_text(text + "\n".join(fault) + "\n", encoding="utf-8")
        return first


class TestReferenceFaultsFailCheckTree(unittest.TestCase):
    """Copies of the repo tree with one planted fault each fail check_tree.py."""

    def assertFailNames(self, res: subprocess.CompletedProcess[str], *parts: str) -> None:
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        fails = fail_lines(res.stdout)
        self.assertTrue(
            any(all(part in line for part in parts) for line in fails),
            "no FAIL line names all of %r; FAIL lines:\n%s" % (parts, "\n".join(fails)),
        )

    def test_link_to_a_missing_skill_file_fails(self):
        """Scenario: A link to a missing skill file fails check_tree.py."""
        copy = TreeCopy(self)
        copy.ensure_overview()
        target = "../../skills/slice-build/MISSING.md"
        line = copy.append(REFERENCE / "build.md", "Phase 3: Build",
                           ["See [the missing file](%s)." % target])
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "docs/reference/build.md:%d" % line, target)

    def test_link_to_a_missing_heading_fails(self):
        """Scenario: A link to a missing heading fails check_tree.py."""
        copy = TreeCopy(self)
        copy.ensure_overview()
        copy.append(REFERENCE / "build.md", "Phase 3: Build", ["More text."])
        target = "build.md#no-such-heading"
        line = copy.append(OVERVIEW, "The idea-to-code flow",
                           ["See [the build](%s)." % target])
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "docs/reference/README.md:%d" % line, target)


# The size of the old one-file flow, the word limit that the reference documents had before
# the owner took it out (spec of idea-stages-and-ledger, "Reference documents of any size
# pass check_tree.py").
OLD_LIMIT_WORDS = 19166

# A plain sentence of ten words, planted to grow a reference document.
PLAIN_SENTENCE = "The flow keeps its rules in plain words for readers."


def reference_words(root: Path) -> int:
    """The words of the documents under docs/reference/ of a tree, split on white space."""
    return sum(len(path.read_text(encoding="utf-8").split())
               for path in sorted((root / REFERENCE).rglob("*.md")))


class TestReferenceSizePassesCheckTree(unittest.TestCase):
    """Scenario: Reference documents of any size pass check_tree.py."""

    def test_reference_documents_of_any_size_pass(self):
        """Scenario: Reference documents of any size pass check_tree.py; and the Done when
        part `check_tree.py` counts no words of the reference documents."""
        copy = TreeCopy(self)
        path = copy.path(REFERENCE / "other-roads.md")
        lines = path.read_text(encoding="utf-8").splitlines()
        # The plain paragraph goes into the last section, before its closing alert, so the
        # headings, the links and the alert of the document keep their form.
        alert = max(i for i, line in enumerate(lines) if line.strip() == "> [!IMPORTANT]")
        missing = OLD_LIMIT_WORDS - reference_words(copy.root)
        count = max(missing, 0) // 10 + 50
        paragraph = [PLAIN_SENTENCE] * count
        lines[alert:alert] = paragraph + [""]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        total = reference_words(copy.root)
        self.assertGreaterEqual(total, OLD_LIMIT_WORDS,
                                "the copy holds %d words, not 19,166 or more" % total)
        res = run_check_tree(copy.root)
        output = res.stdout + res.stderr
        self.assertEqual(fail_lines(res.stdout), [], msg=output)
        self.assertEqual(res.returncode, 0, msg=output)
        for number in (str(total), "{:,}".format(total), "19166", "19,166"):
            self.assertNotIn(number, output, "the output names a word count")
        self.assertIsNone(re.search(r"\d[\d,]* words", output),
                          "the output names a word count:\n" + output)


if __name__ == "__main__":
    unittest.main()
