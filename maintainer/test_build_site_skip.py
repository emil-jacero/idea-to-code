"""Tests for the site build without its package (change docs-site, slice S4).

The build runs as a subprocess with the import of `markdown_it` blocked, so these tests need no
package and never skip. Expected values come from the Done when line of S4 and from design.md,
Packages are pinned by hash: without the package and without `CI` the build prints one SKIP line,
exits 0 and writes no site; with `CI` set it fails and names `maintainer/requirements-site.txt`.
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "maintainer" / "build_site.py"

# `sys.modules[name] = None` makes `import markdown_it` raise ImportError, on any python.
WRAPPER = (
    "import runpy, sys; sys.modules['markdown_it'] = None; "
    "sys.argv = [sys.argv[1]] + sys.argv[2:]; "
    "runpy.run_path(sys.argv[0], run_name='__main__')"
)


def run_blocked(out, ci):
    """Run the build with `markdown_it` blocked; `CI=1` when `ci`, else `CI` removed."""
    env = {k: v for k, v in os.environ.items() if k != "CI"}
    if ci:
        env["CI"] = "1"
    cmd = [sys.executable, "-c", WRAPPER, str(BUILD), "--out", str(out)]
    return subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)


class BuildWithoutPackage(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.out = Path(self._tmp.name) / "site"

    def test_without_ci_it_exits_zero(self):
        result = run_blocked(self.out, ci=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_without_ci_it_prints_one_skip_line(self):
        result = run_blocked(self.out, ci=False)
        lines = (result.stdout + result.stderr).splitlines()
        self.assertEqual(len(lines), 1, lines)
        self.assertTrue(lines[0].startswith("SKIP"), lines[0])

    def test_without_ci_it_writes_no_site(self):
        run_blocked(self.out, ci=False)
        self.assertTrue(not self.out.exists() or not any(self.out.iterdir()),
                        "the --out folder holds files")

    def test_with_ci_it_fails_and_names_the_requirements_file(self):
        """Guard: the failure under CI exists today and must stay."""
        result = run_blocked(self.out, ci=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("maintainer/requirements-site.txt", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
