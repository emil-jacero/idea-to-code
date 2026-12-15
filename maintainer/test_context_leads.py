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

Slice S3 (The list over every run, and in a file): the leads print runs on a fixture project, a folder of
maintainer/fixtures/context/leads/ that holds two run folders, `burrow-count` (the earlier run, its records dated
2026-12-01) and `moon-phase` (the later run, dated 2026-12-08), each with its `log.jsonl`. The project is copied to
a scratch project folder, so the run folders of the project are the folders next to the `--run` folder. Its table
is compared with `<project>.expected.md` (with `--all`) or `<project>-<run>.expected.md` (one run) beside it, in the
way of slice S2. The project `two-runs` holds one open lead in each run; the project `later-status` holds an open
lead in the later run and, in the later run too, a status `sent` that names the lead of the earlier run by its bare
id. A call that exits 2 for a missing folder names the missing path on standard error, as the decisions print does
for `--out` and every print does for `--run`.

Slice S4 (Lead cards and the home path check): `context-print leads --cards` prints, in place of the table, one Inbox
question block (`:::question` to `:::`) per open lead, the form of the `idea-to-code:inbox` skill that the batch print
also prints. The first line of a card is its first line with text after `:::question`, as for a batch card, and it
holds the lead text and its file; the four choices are the `- [ ] <label>` lines of the block, in the order of the
interface sheet: fix it later, send as an issue, keep as it is, drop. A card holds no record id. The home path check
runs on a log whose lead text holds a path under the scratch home (HOME of the call), written into the log line by
the test, since the record command would rewrite it; the error names the lead by its id or its file. The resume print
lists each open lead on one line that holds its text and its file.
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


# Slice S3: the fixture projects of two run folders, and their expected tables.
EARLIER, LATER = "burrow-count", "moon-phase"


class LeadProjectCase(LeadCase):
    """A fixture project of maintainer/fixtures/context/leads/ copied to a scratch project folder."""

    def project(self, name):
        """Copy the fixture project and give the path of each of its run folders, by run name."""
        folder = os.path.join(self.tmp, "projects", name)
        shutil.copytree(os.path.join(LEADS, name), folder)
        return {run: os.path.join(folder, run) for run in (EARLIER, LATER)}

    def leads_print(self, run, *args):
        return self.command(PRINT, "leads", "--run", run, *args)

    def expected_rows(self, name):
        with open(os.path.join(LEADS, name + ".expected.md"), encoding="utf-8") as f:
            return table_rows(f.read())

    def assert_table(self, text, name):
        rows = table_rows(text)
        self.assertTrue(rows, "the print holds no table:\n%s" % text)
        self.assertEqual(rows[0], COLUMNS, "the header row is not Run, Phase, File, Status, Lead")
        self.assertEqual(rows, self.expected_rows(name))
        return rows[1:]

    def assert_no_file(self, path):
        self.assertFalse(os.path.exists(path), "a file was written at %s" % path)


class OneRunByDefaultTest(LeadProjectCase):
    """Scenario: One run by default. Guard: the leads print of S1 and S2 reads the log of the `--run` folder
    alone, and this scenario says that stays the default when `--all` is not given."""

    def test_without_all_the_table_lists_only_the_lead_of_the_first_run(self):
        """Fails when the leads print of the first of two runs with one lead each, run without `--all`, does not
        exit 0, or its table holds a row other than the one lead of the first run, such as the lead of the
        other run."""
        runs = self.project("two-runs")
        done = self.leads_print(runs[EARLIER])
        self.assertEqual(done.returncode, 0, done.stderr)
        rows = self.assert_table(done.stdout, "two-runs-" + EARLIER)
        self.assertEqual([row[0] for row in rows], [EARLIER])


