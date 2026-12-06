"""Tests for the value `none` of the workspace block in the owner gate, in
maintainer/check_tree.py.

The expected behaviour comes from the change project-config-and-setup. Its spec of the
project config (A workspace may override the review tool, scenario The workspace wins) says
that the value of `workspace.review_tool` wins over `parts.review_tool` of the repo. A trial
session read the value `none` there as a missing key and used the repo's value, so slice S9
says that the owner gate names `none` as a value that wins too, and that a scratch copy of
the tree with that sentence removed fails the tree check. The test is a guard of the tree
check itself: it scrubs every copy of the phrase from the scratch copy first, so it passes
before and after the skill holds it.
"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"
PHRASE = "`none` is a value that wins too"
OTHER_WORDS = "`none` counts as no setting"
GATE = Path("skills") / "owner-gate" / "SKILL.md"


def scrub(text):
    """Replace each copy of the phrase, with a small or a capital first letter."""
    for form in (PHRASE, PHRASE[:1].upper() + PHRASE[1:]):
        text = text.replace(form, OTHER_WORDS)
    return text


class TestWorkspaceNoneWins(unittest.TestCase):
    """Slice S9, Done when: a scratch copy with the sentence removed fails the tree check.

    Guards scenario The workspace wins, with the value `none` in the workspace.
    """

    def test_guard_a_gate_without_the_none_sentence_fails_the_tree_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / "tree"
            shutil.copytree(REPO_ROOT, tree,
                            ignore=shutil.ignore_patterns(".git", "__pycache__", ".i2c"))
            path = tree / GATE
            path.write_text(scrub(path.read_text(encoding="utf-8")), encoding="utf-8")
            res = subprocess.run(
                [sys.executable, "-I", "-B", str(CHECK_TREE), "--tree", str(tree)],
                cwd=REPO_ROOT, capture_output=True, text=True, check=False,
            )
            self.assertEqual(res.returncode, 1, res.stdout)
            hits = [line for line in res.stdout.splitlines()
                    if line.startswith("FAIL") and str(GATE) in line
                    and "WS-NONE is absent" in line]
            self.assertTrue(hits, "no failure names WS-NONE in %s:\n%s" % (GATE, res.stdout))


if __name__ == "__main__":
    unittest.main()
