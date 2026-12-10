"""Text tests of the migration guide, skills/setup/MIGRATE.md, for slice S6 of config-form.

The expected values come from the delta spec config-migration (A migration guide holds one
section per version: scenarios The section of version 1 and A stale line of a copied file)
and from design.md (The migration guide and its section of version 1), and the two stale
lines from evidence/04-versioned-setup/facts.md.

The form of the guide (the writer of the guide follows it):

- One section per version, under the heading `## Version <n>`, in the order of the versions.
  The tree check reads the last such heading as the version of the guide.
- A section holds its six parts, each under a `### ` heading of its own. Each heading holds
  the words of its part: `why` (why the version exists), `still work` (whether a file of the
  version before still works), `program` (what the program does), `ask` (what the session
  asks the owner), `other files` (what the session changes in the other files that setup
  wrote) and `done` (when the migration is done).
- A rule stands in one sentence, as in maintainer/test_inbox_skill.py.

A missing guide fails each test on an assertion that names the file.
"""

import re
import unittest
from pathlib import Path

from maintainer.test_inbox_skill import has_sentence, read, sentences

REPO_ROOT = Path(__file__).resolve().parent.parent
MIGRATE = REPO_ROOT / "skills" / "setup" / "MIGRATE.md"
REL = "skills/setup/MIGRATE.md"

# The six parts of a section (config-migration: A migration guide holds one section per
# version), each as the pattern that its `### ` heading holds.
PARTS = {
    "why the version exists": r"\bwhy\b",
    "whether a file of the version before still works": r"still works?",
    "what the program does": r"\bprogram\b",
    "what the session asks the owner": r"\bask",
    "what the session changes in the other files": r"other files",
    "when the migration is done": r"\bdone\b",
}

# The two lines of the OpenSpec config that release 0.7.0 changed in the example
# (evidence/04-versioned-setup/facts.md, 1).
REMOVED_LINE = "inside OpenSpec's apply skill"
OLD_WORDS = "Apply pushes nothing"
NEW_WORDS = "The build pushes nothing"


def version_sections(text):
    """Each `## Version <n>` section of the guide, as a list of (n, body)."""
    found = list(re.finditer(r"^## Version (\d+)\s*$", text, re.M))
    out = []
    for i, m in enumerate(found):
        end = found[i + 1].start() if i + 1 < len(found) else len(text)
        body = text[m.end():end]
        nxt = re.search(r"^## ", body, re.M)
        out.append((int(m.group(1)), body[:nxt.start()] if nxt else body))
    return out


class GuideCase(unittest.TestCase):
    def setUp(self):
        self.assertTrue(MIGRATE.is_file(),
                        "%s does not exist: the setup skill holds no migration guide" % REL)
        self.text = read(MIGRATE)

    def section_one(self):
        sections = dict(version_sections(self.text))
        self.assertIn(1, sections, "%s has no section `## Version 1`" % REL)
        return sections[1]


class TestTheSectionOfVersion1(GuideCase):
    """Scenario: The section of version 1."""

    def test_the_guide_holds_one_section_per_version_in_order(self):
        numbers = [n for n, _ in version_sections(self.text)]
        self.assertTrue(numbers, "%s has no section `## Version <n>`" % REL)
        self.assertEqual(numbers, list(range(1, len(numbers) + 1)))

    def test_the_section_holds_each_of_the_six_parts(self):
        headings = re.findall(r"^### (.+)$", self.section_one(), re.M)
        for part, pattern in PARTS.items():
            with self.subTest(part=part):
                self.assertTrue([h for h in headings if re.search(pattern, h, re.I)],
                                "the section of version 1 of %s has no `### ` heading for %s"
                                % (REL, part))

    def asks_part(self):
        body = self.section_one()
        m = re.search(r"^### [^\n]*\bask[^\n]*$(.*?)(?=^### |\Z)", body, re.M | re.S | re.I)
        self.assertIsNotNone(m, "the section of version 1 of %s has no part on what the "
                             "session asks" % REL)
        return m.group(1)

    def test_the_session_asks_the_id_of_the_store(self):
        self.assertIn("`repo.openspec_store`", self.asks_part())

    def test_the_session_asks_the_place_of_the_tracker(self):
        self.assertIn("`repo.tracker.place`", self.asks_part())


class TestTheOldTextOfNoDecisionHome(GuideCase):
    """Verify finding 1 of config-form. Requirement (project-config): The offers to write a
    term or a decision follow the places: a present `repo.rules.decision_records.decision_home`
    turns the offer of a decision on. The old example wrote `No decision home.` as its default,
    and the program moves that text as it is. What the session does with it is a judgement, so
    the section of version 1 names it in one sentence with the key and the text."""

    def test_the_section_names_the_decision_home_that_says_none(self):
        self.assertTrue(
            has_sentence(self.section_one(), r"`repo\.rules\.decision_records\.decision_home`",
                         r"No decision home"),
            "no sentence of the section of version 1 of %s names "
            "`repo.rules.decision_records.decision_home` with the old text `No decision home.`"
            % REL)


class TestNoDecisionHomeMovesWithTheGlossaryOff(GuideCase):
    """Second verify finding of config-form, with the owner's answer. Requirement
    (config-migration): The first step turns five switches into places. With
    `parts.glossary_and_decision_records: off` the program removes and prints
    `rules.decision_records.decision_home`, so no decision home moves with that switch off.
    The section of version 1 says no such case."""

    def test_no_sentence_says_that_a_decision_home_moves_with_the_glossary_off(self):
        found = [s for s in sentences(self.section_one())
                 if re.search(r"decision_home", s)
                 and re.search(r"glossary_and_decision_records`?:? *`?off\b", s)
                 and re.search(r"\bmove[ds]?\b", s, re.I)]
        self.assertEqual(found, [],
                         "the section of version 1 of %s says that a decision home moves with "
                         "the old switch `parts.glossary_and_decision_records: off`" % REL)


class TestAStaleLineOfACopiedFile(GuideCase):
    """Scenario: A stale line of a copied file."""

    def test_the_section_names_the_openspec_config(self):
        self.assertIn("openspec/config.yaml", self.section_one())

    def test_the_section_names_the_line_that_went(self):
        self.assertIn(REMOVED_LINE, self.section_one())

    def test_the_section_names_the_changed_words(self):
        body = self.section_one()
        self.assertIn(OLD_WORDS, body)
        self.assertIn(NEW_WORDS, body)

    def test_the_session_shows_a_stale_line_to_the_owner_before_it_changes_one(self):
        self.assertTrue(
            has_sentence(self.section_one(), r"\bshow", r"\bowner\b", r"\bbefore\b",
                         r"\bchang"),
            "no sentence of the section of version 1 of %s shows a stale line to the owner "
            "before it changes one" % REL)


if __name__ == "__main__":
    unittest.main()
