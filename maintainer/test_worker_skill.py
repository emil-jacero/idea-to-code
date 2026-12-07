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
  7. Go-on: a sentence with `explore`, `propose` and `plan gate`; a sentence with `build`,
     `verify` and `result gate`; a sentence that says the worker stops at a gate that is `on`
     and at a question; a sentence that says it passes no gate for the owner. The two go-on
     sentences also hold a start word (`start` or `starts`) and `by itself`, `no word` or
     `without`, so a sentence that leaves the start to the owner does not count.
  8. One session message to the starter at a stop or an end: `one session message`, `starter`,
     `end` and a gate or stop word (`gate` or `stop`), so a message only at the end fails;
     a sentence that names `worker`, `thread`, `state` and `one line`; a sentence with
     `no other message` and `starter`.
  9. Run folder in the home folder: `run folder`, `home folder`.
- Each of skills/explore, propose, build and verify holds a sentence with `idea-to-code:worker`
  or `worker skill`, `worker` and a start of the next step or an end, and a sentence with
  `every other session` (or `any other session`), `stop` and, for explore, propose and build,
  `next step` or `what follows` (the session names it), the same for verify.
  The worktree rule of tasks.md 4.2 stays in the skill text and is not tested: no spec line states it.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
WORKER = SKILLS / "worker" / "SKILL.md"
STEP_SKILLS = ("explore", "propose", "build", "verify")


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

    def test_go_on_from_explore_to_the_plan_gate(self):
        self.assertRule(
            r"\bexplore\b", r"\bpropose\b", r"plan gate",
            r"\bstarts?\b", r"by itself|no word|without",
        )

    def test_go_on_from_build_to_the_result_gate(self):
        self.assertRule(
            r"\bbuild\b", r"\bverify\b", r"result gate",
            r"\bstarts?\b", r"by itself|no word|without",
        )

    def test_stop_at_each_gate_that_is_on_and_each_question(self):
        self.assertRule(r"\bstop", r"gate", r"`on`|that is on", r"\bquestion")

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
    def test_each_step_skill_holds_the_go_on_rule_behind_the_worker_skill(self):
        for name in STEP_SKILLS:
            with self.subTest(skill=name):
                text = read(SKILLS / name / "SKILL.md")
                self.assertTrue(
                    has_sentence(text, r"idea-to-code:worker|worker skill"),
                    f"skills/{name}/SKILL.md names no worker skill",
                )

    def test_each_step_skill_keeps_the_stop_for_every_other_session(self):
        nxt = r"next step|what follows"
        for name in STEP_SKILLS:
            with self.subTest(skill=name):
                text = read(SKILLS / name / "SKILL.md")
                self.assertTrue(
                    has_sentence(text, r"(every|any) other session", r"\bstop", nxt),
                    f"skills/{name}/SKILL.md has no stop for a session that is no worker",
                )

    def test_explore_and_propose_and_build_start_the_next_step_for_a_worker(self):
        for name in ("explore", "propose", "build"):
            with self.subTest(skill=name):
                text = read(SKILLS / name / "SKILL.md")
                self.assertTrue(
                    has_sentence(text, r"worker skill|idea-to-code:worker", r"\bstarts?\b", r"next step"),
                    f"skills/{name}/SKILL.md does not start the next step for a worker",
                )

    def test_verify_ends_for_a_worker_per_the_worker_skill(self):
        text = read(SKILLS / "verify" / "SKILL.md")
        self.assertTrue(
            has_sentence(text, r"worker skill|idea-to-code:worker", r"\bends?\b|next step|what follows"),
            "skills/verify/SKILL.md does not say how a worker ends",
        )


if __name__ == "__main__":
    unittest.main()
