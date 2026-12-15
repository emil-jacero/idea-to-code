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


if __name__ == "__main__":
    unittest.main()
