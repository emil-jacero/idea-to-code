"""Tests for the terms of the flow in GLOSSARY.md (spec of merge-explore-propose, "The
glossary defines the terms of the flow").

The tests read GLOSSARY.md of the real repo and run maintainer/check_tree.py on it. The tree
check no longer checks the glossary (change testing-optimization, "The tree check fails on no
wording"), so no test plants a glossary without a term. A term is defined in the
form of the glossary: a line `**<term>**:` and the definition on the lines after it.
"""

import unittest

from maintainer.test_reference_docs import REPO_ROOT, fail_lines, run_check_tree
from maintainer.test_reference_tree import parse_fail

GLOSSARY = "GLOSSARY.md"

# The four terms that GLOSSARY.md defines.
TERMS = ("Idea", "Parked change", "Refine", "Ship")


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


if __name__ == "__main__":
    unittest.main()
