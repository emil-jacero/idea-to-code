"""Tests for slice S6 of build-stages-and-tests: the owner's answers bind the writers, a departure
from a choice of the agent is recorded, and the build adds no library.

The expected values come from the slice-build delta spec of the change (requirements The owner's
answers bind the writers, A departure from a choice of the agent is recorded and The build adds
no library, with every scenario of them), the interface sheet of design.md (block The text of
the skills: the code writer brief holds the rule that the owner's answers bind, the section
`Departures` and no library outside the Libraries section; verify holds the finding of a library
that the change adds and the plan does not name), skills/grilling/LEDGER.md (`replace` with
`--phase build`, and the section `## Changed in the build` of `decisions.md`), and the decisions
"May the code writer depart from a decision in `decisions.md`?", "How does a departure from a
choice of the agent reach the ledger?", "What does a writer do when it cannot keep an answer of
the owner?", "What may the build do about a library?" and "Where does the hand-back of a writer
that needs a library go?".

The seam is the text of the skills (the seam map of design.md, row The text of the skills), read
by unit tests. No test runs a session: whether a writer or the session follows a rule is the live
check at verify. One guard test runs the ledger tool on a scratch ledger, to show that the run of
`replace` that the session makes for a departure gives the section `## Changed in the build`.

The contract (the writer of the skill text follows it):

- An item is a paragraph or a list item of a Markdown file, as maintainer/test_test_rules.py
  reads it. A test looks for one item whose own text holds every key pattern of its rule, case
  ignored, except the name of the section Libraries, which is read with its capital. No rule is
  asked for word for word. A missing file reads as empty text, so each test fails on its
  assertion.
- The briefs are the sections `## Test writer` and `## Code writer` of
  skills/slice-build/BRIEFS.md; the report of a brief is the list under its line "Report:". A
  rule that holds for both writers may stand in each brief, or once in `## Rules for both
  writers`, which the session appends to each brief: a test of a brief reads that section too.
- The rules of the session (the replace of a departure, the print of `decisions.md`, the files of
  the code commit, the library hand-back and the line of the Libraries section) stand in any file
  of the slice-build skill: SKILL.md, BRIEFS.md, FAILURES.md or CHECKS.md. The body of SKILL.md
  stands near the size limit of check d of maintainer/check_tree.py, so no test asks for a rule
  in SKILL.md alone.
- The finding of a library stands in skills/verify/ (its SKILL.md), in steps 4 to 7, whose
  findings the report of step 7 lists, and outside the two branches of step 5 on the verify
  rules file.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from maintainer.test_idea_skill import body, sentences
from maintainer.test_pick_up import section
from maintainer.test_test_rules import (
    ADDED,
    NEGATION,
    RULES_FILE_BRANCH,
    block_after,
    find_items,
    holds,
    read,
    session_items,
    verify_steps,
    verify_text,
)

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
SLICE_BUILD_DIR = SKILLS / "slice-build"
SLICE_BUILD = SLICE_BUILD_DIR / "SKILL.md"
BRIEFS = SLICE_BUILD_DIR / "BRIEFS.md"
FAILURES = SLICE_BUILD_DIR / "FAILURES.md"
LEDGER_MD = SKILLS / "grilling" / "LEDGER.md"
LEDGER_TOOL = SKILLS / "ledger" / "ledger.py"

BRIEF_NAMES = ("Test writer", "Code writer")
RULES = "Rules for both writers"

# The decisions of decisions.md: an answer of the owner, and a choice of the agent.
OWNER_ANSWER = (r"\bowner['\u2019]?s answers?\b|\banswers? of the owner\b"
                r"|\bthe owner answered\b|\banswered by the owner\b|\bowner answers\b")
AGENT_CHOICE = (r"\bchoices? of the agent\b|\bagent['\u2019]?s choices?\b"
                r"|\bchoices? (that )?the agent (made|took)\b|\bchoices? by the agent\b")
BIND = r"\bbind(s|ing)?\b|\bbound\b"
DEFAULT = r"\bdefaults?\b"
DECISIONS_FILE = r"decisions\.md"
# Where a writer reads who decided: decisions.md, or its column By.
WHO_DECIDED = DECISIONS_FILE + r"|\bcolumn\b[^.]*\bBy\b|`By`|\bBy column\b"
DEPART = r"\bdepart(s|ed|ing|ures?)?\b"
DEPARTURES = r"`?Departures`?"
CANNOT_KEEP = r"\b(cannot|can ?not|can['\u2019]t|could not|unable to)\b[^.]{0,30}\b(keep|kept)\b"
HAND_BACK = r"\bhand(s|ed|ing)?[- ](it |them |one )?back\b|\bhand-backs?\b"
STOP = r"\bstops?\b"
GRILLING_FORM = r"idea-to-code:grilling|\bowner decisions?\b|\bowner kinds?\b"
# A sentence that says for which kinds alone a writer hands back.
ONLY_LIMIT = r"\bhand(s)? (it )?back only\b|\bonly for a decision\b"
QUESTION = r"\bquestions?\b|\basks?\b"

REPLACE = r"ledger\.py replace\b|`replace`"
PHASE_BUILD = r"--phase build\b"
BY_AGENT = r"--by agent\b"
CHANGE_FOLDER = r"\bchange folder\b|openspec/changes/"
PRINT = r"\bprints?\b|ledger\.py decisions\b|`decisions`"
CODE_COMMIT = r"\bcode commits?\b"
LEDGER_FILE = r"questions\.yaml"
EACH_DEPARTURE = r"\b(each|every|per)\b[^.]{0,40}\bdepartures?\b|\bfor (a|any) departure\b"
NONE = r"\bnone\b|\bno departures?\b"
WORDS_OF = r"\bwords?\b|\bquot(e|es|ed|ing)\b|\bword for word\b|\bverbatim\b|\bas written\b"
NEW_CHOICE = (r"\bnew choice\b|\b(you|it|the writer) (chose|picked|made)\b|\binstead\b"
              r"|\bin (its|their) place\b")
WHY = r"\bwhy\b|\breasons?\b"

LIBRARY = r"\blibrar(y|ies)\b"
LIBRARY_OR_DEPENDENCY = r"\blibrar(y|ies)\b|\bdependenc(y|ies)\b"
# The section Libraries of the design, read with its capital: the word `libraries` in a sentence
# does not count.
LIBRARIES_SECTION = r"(?-i:\bLibraries\b)|`## Libraries`"
ADD = r"\badds?\b|\badding\b"
VERSION = r"\bversions?\b"
LIBRARY_CHECK = r"\blibrary check\b|library_check\.py|idea-to-code:library-check"
SHEET = r"\bsheets?\b|sheet\.md"
ONE_QUESTION = r"\bone (lettered )?question\b|\ba question\b"
WRITER = r"\bwriters?\b|\bsub-agents?\b"
ANSWER = r"\banswers?\b|\breply\b|\breplies\b"
WAIT = r"\b(before|until|after|only when|waits?)\b"
YES = r"\byes\b|\bapprov(es?|al)\b|\bagrees?\b|\baccepts?\b"
WRITE_LINE = r"\badds?\b|\bwrites?\b|\bnames?\b|\bputs?\b|\brecords?\b|\benters?\b"
SECTIONS_MD = r"SECTIONS\.md"
BEFORE = r"\bbefore\b|\buntil\b|\bthen\b|\bfirst\b"
NOT_NAMED = (r"\bdoes not name\b|\bnot named\b|\bnames? no\b|\bnot in\b|\boutside\b"
             r"|\bmissing from\b|\bdoes not (hold|list)\b|\bno line\b|\bunnamed\b")
FINDING = r"\bfindings?\b"
NAMES_THE_LIBRARY = (r"\b(finding|it)\b[^.]*\bnam(es?|ing)\b[^.]*\blibrar"
                     r"|\bnam(es?|ing) (the|each|that|every) librar|\bwith (its|the) name\b")


def brief_section(name):
    return section(read(BRIEFS), name)


def brief_items(name, *own):
    """The items of the brief `name` and of the Rules for both writers that hold the patterns."""
    texts = (brief_section(name), section(read(BRIEFS), RULES))
    return [mine for text in texts for mine, _ in find_items(text, own)]


def report_items(name, *own):
    """The items of the report list of the brief `name`, and of the Rules for both writers, that
    hold the patterns."""
    texts = (block_after(brief_section(name), "Report:"), section(read(BRIEFS), RULES))
    return [mine for text in texts for mine, _ in find_items(text, own)]


class BriefCase(unittest.TestCase):

    def assertEachBrief(self, what, *own):
        """Each of the two briefs, with its Rules for both writers, holds an item with `own`."""
        self.assertTrue(brief_section("Test writer").strip() and brief_section("Code writer").strip(),
                        "skills/slice-build/BRIEFS.md lacks `## Test writer` or `## Code writer`")
        for name in BRIEF_NAMES:
            with self.subTest(brief=name):
                self.assertTrue(brief_items(name, *own),
                                "no item of `## %s` of skills/slice-build/BRIEFS.md, or of its "
                                "Rules for both writers, %s; patterns: %s" % (name, what, own))

    def assertCodeWriter(self, what, *own):
        self.assertTrue(brief_items("Code writer", *own),
                        "no item of `## Code writer` of skills/slice-build/BRIEFS.md, or of its "
                        "Rules for both writers, %s; patterns: %s" % (what, own))

    def assertSession(self, what, *own):
        self.assertTrue(session_items(own),
                        "no item of the slice-build skill (SKILL.md, BRIEFS.md, FAILURES.md, "
                        "CHECKS.md) %s; patterns: %s" % (what, own))


# ---------------------------------------------------------------------------
# slice-build: The owner's answers bind the writers
# ---------------------------------------------------------------------------


class TheBriefsSayWhichDecisionsBind(BriefCase):
    """Scenario: The briefs say which decisions bind."""

    def test_each_brief_says_that_the_owners_answers_bind(self):
        # Scenario: The briefs say which decisions bind
        # Fails when: a writer brief, with its rules for both writers, never says that the owner's answers bind it, so a writer treats an answer of the owner as one more default
        self.assertEachBrief("says that the owner's answers bind", OWNER_ANSWER, BIND)

    def test_each_brief_says_that_a_choice_of_the_agent_is_a_default(self):
        # Scenario: The briefs say which decisions bind
        # Fails when: a writer brief never calls a choice of the agent a default, so a writer holds every decision of decisions.md as fixed and hands back a choice it could have changed
        self.assertEachBrief("says that a choice of the agent is a default", AGENT_CHOICE, DEFAULT)

    def test_the_rule_of_the_binding_answers_names_where_a_writer_reads_who_decided(self):
        # Scenario: The briefs say which decisions bind
        # Fails when: the rule of the binding answers names neither decisions.md nor its column By, so a writer cannot tell which decision the owner answered
        self.assertEachBrief("names decisions.md beside the rule that the owner's answers bind",
                             OWNER_ANSWER, BIND, WHO_DECIDED)


class AnAnswerThatTheCodeCannotKeep(BriefCase):
    """Scenario: An answer that the code cannot keep."""

    def test_a_code_writer_that_cannot_keep_an_answer_of_the_owner_stops_and_hands_it_back(self):
        # Scenario: An answer that the code cannot keep
        # Fails when: the code writer brief gives no road for an answer of the owner that the code cannot keep, so the writer goes on with code of its own and never stops
        self.assertCodeWriter("hands back an answer of the owner that the code cannot keep",
                              OWNER_ANSWER, CANNOT_KEEP, HAND_BACK + "|" + STOP)

    def test_the_hand_back_is_a_question_in_the_form_of_the_grilling_skill(self):
        # Scenario: An answer that the code cannot keep
        # Fails when: an answer that the code cannot keep comes back as a line of the report and not as a question drafted in the form of the idea-to-code:grilling skill, as an owner decision
        self.assertCodeWriter("hands the answer back as a question in the form of the grilling "
                              "skill, or as an owner decision", OWNER_ANSWER, CANNOT_KEEP,
                              GRILLING_FORM)
        drafted = brief_items("Code writer", r"\bowner decisions?\b|\bowner kinds?\b",
                              r"idea-to-code:grilling", HAND_BACK)
        self.assertTrue(drafted, "no rule of the code writer drafts the question of an owner "
                                 "decision in the form of the `idea-to-code:grilling` skill")

    def test_the_code_writer_writes_no_code_that_departs_from_an_answer_of_the_owner(self):
        # Scenario: An answer that the code cannot keep
        # Fails when: the code writer may depart from an answer of the owner and list it as a departure, as it may for a choice of the agent
        self.assertCodeWriter("says that the writer never departs from an answer of the owner",
                              OWNER_ANSWER, DEPART, NEGATION)

    def test_no_sentence_limits_the_hand_back_to_kinds_that_leave_out_the_answer_of_the_owner(self):
        # Scenario: An answer that the code cannot keep
        # Fails when: a sentence still limits the hand-back of a writer to the five owner kinds and the design flaw, so a writer that cannot keep an answer of the owner has no leave to stop
        text = "\n".join(body(read(path)) for path in (BRIEFS, SLICE_BUILD, FAILURES))
        only = [s for s in sentences(text) if re.search(ONLY_LIMIT, s, re.I)]
        self.assertTrue(only, "no sentence of BRIEFS.md, SKILL.md or FAILURES.md says for which "
                              "kinds alone a writer hands back")
        stale = [s for s in only
                 if re.search(r"\bfive\b", s, re.I) and not re.search(OWNER_ANSWER, s, re.I)]
        self.assertEqual(stale, [], "sentences that limit the hand-back of a writer to the five "
                                    "owner kinds and leave out an answer of the owner that the "
                                    "code cannot keep")

    def test_the_session_asks_the_owner_on_an_answer_that_a_writer_cannot_keep(self):
        # Scenario: An answer that the code cannot keep
        # Fails when: the session puts only the five owner kinds to the owner, so the hand-back of an answer that a writer cannot keep waits with no question
        self.assertSession("puts an answer of the owner that a writer cannot keep to the owner as "
                           "a question", OWNER_ANSWER, CANNOT_KEEP, QUESTION)

    def test_guard_an_answer_of_the_owner_that_changes_a_decision_replaces_its_entry(self):
        # Scenario: An answer that the code cannot keep
        # Fails when: the failures file no longer sends an answer of the owner that changes a decision of the change to After the plan of LEDGER.md, whose replace writes the entry of the owner
        text = read(FAILURES)
        self.assertTrue(text, "skills/slice-build/FAILURES.md is missing")
        pointer = [mine for mine, _ in find_items(
            text, (OWNER_ANSWER, r"\bAfter the plan\b", r"LEDGER\.md"))]
        self.assertTrue(pointer, "no item of skills/slice-build/FAILURES.md sends an answer of "
                                 "the owner to After the plan of LEDGER.md")
        after = section(read(LEDGER_MD), "After the plan")
        self.assertTrue(find_items(after, (r"`replace`", PHASE_BUILD, r"\bowner['\u2019]?s answer\b")),
                        "After the plan of skills/grilling/LEDGER.md runs no `replace` with "
                        "`--phase build` and the owner's answer")


# ---------------------------------------------------------------------------
# slice-build: A departure from a choice of the agent is recorded
# ---------------------------------------------------------------------------


class AWriterKeepsTheRunnerInAnotherFile(BriefCase):
    """Scenario: A writer keeps the runner in another file. The report of a code writer holds a
    departure from the choice of the agent on the file of a function."""

    def test_the_report_of_the_code_writer_holds_a_section_departures(self):
        # Scenario: A writer keeps the runner in another file
        # Fails when: the report of the code writer has no section Departures, so a departure from a choice of the agent reaches the session as one more assumption
        self.assertTrue(report_items("Code writer", DEPARTURES, DEPART),
                        "the report of the code writer, or the Rules for both writers, holds no "
                        "section `Departures`")

    def test_a_departure_names_the_decision_in_the_words_of_decisions_md(self):
        # Scenario: A writer keeps the runner in another file
        # Fails when: a departure names the decision it left in the writer's own words, so the session cannot find the entry of the ledger that the replace takes
        self.assertTrue(report_items("Code writer", DEPARTURES, DECISIONS_FILE, WORDS_OF),
                        "the section `Departures` does not name each decision in the words of "
                        "`decisions.md`")

    def test_a_departure_names_the_new_choice_and_why(self):
        # Scenario: A writer keeps the runner in another file
        # Fails when: a departure names the decision it left but not the new choice and the reason for it, so the replace has no answer and no why to write
        self.assertTrue(report_items("Code writer", DEPARTURES, NEW_CHOICE, WHY),
                        "the section `Departures` does not give the new choice and why")

    def test_the_section_departures_takes_only_a_choice_of_the_agent(self):
        # Scenario: A writer keeps the runner in another file
        # Fails when: the section Departures takes a departure from any decision, so a writer may change an answer of the owner by listing it there
        self.assertTrue(report_items("Code writer", DEPARTURES, AGENT_CHOICE),
                        "the section `Departures` does not keep to the choices of the agent")

    def test_the_session_replaces_the_entry_with_phase_build_by_the_agent(self):
        # Scenario: A writer keeps the runner in another file
        # Fails when: the session records a departure with no ledger.py replace, or with a phase other than build or a name other than the agent, so the ledger keeps the old choice
        self.assertSession("runs `ledger.py replace` with `--phase build` and `--by agent` for a "
                           "departure", DEPART, REPLACE, PHASE_BUILD, BY_AGENT)

    def test_the_session_runs_the_replace_on_the_ledger_in_the_change_folder(self):
        # Scenario: A writer keeps the runner in another file
        # Fails when: the session runs the replace of a departure on the run folder of the build, so the ledger in the change folder never holds the new entry
        self.assertSession("runs the replace of a departure on the ledger in the change folder",
                           DEPART, REPLACE, CHANGE_FOLDER)

    def test_the_session_prints_decisions_md_again_after_a_departure(self):
        # Scenario: A writer keeps the runner in another file
        # Fails when: the session never prints decisions.md after the replace of a departure, so decisions.md still shows the old choice of the agent
        self.assertSession("prints `decisions.md` again after a departure",
                           DEPART, DECISIONS_FILE, PRINT)

    def test_the_code_commit_of_the_slice_carries_the_ledger_and_decisions_md(self):
        # Scenario: A writer keeps the runner in another file
        # Fails when: the code commit of a slice with a departure leaves questions.yaml or decisions.md out, so the new entry stays uncommitted in the change folder
        self.assertSession("puts `questions.yaml` and `decisions.md` into the code commit of a "
                           "slice with a departure", DEPART, CODE_COMMIT, LEDGER_FILE,
                           DECISIONS_FILE)


class AWriterKeepsTheRunnerInAnotherFileInTheLedger(unittest.TestCase):
    """Scenario: A writer keeps the runner in another file. The ledger tool, run as the session
    runs it for a departure (`replace --phase build --by agent`, then `decisions`), names the
    change under `## Changed in the build` of `decisions.md`. A guard: no task of the change
    changes the ledger tool, and the section stands in skills/grilling/LEDGER.md before it."""

    QUESTION = "Which file holds the function that runs a command of the config file?"
    OLD = "runner.py, beside the other commands"
    NEW = "A module of its own that runner.py imports"
    OTHER_QUESTION = "Which key holds the test list?"

    def tool(self, *args):
        done = subprocess.run([sys.executable, str(LEDGER_TOOL), *args, "--run", str(self.run)],
                              capture_output=True, text=True, cwd=str(self.run))
        self.assertEqual(done.returncode, 0, "ledger.py %s: %s%s"
                         % (args[0], done.stdout, done.stderr))
        return done.stdout

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.run = Path(scratch.name)
        self.tool("init", "--idea", "A runner for the commands of the config file")
        self.tool("choice", "--phase", "idea", "--scope", "program-design",
                  "--question", self.QUESTION, "--option", "a=" + self.OLD,
                  "--option", "b=" + self.NEW, "--reason", "One file keeps the runner together.",
                  "--con", "b=Two files to read", "--pick", "a", "--opened-by", "idea",
                  "--predicted-outcome", "none")
        self.tool("choice", "--phase", "idea", "--scope", "program-design",
                  "--question", self.OTHER_QUESTION, "--option", "a=repo.commands.test_scope",
                  "--option", "b=repo.test_list", "--reason", "It stands with the other commands.",
                  "--con", "b=A key outside the commands", "--pick", "a", "--opened-by", "idea",
                  "--predicted-outcome", "none")
        self.tool("doubt", "--id", "q2", "--text", "A repo may keep its test list elsewhere.")
        self.tool("decisions")

    def changed_in_the_build(self):
        text = (self.run / "decisions.md").read_text(encoding="utf-8")
        lines = text.splitlines()
        starts = [i for i, line in enumerate(lines) if line.strip() == "## Changed in the build"]
        self.assertEqual(len(starts), 1, "decisions.md holds `## Changed in the build` %d times:\n%s"
                         % (len(starts), text))
        rest = lines[starts[0] + 1:]
        end = next((i for i, line in enumerate(rest) if line.startswith("## ")), len(rest))
        return "\n".join(rest[:end])

    def test_guard_a_replace_by_the_agent_in_the_build_stands_under_changed_in_the_build(self):
        # Scenario: A writer keeps the runner in another file
        # Fails when: the ledger tool prints a replace of the phase build by the agent into no section Changed in the build of decisions.md, or with no decision before and now and no agent as the one who decided
        self.tool("replace", "--id", "q1", "--phase", "build", "--scope", "program-design",
                  "--question", self.QUESTION, "--option", "a=" + self.OLD,
                  "--option", "b=" + self.NEW, "--reason", "The tests import the module alone.",
                  "--recommended", "b", "--choice", "b", "--by", "agent",
                  "--why", "The tests import the module alone.")
        self.tool("decisions")
        changed = self.changed_in_the_build()
        for part in (self.QUESTION, self.OLD, self.NEW, "agent"):
            with self.subTest(part=part):
                self.assertIn(part, changed)


class AReportWithNoDeparture(BriefCase):
    """Scenario: A report with no departure."""

    def test_each_report_says_none_under_departures_when_it_has_no_departure(self):
        # Scenario: A report with no departure
        # Fails when: the report of a writer with no departure leaves the section Departures out or empty, so the session cannot tell no departure from a section that was forgotten
        for name in BRIEF_NAMES:
            with self.subTest(brief=name):
                self.assertTrue(report_items(name, DEPARTURES, NONE),
                                "the report of the %s, or the Rules for both writers, does not "
                                "say `none` under `Departures` with no departure" % name.lower())

    def test_the_session_writes_one_entry_for_each_departure_that_a_report_lists(self):
        # Scenario: A report with no departure
        # Fails when: the session runs the replace at each code commit or for each slice, and not for each departure that a report lists, so a report with no departure still gets an entry
        self.assertSession("runs the replace for each departure, and so for none when the report "
                           "lists none", REPLACE, BY_AGENT, EACH_DEPARTURE)


# ---------------------------------------------------------------------------
# slice-build: The build adds no library
# ---------------------------------------------------------------------------


class AWriterNeedsALibrary(BriefCase):
    """Scenario: A writer needs a library. A code writer reports that the slice needs a library
    for dates that the plan does not name."""

    def test_each_writer_adds_no_library_that_the_libraries_section_does_not_name(self):
        # Scenario: A writer needs a library
        # Fails when: a writer brief lets a writer add a library that the Libraries section of the design does not name, as long as it lists it as an assumption
        self.assertEachBrief("forbids a library that the Libraries section does not name",
                             LIBRARY_OR_DEPENDENCY, LIBRARIES_SECTION, ADD, NEGATION)

    def test_each_writer_changes_the_version_of_no_library_outside_the_libraries_section(self):
        # Scenario: A writer needs a library
        # Fails when: a writer brief forbids a new library but lets a writer raise the version of a library of the repo that the Libraries section does not name
        self.assertEachBrief("forbids a change of the version of a library that the Libraries "
                             "section does not name", LIBRARY_OR_DEPENDENCY, LIBRARIES_SECTION,
                             VERSION, NEGATION)

    def test_each_writer_that_needs_such_a_library_hands_it_back(self):
        # Scenario: A writer needs a library
        # Fails when: a writer that needs a library that the Libraries section does not name works around it in silence or adds it, and does not hand it back
        self.assertEachBrief("hands back a library that the Libraries section does not name",
                             LIBRARY_OR_DEPENDENCY, LIBRARIES_SECTION, HAND_BACK)

    def test_the_session_runs_the_library_check_on_a_library_that_a_writer_hands_back(self):
        # Scenario: A writer needs a library
        # Fails when: the session puts a library that a writer handed back to the owner with no run of the library check
        self.assertSession("runs the library check on a library that a writer hands back",
                           LIBRARY, HAND_BACK + r"|\bneeds?\b", LIBRARY_CHECK)

    def test_the_session_asks_the_owner_one_question_with_the_sheet_of_the_library(self):
        # Scenario: A writer needs a library
        # Fails when: the question to the owner on a handed-back library carries no sheet of the library check, so the owner decides on a name alone
        self.assertSession("asks the owner one question with the sheet of the library",
                           LIBRARY, SHEET, ONE_QUESTION)

    def test_the_session_starts_no_fresh_code_writer_before_the_answer_on_the_library(self):
        # Scenario: A writer needs a library
        # Fails when: the session starts a fresh code writer on the slice while the question on the library still waits for the owner
        self.assertSession("starts no fresh writer before the owner answers on the library",
                           LIBRARY, LIBRARY_CHECK + "|" + SHEET, WRITER, ANSWER, WAIT)


class TheOwnerSaysYes(BriefCase):
    """Scenario: The owner says yes."""

    def test_on_a_yes_the_session_writes_the_library_into_the_libraries_section(self):
        # Scenario: The owner says yes
        # Fails when: on the owner's yes the session lets the writer add the library with no line for it in the Libraries section of the design, so verify finds it as a library the plan does not name
        self.assertSession("writes the library into the Libraries section on the owner's yes",
                           LIBRARIES_SECTION, YES, WRITE_LINE)

    def test_the_line_of_the_libraries_section_names_the_version_and_the_sheet(self):
        # Scenario: The owner says yes
        # Fails when: the line that the session adds to the Libraries section names the library but not its version or its sheet
        with_parts = session_items((LIBRARIES_SECTION, YES, VERSION, SHEET))
        with_form = session_items((LIBRARIES_SECTION, YES, SECTIONS_MD))
        self.assertTrue(with_parts or with_form,
                        "no item of the slice-build skill gives the line of the Libraries section "
                        "on a yes with the version and the sheet of the library, or in the form "
                        "of SECTIONS.md")

    def test_the_libraries_section_is_written_before_the_next_writer_starts(self):
        # Scenario: The owner says yes
        # Fails when: the session starts the next writer first and writes the Libraries section later, or only at the end of the build
        self.assertSession("writes the Libraries section before the next writer starts",
                           LIBRARIES_SECTION, YES, WRITER, BEFORE)


class ALibraryThatThePlanDoesNotName(unittest.TestCase):
    """Scenario: A library that the plan does not name. The dependency files of a built change
    add a library that the Libraries section does not name."""

    OWN = (LIBRARY, LIBRARIES_SECTION, NOT_NAMED, FINDING)

    def test_verify_reports_a_library_that_the_libraries_section_does_not_name(self):
        # Scenario: A library that the plan does not name
        # Fails when: verify lets the dependency files of a change add a library that the Libraries section does not name with no finding
        self.assertTrue(find_items(verify_text(), self.OWN),
                        "no item of the verify skill makes a library that the Libraries section "
                        "does not name a finding")

    def test_the_finding_names_the_library(self):
        # Scenario: A library that the plan does not name
        # Fails when: the finding says that the change adds a library outside the plan but not which library it is
        self.assertTrue(find_items(verify_text(), self.OWN + (NAMES_THE_LIBRARY,)),
                        "the finding on a library that the plan does not name does not name the "
                        "library")

    def test_the_finding_reads_only_the_libraries_that_the_change_adds(self):
        # Scenario: A library that the plan does not name
        # Fails when: verify compares the Libraries section with every library of the repo, so a library from before the change becomes a finding
        self.assertTrue(find_items(verify_text(), self.OWN, (ADDED,)),
                        "the finding on a library does not keep to the libraries that the change "
                        "adds")

    def test_the_finding_stands_in_the_steps_whose_findings_the_report_lists(self):
        # Scenario: A library that the plan does not name
        # Fails when: the check of a library stands outside steps 4 to 7 of the verify skill, so the report of step 7 never lists its finding
        steps = verify_steps(4, 7)
        self.assertTrue(steps.strip(), "skills/verify/SKILL.md has no steps 4 to 7")
        self.assertTrue(find_items(steps, self.OWN),
                        "the finding on a library stands in no step 4 to 7 of the verify skill")

    def test_the_finding_runs_with_and_without_the_verify_rules_file(self):
        # Scenario: A library that the plan does not name
        # Fails when: the check of a library stands in one branch of step 5 on openspec/verify.md, so a repo on the other branch, such as this repo with its verify rules, never gets the finding
        found = [scope for _, scope in find_items(verify_steps(4, 7), self.OWN)
                 if not re.search(RULES_FILE_BRANCH, scope)]
        self.assertTrue(found, "the finding on a library stands only in a branch of step 5 on the "
                               "verify rules file, or nowhere")


if __name__ == "__main__":
    unittest.main()
