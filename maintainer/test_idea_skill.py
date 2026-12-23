"""Tests of check_tree.py for the Idea skill, run on scratch copies of the tree.

`COMMANDS` of check_tree.py holds build, idea, ship and verify (since phases-review-ship, which
adds the ship command; its tree-check delta spec: The tree check holds the four step commands and
their folders). A copy of the tree fails with a new FAIL
line when it holds `skills/explore/` or `skills/propose/`, or when it lacks `skills/idea/`. The
tree check takes `skills/idea/SECTIONS.md` as a file of the idea folder and gives no FAIL line on
it; since skills-prompt-audit it takes `skills/idea/REFINE.md` as well, and still fails on any
other file of that folder (its tree-check delta spec: The tree check takes the refine file as a
file of the idea command). The tests of the text of the skills are gone: the suite holds no test that searches the
prose of a Markdown file (plugin-release: The suite holds no word test).
"""

import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"


def load_check_tree():
    spec = importlib.util.spec_from_file_location("check_tree_of_s2", CHECK_TREE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def copy_tree(dest):
    tree = Path(dest) / "tree"
    shutil.copytree(REPO_ROOT, tree, symlinks=True,
                    ignore=shutil.ignore_patterns(".git", "__pycache__", ".i2c", "maintainer"))
    return tree


def run_check_tree(tree=None):
    args = [sys.executable, "-I", "-B", str(CHECK_TREE)]
    if tree is not None:
        args += ["--tree", str(tree)]
    return subprocess.run(args, cwd=REPO_ROOT, capture_output=True, text=True, check=False)


def fail_lines(output):
    return {line for line in output.splitlines() if line.startswith("FAIL")}


def plant_folder(tree, name):
    """Plant a step command folder of an old name, when the copy holds none."""
    folder = tree / "skills" / name
    if folder.exists():
        return
    folder.mkdir()
    build = (tree / "skills" / "build" / "SKILL.md").read_text(encoding="utf-8")
    (folder / "SKILL.md").write_text(build.replace("name: build", "name: %s" % name, 1),
                                     encoding="utf-8")


class TheTreeCheck(unittest.TestCase):
    """Done when: `COMMANDS` of the tree check holds build, idea, ship and verify."""

    def test_commands_hold_build_idea_ship_and_verify(self):
        """Scenario: The repo tree as it stands

        Fails when: the step commands of the tree check are not exactly build, idea, ship and
        verify, so the check wants no folder of the ship command, or still only three.
        """
        self.assertEqual(sorted(load_check_tree().COMMANDS), ["build", "idea", "ship", "verify"])


class TheTreeCheckOnAPlantedFault(unittest.TestCase):
    """Scenario No old command is left, as the kept check of the skill folders reads it: each
    planted fault gives a FAIL line that the clean copy does not give."""

    clean = None

    def setUp(self):
        # The FAIL lines of a clean copy, read once for the class.
        if TheTreeCheckOnAPlantedFault.clean is None:
            with tempfile.TemporaryDirectory() as tmp:
                TheTreeCheckOnAPlantedFault.clean = fail_lines(run_check_tree(copy_tree(tmp)).stdout)

    def new_failures(self, plant):
        with tempfile.TemporaryDirectory() as tmp:
            tree = copy_tree(tmp)
            plant(tree)
            return sorted(fail_lines(run_check_tree(tree).stdout) - self.clean)

    def assertNewFailure(self, plant, words):
        new = self.new_failures(plant)
        self.assertTrue([line for line in new if words in line],
                        "no new FAIL line holds %r; new FAIL lines:\n%s" % (words, "\n".join(new)))

    def test_a_folder_skills_explore_fails(self):
        self.assertNewFailure(lambda tree: plant_folder(tree, "explore"), "explore")

    def test_a_folder_skills_propose_fails(self):
        self.assertNewFailure(lambda tree: plant_folder(tree, "propose"), "propose")

    def test_a_tree_without_skills_idea_fails(self):
        self.assertNewFailure(
            lambda tree: shutil.rmtree(tree / "skills" / "idea", ignore_errors=True), "idea")


class TheTreeCheckWithSectionsMd(unittest.TestCase):
    """Done when of slice S3: the tree check takes the new file skills/idea/SECTIONS.md as a file
    of the idea folder, and gives no FAIL line on it in a copy of the tree."""

    def test_the_tree_check_takes_sections_md_as_a_file_of_the_idea_folder(self):
        self.assertIn("SECTIONS.md", load_check_tree().STEP_FILES.get("idea", []))

    def test_a_copy_with_sections_md_gives_no_fail_line_on_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = copy_tree(tmp)
            target = tree / "skills" / "idea" / "SECTIONS.md"
            if not target.is_file():
                target.write_text("# The sections of a design\n\n## Interface sheet\n\n"
                                  "One block for each row of the seam map that is an interface.\n",
                                  encoding="utf-8")
            bad = [line for line in fail_lines(run_check_tree(tree).stdout)
                   if "SECTIONS.md" in line]
        self.assertEqual(bad, [], "the tree check fails on skills/idea/SECTIONS.md:\n"
                         + "\n".join(bad))


class TheFilesOfTheIdeaFolder(unittest.TestCase):
    """Requirement: The tree check takes the refine file as a file of the idea command
    (skills-prompt-audit, tree-check delta spec; design.md, interface sheet, block The files of
    the idea folder). Seam: the command line of `maintainer/check_tree.py`, called as a process
    on a scratch copy of the tree. The folder `skills/idea/` holds five files: `SKILL.md`,
    `LEVELS.md`, `WRITE.md`, `SECTIONS.md` and `REFINE.md`; any other file gives a `FAIL` line
    that names it, and the script exits 1."""

    def test_a_copy_with_refine_md_gives_no_fail_line_on_it(self):
        """Scenario: The refine file in the folder of the idea command

        Fails when: the tree check does not take `REFINE.md` as a file of the idea folder, so a
        copy whose `skills/idea/` holds `REFINE.md` gives a `FAIL` line that names
        `skills/idea/REFINE.md`.
        """
        with tempfile.TemporaryDirectory() as tmp:
            tree = copy_tree(tmp)
            target = tree / "skills" / "idea" / "REFINE.md"
            if not target.is_file():
                target.write_text("# A written change\n\nThe rules of a refine.\n",
                                  encoding="utf-8")
            res = run_check_tree(tree)
        bad = sorted(line for line in fail_lines(res.stdout) if "skills/idea/REFINE.md" in line)
        self.assertEqual(bad, [], "the tree check fails on skills/idea/REFINE.md:\n"
                         + "\n".join(bad))

    def test_a_copy_with_notes_md_in_the_idea_folder_fails(self):
        """Scenario: Another file in the folder of the idea command
        Guard: the behaviour holds before the change.

        Fails when: the tree check lets any file pass in the idea folder, so a copy whose
        `skills/idea/` holds `notes.md` exits 0 or gives no `FAIL` line that names
        `skills/idea/notes.md`.
        """
        with tempfile.TemporaryDirectory() as tmp:
            tree = copy_tree(tmp)
            (tree / "skills" / "idea" / "notes.md").write_text("# Notes\n\nA file of no use.\n",
                                                               encoding="utf-8")
            res = run_check_tree(tree)
        named = [line for line in fail_lines(res.stdout) if "skills/idea/notes.md" in line]
        self.assertTrue(named, "no FAIL line names skills/idea/notes.md; output:\n"
                        + res.stdout + res.stderr)
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)


if __name__ == "__main__":
    unittest.main()
