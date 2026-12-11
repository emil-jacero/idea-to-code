"""Tests for examples/openspec-config.yaml after the commands and the gates moved to i2c.yaml.

The expected values come from the change project-config-and-setup: its spec of the project
config (the `commands` block and the `gates` block hold the commands and the gates, and no
skill reads them from the `context:` block) and slice S3, Done when: the example OpenSpec
config holds no command line and no gate line.

Slice S8 of idea-stages-and-ledger adds the idea-phase scenario The example config names the
field: the rule for the Slices section in examples/openspec-config.yaml, and in
openspec/config.yaml, names the five fields Delivers, Seam, May affect, Depends on and Done when,
each as a code span with its colon, in that order.

Slice S2 of wider-research-rule adds the evidence-for-writers scenario The example config
(requirement The config rules name the field): the rule names six fields, with `Evidence:` last,
says what the field holds, and the tasks rule names the `Evidence:` line of a change with no
Slices section. The same holds for openspec/config.yaml.
"""

import re
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = REPO_ROOT / "examples" / "openspec-config.yaml"

# The labels of the old command lines and gate lines of the `context:` block.
COMMAND_LABELS = [
    "Checks before a commit:",
    "Tests:",
    "Test files:",
    "Slice check:",
    "Test check:",
]
GATE_LABELS = ["Plan gate:", "Result gate:"]


class TestOpenSpecConfigExampleHoldsNoCommandOrGate(unittest.TestCase):
    """Slice S3, Done when: the example OpenSpec config holds no command line and no gate
    line, in its blocks or in its comments."""

    def setUp(self):
        self.text = EXAMPLE.read_text(encoding="utf-8")

    def hits(self, labels):
        return ["%d: %s" % (number, line.strip())
                for number, line in enumerate(self.text.splitlines(), 1)
                if any(label in line for label in labels)]

    def test_no_command_line(self):
        self.assertEqual(self.hits(COMMAND_LABELS), [],
                         "examples/openspec-config.yaml still names a command line")

    def test_no_gate_line(self):
        self.assertEqual(self.hits(GATE_LABELS), [],
                         "examples/openspec-config.yaml still names a gate line")

    def test_the_owner_gate_line_of_the_context_block_stays(self):
        # Guard: the design keeps the line on the owner gates in the `context:` block.
        self.assertIn("Owner gates: apply them with the `idea-to-code:owner-gate` skill.",
                      self.text)


# Slice S8 of idea-stages-and-ledger: the rule of the Slices section names five fields, with
# `May affect` after `Seam` (idea-phase, requirement The example config names the five fields of a
# slice). The rule is the item of `rules.design` that names the `## Slices` section. Slice S2 of
# wider-research-rule adds `Evidence:` as the sixth and last field (evidence-for-writers,
# scenario The example config).
CONFIG = REPO_ROOT / "openspec" / "config.yaml"
SIX_FIELDS = ["Delivers:", "Seam:", "May affect:", "Depends on:", "Done when:", "Evidence:"]


def design_rules(path):
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    design = (data.get("rules") or {}).get("design") or []
    return [rule for rule in design if isinstance(rule, str)]


def slices_rules(path):
    # The rule of the Slices section is the one that gives the heading of a slice block.
    # (Slice S7 of idea-seams-and-program-design: the rule of the four sections names
    # `## Slices` too, as the section they stand before.)
    return [rule for rule in design_rules(path) if "## Slices" in rule and "### S<n>" in rule]


class TheSlicesRuleNamesSixFields:
    """Scenarios: The example config names the field (idea-phase) and The example config
    (evidence-for-writers). The same rule holds for openspec/config.yaml."""

    PATH = None

    def rule(self):
        rules = slices_rules(self.PATH)
        self.assertEqual(len(rules), 1, "%s holds no single rule for the Slices section"
                         % self.PATH.relative_to(REPO_ROOT))
        return rules[0]

    def test_the_rule_names_the_six_fields_in_order(self):
        rule = self.rule()
        places = [rule.find("`%s`" % field) for field in SIX_FIELDS]
        self.assertNotIn(-1, places, "the Slices rule of %s does not name each of %s"
                         % (self.PATH.relative_to(REPO_ROOT), SIX_FIELDS))
        self.assertEqual(places, sorted(places), "the Slices rule of %s does not name the six "
                         "fields in the order %s" % (self.PATH.relative_to(REPO_ROOT), SIX_FIELDS))

    def test_the_rule_says_six_fields(self):
        rule = self.rule()
        self.assertRegex(rule, r"\bsix fields\b", "the Slices rule of %s does not say six fields"
                         % self.PATH.relative_to(REPO_ROOT))
        self.assertNotRegex(rule, r"\b(?:four|five) fields\b",
                            "the Slices rule of %s still names four or five fields"
                            % self.PATH.relative_to(REPO_ROOT))

    def evidence_field(self):
        """The words of the rule from `Evidence:` to its end."""
        rule = self.rule()
        start = rule.find("`Evidence:`")
        self.assertGreaterEqual(start, 0, "the Slices rule of %s names no `Evidence:`"
                                % self.PATH.relative_to(REPO_ROOT))
        return rule[start:]

    def test_evidence_is_the_last_field(self):
        field = self.evidence_field()
        for other in SIX_FIELDS[:-1]:
            self.assertNotIn("`%s`" % other, field, "the Slices rule of %s names `%s` after "
                             "`Evidence:`" % (self.PATH.relative_to(REPO_ROOT), other))

    def test_the_evidence_field_says_what_it_holds(self):
        # Requirement A slice names the evidence it rests on: a path inside the change folder
        # with what the file settles, the words `outside tool` for a file on an outside tool,
        # or the one word `none`.
        field = self.evidence_field()
        for words, pattern in (("the change folder", r"\bchange folder\b"),
                               ("outside tool", r"\boutside tool\b"),
                               ("none", r"`none`")):
            with self.subTest(words=words):
                self.assertRegex(field, pattern, "the `Evidence:` field of the Slices rule of %s "
                                 "does not name %s" % (self.PATH.relative_to(REPO_ROOT), words))


