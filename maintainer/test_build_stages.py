"""Tests for slices S4 and S7 of build-stages-and-tests. S4: the six stages of Build with
Trouble as a branch, the test list of a slice, the whole suite before the first slice and at the
end, and the runner line in each skill that runs a command of `repo.commands`. S7: a failed
whole suite after the last slice runs `runner.py find` and adds a fix slice (the class
AFailedWholeSuiteAfterTheLastSlice).

The seam is the text of the skills (the seam map of design.md, row The text of the skills),
read by unit tests. No test runs a session: the row A session runs each command through the
runner and follows the stages is not proven by a test. The stages of docs/reference/build.md
and check_tree.py (row The stages in the reference of the build) are tested in
maintainer/test_phase_documents.py, maintainer/test_reference_set.py,
maintainer/test_reference_docs.py and maintainer/test_stage_maps.py.

The contract (the writer of the skill text follows it):

- The six stages, as the interface sheet names them and as `--stage` of the runner takes
  them: Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off.
  skills/slice-build/SKILL.md and skills/build/SKILL.md each name the six in order in one
  sentence, one list or one table, and that place names no Trouble.
- skills/slice-build/SKILL.md calls the items (a) to (g) of a slice its parts, in one sentence
  that holds `(a) to (g)`, and no file of the slice-build skill calls one of them a step
  (`steps (a) to (g)`, `step (g)`). It names Trouble as a branch in one sentence, and no
  sentence of it names Trouble as a stage (`the stage Trouble`, `Stage 5: Trouble`).
  skills/slice-build/FAILURES.md holds the section `## Trouble`, with one sentence that calls
  it the branch that any (or every, or each) stage takes.
- A runner line is `runner.py run <key>` with its options, in one sentence. A sentence ends at a
  full stop, a question or exclamation mark followed by a space, or at the end of a line, so a
  line of a code block is a sentence of its own: a runner line stands on one line. A stage is
  given as `--stage <stage>` (in quotes or not) in the sentence of the runner line.
- The runs of the session in skills/slice-build/SKILL.md, each with `--run` and its stage:
  (a) runs `slice_check` and (c) runs `test_check` and `test_scope --tests`, in the stage Tests
  first; (f) runs `test_check` and (g) runs the test list of the slice (`test_scope` with
  `--change`, `--slice` and `--base`), in the stage Code; step 8 of Before the first slice runs
  `test` in the stage Set-up; After the last slice runs `test` at least twice in the stage Whole
  suite and docs, the first before the sentence that starts the docs writer, and one with `check`
  in or after the first sentence that holds "after the docs commit" (or "after the docs pass").
  (e) names the runner line of the slice, with `--change`, `--slice` and `--base`. In (g) the
  runner line of the slice stands before the first place of `idea-to-code:commit`, and one
  sentence of (g) names the test list (or its runner line) with its exit 0 (or with "passes").
- No part of `## Per slice` names `runner.py run test` (the key `test`, the whole suite), and no
  sentence of it says to run the test command, the full test command or the whole suite unless
  it holds `not`, `no` or `never`. No sentence of skills/slice-build/SKILL.md or FAILURES.md
  names the full test command.
- One sentence of skills/slice-build/SKILL.md names `repo.commands.test_scope`, the whole
  suite, and `no`, `not`, `without` or `absent`: a repo with no test list runs the whole suite.
- The briefs of skills/slice-build/BRIEFS.md: the sections `## Test writer` and `## Code writer`
  each hold one sentence with the runner line of the slice (`runner.py run test_scope` with
  `--change`, `--slice` and `--base`) and the words `test command`.
- The Red check section of skills/slice-build/CHECKS.md names `runner.py run test_scope` with
  `--tests`, and says nowhere to run the test command. Every sentence of
  skills/slice-build/FIX-ROUND.md that runs the test command, the full test command or the
  whole suite names `runner.py`, and one runner line of `test` there gives `--run`.
- skills/commit/SKILL.md names `runner.py run check`. In step 4 of skills/verify/SKILL.md, the
  items of the test command, of the check command and of the slice check script each name
  `runner.py run <key>` with `--run`. Step 9 of skills/idea/WRITE.md names
  `runner.py run slice_check` with `--run`. These runs name no stage: `--stage` takes only the
  six stages of Build.
- The commit skill runs inside a build, which has a run folder and a stage, and outside one,
  which has neither (fix round after verify): one paragraph of skills/commit/SKILL.md gives
  `runner.py run check` both `--run` and `--stage`, and each sentence of it that gives `--run` or
  `--stage` holds a condition (where, when, if, in a build, only).
- A check script of the repo gets its arguments after `--` (fix round after verify): in (a), (c)
  and (f) of skills/slice-build/SKILL.md, in step 9 of skills/idea/WRITE.md and in the item of
  the slice check script in step 4 of skills/verify/SKILL.md, the runner line of the script gives
  words after `--` (`-- <word>` in one code span), or one sentence of the place holds `` `--` ``
  (or "after --") with `--help` or "arguments". For the three parts, such a sentence in the
  section `### The runner line` of skills/slice-build/SKILL.md that names a check script counts
  too. No runner line of `test` or `check` in skills/slice-build/SKILL.md, FIX-ROUND.md, the
  verify skill or the commit skill gives words after `--`.
- Slice S7 (slice-build, requirement A failed whole suite after the last slice adds a fix
  slice): the rule stands in skills/slice-build/FAILURES.md, in the top-level bullets of
  `## Trouble` that name `runner.py find`, read together with their nested lines (the find
  rule). The body of skills/slice-build/SKILL.md stands near the size limit of check d of
  maintainer/check_tree.py, so no test asks for the rule there. Each part of the find rule
  stands in one sentence of it: the run of `runner.py find` with `--base` and the failing tests
  as `--test`; the fix slice at the next free number; its Depends on line with the slice that
  find names; its Done when line, in which the failing tests pass; its block in `design.md` and
  its section in `tasks.md` (or a pointer to the form of a fix slice for a bug on a Bugs left
  line); its build next; the build report that counts it as a miss of the test list; one
  question to the owner, with the failing tests and their output, when find exits 1 or names no
  commit; one question too when the repo has no `repo.commands.test_scope` (find exits 125);
  and no fix slice before the answer. The bullets name the whole suite. No sentence of
  FAILURES.md sends a whole suite that fails after the last slice, or before the docs writer
  starts, to the owner unless it names find, its exit 1, no commit, its 125 or
  `repo.commands.test_scope`.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import re
import unittest
from pathlib import Path

from maintainer.test_idea_skill import blocks, body, first_sentence_pos, has_sentence, sentences
from maintainer.test_pick_up import section
from maintainer.test_test_rules import find_items

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
SLICE_BUILD_DIR = SKILLS / "slice-build"
SLICE_BUILD = SLICE_BUILD_DIR / "SKILL.md"
BRIEFS = SLICE_BUILD_DIR / "BRIEFS.md"
FAILURES = SLICE_BUILD_DIR / "FAILURES.md"
FIX_ROUND = SLICE_BUILD_DIR / "FIX-ROUND.md"
CHECKS = SLICE_BUILD_DIR / "CHECKS.md"
BUILD = SKILLS / "build" / "SKILL.md"
COMMIT = SKILLS / "commit" / "SKILL.md"
VERIFY = SKILLS / "verify" / "SKILL.md"
WRITE = SKILLS / "idea" / "WRITE.md"

# The six stages of Build, in order (spec of build-stages-and-tests, "The build runs in six
# stages"; design.md, interface sheet The command runner: the stages as `--stage` takes them).
# `Code` is a whole word with a capital, so "code writer" or "code commit" does not count for it.
SIX_STAGES = re.compile(
    r"\bIntake\b.*?\bSet-up\b.*?\bTests first\b.*?\bCode\b.*?\bWhole suite and docs\b"
    r".*?\bReport and hand-off\b", re.S)
SET_UP = "Set-up"
TESTS_FIRST = "Tests first"
CODE = "Code"
WHOLE = "Whole suite and docs"

TROUBLE_AS_STAGE = re.compile(r"(?i:\bstage)\s+[`*\"]?Trouble\b|\bTrouble[`*\"]?\s+(?i:stage)\b"
                              r"|\bStage \d+: Trouble\b")
PARTS_AS_STEPS = re.compile(r"\bsteps?\s+\([a-g]\)", re.I)
RUNNER = re.compile(r"runner\.py")
RUN_THE_WHOLE_SUITE = re.compile(
    r"\brun\s+(?:the\s+)?(?:repo's\s+)?(?:full\s+)?test command\b"
    r"|\brun\s+the\s+whole suite\b|\bwhole suite\s+runs?\b", re.I)
NEGATION = re.compile(r"\b(?:not|no|never)\b", re.I)
SLICE_OPTIONS = ("--change", "--slice", "--base")
# A condition on the run folder or the stage of a check run of the commit skill.
CONDITION = r"\bwhere\b|\bwhen\b|\bif\b|\b(inside|in|during) a build\b|\bonly\b"
# Words after `--` in a runner line: `runner.py run <key> ... -- <word>`, in one code span.
WORDS_AFTER_DASHES = r"runner\.py\s+run\s+%s\b[^`\n]*\s--\s+[^\s`]"
# A sentence that tells to pass the arguments of a check script after `--`.
ARGUMENTS_AFTER_DASHES = (r"`--`|\bafter --(?![\w-])", r"--help\b|\barguments?\b")
CHECK_SCRIPT = r"\bcheck scripts?\b|slice_check|test_check"


def read(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def part(text, letter):
    """The text of the part `### (<letter>) ...` of the slice-build skill, up to the next
    heading of level 1 to 3, or ''."""
    found = re.search(r"(?ms)^### \(%s\)[^\n]*\n(.*?)(?=^#{1,3} |\Z)" % re.escape(letter), text)
    return found.group(1) if found else ""


def step(text, number):
    """The text of the item `<number>. ` of a numbered list, up to the next item, or ''."""
    found = re.search(r"(?ms)^%d\. (.*?)(?=^\d+\. |\Z)" % number, text)
    return found.group(1) if found else ""


def runner_runs(text, key):
    """Each place of `runner.py run <key>` in text: (its place in text, the sentence that holds
    it). `test` is not `test_scope` or `test_check`."""
    pattern = re.compile(r"runner\.py\s+run\s+%s\b" % re.escape(key))
    found, start = [], 0
    for sentence in sentences(text):
        place = text.find(sentence, start)
        if place < 0:
            place = text.find(sentence)
        else:
            start = place + len(sentence)
        for match in pattern.finditer(sentence):
            found.append((place + match.start(), sentence))
    return found


def gives(sentence, option):
    """True when the sentence gives the option, such as `--run`, as a whole option."""
    return re.search(re.escape(option) + r"(?![\w-])", sentence) is not None


def names_stage(sentence, stage):
    """True when the sentence gives `--stage` with the stage, in quotes or not."""
    name = re.escape(stage)
    if re.search(r"--stage\s+[\"'`]?%s(?![\w-])" % name, sentence):
        return True
    return "--stage" in sentence and re.search(
        r"\bstage\s+[\"'`]?%s(?![\w-])" % name, sentence) is not None


def stage_places(text):
    """Each sentence, list or table of text that names the six stages in order."""
    return [place for place in sentences(text) + blocks(text) if SIX_STAGES.search(place)]


class TextCase(unittest.TestCase):

    def skill(self):
        text = read(SLICE_BUILD)
        self.assertTrue(text, "skills/slice-build/SKILL.md is missing")
        return text

    def assertFullRunnerLine(self, text, where, key, stage, *options):
        """One runner line of `key` in text gives `--run`, the stage and each option."""
        found = runner_runs(text, key)
        self.assertTrue(found, "%s names no `runner.py run %s`" % (where, key))
        full = [sentence for _, sentence in found
                if all(gives(sentence, option) for option in ("--run",) + options)
                and names_stage(sentence, stage)]
        self.assertTrue(full, "no runner line of `%s` in %s gives `--run`, `--stage %s` and %s; "
                              "its runner lines: %r"
                        % (key, where, stage, ", ".join(options) or "no other option",
                           [sentence for _, sentence in found]))


# ---------------------------------------------------------------------------
# slice-build: The build runs in six stages
# ---------------------------------------------------------------------------


class TheTextOfTheBuildNamesTheSixStages(TextCase):
    """Scenario: The text of the build names the six stages."""

    def test_the_slice_build_skill_names_the_six_stages_in_order(self):
        # Scenario: The text of the build names the six stages
        # Fails when: no sentence, list or table of the slice-build skill names Intake, Set-up, Tests first, Code, Whole suite and docs and Report and hand-off in that order
        self.assertTrue(stage_places(body(self.skill())),
                        "no sentence, list or table of skills/slice-build/SKILL.md names the six "
                        "stages in order: Intake, Set-up, Tests first, Code, Whole suite and "
                        "docs, Report and hand-off")

    def test_the_list_of_the_six_stages_holds_no_trouble(self):
        # Scenario: The text of the build names the six stages
        # Fails when: the place that names the six stages of the slice-build skill lists Trouble among them
        places = stage_places(body(self.skill()))
        self.assertTrue(places, "skills/slice-build/SKILL.md names the six stages nowhere")
        bad = [place for place in places if "Trouble" in SIX_STAGES.search(place).group(0)]
        self.assertEqual(bad, [], "the six stages of skills/slice-build/SKILL.md hold Trouble")

    def test_the_build_command_names_the_six_stages_in_order(self):
        # The interface sheet, The text of the skills: the six names stand in
        # skills/slice-build/SKILL.md, skills/build/SKILL.md and docs/reference/build.md.
        # Scenario: The text of the build names the six stages
        # Fails when: the build command skills/build/SKILL.md does not name the six stages of Build in order
        text = read(BUILD)
        self.assertTrue(text, "skills/build/SKILL.md is missing")
        self.assertTrue(stage_places(body(text)),
                        "no sentence, list or table of skills/build/SKILL.md names the six stages "
                        "in order")

    def test_the_skill_calls_a_to_g_the_parts_of_a_slice(self):
        # Scenario: The text of the build names the six stages
        # Fails when: no sentence of the slice-build skill calls the items (a) to (g) of a slice its parts
        self.assertTrue(has_sentence(body(self.skill()), r"\(a\) to \(g\)", r"\bparts?\b"),
                        "no sentence of skills/slice-build/SKILL.md calls (a) to (g) the parts "
                        "of a slice")

    def test_no_file_of_the_slice_build_skill_calls_a_part_a_step(self):
        # Decision "What name do the items (a) to (g) of a slice get?": parts; steps was not
        # chosen, because a step is also a numbered step of a skill.
        # Scenario: The text of the build names the six stages
        # Fails when: a file of the slice-build skill still calls the items (a) to (g) steps, as in `steps (a) to (g)`
        bad = []
        for path in sorted(SLICE_BUILD_DIR.glob("*.md")):
            bad += ["%s: %s" % (path.name, sentence) for sentence in sentences(read(path))
                    if PARTS_AS_STEPS.search(sentence)]
        self.assertEqual(bad, [], "sentences of skills/slice-build/ that call a part a step")

    def test_the_skill_names_trouble_as_a_branch_and_not_as_a_stage(self):
        # Scenario: The text of the build names the six stages
        # Fails when: no sentence of the slice-build skill names Trouble as a branch, or a sentence of it calls Trouble a stage, as in `the stage Trouble` or `Stage 5: Trouble`
        text = body(self.skill())
        self.assertTrue(has_sentence(text, r"\bTrouble\b", r"\bbranch\b"),
                        "no sentence of skills/slice-build/SKILL.md names Trouble as a branch")
        bad = [sentence for sentence in sentences(text) if TROUBLE_AS_STAGE.search(sentence)]
        self.assertEqual(bad, [], "sentences of skills/slice-build/SKILL.md that name Trouble "
                                  "as a stage")

    def test_the_failures_file_holds_trouble_as_the_branch_of_any_stage(self):
        # The interface sheet, The text of the skills: Trouble is a section `## Trouble` of
        # skills/slice-build/FAILURES.md.
        # Scenario: The text of the build names the six stages
        # Fails when: the failures file holds no section `## Trouble`, or that section does not call Trouble the branch that any stage takes
        text = read(FAILURES)
        self.assertTrue(re.search(r"(?m)^## Trouble\s*$", text),
                        "skills/slice-build/FAILURES.md holds no section `## Trouble`")
        trouble = section(text, "Trouble")
        self.assertTrue(has_sentence(trouble, r"\bbranch\b", r"\b(any|every|each) stage\b"),
                        "no sentence of `## Trouble` in skills/slice-build/FAILURES.md calls it "
                        "the branch that any stage takes")


# ---------------------------------------------------------------------------
# slice-build: The build runs in six stages (The stage of each run of a command), and
# The whole suite runs before the first slice and at the end (A build of three slices)
# ---------------------------------------------------------------------------


class TheWholeSuiteRunsBeforeTheFirstSliceAndAtTheEnd(TextCase):

    def after(self):
        text = section(self.skill(), "After the last slice")
        self.assertTrue(text.strip(), "skills/slice-build/SKILL.md has no `## After the last "
                                      "slice`")
        return text

    def test_the_whole_suite_after_the_last_slice_runs_in_the_stage_whole_suite_and_docs(self):
        # Scenario: The stage of each run of a command
        # Fails when: After the last slice runs no whole suite through the runner before the docs writer starts, or runs it with no `--run` or with a stage other than Whole suite and docs
        text = self.after()
        found = runner_runs(text, "test")
        self.assertTrue(found, "After the last slice names no `runner.py run test`")
        place, first = found[0]
        self.assertTrue(gives(first, "--run"),
                        "the first run of the whole suite After the last slice gives no `--run`: "
                        "%s" % first)
        self.assertTrue(names_stage(first, WHOLE),
                        "the first run of the whole suite After the last slice gives no "
                        "`--stage \"%s\"`: %s" % (WHOLE, first))
        start = first_sentence_pos(text, r"\bstart\b", r"\bdocs writer\b")
        self.assertGreaterEqual(start, 0, "After the last slice names no start of the docs "
                                          "writer")
        writer = start + re.search(r"docs writer", text[start:], re.I).start()
        self.assertLess(place, writer, "the whole suite runs After the last slice only after the "
                                       "docs writer starts, not before it")

    def test_the_whole_suite_and_the_check_command_run_after_the_docs_commit(self):
        # Scenario: A build of three slices
        # Fails when: the whole suite or the check command after the docs commit runs by hand, or with no `--run`, or with no stage Whole suite and docs
        text = self.after()
        anchor = first_sentence_pos(text, r"\bafter the docs (commit|pass)\b")
        self.assertGreaterEqual(anchor, 0, "no sentence of After the last slice says what runs "
                                           "after the docs commit")
        for key in ("test", "check"):
            with self.subTest(key=key):
                later = [sentence for place, sentence in runner_runs(text, key)
                         if place >= anchor]
                self.assertTrue(later, "no `runner.py run %s` stands after the docs commit"
                                       % key)
                self.assertTrue(
                    any(gives(sentence, "--run") and names_stage(sentence, WHOLE)
                        for sentence in later),
                    "no run of `%s` after the docs commit gives `--run` and `--stage \"%s\"`: "
                    "%r" % (key, WHOLE, later))

    def test_the_whole_suite_runs_at_set_up_and_twice_at_the_end_and_at_no_slice(self):
        # Scenario: A build of three slices
        # Fails when: the runs of `runner.py run test` in the slice-build skill are not one at Set-up before the first slice and two at Whole suite and docs after the last slice, with none in Per slice
        skill = self.skill()
        before = runner_runs(section(skill, "Before the first slice"), "test")
        per_slice = runner_runs(section(skill, "Per slice"), "test")
        end = runner_runs(section(skill, "After the last slice"), "test")
        self.assertTrue(any(names_stage(sentence, SET_UP) for _, sentence in before),
                        "Before the first slice runs no `runner.py run test` in the stage Set-up")
        self.assertEqual([sentence for _, sentence in per_slice], [],
                         "Per slice runs the whole suite, `runner.py run test`, at a slice")
        at_the_end = [sentence for _, sentence in end if names_stage(sentence, WHOLE)]
        self.assertGreaterEqual(len(at_the_end), 2,
                                "After the last slice runs the whole suite %d times in the stage "
                                "Whole suite and docs, not twice: after the last slice and after "
                                "the docs pass" % len(at_the_end))


# ---------------------------------------------------------------------------
# slice-build: A slice runs its test list
# ---------------------------------------------------------------------------


class ASliceRunsItsTestList(TextCase):

    def test_the_code_commit_runs_the_test_list_of_the_slice_through_the_runner(self):
        # Scenario: The code commit of a slice
        # Fails when: the code commit (g) runs the repo's full test command, not `runner.py run test_scope` with the change, the slice, the base, `--run` and the stage Code
        g = part(self.skill(), "g")
        self.assertTrue(g.strip(), "skills/slice-build/SKILL.md has no part (g)")
        self.assertFullRunnerLine(g, "the code commit (g)", "test_scope", CODE, *SLICE_OPTIONS)

    def test_the_code_commit_waits_for_the_exit_0_of_the_test_list(self):
        # Scenario: The code commit of a slice
        # Fails when: the code commit (g) loads the commit skill before the test list of the slice has run, or does not wait for its exit 0
        g = part(self.skill(), "g")
        found = runner_runs(g, "test_scope")
        self.assertTrue(found, "the code commit (g) names no `runner.py run test_scope`")
        commit = g.find("idea-to-code:commit")
        self.assertGreaterEqual(commit, 0, "the code commit (g) loads no `idea-to-code:commit`")
        self.assertLess(found[0][0], commit,
                        "the code commit (g) loads the commit skill before it runs the test list")
        self.assertTrue(
            has_sentence(g, r"runner\.py\s+run\s+test_scope|\btest list\b",
                         r"\bexits? 0\b|\bexit (code|status) 0\b|\bpass(es)?\b"),
            "no sentence of the code commit (g) waits for the exit 0 of the test list")

    def test_the_code_writer_part_names_the_runner_line_of_the_slice(self):
        # Task 4.2: the test list of the slice runs through the runner at (c), (e) and (g).
        # Scenario: The code commit of a slice
        # Fails when: the code writer part (e) names no runner line of the slice with the change, the slice and the base
        e = part(self.skill(), "e")
        self.assertTrue(e.strip(), "skills/slice-build/SKILL.md has no part (e)")
        found = [sentence for _, sentence in runner_runs(e, "test_scope")
                 if all(gives(sentence, option) for option in SLICE_OPTIONS)]
        self.assertTrue(found, "the code writer (e) names no `runner.py run test_scope` with "
                               "`--change`, `--slice` and `--base`")

    def test_no_part_of_a_slice_runs_the_whole_suite(self):
        # Scenario: The code commit of a slice
        # Fails when: a part of Per slice still runs the test command, the full test command or the whole suite at a slice, as `Run the repo's full test command` did
        per_slice = section(self.skill(), "Per slice")
        self.assertTrue(per_slice.strip(), "skills/slice-build/SKILL.md has no `## Per slice`")
        bad = [sentence for sentence in sentences(per_slice)
               if RUN_THE_WHOLE_SUITE.search(sentence) and not NEGATION.search(sentence)]
        self.assertEqual(bad, [], "sentences of Per slice that run the whole suite at a slice")

    def test_no_failure_of_a_slice_names_the_full_test_command(self):
        # Scenario: The code commit of a slice
        # Fails when: the skill or its failures file still names the full test command, which ran the whole suite at the code commit of each slice
        bad = []
        for path in (SLICE_BUILD, FAILURES):
            bad += ["%s: %s" % (path.name, sentence) for sentence in sentences(read(path))
                    if re.search(r"\bfull test command\b", sentence, re.I)]
        self.assertEqual(bad, [], "sentences that still name the full test command")

    def test_the_briefs_of_the_test_writer_give_the_runner_line_of_the_slice(self):
        # Scenario: The briefs name the runner line
        # Fails when: the test writer brief gives the repo's test command, not the runner line of the slice with the change, the slice and the base
        self.assertBriefGivesTheRunnerLine("Test writer")

    def test_the_brief_of_the_code_writer_gives_the_runner_line_of_the_slice(self):
        # Scenario: The briefs name the runner line
        # Fails when: the code writer brief still sends the writer to the whole suite, with no runner line of the slice as its test command
        self.assertBriefGivesTheRunnerLine("Code writer")

    def assertBriefGivesTheRunnerLine(self, name):
        brief = section(read(BRIEFS), name)
        self.assertTrue(brief.strip(), "skills/slice-build/BRIEFS.md has no `## %s`" % name)
        found = [sentence for _, sentence in runner_runs(brief, "test_scope")
                 if all(gives(sentence, option) for option in SLICE_OPTIONS)
                 and re.search(r"\btest command\b", sentence, re.I)]
        self.assertTrue(found, "no sentence of `## %s` of skills/slice-build/BRIEFS.md gives the "
                               "runner line of the slice (`runner.py run test_scope` with "
                               "`--change`, `--slice` and `--base`) as its test command" % name)

    def test_a_repo_with_no_test_list_runs_the_whole_suite_at_each_slice(self):
        # Scenario: A repo with no test list
        # Fails when: the slice-build skill does not say that with no `repo.commands.test_scope` the runner line of a slice runs the whole suite
        self.assertTrue(
            has_sentence(body(self.skill()), r"`repo\.commands\.test_scope`", r"\bwhole suite\b",
                         r"\b(no|not|without|absent)\b"),
            "no sentence of skills/slice-build/SKILL.md says that a repo with no "
            "`repo.commands.test_scope` runs the whole suite at each slice")


# ---------------------------------------------------------------------------
# command-runner: Every skill runs a command of the config file through the runner
# ---------------------------------------------------------------------------


class TheBuildRunsEachCommandThroughTheRunner(TextCase):
    """Scenario: The build runs the whole suite (each run of the test command, of the check
    command and of the test list names the runner, with `--run` and the stage). The requirement
    covers each command of `repo.commands`, so the check scripts too."""

    def test_the_gate_runs_the_slice_check_script_through_the_runner(self):
        # Scenario: The build runs the whole suite
        # Fails when: the gate (a) runs the slice check script as its --help says, by hand, with no `runner.py run slice_check` in the stage Tests first
        a = part(self.skill(), "a")
        self.assertTrue(a.strip(), "skills/slice-build/SKILL.md has no part (a)")
        self.assertFullRunnerLine(a, "the gate (a)", "slice_check", TESTS_FIRST)

    def test_the_red_check_runs_the_new_tests_with_tests_through_the_runner(self):
        # Scenario: The build runs the whole suite
        # Fails when: the red check (c) runs the new tests of the slice by hand, not with `runner.py run test_scope --tests`, `--run` and the stage Tests first
        c = part(self.skill(), "c")
        self.assertTrue(c.strip(), "skills/slice-build/SKILL.md has no part (c)")
        self.assertFullRunnerLine(c, "the red check (c)", "test_scope", TESTS_FIRST, "--tests")

    def test_the_red_check_runs_the_test_check_script_through_the_runner(self):
        # Scenario: The build runs the whole suite
        # Fails when: the red check (c) runs the test check script by hand, with no `runner.py run test_check`, `--run` and the stage Tests first
        c = part(self.skill(), "c")
        self.assertFullRunnerLine(c, "the red check (c)", "test_check", TESTS_FIRST)

    def test_the_test_lock_runs_the_test_check_script_through_the_runner(self):
        # Scenario: The build runs the whole suite
        # Fails when: the test lock (f) runs the test check script by hand, with no `runner.py run test_check`, `--run` and the stage Code
        f = part(self.skill(), "f")
        self.assertTrue(f.strip(), "skills/slice-build/SKILL.md has no part (f)")
        self.assertFullRunnerLine(f, "the test lock (f)", "test_check", CODE)

    def test_the_red_check_by_hand_runs_the_new_tests_through_the_runner(self):
        # Scenario: The build runs the whole suite
        # Fails when: the Red check of CHECKS.md still runs the test command on the new tests, with no `runner.py run test_scope --tests`
        red = section(read(CHECKS), "Red check")
        self.assertTrue(red.strip(), "skills/slice-build/CHECKS.md has no `## Red check`")
        found = [sentence for _, sentence in runner_runs(red, "test_scope")
                 if gives(sentence, "--tests")]
        self.assertTrue(found, "the Red check of skills/slice-build/CHECKS.md names no "
                               "`runner.py run test_scope --tests`")
        bad = [sentence for sentence in sentences(red)
               if RUN_THE_WHOLE_SUITE.search(sentence) and not NEGATION.search(sentence)]
        self.assertEqual(bad, [], "sentences of the Red check that run the test command")

    def test_the_fix_round_runs_the_test_command_through_the_runner(self):
        # Scenario: The build runs the whole suite
        # Fails when: the fix round after verify runs the repo's test command by hand, with no runner line, or with no `--run`
        text = read(FIX_ROUND)
        self.assertTrue(text, "skills/slice-build/FIX-ROUND.md is missing")
        bad = [sentence for sentence in sentences(text)
               if RUN_THE_WHOLE_SUITE.search(sentence) and not RUNNER.search(sentence)]
        self.assertEqual(bad, [], "sentences of FIX-ROUND.md that run the test command by hand")
        self.assertTrue(any(gives(sentence, "--run") for _, sentence in runner_runs(text, "test")),
                        "no `runner.py run test` of FIX-ROUND.md gives `--run`")


class TheCommitSkillRunsTheCheckCommand(TextCase):
    """The requirement Every skill runs a command of the config file through the runner: with
    `--run` and the stage where the run of the flow has a run folder. The build loads the commit
    skill at the code commits (stage Code), the docs commit (Whole suite and docs) and the report
    commit (Report and hand-off); the commit skill also runs outside a build, where no run folder
    and no stage exist."""

    def test_the_commit_skill_runs_the_check_command_with_runner_run_check(self):
        # Scenario: The commit skill runs the check command
        # Fails when: the commit skill runs the check command as written, by hand, and never names `runner.py run check`
        text = read(COMMIT)
        self.assertTrue(text, "skills/commit/SKILL.md is missing")
        self.assertTrue(runner_runs(body(text), "check"),
                        "skills/commit/SKILL.md names no `runner.py run check`")

    def test_the_check_run_of_the_commit_skill_gives_the_stage_with_the_run_folder(self):
        # Scenario: The commit skill runs the check command
        # Fails when: the paragraph of `runner.py run check` in the commit skill gives `--run <run folder>` and no `--stage`, so the check at each code, docs or report commit of a build logs the stage null
        found = find_items(body(read(COMMIT)), (r"runner\.py\s+run\s+check\b",
                                                r"--run(?![\w-])", r"--stage(?![\w-])"))
        self.assertTrue(found, "no paragraph of skills/commit/SKILL.md gives `runner.py run check` "
                               "both `--run` and `--stage`")

    def test_guard_the_run_folder_and_the_stage_of_the_commit_skill_hang_on_a_condition(self):
        # A guard of the other side: the commit skill also runs outside a build, with no run and
        # no stage. It passes before the fix.
        # Scenario: The commit skill runs the check command
        # Fails when: a sentence of the commit skill gives `--run` or `--stage` to every check run, with no where, when or if, so a commit outside a build passes a run folder or a stage that does not exist
        bad = [sentence for sentence in sentences(body(read(COMMIT)))
               if re.search(r"--(run|stage)(?![\w-])", sentence)
               and not re.search(CONDITION, sentence, re.I)]
        self.assertEqual(bad, [], "sentences of skills/commit/SKILL.md that give `--run` or "
                                  "`--stage` with no condition")


def verify_item(key):
    """The item of step 4 of skills/verify/SKILL.md whose first sentence names the key
    `repo.commands.<key>`, or ''."""
    for item in re.split(r"(?m)^\s+- ", step(read(VERIFY), 4))[1:]:
        first = sentences(item)
        if first and "`repo.commands.%s`" % key in first[0]:
            return item
    return ""


class TheVerifyAndIdeaSkillsRunTheirCommandsThroughTheRunner(TextCase):
    """The Done when line of S4: the text tests find the runner line in the build, commit,
    verify and Idea skills. Verify and the write stage of the Idea phase have a run folder, so
    each run gives `--run`; `--stage` takes only the six stages of Build, so they give none."""

    def assertVerifyRuns(self, key):
        item = verify_item(key)
        self.assertTrue(item.strip(), "step 4 of skills/verify/SKILL.md has no item of "
                                      "`repo.commands.%s`" % key)
        found = runner_runs(item, key)
        self.assertTrue(found, "the item of `repo.commands.%s` in step 4 of "
                               "skills/verify/SKILL.md names no `runner.py run %s`" % (key, key))
        self.assertTrue(any(gives(sentence, "--run") for _, sentence in found),
                        "the run of `%s` in step 4 of skills/verify/SKILL.md gives no `--run`"
                        % key)

    def test_verify_runs_the_test_command_through_the_runner_with_its_run_folder(self):
        # Scenario: Done when of S4
        # Fails when: step 4 of the verify skill runs the test command through the runner with no `--run`, so the run of verify keeps no line of it
        self.assertVerifyRuns("test")

    def test_verify_runs_the_check_command_through_the_runner(self):
        # Scenario: Done when of S4
        # Fails when: step 4 of the verify skill runs the check command by hand, with no `runner.py run check` and no `--run`
        self.assertVerifyRuns("check")

    def test_verify_runs_the_slice_check_script_through_the_runner(self):
        # Scenario: Done when of S4
        # Fails when: step 4 of the verify skill runs the slice check script as its --help says, by hand, with no `runner.py run slice_check` and no `--run`
        self.assertVerifyRuns("slice_check")

    def test_the_write_stage_runs_the_slice_check_script_through_the_runner(self):
        # Scenario: Done when of S4
        # Fails when: step 9 of the write stage of the Idea phase runs the slice check script by hand, with no `runner.py run slice_check` and no `--run`
        nine = step(read(WRITE), 9)
        self.assertTrue(nine.strip(), "skills/idea/WRITE.md has no step 9")
        found = runner_runs(nine, "slice_check")
        self.assertTrue(found, "step 9 of skills/idea/WRITE.md names no `runner.py run "
                               "slice_check`")
        self.assertTrue(any(gives(sentence, "--run") for _, sentence in found),
                        "the run of `slice_check` in step 9 of skills/idea/WRITE.md gives no "
                        "`--run`")


# ---------------------------------------------------------------------------
# command-runner: Every skill runs a command of the config file through the runner, and
# project-config: The commands and the gates stand in the config file. A check script of the repo
# gets its arguments after `--` (fix round after verify).
# ---------------------------------------------------------------------------


def gives_arguments(text, key, general=""):
    """True when a sentence of text gives the runner line of `key` words after `--`, or tells to
    pass the arguments of the script after `--`; or when a sentence of `general` (a section that
    holds the rule for every check script) tells so and names a check script."""
    for sentence in sentences(text):
        if (re.search(WORDS_AFTER_DASHES % re.escape(key), sentence)
                or all(re.search(p, sentence, re.I) for p in ARGUMENTS_AFTER_DASHES)):
            return True
    return any(all(re.search(p, sentence, re.I) for p in ARGUMENTS_AFTER_DASHES + (CHECK_SCRIPT,))
               for sentence in sentences(general))


class ACheckScriptGetsItsArgumentsAfterTheDashes(TextCase):
    """Before this change each place ran a check script of the repo "as its `--help` says"; the
    runner line that took its place gives no words after `--`, so a script that needs the change,
    the slice or the lock commit gets none. Each place gives the runner line `-- <the arguments>`,
    or one sentence of it tells to pass the arguments after `--` (as the `--help` of the script
    names them). For the parts of skills/slice-build/SKILL.md, a rule for every check script in
    its section `### The runner line` counts too."""

    def runner_line_section(self):
        found = re.search(r"(?ms)^### The runner line\s*\n(.*?)(?=^#{1,3} |\Z)", self.skill())
        return found.group(1) if found else ""

    def assertPart(self, letter, key):
        text = part(self.skill(), letter)
        self.assertTrue(text.strip(), "skills/slice-build/SKILL.md has no part (%s)" % letter)
        self.assertTrue(gives_arguments(text, key, self.runner_line_section()),
                        "the runner line of `%s` in part (%s) of skills/slice-build/SKILL.md gives "
                        "the script no arguments after `--`, and no sentence there or in `### The "
                        "runner line` tells to pass them" % (key, letter))

    def test_the_gate_gives_the_slice_check_script_its_arguments_after_the_dashes(self):
        # Scenario: The build runs the whole suite
        # Fails when: the gate (a) runs `runner.py run slice_check` with no word after `--` and no sentence that passes the arguments of the script there, so a slice check script that needs the change or the slice gets nothing
        self.assertPart("a", "slice_check")

    def test_the_red_check_gives_the_test_check_script_its_arguments_after_the_dashes(self):
        # Scenario: The build runs the whole suite
        # Fails when: the red check (c) runs `runner.py run test_check` with no word after `--` and no sentence that passes the arguments of the script there, so a test check script that needs the slice gets nothing
        self.assertPart("c", "test_check")

    def test_the_test_lock_gives_the_test_check_script_its_arguments_after_the_dashes(self):
        # Scenario: The build runs the whole suite
        # Fails when: the test lock (f) runs `runner.py run test_check` with no word after `--` and no sentence that passes the arguments of the script there, so a test check script that needs the lock commit gets nothing
        self.assertPart("f", "test_check")

    def test_the_write_stage_gives_the_slice_check_script_its_arguments_after_the_dashes(self):
        # Scenario: Done when of S4
        # Fails when: step 9 of the write stage of the Idea phase runs `runner.py run slice_check` with no word after `--` and no sentence that passes the arguments of the script, so the slice check script of the repo checks no change
        nine = step(read(WRITE), 9)
        self.assertTrue(nine.strip(), "skills/idea/WRITE.md has no step 9")
        self.assertTrue(gives_arguments(nine, "slice_check"),
                        "step 9 of skills/idea/WRITE.md gives the slice check script no arguments "
                        "after `--`")

    def test_verify_gives_the_slice_check_script_its_arguments_after_the_dashes(self):
        # Scenario: Done when of S4
        # Fails when: the item of `repo.commands.slice_check` in step 4 of the verify skill runs `runner.py run slice_check` with no word after `--` and no sentence that passes the arguments of the script, so the script checks no change at verify
        item = verify_item("slice_check")
        self.assertTrue(item.strip(), "step 4 of skills/verify/SKILL.md has no item of "
                                      "`repo.commands.slice_check`")
        self.assertTrue(gives_arguments(item, "slice_check"),
                        "the item of the slice check script in step 4 of skills/verify/SKILL.md "
                        "gives it no arguments after `--`")

    def test_guard_the_test_and_the_check_command_get_no_words_after_the_dashes(self):
        # A guard of the other side: the test command and the check command run as written
        # (CHECKS.md, The commands run as written), so the whole suite stays whole. It passes
        # before the fix.
        # Scenario: The build runs the whole suite
        # Fails when: a runner line of `test` or `check` in the build, the fix round, verify or the commit skill gives words after `--`, so the whole suite or the check command no longer runs as written
        bad = []
        for path in (SLICE_BUILD, FIX_ROUND, VERIFY, COMMIT):
            for span in re.findall(r"`([^`\n]*runner\.py\s+run\s+(?:test|check)\b[^`\n]*)`",
                                   body(read(path))):
                if re.search(r"\s--(\s|$)", span):
                    bad.append("%s: %s" % (path.name, span))
        self.assertEqual(bad, [], "runner lines of `test` or `check` that give words after `--`")


# ---------------------------------------------------------------------------
# slice-build: A failed whole suite after the last slice adds a fix slice (slice S7)
# ---------------------------------------------------------------------------

FIND = r"runner\.py\s+find\b"
FAILING = r"\bfail(ing|ed)\b"
# Find names no commit: it exits 1.
NO_COMMIT = r"\bexits?\s+(with\s+)?1\b|\bexit (code |status )?1\b|\bnames? no commit\b|\bno commit\b"
# A repo with no test list: find refuses with 125.
NO_TEST_LIST = r"`repo\.commands\.test_scope`|\b125\b"
HOLD_BACK = r"\bno\b|\bnot\b|\bnever\b|\buntil\b|\bonly after\b|\bwaits?\b"
# A whole suite that fails after the last slice, before the docs writer starts.
AFTER_THE_LAST_SLICE = r"\bbefore the docs writer\b|\bafter the last slice\b|\blast code commit\b"
# A sentence that names find, or one of the cases where find names no commit.
NAMES_FIND = r"\bfind\b|" + NO_COMMIT + "|" + NO_TEST_LIST


def top_bullets(text):
    """Each top-level bullet of a Markdown list, with its nested and continuation lines."""
    return re.findall(r"(?m)^- .*(?:\n(?!- |\n).*)*", text)


class AFailedWholeSuiteAfterTheLastSlice(TextCase):

    def rule(self):
        """The top-level bullets of `## Trouble` in FAILURES.md that name `runner.py find`."""
        trouble = section(read(FAILURES), "Trouble")
        self.assertTrue(trouble.strip(), "skills/slice-build/FAILURES.md has no `## Trouble`")
        bullets = [bullet for bullet in top_bullets(trouble) if re.search(FIND, bullet)]
        self.assertTrue(bullets, "no bullet of `## Trouble` in skills/slice-build/FAILURES.md "
                                 "names `runner.py find`")
        return "\n".join(bullets)

    def assertRule(self, what, *patterns):
        self.assertTrue(has_sentence(self.rule(), *patterns),
                        "no sentence of the bullet of `runner.py find` in "
                        "skills/slice-build/FAILURES.md %s (patterns %r)" % (what, patterns))

    # Scenario: A test that S2 broke

    def test_a_failed_whole_suite_runs_find_with_the_failing_tests(self):
        # Scenario: A test that S2 broke
        # Fails when: the failures file runs no `runner.py find` for a whole suite that fails after the last slice, or runs it without `--base` and the failing tests as `--test`
        self.assertRule("names the whole suite that fails", r"\bwhole suite\b", r"\bfail")
        self.assertRule("runs `runner.py find` with `--base` and the failing tests as `--test`",
                        FIND, r"--base\b", r"--test\b", FAILING)

    def test_a_commit_that_find_names_adds_a_fix_slice_at_the_next_free_number(self):
        # Scenario: A test that S2 broke
        # Fails when: the failures file adds no fix slice when find names a commit, or adds it at another number than the next free one
        found = [sentence for sentence in sentences(self.rule())
                 if re.search(r"\bfix slice\b", sentence, re.I)
                 and re.search(r"\bnext free number\b", sentence, re.I)
                 and not re.search(r"\bno fix slice\b", sentence, re.I)]
        self.assertTrue(found, "no sentence of the bullet of `runner.py find` in "
                               "skills/slice-build/FAILURES.md adds a fix slice at the next free "
                               "number")

    def test_the_fix_slice_depends_on_the_slice_that_find_names(self):
        # Scenario: A test that S2 broke
        # Fails when: the fix slice of a failed whole suite does not depend on the slice that find names, as S5 depends on S2
        self.assertRule("gives the fix slice a Depends on line with the slice that find names",
                        r"\bdepends? on\b", r"\bfind\b")

    def test_the_done_when_line_of_the_fix_slice_names_the_failing_tests(self):
        # Scenario: A test that S2 broke
        # Fails when: the Done when line of the fix slice does not name the tests that failed in the whole suite, or does not ask them to pass
        self.assertRule("gives the fix slice a Done when line in which the failing tests pass",
                        r"\bDone when\b", FAILING, r"\bpass(es)?\b")

    def test_the_fix_slice_gets_a_block_in_the_design_and_a_section_in_the_tasks(self):
        # Scenario: A test that S2 broke
        # Fails when: the fix slice of a failed whole suite gets no block in `design.md` and no section in `tasks.md`, and no pointer to the form of the fix slice for a bug on a Bugs left line
        rule = self.rule()
        written = (has_sentence(rule, r"design\.md", r"\bblock\b")
                   and has_sentence(rule, r"tasks\.md", r"\bsection\b"))
        self.assertTrue(written or has_sentence(rule, r"\bfix slice\b", r"\bBugs left\b"),
                        "the bullet of `runner.py find` in skills/slice-build/FAILURES.md writes "
                        "the fix slice neither as a `design.md` block with a `tasks.md` section "
                        "nor in the form of the fix slice for a bug on a Bugs left line")

    def test_the_fix_slice_is_built_next(self):
        # Scenario: A test that S2 broke
        # Fails when: the failures file adds the fix slice of a failed whole suite but does not build it next
        self.assertRule("builds the fix slice next", r"\bbuil(d|ds|t)\b", r"\bnext\b")

    def test_the_build_report_counts_the_fix_slice_as_a_miss_of_the_test_list(self):
        # Scenario: A test that S2 broke
        # Fails when: the failures file does not say that the build report counts the fix slice of a failed whole suite as a miss of the test list
        self.assertRule("says that the build report counts the fix slice as a miss of the test "
                        "list", r"\breport\b", r"\bmiss(es|ed)?\b", r"\btest list\b")

    def test_no_failed_whole_suite_after_the_last_slice_goes_straight_to_the_owner(self):
        # Scenario: A test that S2 broke
        # Fails when: the failures file still sends a whole suite that fails before the docs writer starts straight to the owner as one question, with no run of `runner.py find` first
        straight = [sentence for sentence in sentences(read(FAILURES))
                    if re.search(r"\bwhole suite\b", sentence, re.I)
                    and re.search(AFTER_THE_LAST_SLICE, sentence, re.I)
                    and re.search(r"\bowner\b|\bquestion\b", sentence, re.I)
                    and not re.search(NAMES_FIND, sentence, re.I)]
        self.assertEqual(straight, [], "sentences of skills/slice-build/FAILURES.md that send a "
                                       "failed whole suite after the last slice to the owner "
                                       "with no find")

    # Scenario: Find names no commit

    def test_find_with_no_commit_puts_one_question_with_the_failing_tests_and_their_output(self):
        # Scenario: Find names no commit
        # Fails when: when find exits 1 and names no commit, the failures file puts no one question to the owner, or puts it without the failing tests and their output
        self.assertRule("puts one question to the owner with the failing tests and their output "
                        "when find names no commit",
                        NO_COMMIT, r"\bowner\b", r"\bone question\b", FAILING, r"\boutput\b")

    def test_a_repo_with_no_test_list_puts_the_failed_whole_suite_to_the_owner(self):
        # The requirement: when the repo has no repo.commands.test_scope, find refuses with 125
        # and names no commit either, so the session asks the owner one question.
        # Scenario: Find names no commit
        # Fails when: in a repo with no `repo.commands.test_scope`, where find refuses with 125, the failures file puts no one question to the owner for the failed whole suite
        self.assertRule("puts one question to the owner when the repo has no "
                        "`repo.commands.test_scope`", NO_TEST_LIST, r"\bone question\b")

    def test_find_with_no_commit_adds_no_fix_slice_before_the_answer(self):
        # Scenario: Find names no commit
        # Fails when: the failures file lets the session add a fix slice before the owner answers the question of a find that named no commit
        self.assertRule("adds no fix slice before the answer of the owner",
                        r"\bfix slice\b", r"\banswer\b", HOLD_BACK)


if __name__ == "__main__":
    unittest.main()
