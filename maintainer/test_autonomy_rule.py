"""Tests for slice S7 of run-ladder: the rule of the autonomy in skills/grilling/AUTONOMY.md.

The seam is the text of skills/grilling/AUTONOMY.md, of the three step command skills and of
skills/owner-gate/SKILL.md. No test runs a session. The live check by hand belongs to verify.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item or a table row is a sentence of its own). A test
  looks for one sentence that holds every key pattern of its rule, case ignored. Removing that
  sentence turns the test red. A missing file reads as empty text, so each test fails on its
  assertion.
- Values stand in backticks: `step`, `run`, `chief`, `off`, `passed`, `reviewed`, `autonomy`.
- Each step command skill holds one line that names `AUTONOMY.md` (maintainer/test_worker_skill.py
  tests that line); the tests here also hold that no other sentence of a step skill names a value
  and that its first answer names the autonomy.
- The tests are in the order of the scenarios of the run-autonomy delta spec.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
AUTONOMY = SKILLS / "grilling" / "AUTONOMY.md"
OWNER_GATE = SKILLS / "owner-gate" / "SKILL.md"
STEP_SKILLS = ("idea", "build", "verify")
# The files of a step skill. The Idea phase reads WRITE.md when its grill ends
# (merge-explore-propose S2).
STEP_FILES = {"idea": ("SKILL.md", "WRITE.md")}
BY_ITSELF = r"by itself|no word of the owner|without the owner"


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


class RuleCase(unittest.TestCase):
    path = AUTONOMY

    def setUp(self):
        self.text = read(self.path)

    def assertRule(self, *patterns):
        self.assertTrue(
            has_sentence(self.text, *patterns),
            f"no sentence of {self.path.relative_to(REPO_ROOT)} holds all of {patterns}",
        )


class AutonomyRuleCase(RuleCase):
    # Explore ends at step
    def test_at_step_a_step_command_names_the_next_command_and_starts_no_other(self):
        self.assertRule(r"`step`", r"\bnames?\b|naming", r"next command", r"\bno other\b|starts? no")

    # Explore ends at run
    def test_at_run_explore_goes_on_into_propose_by_itself(self):
        self.assertRule(r"`run`", r"\bexplore\b", r"\bpropose\b", r"\bstarts?\b", BY_ITSELF)

    def test_at_run_the_session_stops_at_an_owner_gate_that_waits(self):
        self.assertRule(r"\bstops?\b", r"owner gate", r"waits? for the owner")

    # The plan gate ends at run
    def test_at_run_the_plan_gate_goes_on_into_the_build_by_itself(self):
        self.assertRule(r"`run`", r"plan gate", r"\bbuild\b", r"\bstarts?\b", BY_ITSELF)

    # Verify passes at run
    def test_at_run_after_verify_the_session_archives_pushes_and_opens_the_pull_request(self):
        self.assertRule(r"\bverify\b", r"result gate", r"\barchive", r"\bpush", r"pull request")

    # A run in a repo at chief
    def test_chief_starts_one_worker_per_run_and_the_run_is_at_run(self):
        self.assertRule(r"`chief`", r"\bworker\b", r"one worker session per run|each run", r"`run`")

    def test_chief_acts_as_run_in_agy_and_with_plannotator_off(self):
        self.assertRule(r"`chief`", r"\bagy\b", r"Plannotator", r"\boff\b", r"`run`")

    def test_first_answer_names_run_and_says_it_comes_from_chief_in_i2c_yaml(self):
        self.assertRule(r"first answer", r"`run`", r"`chief`", r"i2c\.yaml")

    # The owner names a value at the start
    def test_owner_words_are_written_with_autonomy_set_before_the_next_act(self):
        self.assertRule(r"autonomy set", r"owner", r"words", r"before", r"next act")

    def test_first_answer_names_the_value_and_the_owner_words(self):
        self.assertRule(r"first answer", r"owner'?s words", r"\bplace\b|\bsource\b|names?")

    # A later session of the same run
    def test_autonomy_show_runs_before_the_first_answer_of_each_step_command(self):
        self.assertRule(r"autonomy show", r"first answer", r"before", r"each step command|every step command")

    def test_a_later_session_names_the_value_of_the_run_file_with_no_word_of_the_owner(self):
        self.assertRule(r"run file", r"first answer", r"later session|second session|another session", r"no word of the owner|without")

    # The owner changes the value in a run
    def test_a_value_the_owner_names_later_is_written_before_the_next_act(self):
        self.assertRule(r"autonomy set", r"later|during|in a run|mid", r"before", r"next act")

    def test_after_a_change_to_step_the_build_ends_by_naming_verify(self):
        self.assertRule(r"`step`", r"\bbuild\b", r"\bverify\b", r"\bnames?\b|naming", r"ends?")

    # An explore beside a build
    def test_at_most_one_run_in_write_work_per_session(self):
        self.assertRule(r"at most one run", r"write work", r"\bpropose\b", r"\bbuild\b", r"\bverify\b")

    def test_a_session_takes_more_threads_for_explore_and_writes_no_file_for_them(self):
        self.assertRule(r"\bthreads?\b", r"\bexplore\b", r"no file|writes? no")

    # A second run in write work
    def test_a_new_run_in_write_work_goes_to_another_session_named_to_the_owner(self):
        self.assertRule(r"new run in write work", r"another session", r"\bnames?\b", r"owner", r"new worker")

    def test_a_second_run_gets_no_change_folder_and_the_propose_command_names_another_session(self):
        self.assertRule(r"no change folder", r"\bpropose\b", r"another session")

    # A writer hands back a new dependency at run
    def test_decisions_of_the_owner_stop_the_run_at_every_value(self):
        self.assertRule(
            r"scope", r"public contract", r"breaking change", r"security", r"new dependency",
            r"\bstops?\b", r"every (value|autonomy)",
        )

    def test_a_writer_that_hands_back_a_choice_gets_one_question_and_no_further_slice(self):
        self.assertRule(r"\bwriter\b", r"hands? back", r"one question", r"no further slice|builds? no")

    # A criterion of the result gate holds at run
    def test_the_session_never_gives_an_outcome_to_an_owner_gate_for_the_owner(self):
        self.assertRule(r"\bnever\b", r"outcome", r"owner gate", r"in place of the owner")

    def test_nothing_is_pushed_before_the_result_gate_has_its_outcome(self):
        self.assertRule(r"nothing|no push", r"\bpush", r"before", r"result gate", r"outcome|answer")

    def test_after_a_fix_round_at_run_the_result_gate_shows_the_result_to_the_owner(self):
        self.assertRule(r"fix round", r"result gate", r"\bowner\b", r"`run`|at run")

    # The merge rule says that the owner merges
    def test_the_merge_follows_the_merge_rule_and_the_session_merges_nothing_when_the_owner_merges(self):
        self.assertRule(r"merge rule", r"owner merges", r"merges? nothing|\bnever\b|\bnot\b")


class OwnerGatePlanAtRunCase(RuleCase):
    path = OWNER_GATE

    # A plain change at run
    def test_at_run_a_plan_gate_that_is_on_shows_the_plan_also_when_no_criterion_holds(self):
        self.assertRule(r"`run`", r"plan gate", r"\bon\b", r"\bshows?\b", r"also when none", r"criteri")

    def test_at_run_the_record_names_autonomy_as_the_source(self):
        self.assertRule(r"`run`", r"record", r"`autonomy`", r"source")

    def test_at_run_the_outcome_is_reviewed(self):
        self.assertRule(r"`run`", r"`reviewed`")

    def test_the_source_values_of_the_record_hold_autonomy(self):
        self.assertRule(r"\bsource\b", r"`i2c\.yaml`", r"`owner`", r"`criteria`", r"`autonomy`")

    # The same change at step
    def test_at_step_the_plan_gate_has_the_outcome_passed_as_before(self):
        self.assertRule(r"`step`", r"plan gate", r"`passed`")

    # The plan gate is off at run
    def test_a_plan_gate_that_is_off_stays_off_at_run(self):
        self.assertRule(r"`run`", r"plan gate", r"\boff\b", r"stays? off|`off`")


class OwnerGateResultAtRunCase(RuleCase):
    """The rule of `run` changes the plan gate only (requirement "At run the owner sees the plan",
    design "At run the plan gate always shows the plan"): when none of its criteria holds, the
    result gate has the outcome `passed` at every value of the autonomy."""

    path = OWNER_GATE
    NONE = r"\bnone\b|no criterion|no (one )?of its criteria"
    EVERY_VALUE = r"`run`|every (value|autonomy)|any (value|autonomy)|each (value|autonomy)|also at|as well"

    def test_the_result_gate_has_the_outcome_passed_when_none_of_its_criteria_holds(self):
        self.assertRule(r"result gate", r"`passed`", self.NONE)

    def test_that_rule_of_the_result_gate_holds_also_at_run(self):
        # A sentence that ties the rule to `step` alone does not count; one that names no value of
        # the autonomy holds at every value.
        rule = [s for s in sentences(self.text)
                if re.search(r"result gate", s, re.I) and re.search(r"`passed`", s)
                and re.search(self.NONE, s, re.I)]
        ok = [s for s in rule
              if re.search(self.EVERY_VALUE, s, re.I) or not re.search(r"`(step|run|chief)`", s)]
        self.assertTrue(ok, "no sentence of skills/owner-gate/SKILL.md gives the result gate the outcome "
                            f"`passed` at `run` when none of its criteria holds; candidates: {rule}")


class StepSkillCase(unittest.TestCase):
    def test_each_step_skill_names_the_autonomy_in_its_first_answer(self):
        for name in STEP_SKILLS:
            with self.subTest(skill=name):
                text = read(SKILLS / name / "SKILL.md")
                self.assertTrue(
                    has_sentence(text, r"first answer", r"autonomy"),
                    f"skills/{name}/SKILL.md names no autonomy in its first answer",
                )

    def test_no_sentence_of_a_step_skill_names_a_value_except_the_line_for_autonomy_md(self):
        # Guard: passes before the change by design; fails if a sentence that names a value is added.
        for name in STEP_SKILLS:
            with self.subTest(skill=name):
                text = "\n".join(read(SKILLS / name / rel)
                                 for rel in STEP_FILES.get(name, ("SKILL.md",)))
                others = [s for s in sentences(text) if "AUTONOMY.md" not in s]
                bad = [s for s in others if re.search(r"`(step|run|chief)`", s)]
                self.assertEqual(bad, [], f"skills/{name}/SKILL.md names a value outside the AUTONOMY.md line")


if __name__ == "__main__":
    unittest.main()
