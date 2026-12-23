"""Tests of the tree check for the ship command, slice S1 of phases-review-ship, the ship
folder of two files, slice S2 of skills-prompt-audit, and the folder of the skill
`writing-for-owner` in the list of skills, slice S3 of writing-for-owner.

Seam: `maintainer/check_tree.py` run as a command (design.md, seam map, row The tree check): with
`--tree` on a copy of the repo tree with one planted fault (TreeCopy of
maintainer/test_reference_docs.py: the files that git would commit, less `maintainer/`), and with
no option on the repo itself. The test reads the exit code and the `FAIL` lines,
`FAIL  <check>  [<group>] <file>:<line>  <text>`.

Expected values come from the tree-check delta spec of the change (The tree check holds the four
step commands and their folders, as skills-prompt-audit and writing-for-owner modify it) and the
blocks The tree check (phases-review-ship), The files of the ship folder (skills-prompt-audit)
and The skill list (writing-for-owner) of the interface sheet of design.md:

- The step commands are `build`, `idea`, `ship` and `verify`. The check wants a folder of each
  under `skills/`, twenty-five folders in all, `writing-for-owner` among them.
- A named folder that is missing fails the check with a line that names the folder as missing,
  and a non-zero exit code.
- The folder `skills/ship/` holds `SKILL.md` and `FAILURES.md` and no other file and no folder.
  The tree check reports no failure for one of the two files; any other file gives a `FAIL`
  line that names it, and the script exits 1. The front matter of its `SKILL.md` holds
  `name: ship`, a description and an argument hint, as that of the other step commands.

The contract that these tests read beyond the interface sheet (the code writer follows it):

- A fault of the ship folder gives a FAIL line whose place or text names the path of the fault:
  `skills/ship` for the missing folder, the path of the file or the folder that does not belong,
  and `skills/ship/SKILL.md` for a fault of its front matter.
- A folder under `skills/` is a folder that holds a file which git would commit, as the check
  counts it.
- A missing folder of the list gives a FAIL line whose place is `skills/` and whose text names
  the folder after the word `missing`.

A copy that holds no `skills/ship/SKILL.md` gets one planted, from the `SKILL.md` of the build
command with its `name:` line set to `name: ship`. A copy that holds no `skills/ship/FAILURES.md`
(the repo holds none until slice S7 of skills-prompt-audit) gets one planted where a test needs
it.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import re
import shutil
import subprocess
import sys
import unittest

from maintainer.test_reference_docs import CHECK_TREE, REPO_ROOT, TreeCopy, committed_files, \
    run_check_tree
from maintainer.test_tree_check_rules import Case, fails, shown

STEP_COMMANDS = ["build", "idea", "ship", "verify"]


def plant_ship_folder(copy: TreeCopy) -> None:
    """Give the copy a folder `skills/ship/` with one `SKILL.md`, when it holds none."""
    target = copy.path("skills/ship/SKILL.md")
    if target.is_file():
        return
    build = copy.path("skills/build/SKILL.md").read_text(encoding="utf-8")
    text, count = re.subn(r"(?m)^name: build$", "name: ship", build, count=1)
    if count != 1:
        raise AssertionError("skills/build/SKILL.md holds no line `name: build`: the fixture is "
                             "wrong")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def plant_failures_file(copy: TreeCopy) -> None:
    """Give the folder `skills/ship/` of the copy a `FAILURES.md` beside `SKILL.md`, when it holds
    none."""
    plant_ship_folder(copy)
    target = copy.path("skills/ship/FAILURES.md")
    if not target.is_file():
        target.write_text("# Failed answers of a tool\n\nThe roads of a failed answer.\n",
                          encoding="utf-8")


def names(res, words: str) -> list[str]:
    """The FAIL lines whose place or text holds `words`."""
    return ["%s  %s" % pair for pair in fails(res) if words in pair[0] + " " + pair[1]]


class TheFolderOfTheShipCommand(Case):
    """Requirement: The tree check holds the four step commands and their folders, on a copy of
    the tree with one planted fault."""

    def test_a_copy_without_the_folder_of_the_ship_command_fails(self):
        """Scenario: The folder of the ship command is missing

        Fails when: `ship` is no step command of the check, so a copy without `skills/ship/`
        passes, or no FAIL line has its place in `skills/ship`. A FAIL line of a broken link in
        a doc that points into `skills/ship/` has its place in that doc and does not count: it
        let this test pass with `ship` taken out of the step commands (break check of S2 of
        skills-prompt-audit).
        """
        copy = TreeCopy(self)
        shutil.rmtree(copy.path("skills/ship"), ignore_errors=True)
        res = run_check_tree(copy.root)
        self.assertNotEqual(res.returncode, 0, msg=shown(res))
        self.assertTrue([place for place, _ in fails(res) if place.startswith("skills/ship")],
                        "no FAIL line has its place in skills/ship; FAIL lines:\n%s"
                        % shown(res))

    def test_a_copy_with_failures_md_in_the_folder_of_the_ship_command_passes_on_it(self):
        """Scenario: The failures file in the folder of the ship command

        Fails when: the tree check does not take `FAILURES.md` as a file of the ship folder, so
        a copy whose `skills/ship/` holds `SKILL.md` and `FAILURES.md` gives a `FAIL` line that
        names `skills/ship/FAILURES.md`.
        """
        copy = TreeCopy(self)
        plant_failures_file(copy)
        res = run_check_tree(copy.root)
        self.assertEqual(names(res, "skills/ship/FAILURES.md"), [],
                         "the tree check fails on skills/ship/FAILURES.md")

    def test_another_file_beside_skill_md_and_failures_md_in_the_ship_folder_fails(self):
        """Scenario: Another file in the folder of the ship command
        Guard: the behaviour holds before the change.

        Fails when: the folder of the ship command may hold more files than `SKILL.md` and
        `FAILURES.md`, so `skills/ship/notes.md` beside the two passes, the check exits 0, or
        the failure does not name that file.
        """
        copy = TreeCopy(self)
        plant_failures_file(copy)
        copy.path("skills/ship/notes.md").write_text("# Notes\n\nA file of no use.\n",
                                                     encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertFailsAt(res, "skills/ship/notes.md")

    def test_a_folder_inside_the_folder_of_the_ship_command_fails(self):
        """Scenario: Another file in the folder of the ship command
        The edge: a folder with a file, in place of a file beside `SKILL.md`.

        Fails when: the check of the folder of a step command reads only its files, so a folder
        `skills/ship/parts/` with a file passes, or the failure does not name the folder.
        """
        copy = TreeCopy(self)
        plant_ship_folder(copy)
        part = copy.path("skills/ship/parts/STAGES.md")
        part.parent.mkdir(parents=True, exist_ok=True)
        part.write_text("# Stages\n\nFour stages.\n", encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertTrue(names(res, "skills/ship/parts"),
                        "no FAIL line names skills/ship/parts; FAIL lines:\n%s" % shown(res))

    def test_a_skill_md_of_the_ship_command_with_no_argument_hint_fails(self):
        """Scenario: The repo tree as it stands
        The edge: the check finds the ship command by a `SKILL.md` whose front matter holds an
        argument hint, as that of the other step commands (tasks.md 1.7, design.md block The tree
        check); one with no `argument-hint:` line fails.

        Fails when: the front-matter check of the step commands does not read the ship command,
        so a `skills/ship/SKILL.md` with no `argument-hint:` line passes.
        """
        copy = TreeCopy(self)
        plant_ship_folder(copy)
        path = copy.path("skills/ship/SKILL.md")
        text, count = re.subn(r"(?m)^argument-hint:.*\n", "", path.read_text(encoding="utf-8"),
                              count=1)
        self.assertEqual(count, 1, "skills/ship/SKILL.md holds no line `argument-hint:`")
        path.write_text(text, encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertFailsAt(res, "skills/ship/SKILL.md:")


class TheDoneWhenOfSliceS2(Case):
    """Done when of slice S2 of skills-prompt-audit, its first half: on a copy of the tree that
    holds `skills/idea/REFINE.md` and `skills/ship/FAILURES.md`, the tree check prints no `FAIL`
    line that names either file. Its second half, a `FAIL` line that names
    `skills/ship/notes.md`, is the test of Another file in the folder of the ship command."""

    def test_a_copy_with_refine_md_and_failures_md_gives_no_fail_line_on_either(self):
        """Scenario: Done when of S2
        Its first half (The refine file in the folder of the idea command; The failures file in
        the folder of the ship command, together): no `FAIL` line names
        `skills/idea/REFINE.md` or `skills/ship/FAILURES.md` on one copy that holds both.

        Fails when: the tree check takes one of the two new files as a file that does not
        belong, so a `FAIL` line names `skills/idea/REFINE.md` or `skills/ship/FAILURES.md`.
        """
        copy = TreeCopy(self)
        refine = copy.path("skills/idea/REFINE.md")
        if not refine.is_file():
            refine.write_text("# A written change\n\nThe rules of a refine.\n", encoding="utf-8")
        plant_failures_file(copy)
        res = run_check_tree(copy.root)
        named = names(res, "skills/idea/REFINE.md") + names(res, "skills/ship/FAILURES.md")
        self.assertEqual(named, [], "the tree check fails on a new file:\n%s" % "\n".join(named))


class TheRepoTreeAsItStands(Case):
    """Requirement: The tree check holds the four step commands and their folders, on the repo
    itself."""

    def test_the_repo_holds_four_step_commands_in_twenty_five_folders_and_passes(self):
        """Scenario: The repo tree as it stands

        Done when of S1: the tree check passes on the repo tree with `skills/ship/SKILL.md`
        among four step commands. Since skills-prompt-audit the ship folder of the repo holds
        `SKILL.md` alone before slice S7 and `SKILL.md` and `FAILURES.md` after it; the test
        holds in both states, for it reads no `FAIL` line for any file of `skills/ship/` and does
        not count the files of that folder.

        Fails when: the repo holds no `skills/ship/SKILL.md`, or `skills/` holds another count
        of folders than twenty-five or no folder `writing-for-owner` (S3 of writing-for-owner;
        S9 of context-reconcile: `context` takes the place of `ledger`, which is gone), or the
        tree check run on the repo reports a failure for `skills/` or for the folder of a step
        command, `skills/ship/FAILURES.md` included once the repo holds it.
        """
        files = committed_files(REPO_ROOT)
        folders = sorted({rel.split("/")[1] for rel in files
                          if rel.startswith("skills/") and rel.count("/") >= 2})
        missing = [c for c in STEP_COMMANDS if "skills/%s/SKILL.md" % c not in files]
        self.assertEqual(missing, [], "the repo holds no SKILL.md of these step commands")
        self.assertNotIn("ledger", folders, "skills/ledger/ still stands")
        self.assertIn("writing-for-owner", folders, "the repo holds no skills/writing-for-owner/")
        self.assertEqual(len(folders), 25, "the folders under skills/: %s" % ", ".join(folders))
        res = subprocess.run([sys.executable, "-I", "-B", str(CHECK_TREE)], cwd=REPO_ROOT,
                             capture_output=True, text=True, check=False)
        named = ["%s  %s" % pair for pair in fails(res)
                 if pair[0].startswith("skills/:")
                 or any(pair[0].startswith("skills/%s/" % c) for c in STEP_COMMANDS)]
        self.assertEqual(named, [], "the tree check fails on the step commands:\n%s"
                         % "\n".join(named))
        self.assertEqual(res.returncode, 0, msg=shown(res))



class TheFolderOfTheNewSkill(Case):
    """Requirement: The tree check holds the four step commands and their folders, on a copy of
    the tree without the folder of the skill `writing-for-owner` (slice S3 of
    writing-for-owner)."""

    def test_a_copy_without_the_folder_of_writing_for_owner_fails_and_names_it_missing(self):
        """Scenario: A tree without the folder of the new skill

        Fails when: `writing-for-owner` is no folder of the list of the tree check, so a copy
        without `skills/writing-for-owner/` exits 0, or the check fails but no FAIL line at
        `skills/` names `writing-for-owner` after the word `missing`.
        """
        copy = TreeCopy(self)
        shutil.rmtree(copy.path("skills/writing-for-owner"), ignore_errors=True)
        self.assertFalse(copy.path("skills/writing-for-owner").exists(),
                         "the copy still holds skills/writing-for-owner/")
        res = run_check_tree(copy.root)
        self.assertNotEqual(res.returncode, 0, msg=shown(res))
        named = [text for place, text in fails(res)
                 if place.startswith("skills/:") and "missing" in text
                 and "writing-for-owner" in text[text.index("missing"):]]
        self.assertTrue(named, "no FAIL line at skills/ names writing-for-owner as missing; "
                               "FAIL lines:\n%s" % shown(res))


if __name__ == "__main__":
    unittest.main()
