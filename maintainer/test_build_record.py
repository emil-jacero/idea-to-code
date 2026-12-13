"""Tests for slice S8 of build-stages-and-tests: the record of a build and the numbers of its
report, at the text of the skills. The runner's command `numbers` is tested at its command line
in maintainer/test_runner.py.

The expected values come from the slice-build delta spec of the change (requirements The build
keeps a record in the run folder, The build report holds the numbers and The test writer adds a
test to the list of its slice, with every scenario of them), the interface sheet of design.md
(block The text of the skills: `build-record.md` in the run folder, under the headings of the
build report, and the report `build-report.md` gains `## Numbers`; the test writer brief names
the tests it adds to the list under `Added to the test list`; block The command runner: `numbers
--run <run folder> --base <branch>`), and the decisions "Where does a build keep its record, so
that a build that stops early keeps it?", "What form does the record of a build take in the run
folder?" and "How do the writers run the test list, and how does a test writer add to it?".

The seam is the text of the skills (the seam map of design.md, row The text of the skills), read
by unit tests. No test runs a session: whether the session keeps the record is the live check at
verify.

The contract (the writer of the skill text follows it):

- An item is a paragraph or a list item of a Markdown file, as maintainer/test_test_rules.py
  reads it. A test looks for one item whose own text holds every key pattern of its rule, case
  ignored. No rule is asked for word for word. A missing file reads as empty text, so each test
  fails on its assertion.
- The rules of the session stand in any file of the slice-build skill that holds the build:
  SKILL.md, BRIEFS.md, FAILURES.md or CHECKS.md, or a new Markdown file beside them that one of
  these four links. FIX-ROUND.md (the fix round after verify) and NO-SPECS.md (a repo without
  specs) do not count. The body of SKILL.md stands near the size limit of check d of
  maintainer/check_tree.py, so no test asks for a rule in SKILL.md alone.
- The record is `build-record.md`, or in a later sentence of its item the record of the build
  (`the record`, not a record line of a base failure). The report is `build-report.md` or the
  build report. The test writer brief is the section `## Test writer` of
  skills/slice-build/BRIEFS.md, and its report the list under its line "Report:".
- Three rules stand where the session reads them at their moment, not only in a section that
  skills/slice-build/SKILL.md names at the report (fix round after verify). The rule that adds
  each item to the record after each part, and the rule that passes each added test with
  `--add`, stand in `## Per slice` of SKILL.md or in a section that a sentence of `## Per slice`
  names. The rule that reads the record on a resume stands in step 6 of `## Before the first
  slice` (the read of the tests commits, where a resume starts) or in a section that a sentence
  of step 6 names. A sentence names a section by a link to a file of the skill followed by
  `, <heading>`, by a link with the anchor of the heading, or, for a section of SKILL.md, by its
  anchor alone or its heading in parentheses; a link to a file with no heading names no section.
  So a pointer in SKILL.md, such as `([CHECKS.md](CHECKS.md), The build record)`, carries the
  rules of that section; the body of SKILL.md has room for little more.
- The section `## Code writer` of skills/slice-build/BRIEFS.md gives the runner line of the slice
  with `--add` for each added test, in the brief itself: the code writer reads no other file of
  the skill. The red check runs the new tests with `--tests`, the exact list, which takes no
  `--add`: no code span of a build file gives `runner.py run test_scope` both.

Each test names its scenario and the wrong behaviour that makes it fail, in its two lines.
"""

import re
import unittest

from maintainer.test_idea_skill import body, sentences
from maintainer.test_pick_up import section
from maintainer.test_test_rules import (
    BRIEFS,
    SESSION_FILES,
    SLICE_BUILD,
    SLICE_BUILD_DIR,
    block_after,
    find_items,
    read,
)

# The files of the slice-build skill that do not hold the build.
NOT_THE_BUILD = ("FIX-ROUND.md", "NO-SPECS.md")
LINK = re.compile(r"\]\(([^)#\s]+\.md)(?:#[^)\s]*)?\)")

