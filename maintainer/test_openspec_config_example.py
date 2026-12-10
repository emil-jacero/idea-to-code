"""Tests for examples/openspec-config.yaml after the commands and the gates moved to i2c.yaml.

The expected values come from the change project-config-and-setup: its spec of the project
config (the `commands` block and the `gates` block hold the commands and the gates, and no
skill reads them from the `context:` block) and slice S3, Done when: the example OpenSpec
config holds no command line and no gate line.

Slice S8 of idea-stages-and-ledger adds the idea-phase scenario The example config names the
field: the rule for the Slices section in examples/openspec-config.yaml, and in
openspec/config.yaml, names the five fields Delivers, Seam, May affect, Depends on and Done when,
each as a code span with its colon, in that order.
"""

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
# slice). The rule is the item of `rules.design` that names the `## Slices` section.
CONFIG = REPO_ROOT / "openspec" / "config.yaml"
FIVE_FIELDS = ["Delivers:", "Seam:", "May affect:", "Depends on:", "Done when:"]


def slices_rules(path):
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    design = (data.get("rules") or {}).get("design") or []
    return [rule for rule in design if isinstance(rule, str) and "## Slices" in rule]


class TheSlicesRuleNamesFiveFields:
    """Scenario: The example config names the field. The same rule holds for openspec/config.yaml."""

    PATH = None

    def rule(self):
        rules = slices_rules(self.PATH)
        self.assertEqual(len(rules), 1, "%s holds no single rule for the Slices section"
                         % self.PATH.relative_to(REPO_ROOT))
        return rules[0]

    def test_the_rule_names_the_five_fields_in_order(self):
        rule = self.rule()
        places = [rule.find("`%s`" % field) for field in FIVE_FIELDS]
        self.assertNotIn(-1, places, "the Slices rule of %s does not name each of %s"
                         % (self.PATH.relative_to(REPO_ROOT), FIVE_FIELDS))
        self.assertEqual(places, sorted(places), "the Slices rule of %s does not name the five "
                         "fields in the order %s" % (self.PATH.relative_to(REPO_ROOT), FIVE_FIELDS))

    def test_the_rule_no_longer_says_four_fields(self):
        self.assertNotRegex(self.rule(), r"\bfour fields\b",
                            "the Slices rule of %s still names four fields"
                            % self.PATH.relative_to(REPO_ROOT))


class TheExampleConfigNamesTheField(TheSlicesRuleNamesFiveFields, unittest.TestCase):
    PATH = EXAMPLE


class TheConfigOfThisRepoNamesTheField(TheSlicesRuleNamesFiveFields, unittest.TestCase):
    PATH = CONFIG


if __name__ == "__main__":
    unittest.main()
