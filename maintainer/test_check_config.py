"""Tests for skills/setup/check_config.py, run as a command on fixture repos.

Each fixture under maintainer/fixtures/check_config/ is the root of a repo that
holds one i2c.yaml. The expected values come from the change
project-config-and-setup: its spec of the project config and its design.

The tests of a linked worktree build their repos with git in a temporary folder: a
primary checkout, a linked worktree of it in another folder (`git worktree add`), and
the i2c.yaml of the workspace in the folder that holds the primary checkout.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_CONFIG = REPO_ROOT / "skills" / "setup" / "check_config.py"
FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "check_config"


def run_check(root, env=None):
    """Run the check script on a repo root; return the exit code and all output."""
    result = subprocess.run(
        [sys.executable, str(CHECK_CONFIG), "--root", str(root)],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        env=env,
    )
    return result.returncode, result.stdout + result.stderr


def git_env():
    """The environment of a git call on a scratch repo.

    No `GIT_*` variable of the caller reaches it (a hook sets `GIT_DIR`), and no config
    file of the user or of the machine (a signing rule would stop the commit).
    """
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update({
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "test",
        "GIT_AUTHOR_EMAIL": "test@localhost",
        "GIT_COMMITTER_NAME": "test",
        "GIT_COMMITTER_EMAIL": "test@localhost",
    })
    return env


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, env=git_env(), check=True,
                   capture_output=True, text=True)


# The name of the folder that holds the primary checkout. A finding on the file of the
# workspace names this folder in its path.
WORKSPACE_FOLDER = "the-workspace"
WORKSPACE_FILE = str(Path(WORKSPACE_FOLDER) / "i2c.yaml")

# The i2c.yaml of the folder that holds the primary checkout. Each holds a `workspace`
# block only, the one block that is read there.
# Scenario Another key in the block: a `workspace` block holds a `gates` key.
WORKSPACE_WITH_GATES = "workspace:\n  review_tool: plannotator\n  gates:\n    plan: off\n"
# The review tool is `plannotator` or `none`: this value is neither.
WORKSPACE_WITH_MISSPELT_TOOL = "workspace:\n  review_tool: planotator\n"
# Scenario The workspace wins: a block that is well formed.
WORKSPACE_WELL_FORMED = "workspace:\n  review_tool: none\n"


def make_checkouts(tmp, workspace_text):
    """Build a primary checkout and a linked worktree of it; return their two roots.

    <tmp>/the-workspace/i2c.yaml    the file of the workspace, when `workspace_text` is given
    <tmp>/the-workspace/repo/       the primary checkout, with the i2c.yaml of fixture `valid`
    <tmp>/elsewhere/repo-linked/    a linked worktree of it: its folder above holds no i2c.yaml
    """
    workspace = Path(tmp) / WORKSPACE_FOLDER
    primary = workspace / "repo"
    primary.mkdir(parents=True)
    if workspace_text is not None:
        (workspace / "i2c.yaml").write_text(workspace_text, encoding="utf-8")
    shutil.copy(FIXTURES / "valid" / "i2c.yaml", primary / "i2c.yaml")
    git(primary, "init", "-q")
    git(primary, "add", "i2c.yaml")
    git(primary, "commit", "-q", "-m", "add the config file")
    linked = Path(tmp) / "elsewhere" / "repo-linked"
    linked.parent.mkdir()
    git(primary, "worktree", "add", "-q", "--detach", str(linked))
    return primary, linked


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


class TestWorkspaceBlockAndLinkedWorktree(CheckConfigTestCase):
    """Requirement A workspace may override the review tool: the owner gate reads the
    `workspace` block of the i2c.yaml in the folder that holds the main (primary) checkout
    of the repo, and the check script fails on any other key in that block. A step command
    that runs in a linked worktree calls the script with the root of that worktree."""

    def assert_fails_on_the_workspace_file(self, root, key):
        """Exit 1, and one line names the key together with the file of the workspace."""
        code, output = run_check(root, env=git_env())
        self.assertEqual(code, 1, output)
        lines = [line for line in output.splitlines()
                 if key in line and WORKSPACE_FILE in line]
        self.assertTrue(lines, "no line names %s with %s:\n%s" % (key, WORKSPACE_FILE, output))
        return lines

    def test_another_key_in_the_block_fails_from_a_linked_worktree(self):
        # Scenario: Another key in the block. The root is a linked worktree in another
        # folder than the primary checkout.
        with tempfile.TemporaryDirectory() as tmp:
            _, linked = make_checkouts(tmp, WORKSPACE_WITH_GATES)
            self.assert_fails_on_the_workspace_file(linked, "workspace.gates")

    def test_a_misspelt_review_tool_fails_from_a_linked_worktree(self):
        # Scenario: A wrong kind of value, in the block that the owner gate reads: the
        # script names the key and the values that it accepts.
        with tempfile.TemporaryDirectory() as tmp:
            _, linked = make_checkouts(tmp, WORKSPACE_WITH_MISSPELT_TOOL)
            lines = self.assert_fails_on_the_workspace_file(linked, "workspace.review_tool")
        self.assertTrue(
            any(re.search(r"\bplannotator\b", line) and re.search(r"\bnone\b", line)
                for line in lines),
            lines,
        )

    def test_guard_the_block_is_checked_from_the_primary_checkout(self):
        # Guard: from the primary checkout, the script reads the same file as today.
        cases = [(WORKSPACE_WITH_GATES, "workspace.gates"),
                 (WORKSPACE_WITH_MISSPELT_TOOL, "workspace.review_tool")]
        for text, key in cases:
            with self.subTest(key=key), tempfile.TemporaryDirectory() as tmp:
                primary, _ = make_checkouts(tmp, text)
                self.assert_fails_on_the_workspace_file(primary, key)

    def test_guard_a_well_formed_block_passes_from_both_checkouts(self):
        # Guard, scenario The workspace wins: the file of the workspace holds its block
        # and no other key, and the script reads no other key of that file.
        with tempfile.TemporaryDirectory() as tmp:
            for name, root in zip(("primary", "linked"),
                                  make_checkouts(tmp, WORKSPACE_WELL_FORMED)):
                with self.subTest(root=name):
                    code, output = run_check(root, env=git_env())
                    self.assertEqual(code, 0, output)

    def test_guard_a_lone_clone_passes_from_both_checkouts(self):
        # Guard, scenario A lone clone: the folder above the repo holds no i2c.yaml.
        with tempfile.TemporaryDirectory() as tmp:
            for name, root in zip(("primary", "linked"), make_checkouts(tmp, None)):
                with self.subTest(root=name):
                    code, output = run_check(root, env=git_env())
                    self.assertEqual(code, 0, output)


if __name__ == "__main__":
    unittest.main()
