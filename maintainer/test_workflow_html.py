"""Guard tests for workflow.html: the real page passes the repo checks.

The form of the page (the screens, the panels, the owner notes, the What if and the loop
diagrams) is checked by maintainer/check_page.py; its tests are in test_check_page.py.
"""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_PAGE = REPO_ROOT / "maintainer" / "check_page.py"
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"


class TestWorkflowHtmlGuards(unittest.TestCase):
    """Guard tests keeping the real page green on the repo checks."""


    def test_guard_check_page_passes_all_checks(self):
        """Guard for the scenario The real page passes as a walkthrough: maintainer/check_page.py
        passes every check on workflow.html."""
        res = subprocess.run(
            [sys.executable, "-I", str(CHECK_PAGE)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        fails = [line for line in res.stdout.splitlines() if line.startswith("FAIL")]
        self.assertEqual(fails, [], msg=res.stdout)
        self.assertIn("ALL PASS", res.stdout)

    def test_guard_check_tree_passes(self):
        """Guard: maintainer/check_tree.py passes on the repo tree."""
        res = subprocess.run(
            [sys.executable, "-I", "-B", str(CHECK_TREE)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("0 failed, 0 failures", res.stdout)


if __name__ == "__main__":
    unittest.main()