RECORD_FILE = r"build-record\.md"
RECORD = (RECORD_FILE + r"|\bbuild record\b|\brecord of the build\b"
          r"|\b(the|its) record\b(?!\s+lines?\b)")
RUN_FOLDER = r"\brun folder\b"
# The record in the change folder, where a commit would carry it.
RECORD_IN_CHANGE_FOLDER = RECORD_FILE + r"`?\s+(in|into|to)\s+the change folder\b"
REPORT_FILE = r"build-report\.md"
REPORT = REPORT_FILE + r"|\bbuild report\b|\bthe report\b|\bits report\b"
HEADINGS = r"\bheadings?\b"
EACH_PART = r"\b(each|every) part\b|\bafter (each|every) of the parts\b"
STOP = r"\bstop(s|ped)?\b"
WRITE = r"\badds?\b|\bwrites?\b|\bkeeps?\b|\bleaves?\b|\bappends?\b|\bitems?\b"
RESUME = r"\bresum(e|es|ed|ing)\b"
READ = r"\breads?\b"
EARLIER_RUN = r"\bearlier run\b|\bstopped run\b|\bprevious run\b|\brun before\b"
HOLDS_ITEMS = (r"\bholds?\b|\btakes?\b|\bcop(y|ies)\b|\bcarr(y|ies)\b|\bitems?\b"
               r"|\bassumptions?\b")
# The sentence of a resume today: its report does not hold the items of the earlier run.
LACKS = r"\bdoes not hold\b|\bholds no\b|\blacks?\b|\bleaves? out\b|\bwithout\b"
EARLIER_ITEMS = r"\bassumptions\b|\bbugs\b|\bfailed checks\b|\bitems\b"
# A run folder with no record (a resume on another machine) may still lack the items.
NO_RECORD = (r"\bno (`?build-record\.md`?|record)\b|\bmissing\b|\babsent\b|\blost\b"
             r"|\banother machine\b|\bdoes not exist\b")
NUMBERS_HEADING = r"## Numbers\b"
NUMBERS_RUN = r"runner\.py numbers\b"
NUMBERS = NUMBERS_RUN + r"|\bnumbers\b"
ADD_OPTION = r"--add\b"
ADDED_SECTION = r"Added to the test list"
ADDED_TEST = ADD_OPTION + "|" + ADDED_SECTION + r"|\badded tests?\b|\btests? (it|that it) adds\b"
# The runs of the test list of the slice, where an added test goes with `--add`.
SLICE_RUNS = (r"\brunner line\b|runner\.py run test_scope\b|\b(each|every) run\b"
              r"|\brest of the slice\b")
MAY_BREAK = r"\bmay (break|affect)\b"


def build_files():
    """The files of the slice-build skill that hold the build: the four of SESSION_FILES, and
    each other Markdown file beside them that one of the four links, but FIX-ROUND.md and
    NO-SPECS.md."""
    files = list(SESSION_FILES)
    names = {path.name for path in files}
    for path in SESSION_FILES:
        for target in LINK.findall(read(path)):
            linked = SLICE_BUILD_DIR / target
            if (linked.parent.resolve() == SLICE_BUILD_DIR.resolve() and linked.is_file()
                    and linked.name not in names and linked.name not in NOT_THE_BUILD):
                files.append(linked)
                names.add(linked.name)
    return files


def build_items(*own):
    """The items of the build files that hold every pattern, each with the name of its file."""
    found = []
    for path in build_files():
        found += [(path.name, mine) for mine, _ in find_items(body(read(path)), own)]
    return found


def build_sentences():
    """Each sentence of the build files, with the name of its file."""
    return [(path.name, sentence) for path in build_files()
            for sentence in sentences(body(read(path)))]


def anchor(heading):
    """The anchor that GitHub gives a Markdown heading."""
    return re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", heading.strip().lower()))


def sections_of(text):
    """Each `## ` and `### ` section of text, as (its heading, its text up to the next heading of
    its level or above)."""
    found = []
    marks = list(re.finditer(r"(?m)^(#{2,3}) (.+?)\s*$", text))
    for at, mark in enumerate(marks):
        level = len(mark.group(1))
        end = next((later.start() for later in marks[at + 1:] if len(later.group(1)) <= level),
                   len(text))
        found.append((mark.group(2), text[mark.end():end]))
    return found


