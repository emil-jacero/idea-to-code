"""Tests of the lead note of the context system, run as subprocesses.

Change context-leads built the lead; change context-reconcile (slice S7, "A lead note names its debt entry and
takes no state") makes it a note in the run's log of a lead that a verify pass put in the debt log. Expected values
come from the delta spec context-leads of context-reconcile (openspec/changes/context-reconcile/specs/
context-leads/spec.md) and from the block ### The lead note of its interface sheet (## Interface sheet in
openspec/changes/context-reconcile/design.md):

    context-record add lead --run <run folder> --phase verify --text <why> --file <path>:<line> --found-by <check> --debt <D<n>>

- The type `lead` keeps `text`, `file` and `found_by` (required) and `why_left` (optional), and gains the optional
  field `debt`, the id of its entry in the debt log.
- A lead takes no status: `context-record add status` on a lead exits 1, as on any type with no states, and the log
  is unchanged.
- `context-print resume` prints `Leads:` and one line for each lead of the run, in log order:
  `- <debt>: <text> (<file>)`, or `- <text> (<file>)` for a lead with no debt id.
- Gone: the print `leads` (`--all`, `--cards`, `--out`) and `context-output issue`; a call of either exits 2 as a
  wrong call.
- Stays: `context-search find` reads a lead as any other type.
- Verify findings F14 and F15 (CODING_STANDARDS.md, Interfaces: a record that names a file and a line also names
  the commit at which it was written) add the optional field `read_at`, the commit at which the line of `file` was
  read, named as the field of the claim with the same meaning; `context-print resume` prints a lead that holds it
  as `- <debt>: <text> (<file> at <read_at>)`.
- Fix round 2 (verify finding F38, the owner's answer q115): a lead whose `file` names a line (`<path>:<line>`)
  with no `read_at` is refused (exit 1, standard error says that a file with a line needs `read_at`, the log is
  unchanged); a lead whose file names no line needs no commit. The scenario "A lead is added" now gives the
  `read_at`, so `add_lead` gives it unless a test passes `read_at=None`. Assumption: a file "names a line" when it
  ends in `:<digits>`; the spec gives the form `<path>:<line>` and no other.
- Fix round 3 (verify finding F61): the requirement now names a range of lines too: a file of the form
  `<path>:<first>-<last>` (`a.py:3-9`) or `<path>#L<line>` (`a.py#L3`) needs `read_at` as `<path>:<line>` does.
  Assumption: the refusal of a range says on standard error what the refusal of one line says (the scenario: "says
  that a file with a line needs `read_at`"), so the tests check for `read_at` and the word `line`.

Each test runs the commands on a scratch run folder `my-run` inside a scratch project folder (`runs/acme`), in a
temporary folder, with HOME set to a scratch home, the GIT_* and CLAUDE_* variables removed, PLANNOTATOR_DATA_DIR
an empty scratch folder, CONTEXT_GH the stub gh of maintainer/fixtures/context/artifacts/gh in its mode `fail`,
and CONTEXT_MODEL the stub model command of maintainer/fixtures/context/propose/model, so no test reaches a model,
GitHub, the network or a file of the owner. The current folder is a scratch folder that is no git checkout.

The fixture logs of maintainer/fixtures/context/leads/ hold made-up text:
- `one-open-lead.jsonl`: one lead with no debt id (FIXTURE_ID), with the `read_at` of the line of its file.
- `two-lead-notes.jsonl`: an idea, then two leads in log order, the first with the `debt` `D12`, the second with
  none; their files name no line, so they need no `read_at` and print as `(<file>)`.
- `no-lead.jsonl`: an idea and no lead.
"""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTEXT = os.path.join(ROOT, "skills", "context")
RECORD = os.path.join(CONTEXT, "context-record.py")
PRINT = os.path.join(CONTEXT, "context-print.py")
SEARCH = os.path.join(CONTEXT, "context-search.py")
OUTPUT = os.path.join(CONTEXT, "context-output.py")
FIXTURES = os.path.join(ROOT, "maintainer", "fixtures", "context")
LEADS = os.path.join(FIXTURES, "leads")
MODEL_STUB = os.path.join(FIXTURES, "propose", "model")
NO_CANDIDATES = os.path.join(FIXTURES, "propose", "no-candidates.json")
GH_STUB = os.path.join(FIXTURES, "artifacts", "gh")
ID = r"r-[a-z2-7]{12}"
UNSET = ("CONTEXT_NOW", "CONTEXT_GH", "CONTEXT_MODEL", "PLANNOTATOR_DATA_DIR", "XDG_CONFIG_HOME")

