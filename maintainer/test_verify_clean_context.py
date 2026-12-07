"""Tests for slice S9 of run-ladder: verify in a fresh sub-agent.

The seam is the text of skills/grilling/AUTONOMY.md, skills/verify/SKILL.md,
skills/slice-build/SKILL.md and skills/worker/SKILL.md, plus the locked sentences of
maintainer/check_tree.py (read, not run). No test runs a session. The live check by hand
belongs to verify.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item or a table row is a sentence of its own). A test
  looks for one sentence that holds every key pattern of its rule, case ignored. Removing that
  sentence turns the test red. A missing file reads as empty text.
- Values stand in backticks: `step`, `run`.
- A session or worker that built a change and starts verify starts one fresh sub-agent. Its
  brief names the change, the working branch and the verify command, and nothing of the build
  (no report, assumption or reasoning). The session shows the report word for word, runs the
  fix round, starts a new fresh sub-agent for the second pass, and applies the result gate itself.
- The text of AUTONOMY.md and of verify/SKILL.md both say how a session that built starts verify.
- skills/worker/SKILL.md holds no rule that runs verify in the worker's own session.
- slice-build/SKILL.md, After the last slice, keeps the sentence for `step`, adds one for a
  session that goes on by itself, and holds no exception for a worker. Both sentences are
  fixed phrases of maintainer/check_tree.py.
- No sentence of any skill tells a session to run verify in the session that built.
"""

import re
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
AUTONOMY = SKILLS / "grilling" / "AUTONOMY.md"
VERIFY = SKILLS / "verify" / "SKILL.md"
SLICE_BUILD = SKILLS / "slice-build" / "SKILL.md"
WORKER = SKILLS / "worker" / "SKILL.md"
SUB_AGENT = r"fresh sub-?agent"
NEGATION = re.compile(r"\b(not|never|no|none|nor|without)\b|n't", re.I)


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


class Case(unittest.TestCase):
    def assertRule(self, path, *patterns):
        self.assertTrue(
            has_sentence(read(path), *patterns),
            f"no sentence of {Path(path).relative_to(REPO_ROOT)} holds all of {patterns}",
        )


class BuildEndsAtRunCase(Case):
    # The build ends at run
    def test_at_run_a_fresh_sub_agent_runs_the_checks_and_writes_the_report(self):
        for path in (AUTONOMY, VERIFY):
            with self.subTest(path=path.name):
                self.assertRule(path, r"`run`|by itself", SUB_AGENT, r"\bchecks?\b", r"\breport\b", r"\bverify\b")

    def test_the_session_shows_the_report_word_for_word(self):
        for path in (AUTONOMY, VERIFY):
            with self.subTest(path=path.name):
                self.assertRule(path, r"\bsession\b", r"\bshows?\b", r"\breport\b", r"word for word")

    def test_the_session_changes_no_word_of_the_report_and_runs_no_check(self):
        for path in (AUTONOMY, VERIFY):
            with self.subTest(path=path.name):
                self.assertRule(path, r"\bsession\b", r"\bno word\b|changes? no word", r"\breport\b")
                self.assertRule(path, r"\bsession\b", r"\bruns? no\b|runs? none", r"\bchecks?\b")

    def test_the_brief_names_the_change_the_branch_and_the_verify_command(self):
        for path in (AUTONOMY, VERIFY):
            with self.subTest(path=path.name):
                self.assertRule(path, r"\bbrief\b", r"\bchange\b", r"working branch", r"verify command")

    def test_the_brief_holds_nothing_of_the_build(self):
        for path in (AUTONOMY, VERIFY):
            with self.subTest(path=path.name):
                self.assertRule(path, r"\bbrief\b", r"nothing of the build|no report|no assumption|no reasoning")


class WorkerStartsVerifyCase(Case):
    # A worker starts verify
    def test_a_worker_starts_a_fresh_sub_agent_and_runs_no_check_in_its_own_session(self):
        for path in (AUTONOMY, VERIFY):
            with self.subTest(path=path.name):
                self.assertRule(path, r"\bworker\b", SUB_AGENT, r"\bverify\b", r"\bno\b|none|never", r"own session")

    def test_worker_skill_holds_no_rule_that_runs_verify_in_its_own_session(self):
        text = read(WORKER)
        for s in sentences(text):
            if re.search(r"\bverify\b", s, re.I) and re.search(r"own session|this session|in the session", s, re.I):
                self.assertRegex(s, NEGATION, f"worker skill still runs verify in its own session: {s}")
        self.assertFalse(has_sentence(text, r"\bstarts?\b", r"\bverify\b", r"own session|this session"))
        self.assertFalse(has_sentence(text, r"\bverify\b", r"\bresult gate\b", r"own session|its thread"))


