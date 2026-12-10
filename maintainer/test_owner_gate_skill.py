"""Tests for slice S3 of merge-explore-propose: the owner gate after the plan commit.

The seam is the text of skills/owner-gate/SKILL.md, read by unit tests. No test runs a session,
`git` or `plannotator`. The trial in headless sessions is slice S7.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item or a table row is a sentence of its own). A test
  looks for one sentence that holds every key pattern of its rule, case ignored. Removing that
  sentence turns the test red. A missing skill file fails each test on an assertion.
- The fixed terms come from the delta specs of the change: "plan commit", "draft pull request",
  "approve and build", "approve and park", "push check". Values stand in backticks: `run`,
  `approve`, `off`, `skipped`.
- The plan gate reviews the diff of the plan commit, as a guided review with a verdict. A change
  that the owner asks for at the plan gate is a further commit on the branch.
- When the plan gate has its outcome, at every outcome (`off` and `skipped` included), the
  session pushes the branch and opens a draft pull request.
- At `run`, the plan gate carries one question beside its review: approve and build, or approve
  and park. An unanswered question counts as approve and build. Approve and park starts no build
  at every value of the autonomy, and its record holds the result `approve`.
- The section `## The push check` lets the plan commits pass: nothing but the plan commits is
  pushed before the result gate has its outcome. No sentence of the skill still says that
  nothing at all is pushed before the result gate.
- An assumption of this slice: the plan record of `gates.json` is a plan commit too, made before
  the push, since the build no longer commits the change folder. No sentence says "do not commit
  the plan record".

Slice S9 of idea-stages-and-ledger adds the idea-phase scenarios A guided review of a plan and A
summary in the chat: the section `## Apply a gate` names the `## Least confident` section of
`decisions.md`, and opens the overview of the guide and the summary in the chat with it, before
the summary says what the change does.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
GATE = REPO_ROOT / "skills" / "owner-gate" / "SKILL.md"
NEG = r"\b(no|not|never|nothing)\b"
EVERY_VALUE = r"every (value|autonomy)|each value|any value|every value of the autonomy"


def read(path):
    path = Path(path)
    assert path.is_file(), f"{path.relative_to(REPO_ROOT)} does not exist"
    return path.read_text(encoding="utf-8")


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


class GateCase(unittest.TestCase):
    def text(self):
        return read(GATE)

    def assertRule(self, *patterns, text=None):
        text = self.text() if text is None else text
        self.assertTrue(has_sentence(text, *patterns),
                        f"no sentence of skills/owner-gate/SKILL.md holds all of {patterns}")


# ---------------------------------------------------------------------------
# idea-phase: The plan commit and the draft pull request
# plannotator-inbox: The owner gates are guided reviews with a verdict
# ---------------------------------------------------------------------------


class ThePlanGateReviewsThePlanCommit(GateCase):
    """Scenarios: The plan gate waits; The plan gate in the Inbox (a guided review of the plan
    commit)."""

    def test_the_plan_gate_reviews_the_diff_of_the_plan_commit(self):
        self.assertRule(r"plan gate", r"\bdiff\b", r"plan commit")

    def test_the_guided_review_of_the_plan_gate_is_of_the_plan_commit(self):
        self.assertRule(r"plan gate", r"guided review", r"plan commit")

    def test_a_change_asked_at_the_plan_gate_is_a_further_commit(self):
        self.assertRule(r"plan gate", r"\b(further|new|another) commit")

    def test_the_plan_record_is_committed_before_the_push(self):
        # Assumption: the build no longer commits the change folder, so the plan record is a
        # plan commit, made before the branch is pushed.
        self.assertRule(r"gates\.json|plan record|record of the plan gate", r"\bcommit",
                        r"before", r"\bpush")

    def test_no_sentence_leaves_the_plan_record_to_the_build(self):
        bad = [s for s in sentences(self.text())
               if re.search(r"do not commit|don't commit", s, re.I)
               and re.search(r"plan record|record of the plan gate", s, re.I)]
        self.assertEqual(bad, [], "skills/owner-gate/SKILL.md still leaves the plan record uncommitted")


# ---------------------------------------------------------------------------
# run-autonomy: After the plan gate the branch is pushed and a draft pull request is opened
# ---------------------------------------------------------------------------


class PushAndDraftAfterThePlanGate(GateCase):
    """Scenarios: The plan gate ends at step; The plan gate is off."""

    def test_after_the_outcome_the_session_pushes_and_opens_a_draft_pull_request(self):
        self.assertRule(r"plan gate", r"outcome", r"\bpush", r"draft pull request")

    def test_the_push_and_the_draft_follow_every_outcome_off_and_skipped_included(self):
        any_outcome = r"every outcome|any outcome|whatever (its|the) outcome"
        self.assertRule(r"\bdraft\b", r"`off`|" + any_outcome, r"`skipped`|" + any_outcome)


# ---------------------------------------------------------------------------
# run-autonomy: The plan gate answer is approve and build or approve and park
# plannotator-inbox: The verdict maps to the answers of the gate
# ---------------------------------------------------------------------------


class TheParkQuestionAtRun(GateCase):
    """Scenarios: A plain change at run; The owner answers approve and park at run; The owner
    does not answer the question; The owner parks at step; The plan gate at run carries the
    build-or-park question; The owner approves and parks."""

    def test_at_run_the_plan_gate_asks_approve_and_build_or_approve_and_park(self):
        self.assertRule(r"`run`", r"approve and build", r"approve and park")

    def test_the_guided_review_carries_the_build_or_park_question(self):
        self.assertRule(r"guided review", r"approve and build", r"approve and park")

    def test_an_unanswered_question_counts_as_approve_and_build(self):
        self.assertRule(r"unanswered|no answer|not answer|does not answer", r"approve and build")

    def test_approve_and_park_starts_no_build_at_every_value(self):
        self.assertRule(r"\bpark", r"starts? no build|no build", EVERY_VALUE)

    def test_the_answer_to_the_question_goes_with_the_verdict(self):
        self.assertRule(r"approve and park|build-or-park|build or park", r"\bverdict\b")

    def test_approve_and_park_records_the_result_approve(self):
        self.assertRule(r"\bpark", r"`approve`(?!-)")

    def test_guard_a_plan_gate_that_is_off_at_run_starts_the_build(self):
        # Guard of "The plan gate is off at run": the rule stays.
        self.assertRule(r"`run`", r"plan gate", r"\boff\b", r"starts the build")


# ---------------------------------------------------------------------------
# run-autonomy: The decisions of the owner stay with the owner (the push rule)
# ---------------------------------------------------------------------------


class ThePushCheckHasOneException(GateCase):
    """Done when: the push rule with its one exception."""

    PLAN_COMMITS = r"(nothing|no commit) but the plan commits|only the plan commits|except the plan commits"

    def test_the_push_check_lets_the_plan_commits_pass_before_the_result_gate(self):
        body = section(self.text(), "The push check")
        self.assertTrue(body, "skills/owner-gate/SKILL.md has no section `## The push check`")
        self.assertRule(self.PLAN_COMMITS, r"\bpush", r"result gate", text=body)

    def test_no_sentence_says_that_nothing_at_all_is_pushed_before_the_result_gate(self):
        bad = [s for s in sentences(self.text())
               if re.search(r"nothing is pushed|push nothing", s, re.I)
               and re.search(r"result gate", s, re.I)
               and not re.search(r"plan commit", s, re.I)]
        self.assertEqual(bad, [], "skills/owner-gate/SKILL.md still pushes nothing before the "
                         "result gate, with no exception for the plan commits")


# ---------------------------------------------------------------------------
# idea-stages-and-ledger, slice S9: the plan gate shows the least-confident choices first
# ---------------------------------------------------------------------------

LEAST = r"Least confident|least-confident"
OPENS = r"\bopens?\b|\bfirst\b|\btop\b|\bstarts?\b|\bbefore\b"
WHAT_IT_DOES = r"what the change does"


class ThePlanGateShowsTheLeastConfidentChoicesFirst(GateCase):
    """Scenarios A guided review of a plan and A summary in the chat (idea-phase, requirement The
    plan gate shows the least-confident choices first). The step Show the work of Apply a gate
    opens the overview of the guide, and the summary in the chat, with the section
    `## Least confident` of `decisions.md`. A short form is enough: one sentence may hold both."""

    def apply(self):
        body = section(self.text(), "Apply a gate")
        self.assertTrue(body, "skills/owner-gate/SKILL.md has no section `## Apply a gate`")
        return body

    def test_the_gate_shows_the_least_confident_section_of_the_decisions_file(self):
        self.assertRule(r"decisions\.md", LEAST, text=self.apply())

    def test_the_overview_of_the_guided_review_opens_with_the_least_confident_choices(self):
        # Scenario: A guided review of a plan.
        self.assertRule(LEAST, r"\boverview\b|\bguide\b", OPENS, text=self.apply())

    def test_the_summary_in_the_chat_opens_with_the_least_confident_choices(self):
        # Scenario: A summary in the chat.
        self.assertRule(LEAST, r"\bsummary\b", OPENS, text=self.apply())

    def test_the_least_confident_choices_stand_before_what_the_change_does(self):
        # Scenario: A summary in the chat: the choices come before what the change does.
        text = self.apply()
        least = what = -1
        for s in sentences(text):
            if not re.search(r"\bsummary\b", s, re.I):
                continue
            pos = text.find(s)
            m = re.search(LEAST, s, re.I)
            if m and least < 0:
                least = pos + m.start()
            m = re.search(WHAT_IT_DOES, s, re.I)
            if m and what < 0:
                what = pos + m.start()
        self.assertGreaterEqual(least, 0, "no sentence of the summary names the least-confident "
                                          "choices")
        self.assertGreaterEqual(what, 0, "no sentence of the summary says what the change does")
        self.assertLess(least, what, "the summary says what the change does before it names the "
                                     "least-confident choices")


# ---------------------------------------------------------------------------
# idea-seams-and-program-design, slice S8: the plan gate shows the critical behaviours and what no
# test proves, right after `## Least confident`; a mark that the owner corrects is written to the
# ledger as the owner's.
# ---------------------------------------------------------------------------

CRITICAL = r"Critical behaviours"
NOT_PROVEN = r"Not proven by a test"
OVERVIEW = r"\boverview\b|\bguide\b"


class ThePlanGateShowsTheCriticalBehaviours(GateCase):
    """Scenario A plan with two critical behaviours (idea-phase, requirement The plan gate shows the
    critical behaviours and what no test proves). The section Apply a gate names
    `## Critical behaviours`, each with its criterion, and `## Not proven by a test`, after
    `## Least confident`, in the overview of the guide and in the summary in the chat."""

    def apply(self):
        body = section(self.text(), "Apply a gate")
        self.assertTrue(body, "skills/owner-gate/SKILL.md has no section `## Apply a gate`")
        return body

    def test_the_overview_shows_each_critical_behaviour_with_its_criterion(self):
        self.assertRule(CRITICAL, r"\bcriterion\b", OVERVIEW, text=self.apply())

    def test_the_overview_shows_what_no_test_proves(self):
        self.assertRule(NOT_PROVEN, OVERVIEW, text=self.apply())

    def test_the_summary_in_the_chat_shows_both(self):
        self.assertRule(CRITICAL, r"\bsummary\b", text=self.apply())
        self.assertRule(NOT_PROVEN, r"\bsummary\b", text=self.apply())

    def test_the_critical_behaviours_stand_after_the_least_confident_choices(self):
        text = self.apply()
        least = re.search(LEAST, text, re.I)
        critical = re.search(CRITICAL, text, re.I)
        not_proven = re.search(NOT_PROVEN, text, re.I)
        self.assertTrue(least and critical and not_proven,
                        "Apply a gate does not name Least confident, Critical behaviours and Not "
                        "proven by a test")
        self.assertLess(least.start(), critical.start())
        self.assertLess(least.start(), not_proven.start())

    def test_the_critical_behaviours_stand_before_what_the_change_does(self):
        # Scenario: A plan with two critical behaviours: after the least-confident choices and
        # before it says what the change does. Either the text names them first, or one sentence
        # puts them before what the change does.
        text = self.apply()
        critical = re.search(CRITICAL, text, re.I)
        what = re.search(WHAT_IT_DOES, text, re.I)
        self.assertTrue(critical, "Apply a gate does not name the critical behaviours")
        before = has_sentence(text, CRITICAL, r"\bbefore\b", WHAT_IT_DOES)
        self.assertTrue(before or (what and critical.start() < what.start()),
                        "Apply a gate says what the change does before it shows the critical "
                        "behaviours")


class TheOwnerRemovesAMark(GateCase):
    """Scenario The owner removes a mark (idea-phase, requirement The plan gate shows the critical
    behaviours and what no test proves): a mark that the owner corrects is written with
    `critical drop` or `critical add` and `--by owner`, and the next plan commit holds the decisions
    file that the call printed."""

    def test_a_mark_that_the_owner_removes_is_dropped_with_by_owner(self):
        self.assertRule(r"critical drop", r"--by owner")

    def test_a_mark_that_the_owner_adds_is_added_with_by_owner(self):
        self.assertRule(r"critical add", r"--by owner")

    def test_the_drop_holds_the_reason_of_the_owner(self):
        self.assertRule(r"critical drop", r"\bowner'?s? (reason|why|word)|--why")

    def test_the_next_plan_commit_holds_the_printed_decisions_file(self):
        self.assertRule(r"plan commit", r"decisions\.md|decisions file", r"\bprint")


if __name__ == "__main__":
    unittest.main()