# The lead of the scenarios, made-up text; the file and the check follow the flow of a verify pass.
TEXT = "The wombat tally drops the last sighting of each night"
FILE = "skills/build/SKILL.md:40"
FOUND_BY = "code review"
WHY_LEFT = "Outside the scope of this change."
DEBT = "D12"
WORD = "tally"
# The commit at which the line of FILE was read (CODING_STANDARDS.md, Interfaces), a made-up short hash.
READ_AT = "3f2a9c1"
# The same lead, with no debt id, as one line of a log, as the core writes it; its id is FIXTURE_ID.
ONE_OPEN_LEAD = os.path.join(LEADS, "one-open-lead.jsonl")
FIXTURE_ID = "r-6sq3k2ab7wmz"
# The states that change context-leads gave a lead; a lead now lists none of them.
OLD_LEAD_STATES = ("planned", "fixed", "sent", "kept", "dropped")
# The two leads of two-lead-notes.jsonl, in log order: (debt or None, text, file).
NOTE_ONE = ("D12", "The nest box list counts empty boxes twice", "skills/verify/SKILL.md")
NOTE_TWO = (None, "The trail camera log has no time zone", "skills/build/SKILL.md")
# A file that names no line, for the scenario "A lead with a file and no line needs no commit".
FILE_NO_LINE = "skills/build/SKILL.md"


