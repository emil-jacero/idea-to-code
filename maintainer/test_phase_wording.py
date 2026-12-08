"""Tests for the rule that the four parts of the flow are called phases.

The tests run maintainer/check_tree.py on copies of the repo with one planted fault each,
and read the files of the real repo that the rule covers: README.md, profiles/TEMPLATE.md,
workflow.html, the documents under docs/reference/ and the files under diagrams/.
"""

import re
import unittest

from maintainer.test_reference_docs import (
    REFERENCE,
    REPO_ROOT,
    TreeCopy,
    fail_lines,
    run_check_tree,
)

# The words that the rule forbids (spec of merge-explore-propose, "The four parts are
# called phases"). `five-step` ends at a word boundary, so the page id
# `2-the-path-five-steps-from-an-idea-to-main`, which the page keeps, is no hit.
FORBIDDEN = re.compile(r"\bfive steps\b|\bfive-step\b|\bfive workflow steps\b"
                       r"|\bfour steps\b|\bfour-step\b|\bStep [1-5]:")


def covered_files():
    """The files of the real repo that the rule covers."""
    files = [REPO_ROOT / "README.md", REPO_ROOT / "profiles" / "TEMPLATE.md",
             REPO_ROOT / "workflow.html"]
    files += sorted((REPO_ROOT / REFERENCE).glob("*.md"))
    files += sorted(p for p in (REPO_ROOT / "diagrams").iterdir() if p.is_file())
    return files


def svg_title_and_desc(path):
    text = path.read_text(encoding="utf-8")
    parts = re.findall(r"<(title|desc)\b[^>]*>(.*?)</\1>", text, re.S)
    return " ".join(body for _, body in parts)


class TestWordingFaultsFailCheckTree(unittest.TestCase):
    """Copies of the repo tree that call a phase a step fail check_tree.py."""

    def assertFailNames(self, res, *parts):
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        fails = fail_lines(res.stdout)
        self.assertTrue(
            any(all(part in line for part in parts) for line in fails),
            "no FAIL line names all of %r; FAIL lines:\n%s" % (parts, "\n".join(fails)),
        )

    def test_document_that_calls_a_phase_a_step_fails(self):
        """Scenario: A document that calls a phase a step fails check_tree.py."""
        copy = TreeCopy(self)
        path = copy.path(REFERENCE / "build.md")
        lines = path.read_text(encoding="utf-8").splitlines()
        self.assertTrue(lines and lines[0].startswith("# "), "build.md opens with no title")
        lines[0] = "# Step 3: Build"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "docs/reference/build.md:1")

    def test_page_that_tells_of_five_steps_fails(self):
        """Scenario: A page that tells of five steps fails check_tree.py."""
        copy = TreeCopy(self)
        path = copy.path("workflow.html")
        lines = path.read_text(encoding="utf-8").splitlines()
        index = next(i for i, line in enumerate(lines) if line.strip() == "</main>")
        lines.insert(index, "<p>The flow has five steps.</p>")
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "workflow.html:%d" % (index + 1))

    def test_document_that_tells_of_four_steps_fails(self):
        """Requirement: The four parts are called phases (`four steps` and `four-step`
        fail check_tree.py)."""
        for words in ("The flow has four steps.", "The four-step flow ends at main."):
            with self.subTest(words=words):
                copy = TreeCopy(self)
                path = copy.path(REFERENCE / "README.md")
                lines = path.read_text(encoding="utf-8").splitlines()
                lines.append(words)
                path.write_text("\n".join(lines) + "\n", encoding="utf-8")
                res = run_check_tree(copy.root)
                self.assertFailNames(res, "docs/reference/README.md:%d" % len(lines))


class TestRealRepoNamesThePhases(unittest.TestCase):
    """Scenario: The repo names the four parts as phases."""

    def test_check_tree_passes_and_setup_keeps_step_command(self):
        """Scenario: The repo names the four parts as phases (check_tree.py side)."""
        res = run_check_tree()
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("0 failed, 0 failures", res.stdout)
        setup = (REPO_ROOT / REFERENCE / "setup.md").read_text(encoding="utf-8")
        self.assertIn("step command", setup)

    def test_no_covered_file_calls_the_five_parts_steps(self):
        """Scenario: The repo names the four parts as phases (the files hold no forbidden word)."""
        hits = []
        for path in covered_files():
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for m in FORBIDDEN.finditer(line):
                    hits.append("%s:%d: %s" % (path.relative_to(REPO_ROOT).as_posix(), number,
                                               m.group(0)))
        self.assertEqual(hits, [], "\n".join(hits))

    def test_page_diagrams_and_readme_call_the_four_parts_phases(self):
        """Requirement: The four parts are called phases: the page, the diagrams and README.md
        call the four parts phases, and the page no longer tells of five."""
        page = (REPO_ROOT / "workflow.html").read_text(encoding="utf-8")
        self.assertIn("four phases", page, "workflow.html does not tell of four phases")
        self.assertNotIn("five phases", page, "workflow.html still tells of five phases")
        for name in ("the-path.svg", "the-path-overview.svg"):
            words = svg_title_and_desc(REPO_ROOT / "diagrams" / name)
            self.assertIn("phase", words.lower(),
                          "the title and description of diagrams/%s name no phase" % name)
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        opening = readme.split("\n## ", 1)[0]
        self.assertIn("phases", opening, "the opening of README.md does not name the phases")

    def test_template_links_name_no_step_by_number(self):
        """Done when: the link texts of profiles/TEMPLATE.md call the four parts phases."""
        text = (REPO_ROOT / "profiles" / "TEMPLATE.md").read_text(encoding="utf-8")
        texts = re.findall(r"\[([^\]]+)\]\(", text)
        steps = sorted({t for t in texts if re.match(r"Step [1-5]\b", t)})
        self.assertEqual(steps, [], "link texts of the template that call a phase a step")


if __name__ == "__main__":
    unittest.main()