class TheExampleConfigNamesTheField(TheSlicesRuleNamesSixFields, unittest.TestCase):
    PATH = EXAMPLE


class TheConfigOfThisRepoNamesTheField(TheSlicesRuleNamesSixFields, unittest.TestCase):
    PATH = CONFIG


# Slice S7 of idea-seams-and-program-design: the idea-phase scenario The example config names the
# sections (requirement The example config names the four sections of the design). One rule of
# `rules.design` names the sections Seam map, Interface sheet, Libraries and Docs, in that order;
# and the rule of the Slices section says that the `Seam:` field names the rows of the seam map
# that the tests of the slice go through. The same holds for openspec/config.yaml.
FOUR_SECTIONS = ["Seam map", "Interface sheet", "Libraries", "Docs"]


def in_order(text, names):
    pos = -1
    for name in names:
        pos = text.find(name, pos + 1)
        if pos < 0:
            return False
    return True


class TheDesignRuleNamesTheFourSections:
    """Scenario: The example config names the sections. The same rule holds for
    openspec/config.yaml."""

    PATH = None

    def name(self):
        return self.PATH.relative_to(REPO_ROOT)

    def test_one_design_rule_names_the_four_sections_in_order(self):
        rules = [r for r in design_rules(self.PATH) if in_order(r, FOUR_SECTIONS)]
        self.assertEqual(len(rules), 1, "%s holds no single design rule that names %s in order"
                         % (self.name(), FOUR_SECTIONS))

    def test_the_seam_field_names_the_rows_of_the_seam_map(self):
        rules = slices_rules(self.PATH)
        self.assertEqual(len(rules), 1, "%s holds no single rule for the Slices section"
                         % self.name())
        rule = rules[0]
        start = rule.find("`Seam:`")
        self.assertGreaterEqual(start, 0, "the Slices rule of %s names no `Seam:`" % self.name())
        end = rule.find("`May affect:`", start)
        field = rule[start:end if end > start else None]
        self.assertRegex(field, r"\brows?\b", "the `Seam:` field of %s names no row: %s"
                         % (self.name(), field))
        self.assertRegex(field, r"\bseam map\b", "the `Seam:` field of %s names no seam map: %s"
                         % (self.name(), field))


class TheExampleConfigNamesTheSections(TheDesignRuleNamesTheFourSections, unittest.TestCase):
    PATH = EXAMPLE


class TheConfigOfThisRepoNamesTheSections(TheDesignRuleNamesTheFourSections, unittest.TestCase):
    PATH = CONFIG


# Slice S2 of wider-research-rule, requirement A change with no Slices section holds the line in
# its tasks: one rule of `rules.tasks` says that a change with no Slices section puts the
# `Evidence:` line of a slice directly under the heading of its tasks section.


def tasks_rules(path):
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    tasks = (data.get("rules") or {}).get("tasks") or []
    return [rule for rule in tasks if isinstance(rule, str)]


class TheTasksRuleNamesTheEvidenceLine:
    """Requirement The config rules name the field: the tasks rule. The same rule holds for
    openspec/config.yaml."""

    PATH = None

    def test_a_tasks_rule_names_the_evidence_line_of_a_change_with_no_slices_section(self):
        rules = [r for r in tasks_rules(self.PATH)
                 if "`Evidence:`" in r and re.search(r"\bno (?:`## )?Slices`? section\b", r)
                 and re.search(r"\bdirectly under\b", r)]
        self.assertEqual(len(rules), 1, "%s holds no single tasks rule that puts the "
                         "`Evidence:` line directly under the heading of a section in a change "
                         "with no Slices section" % self.PATH.relative_to(REPO_ROOT))


class TheExampleConfigNamesTheEvidenceLine(TheTasksRuleNamesTheEvidenceLine, unittest.TestCase):
    PATH = EXAMPLE


class TheConfigOfThisRepoNamesTheEvidenceLine(TheTasksRuleNamesTheEvidenceLine,
                                              unittest.TestCase):
    PATH = CONFIG


if __name__ == "__main__":
    unittest.main()
