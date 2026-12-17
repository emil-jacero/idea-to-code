"""Tests of check j of the tree check: the kit names no part of the old ledger tool (slice S14 of
context-reconcile).

The seam is the tree-check rule of the interface sheet of design.md: the command line of the tree
check, `maintainer/check_tree.py --tree`, run on a scratch copy of the kit (the `TreeCopy` of
maintainer/test_reference_docs.py) with one planted line. No test reads the prose of a file of the
kit: each one plants a made-up line in the copy and reads the output of the check.

Expected values come from the delta spec tree-check of the change, the requirement "The kit names
no part of the old ledger tool", and from the interface sheet (The tree-check rule):

- The places: each file under `skills/`, `hooks/` and `docs/reference/`, and `README.md`. The four
  names: `ledger.py`, `questions.yaml`, `run.yaml` and `idea-to-code:ledger`. In a `.py` file only
  the strings and the comments count.
- Left out: the converter `skills/context/context-convert.py`, the migration guide
  `skills/setup/MIGRATE.md` and the migration program `skills/setup/migrate_config.py`.
- A failure is one line `FAIL  check j  [<group>] <path>:<line>  <text>`, whose text names the name
  it found, and the check exits 1. A kit with no hit prints the `PASS` line of check j.
- While the change is built, an allow list holds the paths that name the old tool when S14 adds the
  check; a hit under an allowed path is no failure.

Assumptions:
- The test plants each failing line in a file that the allow list of task 14.4 does not hold
  (`skills/tdd/SKILL.md`, `hooks/compaction.py`), so the test holds while the list shrinks. The
  places `docs/reference/` and `README.md` are on that list until S12 and S9 take them off, so no
  test of this slice plants a name there.
- A scenario that says "the check reports no failure for that file" is tested on a copy with that
  one plant: no FAIL line names the file, and the check j runs and passes (its `PASS` line), since
  the copy differs from the kit in that file only.
"""

import re
import subprocess
import unittest

from maintainer.test_reference_docs import TreeCopy, run_check_tree

SKILL = "skills/tdd/SKILL.md"
HOOK = "hooks/compaction.py"
CONVERTER = "skills/context/context-convert.py"
GUIDE = "skills/setup/MIGRATE.md"
PROGRAM = "skills/setup/migrate_config.py"
CHANGE_FILE = "openspec/changes/heron-count/proposal.md"
DESIGN_DOC = "docs/design/context-system.md"

# The four names of the old tool and its files (interface sheet, The tree-check rule).
OLD_NAMES = ("ledger.py", "questions.yaml", "run.yaml", "idea-to-code:ledger")

PASS_J = re.compile(r"^PASS\s+check j\s", re.M)


def j_fails(res: subprocess.CompletedProcess[str]) -> list[str]:
    """The FAIL lines of check j."""
    return [line for line in res.stdout.splitlines() if re.match(r"FAIL\s+check j\s", line)]


def place_of(line: str) -> str:
    """The `<path>:<line>` of a FAIL line."""
    match = re.match(r"FAIL\s+.*?\[[^\]]*\]\s+(\S+)", line)
    return match.group(1) if match else ""


def append_line(path, line: str) -> int:
    """Append one line after a blank line; return its line number."""
    text = path.read_text(encoding="utf-8")
    if not text.endswith("\n"):
        text += "\n"
    text += "\n"
    number = text.count("\n") + 1
    path.write_text(text + line + "\n", encoding="utf-8")
    return number


def insert_after_first_line(path, line: str) -> int:
    """Insert one line after the line that opens the module docstring; return its line number."""
    lines = path.read_text(encoding="utf-8").split("\n")
    opening = next(i for i, text in enumerate(lines) if text.startswith('"""'))
    lines.insert(opening + 1, line)
    path.write_text("\n".join(lines), encoding="utf-8")
    return opening + 2


class Case(unittest.TestCase):

    def shown(self, res) -> str:
        return "exit %d\n%s%s" % (res.returncode, res.stdout, res.stderr)

    def assertJFailsAt(self, res, rel: str, number: int, name: str) -> None:
        """Exit non-zero, and a FAIL line of check j at `<rel>:<number>` whose text names `name`."""
        self.assertNotEqual(res.returncode, 0, self.shown(res))
        hits = [line for line in j_fails(res)
                if place_of(line) == "%s:%d" % (rel, number) and name in line]
        self.assertTrue(hits, "no FAIL line of check j at %s:%d names %s; FAIL lines of check j:\n%s\n%s"
                        % (rel, number, name, "\n".join(j_fails(res)), self.shown(res)))

    def assertNoJFailIn(self, res, rel: str) -> None:
        """Check j runs and passes: no FAIL line of check j names `rel`, and its PASS line stands."""
        named = [line for line in j_fails(res) if place_of(line).startswith(rel + ":")]
        self.assertEqual(named, [], "check j fails on %s:\n%s" % (rel, "\n".join(named)))
        self.assertRegex(res.stdout, PASS_J, "check j printed no PASS line\n" + self.shown(res))


