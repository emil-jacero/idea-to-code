"""Test of the check script on a workspace file, for slice S3 of the change workspace.

The seam is skills/setup/check_config.py, run as a command on a workspace file of the form that
setup writes. The tests of the text of skills/setup/SKILL.md and of examples/workspace-guide.md
are gone (plugin-release: The suite holds no word test).

The expected value comes from the delta spec setup-command of the change: scenario A workspace
with a store.
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_CONFIG = REPO_ROOT / "skills" / "setup" / "check_config.py"

# The store of the scenarios A workspace with a store and A repo below a workspace with a store.
STORE = "platform-enhancements"


class TestSetupWritesOnlyTheFilesOfAWorkspace(unittest.TestCase):
    """Requirement: Setup writes only the files of a workspace."""

    def test_the_check_script_passes_on_a_workspace_file_with_a_store(self):
        # Scenario: A workspace with a store
        # Fails when: the check script refuses a workspace file of version 7 that names its
        # store, in the form that setup writes
        # Slice S1 of the change workspace gave the check script the key; the file is of the
        # form that setup writes, at the current version, 7 since the change
        # verify-passes-and-findings. The test was a guard of the change workspace; with version
        # 7 it waits for the check script of version 7, so its name does not start with
        # `test_guard_`.
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "i2c.yaml").write_text(
                "version: 7\n\nglobal:\n  plannotator: on\n  autonomy: step\n\nworkspace:\n"
                "  openspec_store: %s\n" % STORE, encoding="utf-8")
            res = subprocess.run([sys.executable, str(CHECK_CONFIG), "--root", tmp],
                                 capture_output=True, text=True, cwd=REPO_ROOT)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)


if __name__ == "__main__":
    unittest.main()
