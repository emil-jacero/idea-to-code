"""Tests for slice S4 of chief-of-staff: the worker skill and the go-on rule of the step commands.

The seam is the text of the skill files. No test runs a session, `claude` or `plannotator`.
The live check by hand belongs to verify.

The contract (the writer of skills/worker/SKILL.md and of the four step skills follows it):

- skills/worker/SKILL.md exists, and its front matter has `name: worker`.
- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item or a table row is a sentence of its own). The test
  looks for a sentence that holds every key pattern of the rule, case ignored. Removing that
  sentence fails the test of the rule.
- Key patterns of the worker skill, one test each:
  1. Claude Code only: a sentence with `agy` and `stop`.
  2. Thread first: a sentence with `thread`, `first`, `name` and `session`, and a sentence that
     says the thread comes before any other file is read (`before` and `file`).
  3. Join the thread of the owner by its name, and no second thread: a sentence with `join`,
     `thread` and `name`, and a sentence with `second thread` that holds `no` or `not`.
  4. Board card: a sentence with `Board card` and `thread`.
  5. Each question to the owner goes in the thread of the worker: `question`, `owner`, `thread`.
  6. The owner answers the worker: a sentence with `chief of staff`, `answer` and a negation
     (`no`, `not`, `never`).
  7. Go-on (S8 of run-ladder): exactly one line names `AUTONOMY.md`; the skill holds no go-on rule
     of its own (no sentence with `start` and `no word of the owner`, none with `plan gate`
     and `build` (merge-explore-propose S3; before it, `propose`), none with `start`, `verify` and `this session`, no heading `Go on`); one
     sentence says that the run of a worker is at `run` unless the brief names another value
     (`run`, `unless`, `brief`, `value`); one sentence says it passes no gate for the owner.
  8. One session message to the starter at a stop or an end: `one session message`, `starter`,
     `end` and a gate or stop word (`gate` or `stop`), so a message only at the end fails;
     a sentence that names `worker`, `thread`, `state` and `one line`; a sentence with
     `no other message` and `starter`.
  9. Run folder in the home folder: `run folder`, `home folder`.
- S7 of run-ladder: each of skills/idea, build and verify holds exactly one line that
  names `AUTONOMY.md`, in or after its last numbered step, and no sentence that names the worker
  skill with a start or an end, and no sentence with `every other session` and `stop`.
  (merge-explore-propose S2: the step skills are idea, build and verify; the text of the idea
  skill is its SKILL.md followed by its WRITE.md, so the Idea phase ends in WRITE.md.)
  The worktree rule of tasks.md 4.2 stays in the skill text and is not tested: no spec line states it.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
WORKER = SKILLS / "worker" / "SKILL.md"
STEP_SKILLS = ("idea", "build", "verify")
# The files of a step skill, in the order a session reads them. The Idea phase reads WRITE.md
# when its grill ends (merge-explore-propose S2).
STEP_FILES = {"idea": ("SKILL.md", "WRITE.md")}


def step_text(name):
    return "\n".join(read(SKILLS / name / rel) for rel in STEP_FILES.get(name, ("SKILL.md",)))


def read(path):
    assert Path(path).is_file(), f"{Path(path).relative_to(REPO_ROOT)} does not exist"
    return Path(path).read_text(encoding="utf-8")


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


class WorkerRuleCase(unittest.TestCase):
    def setUp(self):
        self.text = read(WORKER)

    def assertRule(self, *patterns):
        self.assertTrue(
            has_sentence(self.text, *patterns),
            f"no sentence of skills/worker/SKILL.md holds all of {patterns}",
        )

    def test_front_matter_names_the_skill(self):
        self.assertRegex(self.text, r"\A---\n(?:(?!---).*\n)*?name:\s*worker\s*\n")

    def test_claude_code_only_with_stop_for_agy(self):
        self.assertRule(r"\bagy\b", r"\bstop")

    def test_thread_first_under_the_session_name(self):
        self.assertRule(r"\bthread\b", r"\bfirst\b", r"\bname\b", r"\bsession\b")

    def test_session_name_is_the_one_the_start_prompt_gives(self):
        # A session cannot see its own name flag: the skill says where the name comes from.
        self.assertRule(r"\bprompt\b", r"\bname\b", r"\bsession\b")

    def test_thread_takes_exactly_the_name_of_the_start_prompt(self):
        self.assertRule(r"\bprompt\b", r"\bthread\b", r"\bexactly\b")

    def test_thread_before_any_other_file(self):
        self.assertRule(r"\bthread\b", r"\bbefore\b", r"\bfile\b")

    def test_join_the_thread_of_the_owner_by_name(self):
        self.assertRule(r"\bjoin", r"\bthread\b", r"\bname\b")

    def test_no_second_thread(self):
        self.assertRule(r"second thread", r"\b(no|not|never)\b")

    def test_board_card_linked_to_thread(self):
        self.assertRule(r"Board card", r"\bthread\b")

    def test_each_question_goes_in_the_thread(self):
        # S3 of run-ladder: the inbox skill holds the rule of the question and the thread; the
        # worker skill points at it (maintainer/test_inbox_skill.py tests the inbox side).
        self.assertRule(r"idea-to-code:inbox")

    def test_owner_answer_reaches_the_worker_without_the_chief_of_staff(self):
        self.assertRule(r"chief of staff", r"\banswer", r"\b(no|not|never)\b")

    def test_one_line_names_autonomy_md(self):
        lines = [ln for ln in self.text.splitlines() if "AUTONOMY.md" in ln]
        self.assertEqual(len(lines), 1, f"{len(lines)} lines name AUTONOMY.md, want 1")

    def test_no_go_on_rule_of_its_own(self):
        self.assertNotRegex(self.text, r"(?mi)^#+ .*go on")
        self.assertFalse(has_sentence(self.text, r"\bstarts?\b", r"no word of the owner"))
        # merge-explore-propose S3: propose is gone; what starts after the plan gate stands in
        # AUTONOMY.md (maintainer/test_autonomy_rule.py), not here.
        self.assertFalse(has_sentence(self.text, r"\bbuild\b", r"plan gate"))
        self.assertFalse(has_sentence(self.text, r"\bstart", r"\bverify\b", r"this session|fresh one"))

    def test_run_of_a_worker_is_at_run_unless_the_brief_names_another_value(self):
        self.assertRule(r"\brun\b", r"\bunless\b", r"\bbrief\b", r"\bvalue\b")

    def test_passes_no_gate_for_the_owner(self):
        self.assertRule(r"\b(no|not|never)\b", r"pass", r"gate", r"owner")

    def test_one_session_message_to_the_starter(self):
        self.assertRule(r"one session message", r"\bstarter\b", r"\bend", r"gate|\bstop")

    def test_message_names_worker_thread_and_state(self):
        self.assertRule(r"\bworker\b", r"\bthread\b", r"\bstate\b", r"one line")

    def test_no_other_message_to_the_starter(self):
        self.assertRule(r"no other message", r"\bstarter\b")

    def test_starter_is_the_session_the_start_prompt_names(self):
        # Fix round after verify: a worker cannot guess its starter, so the skill says that the
        # starter is the session that the start prompt names, and that the message goes to it.
        self.assertRule(r"\bstarter\b", r"\bprompt\b", r"\bnames?\b", r"session message")

    def test_run_folder_in_the_home_folder(self):
        self.assertRule(r"run folder", r"home folder")


class StepSkillGoOnCase(unittest.TestCase):
    """S7 of run-ladder: the step skills lose every sentence on who starts the next step and
    end the last step with one line that names `AUTONOMY.md`."""

    def test_each_step_skill_ends_its_last_step_with_one_line_that_names_autonomy_md(self):
        for name in STEP_SKILLS:
            with self.subTest(skill=name):
                lines = step_text(name).splitlines()
                hits = [i for i, ln in enumerate(lines) if "AUTONOMY.md" in ln]
                self.assertEqual(len(hits), 1, f"skills/{name}/ has {len(hits)} lines that name AUTONOMY.md, want 1")
                last_step = max(i for i, ln in enumerate(lines) if re.match(r"\d+\. ", ln))
                self.assertGreaterEqual(hits[0], last_step, f"skills/{name}/ names AUTONOMY.md before its last step")

    def test_no_step_skill_names_the_worker_skill_in_a_go_on_sentence(self):
        for name in STEP_SKILLS:
            with self.subTest(skill=name):
                text = step_text(name)
                self.assertFalse(
                    has_sentence(text, r"idea-to-code:worker|worker skill", r"\bstarts?\b|\bends?\b|next step|what follows"),
                    f"skills/{name}/SKILL.md still says what a worker starts or ends",
                )

    def test_no_step_skill_keeps_the_stop_for_every_other_session(self):
        for name in STEP_SKILLS:
            with self.subTest(skill=name):
                text = step_text(name)
                self.assertFalse(
                    has_sentence(text, r"(every|any) other session", r"\bstop"),
                    f"skills/{name}/SKILL.md still says that every other session stops",
                )


if __name__ == "__main__":
    unittest.main()
