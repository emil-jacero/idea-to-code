"""Tests for slice S1 of the change build-apply-lessons: setup deletes the OpenSpec skills
that the flow never loads, and the check script warns when one of them is back.

The expected values come from the specs of the change: setup-command (Setup deletes the
OpenSpec skills the flow never loads, scenario A fresh repo; The delete leaves other repos
and the guard line, scenario Other repos stay as they are) and project-config (The check
script warns of an unused OpenSpec skill, scenario An update brought apply back).

The setup tests read the text of skills/setup/SKILL.md. The check-script tests run
skills/setup/check_config.py as a command on a repo built in a temporary folder.
A test whose name starts with `test_guard_` holds before the change by design.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SETUP_SKILL = REPO_ROOT / "skills" / "setup" / "SKILL.md"
CHECK_CONFIG = REPO_ROOT / "skills" / "setup" / "check_config.py"
FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "check_config"

# The seven generated OpenSpec skills that the flow never loads (spec setup-command).
DELETED = [
    "openspec-apply-change",
    "openspec-ff-change",
    "openspec-onboard",
    "openspec-bulk-archive-change",
    "openspec-new-change",
    "openspec-continue-change",
    "openspec-update-change",
]
# The five that setup keeps (spec setup-command, proposal and design).
KEPT = [
    "openspec-explore",
    "openspec-propose",
    "openspec-verify-change",
    "openspec-archive-change",
    "openspec-sync-specs",
]
# The twelve workflows of the custom profile, the global list that setup leaves as it is.
GLOBAL_WORKFLOWS = {
    "propose", "explore", "new", "continue", "apply", "update",
    "verify", "archive", "sync", "ff", "bulk-archive", "onboard",
}
BUILD_LINE = ("A request in words to build, apply or implement an OpenSpec change, or to "
              "work through its tasks, loads `idea-to-code:build` and never "
              "`openspec-apply-change`.")
SETUP_COMMAND = "/idea-to-code:setup"


def between(text, start, end):
    return text.split(start, 1)[1].split(end, 1)[0]


def sentences(text):
    return re.split(r"(?<=[.;])\s+", text)


class SetupTextCase(unittest.TestCase):
    def setUp(self):
        self.text = SETUP_SKILL.read_text(encoding="utf-8")
        # The steps run from their heading to the next `## ` heading.
        self.steps = between(self.text, "## The steps", "\n## ")
        # A unit is the head of a numbered step or one bullet of it, with its continuation.
        self.units = re.split(r"\n(?=\d+\. \*\*|   - )", self.steps)

    def delete_unit(self):
        """The unit of the steps that names each of the seven unused skills."""
        units = [u for u in self.units if all(name in u for name in DELETED)]
        self.assertTrue(units, "no step or bullet of setup names each of the seven unused "
                               "OpenSpec skills: %s" % ", ".join(DELETED))
        return units[0]


class TestSetupDeletesTheUnusedSkills(SetupTextCase):
    """Scenario A fresh repo: the skill folders of the repo are exactly the five kept ones."""

    def test_setup_deletes_each_of_the_seven_unused_skills(self):
        unit = self.delete_unit()
        self.assertRegex(unit, r"(?i)\bdelet")

    def test_the_delete_follows_openspec_init_and_openspec_update(self):
        unit = self.delete_unit()
        self.assertIn("openspec init", unit)
        self.assertIn("openspec update", unit)
        self.assertGreater(self.text.index(unit), self.text.index("openspec init"),
                           "the delete comes before the first `openspec init` of setup")

    def test_the_delete_is_in_both_skill_folders_of_the_repo(self):
        unit = self.delete_unit()
        self.assertIn(".agents/skills/", unit)
        self.assertIn(".claude/skills/", unit)
        self.assertRegex(unit, r"\brepo\b")

    def test_setup_keeps_the_five_other_skills(self):
        unit = self.delete_unit()
        keep = " ".join(s for s in sentences(unit) if re.search(r"(?i)\bkeep|\bkept\b", s))
        for name in KEPT:
            with self.subTest(skill=name):
                self.assertIn(name, keep)

    def test_the_end_lists_each_deleted_skill_folder(self):
        end = self.text.split("## The end", 1)[1]
        lines = [s for s in sentences(end)
                 if re.search(r"(?i)\bdelet", s) and re.search(r"(?i)skill", s)]
        self.assertTrue(lines, "The end lists no deleted OpenSpec skill folder")

    def test_guard_setup_makes_no_commit(self):
        # Guard (scenario A fresh repo: `git log` holds no new commit).
        end = self.text.split("## The end", 1)[1]
        self.assertRegex(end, r"(?i)make no commit|makes no commit|commits? nothing")


class TestTheDeleteLeavesOtherReposAndTheGuardLine(SetupTextCase):
    """Scenario Other repos stay as they are, and the guard line stays as the backup."""

    def test_the_delete_touches_no_global_place(self):
        unit = self.delete_unit()
        self.assertNotIn("openspec config set", unit)
        self.assertNotRegex(unit, r"~/|<home>")

    def test_guard_setup_sets_only_the_twelve_workflows_globally(self):
        # Guard: setup sets no shorter workflow list in the global OpenSpec config.
        lists = re.findall(r"openspec config set workflows '(\[[^']*\])'", self.text)
        self.assertTrue(lists, "setup holds no line that sets the workflows of the profile")
        for text in lists:
            with self.subTest(line=text):
                self.assertEqual(set(json.loads(text)), GLOBAL_WORKFLOWS)

    def test_guard_the_repo_guide_keeps_the_build_line(self):
        # Guard (scenario A fresh repo: the repo guide holds the guard line of the build).
        step = between(self.text, "3. **The missing steps.**", "4. **A step that changes")
        self.assertIn(BUILD_LINE, step)


def run_check(root):
    """Run the check script on a repo root; return the exit code and all output."""
    result = subprocess.run(
        [sys.executable, str(CHECK_CONFIG), "--root", str(root)],
        capture_output=True, text=True, cwd=REPO_ROOT,
    )
    return result.returncode, result.stdout + result.stderr


class CheckScriptCase(unittest.TestCase):
    """A repo in a temporary folder, with the i2c.yaml of a fixture.

    The repo sits one folder down, so the folder above it holds no i2c.yaml.
    """

    def make_repo(self, fixture="valid"):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name) / "repo"
        root.mkdir()
        shutil.copy(FIXTURES / fixture / "i2c.yaml", root / "i2c.yaml")
        return root

    def add_skill(self, root, folder, name):
        path = root / folder / name
        path.mkdir(parents=True)
        (path / "SKILL.md").write_text("---\nname: %s\n---\n" % name, encoding="utf-8")
        return path

    def link_skill(self, root, name):
        """A link under .claude/skills/ to the folder under .agents/skills/, as openspec writes."""
        (root / ".claude" / "skills").mkdir(parents=True, exist_ok=True)
        os.symlink(Path("..") / ".." / ".agents" / "skills" / name,
                   root / ".claude" / "skills" / name)


class TestTheCheckScriptWarnsOfAnUnusedSkill(CheckScriptCase):
    def test_an_update_brought_apply_back(self):
        # Scenario An update brought apply back, and the Done when line of S1.
        root = self.make_repo()
        self.add_skill(root, ".claude/skills", "openspec-apply-change")
        code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assertIn(".claude/skills/openspec-apply-change", output)
        self.assertIn(SETUP_COMMAND, output)

    def test_each_of_the_seven_folders_is_named(self):
        root = self.make_repo()
        for name in DELETED:
            self.add_skill(root, ".agents/skills", name)
        code, output = run_check(root)
        self.assertEqual(code, 0, output)
        for name in DELETED:
            with self.subTest(skill=name):
                self.assertIn(".agents/skills/" + name, output)

    def test_the_folder_and_its_link_are_both_named(self):
        root = self.make_repo()
        self.add_skill(root, ".agents/skills", "openspec-onboard")
        self.link_skill(root, "openspec-onboard")
        code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assertIn(".agents/skills/openspec-onboard", output)
        self.assertIn(".claude/skills/openspec-onboard", output)
        self.assertIn(SETUP_COMMAND, output)

    def test_guard_the_five_kept_skills_draw_no_warning(self):
        # Guard: only the seven unused skills draw the warning.
        root = self.make_repo()
        for name in KEPT:
            self.add_skill(root, ".agents/skills", name)
            self.link_skill(root, name)
        code, output = run_check(root)
        self.assertEqual(code, 0, output)
        self.assertNotIn(SETUP_COMMAND, output)
        self.assertNotIn("openspec-", output)

    def test_guard_a_failing_config_file_still_exits_1(self):
        # Guard: the warning leaves the exit status of a failing config file as it is.
        root = self.make_repo("key_typo")
        self.add_skill(root, ".claude/skills", "openspec-apply-change")
        code, output = run_check(root)
        self.assertEqual(code, 1, output)


if __name__ == "__main__":
    unittest.main()
