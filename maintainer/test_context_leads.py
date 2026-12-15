"""Tests of the lead of the context system (change context-leads), run as subprocesses.

Expected values come from the spec context-leads of the change (and context-output for the form of the issue
text) and from its interface sheet (## Interface sheet in openspec/changes/context-leads/design.md): the record
command, the search, the prints and the outputs.

Each test runs the commands on a scratch run folder `my-run` inside a scratch project folder (`runs/acme`), in a
temporary folder, with HOME set to a scratch home, the GIT_* and CLAUDE_* variables removed, PLANNOTATOR_DATA_DIR
an empty scratch folder, CONTEXT_GH the stub gh of maintainer/fixtures/context/artifacts/gh in its mode `fail`,
and CONTEXT_MODEL the stub model command of maintainer/fixtures/context/propose/model, so no test reaches a model,
GitHub, the network or a file of the owner. The current folder is a scratch folder that is no git checkout.

Slice S1 (A lead from record to issue text): a lead is added with `context-record add lead` and its options
`--text`, `--file`, `--found-by` and `--why-left`; the log is read as the JSON lines the core writes. It is listed
with `context-print leads`, found with `context-search find` on a word of its text, and printed as issue text with
`context-output issue --lead <id>`. A search hit is the line `<id> <run> <type> <score> <summary or first words>`
of the interface sheet. The tests of one command each read the log maintainer/fixtures/context/leads/one-open-lead.jsonl,
which holds the same lead, so that each is red or green for its own command; the test of the whole scenario adds
the lead with the record command and runs the four commands in turn.

Slice S2 (The state of a lead and the order of the list): the record command refuses a lead with no file and a
status with a state that the lead type does not list, with exit 1 and the log unchanged (compared byte for byte).
The leads print is run on fixture logs of maintainer/fixtures/context/leads/ (`<name>.jsonl`), and its table is
compared with `<name>.expected.md` beside it: the header row Run, Phase, File, Status and Lead, then one row per
lead. Rows are compared cell by cell, each cell with its spaces stripped, so the padding of a cell is free and the
separator row is any row of dashes. A lead with no status shows the status `open`.
"""
import json
import os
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
MODEL_STUB = os.path.join(FIXTURES, "propose", "model")
NO_CANDIDATES = os.path.join(FIXTURES, "propose", "no-candidates.json")
GH_STUB = os.path.join(FIXTURES, "artifacts", "gh")
ID = r"r-[a-z2-7]{12}"
UNSET = ("CONTEXT_NOW", "CONTEXT_GH", "CONTEXT_MODEL", "PLANNOTATOR_DATA_DIR", "XDG_CONFIG_HOME")

# The lead of the scenarios, made-up text; the file and the check follow the flow "Verify records leads and
# lists them" of docs/design/context-system.md.
TEXT = "The wombat tally drops the last sighting of each night"
FILE = "skills/build/SKILL.md:40"
FOUND_BY = "code review"
WHY_LEFT = "Outside the scope of this change."
WORD = "tally"
# The same lead as one line of a log, as the core writes it, so that the print, the search and the issue text are
# each tested on their own; its id is FIXTURE_ID.
ONE_OPEN_LEAD = os.path.join(FIXTURES, "leads", "one-open-lead.jsonl")
FIXTURE_ID = "r-6sq3k2ab7wmz"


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

    def add_lead(self):
        return self.command(RECORD, "add", "lead", "--run", self.run_dir, "--text", TEXT, "--file", FILE,
                            "--found-by", FOUND_BY, "--why-left", WHY_LEFT)

    def added_lead(self):
        done = self.add_lead()
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def fixture_lead(self):
        shutil.copy(ONE_OPEN_LEAD, self.log)
        return FIXTURE_ID

    def records(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]


class LeadIsAddedTest(LeadCase):
    """Scenario: A lead is added."""

    def test_a_lead_is_added_exits_0_and_prints_its_id(self):
        """Fails when `context-record add lead` with a text, a file with a line, a found_by and a why_left does
        not exit 0 or does not print the id of the record it wrote."""
        done = self.add_lead()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertRegex(done.stdout.strip(), "^%s$" % ID)
        self.assertEqual([r["id"] for r in self.records()], [done.stdout.strip()])

    def test_a_lead_is_added_as_one_lead_record_with_its_fields(self):
        """Fails when the log does not hold exactly one `lead` record whose body holds the text, the file with
        its line, the found_by and the why_left as given."""
        done = self.add_lead()
        self.assertEqual(done.returncode, 0, done.stderr)
        leads = [r for r in self.records() if r.get("type") == "lead"]
        self.assertEqual(len(leads), 1, self.records())
        body = leads[0]["body"]
        self.assertEqual((body.get("text"), body.get("file"), body.get("found_by"), body.get("why_left")),
                         (TEXT, FILE, FOUND_BY, WHY_LEFT))