class EveryRunOfTheProjectTest(LeadProjectCase):
    """Scenario: Every run of the project."""

    def test_with_all_the_table_lists_the_lead_of_each_run_with_its_run_name(self):
        """Fails when the leads print of the first run with `--all` does not exit 0, or its table does not hold
        the lead of each of the two runs, each row with the name of its own run in the Run column."""
        runs = self.project("two-runs")
        done = self.leads_print(runs[EARLIER], "--all")
        self.assertEqual(done.returncode, 0, done.stderr)
        rows = self.assert_table(done.stdout, "two-runs")
        self.assertEqual([(row[0], row[4]) for row in rows],
                         [(EARLIER, "The wombat tally drops the last sighting of each night"),
                          (LATER, "The moon table rounds the phase to whole days")])

    def test_with_all_from_the_later_run_the_lead_of_the_earlier_run_is_listed_too(self):
        """Fails when `--all` from the later run reads only the runs before it or only its own log, so that the
        lead of the earlier run is missing from the table."""
        runs = self.project("two-runs")
        done = self.leads_print(runs[LATER], "--all")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_table(done.stdout, "two-runs")


class StatusFromALaterRunTest(LeadProjectCase):
    """Scenario: A status from a later run."""

    def test_with_all_a_lead_of_an_earlier_run_named_by_a_later_status_sent_shows_sent(self):
        """Fails when the print with `--all`, run in the later run as Verify runs it, does not show the lead of
        the earlier run as `sent`, the state of the status of the later run that names its bare id, or does not
        list the open lead of the later run before it."""
        runs = self.project("later-status")
        done = self.leads_print(runs[LATER], "--all")
        self.assertEqual(done.returncode, 0, done.stderr)
        rows = self.assert_table(done.stdout, "later-status")
        self.assertEqual([(row[0], row[3]) for row in rows], [(LATER, "open"), (EARLIER, "sent")])

    def test_with_all_from_the_earlier_run_the_later_status_counts_too(self):
        """Fails when the print with `--all`, run in the earlier run, leaves out the status of the later run, so
        that the lead of the earlier run shows `open` in place of `sent`."""
        runs = self.project("later-status")
        done = self.leads_print(runs[EARLIER], "--all")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_table(done.stdout, "later-status")


class ListGoesToAFileTest(LeadProjectCase):
    """Scenario: The list goes to a file; it is also the first half of the Done when line of slice S3 (the list
    of every run of the project written to a file)."""

    def test_all_out_docs_leads_md_writes_the_table_to_the_file_and_nothing_to_standard_output(self):
        """Fails when `--all --out docs/leads.md` (a path relative to the current folder, whose folder `docs`
        exists) does not exit 0, prints anything on standard output, or leaves `docs/leads.md` without the table
        of the leads of every run of the project."""
        runs = self.project("two-runs")
        os.makedirs(os.path.join(self.work, "docs"))
        done = self.leads_print(runs[EARLIER], "--all", "--out", os.path.join("docs", "leads.md"))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "", "standard output is not empty")
        written = os.path.join(self.work, "docs", "leads.md")
        self.assertTrue(os.path.isfile(written), "no file docs/leads.md was written")
        with open(written, encoding="utf-8") as f:
            self.assert_table(f.read(), "two-runs")

    def test_out_with_one_run_writes_the_table_of_that_run(self):
        """Fails when `--out` without `--all` does not exit 0 with nothing on standard output, or the file does not
        hold the table of the one run."""
        runs = self.project("two-runs")
        out = os.path.join(self.tmp, "leads.md")
        done = self.leads_print(runs[EARLIER], "--out", out)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "", "standard output is not empty")
        self.assertTrue(os.path.isfile(out), "no file was written at --out")
        with open(out, encoding="utf-8") as f:
            self.assert_table(f.read(), "two-runs-" + EARLIER)


class FolderThatDoesNotExistTest(LeadProjectCase):
    """Scenario: A folder that does not exist; with the scenario Leads print with no run folder, it is the
    second half of the Done when line of slice S3 (the exit codes 2 for a missing folder)."""

    def assert_refused(self, *args):
        runs = self.project("two-runs")
        missing = os.path.join(self.tmp, "no-such-folder")
        out = os.path.join(missing, "leads.md")
        done = self.leads_print(runs[EARLIER], *args, "--out", out)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn(missing, done.stderr, "the error does not name the missing folder of --out")
        self.assertEqual(done.stdout, "", "standard output is not empty")
        self.assert_no_file(missing)

    def test_out_in_a_folder_that_does_not_exist_exits_2_and_writes_no_file(self):
        """Fails when `--out` with a file in a folder that does not exist does not exit 2, does not name that
        folder on standard error, prints the table, or creates the folder or the file."""
        self.assert_refused()

    def test_all_out_in_a_folder_that_does_not_exist_exits_2_and_writes_no_file(self):
        """Fails when `--all --out` with a file in a folder that does not exist does not exit 2, does not name
        that folder on standard error, prints the table, or creates the folder or the file."""
        self.assert_refused("--all")