def named_sections(place):
    """The text of each section of a build file that a sentence of `place` names: a link to the
    file followed by `, <heading>`, a link with the anchor of the heading, or, for a section of
    SKILL.md, its anchor alone or its heading in parentheses."""
    found = []
    for path in build_files():
        name = re.escape(path.name)
        for heading, text in sections_of(body(read(path))):
            ways = [r"\]\(%s\),\s+%s\b" % (name, re.escape(heading)),
                    r"\]\(%s#%s\)" % (name, re.escape(anchor(heading)))]
            if path.name == SLICE_BUILD.name:
                ways += [r"\]\(#%s\)" % re.escape(anchor(heading)),
                         r"\(%s\)" % re.escape(heading)]
            if any(re.search(way, place) for way in ways):
                found.append(text)
    return found


def place_items(place, *own):
    """The items of `place` and of each section that it names that hold every pattern."""
    texts = [place] + named_sections(place)
    return [mine for text in texts for mine, _ in find_items(text, own)]


def per_slice():
    return section(body(read(SLICE_BUILD)), "Per slice")


def resume_step():
    """Step 6 of `## Before the first slice` of SKILL.md, the read of the tests commits where a
    resume starts, or ''."""
    before = section(body(read(SLICE_BUILD)), "Before the first slice")
    found = re.search(r"(?ms)^6\. (.*?)(?=^\d+\. |^Done when|\Z)", before)
    return found.group(1) if found else ""


class BuildTextCase(unittest.TestCase):

    def assertRule(self, what, *own):
        self.assertTrue(build_items(*own),
                        "no item of the slice-build skill (%s) %s; patterns: %s"
                        % (", ".join(path.name for path in build_files()), what, own))

    def assertInPlace(self, place, where, what, *own):
        self.assertTrue(place.strip(), "skills/slice-build/SKILL.md has no %s" % where)
        self.assertTrue(place_items(place, *own),
                        "no item of %s of skills/slice-build/SKILL.md, nor of a section that it "
                        "names, %s; patterns: %s" % (where, what, own))


# ---------------------------------------------------------------------------
# slice-build: The build keeps a record in the run folder
# ---------------------------------------------------------------------------


class ABuildThatStopsAtS3AndResumes(BuildTextCase):

    def test_the_session_keeps_build_record_md_in_the_run_folder(self):
        # Scenario: A build that stops at S3 and resumes
        # Fails when: no file of the slice-build skill keeps `build-record.md` in the run folder of the build, or one keeps it in the change folder where a commit carries it
        self.assertRule("keeps `build-record.md` in the run folder", RECORD_FILE, RUN_FOLDER)
        wrong = [found for found in build_sentences()
                 if re.search(RECORD_IN_CHANGE_FOLDER, found[1], re.I)]
        self.assertEqual(wrong, [], "sentences that keep `build-record.md` in the change folder")

    def test_a_build_that_stops_adds_the_stop_to_its_record_and_leaves_it(self):
        # Scenario: A build that stops at S3 and resumes
        # Fails when: the session adds nothing to the record at a stop of the build, so a build that stops at S3 leaves no record of where and why it stopped
        self.assertRule("adds each stop to the record of the build", RECORD, STOP, WRITE)

    def test_a_build_that_resumes_reads_the_record(self):
        # The fix round after verify: the rule stood only in CHECKS.md, The build record, which
        # SKILL.md names only at the report, so a resume never met it.
        # Scenario: A build that stops at S3 and resumes
        # Fails when: a build that resumes starts with no read of `build-record.md`, as neither step 6 of Before the first slice, where a resume starts, nor a section that it names says to read it, so the items that the earlier run wrote there are lost
        self.assertInPlace(resume_step(), "step 6 of Before the first slice",
                           "reads the record of the build", RECORD, READ)

    def test_the_report_of_a_resumed_build_holds_the_items_of_the_earlier_run(self):
        # Scenario: A build that stops at S3 and resumes
        # Fails when: the final `build-report.md` of a resumed build leaves out the assumptions of S1 and S2 and the other items that the record holds from the earlier run
        self.assertRule("gives the report of a resumed build the items of the earlier run from "
                        "the record", RECORD, REPORT, RESUME + "|" + EARLIER_RUN, HOLDS_ITEMS)

    def test_no_sentence_says_that_the_report_of_a_resume_lacks_the_items_of_the_earlier_run(
            self):
        # Scenario: A build that stops at S3 and resumes
        # Fails when: the skill still tells a resumed build to say that its report does not hold the assumptions, bugs and failed checks of the earlier run, while the record in the run folder holds them
        wrong = [found for found in build_sentences()
                 if re.search(EARLIER_RUN, found[1], re.I) and re.search(LACKS, found[1], re.I)
                 and re.search(EARLIER_ITEMS, found[1], re.I)
                 and not re.search(NO_RECORD, found[1], re.I)]
        self.assertEqual(wrong, [], "sentences that give a resumed build a report without the "
                                    "items of the earlier run, with no missing record named")