class AFileOfTheKitThatNamesTheOldToolFails(Case):
    """Requirement: The kit names no part of the old ledger tool (the places where a name fails)."""

    def test_an_old_call_in_a_skill(self):
        """Scenario: An old call in a skill
        Fails when: check j is missing, or a line of `skills/tdd/SKILL.md` that runs `ledger.py`
        gives no FAIL line of check j that names the file, the line and `ledger.py`, or the check
        exits 0.
        """
        copy = TreeCopy(self)
        number = append_line(copy.path(SKILL),
                             "Record the choice with `python3 <plugin root>/skills/ledger/ledger.py add`.")
        res = run_check_tree(copy.root)
        self.assertJFailsAt(res, SKILL, number, "ledger.py")

    def test_each_old_name_in_a_skill(self):
        """Scenario: An old call in a skill (the rule at each of the four names)
        Fails when: one of `ledger.py`, `questions.yaml`, `run.yaml` and `idea-to-code:ledger`, each
        on its own line of `skills/tdd/SKILL.md`, gives no FAIL line of check j at its line that
        names it.
        """
        copy = TreeCopy(self)
        planted = {}
        for name in OLD_NAMES:
            planted[name] = append_line(copy.path(SKILL), "The old tool kept its state in `%s`." % name)
        res = run_check_tree(copy.root)
        for name, number in planted.items():
            with self.subTest(name=name):
                self.assertJFailsAt(res, SKILL, number, name)

    def test_an_old_file_named_in_a_hook(self):
        """Scenario: An old file named in a hook; and the Done when part "fails on a copy whose
        `hooks/compaction.py` names `run.yaml` and names that file and line".
        Fails when: check j is missing or does not read `hooks/`, so a comment of
        `hooks/compaction.py` that names `run.yaml` gives no FAIL line of check j at that file and
        line, or the check exits 0.
        """
        copy = TreeCopy(self)
        number = append_line(copy.path(HOOK), "# The hook once read the run.yaml of the run.")
        res = run_check_tree(copy.root)
        self.assertJFailsAt(res, HOOK, number, "run.yaml")

    def test_in_a_python_file_only_strings_and_comments_count(self):
        """Scenario: An old file named in a hook (the rule "In a Python file, only its strings and
        its comments SHALL count" of the requirement, on both sides)
        Fails when: a string of `hooks/compaction.py` that names `questions.yaml` gives no FAIL line
        of check j at its line, or the code `ledger.py` (an attribute of a name) on another line of
        that file gives one.
        """
        copy = TreeCopy(self)
        code = append_line(copy.path(HOOK), "_UNUSED = ledger.py")
        string = append_line(copy.path(HOOK), '_ALSO_UNUSED = "the old questions.yaml"')
        res = run_check_tree(copy.root)
        self.assertJFailsAt(res, HOOK, string, "questions.yaml")
        self.assertEqual([line for line in j_fails(res) if place_of(line) == "%s:%d" % (HOOK, code)], [],
                         "check j counts the code of a Python file\n" + self.shown(res))


