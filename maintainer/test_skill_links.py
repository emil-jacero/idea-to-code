"""Tests for the link rule of check c over `skills/` (design.md, "The link rule covers skills/").

Scenario A pull request with a broken skill link: the CI job runs the tree check, so a link in
`skills/` to a file that does not exist must fail check c, and the failure names the file, the
line and the link. The tests run maintainer/check_tree.py with `--tree` on copies of the repo,
each with one planted link, and read the exit code and the output.
"""

import unittest

from maintainer.test_reference_docs import TreeCopy
from maintainer.test_release_checks import check_lines, run_check_tree

CHECK = "check c"


def plant(copy: TreeCopy, rel: str, line: str) -> int:
    """Append one line to a file of the copy, after a blank line; return its line number."""
    path = copy.path(rel)
    text = path.read_text(encoding="utf-8")
    if not text.endswith("\n"):
        text += "\n"
    text += "\n"
    number = text.count("\n") + 1
    path.write_text(text + line + "\n", encoding="utf-8")
    return number


class ABrokenSkillLink(unittest.TestCase):
    """Scenario A pull request with a broken skill link (tree-check side)."""

    def assert_named(self, rel: str, target: str) -> None:
        copy = TreeCopy(self)
        number = plant(copy, rel, "See [the missing file](%s) for more." % target)
        done = run_check_tree(copy.root, ci=None)
        output = done.stdout + done.stderr
        self.assertNotEqual(done.returncode, 0, output)
        place = " %s:%d " % (rel, number)
        named = [line for line in check_lines(output, "FAIL", CHECK)
                 if place in line and target in line]
        self.assertTrue(named, "no failure of %s names %s and the link %r:\n%s"
                        % (CHECK, place, target, output))

    def test_broken_link_in_a_skill_file_fails(self):
        self.assert_named("skills/grilling/SKILL.md", "NO-SUCH-FILE.md")

    def test_broken_link_in_another_md_file_of_a_skill_fails(self):
        # Every `.md` file under skills/, not only SKILL.md.
        self.assert_named("skills/slice-build/CHECKS.md", "NO-SUCH-FILE.md")

    def test_broken_link_into_a_sibling_skill_fails(self):
        self.assert_named("skills/grilling/SKILL.md", "../build/NO-SUCH-FILE.md")


class ValidSkillLinks(unittest.TestCase):
    """Guards of scenario A pull request with a broken skill link: the rule must not fail a
    link that resolves."""

    def test_tree_as_it_is_passes_check_c(self):
        # A guard: every link in skills/ resolves today, so check c stays PASS.
        done = run_check_tree(TreeCopy(self).root, ci=None)
        output = done.stdout + done.stderr
        self.assertEqual(check_lines(output, "FAIL", CHECK), [], output)
        self.assertTrue(check_lines(output, "PASS", CHECK), output)

    def test_link_to_a_sibling_file_passes_check_c(self):
        # A guard: a relative link to a file in the same skill folder resolves.
        copy = TreeCopy(self)
        plant(copy, "skills/grilling/SKILL.md", "See [the ledger](LEDGER.md) for more.")
        done = run_check_tree(copy.root, ci=None)
        output = done.stdout + done.stderr
        self.assertEqual(check_lines(output, "FAIL", CHECK), [], output)
        self.assertTrue(check_lines(output, "PASS", CHECK), output)


if __name__ == "__main__":
    unittest.main()
