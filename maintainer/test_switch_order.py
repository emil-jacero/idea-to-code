"""Tests for the order check of the switches in maintainer/check_tree.py.

The expected behaviour comes from the change project-config-and-setup: its spec of the
project config says that a skill reads the switch of a part before any other key of that
part, and slice S4 says that each skill that reads a key of an optional part names the
switch of that part first. Both tests are guards of the tree check itself: they pass before
the skills change.
"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"
SKILL = Path("skills") / "slice-build" / "SKILL.md"
SWITCH = "When `parts.check_scripts` is `off`, check by hand."
SWITCH_PHRASE = "`parts.check_scripts` is `off`"
ORDER_FAIL = "`commands.slice_check` stands here, before SWITCH-CHECKS"


def run_with_switch(place, only=False):
    """Run the tree check on a scratch copy whose slice-build skill holds SWITCH.

    `place` is "top" (right after the frontmatter) or "end" (the last line). With `only`,
    each switch phrase the real skill already holds is first replaced by other words, so
    the inserted SWITCH is the only one in the copy, whatever the real skill text holds.
    """
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp) / "tree"
        shutil.copytree(REPO_ROOT, tree,
                        ignore=shutil.ignore_patterns(".git", "__pycache__", ".i2c"))
        path = tree / SKILL
        text = path.read_text(encoding="utf-8")
        if only:
            text = text.replace(SWITCH_PHRASE, "the check scripts part is turned off")
        lines = text.split("\n")
        if place == "top":
            end = lines.index("---", 1)
            lines.insert(end + 1, "\n" + SWITCH + "\n")
        else:
            lines.append("\n" + SWITCH + "\n")
        path.write_text("\n".join(lines), encoding="utf-8")
        res = subprocess.run(
            [sys.executable, "-I", "-B", str(CHECK_TREE), "--tree", str(tree)],
            cwd=REPO_ROOT, capture_output=True, text=True, check=False,
        )
    return [line for line in res.stdout.splitlines()
            if line.startswith("FAIL  check 1") and str(SKILL) in line]


class TestSwitchFirst(unittest.TestCase):
    """Slice S4, Done when: the switch of a part stands before the other keys of the part."""

    def test_a_switch_after_the_key_of_its_part_fails(self):
        hits = [line for line in run_with_switch("end", only=True) if ORDER_FAIL in line]
        self.assertTrue(hits, "no order failure for a switch on the last line")

    def test_a_switch_before_the_key_of_its_part_passes_the_order(self):
        fails = run_with_switch("top")
        self.assertFalse([line for line in fails if "before SWITCH-CHECKS" in line], fails)
        self.assertFalse([line for line in fails if "SWITCH-CHECKS is absent" in line], fails)


if __name__ == "__main__":
    unittest.main()
