"""Tests of the tree check for the key of a check script, slice S8 of the change config-form.

The expected behaviour comes from the spec of the project config, the requirement "A key that
names a place or a command is the switch of its part": `repo.commands.slice_check` and
`repo.commands.test_check` are each the switch of their check script, and the file holds no
second key that turns such a part on or off. So the tree check holds the build and verify to
the key of the slice check script, and no longer holds them to a switch of the check scripts
(the old `parts.check_scripts`, gone with the block `parts`).

The seam is the tree check of the kit, run on a copy of the kit with one planted change. A
test compares the FAIL lines of the copy with those of a clean copy.
"""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"
SLICE_BUILD = Path("skills") / "slice-build" / "SKILL.md"
VERIFY = Path("skills") / "verify" / "SKILL.md"
SLICE_KEY = "`repo.commands.slice_check`"
OLD_SWITCH = "`parts.check_scripts` is `off`"


def copy_tree(dest):
    tree = Path(dest) / "tree"
    shutil.copytree(REPO_ROOT, tree, symlinks=True,
                    ignore=shutil.ignore_patterns(".git", "__pycache__", ".i2c", "maintainer"))
    return tree


def fail_lines(tree):
    res = subprocess.run([sys.executable, "-I", "-B", str(CHECK_TREE), "--tree", str(tree)],
                         cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    return {line for line in res.stdout.splitlines() if line.startswith("FAIL")}


def scrub(path, phrase, other="words that are no fixed phrase"):
    """Replace each copy of a phrase in a file, in any letter case and line wrap."""
    if not path.is_file():
        return
    pattern = r"\s+".join(re.escape(word) for word in phrase.split(" "))
    path.write_text(re.sub(pattern, other, path.read_text(encoding="utf-8"), flags=re.I),
                    encoding="utf-8")


class TreeCheckCase(unittest.TestCase):
    clean = None

    def setUp(self):
        # The FAIL lines of a clean copy, read once for the class.
        if TreeCheckCase.clean is None:
            with tempfile.TemporaryDirectory() as tmp:
                TreeCheckCase.clean = fail_lines(copy_tree(tmp))

    def new_failures(self, rel, phrase):
        """The FAIL lines that name `rel`, on a copy whose `rel` no longer holds `phrase`."""
        with tempfile.TemporaryDirectory() as tmp:
            tree = copy_tree(tmp)
            scrub(tree / rel, phrase)
            new = fail_lines(tree) - self.clean
        return sorted(line for line in new if str(rel) in line)


class TestTheKeyOfTheSliceCheckScriptIsItsSwitch(TreeCheckCase):
    """Requirement: A key that names a place or a command is the switch of its part."""

    def test_the_build_without_the_key_of_the_slice_check_script_fails(self):
        # Scenario: A check script is named. The build runs the command of the key.
        self.assertTrue(self.new_failures(SLICE_BUILD, SLICE_KEY),
                        "the tree check does not hold %s to %s" % (SLICE_BUILD, SLICE_KEY))

    def test_verify_without_the_key_of_the_slice_check_script_fails(self):
        # Scenario: A check script is named. Verify runs the command of the key.
        self.assertTrue(self.new_failures(VERIFY, SLICE_KEY),
                        "the tree check does not hold %s to %s" % (VERIFY, SLICE_KEY))

    def test_the_build_needs_no_switch_of_the_check_scripts(self):
        # Scenario: No check script is named. The file holds no second key that turns the
        # part on or off, so the tree check asks for no switch of the check scripts.
        new = self.new_failures(SLICE_BUILD, OLD_SWITCH)
        self.assertFalse(new, "the tree check still asks %s for %s:\n%s"
                         % (SLICE_BUILD, OLD_SWITCH, "\n".join(new)))


if __name__ == "__main__":
    unittest.main()
