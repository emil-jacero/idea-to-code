"""Tests for slice S3 of run-ladder: the inbox skill and the lines that point at it.

The seam is the text of skills/inbox/SKILL.md and of the skills that point at it. No test runs a
session or `plannotator`. The live check by hand belongs to verify.

The contract (the writer of the skill follows it):

- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item or a table row is a sentence of its own). A test
  looks for one sentence that holds every key pattern of its rule, case ignored. Removing that
  sentence turns the test red. A missing skill file reads as empty text, so each test fails on
  its assertion.
- skills/inbox/SKILL.md has `name: inbox` in its front matter.
- Each key pattern below comes from the spec words of its scenario (plannotator-inbox and
  project-config delta specs of the change).
- Each of skills/grilling, owner-gate, worker, idea, build and verify (SKILL.md) holds
  one sentence that names `idea-to-code:inbox`; skills/grilling/RUN.md holds one in its section
  on the rename of the run folder (the `## ` heading that holds `rename`).
- The count phrase: `sixteen method skills, three step commands and the setup command`
  (merge-explore-propose S2: the step commands are idea, build and verify;
  idea-seams-and-program-design S4 adds the method skill library-check; tracking-item S2 adds
  the method skill tracking).
- merge-explore-propose S3: the inbox skill names neither explore nor propose. The Idea phase
  starts the thread and the card, and the write stage renames them. The hand-over names what
  follows. A run at `run` ends when the draft pull request is marked ready for review, and the
  card of the run names the pull request.
- config-form S7: the switch is `global.plannotator`. The inbox skill names that key and points
  at the rule of `CONFIG.md` of the setup skill that the workspace file wins for each key of
  `global`. The lone clone uses the `global` block of the repo: the inbox skill or `CONFIG.md`
  says so. No file under skills/ names `parts.plannotator`, a key of the block `agents` or
  `workspace.plannotator`, apart from the migration program and the migration guide. A test
  whose name starts with `test_guard_` holds before the change by design.
- tracking-item S5: the section The Board says that the run of the workspace makes one
  initiative per tracking item, named by the title of the item, after it writes the item, and
  that the card of a repo run whose idea names the item names that initiative.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
INBOX = SKILLS / "inbox" / "SKILL.md"
CONFIG = SKILLS / "setup" / "CONFIG.md"
POINTERS = ("grilling", "owner-gate", "worker", "idea", "build", "verify")
POINTER = r"idea-to-code:inbox"


def read(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def sentences(text):
    out = []
    for line in text.splitlines():
        for part in re.split(r"(?<=[.!?])\s+", line.strip()):
            if part:
                out.append(part)
    return out


def has_sentence(text, *patterns):
    pats = [re.compile(p, re.I) for p in patterns]
    return any(all(p.search(s) for p in pats) for s in sentences(text))


def section(text, heading):
    """The body of the `## heading` section, up to the next `## ` heading ('' when missing)."""
    m = re.search(r"^## " + re.escape(heading) + r"\s*$(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


class InboxRuleCase(unittest.TestCase):
    def setUp(self):
        self.text = read(INBOX)

    def assertRule(self, *patterns):
        self.assertTrue(
            has_sentence(self.text, *patterns),
            f"no sentence of skills/inbox/SKILL.md holds all of {patterns}",
        )

    def test_front_matter_names_the_skill(self):
        self.assertRegex(self.text, r"\A---\n(?:(?!---).*\n)*?name:\s*inbox\s*\n")

    # Scenario: The tool of each harness
    def test_claude_code_tool(self):
        self.assertRule(r"Claude Code", r"`?plannotator_inbox`?")

    def test_agy_tool(self):
        self.assertRule(r"\bagy\b", r"plannotator inbox mcp")

    def test_names_the_guide_for_every_other_form(self):
        self.assertRule(r"plannotator inbox --help")

    # Scenarios: Plannotator is off, The workspace wins, A lone clone (config-form S7: the
    # switch is `global.plannotator`, and the workspace file wins as CONFIG.md says)
    def test_switch_is_global_plannotator(self):
        self.assertRule(r"`global\.plannotator`", r"\bon\b", r"\boff\b")

    def test_the_workspace_file_wins_as_config_md_says(self):
        self.assertRule(r"CONFIG\.md", r"workspace file", r"\bwins?\b")

    def test_workspace_file_is_the_i2c_yaml_above_the_main_checkout(self):
        self.assertRule(r"i2c\.yaml", r"folder", r"main checkout", r"workspace")

    def test_session_names_the_file_the_switch_came_from(self):
        # Scenario: The workspace wins: the session names the workspace file as the source.
        self.assertRule(r"\bnames?\b", r"\bfile\b", r"switch|value", r"came from|source")

    def test_lone_clone_uses_the_global_block_of_the_repo(self):
        # The rule may stand in the inbox skill or in CONFIG.md, which the skill points at.
        text = self.text + "\n" + read(CONFIG)
        self.assertTrue(
            has_sentence(text, r"\bno\b", r"i2c\.yaml", r"folder above|lone clone",
                         r"`global(\.plannotator)?`"),
            "no sentence of skills/inbox/SKILL.md or skills/setup/CONFIG.md says that with no "
            "i2c.yaml in the folder above, the session uses the global block of the repo")

    # Scenarios: The owner types in the chat, Plannotator is off, No Inbox in the session
    def test_on_sends_everything_to_the_thread_also_when_the_owner_types_in_the_chat(self):
        self.assertRule(r"question", r"gate", r"report", r"\bthread\b", r"types? in the chat")

    def test_session_says_in_the_chat_where_the_question_went(self):
        self.assertRule(r"\bsays?\b", r"\bchat\b", r"where (it|the question) went")

    def test_off_asks_in_the_chat_with_lettered_options(self):
        self.assertRule(r"\boff\b", r"\bchat\b", r"letter")

    def test_off_sends_no_inbox_message(self):
        self.assertRule(r"\boff\b", r"\bno\b|\bnever\b|\bnot\b", r"Inbox message")

    def test_no_inbox_tool_says_plannotator_is_missing_in_this_session(self):
        self.assertRule(r"Plannotator is missing in this session")

    def test_no_inbox_tool_puts_the_question_or_gate_in_the_chat(self):
        self.assertRule(r"no Inbox tool", r"\bchat\b", r"question|gate")

    # Scenario: A round of three questions
    def test_a_round_goes_in_one_message(self):
        self.assertRule(r"all questions", r"round", r"one (Inbox )?message", r"block")

    def test_a_question_that_waits_on_running_work_goes_in_a_later_message(self):
        self.assertRule(r"waits on running work", r"later message")

    # Scenario: A built question block
    def test_block_labels_are_plain_with_no_letter(self):
        self.assertRule(r"\bplain\b", r"label", r"no letter")

    def test_block_has_background_of_one_to_three_sentences(self):
        self.assertRule(r"background", r"one to three sentences")

    def test_block_has_pros_and_cons_under_each_choice(self):
        self.assertRule(r"`?Pros:`?", r"`?Cons:`?", r"each choice")

    def test_block_has_recommended_line_with_the_label(self):
        self.assertRule(r"`?Recommended: <label>`?")

    def test_block_has_why_line(self):
        self.assertRule(r"`?Why:`?", r"line")

    def test_block_has_stakes_line_with_stopped_or_holds_up(self):
        self.assertRule(r"`?Stakes:`?", r"`?Stopped:`?", r"`?Holds up:`?")

    def test_no_label_holds_recommended_in_brackets(self):
        self.assertRule(r"\bno label\b|\bnever\b", r"\(recommended\)")

    def test_recommended_choice_keeps_its_natural_place(self):
        self.assertRule(r"recommended", r"natural order|keeps? its place")

    # Scenarios: The Idea phase starts a thread, The owner started the thread, The name does not
    # hold, The run is renamed in the write stage (merge-explore-propose S3)
    def test_thread_is_named_project_slash_run(self):
        self.assertRule(r"<project>/<run>", r"folder name", r"main checkout")

    def test_thread_card_and_run_folder_share_one_name(self):
        self.assertRule(r"Board card", r"run name|same name|one name", r"run folder")

    def test_the_idea_phase_starts_a_thread_and_a_linked_card(self):
        self.assertRule(r"Idea phase", r"\bthread\b", r"Board card", r"link")

    def test_owner_started_thread_is_named_on_the_first_reply(self):
        self.assertRule(r"owner started the thread", r"first reply", r"<project>/<run>")

    def test_name_that_does_not_hold_is_renamed_with_rename_thread(self):
        self.assertRule(r"`?rename_thread`?", r"name", r"hold")

    def test_rename_in_the_write_stage_renames_thread_and_card(self):
        self.assertRule(r"write stage", r"renames?", r"\bthread\b", r"\bcard\b")

    def test_the_inbox_skill_names_no_explore_and_no_propose(self):
        bad = [s for s in sentences(self.text) if re.search(r"\b(explore|propose)\b", s, re.I)]
        self.assertEqual(bad, [], "skills/inbox/SKILL.md still names explore or propose")

    # Scenario: A sub-agent of the build
    def test_sub_agent_reports_to_the_session_and_sends_nothing_to_the_owner(self):
        self.assertRule(r"sub-agent", r"reports? to the session", r"nothing to the owner|no message")

    def test_only_the_session_writes_to_the_owner(self):
        self.assertRule(r"only the session", r"writes? to the owner")

    def test_the_result_gate_guide_writer_is_the_one_exception(self):
        self.assertRule(r"exception", r"sub-agent", r"guide", r"result gate")

    # Scenarios: The run card, A background side step, A finding that needs the owner
    def test_one_board_card_per_run_linked_to_the_thread(self):
        self.assertRule(r"one Board card", r"run", r"linked to the thread|link")

    def test_side_step_card_made_at_start_and_closed_at_report(self):
        self.assertRule(r"side step", r"card", r"\bstarts?\b", r"closes?|done", r"reports?")

    def test_finding_that_needs_the_owner_puts_the_card_in_review_with_a_you_line(self):
        self.assertRule(r"side step", r"In review", r"\"?You:\"?", r"decision")

    def test_gate_puts_the_run_card_in_review_with_a_you_line(self):
        self.assertRule(r"run card|card of the run", r"In review", r"\"?You:\"?", r"gate")

    def test_parallel_work_stays_read_only(self):
        self.assertRule(r"parallel|same time", r"read|only", r"research", r"check")

    # Scenarios: A slice closes, A side step finishes, A step ends, The run waits, The run ends
    def test_message_when_a_slice_closes_names_slice_and_commit(self):
        self.assertRule(r"slice", r"closes?", r"message", r"commit")

    def test_message_when_a_side_step_finishes_holds_finding_and_folder(self):
        self.assertRule(r"side step", r"finishes|reports", r"message", r"finding", r"folder")

    def test_hand_over_when_a_step_command_ends(self):
        self.assertRule(r"hand-over", r"step command", r"ends?")

    def test_the_hand_over_names_what_follows(self):
        # Scenario: A step ends (merge-explore-propose S3)
        self.assertRule(r"hand-over", r"what follows")

    def test_message_when_the_run_waits_for_the_owner(self):
        self.assertRule(r"run waits", r"message", r"owner")

    def test_message_when_the_run_ends_names_the_pull_request(self):
        self.assertRule(r"run ends", r"message", r"pull request")

    # Scenario: The run ends (merge-explore-propose S3: a run at run ends at the ready pull request)
    def test_a_run_at_run_ends_when_the_draft_is_marked_ready_for_review(self):
        self.assertRule(r"\bends?\b", r"\bdraft\b", r"ready for review")

    def test_the_card_of_the_run_names_the_pull_request_at_the_end(self):
        self.assertRule(r"\bcard\b", r"pull request", r"\bends?\b|\bready\b")

    def test_messages_go_to_the_thread_with_plannotator_on_and_the_chat_with_it_off(self):
        self.assertRule(r"\bon\b", r"thread", r"\boff\b", r"chat", r"messages?")

    # Requirement: One skill holds the rules of Plannotator (the rule moved out of the worker)
    def test_the_inbox_skill_holds_the_rule_of_a_session_another_agent_started(self):
        self.assertRule(r"Inbox tool", r"\breports?\b", r"\bthread\b",
                        r"another agent|other agent|chief of staff|starter|\bworker\b")


class BoardInitiativeCase(unittest.TestCase):
    """tracking-item S5, requirement An item is one Board initiative. The rules stand in the
    section The Board of skills/inbox/SKILL.md (interface sheet, The Board initiative)."""

    def setUp(self):
        self.board = section(read(INBOX), "The Board")

    def assertBoardRule(self, *patterns):
        self.assertTrue(
            has_sentence(self.board, *patterns),
            f"no sentence of The Board in skills/inbox/SKILL.md holds all of {patterns}",
        )

    # Scenario: A run of the workspace writes an item
    def test_one_initiative_per_item_named_by_the_title_of_the_item(self):
        # Fails when: no sentence of The Board says one initiative, named by the title of the item.
        self.assertBoardRule(r"\bone (Board )?initiative\b", r"\bitem\b", r"\btitle\b")

    def test_the_run_of_the_workspace_makes_the_initiative_after_it_writes_the_item(self):
        # Fails when: no sentence of The Board says that the run of the workspace makes the
        # initiative after the item is written.
        self.assertBoardRule(r"\binitiative\b", r"run of the workspace|workspace run",
                             r"\bafter\b", r"\bwrit")

    # Scenario: A repo run of the item
    def test_the_card_of_a_repo_run_of_the_item_names_its_initiative(self):
        # Fails when: no sentence of The Board says that the card of a repo run whose idea names
        # the item names the initiative of the item.
        self.assertBoardRule(r"\bcard\b", r"\brepo run\b", r"\bidea\b|`?Part of`?",
                             r"\bnames?\b", r"\binitiative\b")


class PointerCase(unittest.TestCase):
    def test_each_skill_that_asks_gates_or_reports_names_the_inbox_skill(self):
        for name in POINTERS:
            with self.subTest(skill=name):
                text = read(SKILLS / name / "SKILL.md")
                self.assertTrue(has_sentence(text, POINTER),
                                f"skills/{name}/SKILL.md names no {POINTER}")

    def test_run_md_points_at_the_inbox_skill_in_the_rename_of_the_run_folder(self):
        # merge-explore-propose S2: the write stage of the Idea phase renames the run folder, so
        # the section is found by the word `rename` in its heading, not by the old step name.
        text = read(SKILLS / "grilling" / "RUN.md")
        headings = re.findall(r"(?m)^## (.*\brename\b.*?)\s*$", text, re.I)
        self.assertEqual(len(headings), 1, "RUN.md holds %d headings with `rename`" % len(headings))
        self.assertNotRegex(headings[0], r"\bpropose\b", "the heading still names propose")
        self.assertTrue(has_sentence(section(text, headings[0]), POINTER),
                        "the rename section of RUN.md names no " + POINTER)

    def test_worker_holds_no_inbox_tool_rule_of_its_own(self):
        text = read(SKILLS / "worker" / "SKILL.md")
        self.assertFalse(re.search(r"Plannotator Inbox tool", text),
                         "worker still names the Inbox tool: the inbox skill holds it")

    def test_worker_names_no_inbox_tool_in_any_sentence(self):
        # Scenario: A skill that asks the owner: the worker holds no rule on Plannotator beside the pointer.
        text = read(SKILLS / "worker" / "SKILL.md")
        hits = [s for s in sentences(text) if re.search(r"Inbox tool", s, re.I)]
        self.assertEqual(hits, [], "worker holds a rule on the Inbox tool: the inbox skill holds it")

    def test_step_commands_name_no_inbox_tool_call(self):
        for rel in ("idea/SKILL.md", "idea/WRITE.md", "build/SKILL.md", "verify/SKILL.md",
                    "grilling/SKILL.md"):
            with self.subTest(skill=rel):
                text = read(SKILLS / rel)
                self.assertNotRegex(text, r"send_message|rename_thread|plannotator_inbox")


class FixRoundOneMessageCase(unittest.TestCase):
    # Requirement: A round goes in one message; design "One round in one message" (one question
    # per message is what the chat form keeps).
    FILES = ("slice-build/FIX-ROUND.md", "slice-build/CHECKS.md")

    def test_one_after_the_other_is_only_the_chat_form(self):
        for rel in self.FILES:
            with self.subTest(file=rel):
                bad = [s for s in sentences(read(SKILLS / rel))
                       if re.search(r"one (question )?after the other|never in one message", s, re.I)
                       and not re.search(r"\boff\b|\bchat\b", s, re.I)]
                self.assertEqual(bad, [], f"skills/{rel} asks one by one also with Plannotator on")

    def test_questions_on_several_commits_name_the_inbox_form(self):
        for rel in self.FILES:
            with self.subTest(file=rel):
                self.assertTrue(
                    has_sentence(read(SKILLS / rel), r"several commits",
                                 r"idea-to-code:inbox|one Inbox message|Plannotator"),
                    f"skills/{rel} says nothing on Plannotator for questions on several commits")


class WorkspaceRuleCase(unittest.TestCase):
    """project-config: The workspace file wins for each key of global. CONFIG.md holds the rule
    once (slice S6), and each skill that reads a key of `global` points at it."""

    def test_guard_config_md_says_a_key_the_workspace_leaves_out_keeps_the_repo_value(self):
        # Scenario: The workspace leaves a key out.
        self.assertTrue(has_sentence(read(CONFIG), r"workspace file", r"leaves? (it )?out",
                                     r"value of the repo file"))

    def test_guard_config_md_says_the_workspace_file_wins_for_each_key_of_global(self):
        # Scenario: The workspace wins.
        self.assertTrue(has_sentence(read(CONFIG), r"workspace file wins", r"each key of `global`"))


# The global keys of the old form of i2c.yaml (design.md, What the first step does with each
# key): a key of the block `agents`, the old switches of `parts` that now stand under `global`,
# and the old keys of the workspace block. A file name is no key, so `agents.md` is not one.
# Keys of the block `repo` of the old form, such as `parts.specs`, are slice S8's.
NOT_A_FILE = r"(?!(?:md|json|ya?ml|py|html|txt)\b)"
OLD_GLOBAL_KEY = re.compile(
    r"\bparts\.(plannotator|review_tool|compaction_hooks|chief_of_staff)\b"
    r"|\bagents\." + NOT_A_FILE + r"[a-z_]\w*(\.[a-z_]\w*)?"
    r"|\bworkspace\.(plannotator|review_tool)\b")
# The migration program and its guide name the old keys that they move.
MIGRATION = {"skills/setup/migrate_config.py", "skills/setup/MIGRATE.md"}


def old_global_keys(text):
    return ["%d: %s" % (n, m.group(0)) for n, line in enumerate(text.splitlines(), 1)
            for m in OLD_GLOBAL_KEY.finditer(line)]


class NoOldGlobalKeyCase(unittest.TestCase):
    """config-form S7, Done when: no skill names `parts.plannotator`, a key of the block
    `agents` or `workspace.plannotator`, apart from the migration program and its guide."""

    maxDiff = None

    def test_guard_the_pattern_finds_each_old_global_key(self):
        for key in ("parts.plannotator", "agents.autonomy", "agents.models.large",
                    "workspace.plannotator"):
            with self.subTest(key=key):
                self.assertTrue(old_global_keys("Read `%s` in `i2c.yaml`." % key))

    def test_guard_the_pattern_finds_no_file_name_new_key_or_repo_key(self):
        for text in ("Read `AGENTS.md`, else `CLAUDE.md`.", "Copy `agents.md` here.",
                     "`.agents/skills/openspec-verify-change/SKILL.md` exists.",
                     "Start no more agents. Then stop.", "`global.plannotator` is on.",
                     "`global.models.medium` and `global.autonomy`.", "`parts.specs` is off."):
            with self.subTest(text=text):
                self.assertEqual(old_global_keys(text), [])

    def test_no_skill_names_an_old_global_key_apart_from_the_migration(self):
        found = []
        for path in sorted(SKILLS.rglob("*")):
            rel = path.relative_to(REPO_ROOT).as_posix()
            if not path.is_file() or "__pycache__" in path.parts or rel in MIGRATION:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            found += ["%s:%s" % (rel, hit) for hit in old_global_keys(text)]
        self.assertEqual(found, [], "a skill names a global key of the old form")


class CountPhraseCase(unittest.TestCase):
    # tracking-item S2 adds the method skill tracking (task 2.3).
    NEW = "sixteen method skills, three step commands and the setup command"

    def test_count_phrase_holds_the_inbox_skill(self):
        for rel in ("README.md", "docs/reference/setup.md", "maintainer/check_tree.py"):
            with self.subTest(file=rel):
                self.assertIn(self.NEW, read(REPO_ROOT / rel))

    def test_credits_lists_the_inbox_skill(self):
        self.assertIn("idea-to-code:inbox", read(SKILLS / "CREDITS.md"))


if __name__ == "__main__":
    unittest.main()