class TheRecordAfterAPart(BuildTextCase):

    def test_the_record_stands_under_the_headings_of_the_build_report(self):
        # Scenario: The record after a part
        # Fails when: `build-record.md` takes a form of its own and not the headings of the build report, so the report cannot take the failed red check of S2 from it as it stands
        self.assertRule("keeps the record under the headings of the build report", RECORD,
                        HEADINGS, REPORT)

    def test_the_session_adds_each_item_to_the_record_after_each_part_of_a_slice(self):
        # The fix round after verify: the rule must stand in Per slice, or in a section that Per
        # slice names, and not only in CHECKS.md, The build record, which SKILL.md names only at
        # the report.
        # Scenario: The record after a part
        # Fails when: the session writes the record only at the end of the build or at the end of a slice, and not after each part, or the rule stands only in a section that SKILL.md names at the report, so a red check of S2 that failed once is missing from it
        self.assertInPlace(per_slice(), "`## Per slice`",
                           "adds each item to the record after each part of a slice", RECORD,
                           EACH_PART, WRITE)

    def test_guard_the_report_names_each_failed_check_with_its_slice_and_its_round(self):
        # Scenario: The record after a part
        # Fails when: the items of the build report drop the slice or the round of a failed check, so neither `build-report.md` nor the record says that the red check of S2 failed in round 1
        self.assertRule("names each failed check of the report with its slice and its round",
                        r"\bred check\b", r"\bcheck that failed\b|\bfailed checks?\b",
                        r"\bslice\b", r"\bround\b")


# ---------------------------------------------------------------------------
# slice-build: The build report holds the numbers
# ---------------------------------------------------------------------------


class TheNumbersOfABuild(BuildTextCase):

    def test_build_report_md_holds_the_section_numbers_with_the_output_of_runner_py_numbers(self):
        # Scenario: The numbers of a build
        # Fails when: `build-report.md` gets no section `## Numbers`, or the section holds numbers that the session counted itself and not the output of `runner.py numbers`
        self.assertRule("puts the output of `runner.py numbers` under `## Numbers` of the report",
                        NUMBERS_HEADING, NUMBERS_RUN, REPORT)

    def test_the_session_runs_runner_py_numbers_with_the_run_folder_and_the_base(self):
        # Scenario: The numbers of a build
        # Fails when: the session runs `runner.py numbers` with no `--run` or no `--base`, so the numbers read no log of the build or count the tests commits of the default branch
        self.assertRule("runs `runner.py numbers` with `--run` and `--base`", NUMBERS_RUN,
                        r"--run\b", r"--base\b")

    def test_build_report_md_is_written_from_the_record_and_the_numbers_of_the_runner(self):
        # Scenario: The numbers of a build
        # Fails when: the session writes `build-report.md` from what it remembers of the run, and not from `build-record.md` and the numbers of the runner
        self.assertRule("writes `build-report.md` from the record and the numbers of the runner",
                        REPORT_FILE, RECORD_FILE, NUMBERS)


