"""Tests for skills/setup/check_config.py, run as a command on fixture repos.

Each fixture under maintainer/fixtures/check_config/ is the root of a repo that
holds one i2c.yaml. The expected values come from the change
project-config-and-setup: its spec of the project config and its design.
"""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_CONFIG = REPO_ROOT / "skills" / "setup" / "check_config.py"
FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "check_config"


def run_check(root):
    """Run the check script on a repo root; return the exit code and all output."""
    result = subprocess.run(
        [sys.executable, str(CHECK_CONFIG), "--root", str(root)],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
    )
    return result.returncode, result.stdout + result.stderr


class CheckConfigTestCase(unittest.TestCase):
    def assert_passes(self, fixture):
        code, output = run_check(FIXTURES / fixture)
        self.assertEqual(code, 0, output)
        return output

    def assert_fails_naming(self, root, key):
        code, output = run_check(root)
        self.assertEqual(code, 1, output)
        self.assertIn(key, output)
        self.assertIn("i2c.yaml", output)
        return output


class TestWellFormedFile(CheckConfigTestCase):
    def test_parts_and_gates_alone_pass(self):
        self.assert_passes("valid")

    def test_example_file_passes(self):
        # Task 1.3 and the Done when line of slice S1.
        self.assertTrue((REPO_ROOT / "examples" / "i2c.yaml").is_file(),
                        "examples/i2c.yaml is missing")
        code, output = run_check(REPO_ROOT / "examples")
        self.assertEqual(code, 0, output)


class TestNoFile(CheckConfigTestCase):
    def test_root_without_file_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            code, output = run_check(root)
        self.assertEqual(code, 2, output)


class TestTopLevelBlocks(CheckConfigTestCase):
    def test_a_sixth_block_fails_and_is_named(self):
        # Scenario: A sixth block.
        self.assert_fails_naming(FIXTURES / "sixth_block", "extras")


class TestRulesBlock(CheckConfigTestCase):
    def test_rules_text_is_refused(self):
        # Scenario: Text rules stay in the repo guide (the check).
        self.assert_fails_naming(FIXTURES / "rules_text", "rules.text")

    def test_an_added_rule_passes(self):
        # Scenario: An added rule (the check).
        self.assert_passes("added_rule")

    def test_a_section_of_the_projects_own_passes(self):
        # Scenario: A section of the project's own (the check).
        self.assert_passes("own_section")

    def test_a_key_with_a_typing_error_fails_and_is_named(self):
        # Scenario: A key with a typing error.
        self.assert_fails_naming(FIXTURES / "key_typo", "rules.pull_request.wordcap")

    def test_word_cap_that_is_no_number_fails(self):
        # Scenario: A wrong kind of value (design: word_cap is a number).
        self.assert_fails_naming(FIXTURES / "wrong_kind_word_cap",
                                 "rules.pull_request.word_cap")


class TestSwitches(CheckConfigTestCase):
    def test_a_missing_switch_fails_and_is_named(self):
        # Scenario: A switch is missing.
        self.assert_fails_naming(FIXTURES / "switch_missing", "parts.side_steps")

    def test_a_key_of_a_part_that_is_off_is_reported_and_passes(self):
        # Scenario: A switch disagrees with a value (the report).
        output = self.assert_passes("switch_disagrees")
        self.assertIn("commands.slice_check", output)

    def test_a_key_of_a_part_that_is_on_is_not_reported(self):
        # Scenario: A switch disagrees with a value: the report is for an off part only.
        output = self.assert_passes("switch_on_with_value")
        self.assertNotIn("commands.slice_check", output)


class TestGates(CheckConfigTestCase):
    def test_a_wrong_kind_of_value_names_the_key_and_the_values(self):
        # Scenario: A wrong kind of value.
        # Design: one line per finding, with the file, the key and what it accepts.
        output = self.assert_fails_naming(FIXTURES / "wrong_kind_gate", "gates.plan")
        lines = [line for line in output.splitlines() if "gates.plan" in line]
        self.assertTrue(
            any(re.search(r"\bon\b", line) and re.search(r"\boff\b", line)
                for line in lines),
            output,
        )

    def test_yaml_true_and_false_pass_for_a_gate(self):
        # Design: the script also accepts the YAML values true and false for on and off.
        self.assert_passes("gate_true_false")


class TestWorkspaceBlock(CheckConfigTestCase):
    def test_another_key_in_the_block_fails_and_is_named(self):
        # Scenario: Another key in the block (the block in the repo's own file).
        self.assert_fails_naming(FIXTURES / "workspace_other_key", "workspace.gates")

    def test_another_key_in_the_block_one_folder_above_fails(self):
        # Scenario: Another key in the block (the file in the folder above the root).
        self.assert_fails_naming(FIXTURES / "workspace_above_other_key" / "repo",
                                 "workspace.gates")


if __name__ == "__main__":
    unittest.main()