class OutIsAFolderTest(LeadProjectCase):
    """Fix round 1 of context-leads, a lead of verify pass 1: `--out` that names a folder is a wrong call. The
    interface sheet gives exit 2 for a wrong call of `--out` (a folder of `--out` that does not exist) and no other
    exit for it, so a path that is a folder and no file gets exit 2 too, with a line that names the path, and no
    file is written."""

    def assert_refused(self, *args):
        runs = self.project("two-runs")
        out = os.path.join(self.tmp, "leads-folder")
        os.makedirs(out)
        done = self.leads_print(runs[EARLIER], *args, "--out", out)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertIn(out, done.stderr, "the error does not name the path of --out")
        self.assertEqual(done.stdout, "", "standard output is not empty")
        self.assertTrue(os.path.isdir(out), "the folder of --out is gone")
        self.assertEqual(os.listdir(out), [], "a file was written in the folder of --out")

    def test_out_that_names_a_folder_exits_2_names_it_and_writes_nothing(self):
        """Fails when `--out` with the path of a folder ends in a Python traceback or any exit but 2, does not name that path on standard error, prints the table, or writes a file in the folder."""
        self.assert_refused()

    def test_all_out_that_names_a_folder_exits_2_names_it_and_writes_nothing(self):
        """Fails when `--all --out` with the path of a folder ends in a Python traceback or any exit but 2, does not name that path on standard error, prints the table, or writes a file in the folder."""
        self.assert_refused("--all")


class LeadsPrintWithNoRunFolderTest(LeadProjectCase):
    """Scenario: Leads print with no run folder."""

    def test_all_out_with_a_run_that_is_no_folder_exits_2_and_writes_no_file(self):
        """Fails when `--all --out <file>` with a `--run` path that does not exist does not exit 2, does not name
        that path on standard error, or writes the file of `--out`."""
        self.project("two-runs")
        run = os.path.join(self.tmp, "projects", "two-runs", "no-such-run")
        out = os.path.join(self.tmp, "leads.md")
        done = self.leads_print(run, "--all", "--out", out)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn(run, done.stderr, "the error does not name the --run path")
        self.assert_no_file(out)

    def test_a_run_that_is_a_file_exits_2(self):
        """Guard: the check of the run folder of S1 stays. Fails when a `--run` that names a file, not a folder,
        does not exit 2."""
        runs = self.project("two-runs")
        done = self.leads_print(os.path.join(runs[EARLIER], "log.jsonl"))
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)


# Slice S4: the lead cards, the home path check and the open leads of the resume print.
LEAD_CHOICES = ["fix it later", "send as an issue", "keep as it is", "drop"]
CARDS_TWO_OPEN = "cards-two-open"
OPEN_ONE = ("The nest box list counts empty boxes twice", "skills/verify/SKILL.md:18")
OPEN_TWO = ("The trail camera log has no time zone", "skills/build/SKILL.md:73")
FIXED = ("The feeding chart skips the dry season", "docs/feeding.md:9")


def question_blocks(text):
    """The Inbox question blocks of a text, each the list of its lines between `:::question` and `:::`."""
    blocks, block = [], None
    for line in text.splitlines():
        if line.strip() == ":::question":
            block = []
        elif line.strip() == ":::" and block is not None:
            blocks.append(block)
            block = None
        elif block is not None:
            block.append(line)
    return blocks


def card_first_line(block):
    return next((line for line in block if line.strip()), "")


def card_choices(block):
    return [line.strip()[len("- [ ]"):].strip() for line in block if line.strip().startswith("- [ ]")]