# ---------------------------------------------------------------------------
# slice-build: The test writer adds a test to the list of its slice
# ---------------------------------------------------------------------------


class ATestOfTheStoreThatTheSliceMayBreak(BuildTextCase):

    def test_the_report_of_the_test_writer_names_the_tests_it_adds_to_the_list(self):
        # Scenario: A test of the store that the slice may break
        # Fails when: the report of the test writer has no place under `Added to the test list` for an existing test file that the slice may break and that the test list of the slice does not hold
        report = block_after(section(read(BRIEFS), "Test writer"), "Report:")
        self.assertTrue(report.strip(), "the test writer brief has no list under `Report:`")
        found = find_items(report, (ADDED_SECTION, MAY_BREAK))
        self.assertTrue(found, "no item of the report of the test writer names `Added to the "
                               "test list` for the existing tests that the slice may break")

    def test_each_run_of_the_test_list_of_the_slice_passes_each_added_test_with_add(self):
        # The fix round after verify: the runner line of the code commit (g) gives no `--add`,
        # and the rule stands only in CHECKS.md, The build record, which SKILL.md names only at
        # the report.
        # Scenario: A test of the store that the slice may break
        # Fails when: the runs of the test list of S3 after its test writer leave out `--add tests/test_store.py`, as neither Per slice nor a section that it names passes the added tests with `--add`, so the test that the report named runs at no part of the slice
        self.assertInPlace(per_slice(), "`## Per slice`",
                           "passes each test that the test writer's report adds to the runner "
                           "line of the slice with `--add`", ADD_OPTION,
                           ADDED_SECTION + r"|\btest writer\b|\badded tests?\b", SLICE_RUNS)

    def test_the_code_writer_brief_gives_the_runner_line_with_the_added_tests(self):
        # Scenario: A test of the store that the slice may break
        # Fails when: the code writer brief gives the runner line of the slice with no `--add` of the tests that the test writer added, so the code writer reports a pass on a test list that lacks `tests/test_store.py`
        brief = section(read(BRIEFS), "Code writer")
        self.assertTrue(brief.strip(), "skills/slice-build/BRIEFS.md has no `## Code writer`")
        found = find_items(brief, (ADD_OPTION, r"runner\.py run test_scope\b|\brunner line\b"))
        self.assertTrue(found, "no item of `## Code writer` of skills/slice-build/BRIEFS.md gives "
                               "the runner line of the slice with `--add` for an added test")

    def test_guard_the_run_of_the_new_tests_with_tests_takes_no_add(self):
        # A guard of the other side: `--tests` is the exact list, and the runner refuses it with
        # `--add`. It passes before the fix, and keeps a fix from adding `--add` to every runner
        # line.
        # Scenario: A test of the store that the slice may break
        # Fails when: a code span of a build file gives `runner.py run test_scope` both `--tests` and `--add`, so the red check of the new tests is refused with 125 and runs nothing
        bad = []
        for path in build_files():
            for span in re.findall(r"`([^`\n]*runner\.py\s+run\s+test_scope\b[^`\n]*)`",
                                   body(read(path))):
                if re.search(r"--tests(?![\w-])", span) and re.search(ADD_OPTION, span):
                    bad.append("%s: %s" % (path.name, span))
        self.assertEqual(bad, [], "runner lines that give `--tests` and `--add`")

    def test_the_record_names_each_added_test_under_its_slice(self):
        # Scenario: A test of the store that the slice may break
        # Fails when: the session keeps an added test only in its own context and not in the record under S3, so a later run cannot tell which tests the list of S3 gained
        self.assertRule("keeps each added test in the record under its slice", RECORD,
                        ADDED_TEST, r"\bslice\b")

    def test_a_resume_passes_each_added_test_of_the_record_again(self):
        # Scenario: A test of the store that the slice may break
        # Fails when: a build that resumes S3 runs its test list without the `--add` of the tests that the record names under S3
        self.assertRule("passes the added tests of the record again on a resume", RESUME,
                        RECORD, ADDED_TEST)


if __name__ == "__main__":
    unittest.main()