class LeadFromRecordToIssueTextTest(LeadCase):
    """Scenario: A lead from record to issue text; it is also the Done when line of slice S1."""

    def leads_print(self):
        return self.command(PRINT, "leads", "--run", self.run_dir)

    def search(self):
        return self.command(SEARCH, "find", "--run", self.run_dir, WORD)

    def issue(self, lead):
        return self.command(OUTPUT, "issue", "--run", self.run_dir, "--lead", lead)

    def assert_search_shows(self, done, lead):
        self.assertEqual(done.returncode, 0, done.stderr)
        hits = [line.split() for line in done.stdout.splitlines() if line.strip()]
        self.assertTrue(hits, "the search printed no hit")
        self.assertEqual(hits[0][:3], [lead, "my-run", "lead"], done.stdout)
        try:
            float(hits[0][3])
        except ValueError:
            self.fail("the fourth word of the hit is no score:\n%s" % done.stdout)

    def assert_issue_text(self, done):
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = done.stdout.splitlines()
        self.assertGreaterEqual(len(lines), 3, done.stdout)
        self.assertTrue(lines[0].strip(), "the first line is no title line:\n%s" % done.stdout)
        self.assertEqual(lines[1], "", done.stdout)
        body = "\n".join(lines[2:])
        self.assertIn(TEXT, body)
        self.assertIn(FILE, body)

    def test_the_leads_print_lists_the_lead(self):
        """Fails when `context-print leads` on a run whose log holds one lead does not exit 0 or does not show
        the lead text."""
        self.fixture_lead()
        done = self.leads_print()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(TEXT, done.stdout)

    def test_the_search_finds_the_lead_by_a_word_of_its_text(self):
        """Fails when `context-search find` on a word of the lead text does not exit 0, or its first hit is not
        the line `<id> <run> lead <score> ...` of the lead."""
        lead = self.fixture_lead()
        self.assert_search_shows(self.search(), lead)

    def test_the_issue_print_gives_a_title_a_blank_line_and_a_body_with_the_text_and_file(self):
        """Fails when `context-output issue` on the id of an open lead does not exit 0, or does not print a title
        line, a blank line and a body that holds the lead text and its file."""
        lead = self.fixture_lead()
        self.assert_issue_text(self.issue(lead))

    def test_a_lead_from_record_to_issue_text(self):
        """Fails when any of the four commands, run in turn on one lead, does not exit 0, or the list, the
        search or the issue text does not show the lead."""
        lead = self.added_lead()
        listed = self.leads_print()
        self.assertEqual(listed.returncode, 0, listed.stderr)
        self.assertIn(TEXT, listed.stdout)
        self.assert_search_shows(self.search(), lead)
        self.assert_issue_text(self.issue(lead))


# Slice S2: the fixture logs and their expected tables.
LEADS = os.path.join(FIXTURES, "leads")
COLUMNS = ["Run", "Phase", "File", "Status", "Lead"]
LEAD_STATES = ("planned", "fixed", "sent", "kept", "dropped")


def table_rows(text):
    """The rows of the Markdown table in a text, each a list of its cells with spaces stripped; the separator
    row (cells of dashes, with or without colons) is left out."""
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if all(cell and set(cell) <= set("-:") for cell in cells):
            continue
        rows.append(cells)
    return rows


class LeadPrintCase(LeadCase):
    """A run whose log is a fixture of maintainer/fixtures/context/leads/, printed with `context-print leads`."""

    def print_fixture(self, name):
        shutil.copy(os.path.join(LEADS, name + ".jsonl"), self.log)
        done = self.command(PRINT, "leads", "--run", self.run_dir)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def expected_rows(self, name):
        with open(os.path.join(LEADS, name + ".expected.md"), encoding="utf-8") as f:
            return table_rows(f.read())

    def assert_table_as_expected(self, name):
        printed = table_rows(self.print_fixture(name))
        self.assertTrue(printed, "the print holds no table")
        self.assertEqual(printed[0], COLUMNS, "the header row is not Run, Phase, File, Status, Lead")
        self.assertEqual(printed, self.expected_rows(name))
        return printed[1:]


class LeadWithNoFileIsRefusedTest(LeadCase):
    """Scenario: A lead with no file is refused."""

    def test_a_lead_with_no_file_exits_1_says_file_is_required_and_leaves_the_log(self):
        """Fails when `context-record add lead` with a text and a found_by but no --file does not exit 1, does
        not say on standard error that `file` is required, or changes a byte of the log."""
        self.fixture_lead()
        with open(self.log, "rb") as f:
            before = f.read()
        done = self.command(RECORD, "add", "lead", "--run", self.run_dir, "--text", TEXT, "--found-by", FOUND_BY)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("file", done.stderr)
        self.assertIn("required", done.stderr)
        with open(self.log, "rb") as f:
            self.assertEqual(f.read(), before, "the log changed")


