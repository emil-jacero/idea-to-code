"""Tests for the tree rules on the reference documents, after WORKFLOW.md is gone.

The tests run maintainer/check_tree.py with `--tree` on copies of the repo with one planted
fault each of a check that the tree check keeps: a reference
document that is missing, a link target that no reference document links to, and a link into
the main branch that does not resolve.
"""

import json
import re
import unittest

from maintainer.test_reference_docs import (
    REFERENCE,
    REPO_ROOT,
    TreeCopy,
    fail_lines,
    run_check_tree,
)


# The three link targets that the reference documents must link to.
LINK_TARGETS = ("examples/project-rules.md", "examples/verify.md", "profiles/TEMPLATE.md")


def main_branch_base() -> str:
    """The address of this repo's main branch: `repository` of plugin.json plus /blob/main/."""
    manifest = json.loads((REPO_ROOT / ".claude-plugin" / "plugin.json").read_text("utf-8"))
    return manifest["repository"].rstrip("/") + "/blob/main/"


def parse_fail(line: str) -> tuple[str, str]:
    """(place, text) of a FAIL line: `FAIL  <check>  [<group>] <place>  <text>`."""
    match = re.match(r"FAIL\s+.*?\[[^\]]*\]\s+(\S+)\s+(.*)$", line)
    if not match:
        return "", line
    return match.group(1), match.group(2)


class FaultCase(unittest.TestCase):
    def assertFailAt(self, res, place_prefix: str, *in_text: str) -> None:
        """A FAIL line has a place that starts with place_prefix and a text with each part."""
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        fails = [parse_fail(line) for line in fail_lines(res.stdout)]
        self.assertTrue(
            any(place.startswith(place_prefix) and all(part in text for part in in_text)
                for place, text in fails),
            "no FAIL line at %r names all of %r; FAIL lines:\n%s"
            % (place_prefix, in_text, "\n".join(fail_lines(res.stdout))),
        )

    def assertNoFailAt(self, res, place_prefix: str) -> None:
        fails = [line for line in fail_lines(res.stdout)
                 if parse_fail(line)[0].startswith(place_prefix)]
        self.assertEqual(fails, [], "FAIL lines at %r:\n%s" % (place_prefix, "\n".join(fails)))


class TestTheFullSet(FaultCase):
    """Requirement: Eight reference documents under docs/reference."""

    def test_missing_reference_document_fails(self):
        """Scenario: A missing reference document fails check_tree.py."""
        copy = TreeCopy(self)
        copy.path(REFERENCE / "verify.md").unlink()
        res = run_check_tree(copy.root)
        self.assertFailAt(res, "docs/reference/verify.md:")

    def test_missing_new_phase_document_fails(self):
        """Scenario: A missing reference document fails check_tree.py (idea.md and ship.md
        are two of the eight)."""
        for name in ("idea.md", "ship.md"):
            with self.subTest(document=name):
                copy = TreeCopy(self)
                path = copy.path(REFERENCE / name)
                if path.exists():
                    path.unlink()
                res = run_check_tree(copy.root)
                self.assertFailAt(res, "docs/reference/%s:" % name)


class TestFixedPhrasesAndLinkTargets(FaultCase):
    """Requirement: Tree checker reads the reference documents."""

    def test_no_link_to_a_link_target_fails(self):
        """Scenario: No link to the profile template fails check_tree.py; and the Done when
        rule on the other two link targets."""
        for target in LINK_TARGETS:
            with self.subTest(target=target):
                copy = TreeCopy(self)
                link = re.compile(r"\[([^\]]*)\]\((?:\.\./)+%s(?:#[^)]*)?\)" % re.escape(target))
                removed = 0
                for path in sorted(copy.path(REFERENCE).glob("*.md")):
                    text, count = link.subn(r"\1", path.read_text("utf-8"))
                    removed += count
                    path.write_text(text, "utf-8")
                self.assertGreater(removed, 0, "no reference document links to %s" % target)
                res = run_check_tree(copy.root)
                self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
                fails = [parse_fail(line) for line in fail_lines(res.stdout)]
                self.assertTrue(
                    any(target in text for _, text in fails),
                    "no FAIL line names %s; FAIL lines:\n%s"
                    % (target, "\n".join(fail_lines(res.stdout))),
                )


class TestLinksIntoMain(FaultCase):
    """Requirement: Links into this repo's main branch resolve."""

    def test_template_link_to_a_missing_heading_fails(self):
        """Scenario: A template link to a missing heading fails check_tree.py."""
        copy = TreeCopy(self)
        url = main_branch_base() + "docs/reference/idea.md#no-such-heading"
        line = copy.append("profiles/TEMPLATE.md", "Template", ["See [idea](%s)." % url])
        res = run_check_tree(copy.root)
        self.assertFailAt(res, "profiles/TEMPLATE.md:%d" % line, url)

    def test_readme_link_to_a_missing_file_fails(self):
        """Done when: check_tree.py holds the rule on the links into the main branch (path)."""
        copy = TreeCopy(self)
        url = main_branch_base() + "docs/reference/no-such-document.md"
        line = copy.append("README.md", "README", ["See [the missing one](%s)." % url])
        res = run_check_tree(copy.root)
        self.assertFailAt(res, "README.md:%d" % line, url)

    def test_reference_link_to_a_missing_heading_fails(self):
        """Done when: the rule on the links into the main branch holds for docs/reference/."""
        copy = TreeCopy(self)
        url = main_branch_base() + "docs/reference/build.md#no-such-heading"
        line = copy.append(REFERENCE / "other-roads.md", "Other roads",
                           ["See [the build](%s)." % url])
        res = run_check_tree(copy.root)
        self.assertFailAt(res, "docs/reference/other-roads.md:%d" % line, url)

    def test_links_into_main_that_resolve_pass(self):
        """Guard. Requirement: Links into this repo's main branch resolve (no false failure)."""
        copy = TreeCopy(self)
        base = main_branch_base()
        line = copy.append("profiles/TEMPLATE.md", "Template", [
            "See [intake](%sdocs/reference/idea.md#stage-1-intake)." % base,
            "See [the setup](%sdocs/reference/setup.md)." % base,
        ])
        res = run_check_tree(copy.root)
        for number in (line, line + 1):
            self.assertNoFailAt(res, "profiles/TEMPLATE.md:%d" % number)


if __name__ == "__main__":
    unittest.main()