class LeadCardsCase(LeadCase):
    """A run whose log is a fixture of maintainer/fixtures/context/leads/, printed with `--cards`."""

    def cards(self, name):
        shutil.copy(os.path.join(LEADS, name + ".jsonl"), self.log)
        return self.command(PRINT, "leads", "--run", self.run_dir, "--cards")


class OneCardPerOpenLeadTest(LeadCardsCase):
    """Scenario: One card per open lead; with the scenario A card names the lead and its file, it is the first half
    of the Done when line of slice S4 (one card per open lead)."""

    def test_two_open_leads_and_one_fixed_lead_give_two_cards(self):
        """Fails when `--cards` on a run with two open leads and one lead with the status `fixed` does not exit 0,
        or does not print exactly two question blocks."""
        done = self.cards(CARDS_TWO_OPEN)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(question_blocks(done.stdout)), 2, done.stdout)

    def test_the_two_cards_are_those_of_the_open_leads_and_not_of_the_fixed_lead(self):
        """Fails when the first lines of the two cards do not hold the texts of the two open leads, or the print
        holds the text of the fixed lead."""
        done = self.cards(CARDS_TWO_OPEN)
        self.assertEqual(done.returncode, 0, done.stderr)
        firsts = [card_first_line(block) for block in question_blocks(done.stdout)]
        self.assertEqual(len(firsts), 2, done.stdout)
        for text, _file in (OPEN_ONE, OPEN_TWO):
            self.assertTrue(any(text in first for first in firsts), "no card names the open lead %r:\n%s"
                            % (text, done.stdout))
        self.assertNotIn(FIXED[0], done.stdout)
        self.assertNotIn(FIXED[1], done.stdout)

    def test_the_cards_print_holds_no_table(self):
        """Fails when `--cards` does not exit 0, or prints the table header Run, Phase, File, Status and Lead
        besides the cards, where the cards stand in place of the table."""
        done = self.cards(CARDS_TWO_OPEN)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(question_blocks(done.stdout), "the print holds no card:\n%s" % done.stdout)
        self.assertNotIn(COLUMNS, table_rows(done.stdout), done.stdout)


class CardNamesTheLeadAndItsFileTest(LeadCardsCase):
    """Scenario: A card names the lead and its file."""

    def one_card(self):
        done = self.cards("one-open-lead")
        self.assertEqual(done.returncode, 0, done.stderr)
        blocks = question_blocks(done.stdout)
        self.assertEqual(len(blocks), 1, done.stdout)
        return done.stdout, blocks[0]

    def test_the_first_line_of_the_card_holds_the_lead_text_and_its_file(self):
        """Fails when the first line of the one card (the first line with text after `:::question`) does not hold
        both the lead text and its file with its line."""
        _text, block = self.one_card()
        first = card_first_line(block)
        self.assertIn(TEXT, first)
        self.assertIn(FILE, first)

    def test_the_card_lists_the_four_choices_in_order(self):
        """Fails when the `- [ ]` choice lines of the card are not, in this order, fix it later, send as an issue,
        keep as it is and drop."""
        _text, block = self.one_card()
        self.assertEqual(card_choices(block), LEAD_CHOICES)

    def test_the_card_shows_no_record_id(self):
        """Fails when the card print holds a record id, such as the id of the lead, where its words name it."""
        text, _block = self.one_card()
        self.assertNotRegex(text, ID)


class NoOpenLeadTest(LeadCardsCase):
    """Scenario: No open lead."""

    def test_a_run_whose_only_lead_is_fixed_prints_nothing_and_exits_0(self):
        """Fails when `--cards` on a run whose one lead has the status `fixed` does not exit 0, or prints anything
        on standard output."""
        done = self.cards("newest-status")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")

    def test_a_run_with_no_lead_prints_nothing_and_exits_0(self):
        """Fails when `--cards` on a run that holds no lead does not exit 0, or prints anything on standard output,
        such as the line of the table that says no lead is recorded."""
        done = self.cards("no-lead")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")