class StatusWithAStateALeadDoesNotHaveTest(LeadCase):
    """Scenario: A status with a state a lead does not have."""

    def test_the_state_drafted_on_a_lead_exits_1_names_the_states_and_leaves_the_log(self):
        """Fails when `context-record add status` on a lead with the state `drafted` does not exit 1, does not
        name each of the states planned, fixed, sent, kept and dropped on standard error, or changes the log."""
        lead = self.fixture_lead()
        with open(self.log, "rb") as f:
            before = f.read()
        done = self.command(RECORD, "add", "status", "--run", self.run_dir, "--about", lead, "--state", "drafted")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        for state in LEAD_STATES:
            self.assertIn(state, done.stderr, "the error does not name the state %s" % state)
        with open(self.log, "rb") as f:
            self.assertEqual(f.read(), before, "the log changed")


class LeadWithNoStatusTest(LeadPrintCase):
    """Scenario: A lead with no status."""

    def test_a_lead_with_no_status_is_shown_open(self):
        """Fails when the leads print of a log with one lead and no status does not show `open` in the Status
        column of its row."""
        rows = self.assert_table_as_expected("one-open-lead")
        self.assertEqual([row[3] for row in rows], ["open"])


class StatusSetsTheStateTest(LeadPrintCase):
    """Scenario: A status sets the state."""

    def test_a_status_fixed_with_a_commit_shows_fixed_and_the_lead_is_no_longer_open(self):
        """Fails when a lead named by a status `fixed` with a commit in `ref` is not shown as `fixed`, or is
        still listed with the open leads, before the newer lead that no status names."""
        rows = self.assert_table_as_expected("status-fixed")
        self.assertEqual([(row[3], row[4]) for row in rows],
                         [("open", "The night log keeps a stale count"),
                          ("fixed", "The burrow map skips the eastern tunnels")])


class NewestStatusWinsTest(LeadPrintCase):
    """Scenario: The newest status wins."""

    def test_a_status_planned_then_fixed_shows_fixed(self):
        """Fails when a lead with a status `planned` and a later status `fixed` is not shown as `fixed`."""
        rows = self.assert_table_as_expected("newest-status")
        self.assertEqual([row[3] for row in rows], ["fixed"])


class OpenLeadsComeFirstTest(LeadPrintCase):
    """Scenario: Open leads come first; with the rule of the requirement that the others keep the order of their
    records."""

    def test_a_newer_open_lead_is_listed_before_an_older_dropped_lead(self):
        """Fails when the table of an older lead with the status `dropped` and a newer lead with no status does
        not list the newer, open lead first."""
        rows = self.assert_table_as_expected("open-first")
        self.assertEqual([(row[3], row[4]) for row in rows],
                         [("open", "The sighting form drops the moon phase"),
                          ("dropped", "The old tally sheet has no date column")])

    def test_the_leads_that_are_not_open_follow_in_the_order_of_their_lead_records(self):
        """Fails when the open lead is not first, or the two settled leads are not listed in the order of their
        lead records (kept, then sent) but in another order, such as that of their statuses (sent, then kept)."""
        rows = self.assert_table_as_expected("settled-order")
        self.assertEqual([row[3] for row in rows], ["open", "kept", "sent"])


class EachRowShowsItsRunPhaseFileAndStatusTest(LeadPrintCase):
    """Scenario: Each row shows its run, phase, file and status."""

    def test_the_row_holds_the_run_the_phase_the_file_with_its_line_open_and_the_text(self):
        """Fails when the row of a lead found in the phase `verify` with the file `skills/build/SKILL.md:40` does
        not hold, column by column, the run name, `verify`, that file with its line, `open` and the lead text."""
        rows = self.assert_table_as_expected("one-open-lead")
        self.assertEqual(rows, [["my-run", "verify", FILE, "open", TEXT]])


class RunWithNoLeadTest(LeadPrintCase):
    """Scenario: A run with no lead."""

    def test_a_log_with_no_lead_prints_the_header_and_a_line_that_no_lead_is_recorded(self):
        """Fails when the leads print of a log that holds a record but no lead does not exit 0, does not hold the
        header row Run, Phase, File, Status and Lead, or holds no line after the header that says no lead is
        recorded."""
        printed = self.print_fixture("no-lead")
        rows = table_rows(printed)
        self.assertTrue(rows, "the print holds no table header:\n%s" % printed)
        self.assertEqual(rows[0], COLUMNS)
        lines = printed.splitlines()
        header = next(n for n, line in enumerate(lines) if line.strip().startswith("|"))
        after = [line for line in lines[header + 1:] if "no lead" in line.lower()]
        self.assertTrue(after, "no line after the header says that no lead is recorded:\n%s" % printed)


if __name__ == "__main__":
    unittest.main()