class AFileThatTheRuleLeavesOutPasses(Case):
    """Requirement: The kit names no part of the old ledger tool (the files and places left out)."""

    def test_the_converter_names_the_old_files(self):
        """Scenario: The converter names the old files; and the Done when part "passes on a copy whose
        converter names `questions.yaml`".
        Fails when: check j is missing, or does not leave out `skills/context/context-convert.py`,
        so a line of its docstring that names `questions.yaml` gives a FAIL line of check j at
        that file.
        """
        copy = TreeCopy(self)
        insert_after_first_line(copy.path(CONVERTER), "The old ledger questions.yaml stays as it was.")
        res = run_check_tree(copy.root)
        self.assertNoJFailIn(res, CONVERTER)

    def test_the_migration_guide_names_an_old_file(self):
        """Scenario: The migration guide names an old file; and the Done when part "passes on a copy
        whose migration guide names `questions.yaml`".
        Fails when: check j is missing, or does not leave out `skills/setup/MIGRATE.md`, so a line
        that names `questions.yaml` gives a FAIL line of check j at that file.
        """
        copy = TreeCopy(self)
        append_line(copy.path(GUIDE), "Move the old questions.yaml into the log with the converter.")
        res = run_check_tree(copy.root)
        self.assertNoJFailIn(res, GUIDE)

    def test_the_migration_program_names_an_old_file(self):
        """Scenario: The migration guide names an old file (the migration program, the other file
        of migration that the rule leaves out)
        Fails when: check j is missing, or does not leave out `skills/setup/migrate_config.py`, so a
        comment of it that names `run.yaml` gives a FAIL line of check j at that file.
        """
        copy = TreeCopy(self)
        append_line(copy.path(PROGRAM), "# An older setup kept a run.yaml beside the ledger.")
        res = run_check_tree(copy.root)
        self.assertNoJFailIn(res, PROGRAM)

    def test_a_change_folder_names_the_old_files(self):
        """Scenario: A change folder names the old files
        Fails when: check j is missing, or reads `openspec/changes/`, so a file under it that names
        `run.yaml` gives a FAIL line of check j at that file.
        """
        copy = TreeCopy(self)
        path = copy.path(CHANGE_FILE)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Heron count\n\nThe heron kept its count in run.yaml.\n", encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertNoJFailIn(res, CHANGE_FILE)

    def test_a_document_of_docs_outside_the_reference_names_the_old_files(self):
        """Scenario: A change folder names the old files (the edge of a place: `docs/reference/` is
        a place, the rest of `docs/` is not)
        Fails when: check j is missing, or reads all of `docs/`, so a line of
        `docs/design/context-system.md` that names `run.yaml` gives a FAIL line of check j at that
        file.
        """
        copy = TreeCopy(self)
        append_line(copy.path(DESIGN_DOC), "The old tool kept its events in run.yaml.")
        res = run_check_tree(copy.root)
        self.assertNoJFailIn(res, DESIGN_DOC)


class TheDoneWhenOfTheSlice(Case):
    """Done when of S14: the tree check passes on the kit with the allow list of check j."""

    def test_the_kit_passes_with_the_allow_list(self):
        """Scenario: Done when
        The tree check passes on the kit with the allow list of check j.
        Fails when: check j is missing (no PASS line), or its allow list misses a path of the kit
        that names the old tool, so the check gives a FAIL line of check j or exits non-zero on a
        copy of the kit as it is.
        """
        copy = TreeCopy(self)
        res = run_check_tree(copy.root)
        self.assertEqual(j_fails(res), [], self.shown(res))
        self.assertRegex(res.stdout, PASS_J, "check j printed no PASS line\n" + self.shown(res))
        self.assertEqual(res.returncode, 0, self.shown(res))



START_WORKER = "skills/chief-of-staff/start_worker.py"


class TheStartScriptIsOffTheAllowList(Case):
    """Done when of S15 of context-reconcile: check j allows no path for
    `skills/chief-of-staff/start_worker.py` (task 15.7 takes it off the allow list).

    Assumption: the Done when line is tested at the seam of the tree-check rule, the only seam that
    reaches the allow list of check j.
    """

    def test_a_comment_of_the_start_script_that_names_the_old_tool_fails(self):
        """Scenario: Done when (check j allows no path for `skills/chief-of-staff/start_worker.py`)
        Fails when: the allow list of check j still holds `skills/chief-of-staff/start_worker.py`
        (or a folder above it), so a comment of the start script that names `ledger.py` gives no
        FAIL line of check j at that file and line, or the check exits 0.
        """
        copy = TreeCopy(self)
        number = append_line(copy.path(START_WORKER), "# The name check once ran ledger.py name.")
        res = run_check_tree(copy.root)
        self.assertJFailsAt(res, START_WORKER, number, "ledger.py")


LEVELS = "skills/idea/LEVELS.md"
INBOX_SKILL = "skills/inbox/SKILL.md"


class TheCardFilesAreOffTheAllowList(Case):
    """Done when of S17 of context-reconcile: check j allows neither `skills/idea/LEVELS.md` nor
    `skills/inbox/SKILL.md` (task 17.9 takes both off the allow list).

    Assumption: the Done when line is tested at the seam of the tree-check rule, the only seam that
    reaches the allow list of check j, as the Done when of S15 is.
    """

    def test_a_line_of_either_card_file_that_names_the_old_tool_fails(self):
        """Scenario: Done when (check j allows neither `skills/idea/LEVELS.md` nor `skills/inbox/SKILL.md`)
        Fails when: the allow list of check j still holds either file (or a folder above it), so a
        planted line that runs `ledger.py ask --multi` gives no FAIL line of check j at that file
        and line, or the check exits 0.
        """
        for rel in (LEVELS, INBOX_SKILL):
            with self.subTest(path=rel):
                copy = TreeCopy(self)
                number = append_line(copy.path(rel), "Write the card with `ledger.py ask --multi`.")
                res = run_check_tree(copy.root)
                self.assertJFailsAt(res, rel, number, "ledger.py")


if __name__ == "__main__":
    unittest.main()
