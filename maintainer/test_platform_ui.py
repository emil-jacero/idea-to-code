"""Run the Go tests of the management UI (platform/ui) inside the repo's one test command.

The Go tests hold the seam Management UI of the change hosted-platform: they run against an
in-process fake of Substrate's Control API, a fake atenet-router and a fake `plannotator`
command. Without `go` on the PATH this file skips, except when the environment variable `CI` is
set: then it fails, so a CI job that lost its Go toolchain cannot pass in silence.
"""

import os
import shutil
import subprocess
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
UI = REPO_ROOT / "platform" / "ui"


class TestGoTestsOfTheUI(unittest.TestCase):
    def test_go_tests_pass(self):
        """Scenario: A run started in the UI reaches the hub Inbox; The UI and the Inboxes listen
        on loopback only; Tokens come from the Secrets and are never logged (the UI side of each)
        Fails when: a Go test of platform/ui fails or does not build, or `go` is missing in CI.
        """
        go = shutil.which("go")
        if go is None:
            if "CI" in os.environ:
                self.fail("go is not on the PATH")
            self.skipTest("go is not on the PATH")
        done = subprocess.run([go, "test", "./..."], cwd=UI, capture_output=True, text=True,
                              timeout=900)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


if __name__ == "__main__":
    unittest.main()
