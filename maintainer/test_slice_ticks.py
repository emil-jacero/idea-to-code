"""Tests for slice S3 of the change build-apply-lessons: ticks the CLI confirms, and no silent
narrowing.

The expected values come from the slice-build delta spec of the change (requirement No
specified behaviour is narrowed in silence, scenarios A task with no place in the report and The
second miss; requirement The CLI confirms the ticks before the code commit, scenario The CLI
cannot read a tick), the design decisions No silent narrowing, and a place for each task and The
CLI checks the ticks before the code commit, and the Done when line of S3: the text tests find
the ban on narrowing in the code-writer brief, the tick of a task only with its place, the one
retry and the stop, and the CLI check before the code commit with its one correction and its
stop.

The seam is the text of skills/slice-build/BRIEFS.md (the brief `## Code writer`),
skills/slice-build/SKILL.md (the section `### (g) Code commit` and the list of `## When a step
fails`) and skills/slice-build/FAILURES.md (its top-level bullets). No test runs a session.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence. A sentence ends at a full stop, a question or exclamation mark,
  or at the end of a line. A test looks for one sentence that holds every key pattern of its
  rule, case ignored. A missing file reads as empty text, so each test fails on its assertion.
- The ban on narrowing stands in the brief `## Code writer`, in one sentence that names
  dropping, narrowing and deferring; the list item or paragraph that holds it names the scope
  hand-back.
- The tick of a task only with its place, and the CLI check of the ticks, stand in step (g). The
  CLI check names the command `openspec instructions apply ... --json` after the first place of
  a tick in (g), and before the last place of the `idea-to-code:commit` skill in (g).
- The one retry and the stop of a task with no place stand in one top-level bullet of
  FAILURES.md, the one that names the place of a task in the report of the code writer.
- A test whose name starts with `test_guard_` holds before the change by design.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BRIEFS = REPO_ROOT / "skills" / "slice-build" / "BRIEFS.md"
SLICE_BUILD = REPO_ROOT / "skills" / "slice-build" / "SKILL.md"
FAILURES = REPO_ROOT / "skills" / "slice-build" / "FAILURES.md"

PLACE = r"\bplaces?\b|\bwhere\b"
REPORT = r"\breports?\b"
TICK = r"\btick"
# A tick that does not happen: "tick no box", "no box", "do not tick", "never tick".
NO_TICK = (r"\btick(s|ing)? no\b|\bno (task )?box(es)?\b|\b(do|does|did) not tick\b"
           r"|\bnever tick|\bwithout tick|\bnone of the (task )?box(es)?\b|\btick nothing\b")
FRESH_CODE_WRITER = r"\b(one|a) fresh code writer\b"
STOP = r"\bstops?\b|\bstopped\b"
APPLY_JSON = r"openspec instructions apply\b[^.\n]*--json"
DONE = r"`done`|\breads? done\b|\bas done\b|\bdone: ?true\b"
EACH_TASK = r"\b(each|every|all) (\w+ )?tasks?\b|\btasks? of the slice\b"
CORRECT = r"\bcorrect|\bfix|\brewrite|\bedit"
QUESTION = r"\bquestion\b|idea-to-code:grilling"
NO_COMMIT = (r"\bno (code )?commit\b|\b(do|does) not commit\b|\bcommit nothing\b"
             r"|\bwithout (a |the )?(code )?commit\b|\bnever commit|\bno code commit\b")


def read(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def section(text, heading_pattern):
    """The text from the first heading that matches to the next heading of the same or higher level."""
    lines = text.splitlines()
    start = level = None
    for i, line in enumerate(lines):
        m = re.match(r"(#+)\s+(.*)", line)
        if start is None:
            if m and re.search(heading_pattern, m.group(2), re.I):
                start, level = i, len(m.group(1))
        elif m and len(m.group(1)) <= level:
            return "\n".join(lines[start:i])
    return "\n".join(lines[start:]) if start is not None else ""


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


def blocks(text):
    """Each paragraph, list item or numbered step, with its continuation lines."""
    return [b for b in re.split(r"\n\s*\n|\n(?=\s*(?:- |\d+\. ))", text) if b.strip()]


def top_bullets(text):
    """Each top-level bullet of a Markdown list, with its continuation and nested lines."""
    return [m.group(0) for m in re.finditer(r"(?m)^- .*(?:\n(?!- |\n).*)*", text)]


def step_g():
    return section(read(SLICE_BUILD), r"^\(g\)")


def first(pattern, text):
    m = re.search(pattern, text, re.I)
    return m.start() if m else None


class TestNoSilentNarrowingInTheCodeWriterBrief(unittest.TestCase):
    """Requirement No specified behaviour is narrowed in silence: the code writer SHALL NOT drop,
    narrow or defer a task or a behaviour that the change specifies, to make the slice fit; such
    a need SHALL be a scope hand-back. Done when: the ban on narrowing in the code-writer brief."""

    def setUp(self):
        self.brief = section(read(BRIEFS), r"^Code writer$")

    def ban(self):
        return [b for b in blocks(self.brief)
                if has_sentence(b, r"\bdrop", r"\bnarrow", r"\bdefer")]

    def test_the_brief_forbids_dropping_narrowing_or_deferring_a_task(self):
        self.assertTrue(
            has_sentence(self.brief, r"\bdrop", r"\bnarrow", r"\bdefer",
                         r"\btasks?\b|\bbehaviou?rs?\b",
                         r"\bnever\b|\bnot\b|\bno\b|\bnor\b|\bforbid"),
            "no sentence of the code-writer brief forbids dropping, narrowing or deferring a "
            "task or a specified behaviour")

    def test_the_need_to_narrow_is_a_scope_hand_back(self):
        hits = [b for b in self.ban()
                if re.search(r"\bscope\b", b, re.I)
                and re.search(r"\bhand(s|ed|ing)?[- ](it )?back\b|\bhand-back\b", b, re.I)]
        self.assertTrue(hits, "the code-writer brief does not make the need to drop, narrow or "
                              "defer a task a scope hand-back, in the item that holds the ban")

    def test_guard_the_report_says_where_each_task_is_done(self):
        # Guard (requirement: the report of the code writer says, for each task of the slice,
        # where it is done). The report item holds before the change, and must stay.
        report = self.brief.split("\nReport:", 1)[1] if "\nReport:" in self.brief else ""
        hits = [b for b in top_bullets(report)
                if re.search(r"\beach task\b", b, re.I) and re.search(r"\bwhere\b", b, re.I)
                and re.search(r"\bdone\b", b, re.I)]
        self.assertTrue(hits, "no report item of the code-writer brief says where each task "
                              "is done")


class TestATaskWithNoPlaceInTheReport(unittest.TestCase):
    """Scenario A task with no place in the report: when the report of a code writer gives no
    place for task 2.3, the session ticks no box of the slice and starts one fresh code writer
    with the missing task. Done when: the tick of a task only with its place, the one retry."""

    def setUp(self):
        self.g = step_g()
        self.failures = read(FAILURES)
        self.bullets = [b for b in top_bullets(self.failures)
                        if re.search(r"\bplaces?\b", b, re.I) and re.search(REPORT, b, re.I)
                        and re.search(r"\btasks?\b", b, re.I)]

    def test_step_g_ticks_only_a_task_whose_place_the_report_gives(self):
        self.assertTrue(self.g, "skills/slice-build/SKILL.md has no step (g)")
        self.assertTrue(has_sentence(self.g, TICK, r"\bonly\b", PLACE, REPORT),
                        "no sentence of step (g) ticks only a task whose place the report of "
                        "the code writer gives")

    def test_step_g_no_longer_ticks_every_box_on_a_green_run_alone(self):
        # The rule before the change: "Tick every box of the slice's `tasks.md` section." A
        # sentence that ticks every box and names no place in the report is that old rule.
        old = [s for s in sentences(self.g)
               if re.search(r"\btick every box\b", s, re.I)
               and not re.search(PLACE, s, re.I)]
        self.assertTrue(self.g, "skills/slice-build/SKILL.md has no step (g)")
        self.assertEqual(old, [], "step (g) still ticks every box of the slice without the "
                                  "place of each task in the report")

    def test_a_task_with_no_place_ticks_no_box_of_the_slice(self):
        text = self.g + "\n" + "\n".join(self.bullets)
        self.assertTrue(
            has_sentence(text, NO_TICK, r"\bplaces?\b|\bmissing\b")
            or has_sentence(self.g, TICK, r"\bonly (when|if|once)\b",
                            r"\b(each|every|all)\b", PLACE),
            "neither step (g) nor FAILURES.md says that the session ticks no box of the slice "
            "while a task has no place in the report")

    def test_failures_holds_a_case_for_a_task_with_no_place(self):
        self.assertTrue(self.bullets, "no bullet of FAILURES.md names a task with no place in "
                                      "the report of the code writer")

    def test_a_task_with_no_place_goes_to_one_fresh_code_writer(self):
        hits = [b for b in self.bullets
                if has_sentence(b, FRESH_CODE_WRITER, r"\btasks?\b|\bmissing\b|\bplaces?\b")]
        self.assertTrue(hits, "the bullet of FAILURES.md for a task with no place does not "
                              "start one fresh code writer with the missing task")

    def test_the_session_reads_failures_for_a_task_with_no_place(self):
        # The session reads FAILURES.md only in the cases that When a step fails lists, or where
        # a step points at it.
        fails = section(read(SLICE_BUILD), r"^When a step fails$")
        listed = [b for b in top_bullets(fails)
                  if re.search(r"\bplaces?\b", b, re.I) and re.search(r"\btasks?\b", b, re.I)]
        pointed = has_sentence(self.g, r"FAILURES\.md|When a step fails", r"\bplaces?\b")
        self.assertTrue(listed or pointed,
                        "neither When a step fails nor step (g) sends the session to "
                        "FAILURES.md for a task with no place in the report")


class TestTheSecondMiss(unittest.TestCase):
    """Scenario The second miss: when the second code writer of the slice also gives no place
    for a task, the build stops with a question to the owner. Done when: the stop."""

    def setUp(self):
        self.failures = read(FAILURES)
        self.bullets = [b for b in top_bullets(self.failures)
                        if re.search(r"\bplaces?\b", b, re.I) and re.search(REPORT, b, re.I)
                        and re.search(r"\btasks?\b", b, re.I)]

    def test_a_second_miss_stops_the_build(self):
        hits = [b for b in self.bullets
                if has_sentence(b, r"\bsecond\b|\bagain\b|\balso\b", STOP)]
        self.assertTrue(hits, "the bullet of FAILURES.md for a task with no place does not "
                              "stop the build at a second miss")

    def test_guard_a_stop_of_failures_is_a_question_to_the_owner(self):
        # Guard: the stop of each default in FAILURES.md goes to the owner as one question.
        # It holds before the change, and the stop of a second miss relies on it.
        intro = self.failures.split("\n- ", 1)[0]
        self.assertTrue(has_sentence(intro, r"\bstop\b", r"\bowner\b", r"\bquestion\b"),
                        "the intro of FAILURES.md no longer puts a stop to the owner as a "
                        "question")


class TestTheCliCannotReadATick(unittest.TestCase):
    """Scenario The CLI cannot read a tick: when a ticked box of the slice is written in a form
    that the CLI does not read as done, the session corrects the box at its source line, checks
    again, and only then commits. Done when: the CLI check before the code commit with its one
    correction and its stop."""

    def setUp(self):
        self.g = step_g()

    def test_step_g_runs_the_apply_instructions_of_the_cli(self):
        self.assertTrue(re.search(APPLY_JSON, self.g, re.I),
                        "step (g) does not run `openspec instructions apply --change <change> "
                        "--json`")

    def test_the_cli_runs_in_a_shell_call_of_its_own(self):
        self.assertTrue(has_sentence(self.g, r"\bshell\b|\bbash\b",
                                     r"\bown\b|\balone\b|\bseparate\b|\bby itself\b"),
                        "step (g) does not run the CLI check in a shell call of its own")

    def test_the_check_runs_after_the_ticks_and_before_the_code_commit(self):
        tick = first(TICK, self.g)
        cli = first(APPLY_JSON, self.g)
        commits = [m.start() for m in re.finditer(r"idea-to-code:commit", self.g)]
        self.assertIsNotNone(cli, "step (g) does not name the CLI check")
        self.assertIsNotNone(tick, "step (g) does not tick the boxes")
        self.assertTrue(commits, "step (g) does not load the `idea-to-code:commit` skill")
        self.assertLess(tick, cli, "step (g) names the CLI check before the ticks")
        self.assertLess(cli, commits[-1], "step (g) names the CLI check after the code commit")

    def test_each_task_of_the_slice_must_read_done(self):
        self.assertTrue(has_sentence(self.g, DONE, EACH_TASK),
                        "no sentence of step (g) checks that each task of the slice reads "
                        "`done`")

    def test_a_box_is_corrected_at_its_source_path_and_line(self):
        self.assertTrue(has_sentence(self.g, r"`sourcePath`", r"`line`|\bline\b", CORRECT),
                        "no sentence of step (g) corrects the box at the `sourcePath` and "
                        "`line` that the CLI gives")

    def test_the_box_is_corrected_once_and_checked_again(self):
        self.assertTrue(has_sentence(self.g, r"\bonce\b", CORRECT),
                        "no sentence of step (g) corrects a box once")
        self.assertTrue(has_sentence(self.g, r"\bagain\b|\bre-?run\b|\bsecond check\b",
                                     r"\bcheck|\brun\b"),
                        "no sentence of step (g) checks the ticks again after the correction")

    def test_a_task_that_still_does_not_read_done_stops_the_build(self):
        self.assertTrue(has_sentence(self.g, STOP, DONE),
                        "no sentence of step (g) stops the build when a task still does not "
                        "read `done`")
        self.assertTrue(has_sentence(self.g, QUESTION),
                        "step (g) does not put the stop to the owner as a question")

    def test_the_stop_makes_no_code_commit(self):
        self.assertTrue(has_sentence(self.g, NO_COMMIT),
                        "step (g) does not say that the stop of the CLI check makes no code "
                        "commit")


if __name__ == "__main__":
    unittest.main()
