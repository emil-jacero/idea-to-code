"""Tests for examples/openspec-config.yaml after the commands and the gates moved to i2c.yaml.

The expected values come from the change project-config-and-setup: its spec of the project
config (the `commands` block and the `gates` block hold the commands and the gates, and no
skill reads them from the `context:` block) and slice S3, Done when: the example OpenSpec
config holds no command line and no gate line.
"""

import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
