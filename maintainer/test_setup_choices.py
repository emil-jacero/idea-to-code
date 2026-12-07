"""Text tests of skills/setup/SKILL.md for slice S2 of the change run-ladder.

The expected values come from the specs of the change (project-config: Setup mends a file
from before the change; setup-command: The owner takes the default, A repo from before the
block, An old file is mended, An old key in the workspace file, Setup runs a second time,
Text after the command) and from the map of the old keys in design.md.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SETUP_SKILL = REPO_ROOT / "skills" / "setup" / "SKILL.md"


def between(text, start, end):
    return text.split(start)[1].split(end)[0]


class SetupSkillCase(unittest.TestCase):
    def setUp(self):
        self.text = SETUP_SKILL.read_text(encoding="utf-8")
        self.choices = between(self.text, "5. **The choices.**", "6. **The writes.**")
        self.passages = [p for p in re.split(r"\n\s*\n", self.text)]

    def lines_with(self, *tokens):
        return [l for l in self.text.splitlines() if all(t in l for t in tokens)]

    def passage_with(self, *tokens):
        return [p for p in self.passages if all(t in p for t in tokens)]


class TestTheChoices(SetupSkillCase):
    def test_setup_asks_parts_plannotator(self):
        # Done when: the question on parts.plannotator.
        self.assertIn("parts.plannotator", self.choices)

    def test_setup_asks_no_question_on_the_old_review_tool_switch(self):
        self.assertNotIn("parts.review_tool", self.choices)
        self.assertNotIn("parts.chief_of_staff", self.choices)

    def test_setup_asks_agents_autonomy_with_the_three_values(self):
        # Scenario: The owner takes the default.
        line = next((l for l in self.choices.splitlines() if "agents.autonomy" in l), "")
        self.assertTrue(line, "no question on agents.autonomy in step 5")
        for value in ("step", "run", "chief"):
            self.assertRegex(line, r"`%s`" % value)

    def test_step_is_the_recommended_autonomy(self):
        item = next((p for p in re.split(r"\n(?=   - )", self.choices) if "agents.autonomy" in p), "")
        self.assertRegex(item, r"(?is)recommend\w*[^.]{0,40}`step`|`step`[^.]{0,40}recommend")

    def test_the_autonomy_note_says_chief_needs_claude_code_and_plannotator(self):
        item = next((p for p in re.split(r"\n(?=   - )", self.choices) if "agents.autonomy" in p), "")
        self.assertRegex(item, r"`chief`[^.]*(Claude Code[^.]*Plannotator|Plannotator[^.]*Claude Code)")

    def test_setup_asks_no_model(self):
        # Scenario: The owner takes the default: no agents.models is written.
        self.assertRegex(self.text, r"(?i)\b(asks?|ask) no model|no question (on|about) (a|the) model|does not ask (for |about )?a model")


class TestMendTheOldKeys(SetupSkillCase):
    """The map of the old keys, one line each (design.md, Setup mends the old keys)."""

    def assert_map_line(self, old, new):
        lines = [l for l in self.lines_with(old, new) if l.index(old) < l.index(new)]
        self.assertTrue(lines, "no line maps %s to %s" % (old, new))

    def test_review_tool_plannotator_becomes_on(self):
        self.assert_map_line("parts.review_tool: plannotator", "parts.plannotator: on")

    def test_review_tool_none_becomes_off(self):
        self.assert_map_line("parts.review_tool: none", "parts.plannotator: off")

    def test_chief_of_staff_on_becomes_chief_autonomy(self):
        self.assert_map_line("parts.chief_of_staff: on", "agents.autonomy: chief")

    def test_chief_of_staff_off_is_removed(self):
        lines = [l for l in self.lines_with("parts.chief_of_staff: off") if re.search(r"(?i)remov", l)]
        self.assertTrue(lines, "no line says that parts.chief_of_staff: off is removed")

    def test_workspace_review_tool_becomes_workspace_plannotator(self):
        self.assert_map_line("workspace.review_tool", "workspace.plannotator")

    def test_a_mapped_key_gets_no_question_and_the_old_key_is_removed(self):
        # Scenario: Setup mends a file from before the change.
        passages = self.passage_with("parts.review_tool", "parts.plannotator")
        text = " ".join(passages)
        self.assertRegex(text, r"(?i)no question|asks? no question|without (a|any) question")
        self.assertRegex(text, r"(?i)remov")

    def test_the_check_script_runs_after_the_mend(self):
        # Scenario: Setup mends a file from before the change: the check passes after the write.
        passages = self.passage_with("parts.review_tool", "parts.plannotator")
        self.assertRegex(" ".join(passages), r"check_config\.py|check script")

    def test_the_end_lists_each_change_of_the_mend(self):
        # Scenario: An old file is mended: the last answer lists both changes.
        end = self.text.split("## The end")[1]
        self.assertRegex(end, r"(?i)each (key|change)[^.]*(mend|chang|map)|(mend|map)[^.]*each (key|change)|list[^.]*each change")
        self.assertRegex(end, r"(?i)\b(mend|mended|old key|old keys)\b")


class TestTheWorkspaceFile(SetupSkillCase):
    def test_setup_shows_the_new_line_and_asks_for_a_yes_before_it_writes_the_workspace_file(self):
        # Scenario: An old key in the workspace file.
        passages = self.passage_with("workspace.review_tool", "workspace.plannotator")
        self.assertTrue(passages, "no passage on workspace.review_tool and workspace.plannotator")
        text = " ".join(passages)
        self.assertRegex(text, r"(?i)\bshow")
        self.assertRegex(text, r"(?i)\byes\b[^.]*before|before[^.]*\byes\b")
        self.assertRegex(text, r"(?i)workspace file|folder that holds the main checkout")


class TestARepoFromBeforeTheBlock(SetupSkillCase):
    def test_a_file_with_no_agents_block_is_well_formed(self):
        # Scenario: A repo from before the block.
        passages = self.passage_with("agents")
        text = " ".join(p for p in passages if re.search(r"(?i)no `?agents`? block|holds no `agents`|without (an? )?`?agents`? block", p))
        self.assertTrue(text, "no passage on a file with no agents block")
        self.assertRegex(text, r"(?i)well formed")


class TestASecondRun(SetupSkillCase):
    def test_guard_setup_shows_the_values_and_changes_no_key_not_named(self):
        # Guard (Scenario: Setup runs a second time): holds in the text before the change.
        section = between(self.text, "## A repo that is set up", "## The end")
        self.assertRegex(section, r"(?i)show the values")
        self.assertRegex(section, r"(?i)which choice to change")
        self.assertRegex(section, r"(?i)change no key that the owner did not name")


class TestTextAfterTheCommand(SetupSkillCase):
    def test_the_input_names_plannotator_as_a_choice(self):
        # Scenario: Text after the command.
        para = next(p for p in self.passages if p.startswith("The input may name a choice"))
        self.assertIn("`plannotator`", para)
        self.assertNotIn("review tool", para)
