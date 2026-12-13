"""Tests for slice S5 of build-stages-and-tests: the rules for a test.

The expected values come from the test-rules delta spec of the change (every scenario of it),
the interface sheet of design.md (block The text of the skills: a test holds `Scenario: <the
name of the scenario in the spec>` and `Fails when: <the wrong behaviour>`, in a comment or the
docstring, before the first statement; the test writer's report has one row per test; the test
writer brief names the rule of the edges and the property tool where `repo.property_tool` names
one; the code writer brief names the tests for the break check and the copy outside the repo;
verify has two findings), and the decisions "In what form does a test name its scenario and its
Fails when line?", "How does the code writer restore the code after it breaks it for the break
check?" and "How does the code writer know which tests get the break check?".

The seam is the text of the skills (the seam map of design.md, row The text of the skills), read
by unit tests. No test runs a session: whether a writer follows a rule is the live check at
verify.

The contract (the writer of the skill text follows it):

- An item is a paragraph or a list item of a Markdown file, without its own sub-items. A list
  item has its own text and, above it, the own text of each list item that holds it (its
  parents). A test looks for one item whose own text holds every key pattern of its rule, case
  ignored; where a test reads the context of a rule (the tests that the change adds), it reads the
  item with its parents. A rule may span the sentences of its item, and no rule is asked for word
  for word. A missing file reads as empty text, so each test fails on its assertion.
- The briefs are the sections `## Test writer` and `## Code writer` of
  skills/slice-build/BRIEFS.md; the inputs of a brief are the bullets under its line "Inputs:",
  its steps the numbered items under "Steps:", its report the list under "Report:".
- The rules of the session (the tests to break, a test that stays green under its break) stand in
  any file of the slice-build skill that its SKILL.md links for a build: SKILL.md, BRIEFS.md,
  FAILURES.md or CHECKS.md. The body of SKILL.md stands near the size limit of check d of
  maintainer/check_tree.py, so no test asks for a rule in SKILL.md alone. The case of a test that
  stays green under its break stands in skills/slice-build/FAILURES.md.
- The forms of the two lines stand in code spans of the test writer brief: `Scenario: <...>` and
  `Fails when: <...>`, each with one placeholder.
- The critical marks of a change stand in its ledger, the list `critical` of `questions.yaml`
  (the `idea-to-code:ledger` skill); `decisions.md` prints them under `### Critical behaviours`.
- The two findings stand in skills/verify/ (its SKILL.md), in steps 4 to 7, whose findings the
  report of step 7 lists, and outside the two branches of step 5 on the verify rules file, so
  that every pass of verify makes them.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import re
import unittest
from pathlib import Path

from maintainer.test_idea_skill import body, sentences
from maintainer.test_pick_up import section
from maintainer.test_writer_context import inputs

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
SLICE_BUILD_DIR = SKILLS / "slice-build"
SLICE_BUILD = SLICE_BUILD_DIR / "SKILL.md"
BRIEFS = SLICE_BUILD_DIR / "BRIEFS.md"
FAILURES = SLICE_BUILD_DIR / "FAILURES.md"
CHECKS = SLICE_BUILD_DIR / "CHECKS.md"
VERIFY_DIR = SKILLS / "verify"
VERIFY = VERIFY_DIR / "SKILL.md"

# The files of the slice-build skill that hold the rules of the session in a build.
SESSION_FILES = (SLICE_BUILD, BRIEFS, FAILURES, CHECKS)

# The two lines, with their capitals: the words `scenario` and `fails when` in a sentence do not
# count.
SCENARIO_LINE = r"(?-i:`?Scenario:)"
FAILS_WHEN_LINE = r"(?-i:`?Fails when:)"
BREAK = r"\bbreak\b"
# A test that stays green under its break, in the words of the spec or close to them. The guard
# rule of CHECKS.md ("does not fail on its break") does not count.
GREEN_UNDER = (r"\b(stays?|remains?|is|are|keeps?|goes) green\b|\bgreen\b[^.]*\bbreak\b"
               r"|\bbreak\b[^.]*\bgreen\b|\bpass(es|ed)? (under|on|after|with) (its|the) break\b")
CRITICAL = r"\bcritical\b"
NEGATION = r"\b(no|not|never|none|without)\b|n't"
ONLY_WHERE = (r"\bonly\b|\b(where|when|if)\b[^.]*\b(holds?|has|names?|delivers?)\b"
              r"|\bleave\b[^.]*\bout\b|\bno (such )?(input|line|test)\b|\bnone\b|\blists? no\b")
# Where the session reads the critical marks of a change.
MARKS_PLACE = (r"questions\.yaml|\bledger\b|`critical`|\bCritical behaviours\b|decisions\.md"
               r"|ledger\.py")
# A test that the change adds, as verify reads it from the diff of the change.
ADDED = (r"\b(change|diff|branch|build)\b[^.]*\badds?\b|\badded\b|\bnew tests?\b|merge-base")
# The two branches of step 5 of the verify skill, on the verify rules file.
RULES_FILE_BRANCH = r"\bThe file (exists|does not exist):"

# The worked example of the spec, scenario A test of the empty file name.
EMPTY_NAME_SCENARIO = "An empty file name is refused"
EMPTY_NAME_WRONG = "an upload that is stored under an empty name"


def read(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


LIST_LINE = re.compile(r"^(\s*)(?:[-*]|\d+\.)\s+")


def items(text):
    """Each paragraph and list item of text, as (its own text, its own text with the own text of
    each list item that holds it). A sub-item is an item of its own, not part of its parent."""
    out, parents, current = [], [], None  # current: [indent or None for a paragraph, lines]

    def close():
        own = " ".join(current[1])
        out.append((own, " ".join([held for _, held in parents] + [own])))
        if current[0] is not None:
            parents.append((current[0], own))

    for line in text.splitlines():
        found = LIST_LINE.match(line)
        if found:
            if current is not None:
                close()
            indent = len(found.group(1))
            while parents and parents[-1][0] >= indent:
                parents.pop()
            current = [indent, [line.strip()]]
        elif not line.strip():
            if current is not None:
                close()
            current = None
        elif current is not None:
            current[1].append(line.strip())
        else:
            indent = len(line) - len(line.lstrip())
            while parents and parents[-1][0] >= indent:
                parents.pop()
            current = [None, [line.strip()]]
    if current is not None:
        close()
    return out


def holds(text, *patterns):
    return all(re.search(pattern, text, re.I) for pattern in patterns)


def find_items(text, own, context=()):
    """The items of text whose own text holds every pattern of `own` and whose text with its
    parents holds every pattern of `context`."""
    return [(mine, scope) for mine, scope in items(text)
            if holds(mine, *own) and holds(scope, *context)]


def block_after(text, label, end=None):
    """The lines of text after the line `label`, up to the line `end`, or ''."""
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if line.strip() == label), None)
    if start is None:
        return ""
    rest = lines[start + 1:]
    if end is not None:
        stop = next((i for i, line in enumerate(rest) if line.strip() == end), len(rest))
        rest = rest[:stop]
    return "\n".join(rest)


def numbered(text):
    """The numbered items of a list in text, each with its continuation lines."""
    return [chunk for chunk in re.split(r"(?m)^(?=\d+\. )", text) if re.match(r"\d+\. ", chunk)]


def verify_steps(first, last):
    """The text of the numbered steps `first` to `last` of skills/verify/SKILL.md."""
    text = body(read(VERIFY))
    chunks = []
    for number in range(first, last + 1):
        found = re.search(r"(?ms)^%d\. .*?(?=^\d+\. |^\S|\Z)" % number, text)
        if found:
            chunks.append(found.group(0))
    return "\n\n".join(chunks)


def verify_text():
    """Every Markdown file of skills/verify/, the body of SKILL.md first."""
    texts = [body(read(VERIFY))]
    texts += [read(path) for path in sorted(VERIFY_DIR.glob("*.md")) if path != VERIFY]
    return "\n\n".join(texts)


def session_items(own, context=()):
    """The items of the session files of the slice-build skill that hold the patterns, each
    with the name of its file."""
    found = []
    for path in SESSION_FILES:
        text = body(read(path))
        found += [(path.name, mine) for mine, _ in find_items(text, own, context)]
    return found


class BriefCase(unittest.TestCase):
    BRIEF = None

    def brief(self):
        text = section(read(BRIEFS), self.BRIEF)
        self.assertTrue(text.strip(), "skills/slice-build/BRIEFS.md has no `## %s`" % self.BRIEF)
        return text

    def steps(self):
        return block_after(self.brief(), "Steps:", "Report:")

    def report(self):
        return block_after(self.brief(), "Report:")

    def assertBriefItem(self, what, *own):
        self.assertTrue(find_items(self.brief(), own),
                        "no item of `## %s` of skills/slice-build/BRIEFS.md %s; patterns: %s"
                        % (self.BRIEF, what, own))


# ---------------------------------------------------------------------------
# test-rules: Each test names its scenario and what makes it fail
# ---------------------------------------------------------------------------


class TheBriefOfTheTestWriterAsksForBothLines(BriefCase):
    """Scenario: The brief of the test writer asks for both lines."""

    BRIEF = "Test writer"

    def test_the_brief_asks_each_test_for_a_scenario_and_a_fails_when_line(self):
        # Scenario: The brief of the test writer asks for both lines
        # Fails when: the test writer brief asks no test for a `Scenario:` line and a `Fails when:` line, so a test says neither what it proves nor what makes it fail
        self.assertBriefItem("asks each test for a `Scenario:` and a `Fails when:` line",
                             SCENARIO_LINE, FAILS_WHEN_LINE, r"\b(each|every) test\b")

    def test_the_two_lines_stand_before_the_first_statement_of_the_test(self):
        # Scenario: The brief of the test writer asks for both lines
        # Fails when: the brief lets the two lines stand anywhere in a test, at its end or in a helper, and not before its first statement
        self.assertBriefItem("puts the two lines before the first statement of the test",
                             SCENARIO_LINE, r"\bfirst statement\b")

    def test_the_two_lines_stand_in_a_comment_or_the_docstring(self):
        # Scenario: The brief of the test writer asks for both lines
        # Fails when: the brief names no comment or docstring as the place of the two lines, so a writer keeps them in a file beside the tests
        self.assertBriefItem("puts the two lines in a comment or the docstring",
                             SCENARIO_LINE, r"\bcomment\b", r"\bdocstring\b")

    def test_the_report_has_one_row_per_test_with_its_scenario_and_fails_when_line(self):
        # Scenario: The brief of the test writer asks for both lines
        # Fails when: the test writer's report keeps one row per scenario, with no row for each test and its `Fails when:` line
        report = self.report()
        self.assertTrue(report.strip(), "the test writer brief has no list under `Report:`")
        found = find_items(report, (r"\brows?\b", r"\b(per|each|every) test\b", r"\bscenario\b",
                                    FAILS_WHEN_LINE))
        self.assertTrue(found, "no item of the report of the test writer asks for one row per "
                               "test, with its scenario and its `Fails when:` line")


def line_form(text, label):
    """Each form `<label> <placeholder>` that a code span of text gives, as (the span from the
    label on, the placeholder). A comment mark before the label, such as `#` or `//`, is left
    out."""
    forms = []
    for span in re.findall(r"`([^`\n]*)`", text):
        span = re.sub(r"^(?:#|//|--|;|/?\*)\s*", "", span)
        if span.startswith(label):
            holes = re.findall(r"<[^<>]+>", span)
            if len(holes) == 1:
                forms.append((span, holes[0]))
    return forms


class ATestOfTheEmptyFileName(BriefCase):
    """Scenario: A test of the empty file name. A test writer that follows the brief fills the
    form of each line with its scenario; the tests fill the forms of the brief with the worked
    example of the spec."""

    BRIEF = "Test writer"

    def test_the_scenario_form_filled_with_the_empty_file_name_gives_the_line_of_the_spec(self):
        # Scenario: A test of the empty file name
        # Fails when: the brief gives the Scenario line a form other than `Scenario: <the name of the scenario>`, such as a quoted name or a label of its own, so the test of the empty file name does not hold the line `Scenario: An empty file name is refused`
        forms = [(span, hole) for span, hole in line_form(self.brief(), "Scenario:")
                 if re.search(r"\bname\b", hole, re.I) and re.search(r"\bscenario\b", hole, re.I)]
        self.assertTrue(forms, "the test writer brief gives no form `Scenario: <the name of the "
                               "scenario>` in a code span")
        filled = [span.replace(hole, EMPTY_NAME_SCENARIO) for span, hole in forms]
        self.assertIn("Scenario: %s" % EMPTY_NAME_SCENARIO, filled)

    def test_the_fails_when_form_filled_with_the_wrong_upload_gives_a_fails_when_line(self):
        # Scenario: A test of the empty file name
        # Fails when: the brief gives the Fails when line no form `Fails when: <the wrong behaviour>`, so a writer fills it with what the test checks and not with the wrong behaviour, such as an upload stored under an empty name
        forms = [(span, hole) for span, hole in line_form(self.brief(), "Fails when:")
                 if re.search(r"\bwrong\b", hole, re.I)
                 and re.search(r"\bbehaviou?r\b", hole, re.I)]
        self.assertTrue(forms, "the test writer brief gives no form `Fails when: <the wrong "
                               "behaviour>` in a code span")
        filled = [span.replace(hole, EMPTY_NAME_WRONG) for span, hole in forms]
        self.assertIn("Fails when: %s" % EMPTY_NAME_WRONG, filled)


# ---------------------------------------------------------------------------
# test-rules: A rule is tested by its edges
# ---------------------------------------------------------------------------


class TheBriefNamesTheEdges(BriefCase):
    """Scenario: The brief names the edges."""

    BRIEF = "Test writer"

    def test_a_scenario_with_never_always_or_every_is_a_rule(self):
        # Scenario: The brief names the edges
        # Fails when: the brief does not call a scenario that says never, always or every a rule, or leaves one of the three words out
        self.assertBriefItem("calls a scenario with never, always or every a rule",
                             r"\bnever\b", r"\balways\b", r"\bevery\b", r"\brules?\b",
                             r"\bscenarios?\b")

    def test_a_rule_gets_a_test_on_each_side_of_each_edge(self):
        # Scenario: The brief names the edges
        # Fails when: the brief lets one example stand for a rule, with no test on each side of each edge of it
        self.assertBriefItem("asks for a test on each side of each edge of a rule",
                             r"\bedges?\b", r"\b(each|both|either) sides?\b", r"\btests?\b")


# ---------------------------------------------------------------------------
# test-rules: A property test where the repo names a tool for it
# ---------------------------------------------------------------------------


class ARepoWithAPropertyTool(BriefCase):
    """Scenario: A repo with a property tool. With `repo.property_tool: hypothesis`, the session
    fills the placeholder of the tool, so the brief names `hypothesis`."""

    BRIEF = "Test writer"

    def test_the_brief_carries_the_tool_of_repo_property_tool_in_a_placeholder(self):
        # Scenario: A repo with a property tool
        # Fails when: the test writer brief has no placeholder for the tool that `repo.property_tool` names, so the brief of a repo with `hypothesis` never names it
        self.assertBriefItem("carries the tool of `repo.property_tool` in a placeholder",
                             r"`repo\.property_tool`", r"<[^<>]+>")

    def test_the_brief_asks_for_a_property_test_of_each_rule_beside_its_edge_tests(self):
        # Scenario: A repo with a property tool
        # Fails when: the brief asks for a property test in place of the edge tests of a rule, or asks for no property test of a rule where the repo names a tool
        self.assertBriefItem("asks for a property test of each rule beside its edge tests",
                             r"\bproperty tests?\b", r"\brules?\b",
                             r"\bedges?\b|\bbeside\b|\balso\b|\bas well\b|\bin addition\b")


class ARepoWithNoPropertyTool(BriefCase):
    """Scenario: A repo with no property tool."""

    BRIEF = "Test writer"

    def test_the_property_tool_goes_into_the_brief_only_where_the_config_names_it(self):
        # Scenario: A repo with no property tool
        # Fails when: the brief hands a property tool to the test writer of a repo whose `i2c.yaml` holds no `repo.property_tool`
        self.assertBriefItem("puts the property tool in only where `i2c.yaml` holds "
                             "`repo.property_tool`", r"`repo\.property_tool`", ONLY_WHERE)

    def test_every_request_for_a_property_test_hangs_on_the_property_tool(self):
        # Scenario: A repo with no property tool
        # Fails when: a sentence of the test writer brief asks for a property test with no tie to `repo.property_tool`, so a repo with no tool is asked for one too
        asks = [s for s in sentences(self.brief()) if re.search(r"\bproperty tests?\b", s, re.I)]
        self.assertTrue(asks, "the test writer brief names no property test")
        loose = [s for s in asks
                 if not re.search(r"`repo\.property_tool`|\bproperty tool\b|\b(that|this|the) tool\b"
                                  r"|\bwith it\b|\bonly\b|\bwhere\b|\bwhen\b|\bif\b|\bno property "
                                  r"tests?\b|\bnone\b", s, re.I)]
        self.assertEqual(loose, [], "sentences of the test writer brief that ask for a property "
                                    "test whatever the repo names")

    def test_the_test_writer_adds_no_tool_for_a_property_test(self):
        # Scenario: A repo with no property tool
        # Fails when: the test writer of a repo with no `repo.property_tool` may add a library for property tests to the repo
        found = [mine for mine, _ in find_items(self.brief(), (r"\bproperty\b",))
                 if any(holds(s, r"\b(add|adds|install|installs)\b", NEGATION,
                              r"\b(tool|tools|library|libraries|dependency|package)\b")
                        for s in sentences(mine))]
        self.assertTrue(found, "no item of the test writer brief says that the writer adds no "
                               "tool for a property test")


# ---------------------------------------------------------------------------
# test-rules: The code writer breaks the code for each test of a critical behaviour
# ---------------------------------------------------------------------------


class TheSessionListsTheTestsToBreak(BriefCase):
    """Scenario: The session lists the tests to break. A slice delivers a scenario of a
    requirement with a critical mark, and its tests commit holds two tests whose `Scenario:` line
    names it: the brief of the code writer lists both."""

    BRIEF = "Code writer"

    def rule(self, *more):
        return session_items((SCENARIO_LINE, CRITICAL, BREAK + r"|\bcode writer\b|\bbrief\b")
                             + more)

    def test_the_code_writer_brief_has_an_input_with_the_tests_of_the_break_check(self):
        # Scenario: The session lists the tests to break
        # Fails when: the code writer brief has no input that lists the tests of the break check, so the session has no place to name them
        found = [b for b in inputs(self.brief())
                 if holds(b, BREAK, r"\btests?\b", r"<[^<>]+>")]
        self.assertTrue(found, "no input of the code writer brief lists the tests of the break "
                               "check in a placeholder")

    def test_the_session_picks_each_test_whose_scenario_line_names_a_critical_requirement(self):
        # Scenario: The session lists the tests to break
        # Fails when: the session picks the tests of the break check by a rule other than the `Scenario:` line of each test and the critical mark of the requirement of its scenario
        self.assertTrue(self.rule(),
                        "no item of %s gives the code writer each test whose `Scenario:` line "
                        "names a scenario of a requirement with a critical mark"
                        % ", ".join(path.name for path in SESSION_FILES))

    def test_the_session_lists_every_such_test_and_not_one_per_scenario(self):
        # Scenario: The session lists the tests to break
        # Fails when: the session lists one test per critical scenario, so the second test whose `Scenario:` line names that scenario gets no break check
        found = self.rule(r"\b(each|every|all)\s+(of\s+)?(the\s+)?(new\s+)?tests?\b")
        self.assertTrue(found, "the rule of the tests to break does not list each test whose "
                               "`Scenario:` line names a critical scenario")

    def test_the_rule_names_where_the_critical_marks_stand(self):
        # Scenario: The session lists the tests to break
        # Fails when: the rule of the tests to break names no place where the session reads the critical marks of the change, such as the list `critical` of the ledger
        found = session_items((CRITICAL, BREAK + r"|\bcode writer\b|\bbrief\b", MARKS_PLACE))
        self.assertTrue(found, "no rule of the tests to break names where the critical marks "
                               "stand (the ledger, `questions.yaml`, `decisions.md`)")


class ATestThatFailsUnderItsBreak(BriefCase):
    """Scenario: A test that fails under its break."""

    BRIEF = "Code writer"

    def test_the_break_check_is_the_last_step_of_the_code_writer(self):
        # Scenario: A test that fails under its break
        # Fails when: the break check stands before other steps of the code writer, so code that it writes after the break check was never broken
        steps = numbered(self.steps())
        self.assertTrue(steps, "the code writer brief has no numbered steps")
        last = re.search(BREAK, steps[-1], re.I)
        said = find_items(self.brief(), (r"\blast\b", BREAK))
        self.assertTrue(last or said, "the break check is not the last step of the code writer")

    def test_the_code_writer_copies_the_file_outside_the_repo_and_never_checks_it_out(self):
        # Scenario: A test that fails under its break
        # Fails when: the code writer keeps no copy of the file it breaks outside the repo and restores it with `git checkout`, which wipes its code that is not committed yet
        self.assertBriefItem("copies the file that it breaks outside the repo",
                             r"\bcop(y|ies)\b", r"\boutside the repo\b")
        checkout = [mine for mine, _ in find_items(self.brief(), (BREAK, r"git checkout"))
                    if not re.search(NEGATION, mine, re.I)]
        self.assertEqual(checkout, [], "the code writer restores its break with `git checkout`")

    def test_the_break_is_the_one_that_the_fails_when_line_names(self):
        # Scenario: A test that fails under its break
        # Fails when: the code writer makes a break of its own choosing, not the wrong behaviour that the `Fails when:` line of the test names
        self.assertBriefItem("makes the break that the `Fails when:` line names",
                             BREAK, FAILS_WHEN_LINE)

    def test_the_test_must_fail_on_its_assertion_under_the_break(self):
        # Scenario: A test that fails under its break
        # Fails when: a listed test that crashes under its break, on an import or a syntax error, passes the break check as if its assertion had caught the bug
        self.assertBriefItem("asks the test to fail on its assertion under the break",
                             BREAK, r"\bassertions?\b")

    def test_the_code_writer_puts_the_copy_back_and_compares_the_two(self):
        # Scenario: A test that fails under its break
        # Fails when: the code writer puts the copy back and never compares the file with its copy, so a break can stay in the code of the slice
        self.assertBriefItem("puts the copy back and compares it with the file",
                             r"\bcopy\b", r"\bback\b|\brestores?\b",
                             r"\bcompares?\b|\bequals?\b|\bsame\b|\bidentical\b|\bcmp\b|\bdiff\b")

    def test_the_report_of_the_code_writer_holds_each_break_with_its_output(self):
        # Scenario: A test that fails under its break
        # Fails when: the report of the code writer leaves out the breaks it made and the output of each listed test under its break
        report = self.report()
        self.assertTrue(report.strip(), "the code writer brief has no list under `Report:`")
        self.assertTrue(find_items(report, (r"\bbreaks?\b", r"\boutputs?\b")),
                        "no item of the report of the code writer holds each break with its "
                        "output")


class ASliceWithNoCriticalBehaviour(BriefCase):
    """Scenario: A slice with no critical behaviour."""

    BRIEF = "Code writer"

    def test_the_tests_of_the_break_check_go_in_only_for_a_critical_scenario(self):
        # Scenario: A slice with no critical behaviour
        # Fails when: the code writer of a slice whose scenarios belong to no requirement with a critical mark still gets tests to break, or picks some itself
        in_brief = [b for b in inputs(self.brief()) if holds(b, BREAK, CRITICAL, ONLY_WHERE)]
        in_session = session_items((BREAK, CRITICAL, ONLY_WHERE))
        self.assertTrue(in_brief or in_session,
                        "no text of the slice-build skill says that the code writer gets tests "
                        "to break only where the slice delivers a scenario of a requirement with "
                        "a critical mark")


# ---------------------------------------------------------------------------
# test-rules: A test that stays green under its break is a failed check
# ---------------------------------------------------------------------------


class ATestThatStaysGreenUnderItsBreak(unittest.TestCase):
    """Scenario: A test that stays green under its break."""

    def test_a_test_green_under_its_break_goes_to_a_fresh_test_writer_with_the_break(self):
        # Scenario: A test that stays green under its break
        # Fails when: a listed test that stays green under its break goes back to the code writer, or to a test writer that never sees the break and its output
        found = session_items((BREAK, GREEN_UNDER, r"\bfresh test writers?\b", r"\boutputs?\b"))
        self.assertTrue(found, "no item of the slice-build skill starts a fresh test writer with "
                               "the break and its output for a test that stays green under it")

    def test_a_test_green_under_its_break_is_a_failed_check(self):
        # Scenario: A test that stays green under its break
        # Fails when: a listed test that passes under its break counts as a passed check of the slice and the build goes on
        found = session_items((BREAK, GREEN_UNDER,
                               r"\bfailed check\b|\bfails? the check\b|\bcheck fails\b"))
        self.assertTrue(found, "no item of the slice-build skill calls a test that stays green "
                               "under its break a failed check")

    def test_no_code_commit_before_the_corrected_test_is_red_on_the_break(self):
        # Scenario: A test that stays green under its break
        # Fails when: the session makes the code commit of the slice while the corrected test is still green under its break
        found = session_items((r"\bcode commit\b", r"\bred\b", BREAK,
                               r"\b(no|not|never|only|before|until)\b"))
        self.assertTrue(found, "no item of the slice-build skill holds back the code commit "
                               "until the corrected test is red on the break")


class TheFailuresFileNamesTheCase(unittest.TestCase):
    """Scenario: The failures file names the case."""

    def case(self):
        text = read(FAILURES)
        self.assertTrue(text, "skills/slice-build/FAILURES.md is missing")
        return find_items(text, (BREAK, GREEN_UNDER, r"\bfresh test writers?\b"))

    def test_the_failures_file_has_a_case_for_a_test_green_under_its_break(self):
        # Scenario: The failures file names the case
        # Fails when: the failures file holds no case for a test that stays green under its break, so the session finds no default for it
        self.assertTrue(self.case(), "no item of skills/slice-build/FAILURES.md names a test that "
                                     "stays green under its break with a fresh test writer")

    def test_the_case_allows_at_most_three_tries_as_the_red_check_does(self):
        # Scenario: The failures file names the case
        # Fails when: the failures file lets fresh test writers retry a test that stays green under its break with no end, and not at most three times as for the red check
        found = [mine for mine, _ in self.case()
                 if holds(mine, r"\bthree\b|\b3\b", r"\bred check\b")]
        self.assertTrue(found, "the case of a test that stays green under its break in "
                               "skills/slice-build/FAILURES.md gives no limit of three tries as "
                               "for the red check")


# ---------------------------------------------------------------------------
# test-rules: Verify finds a test that names no scenario and two tests that catch the same thing
# ---------------------------------------------------------------------------

NO_SCENARIO = (SCENARIO_LINE, NEGATION + r"|\bmissing\b|\blacks?\b", r"\bfindings?\b")
SAME_FAILS_WHEN = (FAILS_WHEN_LINE, r"\b(same|one|identical|alike|twice)\b", r"\bfindings?\b")


class ATestWithNoScenario(unittest.TestCase):
    """Scenario: A test with no scenario."""

    def test_verify_reports_a_test_with_no_scenario_line_as_a_finding(self):
        # Scenario: A test with no scenario
        # Fails when: verify lets a test that the change adds with no `Scenario:` line pass with no finding
        self.assertTrue(find_items(verify_text(), NO_SCENARIO),
                        "no item of the verify skill makes a test with no `Scenario:` line a "
                        "finding")

    def test_the_finding_names_the_test(self):
        # Scenario: A test with no scenario
        # Fails when: the finding on a missing `Scenario:` line counts the tests that miss it but does not name which test
        found = find_items(verify_text(), NO_SCENARIO + (
            r"\bnam(es?|ing)\b[^.]*\btests?\b|\bwith (the|its) (name|path)\b",))
        self.assertTrue(found, "the finding on a test with no `Scenario:` line does not name the "
                               "test")


class TwoTestsWithOneFailsWhenLine(unittest.TestCase):
    """Scenario: Two tests with one Fails when line."""

    def test_verify_reports_two_tests_with_the_same_fails_when_line(self):
        # Scenario: Two tests with one Fails when line
        # Fails when: verify passes two tests that the change adds with one and the same `Fails when:` line
        self.assertTrue(find_items(verify_text(), SAME_FAILS_WHEN),
                        "no item of the verify skill makes two tests with the same `Fails when:` "
                        "line a finding")

    def test_the_two_tests_are_one_finding_that_names_both(self):
        # Scenario: Two tests with one Fails when line
        # Fails when: verify reports two tests with one `Fails when:` line as a finding for each test, or names only one of the two
        found = [mine for mine, _ in find_items(verify_text(), SAME_FAILS_WHEN)
                 if re.search(r"\bfinding\b(?!s)", mine, re.I)
                 and re.search(r"\bboth\b|\beach of the two\b|\bthe two tests\b", mine, re.I)]
        self.assertTrue(found, "the two tests with one `Fails when:` line are not one finding "
                               "that names both")


class TheVerifySkillNamesBothFindings(unittest.TestCase):
    """Scenario: The verify skill names both findings. The two findings hold only for the tests
    that the change adds: a test from before the change is the other side of that edge."""

    def test_both_findings_read_only_the_tests_that_the_change_adds(self):
        # Scenario: The verify skill names both findings
        # Fails when: verify reads every test of the repo for the two findings, so a test from before the change with no `Scenario:` line becomes a finding
        for name, own in (("no `Scenario:` line", NO_SCENARIO),
                          ("the same `Fails when:` line", SAME_FAILS_WHEN)):
            with self.subTest(finding=name):
                self.assertTrue(find_items(verify_text(), own, (ADDED,)),
                                "the finding on %s does not keep to the tests that the change "
                                "adds" % name)

    def test_both_findings_stand_in_the_steps_whose_findings_the_report_lists(self):
        # Scenario: The verify skill names both findings
        # Fails when: the two checks stand outside steps 4 to 7 of the verify skill, so the report of step 7 never lists their findings
        steps = verify_steps(4, 7)
        self.assertTrue(steps.strip(), "skills/verify/SKILL.md has no steps 4 to 7")
        for name, own in (("no `Scenario:` line", NO_SCENARIO),
                          ("the same `Fails when:` line", SAME_FAILS_WHEN)):
            with self.subTest(finding=name):
                self.assertTrue(find_items(steps, own),
                                "the finding on %s stands in no step 4 to 7 of the verify skill"
                                % name)

    def test_both_findings_run_with_and_without_the_verify_rules_file(self):
        # Scenario: The verify skill names both findings
        # Fails when: the two checks stand in one branch of step 5 on `openspec/verify.md`, so a repo on the other branch, such as this repo with its verify rules, never gets the findings
        steps = verify_steps(4, 7)
        for name, own in (("no `Scenario:` line", NO_SCENARIO),
                          ("the same `Fails when:` line", SAME_FAILS_WHEN)):
            with self.subTest(finding=name):
                found = [scope for _, scope in find_items(steps, own)
                         if not re.search(RULES_FILE_BRANCH, scope)]
                self.assertTrue(found, "the finding on %s stands only in a branch of step 5 on "
                                       "the verify rules file, or nowhere" % name)


if __name__ == "__main__":
    unittest.main()
