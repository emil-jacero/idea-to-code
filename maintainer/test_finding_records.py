"""Tests of the verify record tool, slice S3 of verify-passes-and-findings: the finding records in
full and the count rule.

Seam: the command line of `skills/slice-build/findings.py`, run as a command on the change folder
`openspec/changes/upload/` of a temporary git repo, with the home folder (the environment variable
`HOME`) set to a temporary folder, so the debt entry of a lead or of an item outside the change
lands in the debt log of that home (design.md, seam map, row The verify record tool). Git and the
file system are real. The temporary repo is FindingsCase of maintainer/test_findings.py: the
working branch `upload` left `main` at `merge_base`, its HEAD is `tip`, and `main` holds one commit
more. Its `i2c.yaml` names no `repo.verify.full_pass_at`, so the count of the count rule is 3,
but in the two classes of the scenario A repo that sets its own count, whose `i2c.yaml` holds the
key with the count 1 or 2.

Expected values come from the finding-records and verify-passes specs of the change and from the
interface sheet of design.md, The verify record tool:

- `pass --change <name> --base <branch> --rules <rules>` prints `pass <n> <full|scoped>
  <from>..<to>`. A later pass is full, from the merge base, when the last full pass holds at least
  `repo.verify.full_pass_at` records of the kind `finding` (3 when the key is absent); otherwise
  it is scoped from the `to` commit of the pass before. `to` is `HEAD`.
- `add ... --kind <finding|lead|outside|answered> --why <one sentence> [--where <path>:<line>
  [-<line>]] [--cites <text>] [--type <security|code|test|docs>] [--thread-id <id>]
  [--thread-name <name>]`: a `finding` needs `--cites`; each kind but `answered` needs `--where`;
  a `lead` and an `outside` need `--type`, and the call also adds a debt entry with the `to`
  commit of the pass and the thread, and prints its id after the id of the record. The thread
  goes to the debt entry only, and into no file of the repo.
- `done --change <name> --pass <n> --check <check> [--note <line>]` marks a check as run on the
  pass; a note is printed at the end of the report.
- `set --change <name> --id <F<n>> --outcome <fixed|kept|answered|open> [--type <type>]
  [--thread-id <id>] [--thread-name <name>]` writes the outcome of a record; the outcome `kept`
  needs `--type`, and adds a debt entry that names the record, with the thread.
- `report`: the three first lines, then `## Findings`, one section per check that ran, each record
  with its why, citation, place and the commit that brought it in, and `No finding.` under a check
  that ran with none; then `## Open from earlier passes`, each record of the kind `finding` of an
  earlier pass whose outcome is empty or `open`, and each line names `pass <n>` and the full `to`
  commit of that pass; then `## Leads`, `## Outside the change` and `## Answered`, each record
  with its debt entry; then the notes.
- The checks that `--check` takes, twenty-three: the mechanical `test`, `check`, `slice_check`,
  `test_lock`, `doc_examples`, `retired_name`, `removed_link`, `scenario_line`,
  `fails_when_line`, `libraries` and `past_commits`; the reading `code_review`, `smell`,
  `unasked`, `docs`, `adr`, `decisions`, `verify_rules`, `openspec` and `leads`; the check of
  the owner, `result_gate`: a change to code or tests that the owner asks for at the result gate,
  a record of the kind `finding` of the last pass that cites the owner's comment. Such a record
  counts like any finding, in the count rule too, with no new kind and no special case
  (decisions.md, the choice on the result gate); and the two checks of Ship, in a group of their
  own, `host_check` (a red check of the host) and `merge` (a conflict with the default branch),
  slice S4 of phases-review-ship (finding-records delta spec of that change, The record tool
  takes two checks of Ship; design.md of that change, block The record tool of the interface
  sheet).
- A record of the check `host_check` or `merge` needs no `--where`; a record of the kind
  `finding` of one of the two still needs `--why` and `--cites`. A record of every other check
  keeps the rule of the place. The report of a pass shows a record with no place without a
  place, in the section of its check.
- `findings.yaml` holds `passes`, each with `number`, `kind`, `base`, `rules`, `from`, `to`, `at`,
  `ran` and `notes`, and `findings`, each with `id`, `pass`, `check`, `kind`, `cites`, `why`,
  `where`, `introduced_by`, `type`, `route`, `outcome` and `debt`. It holds no thread of the
  Inbox.
- A debt entry holds `found: { at, commit, project, thread_id, thread_name, change, pass, check,
  finding }`, as the docstring of maintainer/test_debt_log.py says.
- Exit 2 is a refusal, with one line on stderr that starts with `findings:`, and nothing written:
  an unknown check, kind or type, a missing why, citation, place or type, a place with no line, a
  pass that does not exist, a change folder that does not exist.
- Each write holds a lock, so readers that record side by side keep every record.

The contract that these tests read beyond the interface sheet (the code writer follows it):

- All that the docstring of maintainer/test_findings.py says of the output, of the two files and of
  the report.
- "Nothing written" is said of `findings.yaml` and of the two files of the debt log, `debt.yaml`
  and `debt.archive.yaml`: each holds the same bytes as before the call, or stays missing.
- A check stands in `ran` of its pass, and a note in `notes`, each as a text of its own in the
  value: an item of a list, or a key or a value of a mapping.
- `## Open from earlier passes`, `## Outside the change` and `## Answered` are headings of level
  2, and the five headings `## Findings`, `## Open from earlier passes`, `## Leads`,
  `## Outside the change` and `## Answered` stand in that order, the sections of the checks
  inside `## Findings`.
- A record under `## Open from earlier passes` stands in the line form of a record under
  `## Findings`: its why, citation, place and the commit that brought it in. That one line also
  names `pass <n>`, the number of the pass of its own record, as words of their own, in that
  case and with one space, and the full hash of the `to` commit of that pass. A record under
  another heading names no `pass <n>` and holds no `to` commit of a pass. A finding of the pass
  itself stands only under its check, and a finding of a later pass not at all. With no record,
  the section says `None.` as its one line, as the other sections of the report do.
- No file of the working tree of the repo, `findings.yaml` included, holds the thread id or the
  thread name that a call gave; the debt entry that the call adds holds both.
- `No finding.` stands in the section of the check, in a line of its own or in a line. A check
  that ran with no record of the kind `finding` says `No finding.`, also when it recorded a lead,
  an item outside the change or an answered record.
- Each note is a line of its own, and the notes are the last lines of the report; the line of a
  note may start with a list mark, put the note in a code span, or name its check before it.
- The refusal of an unknown check names each check that `--check` takes, each as a word of its own.
- Two calls at once: each runs `findings.py` as its own process, as `__main__`, from the start line
  START of maintainer/test_debt_log.py, so their reads and writes meet.

The tests of finding F164 of verify, the scenario A change that the owner asks for at the result
gate of the fix-rounds spec (slice S10), stand here beside the classes whose helpers they use:
the refusals of the check of the owner in AChangeThatTheOwnerAsksFor and AnUnknownCheck, its line
under `## Open from earlier passes` in AFindingThatAnEarlierPassLeftOpen, and its count in
TheCountRule. Its record, its route and its outcome stand in maintainer/test_finding_routes.py.

The tests of the two checks of Ship, slice S4 of phases-review-ship, stand in the classes from
AFindingOfACheckOfTheHostWithNoPlace on, and the list CHECKS holds the twenty-three. The contract
that they read beyond the interface sheet: a record that the tool takes with no place holds no
value or an empty one under `where` in `findings.yaml`, and its line in the report names no
`<path>:<line>`, no `None` and no `null`.

The tests of the plain explanation of a finding, slice S5 of build-verify-reports, stand in the
classes from PlainCase on. Expected values come from the finding-records delta spec of that change
(A finding holds a plain explanation; A record from before the change still prints) and from the
block The findings tool of its interface sheet: `add ... --plain <text>` or `--plain-file <path>`
keeps the text as the field `plain` of the record; a record of the kind `finding` needs one,
whatever its check; a record of another kind may hold one; exit 2 with nothing written for a
finding with none, an empty one, one equal to its why, both options at once, and a file of
`--plain-file` that cannot be read; `report` and `set` work as today on a `findings.yaml` whose
records hold no field `plain`. Since that slice, every finding that a test of these files records
with `add` gives a plain explanation. The contract that these tests read beyond the interface
sheet: the field `plain` of a record from `--plain-file` holds the text of the file, and may
drop a space or a line break at either end; a file that holds only spaces and line breaks is an
empty explanation; the refusal of a finding with none names `--plain` and `--plain-file`, and the
refusal of a file that cannot be read names the path as the call gave it. A record from before
the change is written by hand, with the twelve fields of today and no field `plain`.

The tests of the explained file of a pass, slice S6 of build-verify-reports, stand in the classes
from APassWithTwoFindings on. Expected values come from the finding-records delta spec of that
change (The explained file of a pass is printed from its records; A record from before the
change still prints; The explained file shows code lines only from files of the repo) and from
the block The findings tool of its interface sheet: `explain --change <name> --pass <n>` prints
the explained file in Markdown on standard output; it opens with the three first lines of the
report; each finding stands under a heading with its id, with its plain explanation (or, for a
record from before the change, its why), the code lines of its place, a plain sentence on its
route or outcome, and the line of the record as `report` prints it; then the line of the checks
with no finding, the open findings of earlier passes, the leads, the items outside the change,
the answered items and the notes. The code lines are the cited lines with three lines before and
after, each with its number, read from the `to` commit of the pass of the record, at most forty
with a note that the rest is left out, in a fence longer than any fence in the lines. A place
whose path is absolute, leaves the repo with `..`, names no file of that commit or a line that
the file does not hold prints one sentence and no line of any file; the call still exits 0. An
unknown pass is refused with exit 2 and nothing on standard output. The contract that these tests
read beyond the interface sheet:

- A heading is a Markdown heading outside a fenced block; the heading of a finding names its id
  as a word of its own, and its section runs to the next heading of the same level or higher.
  The open findings of earlier passes stand under one heading that names `earlier pass` and no
  record id, the leads under one heading that names `Leads` and no record id.
- The code lines of a place stand in one fenced block of backticks in the section of its record,
  and the section holds no other fenced block. Each line of the block starts with the line
  number, as a number of its own, and ends with the text of that line of the file; what stands
  between them is free. The forty lines of a longer place start with its first line.
- The line of the record as `report` prints it, without its list mark, stands inside one line
  of the section of its finding, after the plain explanation.
- The note on a place of more than forty lines says `left out`. The sentence of a place whose
  lines cannot be read says `could not be read` or `cannot be read`, and its section holds no
  fenced block.
- The line of the checks with no finding is the one line outside a fenced block that says `no
  finding`, in any case; it names the docs check with the word `docs` or `documentation`, and
  the smell check with the word `smell` or `smells`.
- The sentence of the route `docs` holds the words `docs writer` and `fix round`, in any case, and
  no other route or a record with no route has it.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

import yaml

from maintainer.test_debt import DEBT_ID
from maintainer.test_debt_log import (PROJECT, START, THREAD, THREAD_ID, THREAD_NAME, origin,
                                      thread_of)
from maintainer.test_findings import (BASE, CHANGE, DOCS_FIRST, DOCS_SECOND, FINDINGS,
                                      FINDINGS_FILE, RECORD_ID, SMELL_LEAD, TEST_FINDING,
                                      FindingsCase, check_section, flat, holds_place,
                                      level_2_sections)

MECHANICAL = ("test", "check", "slice_check", "test_lock", "doc_examples", "retired_name",
              "removed_link", "scenario_line", "fails_when_line", "libraries", "past_commits")
READING = ("code_review", "smell", "unasked", "docs", "adr", "decisions", "verify_rules",
           "openspec", "leads")
OWNER = ("result_gate",)
SHIP = ("host_check", "merge")
CHECKS = MECHANICAL + READING + OWNER + SHIP

NOTE = "Project rules: CODING_STANDARDS.md"
SMELL_NOTE = "Smell lists: Fowler second edition, test smells, CWE Top 25 of 2025"

NO_FINDING = re.compile(r"(?<![\w-])No finding\.")

ROUNDS = 6

# A finding of the code review, a third check beside `test` and `docs`.
CODE_FINDING = {"check": "code_review", "cites": "CODING_STANDARDS.md: a function does one thing",
                "why": "The size of a file is counted in the upload module, which only uploads.",
                "plain": "The module that uploads a file now also measures it. Two jobs in one "
                         "place make each harder to change without breaking the other.",
                "where": "src/upload.py:6"}
# Two leads beside SMELL_LEAD, each at a place and with a text of its own.
SECOND_LEAD = {"check": "smell", "type": "test",
               "why": "The check of the upload asserts False with no input, so it never passes.",
               "where": "tests/test_upload.py:4"}
THIRD_LEAD = {"check": "leads", "type": "test",
              "why": "No test runs the size of a file, a line that the change added.",
              "where": "src/upload.py:7"}
LEADS = (SMELL_LEAD, SECOND_LEAD, THIRD_LEAD)
# Two items outside the change: debt in what the readers read anyway, which the change did not
# touch.
OUTSIDE_DOCS = {"check": "docs", "type": "docs",
                "why": "The title of the guide names no tool, as it did before the change.",
                "where": "docs/guide.md:1"}
OUTSIDE_CODE = {"check": "smell", "type": "code",
                "why": "The upload returns what the store returns, unchecked, in code the change "
                       "left alone.",
                "where": "src/upload.py:4"}
OUTSIDES = (OUTSIDE_DOCS, OUTSIDE_CODE)
# A test-lock offence that a record of the owner answers. It names no place.
ANSWERED_LOCK = {"check": "test_lock",
                 "cites": "Answer of the owner: the test of the upload may change after its lock",
                 "why": "The test of the upload changed after its lock, and a record of the owner "
                        "answers that it may."}
# The owner's answer on a past commit, as the mechanical sub-agent records it for the check
# `past_commits`: the commit and the breach in the why, no citation and no place.
ANSWERED_PAST = {"check": "past_commits",
                 "why": "The commit feat(upload): add the size of a file breaks a commit rule of "
                        "the repo, and the owner's answer keeps it as it is."}
# A fifth finding beside TEST_FINDING, DOCS_FIRST, DOCS_SECOND and CODE_FINDING, at a place of its
# own.
NAME_FINDING = {"check": "unasked", "cites": "Requirement: A file is uploaded",
                "why": "The upload also renames the file, which no requirement asks for.",
                "plain": "A file comes out of the upload under another name than it went in. "
                         "Nobody asked for that, and a user who looks for the old name will not "
                         "find the file.",
                "where": "src/upload.py:3"}
# A change that the owner asks for at the result gate, with the check of the owner: it cites the
# owner's comment, and stands at the line of the diff that the comment is on.
OWNER_CHANGE = {"check": "result_gate",
                "cites": "Owner's comment at the result gate: refuse a file with no data",
                "why": "The owner asks that the upload refuse a file with no data, which it stores.",
                "plain": "An empty file goes into the store today as if it were a real one. The "
                         "owner wants the upload to say no to it, so the store holds no empty "
                         "files.",
                "where": "src/upload.py:4"}

OPEN = "Open from earlier passes"
# The headings of level 2 of the report, in their order.
REPORT_HEADINGS = ("Findings", OPEN, "Leads", "Outside the change", "Answered")


def strings(value):
    """Each text in a value of YAML: an item of a list, a key or a value of a mapping, at any
    depth."""
    if isinstance(value, dict):
        for key, item in value.items():
            yield from strings(key)
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif value is not None:
        yield str(value)


def names(text, word):
    """Whether the text holds the word as a word of its own."""
    return re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(word), text) is not None


def plain(line):
    """A line of the report with no list mark and no marks of a code span."""
    return re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", line).replace("`", "").strip()


def text_lines(text):
    return [plain(line) for line in text.splitlines() if line.strip()]


def headings(text):
    """The texts of the headings of level 2 of the report, in their order."""
    return [match.group(1).strip() for match in re.finditer(r"^##\s+(.*?)\s*#*\s*$", text, re.M)]


class RecordCase(FindingsCase):
    """FindingsCase with `done`, the bytes of the three files that a refusal leaves as they were,
    a fix commit on the working branch, the next pass, and calls of the record tool started at
    once. In `add`, a value None leaves its option out."""

    def setUp(self):
        super().setUp()
        self.fixes = 0

    def archive_path(self):
        return self.log_path().parent / "debt.archive.yaml"

    def files(self):
        """The bytes of `findings.yaml` and of the two files of the debt log; None for a file that
        is missing."""
        paths = (self.repo / FINDINGS_FILE, self.log_path(), self.archive_path())
        return {path.name: path.read_bytes() if path.is_file() else None for path in paths}

    def add_args(self, kind, record, number=1):
        args = ["add", "--change", CHANGE, "--pass", str(number), "--kind", kind]
        for key, value in record.items():
            if value is not None:
                args += ["--" + key, value]
        return args

    def add(self, kind, record, number=1):
        return self.findings(*self.add_args(kind, record, number))

    def mark(self, check, number=1, note=None):
        args = ["done", "--change", CHANGE, "--pass", str(number), "--check", check]
        if note is not None:
            args += ["--note", note]
        return self.findings(*args)

    def marked(self, check, number=1, note=None):
        """`done`, which must exit 0."""
        done = self.mark(check, number, note)
        self.assertDone(done)
        return done

    def fix(self):
        """One more commit on the working branch; its hash."""
        self.fixes += 1
        self.write("src/upload.py", self.read("src/upload.py") + "# fix %d\n" % self.fixes)
        return self.commit("fix(upload): mend the size, round %d" % self.fixes)

    def next_pass(self):
        """A fix commit, then `pass`: the match of the pass line and the fix commit."""
        fix = self.fix()
        return self.pass_line(self.start_pass()), fix

    def own_pass(self, number):
        own = [entry for entry in self.passes() if str(entry.get("number")) == str(number)]
        self.assertEqual(len(own), 1, "findings.yaml holds no one pass %s: %r"
                         % (number, self.passes()))
        return own[0]

    def pass_records(self, number):
        return [record for record in self.records()
                if isinstance(record, dict) and str(record.get("pass")) == str(number)]

    def assertRefused(self, done, before):
        self.assertEqual(done.returncode, 2, self.where(done))
        lines = [line for line in done.stderr.splitlines() if line.strip()]
        self.assertTrue(len(lines) == 1 and lines[0].startswith("findings:"),
                        "stderr is not one line that starts with findings:\n" + self.where(done))
        self.assertEqual(self.files(), before,
                         "findings.yaml or a file of the debt log is not as it was\n"
                         + self.where(done))

    def assertNoThreadInTheRepo(self):
        """No file of the working tree of the repo, `findings.yaml` included, holds the thread id
        or the thread name of THREAD."""
        self.assertTrue((self.repo / FINDINGS_FILE).is_file(), "the change holds no findings.yaml")
        holders = sorted("%s holds %r" % (path, value)
                         for path, data in self.tree_files().items()
                         for value in (THREAD_ID, THREAD_NAME)
                         if value.encode("utf-8") in data)
        self.assertEqual(holders, [], "the thread stands in a file of the repo")

    def assertNamesEachCheck(self, done):
        missing = [check for check in CHECKS if not names(done.stderr, check)]
        self.assertEqual(missing, [], "the refusal names not each check:\n" + self.where(done))

    def assertAllDone(self, results):
        for done in results:
            self.assertEqual(done.returncode, 0, "exit %s\nstdout:\n%s\nstderr:\n%s\n%s" % (
                done.returncode, done.stdout, done.stderr, self.where(done)))

    def at_once(self, calls):
        """Run each call of the record tool in a process of its own, all started at one time."""
        folder = Path(tempfile.mkdtemp(prefix="start-", dir=self.tmp))
        go = folder / "go"
        started = []
        for number, args in enumerate(calls):
            ready = folder / ("ready-%d" % number)
            started.append((ready, subprocess.Popen(
                [sys.executable, "-c", START, str(FINDINGS), str(ready), str(go), *args],
                cwd=self.repo, env=self.env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True)))
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline and not all(ready.exists() for ready, _ in started):
            if any(process.poll() is not None for _, process in started):
                break
            time.sleep(0.01)
        go.write_text("", encoding="utf-8")
        results = []
        for _, process in started:
            out, err = process.communicate(timeout=120)
            results.append(subprocess.CompletedProcess(process.args, process.returncode, out,
                                                       err))
        return results


class ARefusalCase(RecordCase):
    """A pass with a finding and a lead, so `findings.yaml` and `debt.yaml` both hold a record
    before the call that the tool refuses."""

    def setUp(self):
        super().setUp()
        self.start_pass()
        self.add_done("finding", DOCS_FIRST)
        self.add_done("lead", SMELL_LEAD)
        self.before = self.files()


# ---------------------------------------------------------------------------
# finding-records: Each finding is a record that says why, where and at which commit
# ---------------------------------------------------------------------------


class AFindingWithNoWhy(ARefusalCase):

    def test_a_finding_with_no_why_option_is_refused_with_exit_2_and_writes_nothing(self):
        # Scenario: A finding with no why
        # Fails when: `add` of a finding with a check, a citation and a place but no `--why` option exits other than 2, prints not one line `findings:` on stderr, or changes `findings.yaml` or the debt log
        self.assertRefused(self.add("finding", dict(TEST_FINDING, why=None)), self.before)

    def test_a_finding_with_an_empty_or_blank_why_is_refused_with_exit_2_and_writes_nothing(self):
        # Scenario: A finding with no why
        # Fails when: `add` of a finding whose `--why` is empty or only spaces writes a record, or exits other than 2
        for why in ("", "   "):
            with self.subTest(why=why):
                self.assertRefused(self.add("finding", dict(TEST_FINDING, why=why)), self.before)

    def test_a_lead_an_item_outside_and_an_answered_record_each_need_a_why(self):
        # Scenario: A finding with no why
        # Fails when: a record of the kind `lead`, `outside` or `answered` with a blank why is written, or the same record with a why is refused, as if the why were the rule of a finding alone
        for kind, record in (("lead", SECOND_LEAD), ("outside", OUTSIDE_DOCS),
                             ("answered", ANSWERED_LOCK)):
            with self.subTest(kind=kind):
                before = self.files()
                self.assertRefused(self.add(kind, dict(record, why=" ")), before)
                self.assertDone(self.add(kind, record))


class AFindingWithNoCitation(ARefusalCase):

    def test_a_finding_with_no_citation_or_an_empty_one_is_refused_with_exit_2_and_writes_nothing(self):
        # Scenario: A finding with no citation
        # Fails when: `add` of the kind `finding` with no `--cites`, or with an empty or blank one, writes a record or exits other than 2
        for cites in (None, "", "  "):
            with self.subTest(cites=cites):
                self.assertRefused(self.add("finding", dict(TEST_FINDING, cites=cites)),
                                   self.before)

    def test_a_lead_an_item_outside_and_an_answered_record_need_no_citation(self):
        # Scenario: A finding with no citation
        # Fails when: a lead, an item outside the change or an answered record with no `--cites` is refused, as if every kind had to cite what it breaks
        for kind, record in (("lead", SECOND_LEAD), ("outside", OUTSIDE_DOCS),
                             ("answered", dict(ANSWERED_LOCK, cites=None))):
            with self.subTest(kind=kind):
                self.assertDone(self.add(kind, record))


class AnUnknownCheck(ARefusalCase):

    def test_add_with_the_check_review_is_refused_with_exit_2_and_writes_nothing(self):
        # Scenario: An unknown check
        # Fails when: `add` of a finding with the check `review`, which the tool does not take, writes a record or exits other than 2
        self.assertRefused(self.add("finding", dict(TEST_FINDING, check="review")), self.before)

    def test_the_refusal_of_the_check_review_names_each_check_that_add_takes(self):
        """Scenario: An unknown check

        Fails when: the refusal of the check `review` by `add` leaves out of its line on stderr
        one of the twenty-three checks of the interface sheet, the check of the owner
        `result_gate` and the two checks of Ship, `host_check` and `merge`, included
        """
        done = self.add("finding", dict(TEST_FINDING, check="review"))
        self.assertEqual(done.returncode, 2, self.where(done))
        self.assertNamesEachCheck(done)

    def test_add_takes_each_of_the_twenty_three_checks_of_the_interface_sheet(self):
        """Scenario: An unknown check

        Fails when: `add` refuses a finding of one of the twenty-three checks that the interface
        sheet names, mechanical, reading, of the owner or of Ship
        """
        for number, check in enumerate(CHECKS, start=1):
            with self.subTest(check=check):
                self.assertDone(self.add("finding", dict(TEST_FINDING, check=check,
                                                         where="src/upload.py:%d" % number)))

    def test_done_refuses_the_check_review_names_each_check_and_writes_nothing(self):
        """Scenario: An unknown check

        Fails when: `done` takes the check `review`, exits other than 2 for it, changes a file,
        or names not each of the twenty-three checks that it takes, `host_check` and `merge`
        included, while it takes the check `docs`
        """
        self.marked("docs")
        before = self.files()
        done = self.mark("review")
        self.assertRefused(done, before)
        self.assertNamesEachCheck(done)

    def test_done_takes_each_of_the_twenty_three_checks_of_the_interface_sheet(self):
        """Scenario: An unknown check

        Fails when: `done` refuses to mark one of the twenty-three checks of the interface sheet
        as run, the check of the owner `result_gate` and the checks of Ship `host_check` and
        `merge` included
        """
        for check in CHECKS:
            with self.subTest(check=check):
                self.assertDone(self.mark(check))

    def test_a_check_name_close_to_result_gate_is_refused_by_add_and_by_done(self):
        # Scenario: A change that the owner asks for at the result gate
        # Fails when: `add` of a finding or `done` takes a check name close to `result_gate` that the interface sheet does not name (`result-gate`, `Result_gate`, `resultgate`, `result_gates`, `owner` or `gate`), exits other than 2 for it or writes a file, as if the tool matched the check of the owner loosely or took the name of its group for a check
        for check in ("result-gate", "Result_gate", "resultgate", "result_gates", "owner", "gate"):
            with self.subTest(check=check):
                before = self.files()
                self.assertRefused(self.add("finding", dict(OWNER_CHANGE, check=check)), before)
                self.assertRefused(self.mark(check), before)


class ALeadWithNoType(ARefusalCase):

    def test_a_lead_with_no_type_is_refused_with_exit_2_and_writes_nothing(self):
        # Scenario: A lead with no type
        # Fails when: `add` of a lead with a check, a why and a place but no `--type` writes a record or a debt entry, or exits other than 2
        self.assertRefused(self.add("lead", dict(SECOND_LEAD, type=None)), self.before)

    def test_an_item_outside_needs_a_type_of_the_four(self):
        # Scenario: A lead with no type
        # Fails when: an item outside the change with no `--type`, an empty one or the type `design` is written, or one of the type `docs` is refused
        for given in (None, "", "design"):
            with self.subTest(type=given):
                self.assertRefused(self.add("outside", dict(OUTSIDE_DOCS, type=given)),
                                   self.before)
        self.assertDone(self.add("outside", OUTSIDE_DOCS))


class APlaceWithNoLine(ARefusalCase):

    def test_a_finding_whose_place_names_no_line_is_refused_and_one_with_a_line_or_range_is_taken(self):
        # Scenario: A place with no line
        # Fails when: a finding whose place is a file with no line, with an empty line or with a word for a line is written, or one whose place names a line or a range of lines is refused
        for where in ("src/upload.py", "src/upload.py:", "src/upload.py:two"):
            with self.subTest(where=where):
                self.assertRefused(self.add("finding", dict(TEST_FINDING, where=where)),
                                   self.before)
        for where in ("src/upload.py:2", "src/upload.py:2-4"):
            with self.subTest(where=where):
                self.assertDone(self.add("finding", dict(TEST_FINDING, where=where)))

    def test_a_finding_with_no_place_is_refused_with_exit_2_and_writes_nothing(self):
        # Scenario: A place with no line
        # Fails when: `add` of a finding with no `--where` writes a record with no place, or exits other than 2
        self.assertRefused(self.add("finding", dict(TEST_FINDING, where=None)), self.before)

    def test_a_lead_or_an_item_outside_with_no_place_or_no_line_is_refused(self):
        # Scenario: A place with no line
        # Fails when: a lead or an item outside the change is written with no `--where` or with a place of a file and no line, or an item outside with a line is refused
        for kind, record in (("lead", SECOND_LEAD), ("outside", OUTSIDE_DOCS)):
            for where in (None, "docs/guide.md"):
                with self.subTest(kind=kind, where=where):
                    self.assertRefused(self.add(kind, dict(record, where=where)), self.before)
        self.assertDone(self.add("outside", OUTSIDE_DOCS))


class AnAnsweredRecordWithNoPlace(ARefusalCase):
    """The kind `answered` is the one kind that may hold no place: the owner's answer on a past
    commit, and the test-lock offence that a record of the owner answers. The pass holds a finding
    and a lead before, so the report has a record under `## Findings` and `## Leads` too."""

    def test_an_answered_record_with_no_place_is_taken_and_prints_one_record_id(self):
        # Scenario: An answered record with no place
        # Fails when: `add` of the kind `answered` with no `--where`, such as the owner's answer on a past commit, is refused or leaves no record of the kind `answered` with no place in `findings.yaml`, prints not one record id, prints a debt id, or the report of the pass does not list the record under `## Answered`
        for record in (ANSWERED_PAST, ANSWERED_LOCK):
            with self.subTest(check=record["check"]):
                done = self.add("answered", record)
                self.assertDone(done)
                ids = RECORD_ID.findall(done.stdout)
                self.assertEqual(len(ids), 1, self.where(done))
                self.assertEqual(DEBT_ID.findall(done.stdout), [], self.where(done))
                held = self.record(ids[0])
                self.assertEqual({key: held.get(key) for key in ("check", "kind")},
                                 {"check": record["check"], "kind": "answered"}, held)
                self.assertFalse(held.get("where"), held)
                text = self.report()
                sections = level_2_sections(text)
                self.assertIn("Answered", sections,
                              "the report holds no `## Answered`:\n%s" % text)
                self.assertIn(record["why"], flat(sections["Answered"]), text)

    def test_an_answered_record_with_a_place_needs_a_line_as_any_record(self):
        # Scenario: An answered record with no place
        # Fails when: an answered record whose place names a file and no line, or a word for a line, is written, as if the kind `answered` let any place through, or one whose place names a file and a line is refused
        for where in ("src/upload.py", "src/upload.py:two"):
            with self.subTest(where=where):
                self.assertRefused(self.add("answered", dict(ANSWERED_PAST, where=where)),
                                   self.before)
        self.assertDone(self.add("answered", dict(ANSWERED_PAST, where="src/upload.py:6")))


class AChangeThatTheOwnerAsksFor(ARefusalCase):
    """A change that the owner asks for at the result gate after pass 1, the last pass: a record
    of the kind `finding` with the check `result_gate`, which needs what any finding needs."""

    def test_a_change_of_the_owner_with_no_citation_is_refused_and_one_that_cites_the_comment_is_taken(self):
        # Scenario: A change that the owner asks for at the result gate
        # Fails when: `add` of a finding of the check `result_gate` with no `--cites`, or an empty or blank one, writes a record or exits other than 2, as if the check of the owner needed no citation, or the same record that cites the owner's comment is refused
        for cites in (None, "", "  "):
            with self.subTest(cites=cites):
                self.assertRefused(self.add("finding", dict(OWNER_CHANGE, cites=cites)),
                                   self.before)
        self.assertDone(self.add("finding", OWNER_CHANGE))

    def test_a_change_of_the_owner_needs_a_why_and_a_place_with_a_line_as_any_finding(self):
        # Scenario: A change that the owner asks for at the result gate
        # Fails when: `add` of a finding of the check `result_gate` with no why, a blank why, no place, a place with no line or a word for a line writes a record or exits other than 2, as if the owner's comment stood in for them, or the same record with a why and a place with a line is refused
        for given in ({"why": None}, {"why": "  "}, {"where": None}, {"where": "src/upload.py"},
                      {"where": "src/upload.py:four"}):
            with self.subTest(**given):
                self.assertRefused(self.add("finding", dict(OWNER_CHANGE, **given)), self.before)
        self.assertDone(self.add("finding", OWNER_CHANGE))


# ---------------------------------------------------------------------------
# finding-records: The report of a pass is printed from its records
# ---------------------------------------------------------------------------


class AFindingThatAnEarlierPassLeftOpen(RecordCase):
    """Pass 1 starts in setUp. A test gives a record its outcome with `set --outcome`, the command
    of the interface sheet that writes it; a record that no `set` named has an empty outcome."""

    def setUp(self):
        super().setUp()
        self.start_pass()

    def give(self, record_id, outcome, kind=None):
        """`set --outcome` on the record, which must exit 0; `kind` is the `--type` that the
        outcome `kept` needs."""
        args = ["set", "--change", CHANGE, "--id", record_id, "--outcome", outcome]
        if kind is not None:
            args += ["--type", kind]
        self.assertDone(self.findings(*args))

    def open_body(self, text):
        """The body of `## Open from earlier passes` in the report."""
        sections = level_2_sections(text)
        self.assertIn(OPEN, sections, "the report holds no `## %s`:\n%s" % (OPEN, text))
        return sections[OPEN]

    def line_holding(self, body, record, text):
        """The one line of a section of the report that holds the why of the record, with no list
        mark and no marks of a code span."""
        lines = [plain(line) for line in body.splitlines() if record["why"] in line]
        self.assertEqual(len(lines), 1, "the section holds %d lines with the why %r:\n%s"
                         % (len(lines), record["why"], text))
        return lines[0]

    def five_outcomes(self):
        """Pass 1 holds five findings: TEST_FINDING with no outcome, DOCS_FIRST `open`,
        DOCS_SECOND `fixed`, CODE_FINDING `kept` and NAME_FINDING `answered`; then pass 2 starts
        and records nothing. The report of pass 2."""
        for record, outcome in ((TEST_FINDING, None), (DOCS_FIRST, "open"),
                                (DOCS_SECOND, "fixed"), (CODE_FINDING, "kept"),
                                (NAME_FINDING, "answered")):
            (record_id,) = self.add_done("finding", record)
            if outcome is not None:
                self.give(record_id, outcome, "docs" if outcome == "kept" else None)
        self.next_pass()
        return self.report(2)

    def test_the_report_of_pass_2_lists_the_open_finding_of_pass_1_and_not_the_fixed_one(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: pass 1 holds a finding with the outcome `open` and one with the outcome `fixed`, pass 2 holds no finding, and the report of pass 2 has no `## Open from earlier passes` that lists the open finding, or lists the fixed one there
        (open_id,) = self.add_done("finding", DOCS_FIRST)
        (fixed_id,) = self.add_done("finding", TEST_FINDING)
        self.give(open_id, "open")
        self.give(fixed_id, "fixed")
        self.next_pass()
        self.marked("docs", number=2)
        self.marked("test", number=2)
        text = self.report(2)
        body = flat(self.open_body(text))
        self.assertIn(DOCS_FIRST["why"], body, text)
        self.assertNotIn(TEST_FINDING["why"], body, text)

    def test_a_finding_of_pass_1_with_no_outcome_or_the_outcome_open_is_listed(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: `## Open from earlier passes` of pass 2 leaves out a finding of pass 1 that no `set` gave an outcome, as if only the outcome `open` made a finding open, or leaves out one of the outcome `open`
        text = self.five_outcomes()
        body = flat(self.open_body(text))
        for record in (TEST_FINDING, DOCS_FIRST):
            with self.subTest(why=record["why"]):
                self.assertIn(record["why"], body, text)

    def test_a_finding_of_pass_1_that_is_fixed_kept_or_answered_is_not_listed(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: `## Open from earlier passes` of pass 2 lists a finding of pass 1 whose outcome is `fixed`, `kept` or `answered`, as if each finding of an earlier pass stayed open whatever its outcome
        text = self.five_outcomes()
        body = flat(self.open_body(text))
        for record in (DOCS_SECOND, CODE_FINDING, NAME_FINDING):
            with self.subTest(why=record["why"]):
                self.assertNotIn(record["why"], body, text)

    def test_a_lead_an_item_outside_and_an_answered_record_of_pass_1_are_not_listed(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: `## Open from earlier passes` of pass 2 lists a lead, an item outside the change or an answered record of pass 1, with no outcome or the outcome `open`, as if a record of any kind could be open, or leaves out the finding of pass 1 beside them
        self.add_done("finding", DOCS_FIRST)
        self.add_done("lead", SMELL_LEAD)
        self.add_done("outside", OUTSIDE_DOCS)
        self.add_done("answered", ANSWERED_LOCK)
        self.give(self.add_done("lead", SECOND_LEAD)[0], "open")
        self.give(self.add_done("answered", ANSWERED_PAST)[0], "open")
        self.next_pass()
        text = self.report(2)
        body = flat(self.open_body(text))
        self.assertIn(DOCS_FIRST["why"], body, text)
        for record in (SMELL_LEAD, SECOND_LEAD, OUTSIDE_DOCS, ANSWERED_LOCK, ANSWERED_PAST):
            with self.subTest(why=record["why"]):
                self.assertNotIn(record["why"], body, text)

    def test_a_finding_of_the_pass_itself_stays_under_its_check_and_is_not_listed_again(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: a finding of pass 2, with no outcome or the outcome `open`, is listed under `## Open from earlier passes` of the report of pass 2 as well, or no longer stands under its check in `## Findings`, while the open finding of pass 1 is listed there
        self.add_done("finding", DOCS_FIRST)
        self.next_pass()
        own_open = dict(TEST_FINDING, why="The test of the upload still exits 1 after the fix.")
        own_empty = dict(DOCS_SECOND, why="The README still names no upload command.")
        (open_id,) = self.add_done("finding", own_open, number=2)
        self.add_done("finding", own_empty, number=2)
        self.give(open_id, "open")
        text = self.report(2)
        findings = level_2_sections(text).get("Findings", "")
        body = flat(self.open_body(text))
        self.assertIn(DOCS_FIRST["why"], body, text)
        for record in (own_open, own_empty):
            with self.subTest(why=record["why"]):
                self.assertNotIn(record["why"], body, text)
                section = check_section(findings, record["check"])
                self.assertIsNotNone(section, "`## Findings` holds no section of the check %s:\n%s"
                                     % (record["check"], text))
                self.assertIn(record["why"], flat(section), text)

    def test_a_finding_of_a_later_pass_is_not_listed_in_the_report_of_an_earlier_one(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: the report of pass 1 or of pass 2 lists under `## Open from earlier passes` a finding of a later pass with no outcome, as if each pass but the pass itself counted, or the report of pass 2 leaves out the open finding of pass 1
        second = dict(TEST_FINDING, why="The test of the upload exits 2 on the second pass.")
        third = dict(CODE_FINDING, why="The upload module still counts the size on the third pass.")
        self.add_done("finding", DOCS_FIRST)
        self.next_pass()
        self.add_done("finding", second, number=2)
        self.next_pass()
        self.add_done("finding", third, number=3)
        first_text, second_text = self.report(1), self.report(2)
        first_body = flat(self.open_body(first_text))
        second_body = flat(self.open_body(second_text))
        self.assertIn(DOCS_FIRST["why"], second_body, second_text)
        for number, body, text, later in ((1, first_body, first_text, second),
                                          (1, first_body, first_text, third),
                                          (2, second_body, second_text, third)):
            with self.subTest(report=number, why=later["why"]):
                self.assertNotIn(later["why"], body, text)

    def test_a_finding_left_open_two_passes_before_is_still_listed(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: the report of pass 3 leaves out a finding of pass 1 with no outcome, because pass 2, the pass just before, holds only a fixed finding, as if only the pass just before counted
        self.add_done("finding", DOCS_FIRST)
        self.next_pass()
        (fixed_id,) = self.add_done("finding", dict(TEST_FINDING, why="The test of the upload "
                                                    "exits 2 on the second pass."), number=2)
        self.give(fixed_id, "fixed")
        self.next_pass()
        text = self.report(3)
        self.assertIn(DOCS_FIRST["why"], flat(self.open_body(text)), text)

    def test_the_heading_stands_after_the_findings_by_check_and_before_the_leads(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: `## Open from earlier passes` is no heading of level 2, or stands in the report of pass 2 elsewhere than after `## Findings` and the sections of its checks and before `## Leads`, `## Outside the change` and `## Answered`
        self.add_done("finding", DOCS_FIRST)
        self.next_pass()
        self.add_done("finding", dict(TEST_FINDING, why="The test of the upload exits 2 on the "
                                      "second pass."), number=2)
        self.add_done("lead", SMELL_LEAD, number=2)
        self.add_done("outside", OUTSIDE_DOCS, number=2)
        self.add_done("answered", ANSWERED_LOCK, number=2)
        self.marked("docs", number=2)
        text = self.report(2)
        order = [heading for heading in headings(text) if heading in REPORT_HEADINGS]
        self.assertEqual(order, list(REPORT_HEADINGS), text)
        findings = level_2_sections(text).get("Findings", "")
        for check in ("test", "docs"):
            with self.subTest(check=check):
                self.assertIsNotNone(check_section(findings, check), text)

    def test_the_report_of_a_first_pass_says_none_under_the_heading(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: the report of pass 1, which has no earlier pass, has no `## Open from earlier passes`, or one that holds anything but `None.`, such as the finding of pass 1 itself
        self.add_done("finding", DOCS_FIRST)
        self.marked("docs")
        text = self.report(1)
        self.assertEqual(text_lines(self.open_body(text)), ["None."], text)

    def test_the_open_finding_stands_with_its_why_citation_place_and_commit(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: the open finding of pass 1 stands under `## Open from earlier passes` of pass 2 with no why, no citation, no place or no commit that brought it in, as if the section printed a shorter line than a record under `## Findings`
        self.add_done("finding", dict(TEST_FINDING, **{"introduced-by": self.tip}))
        self.next_pass()
        text = self.report(2)
        body = self.open_body(text)
        for part in (TEST_FINDING["why"], TEST_FINDING["cites"], self.tip[:7]):
            with self.subTest(part=part):
                self.assertIn(part, flat(body), text)
        self.assertTrue(holds_place(body, TEST_FINDING["where"]), text)

    def test_the_open_finding_of_pass_1_stands_in_the_report_of_pass_2_only_under_its_heading(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: the open finding of pass 1 is also listed in the report of pass 2 under `## Findings`, `## Leads`, `## Outside the change` or `## Answered`, or the docs check that ran on pass 2 with no record loses its `No finding.` because of it
        self.add_done("finding", DOCS_FIRST)
        self.next_pass()
        self.marked("docs", number=2)
        text = self.report(2)
        sections = level_2_sections(text)
        self.assertIn(DOCS_FIRST["why"], flat(self.open_body(text)), text)
        for heading in ("Findings", "Leads", "Outside the change", "Answered"):
            with self.subTest(heading=heading):
                self.assertNotIn(DOCS_FIRST["why"], flat(sections.get(heading, "")), text)
        docs = check_section(sections.get("Findings", ""), "docs")
        self.assertIsNotNone(docs, "`## Findings` holds no section of the check docs:\n%s" % text)
        self.assertRegex(docs, NO_FINDING, text)

    def test_the_open_finding_of_pass_1_names_pass_1_and_not_pass_2(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: the line of the open finding of pass 1 under `## Open from earlier passes` of the report of pass 2 does not name `pass 1`, the pass of its own record, or names `pass 2`, the pass of the report, in its place
        self.add_done("finding", DOCS_FIRST)
        self.next_pass()
        text = self.report(2)
        line = self.line_holding(self.open_body(text), DOCS_FIRST, text)
        self.assertTrue(names(line, "pass 1"), "the line names no `pass 1`: %r" % line)
        self.assertFalse(names(line, "pass 2"), "the line names `pass 2`: %r" % line)

    def test_the_open_finding_of_pass_1_holds_the_full_to_of_pass_1_and_not_the_to_of_pass_2(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: the line of the open finding of pass 1 in the report of pass 2 does not hold the full hash of the `to` commit of pass 1, holds only a short hash of it, or holds the `to` commit of pass 2, the pass of the report
        self.add_done("finding", DOCS_FIRST)
        _, second_to = self.next_pass()
        text = self.report(2)
        line = self.line_holding(self.open_body(text), DOCS_FIRST, text)
        self.assertIn(self.tip, line, "the line holds not the full `to` commit of pass 1")
        self.assertNotIn(second_to[:7], line, "the line holds the `to` commit of pass 2")

    def test_with_two_earlier_passes_each_open_finding_names_its_own_pass_and_its_own_to(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: in the report of pass 3, the open finding of pass 1 or the one of pass 2 names another pass than its own or holds the `to` commit of another pass, as if each line took the pass and the `to` of the first earlier pass, of the last one or of the report
        second = dict(TEST_FINDING, why="The test of the upload still exits 1 after the first fix.")
        self.add_done("finding", DOCS_FIRST)
        _, second_to = self.next_pass()
        self.add_done("finding", second, number=2)
        _, third_to = self.next_pass()
        text = self.report(3)
        body = self.open_body(text)
        tos = {1: self.tip, 2: second_to, 3: third_to}
        for record, own, others in ((DOCS_FIRST, 1, (2, 3)), (second, 2, (1, 3))):
            with self.subTest(pass_of_record=own):
                line = self.line_holding(body, record, text)
                self.assertTrue(names(line, "pass %d" % own) and tos[own] in line,
                                "the line of the finding of pass %d names not `pass %d` and the "
                                "full `to` %s: %r" % (own, own, tos[own], line))
                for other in others:
                    self.assertFalse(names(line, "pass %d" % other) or tos[other][:7] in line,
                                     "the line of the finding of pass %d names `pass %d` or its "
                                     "`to` %s: %r" % (own, other, tos[other], line))

    def test_a_record_of_pass_2_under_another_heading_names_no_pass_and_no_to(self):
        # Scenario: A finding that an earlier pass left open
        # Fails when: a finding, a lead, an item outside the change or an answered record of pass 2 names `pass <n>` or holds the `to` commit of a pass in its line under `## Findings`, `## Leads`, `## Outside the change` or `## Answered` of the report of pass 2, as if the line form of `## Open from earlier passes` reached every section
        own = dict(TEST_FINDING, why="The test of the upload still exits 1 after the first fix.")
        self.add_done("finding", DOCS_FIRST)
        _, second_to = self.next_pass()
        self.add_done("finding", own, number=2)
        self.add_done("lead", SMELL_LEAD, number=2)
        self.add_done("outside", OUTSIDE_DOCS, number=2)
        self.add_done("answered", ANSWERED_LOCK, number=2)
        text = self.report(2)
        sections = level_2_sections(text)
        for heading, record in (("Findings", own), ("Leads", SMELL_LEAD),
                                ("Outside the change", OUTSIDE_DOCS), ("Answered", ANSWERED_LOCK)):
            with self.subTest(heading=heading):
                line = self.line_holding(sections.get(heading, ""), record, text)
                self.assertIsNone(re.search(r"(?<![\w-])pass \d+(?![\w-])", line),
                                  "the line names a pass: %r" % line)
                for to in (self.tip, second_to):
                    self.assertNotIn(to[:7], line, "the line holds the `to` commit %s" % to)

    def test_an_open_change_of_the_owner_of_pass_2_is_listed_in_the_report_of_pass_3_with_pass_2_and_its_to(self):
        # Scenario: A change that the owner asks for at the result gate
        # Fails when: a finding of the check `result_gate` that pass 2 holds with the outcome `open` is left out of `## Open from earlier passes` of the report of pass 3, or its line there names not `pass 2` and the full `to` commit of pass 2, or names `pass 3` or the `to` commit of pass 3, as if a change of the owner were no finding of the pass that it was recorded on
        _, second_to = self.next_pass()
        (owner_id,) = self.add_done("finding", OWNER_CHANGE, number=2)
        self.give(owner_id, "open")
        _, third_to = self.next_pass()
        text = self.report(3)
        line = self.line_holding(self.open_body(text), OWNER_CHANGE, text)
        self.assertTrue(names(line, "pass 2") and second_to in line,
                        "the line names not `pass 2` and the full `to` %s: %r" % (second_to, line))
        self.assertFalse(names(line, "pass 3") or third_to[:7] in line,
                         "the line names `pass 3` or its `to` %s: %r" % (third_to, line))

    def test_a_change_of_the_owner_stands_under_the_heading_while_open_and_no_more_once_fixed(self):
        # Scenario: A change that the owner asks for at the result gate
        # Fails when: the report of pass 3 leaves out of `## Open from earlier passes` a finding of the check `result_gate` of pass 2 that no `set` gave an outcome, or still lists it there after `set --outcome fixed`, as if the outcome of a change of the owner were not read
        self.next_pass()
        (owner_id,) = self.add_done("finding", OWNER_CHANGE, number=2)
        self.next_pass()
        text = self.report(3)
        self.assertIn(OWNER_CHANGE["why"], flat(self.open_body(text)), text)
        self.give(owner_id, "fixed")
        text = self.report(3)
        self.assertNotIn(OWNER_CHANGE["why"], flat(self.open_body(text)), text)


class ACheckWithNoFinding(RecordCase):

    def setUp(self):
        super().setUp()
        self.start_pass()

    def findings_body(self, text):
        sections = level_2_sections(text)
        self.assertIn("Findings", sections, "the report holds no `## Findings`:\n%s" % text)
        return sections["Findings"]

    def test_the_docs_check_that_ran_with_no_record_says_no_finding(self):
        # Scenario: A check with no finding
        # Fails when: the docs check, marked as run with `done` and with no record, has no section under `## Findings`, or a section with no `No finding.`
        self.marked("docs")
        text = self.report()
        docs = check_section(self.findings_body(text), "docs")
        self.assertIsNotNone(docs, "`## Findings` holds no section of the check docs:\n%s" % text)
        self.assertRegex(docs, NO_FINDING, text)

    def test_a_check_that_did_not_run_has_no_section_and_no_no_finding(self):
        # Scenario: A check with no finding
        # Fails when: the report gives a section or a `No finding.` to a check that no `done` marked, so a check that never ran reads as clean
        self.marked("docs")
        text = self.report()
        body = self.findings_body(text)
        self.assertIsNotNone(check_section(body, "docs"), text)
        for check in ("adr", "smell", "test", "decisions"):
            with self.subTest(check=check):
                self.assertIsNone(check_section(body, check), text)
        self.assertEqual(len(NO_FINDING.findall(body)), 1, text)

    def test_a_check_that_ran_with_a_finding_lists_it_and_not_no_finding(self):
        # Scenario: A check with no finding
        # Fails when: a check that ran with a finding says `No finding.`, or a check beside it that ran with none does not
        self.add_done("finding", DOCS_FIRST)
        self.marked("docs")
        self.marked("test")
        text = self.report()
        body = self.findings_body(text)
        docs = check_section(body, "docs")
        self.assertIsNotNone(docs, text)
        self.assertIn(DOCS_FIRST["why"], flat(docs), text)
        self.assertNotRegex(docs, NO_FINDING, text)
        tests = check_section(body, "test")
        self.assertIsNotNone(tests, "`## Findings` holds no section of the check test:\n%s" % text)
        self.assertRegex(tests, NO_FINDING, text)

    def test_a_check_that_ran_with_only_a_lead_says_no_finding(self):
        # Scenario: A check with no finding
        # Fails when: the smell check, which ran and recorded only a lead, gives no `No finding.` under `## Findings`, or lists the lead there
        self.add_done("lead", SMELL_LEAD)
        self.marked("smell")
        text = self.report()
        smell = check_section(self.findings_body(text), "smell")
        self.assertIsNotNone(smell, "`## Findings` holds no section of the check smell:\n%s"
                             % text)
        self.assertRegex(smell, NO_FINDING, text)
        self.assertNotIn(SMELL_LEAD["why"], flat(smell), text)

    def test_done_writes_the_check_into_ran_of_its_pass(self):
        # Scenario: A check with no finding
        # Fails when: after `done`, the pass in `findings.yaml` holds no field `ran` that names the check
        self.marked("docs")
        ran = self.own_pass(1).get("ran")
        self.assertIn("docs", list(strings(ran)), "`ran` of pass 1 is %r" % (ran,))

    def test_a_check_marked_on_one_pass_is_not_marked_on_another(self):
        # Scenario: A check with no finding
        # Fails when: a check that `done` marked on pass 1 reads as run in the report of pass 2, or one marked on pass 2 in the report of pass 1
        self.marked("docs", number=1)
        self.next_pass()
        self.marked("test", number=2)
        first = self.findings_body(self.report(1))
        second = self.findings_body(self.report(2))
        self.assertIsNotNone(check_section(first, "docs"), first)
        self.assertIsNone(check_section(first, "test"), first)
        self.assertIsNotNone(check_section(second, "test"), second)
        self.assertIsNone(check_section(second, "docs"), second)


class ANoteOfACheck(RecordCase):

    def setUp(self):
        super().setUp()
        self.start_pass()

    def test_the_report_ends_with_the_note_of_the_code_review(self):
        # Scenario: A note of a check
        # Fails when: the code review marks its check as run with the note `Project rules: CODING_STANDARDS.md`, and the last line of the report is not that note
        self.marked("code_review", note=NOTE)
        text = self.report()
        lines = text_lines(text)
        self.assertTrue(lines and lines[-1].endswith(NOTE), "the report ends with %r:\n%s"
                        % (lines[-1:], text))

    def test_the_note_stays_last_after_the_records_of_every_section(self):
        # Scenario: A note of a check
        # Fails when: a finding, a lead, an item outside or an answered record recorded after the note is printed after it, so the note no longer ends the report
        self.marked("code_review", note=NOTE)
        self.add_done("finding", DOCS_FIRST)
        self.add_done("lead", SMELL_LEAD)
        self.add_done("outside", OUTSIDE_DOCS)
        self.add_done("answered", ANSWERED_LOCK)
        text = self.report()
        lines = text_lines(text)
        self.assertTrue(lines[-1].endswith(NOTE), "the report ends with %r:\n%s"
                        % (lines[-1], text))
        for record in (DOCS_FIRST, SMELL_LEAD, OUTSIDE_DOCS, ANSWERED_LOCK):
            with self.subTest(why=record["why"]):
                self.assertIn(record["why"], flat(text), text)

    def test_the_notes_of_two_checks_are_both_kept_as_the_last_lines(self):
        # Scenario: A note of a check
        # Fails when: of two checks marked with a note each, the report keeps only one note, or puts a note anywhere but in the last lines
        self.marked("code_review", note=NOTE)
        self.marked("smell", note=SMELL_NOTE)
        self.add_done("lead", SMELL_LEAD)
        text = self.report()
        last = text_lines(text)[-2:]
        self.assertEqual(len(last), 2, text)
        self.assertEqual(sorted(NOTE if line.endswith(NOTE) else
                                SMELL_NOTE if line.endswith(SMELL_NOTE) else line
                                for line in last), sorted([NOTE, SMELL_NOTE]), text)

    def test_done_writes_the_note_into_notes_of_its_pass(self):
        # Scenario: A note of a check
        # Fails when: after `done` with a note, the pass in `findings.yaml` holds no field `notes` that holds the note
        self.marked("code_review", note=NOTE)
        notes = self.own_pass(1).get("notes")
        self.assertIn(NOTE, list(strings(notes)), "`notes` of pass 1 is %r" % (notes,))

    def test_a_check_marked_with_a_note_and_no_record_still_says_no_finding(self):
        # Scenario: A note of a check
        # Fails when: the code review, marked as run with a note and no record, has no section under `## Findings` that says `No finding.`
        self.marked("code_review", note=NOTE)
        text = self.report()
        review = check_section(level_2_sections(text).get("Findings", ""), "code_review")
        self.assertIsNotNone(review, "`## Findings` holds no section of the check code_review:\n"
                             "%s" % text)
        self.assertRegex(review, NO_FINDING, text)


class AnAnsweredOffence(RecordCase):

    def setUp(self):
        super().setUp()
        self.start_pass()

    def test_an_answered_record_adds_no_debt_entry(self):
        # Scenario: An answered offence
        # Fails when: `add` of an answered record writes an entry into the debt log, with no type or with one
        self.assertDone(self.add("answered", ANSWERED_LOCK))
        self.assertDone(self.add("answered", dict(ANSWERED_LOCK, type="test",
                                                  why="A second answered offence of the lock.")))
        self.assertEqual(self.entries(), [])

    def test_the_report_lists_the_answered_offence_under_answered_and_not_as_a_finding(self):
        # Scenario: An answered offence
        # Fails when: the answered test-lock offence is missing from `## Answered`, or stands under `## Findings`, `## Leads` or `## Outside the change`
        self.add_done("answered", ANSWERED_LOCK)
        self.marked("test_lock")
        text = self.report()
        sections = level_2_sections(text)
        self.assertIn("Answered", sections, "the report holds no `## Answered`:\n%s" % text)
        self.assertIn(ANSWERED_LOCK["why"], flat(sections["Answered"]), text)
        for heading in ("Findings", "Leads", "Outside the change"):
            with self.subTest(heading=heading):
                self.assertNotIn(ANSWERED_LOCK["why"], flat(sections.get(heading, "")), text)

    def test_the_test_lock_check_with_only_an_answered_record_says_no_finding(self):
        # Scenario: An answered offence
        # Fails when: the test-lock check, which ran and recorded only an answered offence, gives no `No finding.` under `## Findings`
        self.add_done("answered", ANSWERED_LOCK)
        self.marked("test_lock")
        text = self.report()
        lock = check_section(level_2_sections(text).get("Findings", ""), "test_lock")
        self.assertIsNotNone(lock, "`## Findings` holds no section of the check test_lock:\n%s"
                             % text)
        self.assertRegex(lock, NO_FINDING, text)

    def test_findings_yaml_holds_the_answered_record_and_no_finding_of_the_pass(self):
        # Scenario: An answered offence
        # Fails when: `findings.yaml` holds the answered offence as a record of another kind than `answered`, or its pass holds a record of the kind `finding` for it
        (record_id,) = self.add_done("answered", ANSWERED_LOCK)
        record = self.record(record_id)
        self.assertEqual({key: record.get(key) for key in ("check", "kind", "why")},
                         {"check": "test_lock", "kind": "answered", "why": ANSWERED_LOCK["why"]},
                         record)
        self.assertEqual([r for r in self.pass_records(1) if r.get("kind") == "finding"], [])


# ---------------------------------------------------------------------------
# finding-records: A lead or an item outside the change gets a debt entry
# ---------------------------------------------------------------------------


class AnItemOutsideTheChange(RecordCase):
    """The debt log of the project holds one entry before the pass, written by `debt.py add` on
    its own, so an item outside the change adds one more."""

    def setUp(self):
        super().setUp()
        self.assertDone(self.add_entry(type="docs", text="The guide is old.",
                                       where="docs/guide.md:2", why="It names an old flag."))
        self.before = self.entries()
        self.start_pass()

    def new_entries(self):
        old = {entry.get("id") for entry in self.before}
        return [entry for entry in self.entries() if entry.get("id") not in old]

    def test_an_item_outside_of_the_type_docs_adds_one_more_open_entry_of_the_type_docs(self):
        # Scenario: An item outside the change
        # Fails when: an item outside the change of the type `docs` adds no entry to the debt log, more than one, an entry of another type or state than open `docs`, or loses an entry that the log held
        self.add_done("outside", OUTSIDE_DOCS)
        self.assertEqual(len(self.entries()), len(self.before) + 1, self.entries())
        new = self.new_entries()
        self.assertEqual(len(new), 1, self.entries())
        self.assertEqual((new[0].get("type"), new[0].get("state")), ("docs", "open"), new[0])

    def test_add_of_an_item_outside_prints_the_record_id_then_the_id_of_its_entry(self):
        # Scenario: An item outside the change
        # Fails when: `add` of an item outside the change prints no record id followed by a debt id, or a debt id that is not the id of the entry that it added
        ids = self.add_done("outside", OUTSIDE_DOCS)
        self.assertEqual(len(ids), 2, ids)
        self.assertTrue(ids[0].startswith("F") and ids[1].startswith("D"), ids)
        self.assertEqual([entry.get("id") for entry in self.new_entries()], [ids[1]])

    def test_the_record_and_its_entry_name_each_other(self):
        # Scenario: An item outside the change
        # Fails when: the record of an item outside the change names no debt entry or another one, or the found of its entry lacks the change, the pass, the check or the record
        ids = self.add_done("outside", OUTSIDE_DOCS)
        record_id = next((found for found in ids if found.startswith("F")), None)
        self.assertIsNotNone(record_id, "`add` of the item outside printed no record id")
        new = self.new_entries()
        self.assertEqual(len(new), 1, self.entries())
        record = self.record(record_id)
        self.assertEqual((record.get("kind"), record.get("debt")), ("outside", new[0].get("id")),
                         record)
        found = new[0].get("found")
        self.assertIsInstance(found, dict, "the entry holds no found: %r" % new[0])
        self.assertSameNumber(found.get("pass"), 1, "the pass of the found")
        self.assertEqual({key: found.get(key) for key in ("change", "check", "finding")},
                         {"change": CHANGE, "check": "docs", "finding": record_id}, found)

    def test_the_entry_of_an_item_outside_holds_the_last_commit_of_the_pass(self):
        # Scenario: An item outside the change
        # Fails when: the debt entry of an item outside the change holds the HEAD at the time of the call, or no commit, in place of the last commit of its pass
        self.write("docs/guide.md", self.read("docs/guide.md") + "A line after the pass.\n")
        later = self.commit("docs: a commit after the pass started")
        self.add_done("outside", OUTSIDE_DOCS)
        new = self.new_entries()
        self.assertEqual(len(new), 1, self.entries())
        found = new[0].get("found") or {}
        self.assertCommit(found.get("commit"), self.tip, "the commit of the found")
        self.assertFalse(later.startswith(str(found.get("commit"))), found)

    def test_the_report_lists_the_item_under_outside_the_change_with_why_place_and_entry(self):
        # Scenario: An item outside the change
        # Fails when: the item outside the change is missing from `## Outside the change`, stands there with no why, no place or no debt id, or stands under `## Findings` or `## Leads`
        ids = self.add_done("outside", OUTSIDE_DOCS)
        debt_id = next((found for found in ids if found.startswith("D")), None)
        self.assertIsNotNone(debt_id, "`add` of the item outside printed no debt id")
        self.marked("docs")
        text = self.report()
        sections = level_2_sections(text)
        self.assertIn("Outside the change", sections,
                      "the report holds no `## Outside the change`:\n%s" % text)
        outside = sections["Outside the change"]
        self.assertIn(OUTSIDE_DOCS["why"], flat(outside), text)
        self.assertTrue(holds_place(outside, OUTSIDE_DOCS["where"]), text)
        self.assertIn(debt_id, DEBT_ID.findall(outside), text)
        for heading in ("Findings", "Leads"):
            with self.subTest(heading=heading):
                self.assertNotIn(OUTSIDE_DOCS["why"], flat(sections.get(heading, "")), text)

    def test_an_item_outside_with_no_place_is_refused_and_writes_nothing(self):
        # Scenario: An item outside the change
        # Fails when: an item outside the change with no `--where` writes a record or a debt entry, or exits other than 2, while the same item with a place is taken
        before = self.files()
        self.assertRefused(self.add("outside", dict(OUTSIDE_DOCS, where=None)), before)
        self.assertDone(self.add("outside", OUTSIDE_DOCS))


# ---------------------------------------------------------------------------
# debt-log: The thread of an entry stays out of the repo, when the record tool adds the entry
# ---------------------------------------------------------------------------


class TheThreadStaysOutOfTheRepo(RecordCase):
    """Pass 1 starts in setUp, and the debt log holds no entry before it. A call gives the thread
    THREAD of maintainer/test_debt_log.py."""

    def setUp(self):
        super().setUp()
        self.start_pass()

    def entry_of(self, debt_id):
        """The entry of the debt log that holds the id."""
        found = [entry for entry in self.entries() if entry.get("id") == debt_id]
        self.assertEqual(len(found), 1, "the debt log holds %d entries %s: %r"
                         % (len(found), debt_id, self.entries()))
        return found[0]

    def test_a_lead_and_an_item_outside_added_with_the_thread_pass_it_to_their_debt_entry(self):
        # Scenario: The thread stays out of the repo
        # Fails when: the debt entry that `add` of a lead or of an item outside the change writes with `--thread-id` and `--thread-name` lacks the thread id or the thread name, or holds another value than the one given
        for kind, record in (("lead", SMELL_LEAD), ("outside", OUTSIDE_DOCS)):
            with self.subTest(kind=kind):
                done = self.add(kind, dict(record, **THREAD))
                self.assertDone(done)
                debt_ids = DEBT_ID.findall(done.stdout)
                self.assertEqual(len(debt_ids), 1, self.where(done))
                self.assertEqual(thread_of(self.entry_of(debt_ids[0])),
                                 {"thread_id": THREAD_ID, "thread_name": THREAD_NAME},
                                 self.where(done))

    def test_a_lead_and_an_item_outside_with_the_thread_write_it_into_no_file_of_the_repo(self):
        # Scenario: The thread stays out of the repo
        # Fails when: after `add` of a lead and of an item outside the change with `--thread-id` and `--thread-name`, `findings.yaml` or another file of the working tree of the repo holds the thread id or the thread name, as if the record kept the thread beside its debt entry
        for kind, record in (("lead", SMELL_LEAD), ("outside", OUTSIDE_DOCS)):
            self.add_done(kind, dict(record, **THREAD))
        self.assertEqual(sorted(record.get("kind") for record in self.records()),
                         ["lead", "outside"], self.records())
        self.assertNoThreadInTheRepo()

    def test_a_finding_added_with_the_thread_adds_no_debt_entry_and_keeps_no_thread(self):
        # Scenario: The thread stays out of the repo
        # Fails when: `add` of a record of the kind `finding` with `--thread-id` and `--thread-name` is refused, writes a debt entry, or writes the thread id or the thread name into `findings.yaml` or another file of the repo
        done = self.add("finding", dict(DOCS_FIRST, **THREAD))
        self.assertDone(done)
        self.assertEqual(DEBT_ID.findall(done.stdout), [], self.where(done))
        self.assertEqual(self.entries(), [], self.where(done))
        self.assertNoThreadInTheRepo()

    def test_a_lead_added_with_no_thread_gets_an_entry_with_the_project_and_an_empty_thread(self):
        # Scenario: An entry with no thread
        # Fails when: the debt entry that `add` of a lead with no thread writes holds no project or another project than `repo`, the folder name of the main checkout, or a thread id or a thread name other than null, as if the record tool left out the project that the debt tool takes or filled the thread itself
        ids = self.add_done("lead", SMELL_LEAD)
        self.assertEqual(len(ids), 2, ids)
        self.assertEqual(origin(self.entry_of(ids[1])),
                         {"project": PROJECT, "thread_id": None, "thread_name": None})


# ---------------------------------------------------------------------------
# finding-records: The records of readers that write at once are all kept
# ---------------------------------------------------------------------------


class TwoReadersRecordAtOnce(RecordCase):

    def setUp(self):
        super().setUp()
        self.start_pass()

    def test_two_findings_recorded_at_once_keep_both_records_with_two_ids(self):
        # Scenario: Two readers record at once
        # Fails when: two `add` calls of a finding that run at the same time leave one record of the two in `findings.yaml`, or give their two records one id
        whys, printed = [], []
        for number in range(ROUNDS):
            calls = []
            for reader in (1, 2):
                why = "Round %d, reader %d: the guide names a flag that is gone." % (number, reader)
                whys.append(why)
                calls.append(self.add_args("finding", dict(DOCS_FIRST, why=why,
                                                           where="docs/guide.md:%d" % reader)))
            results = self.at_once(calls)
            self.assertAllDone(results)
            for done in results:
                printed += RECORD_ID.findall(done.stdout)
        records = self.records()
        self.assertEqual(sorted(record.get("why") for record in records), sorted(whys),
                         self.where(results[-1]))
        ids = [record.get("id") for record in records]
        self.assertEqual(len(set(ids)), 2 * ROUNDS, ids)
        self.assertEqual(sorted(printed), sorted(ids), printed)

    def test_eight_findings_recorded_at_once_keep_eight_records_with_eight_ids(self):
        # Scenario: Two readers record at once
        # Fails when: of eight `add` calls of a finding that run at the same time, one loses its record from `findings.yaml` or shares its id with another
        calls = [self.add_args("finding", dict(TEST_FINDING, check=check,
                                               why="Reader %d: the upload test exits 1." % reader))
                 for reader, check in enumerate(READING[:8], start=1)]
        results = self.at_once(calls)
        self.assertAllDone(results)
        ids = [record.get("id") for record in self.records()]
        self.assertEqual(len(ids), 8, self.where(results[-1]))
        self.assertEqual(len(set(ids)), 8, ids)

    def test_two_leads_recorded_at_once_keep_both_records_each_with_its_own_entry(self):
        # Scenario: Two readers record at once
        # Fails when: two leads recorded at the same time leave one record, share a record id, or leave a debt entry whose found names a record other than the one that names the entry
        results = self.at_once([self.add_args("lead", SMELL_LEAD),
                                self.add_args("lead", SECOND_LEAD)])
        self.assertAllDone(results)
        records = self.records()
        self.assertEqual(sorted(record.get("why") for record in records),
                         sorted([SMELL_LEAD["why"], SECOND_LEAD["why"]]), self.where(results[-1]))
        self.assertEqual(len({record.get("id") for record in records}), 2, records)
        entries = {entry.get("id"): entry for entry in self.entries()}
        self.assertEqual(len(entries), 2, entries)
        for record in records:
            with self.subTest(record=record.get("id")):
                entry = entries.get(record.get("debt"))
                self.assertIsNotNone(entry, "the record names no entry of the log: %r" % record)
                self.assertEqual((entry.get("found") or {}).get("finding"), record.get("id"),
                                 entry)

    def test_a_done_and_an_add_at_once_keep_both_the_mark_and_the_record(self):
        # Scenario: Two readers record at once
        # Fails when: a `done` and an `add` that run at the same time lose the check from `ran` of the pass, or the record from `findings.yaml`
        whys = []
        for number in range(ROUNDS):
            why = "Round %d: the README names no upload command." % number
            whys.append(why)
            results = self.at_once([["done", "--change", CHANGE, "--pass", "1", "--check",
                                     MECHANICAL[number]],
                                    self.add_args("finding", dict(DOCS_SECOND, why=why))])
            self.assertAllDone(results)
        self.assertEqual(sorted(record.get("why") for record in self.records()), sorted(whys))
        ran = list(strings(self.own_pass(1).get("ran")))
        missing = [check for check in MECHANICAL[:ROUNDS] if check not in ran]
        self.assertEqual(missing, [], "`ran` of pass 1 is %r" % (ran,))


# ---------------------------------------------------------------------------
# finding-records and verify-passes: The record tool answers full or scoped
# ---------------------------------------------------------------------------


class TheCountRule(RecordCase):
    """Pass 1 is full. The count is 3: the `i2c.yaml` of the temporary repo names no
    `repo.verify.full_pass_at`."""

    def setUp(self):
        super().setUp()
        self.start_pass()

    def record_all(self, kind, records, number=1):
        for record in records:
            self.add_done(kind, record, number)

    def test_two_findings_and_three_leads_start_a_scoped_pass_from_the_last_commit_before(self):
        # Scenario: Leads do not count
        # Fails when: after a full pass of two findings and three leads, `pass` starts a full pass, as if the leads counted, or a scoped pass that does not run from the last commit of the pass before to HEAD
        self.record_all("finding", (TEST_FINDING, DOCS_FIRST))
        self.record_all("lead", LEADS)
        match, fix = self.next_pass()
        self.assertEqual(match.group(1, 2), ("2", "scoped"), match.group(0))
        self.assertCommit(match.group(3), self.tip, "the first commit of the scoped pass")
        self.assertCommit(match.group(4), fix, "the last commit of the scoped pass")

    def test_two_findings_three_leads_and_two_items_outside_start_a_scoped_pass(self):
        # Scenario: Leads do not count
        # Fails when: the last full pass holds two findings, three leads and two items outside the change, and `pass` starts a full pass, as if a lead or an item outside counted
        self.record_all("finding", (TEST_FINDING, DOCS_FIRST))
        self.record_all("lead", LEADS)
        self.record_all("outside", OUTSIDES)
        match, _ = self.next_pass()
        self.assertEqual(match.group(1, 2), ("2", "scoped"), match.group(0))

    def test_the_scoped_pass_stands_in_findings_yaml_as_scoped_from_the_pass_before(self):
        # Scenario: Leads do not count
        # Fails when: the scoped pass stands in `findings.yaml` with a kind other than `scoped`, a `from` other than the `to` of the pass before, or a `to` other than HEAD
        self.record_all("finding", (TEST_FINDING, DOCS_FIRST))
        self.record_all("lead", LEADS)
        _, fix = self.next_pass()
        second = self.own_pass(2)
        self.assertEqual((second.get("kind"), second.get("base")), ("scoped", BASE), second)
        self.assertCommit(second.get("from"), self.tip, "`from` of the scoped pass")
        self.assertCommit(second.get("to"), fix, "`to` of the scoped pass")

    def test_two_findings_and_an_answered_offence_start_a_scoped_pass(self):
        # Scenario: An answered offence
        # Fails when: an answered offence counts as a finding of the pass, so two findings and one answered record start a full pass
        self.record_all("finding", (TEST_FINDING, DOCS_FIRST))
        self.add_done("answered", ANSWERED_LOCK)
        match, _ = self.next_pass()
        self.assertEqual(match.group(1, 2), ("2", "scoped"), match.group(0))

    def test_three_findings_of_the_change_start_a_full_pass_from_the_merge_base(self):
        # Scenario: Findings of the change count
        # Fails when: after a full pass of three findings of three checks, `pass` starts a scoped pass, or a full pass that does not run from the merge base to HEAD
        self.record_all("finding", (TEST_FINDING, DOCS_FIRST, CODE_FINDING))
        match, fix = self.next_pass()
        self.assertEqual(match.group(1, 2), ("2", "full"), match.group(0))
        self.assertCommit(match.group(3), self.merge_base, "the first commit of the full pass")
        self.assertCommit(match.group(4), fix, "the last commit of the full pass")
        self.assertEqual(self.own_pass(2).get("kind"), "full")

    def test_two_findings_of_readers_and_a_change_of_the_owner_start_a_full_pass_from_the_merge_base(self):
        # Scenario: A change that the owner asks for at the result gate
        # Fails when: after full pass 1 of two findings of readers and one finding of the check `result_gate`, `pass` starts a scoped pass, as if the change of the owner were left out of the count of 3, or a full pass that does not run from the merge base to HEAD
        self.record_all("finding", (DOCS_FIRST, CODE_FINDING, OWNER_CHANGE))
        match, fix = self.next_pass()
        self.assertEqual(match.group(1, 2), ("2", "full"), match.group(0))
        self.assertCommit(match.group(3), self.merge_base, "the first commit of the full pass")
        self.assertCommit(match.group(4), fix, "the last commit of the full pass")

    def test_a_change_of_the_owner_on_a_scoped_pass_after_a_full_pass_of_two_findings_starts_a_scoped_pass(self):
        # Scenario: A change that the owner asks for at the result gate
        # Fails when: full pass 1 holds two findings of readers and no finding of the check `result_gate`, the scoped pass 2 holds one, and `pass` starts a full pass 3, as if a change of the owner counted on the last pass whatever its kind in place of the last full pass, or a scoped pass 3 that does not start at the last commit of pass 2
        self.record_all("finding", (DOCS_FIRST, CODE_FINDING))
        second, second_fix = self.next_pass()
        self.assertEqual(second.group(1, 2), ("2", "scoped"), second.group(0))
        self.add_done("finding", OWNER_CHANGE, number=2)
        third, third_fix = self.next_pass()
        self.assertEqual(third.group(1, 2), ("3", "scoped"), third.group(0))
        self.assertCommit(third.group(3), second_fix, "the first commit of the third pass")
        self.assertCommit(third.group(4), third_fix, "the last commit of the third pass")

    def test_a_scoped_pass_with_three_findings_does_not_make_the_next_pass_full(self):
        # Scenario: Done when of S3
        # Fails when: three findings of a scoped pass make the next pass full, as if the last pass or every pass counted in place of the last full pass, or the next scoped pass does not start at the last commit of the scoped pass
        self.record_all("finding", (TEST_FINDING, DOCS_FIRST))
        second, second_fix = self.next_pass()
        self.assertEqual(second.group(2), "scoped", second.group(0))
        self.record_all("finding", (dict(TEST_FINDING, why="The test still exits 1."),
                                    dict(DOCS_FIRST, why="The guide still names the flag."),
                                    CODE_FINDING), number=2)
        third, third_fix = self.next_pass()
        self.assertEqual(third.group(1, 2), ("3", "scoped"), third.group(0))
        self.assertCommit(third.group(3), second_fix, "the first commit of the third pass")
        self.assertCommit(third.group(4), third_fix, "the last commit of the third pass")

    def test_the_last_full_pass_counts_and_not_a_full_pass_before_it(self):
        # Scenario: Done when of S3
        # Fails when: after full pass 1 of three findings and full pass 2 of two, `pass` starts a full pass, as if the first or the largest full pass counted in place of the last
        self.record_all("finding", (TEST_FINDING, DOCS_FIRST, CODE_FINDING))
        second, second_fix = self.next_pass()
        self.assertEqual(second.group(2), "full", second.group(0))
        self.record_all("finding", (dict(TEST_FINDING, why="The test still exits 1."),
                                    dict(DOCS_FIRST, why="The guide still names the flag.")),
                        number=2)
        third, _ = self.next_pass()
        self.assertEqual(third.group(1, 2), ("3", "scoped"), third.group(0))
        self.assertCommit(third.group(3), second_fix, "the first commit of the third pass")

    def test_the_report_of_a_scoped_pass_names_it_scoped_with_its_two_commits(self):
        # Scenario: Done when of S3
        # Fails when: the report of a scoped pass gives on its third line another kind than scoped, or other commits than the `to` of the pass before and the HEAD of the pass
        self.record_all("finding", (TEST_FINDING,))
        _, fix = self.next_pass()
        lines = text_lines(self.report(2))
        self.assertGreaterEqual(len(lines), 3, lines)
        match = re.fullmatch(r"Pass: 2, scoped, ([0-9a-f]{7,40})\.\.([0-9a-f]{7,40})", lines[2])
        self.assertIsNotNone(match, "the third line of the report is %r" % lines[2])
        self.assertCommit(match.group(1), self.tip, "the first commit in the report")
        self.assertCommit(match.group(2), fix, "the last commit in the report")


class OwnCountCase(RecordCase):
    """A repo whose `i2c.yaml` holds `repo.verify.full_pass_at` of COUNT, then pass 1, full, which
    records one finding of the change. Holds no test of its own."""

    COUNT = None

    def config(self):
        return super().config() + "  verify:\n    full_pass_at: %d\n" % self.COUNT

    def setUp(self):
        super().setUp()
        self.start_pass()
        self.add_done("finding", TEST_FINDING)


class ARepoThatSetsItsOwnCountOfOne(OwnCountCase):

    COUNT = 1

    def test_a_count_of_1_and_one_finding_start_a_full_pass_from_the_merge_base(self):
        # Scenario: A repo that sets its own count
        # Fails when: with `repo.verify.full_pass_at: 1` in `i2c.yaml` and one finding of the change in the last full pass, `pass` starts a scoped pass, as if the count were 3, or a full pass that does not run from the merge base to HEAD
        match, fix = self.next_pass()
        self.assertEqual(match.group(1, 2), ("2", "full"), match.group(0))
        self.assertCommit(match.group(3), self.merge_base, "the first commit of the full pass")
        self.assertCommit(match.group(4), fix, "the last commit of the full pass")


class ARepoThatSetsItsOwnCountOfTwo(OwnCountCase):

    COUNT = 2

    def test_a_count_of_2_and_one_finding_start_a_scoped_pass_from_the_pass_before(self):
        # Scenario: A repo that sets its own count
        # Fails when: with `repo.verify.full_pass_at: 2` in `i2c.yaml` and one finding of the change in the last full pass, `pass` starts a full pass, as if one finding fewer than the count were enough, or a scoped pass that does not run from the last commit of the pass before to HEAD
        match, fix = self.next_pass()
        self.assertEqual(match.group(1, 2), ("2", "scoped"), match.group(0))
        self.assertCommit(match.group(3), self.tip, "the first commit of the scoped pass")
        self.assertCommit(match.group(4), fix, "the last commit of the scoped pass")


# ---------------------------------------------------------------------------
# The Done when line of S3
# ---------------------------------------------------------------------------


class DoneWhenOfS3(RecordCase):
    """`findings.py add`, `done`, `report` and `pass` run as the interface sheet says, and `pass`
    answers full or scoped from the records of the last full pass."""

    def test_a_pass_with_each_kind_of_record_and_three_marks_gives_the_report_of_the_sheet(self):
        # Scenario: Done when of S3
        # Fails when: a pass with a finding, a lead, an item outside, an answered offence and three checks marked as run gives a report that lacks one part of the interface sheet or holds it out of order, or the next pass is not scoped
        self.start_pass(rules="openspec/verify.md")
        (finding_id,) = self.add_done("finding", dict(TEST_FINDING, **{"introduced-by": self.tip}))
        lead_id, lead_debt = self.add_done("lead", SMELL_LEAD)
        outside_id, outside_debt = self.add_done("outside", OUTSIDE_DOCS)
        (answered_id,) = self.add_done("answered", ANSWERED_LOCK)
        self.assertEqual(len({finding_id, lead_id, outside_id, answered_id}), 4)
        self.marked("test")
        self.marked("adr")
        self.marked("code_review", note=NOTE)
        text = self.report()
        lines = text_lines(text)

        self.assertEqual(lines[:2], ["Verify rules: openspec/verify.md", "Base: main"], text)
        match = re.fullmatch(r"Pass: 1, full, ([0-9a-f]{7,40})\.\.([0-9a-f]{7,40})", lines[2])
        self.assertIsNotNone(match, "the third line of the report is %r" % lines[2])
        self.assertCommit(match.group(1), self.merge_base, "the first commit in the report")
        order = [heading for heading in headings(text) if heading in REPORT_HEADINGS]
        self.assertEqual(order, list(REPORT_HEADINGS), text)

        sections = level_2_sections(text)
        tests = check_section(sections["Findings"], "test")
        self.assertIsNotNone(tests, text)
        for part in (TEST_FINDING["why"], TEST_FINDING["cites"], self.tip[:7]):
            with self.subTest(part=part):
                self.assertIn(part, flat(tests), text)
        self.assertTrue(holds_place(tests, TEST_FINDING["where"]), text)
        adr = check_section(sections["Findings"], "adr")
        self.assertIsNotNone(adr, text)
        self.assertRegex(adr, NO_FINDING, text)
        for heading, record, debt_id in (("Leads", SMELL_LEAD, lead_debt),
                                         ("Outside the change", OUTSIDE_DOCS, outside_debt)):
            with self.subTest(heading=heading):
                self.assertIn(record["why"], flat(sections[heading]), text)
                self.assertIn(debt_id, DEBT_ID.findall(sections[heading]), text)
        self.assertIn(ANSWERED_LOCK["why"], flat(sections["Answered"]), text)
        self.assertTrue(lines[-1].endswith(NOTE), "the report ends with %r" % lines[-1])

        match, fix = self.next_pass()
        self.assertEqual(match.group(1, 2), ("2", "scoped"), match.group(0))
        self.assertCommit(match.group(3), self.tip, "the first commit of pass 2")
        self.assertCommit(match.group(4), fix, "the last commit of pass 2")

    def test_done_refuses_a_pass_or_a_change_that_does_not_exist_and_writes_nothing(self):
        # Scenario: Done when of S3
        # Fails when: `done` marks a check on a pass that `findings.yaml` does not hold or in a change folder that does not exist, exits other than 2 for it or writes a file, while it marks pass 1 of the change
        self.start_pass()
        self.marked("docs")
        before = self.files()
        for args in (["--change", CHANGE, "--pass", "2"], ["--change", "no-such-change",
                                                           "--pass", "1"]):
            with self.subTest(args=args):
                done = self.findings("done", *args, "--check", "docs")
                self.assertRefused(done, before)
        self.assertFalse((self.repo / "openspec" / "changes" / "no-such-change").exists())

    def test_a_finding_of_the_type_security_adds_no_debt_entry(self):
        # Scenario: Done when of S3
        # Fails when: a record of the kind `finding` that names the type `security` writes an entry into the debt log, as if the type and not the kind made a debt entry
        self.start_pass()
        done = self.add("finding", {"check": "smell", "type": "security", "cites": "CWE-78",
                                    "why": "The name of the file reaches a shell command "
                                           "unquoted.",
                                    "plain": "A file name is pasted into a shell command as "
                                             "it is. A name with a semicolon in it could run "
                                             "a second command of the sender's choice.",
                                    "where": "src/upload.py:4"})
        self.assertDone(done)
        self.assertEqual(DEBT_ID.findall(done.stdout), [], self.where(done))
        self.assertEqual(self.entries(), [])


# ---------------------------------------------------------------------------
# finding-records: The record tool takes two checks of Ship (slice S4 of phases-review-ship)
# ---------------------------------------------------------------------------


# A red check of the host, as Ship records it: the name and the link of the check, and no place.
HOST_FINDING = {"check": "host_check",
                "cites": "Check build: https://ci.example/team/upload/runs/101",
                "why": "The check build of the host failed for the head of the pull request.",
                "plain": "The host builds the branch on its own machines, and that build broke. "
                         "The pull request cannot be merged until the build passes again."}
# A conflict with the default branch, as Ship records it: the default branch and its commit, and
# no place.
MERGE_FINDING = {"check": "merge", "cites": "Default branch main at 3c5e7a9",
                 "why": "The branch does not merge with main, which changed the upload since.",
                 "plain": "Someone changed the same lines of the upload on main after this "
                          "branch started. Git cannot join the two versions by itself, so a "
                          "person has to choose."}
SHIP_FINDINGS = (HOST_FINDING, MERGE_FINDING)
# A place as the report writes it: a path with a line.
PLACE_WORD = re.compile(r"[\w./-]+\.\w+:\d+")


class ShipRecordCase(ARefusalCase):
    """ARefusalCase with the two records of Ship: `add_ship` takes one with no place and gives
    its id."""

    def add_ship(self, record):
        done = self.add("finding", record)
        self.assertDone(done)
        ids = RECORD_ID.findall(done.stdout)
        self.assertEqual(len(ids), 1, self.where(done))
        return ids[0]

    def assertHeldWithNoPlace(self, record_id, record):
        held = self.record(record_id)
        self.assertEqual({key: held.get(key) for key in ("check", "kind", "why", "cites")},
                         {"check": record["check"], "kind": "finding", "why": record["why"],
                          "cites": record["cites"]}, held)
        self.assertFalse(held.get("where"), held)


class AFindingOfACheckOfTheHostWithNoPlace(ShipRecordCase):

    def test_a_finding_of_host_check_with_no_place_is_taken_and_held_with_its_id(self):
        """Scenario: A finding of a check of the host with no place

        Done when of S4: `findings.py add` takes a finding of the check `host_check` with no
        place.

        Fails when: `add` of a finding of the check `host_check` with its why, a citation of the
        name and the link of the failed check and no `--where` is refused, prints not one record
        id, or leaves in `findings.yaml` no record of that id with the check `host_check`, the
        kind `finding`, the why, the citation and no place
        """
        record_id = self.add_ship(HOST_FINDING)
        self.assertHeldWithNoPlace(record_id, HOST_FINDING)

    def test_a_finding_of_host_check_with_no_place_adds_no_debt_entry(self):
        """Scenario: A finding of a check of the host with no place
        The edge: a record of the kind `finding`, which goes to no debt log, as any finding.

        Fails when: `add` of a finding of the check `host_check` with no place is refused, or
        prints a debt id or writes an entry into the debt log, as if a record with no place were
        a lead
        """
        before = self.entries()
        done = self.add("finding", HOST_FINDING)
        self.assertDone(done)
        self.assertEqual(DEBT_ID.findall(done.stdout), [], self.where(done))
        self.assertEqual(self.entries(), before)


class AFindingOfTheCheckMergeWithNoPlace(ShipRecordCase):

    def test_a_finding_of_merge_with_no_place_is_taken_and_held_with_its_id(self):
        """Scenario: A finding of the check merge with no place

        Done when of S4: `findings.py add` takes a finding of the check `merge` with no place.

        Fails when: `add` of a finding of the check `merge` with its why, a citation of the
        default branch and its commit and no `--where` is refused, prints not one record id, or
        leaves in `findings.yaml` no record of that id with the check `merge`, the kind
        `finding`, the why, the citation and no place
        """
        record_id = self.add_ship(MERGE_FINDING)
        self.assertHeldWithNoPlace(record_id, MERGE_FINDING)

    def test_each_other_check_still_needs_a_place_while_the_two_of_ship_do_not(self):
        """Scenario: A place with no line
        The edge: the rule of the place is dropped for `host_check` and `merge` alone; each of
        the twenty-one other checks keeps it.

        Fails when: the tool drops the rule of the place for more checks than `host_check` and
        `merge`, so a finding of another check, the check of the owner `result_gate` included,
        is taken with no `--where`, or a finding of one of the two of Ship with no place is
        refused
        """
        for record in SHIP_FINDINGS:
            with self.subTest(check=record["check"]):
                self.add_ship(record)
        for check in MECHANICAL + READING + OWNER:
            with self.subTest(check=check):
                before = self.files()
                self.assertRefused(self.add("finding", dict(TEST_FINDING, check=check,
                                                            where=None)), before)

    def test_a_check_name_close_to_host_check_or_merge_is_refused(self):
        """Scenario: An unknown check
        The edge: names close to the two checks of Ship that the interface sheet does not name.

        Fails when: `add` or `done` takes a check name close to `host_check` or `merge`
        (`host-check`, `Host_check`, `hostcheck`, `host`, `merges`, `merge_check` or `Merge`),
        exits other than 2 for it or writes a file, as if the tool matched the checks of Ship
        loosely, while it takes `host_check` and `merge` with no place
        """
        for record in SHIP_FINDINGS:
            with self.subTest(check=record["check"]):
                self.add_ship(record)
        for check in ("host-check", "Host_check", "hostcheck", "host", "merges", "merge_check",
                      "Merge"):
            with self.subTest(check=check):
                before = self.files()
                self.assertRefused(self.add("finding", dict(HOST_FINDING, check=check)), before)
                self.assertRefused(self.mark(check), before)


class AFindingOfTheCheckMergeWithNoWhy(ShipRecordCase):
    """Each test first records the same finding with its why, which the tool takes, so the
    refusal is the one of the missing why and not the one of an unknown check."""

    def test_a_finding_of_merge_with_no_why_is_refused_with_exit_2_and_writes_nothing(self):
        """Scenario: A finding of the check merge with no why

        Fails when: `add` of a finding of the check `merge` with a citation, no place and no
        `--why` writes a record, changes `findings.yaml` or the debt log, or exits other than 2
        with one line `findings:`, while the same finding with its why is taken
        """
        self.add_ship(MERGE_FINDING)
        before = self.files()
        self.assertRefused(self.add("finding", dict(MERGE_FINDING, why=None)), before)

    def test_a_finding_of_merge_with_an_empty_or_blank_why_is_refused(self):
        """Scenario: A finding of the check merge with no why
        The edge: a why that is given and holds nothing, or only spaces.

        Fails when: `add` of a finding of the check `merge` with no place and a `--why` that is
        empty or only spaces writes a record or exits other than 2, while the same finding with
        its why is taken
        """
        self.add_ship(MERGE_FINDING)
        for why in ("", "   "):
            with self.subTest(why=why):
                before = self.files()
                self.assertRefused(self.add("finding", dict(MERGE_FINDING, why=why)), before)

    def test_a_finding_of_host_check_with_no_why_is_refused(self):
        """Scenario: A finding with no why
        The edge: the other check of Ship, `host_check`, with no place.

        Fails when: `add` of a finding of the check `host_check` with no place and no why, or a
        blank one, writes a record or exits other than 2, as if the check of the host needed no
        why, while the same finding with its why is taken
        """
        self.add_ship(HOST_FINDING)
        for why in (None, "  "):
            with self.subTest(why=why):
                before = self.files()
                self.assertRefused(self.add("finding", dict(HOST_FINDING, why=why)), before)

    def test_a_finding_of_a_check_of_ship_with_no_citation_is_refused(self):
        """Scenario: A finding with no citation
        The edge: a finding of `host_check` or `merge` with no place still cites the check that
        failed, or the default branch and its commit.

        Fails when: `add` of a finding of the check `host_check` or `merge` with no place and no
        `--cites`, or a blank one, writes a record or exits other than 2, as if a record with no
        place needed no citation, while the same finding with its citation is taken
        """
        for record in SHIP_FINDINGS:
            self.add_ship(record)
            for cites in (None, "  "):
                with self.subTest(check=record["check"], cites=cites):
                    before = self.files()
                    self.assertRefused(self.add("finding", dict(record, cites=cites)), before)


class ARecordWithNoPlaceInTheReport(ShipRecordCase):

    def record_line(self, text, record):
        """The one line of the report that holds the why of `record`, in the section of its
        check under `## Findings`."""
        sections = level_2_sections(text)
        self.assertIn("Findings", sections, "the report holds no `## Findings`:\n%s" % text)
        section = check_section(sections["Findings"], record["check"])
        self.assertIsNotNone(section, "`## Findings` holds no section of the check %s:\n%s"
                             % (record["check"], text))
        found = [line for line in section.splitlines() if record["why"] in flat(line)]
        self.assertEqual(len(found), 1, "the section of %s holds not one line with the why:\n%s"
                         % (record["check"], text))
        return found[0]

    def test_a_finding_of_host_check_stands_in_its_section_with_why_and_citation(self):
        """Scenario: A record with no place in the report

        Fails when: the report of a pass that holds a finding of the check `host_check` with no
        place shows no section of `host_check` under `## Findings`, or shows the finding there
        without its why or without what it cites
        """
        self.add_ship(HOST_FINDING)
        line = self.record_line(self.report(), HOST_FINDING)
        self.assertIn(HOST_FINDING["cites"], line)

    def test_the_line_of_a_record_with_no_place_names_no_place(self):
        """Scenario: A record with no place in the report
        The edge: the line names nothing in place of the place, for the record of `host_check`
        and for the one of `merge`.

        Fails when: the line of a finding of `host_check` or `merge` with no place in the report
        names a place of a file with a line, or `None` or `null` in place of the place, or the
        report fails on the record with no place
        """
        for record in SHIP_FINDINGS:
            self.add_ship(record)
        text = self.report()
        for record in SHIP_FINDINGS:
            with self.subTest(check=record["check"]):
                line = self.record_line(text, record)
                self.assertIsNone(PLACE_WORD.search(line), line)
                self.assertFalse(names(line, "None") or names(line, "null"), line)


# A lead of the check of the host and an item outside the change of the check merge, as a reader
# could record them: each with a type, and with no place. Their debt entry would hold the place.
HOST_LEAD = {"check": "host_check", "type": "test", "where": None,
             "why": "The check build of the host runs the tests twice, so it takes twice as long."}
MERGE_OUTSIDE = {"check": "merge", "type": "docs", "where": None,
                 "why": "The guide of main names a merge rule that the change does not touch."}


class ALeadOfACheckOfTheHostWithNoPlace(ShipRecordCase):
    """Requirement: A lead of a check of Ship keeps its place (the owner's answer of fix round 1:
    only a finding of `host_check` or `merge` goes without a place)."""

    def test_a_lead_of_host_check_and_an_item_outside_of_merge_with_no_place_are_refused(self):
        """Scenario: A lead of a check of the host with no place
        The edges inside the rule, taken first: a finding of `host_check` with no place, and
        the same lead with a place, which gets its debt entry.

        Fails when: the tool drops the rule of the place for a lead or an item outside the
        change of a check of Ship, as it does for a finding of those checks, so a lead of
        `host_check` or an item outside of `merge` with no `--where` is taken, written to
        `findings.yaml` or to the debt log, ends with another exit than 2 or with a trace,
        while a finding of `host_check` with no place and the lead with a place are taken
        """
        self.add_ship(HOST_FINDING)
        done = self.add("lead", dict(HOST_LEAD, where="tests/test_upload.py:4"))
        self.assertDone(done)
        self.assertEqual(len(DEBT_ID.findall(done.stdout)), 1, self.where(done))
        for kind, record in (("lead", HOST_LEAD), ("outside", MERGE_OUTSIDE)):
            with self.subTest(kind=kind, check=record["check"]):
                before = self.files()
                self.assertRefused(self.add(kind, record), before)


# ---------------------------------------------------------------------------
# finding-records: A finding holds a plain explanation (slice S5 of build-verify-reports)
# ---------------------------------------------------------------------------


# A plain explanation of three sentences, for a finding of TEST_FINDING.
THREE_SENTENCES = ("The test that sends a file to the store stops with an error before the file "
                   "is kept. So nobody can tell from the tests whether an upload works. A user "
                   "could lose a file and the build would not notice.")
# The text of a file for `--plain-file`: two sentences and the line break at the end of a file.
FILE_TEXT = ("The guide shows an option that the command does not have. A reader who copies the "
             "line from the guide gets an error and does not know why.\n")
# A finding of the docs check that a test records once its plain explanation is settled.
GUIDE_FINDING = {"check": "docs", "cites": "Requirement: The guide names each flag",
                 "why": "The guide shows a flag for the size that the upload does not take.",
                 "where": "docs/guide.md:3"}


class PlainCase(RecordCase):
    """Pass 1 starts in setUp, with a lead, so `findings.yaml` and `debt.yaml` both hold a record
    before a call. `plain_file` writes a text file outside the repo and gives its path. A record
    given to `add` with the key `plain-file` passes `--plain-file`; the key `plain` with the value
    None leaves `--plain` out."""

    def setUp(self):
        super().setUp()
        self.start_pass()
        self.add_done("lead", SMELL_LEAD)

    def plain_file(self, text, name="plain.txt"):
        path = self.tmp / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def added_id(self, kind, record):
        """`add`, which must exit 0 and print one record id; that id."""
        done = self.add(kind, record)
        self.assertDone(done)
        ids = RECORD_ID.findall(done.stdout)
        self.assertEqual(len(ids), 1, self.where(done))
        return ids[0]


class AFindingWithAPlainExplanation(PlainCase):

    def test_the_record_holds_the_text_of_three_sentences_as_its_plain_explanation(self):
        """Scenario: A finding with a plain explanation

        Fails when: `add` of a finding with `--plain` and a text of three sentences is refused,
        or leaves in `findings.yaml` a record whose field `plain` is missing or holds another
        text than the one given
        """
        record_id = self.added_id("finding", dict(TEST_FINDING, plain=THREE_SENTENCES))
        self.assertEqual(self.record(record_id).get("plain"), THREE_SENTENCES)

    def test_the_record_keeps_its_one_sentence_why_beside_the_plain_explanation(self):
        """Scenario: A finding with a plain explanation
        The edge: the plain explanation stands beside the why, not in its place.

        Fails when: the record of a finding with `--plain` holds the plain explanation in the
        place of its why, or loses its why, its citation or its place
        """
        record_id = self.added_id("finding", dict(TEST_FINDING, plain=THREE_SENTENCES))
        record = self.record(record_id)
        self.assertEqual({key: record.get(key) for key in ("why", "cites", "plain")},
                         {"why": TEST_FINDING["why"], "cites": TEST_FINDING["cites"],
                          "plain": THREE_SENTENCES}, record)
        self.assertPlace(record.get("where"), TEST_FINDING["where"])


class APlainExplanationFromAFile(PlainCase):

    def test_the_record_holds_the_text_of_the_file_as_its_plain_explanation(self):
        """Scenario: A plain explanation from a file

        Fails when: `add` of a finding with `--plain-file` and the path of a text file is
        refused, or leaves a record whose field `plain` is missing, holds the path of the file
        in place of its text, or holds another text than the text of the file
        """
        path = self.plain_file(FILE_TEXT)
        record_id = self.added_id("finding", dict(GUIDE_FINDING, **{"plain-file": path}))
        held = self.record(record_id).get("plain")
        self.assertIsInstance(held, str, self.record(record_id))
        self.assertEqual(held.strip(), FILE_TEXT.strip(), self.record(record_id))


class AFindingWithNoPlainExplanation(PlainCase):
    """Each test first records a finding with its plain explanation, which the tool takes, so the
    refusal is the one of the missing plain explanation and not the one of an unknown option."""

    def test_a_finding_with_neither_option_is_refused_with_exit_2_and_writes_nothing(self):
        """Scenario: A finding with no plain explanation

        Fails when: `add` of a finding with a check, a citation, a why and a place, and neither
        `--plain` nor `--plain-file`, writes a record, changes `findings.yaml` or the debt log,
        or exits other than 2 with one line `findings:`, while the same kind of finding with a
        plain explanation is taken
        """
        self.added_id("finding", TEST_FINDING)
        before = self.files()
        self.assertRefused(self.add("finding", dict(GUIDE_FINDING, plain=None)), before)

    def test_the_refusal_names_the_two_options(self):
        """Scenario: A finding with no plain explanation

        Fails when: the line on stderr of the refusal of a finding with no plain explanation
        does not name `--plain` and `--plain-file`, each as a word of its own
        """
        self.added_id("finding", TEST_FINDING)
        done = self.add("finding", dict(GUIDE_FINDING, plain=None))
        self.assertEqual(done.returncode, 2, self.where(done))
        self.assertTrue(names(done.stderr, "--plain") and names(done.stderr, "--plain-file"),
                        "the refusal names not both options:\n" + self.where(done))

    def test_an_empty_or_blank_plain_explanation_is_refused(self):
        """Scenario: A finding with no plain explanation
        The edge: a `--plain` that is given and holds nothing, or only spaces.

        Fails when: `add` of a finding whose `--plain` is empty or only spaces writes a record,
        changes a file or exits other than 2, as if any value of the option were an explanation
        """
        self.added_id("finding", TEST_FINDING)
        for text in ("", "   "):
            with self.subTest(plain=text):
                before = self.files()
                self.assertRefused(self.add("finding", dict(GUIDE_FINDING, plain=text)), before)

    def test_a_file_that_holds_nothing_or_only_spaces_is_refused(self):
        """Scenario: A finding with no plain explanation
        The edge: a `--plain-file` that the tool can read, and whose text is empty or blank.

        Fails when: `add` of a finding whose `--plain-file` names a file that is empty or holds
        only spaces and line breaks writes a record or exits other than 2, as if a file that
        can be read always held an explanation
        """
        self.added_id("finding", TEST_FINDING)
        for number, text in enumerate(("", "  \n\n")):
            with self.subTest(text=text):
                path = self.plain_file(text, "empty-%d.txt" % number)
                before = self.files()
                self.assertRefused(self.add("finding", dict(GUIDE_FINDING,
                                                            **{"plain-file": path})), before)

    def test_a_finding_of_each_of_the_twenty_three_checks_needs_a_plain_explanation(self):
        """Scenario: A finding with no plain explanation
        The rule: a record of the kind `finding` holds one, whoever writes it, so each check:
        the mechanical ones and the reading ones of the sub-agents, `result_gate` of the
        session, and `host_check` and `merge` of Ship.

        Fails when: a finding of one of the twenty-three checks with no plain explanation is
        taken, as if the rule held only for the readers of verify, or the same finding with a
        plain explanation is refused
        """
        for check in CHECKS:
            with self.subTest(check=check):
                record = dict(TEST_FINDING, check=check,
                              why="The %s check found that a file is not uploaded." % check,
                              plain=None)
                before = self.files()
                self.assertRefused(self.add("finding", record), before)
                self.added_id("finding", dict(record, plain=THREE_SENTENCES))


class APlainExplanationThatRepeatsTheWhy(PlainCase):

    def test_a_plain_explanation_equal_to_the_why_is_refused_with_exit_2_and_writes_nothing(self):
        """Scenario: A plain explanation that repeats the why

        Fails when: `add` of a finding whose `--plain` text equals its `--why` text writes a
        record, changes a file or exits other than 2, while a finding with a plain explanation
        of its own is taken
        """
        self.added_id("finding", TEST_FINDING)
        before = self.files()
        self.assertRefused(self.add("finding", dict(GUIDE_FINDING, plain=GUIDE_FINDING["why"])),
                           before)

    def test_a_plain_explanation_that_starts_with_the_why_and_goes_on_is_taken(self):
        """Scenario: A plain explanation that repeats the why
        The edge on the other side: a text that holds the why and more is not equal to it.

        Fails when: the tool refuses a plain explanation that holds the why and goes on with a
        sentence of its own, as if it refused any text that holds the why
        """
        longer = GUIDE_FINDING["why"] + " A reader who tries the flag gets an error."
        record_id = self.added_id("finding", dict(GUIDE_FINDING, plain=longer))
        self.assertEqual(self.record(record_id).get("plain"), longer)


class BothOptionsAtOnce(PlainCase):

    def test_plain_and_plain_file_in_one_call_are_refused_with_exit_2_and_write_nothing(self):
        """Scenario: Both options at once

        Fails when: `add` of a finding with `--plain` and `--plain-file` in one call writes a
        record, keeps one of the two texts, changes a file or exits other than 2, while each of
        the two options alone is taken
        """
        path = self.plain_file(FILE_TEXT)
        self.added_id("finding", dict(GUIDE_FINDING, **{"plain-file": path}))
        self.added_id("finding", dict(TEST_FINDING, plain=THREE_SENTENCES))
        before = self.files()
        self.assertRefused(self.add("finding", dict(DOCS_SECOND, **{"plain-file": path})),
                           before)


class AFileThatCannotBeRead(PlainCase):
    """Each test first records a finding with `--plain-file` and a file that it can read."""

    def test_a_path_that_names_no_file_is_refused_with_exit_2_and_writes_nothing(self):
        """Scenario: A file that cannot be read

        Fails when: `add` of a finding with `--plain-file` and a path that names no file writes
        a record, changes a file, ends with a trace, or exits other than 2 with one line
        `findings:`, while a path of a text file is taken
        """
        self.added_id("finding", dict(GUIDE_FINDING, **{"plain-file": self.plain_file(FILE_TEXT)}))
        missing = str(self.tmp / "no-such-explanation.txt")
        before = self.files()
        self.assertRefused(self.add("finding", dict(TEST_FINDING, plain=None,
                                                    **{"plain-file": missing})), before)

    def test_the_refusal_names_the_path(self):
        """Scenario: A file that cannot be read

        Fails when: the line on stderr of the refusal of a `--plain-file` that names no file
        does not hold the path that the call gave
        """
        self.added_id("finding", dict(GUIDE_FINDING, **{"plain-file": self.plain_file(FILE_TEXT)}))
        missing = str(self.tmp / "no-such-explanation.txt")
        done = self.add("finding", dict(TEST_FINDING, plain=None, **{"plain-file": missing}))
        self.assertEqual(done.returncode, 2, self.where(done))
        self.assertIn(missing, done.stderr, self.where(done))

    def test_a_path_that_names_a_folder_is_refused(self):
        """Scenario: A file that cannot be read
        The edge: the path names a folder that exists, which holds no text to read.

        Fails when: `add` of a finding with `--plain-file` and the path of a folder writes a
        record, ends with a trace, or exits other than 2 with one line `findings:`
        """
        self.added_id("finding", dict(GUIDE_FINDING, **{"plain-file": self.plain_file(FILE_TEXT)}))
        folder = self.tmp / "a-folder"
        folder.mkdir()
        before = self.files()
        self.assertRefused(self.add("finding", dict(TEST_FINDING, plain=None,
                                                    **{"plain-file": str(folder)})), before)


class ALeadWithNoPlainExplanation(PlainCase):

    def test_a_lead_with_no_plain_explanation_prints_its_record_id_and_its_debt_id(self):
        """Scenario: A lead with no plain explanation

        Fails when: `add` of a lead with a type and a place and no plain explanation is
        refused, or prints not one record id and one debt id, as if the rule of a finding held
        for each kind
        """
        done = self.add("lead", SECOND_LEAD)
        self.assertDone(done)
        self.assertEqual(len(RECORD_ID.findall(done.stdout)), 1, self.where(done))
        self.assertEqual(len(DEBT_ID.findall(done.stdout)), 1, self.where(done))

    def test_an_item_outside_and_an_answered_record_with_no_plain_explanation_are_taken(self):
        """Scenario: A lead with no plain explanation
        The edge: the two other kinds that are no finding.

        Fails when: `add` of an item outside the change or of an answered record with no plain
        explanation is refused, as if every kind but the lead needed one
        """
        for kind, record in (("outside", OUTSIDE_DOCS), ("answered", ANSWERED_LOCK)):
            with self.subTest(kind=kind):
                self.added_id(kind, record)

    def test_a_lead_with_a_plain_explanation_is_taken_and_holds_it(self):
        """Scenario: A lead with no plain explanation
        The edge on the other side: a record of another kind may hold one.

        Fails when: `add` of a lead with `--plain` is refused, or its record holds no field
        `plain` with the text given
        """
        text = ("The test of the upload can never pass, whatever the code does. A test that "
                "never passes hides each real fault behind the same red line.")
        record_id = self.added_id("lead", dict(SECOND_LEAD, plain=text))
        self.assertEqual(self.record(record_id).get("plain"), text)


class AFindingOfShipWithNoPlainExplanation(PlainCase):

    def test_a_finding_of_merge_with_a_why_and_a_citation_and_no_plain_is_refused(self):
        """Scenario: A finding of Ship with no plain explanation

        Fails when: `add` of a finding of the check `merge` with a why and a citation, and no
        plain explanation, writes a record, changes a file or exits other than 2, as if Ship
        need not explain, while the same finding with its plain explanation is taken
        """
        self.added_id("finding", MERGE_FINDING)
        before = self.files()
        self.assertRefused(self.add("finding", dict(MERGE_FINDING, plain=None)), before)

    def test_a_finding_of_host_check_with_no_plain_is_refused(self):
        """Scenario: A finding of Ship with no plain explanation
        The edge: the other check of Ship, with no place either.

        Fails when: `add` of a finding of the check `host_check` with a why, a citation and no
        place, and no plain explanation, writes a record or exits other than 2, while the same
        finding with its plain explanation is taken
        """
        self.added_id("finding", HOST_FINDING)
        before = self.files()
        self.assertRefused(self.add("finding", dict(HOST_FINDING, plain=None)), before)


class AFindingOfTheChangeWithAPlainExplanation(PlainCase):

    def test_the_record_holds_its_id_its_pass_and_each_field_given(self):
        """Scenario: A finding of the change

        Fails when: `add` of a finding with a check, a citation, a why, a plain explanation and
        a file with a line prints not one record id, or leaves a record of that id that lacks
        its pass or one of the check, kind, citation, why, plain explanation and place given,
        or holds another value for one of them
        """
        record_id = self.added_id("finding", dict(TEST_FINDING, plain=THREE_SENTENCES))
        record = self.record(record_id)
        self.assertSameNumber(record.get("pass"), 1, "the pass of the record")
        self.assertEqual(
            {key: record.get(key) for key in ("check", "kind", "cites", "why", "plain")},
            {"check": "test", "kind": "finding", "cites": TEST_FINDING["cites"],
             "why": TEST_FINDING["why"], "plain": THREE_SENTENCES}, record)
        self.assertPlace(record.get("where"), TEST_FINDING["where"])

    def test_the_pass_of_the_record_names_its_last_commit(self):
        """Scenario: A finding of the change

        Fails when: the record of a finding with a plain explanation names a pass that
        `findings.yaml` does not hold, or a pass whose last commit is not the HEAD at which the
        pass started
        """
        record_id = self.added_id("finding", dict(TEST_FINDING, plain=THREE_SENTENCES))
        own = self.own_pass(self.record(record_id).get("pass"))
        self.assertCommit(own.get("to"), self.tip, "the last commit of the pass of the record")


# ---------------------------------------------------------------------------
# finding-records: A record from before the change still prints (slice S5 of build-verify-reports)
# ---------------------------------------------------------------------------


def older_record(record_id, number, kind, given, outcome=None, debt=None):
    """A record in the form of `findings.yaml` before the change: the twelve fields of today and
    no field `plain`."""
    return {"id": record_id, "pass": number, "check": given["check"], "kind": kind,
            "cites": given.get("cites"), "why": given["why"], "where": given.get("where"),
            "introduced_by": None, "type": given.get("type"), "route": None,
            "outcome": outcome, "debt": debt}


class AnOlderFileCase(RecordCase):
    """A `findings.yaml` written in the form of before the change. Pass 1 starts and its checks
    `test`, `docs` and `smell` are marked, then a fix commit and pass 2, each with the record
    tool. Then the records are written by hand, none with a field `plain`: in pass 1, F1 the test
    finding with no outcome, F2 the first docs finding `fixed` and F3 a lead with its debt id; in
    pass 2, F4 the second docs finding. `self.second_to` is the `to` commit of pass 2."""

    def setUp(self):
        super().setUp()
        self.start_pass()
        for check in ("test", "docs", "smell"):
            self.marked(check)
        _, self.second_to = self.next_pass()
        self.marked("docs", 2)
        self.older = [older_record("F1", 1, "finding", TEST_FINDING),
                      older_record("F2", 1, "finding", DOCS_FIRST, outcome="fixed"),
                      older_record("F3", 1, "lead", SMELL_LEAD, debt="D1"),
                      older_record("F4", 2, "finding", DOCS_SECOND)]
        self.write_records(self.older)

    def write_records(self, records):
        path = self.repo / FINDINGS_FILE
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        data["findings"] = records
        path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True),
                        encoding="utf-8")
        self.assertFalse(any("plain" in record for record in self.records()),
                         "the older file holds a field plain")

    def printed(self, number):
        """`report` of the pass, which must exit 0 with nothing on stderr; its stdout."""
        done = self.findings("report", "--change", CHANGE, "--pass", str(number))
        self.assertEqual((done.returncode, done.stderr), (0, ""), self.where(done))
        return done.stdout

    def section_line(self, body, record, text):
        lines = [line for line in body.splitlines() if record["why"] in flat(line)]
        self.assertEqual(len(lines), 1, "the section holds %d lines with the why %r:\n%s"
                         % (len(lines), record["why"], text))
        return lines[0]


class TheReportOfAnOlderFile(AnOlderFileCase):

    def test_the_report_of_pass_1_exits_0_and_prints_each_finding_under_its_check(self):
        """Scenario: The report of an older file

        Fails when: `report` on a `findings.yaml` whose records hold no field `plain` exits
        other than 0, writes on stderr, or leaves out a finding of the pass, its why, its
        citation or its place, under the section of its check, as if a record with no plain
        explanation were refused or dropped
        """
        text = self.printed(1)
        sections = level_2_sections(text)
        self.assertIn("Findings", sections, text)
        for record in (TEST_FINDING, DOCS_FIRST):
            with self.subTest(check=record["check"]):
                section = check_section(sections["Findings"], record["check"])
                self.assertIsNotNone(section, "no section of the check %s:\n%s"
                                     % (record["check"], text))
                line = self.section_line(section, record, text)
                self.assertIn(record["cites"], line)
                self.assertTrue(holds_place(line, record["where"]), line)

    def test_the_report_of_pass_1_opens_with_its_three_lines_and_lists_the_lead(self):
        """Scenario: The report of an older file

        Fails when: the report of an older file loses its three first lines, or the lead with
        no plain explanation under `## Leads` with its why and its debt id
        """
        text = self.printed(1)
        first = [line.replace("`", "") for line in text.splitlines()[:3]]
        self.assertEqual(first[:2], ["Verify rules: none", "Base: %s" % BASE], text)
        self.assertTrue(first[2].startswith("Pass: 1, full,"), text)
        leads = level_2_sections(text).get("Leads", "")
        line = self.section_line(leads, SMELL_LEAD, text)
        self.assertTrue(names(line, "D1"), line)

    def test_the_report_of_pass_2_lists_the_older_finding_left_open_by_pass_1(self):
        """Scenario: The report of an older file
        The edge: the records of two passes, one finding of pass 1 open and one fixed.

        Fails when: the report of pass 2 of an older file leaves out its own finding under its
        check, leaves out the finding of pass 1 with no outcome under `## Open from earlier
        passes` with `pass 1` and the `to` commit of pass 1, or lists the fixed one there
        """
        text = self.printed(2)
        sections = level_2_sections(text)
        section = check_section(sections.get("Findings", ""), "docs")
        self.assertIsNotNone(section, text)
        self.section_line(section, DOCS_SECOND, text)
        body = sections.get(OPEN, "")
        line = self.section_line(body, TEST_FINDING, text)
        self.assertTrue(names(line, "pass 1") and self.tip in line, line)
        self.assertNotIn(DOCS_FIRST["why"], flat(body), text)

    def test_the_report_prints_no_none_or_null_for_the_missing_plain_explanation(self):
        """Scenario: The report of an older file
        The edge: a record whose field `plain` is missing, not empty.

        Fails when: the report of an older file names `None` or `null`, or a word of an error,
        in a line of a record (a line that names a record id), as if the missing plain
        explanation were printed as a value
        """
        for number in (1, 2):
            with self.subTest(number=number):
                text = self.printed(number)
                lines = [line for line in text.splitlines() if RECORD_ID.search(line)]
                self.assertTrue(lines, text)
                for word in ("None", "null", "KeyError", "Traceback"):
                    self.assertFalse(any(names(line, word) for line in lines),
                                     "a line of a record names %s:\n%s" % (word, text))

    def test_a_file_with_an_older_record_and_a_record_with_a_plain_explanation_prints_both(self):
        """Scenario: The report of an older file
        The edge: a file in which a record of before the change stands beside a record with a
        plain explanation.

        Fails when: the report of a pass that holds a record with no field `plain` and one with
        a field `plain` exits other than 0, writes on stderr, or leaves out one of the two
        """
        newer = dict(older_record("F5", 1, "finding", CODE_FINDING), plain=THREE_SENTENCES)
        path = self.repo / FINDINGS_FILE
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        data["findings"] = self.older + [newer]
        path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True),
                        encoding="utf-8")
        text = self.printed(1)
        findings = level_2_sections(text).get("Findings", "")
        for record in (TEST_FINDING, CODE_FINDING):
            with self.subTest(check=record["check"]):
                section = check_section(findings, record["check"])
                self.assertIsNotNone(section, text)
                self.section_line(section, record, text)


class AnOlderRecordGetsItsOutcome(AnOlderFileCase):

    def set_call(self, *args):
        return self.findings("set", "--change", CHANGE, "--id", "F1", *args)

    def assertTakenQuietly(self, done):
        """Exit 0 and nothing on stderr: the tool refuses nothing."""
        self.assertEqual((done.returncode, done.stderr), (0, ""), self.where(done))

    def test_set_writes_the_outcome_fixed_on_an_older_finding(self):
        """Scenario: An older record gets its outcome

        Fails when: `set --outcome fixed` on a finding with no field `plain` exits other than 0,
        writes on stderr, or leaves the record with another outcome than `fixed`, as if a record
        with no plain explanation were refused
        """
        self.assertTakenQuietly(self.set_call("--outcome", "fixed"))
        self.assertEqual(self.record("F1").get("outcome"), "fixed", self.record("F1"))

    def test_set_keeps_the_why_the_citation_and_the_place_of_the_older_finding(self):
        """Scenario: An older record gets its outcome

        Fails when: `set --outcome fixed` on an older finding drops or changes its why, its
        citation or its place, or drops another record of the file
        """
        self.assertTakenQuietly(self.set_call("--outcome", "fixed"))
        record = self.record("F1")
        self.assertEqual({key: record.get(key) for key in ("why", "cites")},
                         {"why": TEST_FINDING["why"], "cites": TEST_FINDING["cites"]}, record)
        self.assertPlace(record.get("where"), TEST_FINDING["where"])
        self.assertEqual(sorted(r.get("id") for r in self.records()), ["F1", "F2", "F3", "F4"])

    def test_set_writes_the_route_fix_on_an_older_finding(self):
        """Scenario: An older record gets its outcome
        The edge: the route, the other field that `set` writes.

        Fails when: `set --route fix` on a finding with no field `plain` exits other than 0,
        writes on stderr, or leaves the record with another route than `fix`
        """
        self.assertTakenQuietly(self.set_call("--route", "fix"))
        self.assertEqual(self.record("F1").get("route"), "fix", self.record("F1"))

    def test_set_keeps_an_older_finding_as_debt_with_its_entry(self):
        """Scenario: An older record gets its outcome
        The edge: the outcome `kept`, which also adds a debt entry from the record.

        Fails when: `set --outcome kept --type code` on a finding with no field `plain` exits
        other than 0, prints not one debt id, or leaves the record without the outcome `kept`
        and that debt id
        """
        done = self.set_call("--outcome", "kept", "--type", "code")
        self.assertTakenQuietly(done)
        ids = DEBT_ID.findall(done.stdout)
        self.assertEqual(len(ids), 1, self.where(done))
        record = self.record("F1")
        self.assertEqual((record.get("outcome"), record.get("debt")), ("kept", ids[0]), record)

    def test_the_report_after_the_outcome_no_longer_lists_the_older_finding_as_open(self):
        """Scenario: An older record gets its outcome
        The edge: the report of the file after `set`.

        Fails when: after `set --outcome fixed` on the older finding of pass 1, the report of
        pass 2 exits other than 0 or still lists it under `## Open from earlier passes`
        """
        self.assertTakenQuietly(self.set_call("--outcome", "fixed"))
        text = self.printed(2)
        self.assertNotIn(TEST_FINDING["why"], flat(level_2_sections(text).get(OPEN, "")), text)


# ---------------------------------------------------------------------------
# finding-records: The explained file of a pass (slice S6 of build-verify-reports)
# ---------------------------------------------------------------------------


# The file src/upload.py at the last commit of pass 1: 120 lines, each with a text of its own.
LONG_LINES = ['STEP_%03d = "the upload, step %d"' % (n, n) for n in range(1, 121)]
# The same file after the pass, in the working tree or in a later commit: two new lines on top,
# so each line moves down by two, and each line with another text.
LATER_WORD = "changed after the pass"
LATER_LINES = (["# Two lines that the fix put on top,", "# so each line below moved down by two."]
               + ['STEP_%03d = "%s"' % (n, LATER_WORD) for n in range(1, 121)])
# A file of 40 lines, src/short.py.
SHORT_LINES = ['LIMIT_%02d = "short line %d"' % (n, n) for n in range(1, 41)]
# A doc whose lines 5 and 7 are fences of three backticks around line 6.
USAGE_LINES = ["# Usage", "", "Run the upload like this:", "", "```", "upload notes.txt", "```",
               "", "The upload prints the id of the file."]
# A doc whose lines 3 and 7 are fences of four backticks around a block of three.
FENCES_LINES = ["# Fences", "", "````markdown", "```", "inner line of the example", "```",
                "````"]
# The one line of a file outside the repo, which no explained file may print.
SECRET = "SECRET_TOKEN = 'a line of a file outside the repo, 7f3a9c'"

# A finding at line 12 of src/upload.py, with its plain explanation.
STEP_PLAIN = ("The upload writes the file to the store before it checks the name. A file with "
              "a bad name is kept anyway, and nobody can find it again.")
STEP_FINDING = {"check": "code_review", "cites": "CODING_STANDARDS.md: check the input first",
                "why": "Step 12 of the upload writes the file before the name is checked.",
                "plain": STEP_PLAIN, "where": "src/upload.py:12"}
# A finding whose place is given per test, with its plain explanation.
PLACE_PLAIN = ("The value at this place is read before it is set. The upload then sends an "
               "empty value to the store, and the store refuses it.")
PLACE_FINDING = {"check": "code_review", "cites": "CODING_STANDARDS.md: set before use",
                 "why": "A value is read before it is set.", "plain": PLACE_PLAIN}
# The plain explanation of a lead.
LEAD_PLAIN = ("The name of a file is checked twice, once here and once in the store. When one "
              "of the two checks changes, the other no longer agrees with it.")

FENCE_OPEN = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
NUMBERED = re.compile(r"^\s*(\d+)(?!\d)(.*)$")
UNREADABLE = re.compile(r"\b(?:could|can)\s*not\s+be\s+read\b|\bcan't\s+be\s+read\b", re.I)
LEFT_OUT = re.compile(r"\bleft\s+out\b", re.I)
NO_FINDING_LINE = re.compile(r"\bno\s+finding", re.I)
DOCS_CHECK = re.compile(r"\bdoc(?:s|umentation)?\b", re.I)
SMELL_CHECK = re.compile(r"\bsmells?\b", re.I)
EARLIER = re.compile(r"\bearlier\s+pass", re.I)
LEADS_HEADING = re.compile(r"\bleads?\b", re.I)


def group_heading(pattern):
    """A test of the text of a heading: it names the pattern and no record id, so it heads a
    group of records and not one record."""
    return lambda heading: bool(pattern.search(heading)) and not RECORD_ID.search(heading)


def lines_text(lines):
    return "\n".join(lines) + "\n"


def parts(text):
    """Each line of Markdown text with its part: `out` outside a fenced block, `fence` for an
    opening or a closing fence, `in` inside a block. A block ends at the first line that is only
    a fence of the same character, at least as long as the opening one."""
    fence = None
    for line in text.splitlines():
        if fence is None:
            match = FENCE_OPEN.match(line)
            if match and not (match.group(1)[0] == "`" and "`" in match.group(2)):
                fence = match.group(1)
                yield line, "fence"
            else:
                yield line, "out"
        elif re.match(r"^ {0,3}%s{%d,}\s*$" % (re.escape(fence[0]), len(fence)), line):
            fence = None
            yield line, "fence"
        else:
            yield line, "in"


def blocks_of(text):
    """The fenced blocks of the text: (the opening fence, the lines inside), in order."""
    blocks, current = [], None
    for line, part in parts(text):
        if part == "fence" and current is None:
            current = (FENCE_OPEN.match(line).group(1), [])
        elif part == "fence":
            blocks.append(current)
            current = None
        elif part == "in":
            current[1].append(line)
    if current is not None:
        blocks.append(current)
    return blocks


def outside_lines(text):
    return [line for line, part in parts(text) if part == "out"]


def sections_under(text, matches):
    """For each heading outside a fenced block whose text `matches`, the text under it up to the
    next heading of the same level or higher."""
    lines = list(parts(text))
    found = []
    for index, (line, part) in enumerate(lines):
        heading = HEADING.match(line) if part == "out" else None
        if not (heading and matches(heading.group(2))):
            continue
        level, body = len(heading.group(1)), []
        for later, later_part in lines[index + 1:]:
            other = HEADING.match(later) if later_part == "out" else None
            if other and len(other.group(1)) <= level:
                break
            body.append(later)
        found.append("\n".join(body))
    return found


def shown(block_lines, file_lines):
    """The numbers of the lines of a file that a block shows: a line of the block that starts
    with the number n, as a number of its own, and ends with the text of line n of the file."""
    numbers = set()
    for line in block_lines:
        match = NUMBERED.match(line)
        if not match:
            continue
        number = int(match.group(1))
        if (1 <= number <= len(file_lines)
                and match.group(2).rstrip().endswith(file_lines[number - 1].rstrip())):
            numbers.add(number)
    return numbers


class ExplainTools:
    """The calls of `explain` and the readings of the explained file, for a case of the record
    tool."""

    def explain(self, number=1):
        return self.findings("explain", "--change", CHANGE, "--pass", str(number))

    def explained(self, number=1):
        """`explain` of the pass, which must exit 0 with nothing on stderr; its stdout."""
        done = self.explain(number)
        self.assertEqual((done.returncode, done.stderr), (0, ""), self.where(done))
        self.assertTrue(done.stdout.strip(), "explain printed nothing\n" + self.where(done))
        return done.stdout

    def added(self, kind, record, number=1):
        """`add`, which must exit 0; the one record id that it printed."""
        done = self.add(kind, record, number)
        self.assertDone(done)
        ids = RECORD_ID.findall(done.stdout)
        self.assertEqual(len(ids), 1, self.where(done))
        return ids[0]

    def set_field(self, record_id, *args):
        done = self.findings("set", "--change", CHANGE, "--id", record_id, *args)
        self.assertDone(done)

    def one_section(self, text, matches, what):
        found = sections_under(text, matches)
        self.assertEqual(len(found), 1, "the explained file holds %d headings of %s:\n%s"
                         % (len(found), what, text))
        return found[0]

    def finding_section(self, text, record_id):
        return self.one_section(text, lambda heading: names(heading, record_id),
                                "the record %s" % record_id)

    def code_block(self, section, text):
        blocks = blocks_of(section)
        self.assertEqual(len(blocks), 1, "the section holds %d fenced blocks, not one:\n%s"
                         % (len(blocks), text))
        return blocks[0]

    def report_line(self, number, record_id):
        """The line of the record in the report of the pass, with no list mark."""
        text = self.report(number)
        lines = [line for line in text.splitlines()
                 if re.match(r"^\s*-\s+%s:" % re.escape(record_id), line)]
        self.assertEqual(len(lines), 1, "the report holds %d lines of %s:\n%s"
                         % (len(lines), record_id, text))
        return re.sub(r"^\s*-\s+", "", lines[0]).rstrip()

    def assertUnreadable(self, section, text):
        """One sentence that the lines could not be read, no fenced block, and no secret."""
        self.assertRegex(flat(section), UNREADABLE, "no sentence that the lines could not be "
                                                    "read:\n" + text)
        self.assertEqual(blocks_of(section), [], "the section shows a block of lines:\n" + text)
        self.assertNotIn(SECRET, text)
        self.assertNotIn("7f3a9c", text)


class ExplainCase(ExplainTools, RecordCase):
    """The working branch gains one commit that writes src/upload.py as the 120 lines of
    LONG_LINES, src/short.py as the 40 lines of SHORT_LINES and the docs docs/usage.md and
    docs/fences.md, whose lines hold fences; then pass 1 starts, and `self.first_to` is its `to`
    commit. The file `outside.txt`, which holds the line SECRET, stands in the temporary folder,
    beside the repo."""

    def setUp(self):
        super().setUp()
        self.write("src/upload.py", lines_text(LONG_LINES))
        self.write("src/short.py", lines_text(SHORT_LINES))
        self.write("docs/usage.md", lines_text(USAGE_LINES))
        self.write("docs/fences.md", lines_text(FENCES_LINES))
        self.first_to = self.commit("feat(upload): write the upload in steps")
        self.start_pass()
        self.assertCommit(self.own_pass(1).get("to"), self.first_to, "the to of pass 1")
        self.outside = self.tmp / "outside.txt"
        self.outside.write_text(SECRET + "\n", encoding="utf-8")

    def at_place(self, where, number=1):
        """A finding of PLACE_FINDING at the place; its id."""
        return self.added("finding", dict(PLACE_FINDING, where=where), number)

    def place_section(self, where):
        """The section of a finding at the place, in the explained file of pass 1; the section
        and the whole file."""
        record_id = self.at_place(where)
        text = self.explained()
        return self.finding_section(text, record_id), text


class APassWithTwoFindings(ExplainCase):
    """Pass 1 holds the two findings of the docs check, DOCS_FIRST (F1) and DOCS_SECOND (F2),
    each with its plain explanation, and the docs check is marked as run."""

    def setUp(self):
        super().setUp()
        self.first = self.added("finding", DOCS_FIRST)
        self.second = self.added("finding", DOCS_SECOND)
        self.marked("docs")

    def test_the_explained_file_opens_with_the_three_first_lines_of_the_report(self):
        """Scenario: A pass with two findings

        Fails when: the first three lines of `explain` for the pass are not the lines
        `Verify rules:`, `Base:` and `Pass:` that `report` prints first for the same pass
        """
        text = self.explained()
        first = text.splitlines()[:3]
        self.assertEqual(first, self.report(1).splitlines()[:3], text)
        self.assertEqual(first[:2], ["Verify rules: none", "Base: %s" % BASE], text)
        self.assertTrue(first[2].startswith("Pass: 1, full, "), text)

    def test_each_finding_stands_under_one_heading_with_its_id(self):
        """Scenario: A pass with two findings

        Fails when: the explained file holds no heading, or more than one, that names the id of
        one of the two findings of the pass
        """
        text = self.explained()
        for record_id in (self.first, self.second):
            with self.subTest(record=record_id):
                self.finding_section(text, record_id)

    def test_the_plain_explanation_of_each_finding_stands_under_its_own_heading(self):
        """Scenario: A pass with two findings

        Fails when: the section under the heading of a finding does not hold its plain
        explanation, or holds the plain explanation of the other finding
        """
        text = self.explained()
        for record_id, own, other in ((self.first, DOCS_FIRST, DOCS_SECOND),
                                      (self.second, DOCS_SECOND, DOCS_FIRST)):
            with self.subTest(record=record_id):
                section = flat(self.finding_section(text, record_id))
                self.assertIn(flat(own["plain"]), section, text)
                self.assertNotIn(flat(other["plain"]), section, text)

    def test_the_line_of_the_record_stands_as_the_report_prints_it(self):
        """Scenario: A pass with two findings

        Fails when: no line under the heading of a finding holds the line of its record as
        `report` prints it (its id, why, citation and place), word for word
        """
        text = self.explained()
        for record_id in (self.first, self.second):
            with self.subTest(record=record_id):
                line = self.report_line(1, record_id)
                section = self.finding_section(text, record_id)
                self.assertTrue(any(line in held for held in outside_lines(section)),
                                "no line of the section holds %r:\n%s" % (line, text))

    def test_the_plain_explanation_comes_before_the_line_of_the_record(self):
        """Scenario: A pass with two findings

        Fails when: under the heading of a finding, the line of the record stands before its
        plain explanation, as if the order heading, explanation, record did not hold
        """
        text = self.explained()
        for record_id, record in ((self.first, DOCS_FIRST), (self.second, DOCS_SECOND)):
            with self.subTest(record=record_id):
                section = flat(self.finding_section(text, record_id))
                line = flat(self.report_line(1, record_id))
                self.assertIn(line, section, text)
                self.assertLess(section.index(flat(record["plain"])), section.index(line), text)


class TheCodeLinesOfAPlace(ExplainCase):
    """Pass 1 holds STEP_FINDING, at src/upload.py:12."""

    def setUp(self):
        super().setUp()
        self.step = self.added("finding", STEP_FINDING)

    def step_block(self):
        text = self.explained()
        section = self.finding_section(text, self.step)
        return self.code_block(section, text), section, text

    def test_line_12_shows_with_three_lines_before_and_after_from_the_commit_of_the_pass(self):
        """Scenario: The code lines of a place

        Fails when: after src/upload.py changed in the working tree, the explained file does
        not show lines 9 to 15 of the file as the last commit of the pass holds them, each with
        its number, or shows a line before 9 or after 15
        """
        self.write("src/upload.py", lines_text(LATER_LINES))
        (_, lines), _, text = self.step_block()
        self.assertEqual(shown(lines, LONG_LINES), set(range(9, 16)), text)

    def test_no_line_of_the_working_tree_is_shown(self):
        """Scenario: The code lines of a place

        Fails when: the code lines of the place are read from the working tree, so the text of
        the file as it stands after the pass appears under the finding
        """
        self.write("src/upload.py", lines_text(LATER_LINES))
        _, section, text = self.step_block()
        self.assertNotIn(LATER_WORD, section, text)
        self.assertNotIn("moved down by two", section, text)

    def test_a_later_commit_does_not_change_the_lines_of_the_pass(self):
        """Scenario: The code lines of a place
        The edge: the change after the pass is committed, so HEAD holds the other text.

        Fails when: the code lines are read from HEAD or from the working tree and not from the
        `to` commit of the pass of the record
        """
        self.write("src/upload.py", lines_text(LATER_LINES))
        self.commit("fix(upload): check the name first")
        (_, lines), section, text = self.step_block()
        self.assertEqual(shown(lines, LONG_LINES), set(range(9, 16)), text)
        self.assertNotIn(LATER_WORD, section, text)

    def test_a_place_at_line_2_shows_lines_1_to_5(self):
        """Scenario: The code lines of a place
        The edge: fewer than three lines stand before the place.

        Fails when: a place at line 2 shows a line other than 1 to 5, or fails, as if three
        lines before it always existed
        """
        section, text = self.place_section("src/upload.py:2")
        _, lines = self.code_block(section, text)
        self.assertEqual(shown(lines, LONG_LINES), set(range(1, 6)), text)

    def test_a_place_at_the_last_line_shows_the_three_lines_before_it_and_no_more(self):
        """Scenario: The code lines of a place
        The edge: no line stands after the place.

        Fails when: a place at the last line of a file of 40 lines shows a line other than 37
        to 40
        """
        section, text = self.place_section("src/short.py:40")
        _, lines = self.code_block(section, text)
        self.assertEqual(shown(lines, SHORT_LINES), set(range(37, 41)), text)

    def test_the_plain_explanation_stands_above_the_code_lines(self):
        """Done when: `findings.py explain` prints each finding of a pass with its plain
        explanation above the code lines of its place at the last commit of the pass.
        Scenario: The code lines of a place

        Fails when: under the heading of a finding, the plain explanation is missing before the
        fenced block of the code lines of its place
        """
        _, section, text = self.step_block()
        before = []
        for line, part in parts(section):
            if part == "fence":
                break
            before.append(line)
        self.assertIn(flat(STEP_PLAIN), flat("\n".join(before)), text)


class APlaceOfManyLines(ExplainCase):

    def test_a_place_of_100_lines_in_a_file_of_120_shows_forty_and_says_the_rest_is_left_out(self):
        """Scenario: A place of many lines

        Fails when: a place `src/upload.py:1-100` shows other than forty lines of the file, does
        not show its first line, or does not say that the rest is left out
        """
        section, text = self.place_section("src/upload.py:1-100")
        _, lines = self.code_block(section, text)
        numbers = shown(lines, LONG_LINES)
        self.assertEqual(len(numbers), 40, text)
        self.assertIn(1, numbers, text)
        self.assertRegex(flat(section), LEFT_OUT, text)

    def test_forty_lines_with_the_lines_around_show_whole_with_no_note(self):
        """Scenario: A place of many lines
        The edge inside the rule: lines 4 to 37 with three lines before and after are lines 1 to
        40, forty lines.

        Fails when: the place `src/upload.py:4-37` shows other than lines 1 to 40, or says that a
        rest is left out, as if the limit were below forty
        """
        section, text = self.place_section("src/upload.py:4-37")
        _, lines = self.code_block(section, text)
        self.assertEqual(shown(lines, LONG_LINES), set(range(1, 41)), text)
        self.assertNotRegex(flat(section), LEFT_OUT, text)

    def test_forty_one_lines_with_the_lines_around_show_forty_and_say_the_rest_is_left_out(self):
        """Scenario: A place of many lines
        The edge first out of the rule: lines 4 to 38 with three lines before and after are
        lines 1 to 41.

        Fails when: the place `src/upload.py:4-38` shows forty-one lines, or shows forty and
        does not say that the rest is left out
        """
        section, text = self.place_section("src/upload.py:4-38")
        _, lines = self.code_block(section, text)
        self.assertEqual(len(shown(lines, LONG_LINES)), 40, text)
        self.assertRegex(flat(section), LEFT_OUT, text)


class CodeLinesThatHoldAFence(ExplainCase):

    def test_lines_with_a_fence_of_three_backticks_are_fenced_with_more(self):
        """Scenario: Code lines that hold a fence

        Fails when: the block of the code lines around `docs/usage.md:6`, whose lines 5 and 7
        are fences of three backticks, is fenced with three backticks or fewer, or ends before
        line 9 of the file
        """
        section, text = self.place_section("docs/usage.md:6")
        fence, lines = self.code_block(section, text)
        self.assertEqual(fence[0], "`", text)
        self.assertGreater(len(fence), 3, text)
        self.assertEqual(shown(lines, USAGE_LINES), set(range(3, 10)), text)

    def test_lines_with_a_fence_of_four_backticks_are_fenced_with_five_or_more(self):
        """Scenario: Code lines that hold a fence
        The edge: the longest fence in the lines is four backticks, not three.

        Fails when: the block of the code lines around `docs/fences.md:4`, whose lines 3 and 7
        are fences of four backticks, is fenced with four backticks or fewer, or does not show
        lines 1 to 7
        """
        section, text = self.place_section("docs/fences.md:4")
        fence, lines = self.code_block(section, text)
        self.assertEqual(fence[0], "`", text)
        self.assertGreater(len(fence), 4, text)
        self.assertEqual(shown(lines, FENCES_LINES), set(range(1, 8)), text)


class TheChecksWithNoFindingStandInOneLine(ExplainCase):

    def no_finding_line(self, text):
        lines = [line for line in outside_lines(text) if NO_FINDING_LINE.search(line)]
        self.assertEqual(len(lines), 1, "the explained file holds %d lines on the checks with no "
                                        "finding:\n%s" % (len(lines), text))
        return lines[0]

    def test_the_docs_check_marked_with_no_record_is_named_in_the_line(self):
        """Scenario: The checks with no finding stand in one line

        Fails when: the docs check, marked as run with nothing recorded, is not named in the one
        line of the checks with no finding, while the test check holds a finding
        """
        self.added("finding", TEST_FINDING)
        self.marked("test")
        self.marked("docs")
        text = self.explained()
        self.assertRegex(self.no_finding_line(text), DOCS_CHECK, text)

    def test_the_docs_check_with_a_finding_is_not_named_in_the_line(self):
        """Scenario: The checks with no finding stand in one line
        The edge on the other side: the docs check ran and found something; the smell check ran
        and found nothing.

        Fails when: the line of the checks with no finding names the docs check that holds a
        finding, or leaves out the smell check that holds none
        """
        self.added("finding", DOCS_FIRST)
        self.marked("docs")
        self.marked("smell")
        text = self.explained()
        line = self.no_finding_line(text)
        self.assertRegex(line, SMELL_CHECK, text)
        self.assertNotRegex(line, DOCS_CHECK, text)


class AFindingWithARoute(ExplainCase):
    """Pass 1 holds three findings: DOCS_FIRST with the route `docs`, TEST_FINDING with the
    route `fix`, and DOCS_SECOND with no route; none holds an outcome."""

    def setUp(self):
        super().setUp()
        self.routed = self.added("finding", DOCS_FIRST)
        self.fixed = self.added("finding", TEST_FINDING)
        self.bare = self.added("finding", DOCS_SECOND)
        self.set_field(self.routed, "--route", "docs")
        self.set_field(self.fixed, "--route", "fix")

    def test_a_finding_with_the_route_docs_says_a_docs_writer_corrects_it_in_the_fix_round(self):
        """Scenario: A finding with a route

        Fails when: under the finding with the route `docs` and no outcome, no sentence says that
        a docs writer corrects it in the fix round
        """
        text = self.explained()
        section = flat(self.finding_section(text, self.routed)).lower()
        self.assertIn("docs writer", section, text)
        self.assertIn("fix round", section, text)

    def test_a_finding_with_another_route_or_none_names_no_docs_writer(self):
        """Scenario: A finding with a route
        The edge on the other side: the route `fix`, and no route at all.

        Fails when: the sentence of the route `docs` stands under a finding whose route is `fix`
        or that holds no route
        """
        text = self.explained()
        for record_id in (self.fixed, self.bare):
            with self.subTest(record=record_id):
                section = flat(self.finding_section(text, record_id)).lower()
                self.assertNotIn("docs writer", section, text)


class AnOpenFindingOfAnEarlierPassIsExplained(ExplainCase):
    """Pass 1 holds STEP_FINDING with the outcome `open` and DOCS_FIRST with the outcome
    `fixed`. Then src/upload.py becomes LATER_LINES in a commit, and pass 2 starts."""

    def setUp(self):
        super().setUp()
        self.open = self.added("finding", STEP_FINDING)
        self.done = self.added("finding", DOCS_FIRST)
        self.set_field(self.open, "--outcome", "open")
        self.set_field(self.done, "--outcome", "fixed")
        self.write("src/upload.py", lines_text(LATER_LINES))
        self.second_to = self.commit("fix(upload): check the name first")
        self.start_pass()

    def earlier(self):
        text = self.explained(2)
        return self.one_section(text, group_heading(EARLIER),
                                "the open findings of earlier passes"), text

    def test_the_open_finding_of_pass_1_stands_with_its_plain_explanation(self):
        """Scenario: An open finding of an earlier pass is explained

        Fails when: the explained file of pass 2 does not list the open finding of pass 1, with
        its id and its plain explanation, under the open findings of earlier passes
        """
        section, text = self.earlier()
        self.assertTrue(names(section, self.open), text)
        self.assertIn(flat(STEP_PLAIN), flat(section), text)

    def test_its_code_lines_are_the_lines_of_the_last_commit_of_pass_1(self):
        """Scenario: An open finding of an earlier pass is explained

        Fails when: the code lines of the open finding of pass 1 are not lines 9 to 15 of
        src/upload.py at the `to` commit of pass 1, or hold the text that the commit of pass 2
        gave the file
        """
        section, text = self.earlier()
        _, lines = self.code_block(section, text)
        self.assertEqual(shown(lines, LONG_LINES), set(range(9, 16)), text)
        self.assertNotIn(LATER_WORD, section, text)

    def test_a_fixed_finding_of_pass_1_is_not_listed(self):
        """Scenario: An open finding of an earlier pass is explained
        The edge on the other side: a finding of pass 1 with the outcome `fixed`.

        Fails when: the finding of pass 1 with the outcome `fixed` stands under the open
        findings of earlier passes
        """
        section, text = self.earlier()
        self.assertFalse(names(section, self.done), text)
        self.assertNotIn(flat(DOCS_FIRST["plain"]), flat(section), text)


class ALeadWithAPlainExplanation(ExplainCase):

    def test_the_lead_stands_under_the_leads_with_its_plain_explanation(self):
        """Scenario: A lead with a plain explanation

        Fails when: the lead recorded with a plain explanation does not stand under the heading
        of the leads with its id and that explanation
        """
        lead = self.added("lead", dict(SMELL_LEAD, plain=LEAD_PLAIN))
        text = self.explained()
        section = self.one_section(text, group_heading(LEADS_HEADING), "the leads")
        self.assertTrue(names(section, lead), text)
        self.assertIn(flat(LEAD_PLAIN), flat(section), text)

    def test_the_plain_explanation_of_the_lead_stands_once(self):
        """Scenario: A lead with a plain explanation
        The edge: a lead is no finding, so it stands only under the leads.

        Fails when: the plain explanation of the lead also stands outside the leads, as if the
        lead were explained as a finding too
        """
        self.added("lead", dict(SMELL_LEAD, plain=LEAD_PLAIN))
        self.added("finding", DOCS_FIRST)
        text = self.explained()
        self.assertEqual(flat(text).count(flat(LEAD_PLAIN)), 1, text)


class AnUnknownPass(ExplainCase):

    def test_a_pass_that_the_file_does_not_hold_is_refused_with_exit_2_and_prints_nothing(self):
        """Scenario: An unknown pass

        Fails when: `explain --pass 7` on a file of one pass exits other than 2, prints on
        standard output, writes other than one line `findings:` on stderr, or changes a file
        """
        self.added("finding", DOCS_FIRST)
        before = self.files()
        done = self.explain(7)
        self.assertRefused(done, before)
        self.assertEqual(done.stdout, "", self.where(done))

    def test_the_pass_just_after_the_last_is_refused_and_the_last_is_printed(self):
        """Scenario: An unknown pass
        The edges: pass 2, first out, and pass 1, the last that the file holds.

        Fails when: `explain --pass 2` on a file of one pass is taken, or `explain --pass 1` is
        refused
        """
        self.added("finding", DOCS_FIRST)
        before = self.files()
        done = self.explain(2)
        self.assertRefused(done, before)
        self.assertEqual(done.stdout, "", self.where(done))
        self.explained(1)


class TheExplainedFileOfAnOlderFile(ExplainTools, AnOlderFileCase):
    """The older file of AnOlderFileCase: F1 (TEST_FINDING) and F2 (DOCS_FIRST, fixed) in pass 1,
    F3 a lead, F4 (DOCS_SECOND) in pass 2, none with a field `plain`."""

    def why_beside_the_record(self, text, number, record_id, record):
        """The lines of the section of the record outside its code block, but the line of the
        record: they must hold its why."""
        section = self.finding_section(text, record_id)
        line = self.report_line(number, record_id)
        others = [held for held in outside_lines(section) if line not in held]
        self.assertIn(flat(record["why"]), flat("\n".join(others)),
                      "the why of %s stands only in the line of its record:\n%s"
                      % (record_id, text))

    def test_each_finding_of_pass_1_stands_under_its_heading_with_its_why_and_exit_0(self):
        """Scenario: The explained file of an older file

        Fails when: `explain` on a findings.yaml whose findings hold no plain explanation exits
        other than 0, writes on stderr, or leaves a finding of the pass without a heading of its
        own
        """
        text = self.explained(1)
        for record_id in ("F1", "F2"):
            with self.subTest(record=record_id):
                self.finding_section(text, record_id)

    def test_the_why_stands_in_the_place_of_the_plain_explanation(self):
        """Scenario: The explained file of an older file

        Fails when: under the heading of an older finding, its one-sentence why stands only in
        the line of its record, or not at all, so the place of the plain explanation is empty
        """
        text = self.explained(1)
        for record_id, record in (("F1", TEST_FINDING), ("F2", DOCS_FIRST)):
            with self.subTest(record=record_id):
                self.why_beside_the_record(text, 1, record_id, record)

    def test_the_explained_file_prints_no_none_or_null_for_the_missing_explanation(self):
        """Scenario: The explained file of an older file
        The edge: the field `plain` is missing, not empty.

        Fails when: a line of the explained file outside a code block names `None`, `null`,
        `KeyError` or `Traceback`, as if the missing explanation were printed as a value
        """
        for number in (1, 2):
            with self.subTest(number=number):
                text = self.explained(number)
                for word in ("None", "null", "KeyError", "Traceback"):
                    self.assertFalse(any(names(line, word) for line in outside_lines(text)),
                                     "a line names %s:\n%s" % (word, text))

    def test_pass_2_explains_its_own_finding_and_the_open_one_of_pass_1_by_their_why(self):
        """Scenario: The explained file of an older file
        The edge: the records of two passes, one older finding of pass 1 left open.

        Fails when: the explained file of pass 2 of an older file exits other than 0, leaves out
        the heading of its own finding with its why beside its record, or leaves out the older
        finding of pass 1 with its why under the open findings of earlier passes
        """
        text = self.explained(2)
        self.why_beside_the_record(text, 2, "F4", DOCS_SECOND)
        earlier = self.one_section(text, group_heading(EARLIER),
                                   "the open findings of earlier passes")
        self.assertIn(flat(TEST_FINDING["why"]), flat(earlier), text)


class APlaceThatLeavesTheRepo(ExplainCase):

    def test_a_place_up_from_the_root_prints_one_sentence_and_no_line_of_the_file(self):
        """Scenario: A place that leaves the repo

        Fails when: a finding at `../outside.txt:1`, a file that stands beside the repo, prints
        a line of that file, or prints no sentence that the lines could not be read, or loses its
        plain explanation, or the call exits other than 0
        """
        section, text = self.place_section("../outside.txt:1")
        self.assertIn(flat(PLACE_PLAIN), flat(section), text)
        self.assertUnreadable(section, text)

    def test_a_place_that_goes_into_a_folder_and_then_up_out_of_the_repo_prints_no_line(self):
        """Scenario: A place that leaves the repo
        The edge: the path starts inside the repo and leaves it later.

        Fails when: a finding at `src/../../outside.txt:1` prints a line of the file beside the
        repo, or no sentence that the lines could not be read
        """
        section, text = self.place_section("src/../../outside.txt:1")
        self.assertUnreadable(section, text)

    def test_the_other_findings_of_the_pass_still_show_their_lines(self):
        """Scenario: A place that leaves the repo
        The edge: a place whose lines cannot be read is no error.

        Fails when: beside a finding at `../outside.txt:1`, the finding at `src/upload.py:12`
        of the same pass shows other than lines 9 to 15, or the call exits other than 0
        """
        outside = self.at_place("../outside.txt:1")
        step = self.added("finding", STEP_FINDING)
        text = self.explained()
        self.assertUnreadable(self.finding_section(text, outside), text)
        _, lines = self.code_block(self.finding_section(text, step), text)
        self.assertEqual(shown(lines, LONG_LINES), set(range(9, 16)), text)


class APlaceWithAnAbsolutePath(ExplainCase):

    def test_the_absolute_path_of_a_file_outside_the_repo_prints_one_sentence_and_no_line(self):
        """Scenario: A place with an absolute path

        Fails when: a finding at the absolute path of the file beside the repo prints a line of
        that file, or no sentence that the lines could not be read
        """
        section, text = self.place_section("%s:1" % self.outside)
        self.assertUnreadable(section, text)

    def test_the_absolute_path_of_a_file_of_the_repo_prints_no_line_either(self):
        """Scenario: A place with an absolute path
        The edge: the absolute path names a file that the repo and the commit hold.

        Fails when: a finding at the absolute path of src/upload.py prints a line of the file,
        as if a path under the root of the repo were taken after the root is cut off
        """
        section, text = self.place_section("%s:12" % (self.repo / "src" / "upload.py"))
        self.assertUnreadable(section, text)
        self.assertNotIn(LONG_LINES[11], text)


class AFileThatTheCommitDoesNotHold(ExplainCase):

    def test_a_file_only_in_the_working_tree_prints_one_sentence_and_no_line(self):
        """Scenario: A file that the commit does not hold

        Fails when: a finding at a file that stands only in the working tree, in no commit,
        prints a line of that file, or no sentence that the lines could not be read
        """
        self.write("notes/draft.py", SECRET + "\n")
        section, text = self.place_section("notes/draft.py:1")
        self.assertUnreadable(section, text)

    def test_a_file_committed_after_the_pass_prints_no_line(self):
        """Scenario: A file that the commit does not hold
        The edge: the file stands in a commit, but in one after the last commit of the pass.

        Fails when: a finding of pass 1 at a file that only a later commit holds prints a line
        of that file, as if the lines were read from HEAD
        """
        self.write("notes/draft.py", SECRET + "\n")
        self.commit("docs(upload): add a draft")
        section, text = self.place_section("notes/draft.py:1")
        self.assertUnreadable(section, text)

    def test_a_path_that_names_a_folder_of_the_commit_prints_no_line(self):
        """Scenario: A file that the commit does not hold
        The edge: the path names a folder that the commit holds, not a file.

        Fails when: a finding at `src:1` prints the list of the folder, or any line, in place of
        one sentence that the lines could not be read
        """
        section, text = self.place_section("src:1")
        self.assertRegex(flat(section), UNREADABLE, text)
        self.assertEqual(blocks_of(section), [], text)
        self.assertNotIn("short.py", section, text)


class ALinePastTheEndOfTheFile(ExplainCase):

    def test_line_900_of_a_file_of_40_lines_prints_one_sentence(self):
        """Scenario: A line past the end of the file

        Fails when: a finding at `src/short.py:900` prints code lines, or no sentence that the
        lines could not be read, or the call exits other than 0
        """
        section, text = self.place_section("src/short.py:900")
        self.assertIn(flat(PLACE_PLAIN), flat(section), text)
        self.assertUnreadable(section, text)

    def test_line_41_of_a_file_of_40_lines_prints_one_sentence(self):
        """Scenario: A line past the end of the file
        The edge first out: the line just after the last line of the file.

        Fails when: a finding at `src/short.py:41` prints code lines, such as the last lines of
        the file, in place of one sentence that the lines could not be read
        """
        section, text = self.place_section("src/short.py:41")
        self.assertUnreadable(section, text)

    def test_line_40_of_a_file_of_40_lines_shows_its_lines(self):
        """Scenario: A line past the end of the file
        The edge still inside: the last line of the file.

        Fails when: a finding at `src/short.py:40` prints the sentence that the lines could not
        be read, or shows other than lines 37 to 40
        """
        section, text = self.place_section("src/short.py:40")
        self.assertNotRegex(flat(section), UNREADABLE, text)
        _, lines = self.code_block(section, text)
        self.assertEqual(shown(lines, SHORT_LINES), set(range(37, 41)), text)

    def test_line_0_prints_one_sentence(self):
        """Scenario: A line past the end of the file
        The edge on the low side: line 0, which no file holds.

        Fails when: a finding at `src/short.py:0` prints code lines in place of one sentence
        that the lines could not be read
        """
        section, text = self.place_section("src/short.py:0")
        self.assertUnreadable(section, text)


if __name__ == "__main__":
    unittest.main()
