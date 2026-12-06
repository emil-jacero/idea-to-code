"""Tests for the two exceptions of the tree check that the repo guide needs.

The repo guide `AGENTS.md` stands at the root, so that Claude Code (through `CLAUDE.md`) and
`agy` both load it. Two checks refused it:

- the leak checks 9 and a refused the address of the attribution line,
  `noreply@anthropic.com`; that one address is now allowed, and every other address still fails;
- check d refused the warning of `agy plugin validate --strict` that a root `AGENTS.md` is never
  loaded as a plugin rule; that one warning on that one file is now accepted, and every other
  warning still fails.

The tests run maintainer/check_tree.py with `--tree` on copies of the repo. Check d runs a stub
`agy` that prints a fixed report, so the tests need no real `agy`.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from maintainer.test_reference_docs import CHECK_TREE, REPO_ROOT, TreeCopy, fail_lines

ATTRIBUTION = "- Attribution: `Co-Authored-By: Claude <noreply@anthropic.com>`, optional."
NEVER_LOADED = "never loaded: plugins load rules only from rules/. Move it to rules/AGENTS.md"


def stub_agy(test: unittest.TestCase, findings: list[dict]) -> str:
    """A folder with an `agy` that prints `findings` as the JSON report of a strict run."""
    tmp = tempfile.TemporaryDirectory()
    test.addCleanup(tmp.cleanup)
    folder = Path(tmp.name)
    report = json.dumps({"findings": findings})
    failed = any(item["severity"] in ("error", "warning") for item in findings)
    script = folder / "agy"
    script.write_text(
        "#!/bin/sh\ncat <<'EOF'\n%s\nEOF\nexit %d\n" % (report, 1 if failed else 0),
        encoding="utf-8")
    script.chmod(0o755)
    return str(folder)


def run_check_tree(tree: Path, agy_folder: str | None = None) -> subprocess.CompletedProcess[str]:
    """Run the tree check on `tree`; with `agy_folder`, its stub `agy` comes first on the PATH."""
    env = dict(os.environ)
    env.pop("CI", None)
    if agy_folder is not None:
        env["PATH"] = agy_folder + os.pathsep + env.get("PATH", "")
    args = [sys.executable, "-I", "-B", str(CHECK_TREE), "--tree", str(tree)]
    return subprocess.run(args, cwd=REPO_ROOT, env=env, capture_output=True, text=True,
                          check=False)


def check_fails(output: str, check: str) -> list[str]:
    return [line for line in fail_lines(output) if (" check %s " % check) in line]


class AttributionAddress(unittest.TestCase):
    """The leak checks allow `noreply@anthropic.com` and refuse every other address."""

    def write_guide(self, copy: TreeCopy, line: str) -> None:
        copy.path("AGENTS.md").write_text("# Guide\n\n## Text rules\n\n%s\n" % line,
                                          encoding="utf-8")

    def test_attribution_address_passes_checks_9_and_a(self):
        copy = TreeCopy(self)
        self.write_guide(copy, ATTRIBUTION)
        output = run_check_tree(copy.root).stdout
        self.assertEqual([], check_fails(output, "9") + check_fails(output, "a"), output)

    def test_other_address_still_fails_checks_9_and_a(self):
        copy = TreeCopy(self)
        self.write_guide(copy, "- Contact: `someone@mail.test`.")
        output = run_check_tree(copy.root).stdout
        self.assertTrue(any("AGENTS.md:5" in line for line in check_fails(output, "9")), output)
        self.assertTrue(any("AGENTS.md:5" in line for line in check_fails(output, "a")), output)

    def test_address_inside_a_longer_address_still_fails(self):
        copy = TreeCopy(self)
        self.write_guide(copy, "- Contact: `x.noreply@anthropic.com.evil.test`.")
        output = run_check_tree(copy.root).stdout
        self.assertTrue(check_fails(output, "9"), output)


class RootGuideWarning(unittest.TestCase):
    """Check d accepts the never-loaded warning on the root `AGENTS.md` and nothing more."""

    def test_never_loaded_warning_on_root_guide_passes(self):
        agy = stub_agy(self, [{"severity": "warning", "file": "AGENTS.md",
                               "message": NEVER_LOADED}])
        done = run_check_tree(TreeCopy(self).root, agy)
        self.assertEqual([], check_fails(done.stdout, "d"), done.stdout)

    def test_never_loaded_warning_on_other_file_fails(self):
        agy = stub_agy(self, [{"severity": "warning", "file": "docs/AGENTS.md",
                               "message": NEVER_LOADED}])
        done = run_check_tree(TreeCopy(self).root, agy)
        self.assertTrue(check_fails(done.stdout, "d"), done.stdout)

    def test_other_warning_on_root_guide_fails(self):
        agy = stub_agy(self, [{"severity": "warning", "file": "AGENTS.md",
                               "message": "unknown key: frontmatter"}])
        done = run_check_tree(TreeCopy(self).root, agy)
        self.assertTrue(check_fails(done.stdout, "d"), done.stdout)

    def test_error_on_root_guide_fails(self):
        agy = stub_agy(self, [{"severity": "error", "file": "AGENTS.md",
                               "message": NEVER_LOADED}])
        done = run_check_tree(TreeCopy(self).root, agy)
        self.assertTrue(check_fails(done.stdout, "d"), done.stdout)


if __name__ == "__main__":
    unittest.main()
