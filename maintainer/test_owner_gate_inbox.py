"""Tests for slice S4 of run-ladder: the owner gates as guided reviews in the Inbox.

The seam is the text of skills/owner-gate/SKILL.md and of every file under skills/, plus the
tree check on the repo and on a scratch copy of it. No test runs a session or `plannotator`.
The live check by hand belongs to verify.

The contract (the writer of the skill follows it):

- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item or a table row is a sentence of its own). A test
  looks for one sentence that holds every key pattern of its rule, case ignored. Removing that
  sentence turns the test red.
- The owner gate skill says "guided review" for the review of each gate, "verdict" for the
  owner's answer, "the session" for the agent that writes the plan guide and "fresh sub-agent"
  for the writer of the result guide.
- The verdict words are `Approve`, `Approve with line comments` and `Send feedback`.
- No file under skills/ holds the word `annotate` or the text `gate: true`. No file holds
  `review_tool`, except the migration program (skills/setup/migrate_config.py) and the
  migration guide (skills/setup/MIGRATE.md), which name the old keys that they move
  (config-form, project-config: "The kit names only keys of the current form").
- The tree check holds a phrase of the guided reviews for the owner gate: a scratch copy of the
  tree whose owner gate skill has every "guided review" reworded fails the tree check and the
  failure names skills/owner-gate/SKILL.md.
- config-form S7: the owner gate names the switch `global.plannotator`, and points at the rule
  of `CONFIG.md` of the setup skill that the workspace file wins.
"""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from maintainer.test_inbox_skill import has_sentence, read, sentences

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
GATE = SKILLS / "owner-gate" / "SKILL.md"
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"
# The migration program and the migration guide name the old keys that they move
# (config-form, project-config: "The kit names only keys of the current form").
MIGRATION = {"skills/setup/migrate_config.py", "skills/setup/MIGRATE.md"}


def skill_files():
    return sorted(p for p in SKILLS.rglob("*") if p.is_file() and "__pycache__" not in p.parts)


def run_tree_check(tree):
    return subprocess.run(
        [sys.executable, "-I", "-B", str(CHECK_TREE), "--tree", str(tree)],
        cwd=REPO_ROOT, capture_output=True, text=True, check=False,
    )


class GateRuleCase(unittest.TestCase):
    def setUp(self):
        self.text = read(GATE)

    def assertRule(self, *patterns):
        self.assertTrue(
            has_sentence(self.text, *patterns),
            f"no sentence of skills/owner-gate/SKILL.md holds all of {patterns}",
        )


class TestPlanGateInInbox(GateRuleCase):
    # Scenario: The plan gate in the Inbox
    def test_plan_gate_is_a_guided_review_of_the_diff_that_adds_the_change_folder(self):
        self.assertRule(r"plan gate", r"guided review", r"verdict", r"git diff", r"change folder")

    def test_the_session_writes_the_guide_of_the_plan_gate(self):
        self.assertRule(r"plan gate", r"\bsession\b", r"\bwrit(es|ten)\b", r"guide")

    def test_the_run_card_stands_in_in_review_with_a_you_line_naming_the_gate(self):
        self.assertRule(r"card", r"In review", r"\"?You:\"?", r"\bgate\b")

    def test_the_switch_of_plannotator_is_read_as_the_inbox_skill_says(self):
        self.assertRule(r"switch", r"Plannotator", r"idea-to-code:inbox")


class TestResultGateInInbox(GateRuleCase):
    # Scenario: The result gate in the Inbox
    def test_result_gate_is_a_guided_review_of_the_diff_of_the_branch_from_base(self):
        self.assertRule(r"result gate", r"guided review", r"diff", r"working branch", r"\bBase\b")

    def test_a_fresh_sub_agent_writes_and_sends_the_guide_of_the_result_gate(self):
        self.assertRule(r"fresh sub-agent", r"\bwrit(es|ten)\b", r"\bsends?\b", r"guide")

    def test_with_no_inbox_tool_the_sub_agent_hands_guide_and_patch_to_the_session(self):
        # The party with no Inbox tool is the sub-agent (task 4.2, design Risks), not the session.
        self.assertRule(
            r"sub-agent\b[^.]*?\b(has no|lacks|without|with no)\s+(an |the |its )?Inbox tool",
            r"\bhands?\b|\bgives?\b|\bpass(es)?\b",
            r"guide", r"patch", r"\bsession\b", r"\bsends?\b",
        )

    def test_the_hand_over_of_the_guide_is_not_tied_to_a_session_with_no_inbox_tool(self):
        # A session with no Inbox tool shows the summary in the chat (requirement "Plannotator on
        # and no Inbox in the session"); it receives no guide and no patch to send.
        bad = [s for s in sentences(self.text)
               if re.search(r"session (has|holds|lacks) (no|the)? ?Inbox tool", s, re.I)
               and re.search(r"sub-agent", s, re.I) and re.search(r"patch", s, re.I)]
        self.assertEqual(bad, [], "a sentence hands the guide and patch over because the session lacks the Inbox tool")

    def test_the_session_applies_the_verdict_of_the_result_gate(self):
        self.assertRule(r"\bsession\b", r"applies", r"verdict")