# A lead of the home path scenario: its text holds a path under the scratch home, so the log line is written by
# the test, not by the record command (which rewrites a home path) and not as a fixture (which holds no home path).
HOME_LEAD_ID = "r-6sq3khomeld1"
HOME_LEAD_FILE = "skills/verify/SKILL.md:55"


class HomePathInALeadTest(LeadCase):
    """Scenario: A home path in a lead; it is the second half of the Done when line of slice S4 (a print that would
    hold a home path exits 1 and writes nothing)."""

    def write_log(self):
        """A log of a clean open lead, then an open lead whose text holds a path under the scratch home."""
        shutil.copy(ONE_OPEN_LEAD, self.log)
        home_lead = {"v": 1, "id": HOME_LEAD_ID, "at": "2026-12-01T11:00:00Z", "run": "my-run", "phase": "verify",
                     "type": "lead", "type_v": 1, "by": "agent", "source": "tool:context-record", "about": [],
                     "body": {"text": "The tally script reads %s/notes/tally.txt" % self.home,
                              "file": HOME_LEAD_FILE, "found_by": "code review"}}
        with open(self.log, "a", encoding="utf-8") as f:
            f.write(json.dumps(home_lead) + "\n")

    def assert_refused_naming_the_lead(self, done):
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "", "standard output is not empty")
        self.assertTrue(HOME_LEAD_ID in done.stderr or HOME_LEAD_FILE in done.stderr,
                        "the error does not say which lead holds the home path:\n%s" % done.stderr)

    def test_with_out_it_exits_1_names_the_lead_and_creates_no_file(self):
        """Fails when the leads print with `--out` of a log whose lead text holds a home path does not exit 1,
        prints anything on standard output, does not name that lead (its id or its file) on standard error, or
        creates the file of `--out`."""
        self.write_log()
        out = os.path.join(self.tmp, "leads.md")
        done = self.command(PRINT, "leads", "--run", self.run_dir, "--out", out)
        self.assert_refused_naming_the_lead(done)
        self.assertFalse(os.path.exists(out), "the file of --out was created")

    def test_with_out_on_a_file_that_exists_it_exits_1_names_the_lead_and_leaves_the_file(self):
        """Fails when the leads print with `--out` on a file that exists, of a log whose lead text holds a home
        path, does not exit 1, does not name that lead on standard error, or changes a byte of the file."""
        self.write_log()
        out = os.path.join(self.tmp, "leads.md")
        with open(out, "wb") as f:
            f.write(b"# The leads list of an earlier print\n")
        done = self.command(PRINT, "leads", "--run", self.run_dir, "--out", out)
        self.assert_refused_naming_the_lead(done)
        with open(out, "rb") as f:
            self.assertEqual(f.read(), b"# The leads list of an earlier print\n", "the file of --out changed")

    def test_with_cards_it_exits_1_names_the_lead_and_prints_nothing(self):
        """Fails when `--cards` on a log whose open lead text holds a home path does not exit 1, prints a card on
        standard output, or does not name that lead on standard error."""
        self.write_log()
        done = self.command(PRINT, "leads", "--run", self.run_dir, "--cards")
        self.assert_refused_naming_the_lead(done)


class ResumeListsTheOpenLeadsTest(LeadCase):
    """Scenario: The resume print lists the open leads."""

    def test_resume_lists_the_open_lead_with_its_file_and_not_the_fixed_lead(self):
        """Fails when `context-print resume` on a run with one open lead and one lead with the status `fixed` does
        not exit 0, holds no line with both the text and the file of the open lead, or names the text or the file
        of the fixed lead."""
        shutil.copy(os.path.join(LEADS, "status-fixed.jsonl"), self.log)
        done = self.command(PRINT, "resume", "--run", self.run_dir)
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = done.stdout.splitlines()
        self.assertTrue([line for line in lines
                         if "The night log keeps a stale count" in line and "skills/idea/SKILL.md:7" in line],
                        "no line holds the open lead with its file:\n%s" % done.stdout)
        self.assertNotIn("The burrow map skips the eastern tunnels", done.stdout)
        self.assertNotIn("skills/verify/SKILL.md:12", done.stdout)


if __name__ == "__main__":
    unittest.main()
