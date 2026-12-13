"""Tests for slice S1 of the change build-apply-lessons: setup deletes the OpenSpec skills
that the flow never loads, and the check script warns when one of them is back.

The expected values come from the specs of the change: setup-command (Setup deletes the
OpenSpec skills the flow never loads, scenario A fresh repo; The delete leaves other repos
and the guard line, scenario Other repos stay as they are) and project-config (The check
script warns of an unused OpenSpec skill, scenario An update brought apply back).

The tests run skills/setup/check_config.py as a command on a repo built in a temporary folder.
The tests of the text of skills/setup/SKILL.md are gone (plugin-release: The suite holds no word
test).
A test whose name starts with `test_guard_` holds before the change by design.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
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
SETUP_COMMAND = "/idea-to-code:setup"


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