class TestVerdictMap(GateRuleCase):
    # Scenarios: The owner approves with line comments, The owner sends feedback
    def test_approve_maps_to_approve(self):
        self.assertRule(r"\bApprove\b(?! with)", r"`approve`(?!-)")

    def test_approve_with_line_comments_maps_to_approve_with_changes(self):
        self.assertRule(r"Approve with line comments", r"`approve-with-changes`")

    def test_approve_with_line_comments_makes_a_change_for_each_comment(self):
        self.assertRule(r"Approve with line comments", r"each (line )?comment|each change")

    def test_send_feedback_means_change_and_show_again(self):
        self.assertRule(r"Send feedback", r"change", r"show again|new guided review")

    def test_send_feedback_sends_a_new_guided_review(self):
        self.assertRule(r"feedback", r"new guided review")

    def test_the_old_answer_name_is_gone(self):
        self.assertNotRegex(self.text, r"Approve with changes\b")


class TestChatForm(GateRuleCase):
    # Scenario: The gate in the chat
    def test_with_plannotator_off_the_summary_and_the_one_question_go_to_the_chat(self):
        self.assertRule(r"\boff\b", r"summary", r"one question", r"\bchat\b")

    def test_with_no_inbox_in_the_session_the_summary_and_question_go_to_the_chat(self):
        self.assertRule(r"no Inbox", r"summary", r"one question", r"\bchat\b")

    def test_the_gate_names_the_switch_global_plannotator(self):
        # Scenario: The gate in the chat, in a repo with `global.plannotator: off` (config-form S7)
        self.assertRule(r"`global\.plannotator`")

    def test_the_workspace_file_wins_as_config_md_says(self):
        # project-config: The workspace wins (config-form S7)
        self.assertRule(r"CONFIG\.md", r"workspace file", r"\bwins?\b")


class TestNoSkillOpensTheOldReview(unittest.TestCase):
    # Scenario: No skill opens the old Review, and the Done when line on the three words
    def hits(self, pattern, allowed=()):
        found = []
        for path in skill_files():
            rel = path.relative_to(REPO_ROOT).as_posix()
            if rel in allowed:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            if re.search(pattern, text):
                found.append(rel)
        return found

    def test_no_file_under_skills_holds_the_action_annotate(self):
        self.assertEqual(self.hits(r"\bannotate\b"), [])

    def test_no_file_under_skills_holds_gate_true(self):
        self.assertEqual(self.hits(r"gate:\s*true"), [])

    def test_no_file_under_skills_holds_review_tool_but_the_migration(self):
        self.assertEqual(self.hits(r"review_tool", allowed=MIGRATION), [])

    def test_the_owner_gate_names_no_review_tool_of_the_project(self):
        self.assertNotRegex(read(GATE), r"(?i)review tool")


class TestTreeCheck(unittest.TestCase):
    # Done when: the tree check passes, and holds the phrases of the guided reviews.
    def test_guard_the_tree_check_passes_on_the_repo(self):
        res = run_tree_check(REPO_ROOT)
        self.assertEqual(res.returncode, 0, res.stdout)

    def test_a_gate_with_no_guided_review_phrase_fails_the_tree_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / "tree"
            shutil.copytree(REPO_ROOT, tree,
                            ignore=shutil.ignore_patterns(".git", "__pycache__", ".i2c"))
            path = tree / "skills" / "owner-gate" / "SKILL.md"
            text = path.read_text(encoding="utf-8")
            text = re.sub(r"guided review", "reviewed page", text, flags=re.I)
            path.write_text(text, encoding="utf-8")
            res = run_tree_check(tree)
        self.assertEqual(res.returncode, 1, res.stdout)
        hits = [line for line in res.stdout.splitlines()
                if line.startswith("FAIL") and "skills/owner-gate/SKILL.md" in line]
        self.assertTrue(hits, res.stdout)


if __name__ == "__main__":
    unittest.main()
