"""Tests for the terms of the flow in GLOSSARY.md (spec of merge-explore-propose, "The
glossary defines the terms of the flow").

The tests run maintainer/check_tree.py on the real repo, and with `--tree` on copies of
the repo whose GLOSSARY.md holds every term of the flow but one. A term is defined in the
form of the glossary: a line `**<term>**:` and the definition on the lines after it.
"""

import re
import unittest

from maintainer.test_reference_docs import REPO_ROOT, TreeCopy, fail_lines, run_check_tree
from maintainer.test_reference_tree import parse_fail

GLOSSARY = "GLOSSARY.md"

# The four terms that GLOSSARY.md defines.
TERMS = ("Idea", "Parked change", "Refine", "Ship")

# A definition of each term, used only where the glossary of the copy has none yet.
FIXTURE_DEFINITIONS = {
    "Idea": "The first phase of the flow: the grill of an idea, then the write of the change.",
    "Parked change": "A change whose plan is approved and pushed on its own branch, and "
                     "whose build has not started.",
    "Refine": "A new pass of the Idea phase on a written change, before its first tests "
              "commit.",
    "Ship": "The last phase of the flow: the archive, the push and the draft pull request "
            "marked ready for review.",
}


def entry(term):
    """The lines of a glossary entry: `**<term>**:` and its definition."""
    return "**%s**:\n%s\n" % (term, FIXTURE_DEFINITIONS[term])


def entry_pattern(term):
    """An entry of the term: its line `**<term>**:` and the lines up to an empty line."""
    return re.compile(r"^\*\*%s\*\*:[^\n]*\n(?:[^\n]+\n)*\n*" % re.escape(term), re.M)


def glossary_without(text, left_out):
    """The glossary text with an entry for each term but `left_out`, which has none."""
    if not text.endswith("\n"):
        text += "\n"
    text = entry_pattern(left_out).sub("", text)
    for term in TERMS:
        if term != left_out and not entry_pattern(term).search(text):
            text += "\n" + entry(term)
    return text


def glossary_with_all(text):
    """The glossary text with an entry for each of the four terms."""
    if not text.endswith("\n"):
        text += "\n"
    for term in TERMS:
        if not entry_pattern(term).search(text):
            text += "\n" + entry(term)
    return text


def glossary_fails(res):
    """The (place, text) of each FAIL line whose place is in GLOSSARY.md."""
    fails = [parse_fail(line) for line in fail_lines(res.stdout)]
    return [(place, text) for place, text in fails if place.startswith(GLOSSARY)]


class TestGlossaryOnRealRepo(unittest.TestCase):
    """Scenario: The glossary holds the four terms."""

    def test_glossary_defines_the_four_terms(self):
        text = (REPO_ROOT / GLOSSARY).read_text(encoding="utf-8")
        lines = text.splitlines()
        for term in TERMS:
            with self.subTest(term=term):
                heads = [index for index, line in enumerate(lines)
                         if line.strip() == "**%s**:" % term]
                self.assertEqual(len(heads), 1, "GLOSSARY.md holds %d entries `**%s**:`, "
                                 "not one" % (len(heads), term))
                after = lines[heads[0] + 1] if heads[0] + 1 < len(lines) else ""
                self.assertTrue(after.strip() and not after.startswith("_Avoid_"),
                                "the entry `**%s**:` of GLOSSARY.md holds no definition"
                                % term)
        res = run_check_tree()
        self.assertEqual(glossary_fails(res), [])
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)


class TestGlossaryFaultsFailCheckTree(unittest.TestCase):
    """Copies of the repo tree whose GLOSSARY.md lacks one term."""

    def test_glossary_with_the_four_terms_gives_no_failure(self):
        """Guard. Scenario: The glossary holds the four terms (a copy with all four gives no
        failure in GLOSSARY.md, so a check that always fails cannot pass the tests below)."""
        copy = TreeCopy(self)
        path = copy.path(GLOSSARY)
        path.write_text(glossary_with_all(path.read_text("utf-8")), "utf-8")
        res = run_check_tree(copy.root)
        self.assertEqual(glossary_fails(res), [], msg=res.stdout)

    def test_glossary_without_a_term_fails(self):
        """Scenario: A glossary without a term fails check_tree.py (`Parked change`, and
        each other term); and the Done when of S5: a copy whose GLOSSARY.md lacks Refine
        fails. The title `# Idea to Code` defines no term `Idea`."""
        for term in TERMS:
            with self.subTest(term=term):
                copy = TreeCopy(self)
                path = copy.path(GLOSSARY)
                text = glossary_without(path.read_text("utf-8"), term)
                self.assertNotRegex(text, r"(?m)^\*\*%s\*\*:" % re.escape(term))
                for other in TERMS:
                    if other != term:
                        self.assertRegex(text, r"(?m)^\*\*%s\*\*:" % re.escape(other))
                path.write_text(text, "utf-8")
                res = run_check_tree(copy.root)
                self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
                self.assertTrue(
                    any(term in text for _, text in glossary_fails(res)),
                    "no FAIL line at GLOSSARY.md names the term `%s`; FAIL lines:\n%s"
                    % (term, "\n".join(fail_lines(res.stdout))))


if __name__ == "__main__":
    unittest.main()
