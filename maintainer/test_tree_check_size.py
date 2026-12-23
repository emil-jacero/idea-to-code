"""Tests of the size line of the tree check, slice S1 of skills-prompt-audit.

Seam: `maintainer/check_tree.py` run as a command (design.md, seam map, row The size line of the
tree check): with `--tree` on a copy of the repo tree (TreeCopy of
maintainer/test_reference_docs.py: the files that git would commit, less `maintainer/`), in which
a test sets the body of a `SKILL.md` to a known count of characters. The test reads the exit
code, the `NOTE`, `FAIL`, `PASS` and `SKIP` lines and the summary line.

Expected values come from the tree-check delta spec of the change (The tree check prints the size
of each large skill file and fails nothing for it) and the block The size line of the tree check
of the interface sheet of design.md:

- The size line is `NOTE  size     <path>  <count> characters, over 20000`, one for each
  `SKILL.md` directly in a folder under `skills/` whose body holds more than 20,000 characters,
  and none for a body of 20,000 or fewer, nor for any other file.
- The body is the text after the closing line of the front matter; a file with no front matter
  counts as a whole. The count is of characters, not of bytes.
- The size lines stand after the lines of the checks and before the summary line, in the order of
  their paths. A size line is no check: the exit code and the summary line stay as they are.
- A wrong call prints the usage line and no size line and exits 2; `--tree` with a path that is
  no folder prints one `FAIL` line and no size line and exits 1.

A test that wants no size line for one file plants a second file over the figure as a control
(`skills/research/SKILL.md`, 20,001 characters), so that it fails while the tree check prints no
size line at all. A guard test passes before the size line exists: it holds a behaviour of the
tree check that the change keeps.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from maintainer.test_reference_docs import CHECK_TREE, REPO_ROOT, TreeCopy, run_check_tree
from maintainer.test_tree_check_rules import fails, shown

TDD = "skills/tdd/SKILL.md"
RESEARCH = "skills/research/SKILL.md"
LEDGER = "skills/grilling/LEDGER.md"

# The front matter of a SKILL.md: from the opening `---` line through the closing `---` line.
FRONT_MATTER = re.compile(r"\A---\n.*?\n---\n", re.S)

# One line of filler: plain words, no link, no path, no name that a check looks for.
FILLER = "Filler text of the size test, in plain words and with no link.\n"
# The same with a character of three bytes, for the edge of characters against bytes.
WIDE_FILLER = "Filler text of the size test → in plain words and with no link.\n"


def size_line(rel: str, count: int) -> str:
    """The size line of the interface sheet for `rel` and `count`."""
    return "NOTE  size     %s  %d characters, over 20000" % (rel, count)


def text_of(count: int, filler: str = FILLER) -> str:
    """A text of exactly `count` characters that ends with a newline."""
    text = filler * (count // len(filler) + 1)
    return text[:count - 1] + "\n"


def front_matter(copy: TreeCopy, rel: str) -> str:
    match = FRONT_MATTER.match(copy.path(rel).read_text(encoding="utf-8"))
    if not match:
        raise AssertionError("%s holds no front matter: the fixture is wrong" % rel)
    return match.group(0)


def set_body(copy: TreeCopy, rel: str, count: int, filler: str = FILLER) -> None:
    """Keep the front matter of `rel` and give it a body of exactly `count` characters."""
    copy.path(rel).write_text(front_matter(copy, rel) + text_of(count, filler), encoding="utf-8")


def plant_control(copy: TreeCopy) -> None:
    """Give `skills/research/SKILL.md` a body of 20,001 characters: a file that must get a size
    line, so that a test of a missing size line cannot pass on a check that prints none."""
    set_body(copy, RESEARCH, 20001)


def notes(res: subprocess.CompletedProcess[str]) -> list[str]:
    return [line for line in res.stdout.splitlines() if line.startswith("NOTE")]


def notes_naming(res: subprocess.CompletedProcess[str], rel: str) -> list[str]:
    """The NOTE lines that name `rel` as a word of their own."""
    return [line for line in notes(res) if rel in line.split()]


def summary(res: subprocess.CompletedProcess[str]) -> list[str]:
    return [line for line in res.stdout.splitlines() if re.match(r"# \d+ checks, ", line)]


def run_args(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, "-I", "-B", str(CHECK_TREE), *args], cwd=REPO_ROOT,
                          capture_output=True, text=True, check=False)


class Case(unittest.TestCase):
    def assertControlNoted(self, res) -> None:
        self.assertIn(size_line(RESEARCH, 20001), notes(res),
                      "the control file gets no size line; output:\n%s" % res.stdout)

    def assertNotNoted(self, res, rel: str) -> None:
        self.assertEqual(notes_naming(res, rel), [], "a NOTE line names %s" % rel)


class ASkillFileOverTheFigure(Case):
    """Scenario: A skill file over the figure."""

    def test_a_body_of_20001_characters_prints_its_size_line(self):
        """Scenario: A skill file over the figure

        Fails when: the tree check prints no size line for a body of 20,001 characters, prints
        it in another form than `NOTE  size     <path>  <count> characters, over 20000`, prints
        another count (such as one that holds the front matter), or prints it twice.
        """
        copy = TreeCopy(self)
        set_body(copy, TDD, 20001)
        res = run_check_tree(copy.root)
        self.assertEqual(notes_naming(res, TDD), [size_line(TDD, 20001)], msg=res.stdout)

    def test_the_count_is_of_characters_and_not_of_bytes(self):
        """Scenario: A skill file over the figure
        The edge: a body of 20,001 characters that holds more than 20,001 bytes.

        Fails when: the size line counts bytes, so it names a count above 20001 for a body of
        20,001 characters with characters of three bytes.
        """
        copy = TreeCopy(self)
        set_body(copy, TDD, 20001, WIDE_FILLER)
        body = copy.path(TDD).read_text(encoding="utf-8")[len(front_matter(copy, TDD)):]
        self.assertGreater(len(body.encode("utf-8")), 20001, "the fixture holds no wide body")
        res = run_check_tree(copy.root)
        self.assertEqual(notes_naming(res, TDD), [size_line(TDD, 20001)], msg=res.stdout)


class ASkillFileAtTheFigure(Case):
    """Scenario: A skill file at the figure."""

    def test_a_body_of_20000_characters_prints_no_size_line(self):
        """Scenario: A skill file at the figure

        Fails when: the tree check prints a size line for a body of exactly 20,000 characters
        (a test of at least, in place of more than, the figure), or prints no size line at all
        (the control file of 20,001 characters gets none).
        """
        copy = TreeCopy(self)
        set_body(copy, TDD, 20000)
        plant_control(copy)
        res = run_check_tree(copy.root)
        self.assertControlNoted(res)
        self.assertNotNoted(res, TDD)

    def test_a_body_of_20000_characters_and_more_bytes_prints_no_size_line(self):
        """Scenario: A skill file at the figure
        The edge: a body of 20,000 characters that holds more than 20,000 bytes.

        Fails when: the tree check counts bytes, so a body of 20,000 characters with characters
        of three bytes gets a size line; or it prints no size line at all.
        """
        copy = TreeCopy(self)
        set_body(copy, TDD, 20000, WIDE_FILLER)
        plant_control(copy)
        res = run_check_tree(copy.root)
        self.assertControlNoted(res)
        self.assertNotNoted(res, TDD)


class TheFrontMatterIsNotCounted(Case):
    """Scenario: The front matter is not counted."""

    def test_a_file_over_the_figure_whose_body_holds_19990_characters_prints_no_size_line(self):
        """Scenario: The front matter is not counted

        Fails when: the tree check counts the whole file, front matter included, so a file of
        more than 20,000 characters whose body holds 19,990 gets a size line; or it prints no
        size line at all.
        """
        copy = TreeCopy(self)
        set_body(copy, TDD, 19990)
        whole = copy.path(TDD).read_text(encoding="utf-8")
        self.assertGreater(len(whole), 20000, "the fixture holds 20,000 characters or fewer")
        plant_control(copy)
        res = run_check_tree(copy.root)
        self.assertControlNoted(res)
        self.assertNotNoted(res, TDD)


class ASkillFileWithNoFrontMatter(Case):
    """Scenario: A skill file with no front matter."""

    def test_a_file_of_20001_characters_with_no_front_matter_prints_its_size_line(self):
        """Scenario: A skill file with no front matter

        Fails when: the tree check measures only a file with front matter, so a file of 20,001
        characters with none gets no size line, or gets one with another count.
        """
        copy = TreeCopy(self)
        copy.path(TDD).write_text(text_of(20001), encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertEqual(notes_naming(res, TDD), [size_line(TDD, 20001)], msg=res.stdout)

    def test_a_file_of_20000_characters_with_no_front_matter_prints_no_size_line(self):
        """Scenario: A skill file with no front matter
        The edge: the whole file holds 20,000 characters.

        Fails when: the tree check prints a size line for a file of exactly 20,000 characters
        with no front matter; or it prints no size line at all.
        """
        copy = TreeCopy(self)
        copy.path(TDD).write_text(text_of(20000), encoding="utf-8")
        plant_control(copy)
        res = run_check_tree(copy.root)
        self.assertControlNoted(res)
        self.assertNotNoted(res, TDD)


class TwoSkillFilesOverTheFigure(Case):
    """Scenario: Two skill files over the figure."""

    def setUp(self):
        copy = TreeCopy(self)
        set_body(copy, TDD, 20001)
        set_body(copy, RESEARCH, 20001)
        self.res = run_check_tree(copy.root)
        self.lines = self.res.stdout.splitlines()

    def test_the_size_lines_stand_in_the_order_of_their_paths(self):
        """Scenario: Two skill files over the figure

        Fails when: the size line of `skills/research/SKILL.md` stands after that of
        `skills/tdd/SKILL.md`, either is missing, or the size lines do not stand in the order of
        their paths.
        """
        research = notes_naming(self.res, RESEARCH)
        tdd = notes_naming(self.res, TDD)
        self.assertEqual((research, tdd), ([size_line(RESEARCH, 20001)], [size_line(TDD, 20001)]),
                         msg=self.res.stdout)
        self.assertLess(self.lines.index(research[0]), self.lines.index(tdd[0]),
                        msg=self.res.stdout)
        paths = [line.split()[2] for line in notes(self.res)]
        self.assertEqual(paths, sorted(paths), msg=self.res.stdout)

    def test_the_size_lines_stand_after_the_checks_and_before_the_summary_line(self):
        """Scenario: Two skill files over the figure

        Fails when: a size line stands before the last `PASS`, `FAIL` or `SKIP` line of a check,
        or after the summary line, or the two size lines are missing.
        """
        places = [i for i, line in enumerate(self.lines)
                  if line in (size_line(RESEARCH, 20001), size_line(TDD, 20001))]
        self.assertEqual(len(places), 2, msg=self.res.stdout)
        last_check = max(i for i, line in enumerate(self.lines)
                         if line.startswith(("PASS", "FAIL", "SKIP")))
        summary_at = [i for i, line in enumerate(self.lines) if line in summary(self.res)]
        self.assertEqual(len(summary_at), 1, msg=self.res.stdout)
        self.assertTrue(all(last_check < i < summary_at[0] for i in places),
                        "a size line stands outside the checks and the summary line:\n%s"
                        % self.res.stdout)


class ASizeLineFailsNothing(Case):
    """Scenario: A size line fails nothing."""

    def test_a_large_body_changes_neither_the_exit_code_nor_the_summary_nor_the_failures(self):
        """Scenario: A size line fails nothing
        Guard: the tree check before the change prints the same exit code, summary line and
        FAIL lines for both copies; the change must keep that.

        Fails when: a body of 20,001 characters changes the exit code or the summary line (a
        size line counted as a check, a failed check or a failure), or adds a `FAIL` line.
        """
        first = TreeCopy(self)
        second = TreeCopy(self)
        set_body(second, TDD, 20001)
        plain = run_check_tree(first.root)
        large = run_check_tree(second.root)
        self.assertEqual(large.returncode, plain.returncode, msg=large.stdout)
        self.assertEqual(summary(large), summary(plain))
        self.assertEqual(len(summary(plain)), 1, msg=plain.stdout)
        new_fails = sorted(set(fails(large)) - set(fails(plain)))
        self.assertEqual(new_fails, [], "new FAIL lines:\n%s" % shown(large))


class DoneWhen(Case):
    """Done when of S1."""

    def test_a_large_body_prints_a_size_line_and_ends_as_the_copy_without_it(self):
        """Scenario: Done when of S1 (A skill file over the figure; A size line fails nothing)

        Fails when: the run on a copy whose `skills/tdd/SKILL.md` holds a body of 20,001
        characters prints no `NOTE` line that names that file, `20001 characters` and
        `over 20000`, or does not end with the exit code and the summary line of the copy
        without the large body.
        """
        first = TreeCopy(self)
        second = TreeCopy(self)
        set_body(second, TDD, 20001)
        plain = run_check_tree(first.root)
        large = run_check_tree(second.root)
        noted = [line for line in notes_naming(large, TDD)
                 if "20001 characters" in line and "over 20000" in line]
        self.assertEqual(len(noted), 1, msg=large.stdout)
        self.assertEqual(large.stdout.splitlines()[-1], plain.stdout.splitlines()[-1])
        self.assertEqual(large.returncode, plain.returncode)


class AFailedCheckWithASizeLine(Case):
    """Scenario: A failed check with a size line."""

    def test_a_broken_link_and_a_large_body_print_both_lines_and_exit_1(self):
        """Scenario: A failed check with a size line

        Fails when: the tree check prints no size line when a check fails, drops the `FAIL`
        line of the broken link, or exits 0.
        """
        copy = TreeCopy(self)
        set_body(copy, TDD, 20001)
        path = copy.path(RESEARCH)
        path.write_text(path.read_text(encoding="utf-8")
                        + "\nSee [the missing note](missing-note.md).\n", encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertEqual(notes_naming(res, TDD), [size_line(TDD, 20001)], msg=res.stdout)
        self.assertTrue([place for place, _ in fails(res) if place.startswith(RESEARCH + ":")],
                        "no FAIL line names %s:\n%s" % (RESEARCH, shown(res)))
        self.assertEqual(res.returncode, 1, msg=res.stdout)


class AReferenceFileIsNotMeasured(Case):
    """Scenario: A reference file is not measured."""

    def test_a_reference_file_of_more_than_20000_characters_prints_no_size_line(self):
        """Scenario: A reference file is not measured

        Fails when: the tree check measures a Markdown file of a skill folder that is no
        `SKILL.md`, so `skills/grilling/LEDGER.md` of 25,000 characters gets a size line; or it
        prints no size line at all.
        """
        copy = TreeCopy(self)
        path = copy.path(LEDGER)
        text = path.read_text(encoding="utf-8")
        self.assertLess(len(text), 25000, "the fixture is wrong: LEDGER.md is already large")
        path.write_text(text + text_of(25000 - len(text)), encoding="utf-8")
        plant_control(copy)
        res = run_check_tree(copy.root)
        self.assertControlNoted(res)
        self.assertNotNoted(res, LEDGER)


class AWrongCallPrintsNoSizeLine(Case):
    """Scenario: A wrong call prints no size line."""

    def test_an_unknown_option_prints_the_usage_line_and_no_size_line_and_exits_2(self):
        """Scenario: A wrong call prints no size line
        Guard: the tree check before the change prints its usage line and exits 2 on a wrong
        call; the change must keep that and print no size line, also for a copy that holds a
        body over the figure.

        Fails when: an option that the tree check does not know runs the checks (and prints
        size lines), prints no usage line, or exits with another code than 2.
        """
        copy = TreeCopy(self)
        set_body(copy, TDD, 20001)
        res = run_args("--tree", str(copy.root), "--verbose")
        output = (res.stdout + res.stderr).splitlines()
        self.assertTrue([line for line in output if line.startswith("usage:")],
                        "no usage line:\n%s" % "\n".join(output))
        self.assertEqual([line for line in output if line.startswith("NOTE")], [])
        self.assertEqual(res.returncode, 2, msg="\n".join(output))


class ATreeThatIsNoFolderPrintsNoSizeLine(Case):
    """Scenario: A tree that is no folder prints no size line."""

    def assertOneFailAndNoNote(self, res, path: Path) -> None:
        failed = [line for line in res.stdout.splitlines() if line.startswith("FAIL")]
        self.assertEqual(len(failed), 1, msg=res.stdout + res.stderr)
        self.assertIn(str(path), failed[0])
        self.assertEqual(notes(res), [])
        self.assertEqual(res.returncode, 1, msg=res.stdout + res.stderr)

    def test_a_file_as_the_tree_prints_one_fail_line_and_no_size_line(self):
        """Scenario: A tree that is no folder prints no size line
        Guard: the tree check before the change prints one FAIL line that names a path that is
        no folder and exits 1; the change must keep that and print no size line, also when the
        path is a `SKILL.md` over the figure.

        Fails when: `--tree` with a file runs the checks or measures the file (and prints a
        size line), prints no `FAIL` line that names the path, or exits with another code than 1.
        """
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name).resolve() / "SKILL.md"
        path.write_text("---\nname: tdd\n---\n" + text_of(20001), encoding="utf-8")
        self.assertOneFailAndNoNote(run_args("--tree", str(path)), path)

    def test_a_path_that_does_not_exist_prints_one_fail_line_and_no_size_line(self):
        """Scenario: A tree that is no folder prints no size line
        Guard: as above, for a path that does not exist.

        Fails when: `--tree` with a path that does not exist runs the checks (and prints size
        lines), prints no `FAIL` line that names the path, or exits with another code than 1.
        """
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name).resolve() / "no-such-tree"
        self.assertOneFailAndNoNote(run_args("--tree", str(path)), path)


if __name__ == "__main__":
    unittest.main()