class LeadCase(unittest.TestCase):
    """A scratch home, a scratch project with the run folder `my-run`, and a scratch current folder."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = os.path.realpath(tmp.name)
        self.home = os.path.join(self.tmp, "home")
        self.work = os.path.join(self.tmp, "work")
        self.data = os.path.join(self.tmp, "plannotator")
        self.run_dir = os.path.join(self.tmp, "runs", "acme", "my-run")
        for folder in (self.home, self.work, self.data, self.run_dir):
            os.makedirs(folder)
        self.log = os.path.join(self.run_dir, "log.jsonl")

    def env(self):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("GIT_") and not k.startswith("CLAUDE_") and k not in UNSET}
        env["HOME"] = self.home
        env["PLANNOTATOR_DATA_DIR"] = self.data
        env["CONTEXT_MODEL"] = shlex.join([sys.executable, MODEL_STUB, os.path.join(self.tmp, "model-calls.jsonl"),
                                           NO_CANDIDATES])
        env["CONTEXT_GH"] = shlex.join([sys.executable, GH_STUB, os.path.join(self.tmp, "gh-calls.jsonl"), "fail",
                                        "acme/tools#42"])
        return env

    def command(self, script, *args):
        return subprocess.run([sys.executable, script, *args], capture_output=True, text=True, env=self.env(),
                              cwd=self.work, timeout=60)

    def add_lead(self, *extra, read_at=READ_AT):
        commit = ["--read-at", read_at] if read_at else []
        return self.command(RECORD, "add", "lead", "--run", self.run_dir, "--phase", "verify", "--text", TEXT,
                            "--file", FILE, "--found-by", FOUND_BY, "--why-left", WHY_LEFT, *commit, *extra)

    def use_log(self, name):
        shutil.copy(os.path.join(LEADS, name), self.log)

    def fixture_lead(self):
        self.use_log("one-open-lead.jsonl")
        return FIXTURE_ID

    def log_bytes(self):
        with open(self.log, "rb") as f:
            return f.read()

    def records(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def leads_in_log(self):
        return [r for r in self.records() if r.get("type") == "lead"]


class LeadIsAddedTest(LeadCase):
    """Scenario: A lead is added."""

    def test_a_lead_with_a_debt_id_exits_0_and_prints_its_id(self):
        """Scenario: A lead is added
        Fails when: `context-record add lead` with a text, a file with a line, its `read_at`, a found_by and
        `--debt D12` does not exit 0, or does not print the id of the one record it wrote, such as when `--debt` is an unknown
        option."""
        done = self.add_lead("--debt", DEBT)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertRegex(done.stdout.strip(), "^%s$" % ID)
        self.assertEqual([r["id"] for r in self.records()], [done.stdout.strip()])

    def test_a_lead_with_a_debt_id_is_one_lead_record_with_its_fields(self):
        """Scenario: A lead is added
        Fails when: the log does not hold exactly one `lead` record whose body holds the text, the file with its
        line, its `read_at`, the found_by, the why_left and the `debt` `D12` as given."""
        done = self.add_lead("--debt", DEBT)
        self.assertEqual(done.returncode, 0, done.stderr)
        leads = self.leads_in_log()
        self.assertEqual(len(leads), 1, self.records())
        body = leads[0]["body"]
        self.assertEqual((body.get("text"), body.get("file"), body.get("read_at"), body.get("found_by"),
                          body.get("why_left"), body.get("debt")),
                         (TEXT, FILE, READ_AT, FOUND_BY, WHY_LEFT, DEBT))

    def test_a_lead_with_no_debt_id_is_still_added(self):
        """Scenario: A lead is added (guard, delivered early: `debt` is an optional field, so a lead with no debt id
        is added as change context-leads built it)
        Fails when: `context-record add lead` with no `--debt` does not exit 0, or the record it writes holds a
        `debt`, such as when the field is made required."""
        done = self.add_lead()
        self.assertEqual(done.returncode, 0, done.stderr)
        leads = self.leads_in_log()
        self.assertEqual(len(leads), 1, self.records())
        self.assertNotIn("debt", leads[0]["body"])


class LeadNamesTheCommitOfItsLineTest(LeadCase):
    """Verify findings F14 and F15: CODING_STANDARDS.md, Interfaces, says a record that names a file and a line also
    names the commit at which it was written. The lead takes the commit in the optional field `read_at`, as the claim
    does, and the resume print shows it after the file."""

    def test_a_lead_with_the_commit_of_its_line_holds_it(self):
        """Scenario: A lead is added (with the commit at which the line of its file was read)
        Fails when: `context-record add lead` with `--read-at <commit>` beside a file with a line does not exit 0
        (such as exit 2 for an unknown field), or the one `lead` record it writes does not hold that commit as
        `read_at` beside the file with its line."""
        done = self.add_lead("--debt", DEBT)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        leads = self.leads_in_log()
        self.assertEqual(len(leads), 1, self.records())
        self.assertEqual((leads[0]["body"].get("file"), leads[0]["body"].get("read_at")), (FILE, READ_AT))

    def test_resume_prints_the_commit_beside_the_file_of_a_lead(self):
        """Scenario: The resume print lists the lead notes (a lead with the commit of its line)
        Fails when: `context-print resume` on a run whose lead holds `read_at` does not print its line as
        `- D12: <text> (<file> at <commit>)`, so the reader cannot find the same lines again."""
        self.use_log("no-lead.jsonl")
        added = self.add_lead("--debt", DEBT)
        self.assertEqual(added.returncode, 0, added.stdout + added.stderr)
        done = self.command(PRINT, "resume", "--run", self.run_dir)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(leads_section(done.stdout), ["- %s: %s (%s at %s)" % (DEBT, TEXT, FILE, READ_AT)],
                         done.stdout)


class LeadWithALineNeedsItsCommitTest(LeadCase):
    """Fix round 2, verify finding F38 (the owner's answer q115): a lead whose file names a line needs the commit
    at which the line was read, and a lead whose file names no line needs none."""

    def test_a_lead_with_a_line_and_no_commit_exits_1_says_it_needs_read_at_and_leaves_the_log(self):
        """Scenario: A lead with a line and no commit is refused
        Fails when: `context-record add lead` with a text, a file with a line and a found_by but no `--read-at`
        does not exit 1 (such as exit 0 because `read_at` stays optional), does not say on standard error that a
        file with a line needs `read_at`, or changes a byte of the log."""
        self.fixture_lead()
        before = self.log_bytes()
        done = self.command(RECORD, "add", "lead", "--run", self.run_dir, "--phase", "verify", "--text", TEXT,
                            "--file", FILE, "--found-by", FOUND_BY)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("read_at", done.stderr)
        self.assertRegex(done.stderr, r"\bline\b", "standard error does not say that the file names a line:\n%s"
                         % done.stderr)
        self.assertEqual(self.log_bytes(), before, "the log changed")

    def test_a_lead_with_a_line_a_debt_id_and_no_commit_is_refused(self):
        """Scenario: A lead with a line and no commit is refused (with the `debt` of the note, as a verify pass
        adds it)
        Fails when: a lead with a file with a line, `--debt D12` and no `--read-at` is written, such as when the
        debt id stands in for the commit."""
        self.fixture_lead()
        before = self.log_bytes()
        done = self.add_lead("--debt", DEBT, read_at=None)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("read_at", done.stderr)
        self.assertEqual(self.log_bytes(), before, "the log changed")

    def refused_for_its_line(self, file):
        self.fixture_lead()
        before = self.log_bytes()
        done = self.command(RECORD, "add", "lead", "--run", self.run_dir, "--phase", "verify", "--text", TEXT,
                            "--file", file, "--found-by", FOUND_BY)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("read_at", done.stderr)
        self.assertRegex(done.stderr, r"\bline\b", "standard error does not say that the file names a line:\n%s"
                         % done.stderr)
        self.assertEqual(self.log_bytes(), before, "the log changed")

    def test_a_lead_with_a_range_of_lines_and_no_commit_is_refused(self):
        """Scenario: A lead with a range of lines and no commit is refused
        Fails when: `context-record add lead` with the file `a.py:3-9`, a text and a found_by but no `--read-at`
        does not exit 1 (such as exit 0 because only a file that ends in `:<digits>` counts as one with a line),
        does not say on standard error that a file with a line needs `read_at`, or changes a byte of the log."""
        # Fix round 3, verify finding F61.
        self.refused_for_its_line("a.py:3-9")

    def test_a_lead_with_an_anchor_line_and_no_commit_is_refused(self):
        """Scenario: A lead with a range of lines and no commit is refused (the form `<path>#L<line>` of the
        requirement, `a.py#L3`)
        Fails when: `context-record add lead` with the file `a.py#L3`, a text and a found_by but no `--read-at`
        does not exit 1, does not say on standard error that a file with a line needs `read_at`, or changes a byte
        of the log, such as when only the colon form counts as a file with a line."""
        # Fix round 3, verify finding F61.
        self.refused_for_its_line("a.py#L3")

    def test_a_lead_with_a_file_and_no_line_needs_no_commit(self):
        """Scenario: A lead with a file and no line needs no commit (guard: `read_at` is optional before this
        round, so the other side of the new rule already holds)
        Fails when: `context-record add lead` with a text, a file that names no line and a found_by but no
        `--read-at` does not exit 0, or the log does not then hold exactly one `lead` record with that file and
        no `read_at`, such as when every lead is made to need a commit."""
        done = self.command(RECORD, "add", "lead", "--run", self.run_dir, "--phase", "verify", "--text", TEXT,
                            "--file", FILE_NO_LINE, "--found-by", FOUND_BY)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        leads = self.leads_in_log()
        self.assertEqual(len(leads), 1, self.records())
        self.assertEqual(leads[0]["body"].get("file"), FILE_NO_LINE)
        self.assertNotIn("read_at", leads[0]["body"])


class LeadWithNoFileIsRefusedTest(LeadCase):
    """Scenario: A lead with no file is refused."""

    def assert_refused_for_file(self, *extra):
        self.fixture_lead()
        before = self.log_bytes()
        done = self.command(RECORD, "add", "lead", "--run", self.run_dir, "--phase", "verify", "--text", TEXT,
                            "--found-by", FOUND_BY, *extra)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("file", done.stderr)
        self.assertIn("required", done.stderr)
        self.assertEqual(self.log_bytes(), before, "the log changed")

    def test_a_lead_with_a_debt_id_and_no_file_exits_1_says_file_is_required_and_leaves_the_log(self):
        """Scenario: A lead with no file is refused
        Fails when: `context-record add lead` with a text, a found_by and `--debt D12` but no `--file` does not exit
        1 (such as exit 2 for `--debt` as an unknown option), does not say on standard error that `file` is
        required, or changes a byte of the log."""
        self.assert_refused_for_file("--debt", DEBT)

    def test_a_lead_with_no_file_and_no_debt_id_exits_1_and_leaves_the_log(self):
        """Scenario: A lead with no file is refused (guard, delivered early by change context-leads)
        Fails when: `context-record add lead` with a text and a found_by but no `--file` does not exit 1, does not
        say that `file` is required, or changes a byte of the log."""
        self.assert_refused_for_file()


class StatusOnALeadIsRefusedTest(LeadCase):
    """Scenario: A status on a lead is refused. The requirement says a lead SHALL take no status and the record
    command MUST refuse a `status` that names a lead: a rule, tested at each state that a lead had and at a state it
    never had, and on the other side at a type that lists states."""

    def add_status(self, about, state):
        return self.command(RECORD, "add", "status", "--run", self.run_dir, "--about", about, "--state", state)

    def assert_refused(self, state):
        lead = self.fixture_lead()
        before = self.log_bytes()
        done = self.add_status(lead, state)
        self.assertEqual(done.returncode, 1, "state %s: %s" % (state, done.stdout + done.stderr))
        self.assertIn("lead", done.stderr)
        self.assertRegex(done.stderr, r"lists (none|no state)",
                         "standard error does not say that a lead lists no state:\n%s" % done.stderr)
        self.assertEqual(self.log_bytes(), before, "the log changed")

    def test_the_state_fixed_on_a_lead_exits_1_says_a_lead_lists_no_state_and_leaves_the_log(self):
        """Scenario: A status on a lead is refused
        Fails when: `context-record add status` on a lead with the state `fixed` does not exit 1 (such as exit 0
        because the lead type still lists `fixed`), does not say on standard error that a lead lists no state, or
        changes a byte of the log."""
        self.assert_refused("fixed")

    def test_the_state_drafted_on_a_lead_is_refused_and_leaves_the_log(self):
        """Scenario: A status with a state a lead does not have
        Fails when: `context-record add status` on a lead with the state `drafted` does not exit 1, does not say
        on standard error that a lead lists no state, or changes a byte of the log."""
        self.assert_refused("drafted")

    def test_each_state_a_lead_had_is_refused(self):
        """Scenario: A status on a lead is refused (the rule at each edge: every state the lead type listed)
        Fails when: a status with any of planned, fixed, sent, kept or dropped on a lead is written, or is
        refused without saying that a lead lists no state."""
        for state in OLD_LEAD_STATES:
            with self.subTest(state=state):
                self.assert_refused(state)

    def test_the_state_fixed_on_a_type_that_lists_states_is_still_written(self):
        """Scenario: A status on a lead is refused (guard, the other side of the rule: a status on a type that lists
        the state stays accepted)
        Fails when: a status `dropped` on a `critical`, whose type lists `dropped`, does not exit 0 or writes no
        status, such as when every status is refused in place of the status on a lead."""
        added = self.command(RECORD, "add", "critical", "--run", self.run_dir, "--behaviour",
                             "The tally keeps each sighting", "--criterion", "lost-data", "--why",
                             "A lost sighting is lost data.")
        self.assertEqual(added.returncode, 0, added.stderr)
        critical = added.stdout.strip()
        done = self.add_status(critical, "dropped")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        statuses = [r for r in self.records() if r.get("type") == "status"]
        self.assertEqual([(s.get("about"), s["body"].get("state")) for s in statuses], [([critical], "dropped")])


def leads_section(text):
    """The lines after the line `Leads:` of a resume print, up to the next line that does not start with `- `."""
    lines = text.splitlines()
    if "Leads:" not in lines:
        return None
    section = []
    for line in lines[lines.index("Leads:") + 1:]:
        if not line.startswith("- "):
            break
        section.append(line)
    return section


class ResumeListsTheLeadNotesTest(LeadCase):
    """Scenario: The resume print lists the lead notes."""

    def resume(self):
        self.use_log("two-lead-notes.jsonl")
        done = self.command(PRINT, "resume", "--run", self.run_dir)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_resume_lists_both_leads_under_leads_with_the_debt_id_of_the_first(self):
        """Scenario: The resume print lists the lead notes
        Fails when: `context-print resume` on a run with two leads, the first with the `debt` `D12`, prints no line
        `Leads:`, or the lines under it are not, in log order, `- D12: <text> (<file>)` and `- <text> (<file>)`."""
        printed = self.resume()
        self.assertEqual(leads_section(printed),
                         ["- D12: %s (%s)" % (NOTE_ONE[1], NOTE_ONE[2]),
                          "- %s (%s)" % (NOTE_TWO[1], NOTE_TWO[2])],
                         printed)

    def test_resume_prints_no_open_leads_line(self):
        """Scenario: The resume print lists the lead notes (the `Leads:` line replaces `Open leads:`)
        Fails when: the resume print of a run with two leads still prints the line `Open leads:`, so a lead reads
        as open where the debt log holds its state."""
        printed = self.resume()
        self.assertNotIn("Open leads:", printed.splitlines(), printed)
        self.assertIsNotNone(leads_section(printed), printed)


class ResumeWithNoLeadTest(LeadCase):
    """Scenario: A resume with no lead."""

    def test_a_run_with_no_lead_prints_no_leads_line(self):
        """Scenario: A resume with no lead (guard, delivered early: change context-leads printed no lead line for a
        run with no lead)
        Fails when: `context-print resume` on a run that holds an idea and no lead does not exit 0, or prints a
        line `Leads:` (or `Open leads:`) with nothing under it."""
        self.use_log("no-lead.jsonl")
        done = self.command(PRINT, "resume", "--run", self.run_dir)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Count the wombats with a camera trap", done.stdout, "the resume print shows no idea")
        lines = done.stdout.splitlines()
        self.assertNotIn("Leads:", lines, done.stdout)
        self.assertNotIn("Open leads:", lines, done.stdout)


class LeadsPrintAndIssueAreGoneTest(LeadCase):
    """Done when (slice S7): `context-print leads` and `context-output issue` exit 2 as a wrong call. A wrong call
    of a command prints its usage on standard error and nothing on standard output; the run folder holds a lead,
    so the old print and the old issue text would exit 0."""

    def assert_wrong_call(self, done):
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "", "standard output is not empty")
        self.assertNotIn("Traceback", done.stderr)

    def test_the_leads_print_exits_2(self):
        """Scenario: Done when
        Fails when: `context-print leads --run <run>` on a run that holds a lead does not exit 2, or prints the
        leads on standard output."""
        self.fixture_lead()
        self.assert_wrong_call(self.command(PRINT, "leads", "--run", self.run_dir))

    def test_each_option_of_the_leads_print_exits_2_and_writes_no_file(self):
        """Scenario: Done when
        Fails when: `context-print leads` with `--all`, `--cards` or `--out <file>` does not exit 2, prints
        anything on standard output, or writes the file of `--out`."""
        self.fixture_lead()
        out = os.path.join(self.work, "leads.md")
        for options in (["--all"], ["--cards"], ["--out", out], ["--all", "--out", out]):
            with self.subTest(options=options):
                self.assert_wrong_call(self.command(PRINT, "leads", "--run", self.run_dir, *options))
                self.assertFalse(os.path.exists(out), "the file of --out was written")

    def test_the_issue_output_exits_2(self):
        """Scenario: Done when
        Fails when: `context-output issue --run <run> --lead <id>` on a lead of the run does not exit 2, prints an
        issue text on standard output, or calls the stub gh."""
        lead = self.fixture_lead()
        before = self.log_bytes()
        self.assert_wrong_call(self.command(OUTPUT, "issue", "--run", self.run_dir, "--lead", lead))
        self.assertEqual(self.log_bytes(), before, "the log changed")
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "gh-calls.jsonl")), "the stub gh was called")


class LeadIsFoundBySearchTest(LeadCase):
    """The search still finds a lead (the interface sheet: `context-search find` reads a lead as any other type;
    the migration of the removed requirement "A lead can be followed through every command")."""

    def test_the_search_finds_the_lead_by_a_word_of_its_text(self):
        """Fails when `context-search find` on a word of the lead text does not exit 0, or its first hit is not
        the line `<id> <run> lead <score> ...` of the lead."""
        lead = self.fixture_lead()
        done = self.command(SEARCH, "find", "--run", self.run_dir, WORD)
        self.assertEqual(done.returncode, 0, done.stderr)
        hits = [line.split() for line in done.stdout.splitlines() if line.strip()]
        self.assertTrue(hits, "the search printed no hit")
        self.assertEqual(hits[0][:3], [lead, "my-run", "lead"], done.stdout)
        try:
            float(hits[0][3])
        except ValueError:
            self.fail("the fourth word of the hit is no score:\n%s" % done.stdout)


if __name__ == "__main__":
    unittest.main()
