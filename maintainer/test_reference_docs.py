"""Tests for the overview of docs/reference/ and the base rules of the reference documents.

The tests run maintainer/check_tree.py on the real repo, and with `--tree` on copies of
the repo with one planted fault each.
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

BASELINE_WORD_COUNT = 19166

# The four phases and their 23 stages, in order (spec of idea-stages-and-ledger, "Each
# phase document holds its stages in order").
PHASES = (
    ("Idea", ("Intake", "Facts", "Product design", "Architecture design", "Program design",
              "Slices and tests", "Write", "Checks and gate")),
    ("Build", ("Intake", "Set-up", "Tests first", "Code", "Trouble", "Report and hand-off")),
    ("Verify", ("Intake", "Repo checks", "Review", "Report and verdict", "Fix round",
                "Result gate and hand-off")),
    ("Ship", ("Archive", "Pull request", "Merge")),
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


def overview_section(text: str) -> str:
    """The text of the section `## The phases and their stages`, up to the next `## ` heading."""
    lines = text.splitlines()
    try:
        start = next(i for i, line in enumerate(lines) if line.strip() == STAGES_HEADING)
    except StopIteration:
        raise AssertionError("docs/reference/README.md has no line `%s`" % STAGES_HEADING)
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
               len(lines))
    return "\n".join(lines[start:end])


class TreeCopy:
    """A copy of the repo tree in a temporary folder, for one planted fault."""

    def __init__(self, test: unittest.TestCase):
        self._tmp = tempfile.TemporaryDirectory()
        test.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name) / "tree"
        shutil.copytree(
            REPO_ROOT, self.root, symlinks=True,
            ignore=shutil.ignore_patterns(".git", "__pycache__", "maintainer"),
        )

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


class TestOverviewOnRealRepo(unittest.TestCase):
    """Scenario: The overview lists the phases and their stages; and the Done when line of S1."""

    def test_overview_lists_four_phases_and_their_stages_in_order(self):
        """Scenario: The overview lists the phases and their stages (the four phases)."""
        self.assertEqual([phase for phase, _ in PHASES], ["Idea", "Build", "Verify", "Ship"])
        path = REPO_ROOT / OVERVIEW
        self.assertTrue(path.is_file(), "docs/reference/README.md is absent")
        section = overview_section(path.read_text(encoding="utf-8"))
        pos = 0
        for phase, stages in PHASES:
            match = re.compile(r"\b%s\b" % re.escape(phase)).search(section, pos)
            self.assertIsNotNone(match, "phase `%s` is not in the list in order" % phase)
            pos = match.end()
            for stage in stages:
                match = re.compile(r"\b%s\b" % re.escape(stage)).search(section, pos)
                self.assertIsNotNone(
                    match, "stage `%s` of phase `%s` is not in the list in order" % (stage, phase))
                pos = match.end()

    def test_overview_names_the_three_levels_and_the_rules_of_every_phase(self):
        path = REPO_ROOT / OVERVIEW
        self.assertTrue(path.is_file(), "docs/reference/README.md is absent")
        text = path.read_text(encoding="utf-8").lower()
        for words in ("phase", "stage", "step", "step command", "ledger", "run folder"):
            self.assertIn(words, text, "the overview does not name `%s`" % words)

    def test_check_tree_passes_on_the_real_repo(self):
        res = run_check_tree()
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("0 failed, 0 failures", res.stdout)


class TestReferenceFaultsFailCheckTree(unittest.TestCase):
    """Copies of the repo tree with one planted fault each fail check_tree.py."""

    def assertFailNames(self, res: subprocess.CompletedProcess[str], *parts: str) -> None:
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        fails = fail_lines(res.stdout)
        self.assertTrue(
            any(all(part in line for part in parts) for line in fails),
            "no FAIL line names all of %r; FAIL lines:\n%s" % (parts, "\n".join(fails)),
        )

    def test_overview_without_a_stage_fails(self):
        """Scenario: An overview that leaves out a stage fails check_tree.py."""
        copy = TreeCopy(self)
        path = copy.ensure_overview()
        lines = path.read_text(encoding="utf-8").splitlines()
        start = next(i for i, line in enumerate(lines) if line.strip() == STAGES_HEADING)
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("## ")),
                   len(lines))
        kept = [line for i, line in enumerate(lines)
                if not (start < i < end and "Tests first" in line)]
        self.assertLess(len(kept), len(lines), "the overview list never names `Tests first`")
        path.write_text("\n".join(kept) + "\n", encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "docs/reference/README.md", "Tests first")

    def test_details_element_in_a_reference_document_fails(self):
        """Scenario: A details element in a reference document fails check_tree.py."""
        copy = TreeCopy(self)
        copy.ensure_overview()
        line = copy.append(REFERENCE / "setup.md", "Setting up a project",
                           ["<details>", "<summary>More</summary>", "", "Hidden text.", "",
                            "</details>"])
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "docs/reference/setup.md:%d" % line)

    def test_blockquote_that_is_no_alert_fails(self):
        """Scenario: A blockquote that is no alert fails check_tree.py."""
        copy = TreeCopy(self)
        copy.ensure_overview()
        line = copy.append(REFERENCE / "other-roads.md", "Other roads",
                           ["> **Note:** text"])
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "docs/reference/other-roads.md:%d" % line)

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

    def test_reference_documents_at_the_baseline_size_fail(self):
        """Scenario: Reference documents at the baseline size fail check_tree.py."""
        copy = TreeCopy(self)
        reference = copy.path(REFERENCE)
        if reference.exists():
            shutil.rmtree(reference)
        reference.mkdir(parents=True)
        words = ["word"] * BASELINE_WORD_COUNT
        body = "\n".join(" ".join(words[i:i + 20]) for i in range(0, len(words), 20))
        (reference / "README.md").write_text(body + "\n", encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        fails = fail_lines(res.stdout)
        self.assertTrue(
            any("19166" in line or "19,166" in line for line in fails),
            "no FAIL line names the word count 19166; FAIL lines:\n%s" % "\n".join(fails),
        )


if __name__ == "__main__":
    unittest.main()
