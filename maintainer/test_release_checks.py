"""Tests for the release rules of the tree check: the version rule of check b, and check d in CI.

The tests run maintainer/check_tree.py with `--tree` on copies of the repo, each with one
changed manifest or one changed environment, and read the exit code and the output.
"""

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

from maintainer.test_reference_docs import CHECK_TREE, REPO_ROOT, TreeCopy, fail_lines

CLAUDE = ".claude-plugin/plugin.json"
ANTIGRAVITY = ".antigravity-plugin/plugin.json"
MANIFESTS = (CLAUDE, ANTIGRAVITY)

# The message of check d under CI with no `agy` (design.md, "Check d in CI").
NO_AGY = "agy is not on the PATH"


def path_without_agy() -> str:
    """The PATH of this process, less each folder that holds an `agy`."""
    entries = os.environ.get("PATH", "").split(os.pathsep)
    return os.pathsep.join(
        entry for entry in entries
        if entry and not (Path(entry) / "agy").exists()
    )


def run_check_tree(tree: Path, ci: str | None) -> subprocess.CompletedProcess[str]:
    """Run the tree check on `tree` with no `agy` on the PATH; `CI` is set only when given."""
    env = dict(os.environ)
    env.pop("CI", None)
    if ci is not None:
        env["CI"] = ci
    env["PATH"] = path_without_agy()
    args = [sys.executable, "-I", "-B", str(CHECK_TREE), "--tree", str(tree)]
    return subprocess.run(args, cwd=REPO_ROOT, env=env, capture_output=True, text=True,
                          check=False)


def set_version(copy: TreeCopy, rel: str, version: str) -> int:
    """Set the `version` of a manifest of the copy; return the line of `"version"`."""
    path = copy.path(rel)
    data = json.loads(path.read_text(encoding="utf-8"))
    data["version"] = version
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    lines = path.read_text(encoding="utf-8").splitlines()
    return next(index + 1 for index, line in enumerate(lines) if '"version"' in line)


def check_lines(output: str, prefix: str, check: str) -> list[str]:
    return [line for line in output.splitlines()
            if line.startswith(prefix) and (" %s " % check) in line]


class VersionRule(unittest.TestCase):
    """Scenarios A pre-release version and A version with a prefix, and the rest of the rule."""

    def assert_refused(self, version: str) -> None:
        # Both manifests get the same value, so the rule that the two agree stays quiet
        # and only the version rule can fail.
        copy = TreeCopy(self)
        lines = {rel: set_version(copy, rel, version) for rel in MANIFESTS}
        done = run_check_tree(copy.root, ci=None)
        output = done.stdout + done.stderr
        self.assertNotEqual(done.returncode, 0, output)
        failures = check_lines(output, "FAIL", "check b")
        for rel, line in lines.items():
            # A failure names the file by its path in the tree that is read.
            place = " %s:%d " % (rel, line)
            named = [text for text in failures
                     if place in text and "version" in text and version in text]
            self.assertTrue(named, "no failure of check b names %s, `version` and %r:\n%s"
                            % (place, version, output))

    def test_pre_release_version_is_refused(self):
        self.assert_refused("0.3.0-rc.1")

    def test_version_with_v_prefix_is_refused(self):
        # A guard of scenario A version with a prefix: check b refuses `v0.2.0` before the change.
        self.assert_refused("v0.2.0")

    def test_version_with_two_parts_is_refused(self):
        # A guard of the version rule (MAJOR.MINOR.PATCH): check b refuses `1.0` before the change.
        self.assert_refused("1.0")

    def test_version_with_build_part_is_refused(self):
        # A guard of the version rule (no build part): check b refuses `0.2.0+build.5` before the change.
        self.assert_refused("0.2.0+build.5")

    def test_version_with_leading_zero_is_refused(self):
        self.assert_refused("0.01.0")

    def test_core_version_passes_check_b(self):
        # A guard of the version rule: a core version with a two-digit part stays valid.
        copy = TreeCopy(self)
        for rel in MANIFESTS:
            set_version(copy, rel, "0.10.2")
        done = run_check_tree(copy.root, ci=None)
        output = done.stdout + done.stderr
        self.assertEqual(check_lines(output, "FAIL", "check b"), [], output)
        self.assertTrue(check_lines(output, "PASS", "check b"), output)


class ManifestsDriftApart(unittest.TestCase):
    """Scenario Manifests drift apart (a guard: check b does this before the change)."""

    def test_one_changed_version_fails_and_names_the_field(self):
        # 99.0.0 is a valid version that no release has, so only the rule that the two
        # agree can fail. The current version is read, as each release changes it.
        copy = TreeCopy(self)
        current = json.loads(copy.path(ANTIGRAVITY).read_text(encoding="utf-8"))["version"]
        changed = "99.0.0"
        set_version(copy, CLAUDE, changed)
        done = run_check_tree(copy.root, ci=None)
        output = done.stdout + done.stderr
        self.assertNotEqual(done.returncode, 0, output)
        named = [text for text in check_lines(output, "FAIL", "check b")
                 if "`version`" in text and changed in text and current in text]
        self.assertTrue(named, "no failure of check b names the field `version`:\n%s" % output)


class CheckDInCI(unittest.TestCase):
    """Check d fails under `CI` with no `agy`, and still skips without `CI`."""

    def test_ci_without_agy_fails_check_d(self):
        copy = TreeCopy(self)
        done = run_check_tree(copy.root, ci="true")
        output = done.stdout + done.stderr
        self.assertNotEqual(done.returncode, 0, output)
        failures = check_lines(output, "FAIL", "check d")
        self.assertTrue([text for text in failures if NO_AGY in text],
                        "no failure of check d says %r:\n%s" % (NO_AGY, output))
        self.assertEqual(check_lines(output, "SKIP", "check d"), [], output)

    def test_no_ci_without_agy_skips_check_d(self):
        # A guard: a local run with no `agy` prints SKIP before and after the change.
        copy = TreeCopy(self)
        done = run_check_tree(copy.root, ci=None)
        output = done.stdout + done.stderr
        skips = check_lines(output, "SKIP", "check d")
        self.assertTrue([text for text in skips if NO_AGY in text], output)
        self.assertEqual(check_lines(output, "FAIL", "check d"), [], output)


if __name__ == "__main__":
    unittest.main()