class FreshSessionCase(Case):
    # Verify in a session that did not build
    def test_a_fresh_session_runs_the_checks_itself(self):
        self.assertRule(VERIFY, r"fresh session|did not build|that did not", r"\bitself\b", r"\bchecks?\b")


class FaultCase(Case):
    # Verify finds a fault
    def test_a_finding_goes_to_the_fix_round_and_a_new_sub_agent_runs_the_second_pass(self):
        for path in (AUTONOMY, VERIFY):
            with self.subTest(path=path.name):
                self.assertRule(path, r"\bfix round\b", r"\bnew\b", SUB_AGENT, r"second pass")

    # Verify passes
    def test_no_finding_means_the_session_applies_the_result_gate_and_no_sub_agent_does(self):
        for path in (AUTONOMY, VERIFY):
            with self.subTest(path=path.name):
                self.assertRule(path, r"\bsession\b", r"result gate", r"\bitself\b|no sub-?agent")


class BuildEndsAtStepCase(Case):
    # The build ends at step
    def test_at_step_the_rule_names_verify_and_starts_no_sub_agent(self):
        self.assertRule(AUTONOMY, r"`step`", r"\bnames?\b|naming", r"\bverify\b", r"starts? no|no sub-?agent|no verify")

    def test_guard_the_build_names_the_verify_command_for_a_fresh_session(self):
        # Guard of The build ends at step: the sentence of the build before the change stays.
        self.assertRule(SLICE_BUILD, r"\bname\b", r"/idea-to-code:verify", r"fresh session")
        self.assertRule(SLICE_BUILD, r"do not start verify|starts? no verify")


class NoVerifyInTheBuildSessionCase(Case):
    def test_no_skill_tells_a_session_to_run_verify_in_the_session_that_built(self):
        offending = []
        for skill in sorted(SKILLS.rglob("*.md")):
            for s in sentences(read(skill)):
                if (
                    re.search(r"\b(start|starts|run|runs)\b", s, re.I)
                    and re.search(r"\bverify\b", s, re.I)
                    and re.search(r"\b(this|own|same|that built|build) session\b|in the session that (built|wrote)", s, re.I)
                    and not NEGATION.search(s)
                ):
                    offending.append(f"{skill.relative_to(REPO_ROOT)}: {s}")
        self.assertEqual(offending, [])

    def test_slice_build_names_no_exception_for_a_worker(self):
        text = read(SLICE_BUILD)
        self.assertFalse(has_sentence(text, r"idea-to-code:worker|worker", r"\bverify\b"))
        self.assertFalse(has_sentence(text, r"\bexception\b", r"\bverify\b|\bsession\b"))


class TreeCheckHoldsBothSentencesCase(Case):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(REPO_ROOT / "maintainer"))
        import check_tree  # noqa: E402

        cls.P = check_tree.P
        cls.rows = dict(check_tree.CHECK1)["skills/slice-build/SKILL.md"]
        cls.body = read(SLICE_BUILD)

    def verify_phrases(self):
        return [self.P[k] for k in self.rows if k in self.P and re.search(r"\bverify\b", self.P[k], re.I)
                and k != "LOCK-VERIFY" and k != "LEAD-PASS"]

    def test_the_tree_check_holds_the_sentence_for_step(self):
        self.assertTrue(
            any(re.search(r"/idea-to-code:verify", p) and re.search(r"fresh session", p) and re.search(r"do not start verify", p, re.I)
                for p in self.verify_phrases()),
            "no locked sentence names the verify command for a fresh session and starts no verify",
        )

    def test_the_tree_check_holds_the_sentence_for_a_session_that_goes_on_by_itself(self):
        self.assertTrue(
            any(re.search(SUB_AGENT, p, re.I) and re.search(r"by itself", p, re.I) and re.search(r"\bverify\b", p)
                for p in self.verify_phrases()),
            "no locked sentence of slice-build says that a session that goes on by itself starts a fresh sub-agent for verify",
        )

    def test_no_locked_sentence_keeps_the_exception_of_the_worker(self):
        for p in self.verify_phrases():
            self.assertNotRegex(p, r"(?i)\bworker\b|\bexception\b")

    def test_each_locked_verify_sentence_stands_in_the_skill(self):
        for p in self.verify_phrases():
            self.assertIn(p, self.body)


if __name__ == "__main__":
    unittest.main()
