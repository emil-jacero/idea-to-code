"""Tests for slice S4 of the change build-apply-lessons: a design flaw goes back to the Idea phase.

The expected values come from the delta specs of the change: slice-build (requirements A writer
hands back a design flaw, The four cases of a design flaw and A design flaw stops the build),
idea-phase (A written or part-built change can be refined, A refine keeps the closed slices),
question-ledger (The idea command refines a written or part-built change) and run-autonomy (At
run a design-flaw stop goes back to Idea by itself); from the design decisions A design flaw is
a sixth hand-back, in four cases, A refine works on a part-built change, A Refine-Of trailer
voids the old tests of an open slice and At run the refine and the resumed build start by
themselves; and from the Done when line of S4: the text tests find the six hand-back kinds with
the four cases of a flaw, the stop of the build, the refine of a part-built change that keeps
the closed slices, the `Refine-Of` trailer that Resume reads, and the refine that starts by
itself at `run`.

The seam is the text of skills/slice-build/ (BRIEFS.md, SKILL.md, FAILURES.md, CHECKS.md),
skills/idea/ (SKILL.md, WRITE.md) and skills/grilling/AUTONOMY.md, plus the Refine entry of
GLOSSARY.md (task 4.5). No test runs a session.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence. A sentence ends at a full stop, a question or exclamation mark,
  or at the end of a line (a list item is a sentence of its own). A test looks for one sentence
  that holds every key pattern of its rule, case ignored. A missing file reads as empty text, so
  each test fails on its assertion.
- The words `design flaw` name the sixth kind of hand-back. The Rules for both writers of
  BRIEFS.md name the six kinds in one sentence, and each sentence of BRIEFS.md or of
  skills/slice-build/SKILL.md that says a writer hands back "only" for some kinds names the
  design flaw too. The four cases stand in a `##` section of BRIEFS.md that names the design
  flaw.
- The stop on a design flaw stands in one top-level bullet of FAILURES.md that names the design
  flaw, and the list of When a step fails in skills/slice-build/SKILL.md names the design flaw.
- The refine of a part-built change stands in the section `## A written change` of
  skills/idea/SKILL.md. A closed slice is a slice whose code commit exists.
- The trailer of the refine's plan commit is `Refine-Of: S<n>`. Resume in CHECKS.md reads it with
  git's trailer format, in a command line that names `trailers` and `Refine-Of`.
- The rules of the autonomy stand in skills/grilling/AUTONOMY.md.
- A test whose name starts with `test_guard_` holds before the change by design.
- Slice S7 of idea-stages-and-ledger (slice-build, requirement The entry of a design flaw names
  its parent): the bullet of FAILURES.md for a design flaw runs `ledger.py ask` with
  `--opened-by`, naming as the parent the decision of the plan that the flaw puts in question, or
  the idea (`--opened-by idea`) when the flaw names no decision.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SLICE_BUILD_DIR = REPO_ROOT / "skills" / "slice-build"
BRIEFS = SLICE_BUILD_DIR / "BRIEFS.md"
SLICE_BUILD = SLICE_BUILD_DIR / "SKILL.md"
FAILURES = SLICE_BUILD_DIR / "FAILURES.md"
CHECKS = SLICE_BUILD_DIR / "CHECKS.md"
IDEA = REPO_ROOT / "skills" / "idea" / "SKILL.md"
WRITE = REPO_ROOT / "skills" / "idea" / "WRITE.md"
AUTONOMY = REPO_ROOT / "skills" / "grilling" / "AUTONOMY.md"
GLOSSARY = REPO_ROOT / "GLOSSARY.md"

FLAW = r"\bdesign[- ]flaws?\b"
ANY_FLAW = r"\bflaws?\b"
IDEA_CHANGE = r"/idea-to-code:idea <(change|name)>"
STOPPED = r"`stopped`"
REFINE = r"\brefine"
REFINE_OF = r"`?Refine-Of"
TESTS_COMMIT = r"\btests commits?\b|\bcommitted tests\b"
CLOSED = r"\bclosed\b"
OPEN_SLICE = r"\bopen slices?\b|\bslices? (that|which) (is|are) (still )?open\b"
KEEP = r"\bkeeps?\b|\bleaves?\b|\bstays?\b|\bas (it is|they are)\b|\bunchanged\b"
BY_ITSELF = r"by itself|no word of the owner|without the owner"
AT_RUN = r"`run`|\bat run\b"
AT_STEP = r"`step`|\bat step\b"
# The five owner kinds of the Rules for both writers.
FIVE_KINDS = (r"\bscope\b", r"\bpublic contract\b", r"\bbreaking change\b",
              r"\bsecurity trade-?off\b", r"\bnew dependency\b")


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


def h2_sections(text):
    """Each `## ` section of a Markdown text, with its heading."""
    return [m.group(0) for m in re.finditer(r"(?ms)^## .*?(?=^## |\Z)", text)]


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


def top_bullets(text):
    """Each top-level bullet of a Markdown list, with its continuation and nested lines."""
    return [m.group(0) for m in re.finditer(r"(?m)^- .*(?:\n(?!- |\n).*)*", text)]


def inputs(brief):
    """The bullets of the list under the line "Inputs:" of a brief, each with its continuation."""
    lines = brief.splitlines()
    start = next((i for i, line in enumerate(lines) if line.strip() == "Inputs:"), None)
    if start is None:
        return []
    bullets = []
    for line in lines[start + 1:]:
        if line.startswith("- "):
            bullets.append(line)
        elif line.startswith("  ") and bullets:
            bullets[-1] += " " + line.strip()
        elif line.strip() and bullets:
            break
    return bullets


class TextCase(unittest.TestCase):

    def assertRule(self, text, name, *patterns):
        self.assertTrue(has_sentence(text, *patterns),
                        f"no sentence of {name} holds all of {patterns}")


# ---------------------------------------------------------------------------
# slice-build: A writer hands back a design flaw; The four cases of a design flaw
# ---------------------------------------------------------------------------


class TheSixHandBackKinds(TextCase):
    """Requirement A writer hands back a design flaw: a sixth kind of hand-back beside scope, a
    public contract, a breaking change, a security trade-off and a new dependency. Done when:
    the six hand-back kinds."""

    def setUp(self):
        self.rules = section(read(BRIEFS), r"^Rules for both writers$")

    def test_the_rules_for_both_writers_name_the_six_kinds(self):
        self.assertTrue(self.rules, "BRIEFS.md has no section Rules for both writers")
        self.assertRule(self.rules, "the Rules for both writers of BRIEFS.md",
                        *FIVE_KINDS, FLAW)

    def test_a_design_flaw_is_handed_back(self):
        self.assertRule(self.rules, "the Rules for both writers of BRIEFS.md",
                        FLAW, r"\bhand(s|ed|ing)?[- ](it |them )?back\b|\bhand-backs?\b")

    def test_no_sentence_limits_the_hand_back_to_the_five_kinds(self):
        # A sentence that says a writer hands back "only" for some kinds, and leaves the design
        # flaw out, still holds the rule from before the change.
        text = read(BRIEFS) + "\n" + read(SLICE_BUILD)
        only = [s for s in sentences(text)
                if re.search(r"\bhand(s)? (it )?back only\b|\bonly for a decision\b", s, re.I)]
        self.assertTrue(only, "neither BRIEFS.md nor skills/slice-build/SKILL.md says for which "
                              "kinds alone a writer hands back")
        stale = [s for s in only if not re.search(FLAW, s, re.I)]
        self.assertEqual(stale, [], "a sentence limits the hand-back of a writer to kinds that "
                                    "leave out the design flaw")

    def test_a_design_flaw_is_never_recorded_as_an_assumption(self):
        self.assertRule(read(BRIEFS), "BRIEFS.md",
                        FLAW, r"\bassumptions?\b",
                        r"\bnever\b|\bnot\b|\bno\b|\bnor\b|\binstead of\b|\bin place of\b")


class TheFourCasesOfADesignFlaw(TextCase):
    """Requirement The four cases of a design flaw: the Seam of the slice does not exist or
    cannot hold its tests; two requirements or scenarios contradict each other; a task cannot be
    done without a change of a requirement; the slice needs code that a later slice delivers.
    Done when: the four cases of a flaw."""

    def setUp(self):
        self.text = "\n".join(s for s in h2_sections(read(BRIEFS)) if re.search(FLAW, s, re.I))

    def test_the_seam_does_not_exist_or_cannot_hold_the_tests(self):
        self.assertRule(self.text, "the sections of BRIEFS.md that name the design flaw",
                        r"\bseam\b",
                        r"\b(does not|doesn't|do not|not) exist\b|\bcannot hold\b|\bcan't hold\b")

    def test_two_requirements_or_scenarios_contradict(self):
        self.assertRule(self.text, "the sections of BRIEFS.md that name the design flaw",
                        r"\bcontradict", r"\brequirements?\b|\bscenarios?\b")

    def test_a_task_needs_a_change_of_a_requirement(self):
        self.assertRule(self.text, "the sections of BRIEFS.md that name the design flaw",
                        r"\btasks?\b", r"\brequirements?\b", r"\bchang",
                        r"\bcannot\b|\bcan't\b|\bwithout\b|\bonly (with|by|after)\b|\bneeds?\b")

    def test_the_slice_needs_code_that_a_later_slice_delivers(self):
        self.assertRule(self.text, "the sections of BRIEFS.md that name the design flaw",
                        r"\bcode\b", r"\blater slice\b|\bslice after\b|\bnext slice\b",
                        r"\bneeds?\b|\bdelivers?\b|\brequires?\b|\bonly with\b")


class TheSeamDoesNotExist(TextCase):
    """Scenario The seam does not exist: a test writer finds that the Seam of its slice names an
    interface that the repo does not hold and the slice does not create; the writer stops and
    hands back the flaw with a drafted question, and writes no test."""

    def test_the_flaw_is_handed_back_with_a_drafted_question(self):
        rules = section(read(BRIEFS), r"^Rules for both writers$")
        hits = [b for b in top_bullets(rules)
                if re.search(FLAW, b, re.I) and re.search(r"\bquestion\b", b, re.I)
                and re.search(r"\bdraft", b, re.I)]
        self.assertTrue(hits, "no rule for both writers hands back the design flaw with the "
                              "question drafted")

    def test_a_writer_that_hands_back_a_flaw_writes_no_test(self):
        self.assertRule(read(BRIEFS), "BRIEFS.md",
                        ANY_FLAW,
                        r"\bno (further |more |new )?tests?\b|\bwrites? nothing\b"
                        r"|\bno test and no code\b|\bnot write\b")


class TwoScenariosContradict(TextCase):
    """Scenario Two scenarios contradict: a code writer finds that two scenarios of the change
    ask for opposite results on the same input; the writer stops and hands back the flaw, and
    its report lists no assumption for it. The case is tested in TheFourCasesOfADesignFlaw, the
    report in TheSixHandBackKinds."""

    def test_the_code_writer_brief_reaches_the_rule_of_the_design_flaw(self):
        # The Rules for both writers are appended to each brief; the design flaw must stand
        # there, so that the code writer gets it too.
        rules = section(read(BRIEFS), r"^Rules for both writers$")
        self.assertTrue(re.search(FLAW, rules, re.I),
                        "the Rules for both writers, appended to the code-writer brief, do not "
                        "name the design flaw")


class ASliceNeedsLaterCode(TextCase):
    """Scenario A slice needs later code: the code writer of S2 finds that its tests can pass
    only with code that S3 delivers; the writer hands back a design flaw, and writes no code of
    S3. The case is tested in TheFourCasesOfADesignFlaw."""

    def test_guard_the_code_writer_adds_nothing_for_a_later_slice(self):
        # Guard: step 1 of the code-writer brief already forbids code for a later slice, and
        # the scenario relies on it.
        brief = section(read(BRIEFS), r"^Code writer$")
        self.assertRule(brief, "the code-writer brief",
                        r"\bnothing\b|\bno code\b", r"\blater slice\b")


# ---------------------------------------------------------------------------
# slice-build: A design flaw stops the build
# ---------------------------------------------------------------------------


class AFlawInTheSecondSlice(TextCase):
    """Scenario A flaw in the second slice: the code writer of S2 hands back a design flaw after
    S1 is closed; the build stops with the event `stopped` and names `/idea-to-code:idea
    <change>`, and the tests commit and the code commit of S1 stay on the branch. Done when: the
    stop of the build."""

    def setUp(self):
        self.bullets = [b for b in top_bullets(read(FAILURES)) if re.search(FLAW, b, re.I)]
        self.bullet = "\n".join(self.bullets)

    def test_failures_holds_a_case_for_a_design_flaw(self):
        self.assertTrue(self.bullets, "no bullet of FAILURES.md names a design flaw")

    def test_the_flaw_stops_the_build_with_the_event_stopped(self):
        self.assertRule(self.bullet, "the bullet of FAILURES.md for a design flaw", STOPPED)

    def test_the_stop_names_the_idea_command_of_the_change(self):
        self.assertRule(self.bullet, "the bullet of FAILURES.md for a design flaw", IDEA_CHANGE)

    def test_the_note_of_the_event_names_the_flaw(self):
        self.assertRule(self.bullet, "the bullet of FAILURES.md for a design flaw",
                        r"\bnote\b", ANY_FLAW)

    def test_no_further_test_or_code_is_written(self):
        self.assertRule(self.bullet, "the bullet of FAILURES.md for a design flaw",
                        r"\bno (further|more|other|new) (tests?|code|slices?|writers?|sub-agents?)\b"
                        r"|\bno test and no code\b"
                        r"|\bstarts? no (further |other |new )?(writer|slice|sub-agent)")

    def test_each_closed_slice_keeps_its_commits(self):
        self.assertRule(self.bullet, "the bullet of FAILURES.md for a design flaw",
                        r"\bclosed\b|\bslices? before\b|\bearlier slices?\b",
                        r"\bcommits?\b",
                        KEEP + r"|\breverts? (no|nothing)\b|\bno revert")

    def test_the_session_reads_failures_on_a_design_flaw(self):
        fails = section(read(SLICE_BUILD), r"^When a step fails$")
        listed = [b for b in top_bullets(fails) if re.search(FLAW, b, re.I)]
        self.assertTrue(listed, "the list of When a step fails in skills/slice-build/SKILL.md "
                                "does not name a design flaw")


# ---------------------------------------------------------------------------
# idea-phase: A written or part-built change can be refined; A refine keeps the closed slices
# question-ledger: The idea command refines a written or part-built change
# ---------------------------------------------------------------------------


class APartBuiltChangeIsRefined(TextCase):
    """Requirements A written or part-built change can be refined (idea-phase) and The idea
    command refines a written or part-built change (question-ledger): the refine also runs when
    the build has closed slices, after tests of the change are committed; the fix round stays
    the road for a finding of verify. Done when: the refine of a part-built change. Scenario A
    parked change is refined keeps its text: its tests in maintainer/test_idea_skill.py
    (AParkedChangeIsRefined) stay as guards."""

    def setUp(self):
        self.written = section(read(IDEA), r"^A written change$")

    def test_the_refine_runs_on_a_part_built_change(self):
        self.assertTrue(self.written, "skills/idea/SKILL.md has no section A written change")
        self.assertRule(self.written, "A written change of skills/idea/SKILL.md",
                        REFINE + r"|\bwritten change\b",
                        r"\bpart-built\b|\bclosed slices?\b|" + TESTS_COMMIT + r"|\bcode commits?\b",
                        r"\balso\b|\beven\b|\bafter\b")

    def test_the_refine_no_longer_ends_at_the_first_tests_commit(self):
        # The rule before the change: "The refine holds only while the branch has no tests
        # commit: the build's first tests commit ends it. On a tests commit, the session writes
        # nothing, does not refine, and names the fix round."
        text = read(IDEA) + "\n" + read(WRITE)
        old = [s for s in sentences(text)
               if re.search(TESTS_COMMIT + r"|\btests? commit\b", s, re.I)
               and re.search(r"\bends? it\b|\bholds only\b|\bonly while\b|\bdoes not refine\b"
                             r"|\bwrites? nothing\b|\bno refine\b", s, re.I)]
        self.assertEqual(old, [], "the idea skill still ends the refine at the first tests "
                                  "commit of the build")

    def test_the_fix_round_stays_the_road_for_a_finding_of_verify(self):
        self.assertRule(read(IDEA), "skills/idea/SKILL.md",
                        r"\bfix round\b", r"\bverify\b", r"\bfindings?\b")


class ADesignFlawInTheSecondSlice(TextCase):
    """Scenario A design flaw in the second slice (idea-phase): the build stopped on a design
    flaw in S2, with S1 closed, and the refine runs; it asks about the flaw only, rewrites S2
    and the slices after it, and leaves the block, the tasks and the commits of S1 as they are;
    after the plan gate, the build resumes at S2. Done when: the refine that keeps the closed
    slices."""

    def setUp(self):
        self.written = section(read(IDEA), r"^A written change$")

    def test_a_closed_slice_is_a_slice_whose_code_commit_exists(self):
        self.assertRule(self.written, "A written change of skills/idea/SKILL.md",
                        CLOSED, r"\bcode commits?\b")

    def test_the_refine_keeps_the_block_the_tasks_and_the_commits_of_a_closed_slice(self):
        self.assertRule(self.written, "A written change of skills/idea/SKILL.md",
                        CLOSED, r"\bblocks?\b", r"\btasks?\b", r"\bcommits?\b", KEEP)

    def test_the_refine_rewrites_only_the_open_slices(self):
        self.assertRule(self.written, "A written change of skills/idea/SKILL.md",
                        OPEN_SLICE, r"\brewrit")

    def test_the_build_resumes_at_the_first_open_slice(self):
        # The design: the build then resumes at the first open slice. Resume of CHECKS.md starts
        # a voided slice at (a); the skip of a built slice already stands in Per slice.
        resume = section(read(CHECKS), r"^Resume$")
        self.assertRule(resume, "Resume of CHECKS.md",
                        r"\(a\)", REFINE_OF + r"|\bvoid\b|\brefine")


class TheFlawTouchesAClosedSlice(TextCase):
    """Scenario The flaw touches a closed slice (idea-phase): when the answer to the flaw changes
    the behaviour that closed slice S1 delivered, the refine adds a fix slice for it, and S1
    keeps its block and its tasks."""

    def test_a_change_that_a_closed_slice_needs_is_a_new_fix_slice(self):
        self.assertRule(section(read(IDEA), r"^A written change$"),
                        "A written change of skills/idea/SKILL.md",
                        r"\bfix slice\b", CLOSED)


# ---------------------------------------------------------------------------
# The Refine-Of trailer (design: A Refine-Of trailer voids the old tests of an open slice)
# ---------------------------------------------------------------------------


class TheRefineOfTrailer(TextCase):
    """Requirement A refine keeps the closed slices: the build writes the tests of a rewritten
    open slice again, also when that slice has a tests commit from before the refine. The design
    puts the trailer `Refine-Of: S<n>` on the refine's plan commit, and Resume treats each tests
    commit of an open slice below the newest `Refine-Of` commit as void. Done when: the
    `Refine-Of` trailer that Resume reads."""

    def test_the_plan_commit_of_a_refine_carries_the_trailer(self):
        text = read(IDEA) + "\n" + read(WRITE)
        self.assertRule(text, "the idea skill", REFINE_OF, r"\bplan commit\b|\bcommit\b",
                        r"\btrailer\b|--trailer")

    def test_the_trailer_names_the_slice_where_the_flaw_stopped_the_build(self):
        text = read(IDEA) + "\n" + read(WRITE)
        self.assertTrue(re.search(r"Refine-Of: S<n>", text)
                        or has_sentence(text, REFINE_OF, r"\bslice\b", r"\bflaw\b|\bstop"),
                        "the idea skill does not give the trailer the slice where the flaw "
                        "stopped the build: `Refine-Of: S<n>`")

    def test_the_write_stage_carries_the_trailer_on_the_commit_of_a_refine(self):
        self.assertRule(read(WRITE), "skills/idea/WRITE.md", REFINE_OF, r"\bcommit|--trailer")

    def test_resume_reads_the_trailer_with_the_trailer_format_of_git(self):
        resume = section(read(CHECKS), r"^Resume$")
        lines = [line for line in resume.splitlines()
                 if "trailers" in line and "Refine-Of" in line]
        self.assertTrue(lines, "Resume of CHECKS.md reads no `Refine-Of` trailer with git's "
                               "trailer format")

    def test_guard_resume_never_searches_the_message_text(self):
        # Guard: Resume reads trailers only, and the Refine-Of trailer relies on it.
        resume = section(read(CHECKS), r"^Resume$")
        self.assertRule(resume, "Resume of CHECKS.md",
                        r"\btrailer", r"\bnever\b", r"\bmessage text\b")

    def test_a_tests_commit_below_the_newest_refine_commit_is_void(self):
        resume = section(read(CHECKS), r"^Resume$")
        self.assertRule(resume, "Resume of CHECKS.md",
                        TESTS_COMMIT, REFINE_OF,
                        r"\bvoid\b|\bignores?\b|\bno longer count|\bdoes not count\b")

    def test_the_test_writer_gets_the_old_test_paths_to_replace_or_delete(self):
        # An input of the test-writer brief, for a slice whose tests commit the refine voided.
        bullets = inputs(section(read(BRIEFS), r"^Test writer$"))
        hits = [b for b in bullets
                if has_sentence(b, r"\bold\b|\bvoid\b", r"\btests?\b|\btest paths?\b",
                                r"\breplace|\bdelet")
                and re.search(REFINE + r"|Refine-Of|\bvoid\b", b, re.I)]
        self.assertTrue(hits, "no input of the test-writer brief gives the old test paths of a "
                              "slice that a refine voided, to replace or delete")


# ---------------------------------------------------------------------------
# question-ledger: A refine after a design-flaw stop
# ---------------------------------------------------------------------------


class ARefineAfterADesignFlawStop(TextCase):
    """Scenario A refine after a design-flaw stop (question-ledger): the build stopped on a
    design flaw after its first tests commit, and the owner starts `/idea-to-code:idea
    <change>`; the grill holds an open entry for the flaw, read from the ledger in the change
    folder. Scenario A refine after a changed claim keeps its text: its tests in
    maintainer/test_idea_skill.py (AParkedChangeIsRefined) stay as guards."""

    def test_the_flaw_is_an_open_entry_of_the_ledger_in_the_change_folder(self):
        text = "\n".join(read(p) for p in (IDEA, FAILURES, SLICE_BUILD))
        self.assertRule(text, "the idea skill or the slice-build skill",
                        ANY_FLAW, r"\bentry\b|\bledger\b|questions\.yaml|`ledger\.py ask`")


# ---------------------------------------------------------------------------
# run-autonomy: At run a design-flaw stop goes back to Idea by itself
# ---------------------------------------------------------------------------


class AFlawAtRun(TextCase):
    """Scenario A flaw at run: the build stops on a design flaw in a run whose autonomy is
    `run`; the session starts the refine with no word of the owner, and asks the owner about the
    flaw. Done when: the refine that starts by itself at `run`."""

    def setUp(self):
        self.text = read(AUTONOMY)
        self.at_run = section(self.text, r"^At run$")

    def test_at_run_the_session_starts_the_refine_by_itself(self):
        self.assertRule(self.at_run, "At run of AUTONOMY.md",
                        AT_RUN, ANY_FLAW, REFINE, BY_ITSELF)

    def test_the_grill_of_the_refine_still_asks_the_owner(self):
        self.assertRule(self.text, "skills/grilling/AUTONOMY.md",
                        r"\bgrill\b", r"\bowner\b", r"\bquestions?\b|\basks?\b|\bwaits?\b")

    def test_after_the_plan_gate_the_session_resumes_the_build_by_itself(self):
        self.assertRule(self.at_run, "At run of AUTONOMY.md",
                        r"\bplan gate\b", r"\bbuild\b", REFINE + r"|\bflaw\b|\bresumes?\b",
                        BY_ITSELF)


class AFlawAtStep(TextCase):
    """Scenario A flaw at step: the build stops on a design flaw in a run whose autonomy is
    `step`; the session names `/idea-to-code:idea <change>` and starts nothing."""

    def test_at_step_the_session_names_the_idea_command_of_the_change(self):
        self.assertRule(read(AUTONOMY), "skills/grilling/AUTONOMY.md",
                        AT_STEP, ANY_FLAW, IDEA_CHANGE)

    def test_at_step_the_session_starts_nothing(self):
        self.assertRule(read(AUTONOMY), "skills/grilling/AUTONOMY.md",
                        AT_STEP, ANY_FLAW,
                        r"\bstops?\b|\bstarts? (nothing|no)\b|\bends?\b")


# ---------------------------------------------------------------------------
# run-autonomy (MODIFIED): After the plan gate the branch is pushed and a draft pull request is
# opened; scenario The plan gate of a refine on a part-built change (fix round after verify)
# ---------------------------------------------------------------------------

GATE = REPO_ROOT / "skills" / "owner-gate" / "SKILL.md"
PART_BUILT = r"\bpart-built\b|\bclosed slices?\b|\bcode commits?\b"
PUSH_NOTHING = (r"\bpush(es)? nothing\b|\bnothing is pushed\b|\bno push\b|\b(does|do) not push\b"
                r"|\bnot pushed\b|\bpushes no\b")
NO_PR = (r"\bno (second |new |other |further )?(draft )?pull request\b|\b(does|do) not open\b"
         r"|\bopens? no\b")
SHIP_AFTER = r"\bShip\b|\bresult gate\b"
DRAFT_STAYS = r"\bexisting draft\b|\bdraft\b.*\b(stays|waits)\b|\bfirst plan gate\b"
# The build resumes; not the section Resume of CHECKS.md.
BUILD_RESUMES = r"\bthe build\b[^.:;]*\bresum|\bresum\w* the build\b"
# A sentence that belongs to the rule of the refine's plan gate, beside its own key pattern.
REFINE_GATE_CUE = "|".join((PART_BUILT, PUSH_NOTHING, NO_PR, SHIP_AFTER, DRAFT_STAYS))


IDEA_DOC = REPO_ROOT / "docs" / "reference" / "idea.md"
SHIP_DOC = REPO_ROOT / "docs" / "reference" / "ship.md"
CODE_COMMIT = r"\bcode commits?\b"
OWNER_GATE = r"owner-gate"
PUSH_AND_DRAFT = r"\bPush and draft\b|#push-and-draft\b"
# A sentence about the refine of a part-built change, or the plan gate of a refine.
REFINE_CUE = r"\bpart-built\b|\brefine"
# The narrow condition that the owner's answer removed.
CLOSED_SLICE_CONDITION = r"\bcode commits? of (a|the|each|one) closed slices?\b"
NO_PUSH_RULE = "|".join((PUSH_NOTHING, NO_PR, r"\bpart-built\b"))


def blocks(text):
    """Each paragraph or list item of a Markdown text, its wrapped lines joined by a space."""
    out = []
    joinable = False
    for line in text.splitlines():
        bare = line.strip()
        if not bare or bare.startswith(("#", "|", "```")):
            joinable = False
            if bare:
                out.append(bare)
            continue
        new_item = re.match(r"(?:[-*+]|\d+\.)\s", bare) or bare.startswith(">")
        if joinable and not new_item:
            out[-1] += " " + bare
        else:
            out.append(bare)
        joinable = True
    return out


class ThePlanGateOfARefineOnAPartBuiltChange(TextCase):
    """Scenario The plan gate of a refine on a part-built change (run-autonomy, MODIFIED
    requirement After the plan gate the branch is pushed and a draft pull request is opened):
    WHEN the plan gate of a refine has its outcome, and the branch holds a tests commit or a code
    commit, THEN the session pushes nothing and opens no pull request, and the build resumes, AND
    the remote branch still holds only the plan commits of the first plan gate.

    One home (the owner's answer to the verify finding): the rule stands once, in the section
    Push and draft of skills/owner-gate/SKILL.md, and its condition is the broad one, a tests
    commit or a code commit on the branch. A sentence of the rule names the part-built change (or
    a closed slice, or a code commit); a sentence of Push and draft with "push nothing" names a
    tests commit, or names the part-built change while another sentence of Push and draft defines
    it by a tests commit and a code commit. In skills/owner-gate/SKILL.md, a sentence with "push
    nothing" and "result gate" also names the plan commits, or the push check test of
    maintainer/test_owner_gate_skill.py turns red.

    The four other texts point to that section instead of restating the rule: the section A
    written change of skills/idea/SKILL.md (The road or the part-built bullet), the section After
    the plan gate of skills/grilling/AUTONOMY.md, docs/reference/idea.md and docs/reference/ship.md.
    A pointer is one sentence that names the part-built change or the refine (its plan gate) and
    Push and draft (the words, or the anchor #push-and-draft of a link), in a paragraph or list
    item that names owner-gate (the skill `idea-to-code:owner-gate`, or a link to
    skills/owner-gate/SKILL.md). Wrapped lines of a paragraph or a list item join into one line
    before the split into sentences. None of the five texts holds "code commit of a closed slice"
    in a sentence of the no-push rule."""

    def setUp(self):
        gate = read(GATE)
        self.push_and_draft = section(gate, r"^Push and draft$")
        self.gate = self.push_and_draft + "\n" + section(gate, r"^The push check$")

    GATE_NAME = "Push and draft or The push check of skills/owner-gate/SKILL.md"
    LEFT_TO_SHIP_CUE = "|".join((PART_BUILT, REFINE, DRAFT_STAYS))

    def assertBroadCondition(self, commit, label):
        text = self.push_and_draft
        stated = has_sentence(text, PUSH_NOTHING, commit)
        defined = (has_sentence(text, PUSH_NOTHING, r"\bpart-built\b")
                   and has_sentence(text, r"\bpart-built\b", TESTS_COMMIT, CODE_COMMIT))
        self.assertTrue(stated or defined,
                        "no sentence of Push and draft of skills/owner-gate/SKILL.md holds the "
                        f"no-push rule for a branch with {label}, and no sentence there defines "
                        "the part-built change by a tests commit and a code commit")

    def assertPointer(self, text, name):
        found = any(re.search(OWNER_GATE, block, re.I) and has_sentence(block, REFINE_CUE,
                                                                          PUSH_AND_DRAFT)
                    for block in blocks(text))
        self.assertTrue(found, f"no sentence of {name} names the part-built refine and Push and "
                        "draft of the idea-to-code:owner-gate skill")

    # The owner gate: the one home of the rule

    def test_the_owner_gate_pushes_nothing_after_the_plan_gate_of_a_part_built_refine(self):
        self.assertRule(self.gate, self.GATE_NAME, PART_BUILT, PUSH_NOTHING)

    def test_the_owner_gate_opens_no_pull_request_after_the_plan_gate_of_a_part_built_refine(self):
        self.assertRule(self.gate, self.GATE_NAME, PART_BUILT, NO_PR)

    def test_the_owner_gate_resumes_the_build_after_the_plan_gate_of_a_part_built_refine(self):
        self.assertRule(self.gate, self.GATE_NAME, BUILD_RESUMES, REFINE_GATE_CUE)

    def test_the_owner_gate_leaves_the_push_of_a_part_built_refine_to_ship(self):
        self.assertRule(self.gate, self.GATE_NAME, self.LEFT_TO_SHIP_CUE, SHIP_AFTER, r"\bpush")

    def test_the_owner_gate_pushes_nothing_when_the_branch_holds_a_tests_commit(self):
        # A flaw handed back after the tests commit of S1, with no closed slice, pushes nothing.
        self.assertBroadCondition(TESTS_COMMIT, "a tests commit")

    def test_guard_the_owner_gate_pushes_nothing_when_the_branch_holds_a_code_commit(self):
        self.assertBroadCondition(CODE_COMMIT, "a code commit")

    # The pointers to Push and draft

    def test_the_idea_text_points_to_push_and_draft_for_a_part_built_refine(self):
        self.assertPointer(section(read(IDEA), r"^A written change$"),
                           "A written change of skills/idea/SKILL.md")

    def test_the_autonomy_points_to_push_and_draft_for_a_part_built_refine(self):
        self.assertPointer(section(read(AUTONOMY), r"^After the plan gate$"),
                           "After the plan gate of skills/grilling/AUTONOMY.md")

    def test_the_idea_reference_points_to_push_and_draft_for_a_part_built_refine(self):
        self.assertPointer(read(IDEA_DOC), "docs/reference/idea.md")

    def test_the_ship_reference_points_to_push_and_draft_for_a_part_built_refine(self):
        self.assertPointer(read(SHIP_DOC), "docs/reference/ship.md")

    # The narrow condition is gone

    def test_no_text_conditions_the_no_push_rule_on_the_code_commit_of_a_closed_slice(self):
        texts = (("skills/owner-gate/SKILL.md", read(GATE)), ("skills/idea/SKILL.md", read(IDEA)),
                 ("skills/grilling/AUTONOMY.md", read(AUTONOMY)),
                 ("docs/reference/idea.md", read(IDEA_DOC)),
                 ("docs/reference/ship.md", read(SHIP_DOC)))
        for name, text in texts:
            with self.subTest(text=name):
                bad = [s for block in blocks(text) for s in sentences(block)
                       if re.search(CLOSED_SLICE_CONDITION, s, re.I)
                       and re.search(NO_PUSH_RULE, s, re.I)]
                self.assertEqual(bad, [], f"{name} still makes the code commit of a closed "
                                 "slice the condition of the no-push rule")


# ---------------------------------------------------------------------------
# idea-stages-and-ledger, slice S7 (slice-build): the entry of a design flaw names its parent
# ---------------------------------------------------------------------------

PARENT = r"--opened-by|\bparent\b"
ROOT_IDEA = r"--opened-by idea\b|`idea`|\bthe idea\b(?!-)"


class TheEntryOfADesignFlawNamesItsParent(TextCase):
    """Base: the top-level bullet of FAILURES.md for a design flaw."""

    def flaw_bullet(self):
        return "\n".join(b for b in top_bullets(read(FAILURES)) if re.search(FLAW, b, re.I))


class AFlawInADecisionOfThePlan(TheEntryOfADesignFlawNamesItsParent):
    """Scenario A flaw in a decision of the plan: a writer hands back a design flaw that puts a
    decision of the plan in question; the entry that the build writes names that decision as its
    parent."""

    def test_the_entry_names_the_decision_that_the_flaw_puts_in_question(self):
        self.assertRule(self.flaw_bullet(), "the bullet of FAILURES.md for a design flaw",
                        PARENT, r"\bdecision\b",
                        r"in question|the flaw (names|touches|questions)|puts?\b")

    def test_the_ask_of_the_flaw_takes_the_parent(self):
        self.assertRule(self.flaw_bullet(), "the bullet of FAILURES.md for a design flaw",
                        r"ledger\.py ask|`ask`", r"--opened-by")


class AFlawThatNamesNoDecision(TheEntryOfADesignFlawNamesItsParent):
    """Scenario A flaw that names no decision: a design flaw that no decision of the ledger
    covers gets the idea as the parent of its entry."""

    def test_a_flaw_that_no_decision_covers_names_the_idea(self):
        self.assertRule(self.flaw_bullet(), "the bullet of FAILURES.md for a design flaw",
                        PARENT, ROOT_IDEA,
                        r"no decision|names? none|names? no\b|covers? (it|none|no)|otherwise")


# ---------------------------------------------------------------------------
# GLOSSARY.md: Refine (task 4.5)
# ---------------------------------------------------------------------------


class TheGlossaryDefinesRefine(TextCase):
    """Task 4.5: GLOSSARY.md defines Refine without the end at the first tests commit."""

    def test_the_refine_entry_has_no_end_at_the_first_tests_commit(self):
        m = re.search(r"(?ms)^\*\*Refine\*\*:\n(.*?)(?:\n\s*\n|\Z)", read(GLOSSARY))
        self.assertIsNotNone(m, "GLOSSARY.md has no entry **Refine**:")
        self.assertNotRegex(m.group(1), re.compile(r"first tests commit", re.I),
                            "the Refine entry of GLOSSARY.md still ends the refine at the first "
                            "tests commit")


if __name__ == "__main__":
    unittest.main()
