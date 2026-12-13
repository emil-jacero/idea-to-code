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

# The four phases and their 23 stages, in order (spec of idea-stages-and-ledger, "Each
# phase document holds its stages in order"; the change build-stages-and-tests gave Build its
# stage 5 Whole suite and docs, and made Trouble a branch and no stage).
PHASES = (
    ("Idea", ("Intake", "Facts", "Product design", "Architecture design", "Program design",
              "Slices and tests", "Write", "Checks and gate")),
    ("Build", ("Intake", "Set-up", "Tests first", "Code", "Whole suite and docs",
               "Report and hand-off")),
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


class TestOverviewOnRealRepo(unittest.TestCase):
    """Scenario: The overview lists the phases and their stages; and the Done when line of S1."""

    def test_overview_lists_four_phases_and_their_stages_in_order(self):
        """Scenario: The overview lists the phases and their stages (the four phases)."""
        # Scenario: The overview lists the phases and their stages
        # Fails when: the list of the overview still names Trouble as stage 5 of Build, or leaves out Whole suite and docs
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


def unwrapped_sentences(text: str) -> list[str]:
    """The sentences of a Markdown text whose paragraphs wrap over lines.

    The lines of a paragraph are joined first, so a sentence may wrap. A sentence ends at a
    full stop, a question mark or an exclamation mark.
    """
    out = []
    for para in re.split(r"\n\s*\n", text):
        joined = " ".join(line.strip() for line in para.splitlines())
        out += [part for part in re.split(r"(?<=[.!?])\s+", joined) if part]
    return out


def setup_doc_has_sentence(*patterns: str) -> bool:
    path = REPO_ROOT / REFERENCE / "setup.md"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    pats = [re.compile(p, re.I) for p in patterns]
    return any(all(p.search(s) for p in pats) for s in unwrapped_sentences(text))


class TestTheReferenceSaysTheFormIsNotFinal(unittest.TestCase):
    """config-form S9, requirement (project-config): The reference says that the form is not
    final. A test looks for one sentence of docs/reference/setup.md that holds each pattern
    of its point, case ignored. The words around the patterns are free."""

    def assertSentence(self, *patterns: str) -> None:
        self.assertTrue(setup_doc_has_sentence(*patterns),
                        "no sentence of docs/reference/setup.md holds all of %s" % (patterns,))

    def test_a_new_version_may_stop_the_step_commands_until_setup_has_run(self):
        # Scenario: The reference document of setup.
        self.assertSentence(r"\bversion\b", r"\bstops?\b", r"\bstep commands\b", r"\buntil\b",
                            r"\bsetup\b")

    def test_the_form_of_the_config_file_is_not_final(self):
        self.assertSentence(r"`i2c\.yaml`", r"\bform\b", r"\bnot final\b")

    def test_setup_can_run_again_at_any_time(self):
        self.assertSentence(r"\bsetup\b", r"\bagain\b", r"\bany time\b")

    def test_a_run_in_a_current_repo_changes_nothing(self):
        self.assertSentence(r"\bcurrent\b", r"\brepo\b",
                            r"\bchanges nothing\b|\bnothing changes\b|\bmakes no change")


if __name__ == "__main__":
    unittest.main()
