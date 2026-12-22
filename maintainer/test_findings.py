"""Tests of the verify record tool, slice S1 of verify-passes-and-findings.

Seam: the command line of `skills/slice-build/findings.py`, run as a command on the change folder
`openspec/changes/upload/` of a temporary git repo, with the home folder (the environment variable
`HOME`) set to a temporary folder, so the debt entry of a lead lands in the debt log of that home
(design.md, seam map, rows The verify record tool and The debt tool). Git and the file system are
real. The temporary repo is RepoCase of maintainer/test_debt.py: one commit on `main`, then the
working branch `upload` with one commit, and one more commit on `main` after the branch left it, so
the merge base differs from the tip of `main`. The Done when test of S1 also runs
`skills/slice-build/runner.py` (row The runner) on the test command of the temporary `i2c.yaml`,
a test that exits 1.

Expected values come from the finding-records and debt-log specs of the change and from the
interface sheet of design.md, The verify record tool:

- `pass --change <name> --base <branch> --rules <openspec/verify.md|none>` starts the next pass
  and prints `pass <n> <full|scoped> <from>..<to>`. Pass 1 is full from `git merge-base <branch>
  HEAD`, and `to` is `HEAD`.
- `add --change <name> --pass <n> --check <check> --kind <finding|lead|outside|answered> --why
  <one sentence> [--where <path>:<line>[-<line>]] [--cites <text>] [--type <type>]` writes one
  record and prints its id, `F<n>`. A lead also adds a debt entry with the `to` commit of the
  pass, and the call prints the id of that entry after the id of the record.
- `report --change <name> --pass <n>` prints `Verify rules: <rules>`, `Base: <branch>` and `Pass:
  <n>, <full|scoped>, <from>..<to>` first; then `## Findings`, one section per check, each record
  with its why and its place; then `## Open from earlier passes`, each finding of an earlier pass
  that is still open; then `## Leads`, each record with its debt entry.
- `findings.yaml` in the change folder holds `passes` (each with `number`, `kind`, `base`,
  `rules`, `from`, `to` and `at`) and `findings` (each with `id`, `pass`, `check`, `kind`, `cites`,
  `why`, `where`, `type` and `debt`).

The contract that these tests read beyond the interface sheet (the code writer follows it):

- A commit in the output, in `findings.yaml` and in `debt.yaml` is its full hash or a short hash of
  at least seven characters. A pass number in a file is the number or its text.
- A place in a file is kept as RepoCase of maintainer/test_debt.py says. In the report a place
  stands as the text `<path>:<line>` that `--where` gave, in a code span or not.
- In the report, the section of a check under `## Findings` is a heading of level 3 or lower that
  names the check, in any case, and it runs to the next heading. `## Findings`,
  `## Open from earlier passes` and `## Leads` are headings of level 2, in that order. The three
  first lines may put a value in a code span.
- The record tool writes in the repo only into the change folder (`findings.yaml`, and a lock of
  its own if it keeps one there), and no file of the debt log there.
- The output of `add` holds each id as a word of its own: `F<n>`, then `D<n>` for a lead.

The class AChangeNameThatIsAPath tests finding F7 of the first verify pass (CWE-22, path
traversal): each command of the record tool that takes `--change` (`pass`, `add`, `done`, `set`,
`report` and `docs`) refuses a value that is no plain name of a change, as `check_list_options` of
`skills/slice-build/runner.py` refuses one: a value with a path part more than its name, `.`, `..`,
and the empty value, which names the folder `openspec/changes/` itself. The refusal is a refusal
of the interface sheet: exit 2, one line on stderr that starts with `findings:`, nothing on stdout,
and no file written or changed anywhere, also when the folder that the path names exists and holds
the records of a pass. A plain name still works for each command.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import json
import re
import unittest
from datetime import datetime, timezone
from pathlib import Path

import yaml

from maintainer.test_debt import DEBT_ID, SLICE_BUILD_DIR, RepoCase, entries_in

FINDINGS = SLICE_BUILD_DIR / "findings.py"
RUNNER = SLICE_BUILD_DIR / "runner.py"

CHANGE = "upload"
BASE = "main"
FINDINGS_FILE = Path("openspec") / "changes" / CHANGE / "findings.yaml"

RECORD_ID = re.compile(r"\bF\d+\b")
ID = re.compile(r"\b[FD]\d+\b")
PASS_LINE = re.compile(r"^pass (\d+) (full|scoped) ([0-9a-f]{7,40})\.\.([0-9a-f]{7,40})$")

# A finding of the test command, as the mechanical sub-agent records it.
TEST_FINDING = {"check": "test", "cites": "Scenario: A file is uploaded",
                "why": "The test of the upload exits 1, so a file is not uploaded.",
                "plain": "The test that sends a file to the store ends with an error. So the "
                         "change cannot show that a file reaches the store at all.",
                "where": "tests/test_upload.py:4"}
# Two findings of the docs check and a lead of the smell check.
DOCS_FIRST = {"check": "docs", "cites": "Requirement: The guide names each flag",
              "why": "The guide names a dry run that the upload does not take.",
              "plain": "The guide tells the reader to try a dry run first. The command has no "
                       "such option, so a reader who follows the guide gets an error.",
              "where": "docs/guide.md:4"}
DOCS_SECOND = {"check": "docs", "cites": "Requirement: The README names the command",
               "why": "The README names no upload command at all.",
               "plain": "A new reader opens the README first and learns nothing of the command "
                        "there. They have to read the code to find out how to upload a file.",
               "where": "README.md:1"}
SMELL_LEAD = {"check": "smell", "type": "code",
              "why": "The name is checked here and again in the store, so the two drift apart.",
              "where": "src/upload.py:2"}

# An archived change, a folder under `openspec/changes/` that a path reaches but no plain name.
ARCHIVED = "archive/2026-12-01-upload"
# A design whose `## Docs` section retires and removes nothing, so `docs` runs with no hit.
DOCS_DESIGN = "# Design\n\n## Docs\n\n### Retired\n\n- none\n\n### Removed\n\n- none\n"


def flat(text):
    return re.sub(r"\s+", " ", text)


def level_2_sections(text):
    """The sections of the report under each `## ` heading: heading text -> body."""
    found, heading, body = {}, None, []
    for line in text.splitlines():
        match = re.match(r"^##\s+(.*?)\s*#*\s*$", line)
        if match and not line.startswith("###"):
            if heading is not None:
                found[heading] = "\n".join(body)
            heading, body = match.group(1).strip(), []
        elif heading is not None:
            body.append(line)
    if heading is not None:
        found[heading] = "\n".join(body)
    return found


def check_section(body, check):
    """The text of the section of `check` in the body of `## Findings`: from a heading of level 3
    or lower that names the check to the next heading, or None."""
    lines, out, inside = body.splitlines(), [], False
    for line in lines:
        heading = re.match(r"^#{3,}\s+(.*)$", line)
        if heading:
            if inside:
                break
            inside = bool(re.search(r"(?<![\w-])`?%s`?(?![\w-])" % re.escape(check),
                                    heading.group(1), re.I))
            continue
        if inside:
            out.append(line)
    return "\n".join(out) if inside or out else None


def holds_place(text, place):
    return re.search(re.escape(place) + r"(?![\d-])", text) is not None


class FindingsCase(RepoCase):
    """RepoCase with the working branch `upload`: `self.merge_base` is the commit where it left
    `main`, `self.tip` the HEAD of `upload`, and `self.base_tip` the tip of `main`, one commit past
    the merge base."""

    def setUp(self):
        super().setUp()
        self.merge_base = self.head()
        self.git("checkout", "-q", "-b", CHANGE)
        self.write("src/upload.py", self.read("src/upload.py") + "\n\ndef size(data):\n"
                   "    return len(data)\n")
        self.tip = self.commit("feat(upload): add the size of a file")
        self.git("checkout", "-q", BASE)
        self.write("README.md", self.read("README.md") + "A line of main after the branch.\n")
        self.base_tip = self.commit("docs: add a line on main")
        self.git("checkout", "-q", CHANGE)

    def read(self, rel):
        return (self.repo / rel).read_text(encoding="utf-8")

    def findings(self, *args):
        return self.tool(FINDINGS, *args)

    def start_pass(self, rules="none"):
        done = self.findings("pass", "--change", CHANGE, "--base", BASE, "--rules", rules)
        self.assertDone(done)
        return done

    def add(self, kind, record, number=1):
        args = ["add", "--change", CHANGE, "--pass", str(number), "--kind", kind]
        for key, value in record.items():
            args += ["--" + key, value]
        return self.findings(*args)

    def add_done(self, kind, record, number=1):
        """`add` that must exit 0; returns the ids that it printed."""
        done = self.add(kind, record, number)
        self.assertDone(done)
        return ID.findall(done.stdout)

    def report(self, number=1):
        done = self.findings("report", "--change", CHANGE, "--pass", str(number))
        self.assertDone(done)
        return done.stdout

    def data(self):
        path = self.repo / FINDINGS_FILE
        self.assertTrue(path.is_file(), "the change folder holds no findings.yaml")
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        self.assertIsInstance(data, dict, "findings.yaml holds no mapping: %r" % (data,))
        return data

    def passes(self):
        passes = self.data().get("passes")
        self.assertIsInstance(passes, list, "findings.yaml holds no list `passes`")
        return passes

    def records(self):
        records = self.data().get("findings")
        self.assertIsInstance(records, list, "findings.yaml holds no list `findings`")
        return records

    def record(self, record_id):
        found = [r for r in self.records() if isinstance(r, dict) and r.get("id") == record_id]
        self.assertEqual(len(found), 1, "findings.yaml holds %d records of the id %s: %r"
                         % (len(found), record_id, self.records()))
        return found[0]

    def where(self, done):
        path = self.repo / FINDINGS_FILE
        return "%s\nfindings.yaml:\n%s" % (
            super().where(done), path.read_text(encoding="utf-8") if path.is_file() else "<none>")

    def pass_line(self, done):
        lines = [line.strip() for line in done.stdout.splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, self.where(done))
        match = PASS_LINE.match(lines[0])
        self.assertIsNotNone(match, "`pass` printed %r, not `pass <n> <full|scoped> "
                                    "<from>..<to>`" % lines[0])
        return match

    def assertSameNumber(self, value, number, what):
        self.assertEqual(str(value), str(number), "%s is %r, not %s" % (what, value, number))


# ---------------------------------------------------------------------------
# finding-records: Each pass is a record
# ---------------------------------------------------------------------------


class APassIsRecorded(FindingsCase):

    def test_the_first_pass_prints_pass_1_full_up_to_head(self):
        # Scenario: A pass is recorded
        # Fails when: the first `pass` prints no one line `pass 1 full <from>..<to>`, or a line whose last commit is not HEAD
        match = self.pass_line(self.start_pass())
        self.assertEqual(match.group(1, 2), ("1", "full"))
        self.assertCommit(match.group(4), self.tip, "the last commit of the pass")

    def test_the_first_pass_starts_at_the_merge_base_not_at_the_tip_of_the_base(self):
        # Scenario: A pass is recorded
        # Fails when: the first pass starts at the tip of the base branch, or at any commit other than the one where the working branch left it
        match = self.pass_line(self.start_pass())
        self.assertCommit(match.group(3), self.merge_base, "the first commit of the pass")

    def test_findings_yaml_holds_the_pass_with_its_number_kind_base_rules_commits_and_time(self):
        # Scenario: A pass is recorded
        # Fails when: after `pass`, `findings.yaml` of the change holds no pass, or a pass that lacks its number, kind, base, rules, first and last commit or time, or holds another value for one of them
        start = datetime.now(timezone.utc)
        self.start_pass()
        end = datetime.now(timezone.utc)
        passes = self.passes()
        self.assertEqual(len(passes), 1, passes)
        first = passes[0]
        self.assertSameNumber(first.get("number"), 1, "the number of the pass")
        self.assertEqual({key: first.get(key) for key in ("kind", "base", "rules")},
                         {"kind": "full", "base": BASE, "rules": "none"}, first)
        self.assertCommit(first.get("from"), self.merge_base, "`from` of the pass")
        self.assertCommit(first.get("to"), self.tip, "`to` of the pass")
        self.assertTimeOfCall(first.get("at"), start, end, "`at` of the pass")

    def test_a_second_pass_adds_one_more_pass_and_keeps_the_first(self):
        # Scenario: A pass is recorded
        # Fails when: a second `pass` replaces or changes the first pass in `findings.yaml`, gives the new pass the number 1 again, or prints no line of its own up to the new HEAD
        self.start_pass()
        first = self.passes()[0]
        self.write("src/upload.py", self.read("src/upload.py") + "# a fix\n")
        fix = self.commit("fix(upload): mend the size")
        match = self.pass_line(self.start_pass())
        self.assertEqual(match.group(1), "2", match.group(0))
        self.assertCommit(match.group(4), fix, "the last commit of the second pass")
        # A full pass starts at the merge base, a scoped one at the last commit of the pass before.
        start = self.merge_base if match.group(2) == "full" else self.tip
        self.assertCommit(match.group(3), start, "the first commit of a %s pass" % match.group(2))
        passes = self.passes()
        self.assertEqual(len(passes), 2, passes)
        self.assertEqual(passes[0], first, "the second pass changed the first")
        self.assertSameNumber(passes[1].get("number"), 2, "the number of the second pass")
        self.assertCommit(passes[1].get("to"), fix, "`to` of the second pass")


# ---------------------------------------------------------------------------
# finding-records: Each finding is a record that says why, where and at which commit
# ---------------------------------------------------------------------------


class AFindingOfTheChange(FindingsCase):

    def setUp(self):
        super().setUp()
        self.start_pass()

    def test_add_prints_the_id_of_the_record(self):
        # Scenario: A finding of the change
        # Fails when: `add` of a finding with a check, a citation, a why and a place exits non-zero, or prints not one id of the form `F<n>`
        done = self.add("finding", TEST_FINDING)
        self.assertDone(done)
        self.assertEqual(len(ID.findall(done.stdout)), 1, self.where(done))
        self.assertEqual(len(RECORD_ID.findall(done.stdout)), 1, self.where(done))

    def test_the_record_holds_its_id_its_pass_and_the_fields_given(self):
        # Scenario: A finding of the change
        # Fails when: the record in `findings.yaml` lacks the id that `add` printed, its pass, or one of the check, kind, citation, why and place given, or holds another value for one of them
        (record_id,) = self.add_done("finding", TEST_FINDING)
        record = self.record(record_id)
        self.assertSameNumber(record.get("pass"), 1, "the pass of the record")
        self.assertEqual({key: record.get(key) for key in ("check", "kind", "cites", "why")},
                         {"check": "test", "kind": "finding", "cites": TEST_FINDING["cites"],
                          "why": TEST_FINDING["why"]}, record)
        self.assertPlace(record.get("where"), TEST_FINDING["where"])

    def test_the_pass_of_the_record_names_its_last_commit(self):
        # Scenario: A finding of the change
        # Fails when: the record names a pass that `findings.yaml` does not hold, or a pass whose last commit is not the HEAD at which the pass started
        (record_id,) = self.add_done("finding", TEST_FINDING)
        number = str(self.record(record_id).get("pass"))
        own = [p for p in self.passes() if str(p.get("number")) == number]
        self.assertEqual(len(own), 1, "findings.yaml holds no one pass %s: %r"
                         % (number, self.passes()))
        self.assertCommit(own[0].get("to"), self.tip, "the last commit of the pass of the record")

    def test_a_second_finding_keeps_the_first_and_takes_an_id_of_its_own(self):
        # Scenario: A finding of the change
        # Fails when: a second `add` overwrites the first record, or gives the second record the id of the first
        (first,) = self.add_done("finding", TEST_FINDING)
        (second,) = self.add_done("finding", DOCS_FIRST)
        self.assertNotEqual(first, second)
        self.assertEqual(self.record(first).get("why"), TEST_FINDING["why"])
        self.assertEqual(self.record(second).get("why"), DOCS_FIRST["why"])


# ---------------------------------------------------------------------------
# finding-records: The report of a pass is printed from its records
# ---------------------------------------------------------------------------


class TheReportOfAPass(FindingsCase):

    def setUp(self):
        super().setUp()
        self.start_pass(rules="openspec/verify.md")
        self.add_done("finding", DOCS_FIRST)
        self.add_done("finding", DOCS_SECOND)
        ids = self.add_done("lead", SMELL_LEAD)
        self.lead_debt = [found for found in ids if found.startswith("D")]
        self.text = self.report()
        self.sections = level_2_sections(self.text)

    def section(self, heading):
        self.assertIn(heading, self.sections, "the report holds no `## %s`:\n%s"
                      % (heading, self.text))
        return self.sections[heading]

    def test_both_docs_findings_stand_under_the_docs_check_with_why_and_place(self):
        # Scenario: The report of a pass
        # Fails when: a finding of the docs check is missing from the section of the docs check under `## Findings`, stands there with no why or no place, or stands under `## Leads`
        docs = check_section(self.section("Findings"), "docs")
        self.assertIsNotNone(docs, "`## Findings` holds no section of the check docs:\n%s"
                             % self.text)
        leads = flat(self.sections.get("Leads", ""))
        for record in (DOCS_FIRST, DOCS_SECOND):
            with self.subTest(where=record["where"]):
                self.assertIn(record["why"], flat(docs), self.text)
                self.assertTrue(holds_place(docs, record["where"]), self.text)
                self.assertNotIn(record["why"], leads, self.text)

    def test_the_lead_stands_under_the_leads_with_why_and_place_and_not_under_the_findings(self):
        # Scenario: The report of a pass
        # Fails when: the lead of the smell check stands under `## Findings`, or not under `## Leads` with its why and its place
        leads = self.section("Leads")
        self.assertIn(SMELL_LEAD["why"], flat(leads), self.text)
        self.assertTrue(holds_place(leads, SMELL_LEAD["where"]), self.text)
        self.assertNotIn(SMELL_LEAD["why"], flat(self.section("Findings")), self.text)

    def test_the_lead_under_the_leads_names_its_debt_entry(self):
        # Scenario: The report of a pass
        # Fails when: the lead under `## Leads` does not name the id of the debt entry that its `add` printed
        self.assertEqual(len(self.lead_debt), 1, "`add` of the lead printed no one debt id")
        self.assertIn(self.lead_debt[0], DEBT_ID.findall(self.section("Leads")), self.text)

    def test_the_report_opens_with_the_verify_rules_the_base_and_the_pass(self):
        # Scenario: The report of a pass
        # Fails when: the report does not open with the lines `Verify rules: openspec/verify.md`, `Base: main` and `Pass: 1, full, <from>..<to>`, in that order
        lines = [line.strip().replace("`", "") for line in self.text.splitlines()
                 if line.strip()][:3]
        self.assertEqual(len(lines), 3, self.text)
        self.assertEqual(lines[:2], ["Verify rules: openspec/verify.md", "Base: main"],
                         self.text)
        match = re.fullmatch(r"Pass: 1, full, ([0-9a-f]{7,40})\.\.([0-9a-f]{7,40})", lines[2])
        self.assertIsNotNone(match, "the third line of the report is %r" % lines[2])
        self.assertCommit(match.group(1), self.merge_base, "the first commit in the report")
        self.assertCommit(match.group(2), self.tip, "the last commit in the report")


# ---------------------------------------------------------------------------
# finding-records: A lead or an item outside the change gets a debt entry
# ---------------------------------------------------------------------------


class ALeadOfTheChange(FindingsCase):
    """The debt log of the project holds one entry before the pass, written by `debt.py add` on
    its own, so a lead adds one more."""

    def setUp(self):
        super().setUp()
        self.assertDone(self.add_entry(type="docs", text="The guide is old.",
                                       where="docs/guide.md:1", why="It names an old flag."))
        self.before = self.entries()
        self.start_pass()

    def new_entries(self):
        old = {entry.get("id") for entry in self.before}
        return [entry for entry in self.entries() if entry.get("id") not in old]

    def test_the_lead_adds_one_more_entry_of_the_type_code_to_the_log_of_the_project(self):
        # Scenario: A lead of the change
        # Fails when: a lead of the type `code` adds no entry to the debt log of the project under the home folder, more than one, an entry of another type, or loses an entry that the log held
        self.add_done("lead", SMELL_LEAD)
        self.assertEqual(len(self.entries()), len(self.before) + 1, self.entries())
        new = self.new_entries()
        self.assertEqual(len(new), 1, self.entries())
        self.assertEqual(new[0].get("type"), "code", new[0])

    def test_the_found_of_the_entry_names_the_change_the_pass_the_check_and_the_record(self):
        # Scenario: A lead of the change
        # Fails when: the found of the debt entry of a lead lacks the change, the pass, the check or the id of the record, or names others
        ids = self.add_done("lead", SMELL_LEAD)
        record_id = next((found for found in ids if found.startswith("F")), None)
        self.assertIsNotNone(record_id, "`add` of the lead printed no record id")
        new = self.new_entries()
        self.assertEqual(len(new), 1, self.entries())
        found = new[0].get("found")
        self.assertIsInstance(found, dict, "the entry holds no found: %r" % new[0])
        self.assertSameNumber(found.get("pass"), 1, "the pass of the found")
        self.assertEqual({key: found.get(key) for key in ("change", "check", "finding")},
                         {"change": CHANGE, "check": "smell", "finding": record_id}, found)

    def test_the_record_names_the_id_of_its_debt_entry(self):
        # Scenario: A lead of the change
        # Fails when: the record of the lead in `findings.yaml` names no debt entry, or another one than the entry that the lead added
        ids = self.add_done("lead", SMELL_LEAD)
        record_id = next((found for found in ids if found.startswith("F")), None)
        self.assertIsNotNone(record_id, "`add` of the lead printed no record id")
        new = self.new_entries()
        self.assertEqual(len(new), 1, self.entries())
        self.assertEqual(self.record(record_id).get("debt"), new[0].get("id"))

    def test_add_prints_the_id_of_the_debt_entry_after_the_id_of_the_record(self):
        # Scenario: A lead of the change
        # Fails when: `add` of a lead prints the id of the record and no debt id after it, or a debt id that is not the id of the entry it added
        ids = self.add_done("lead", SMELL_LEAD)
        self.assertEqual(len(ids), 2, ids)
        self.assertTrue(ids[0].startswith("F") and ids[1].startswith("D"), ids)
        self.assertEqual([entry.get("id") for entry in self.new_entries()], [ids[1]])

    def test_a_finding_of_the_change_adds_no_debt_entry(self):
        # Scenario: A lead of the change
        # Fails when: `add` of a record of the kind `finding` writes an entry into the debt log, as if it were a lead
        self.add_done("finding", TEST_FINDING)
        self.assertEqual(self.entries(), self.before)


# ---------------------------------------------------------------------------
# debt-log: An entry says what, where, why and at which commit it was found
# ---------------------------------------------------------------------------


class AnEntryFromVerify(FindingsCase):

    def setUp(self):
        super().setUp()
        self.start_pass()

    def only_entry(self):
        entries = self.entries()
        self.assertEqual(len(entries), 1, "the debt log holds %d entries: %r"
                         % (len(entries), entries))
        return entries[0]

    def test_the_entry_of_a_lead_of_the_smell_check_is_open(self):
        # Scenario: An entry from verify
        # Fails when: the debt entry of a lead of the smell check holds a state other than `open`
        self.add_done("lead", SMELL_LEAD)
        self.assertEqual(self.only_entry().get("state"), "open")

    def test_the_found_of_the_entry_holds_the_time_of_the_call(self):
        # Scenario: An entry from verify
        # Fails when: the found of the debt entry of a lead holds no time, or a time that is not the time of the call
        start = datetime.now(timezone.utc)
        self.add_done("lead", SMELL_LEAD)
        end = datetime.now(timezone.utc)
        found = self.only_entry().get("found")
        self.assertIsInstance(found, dict, "the entry holds no found")
        self.assertTimeOfCall(found.get("at"), start, end, "`at` of the found")

    def test_the_found_of_the_entry_holds_the_last_commit_of_the_pass(self):
        # Scenario: An entry from verify
        # Fails when: the found of the debt entry of a lead holds no commit, or the HEAD at the time of the call in place of the last commit of the pass
        self.write("docs/guide.md", self.read("docs/guide.md") + "A line after the pass.\n")
        later = self.commit("docs: a commit after the pass started")
        self.add_done("lead", SMELL_LEAD)
        found = self.only_entry().get("found")
        self.assertIsInstance(found, dict, "the entry holds no found")
        self.assertCommit(found.get("commit"), self.tip, "the commit of the found")
        self.assertFalse(later.startswith(str(found.get("commit"))),
                         "the found names the HEAD of the call, not the last commit of the pass")


# ---------------------------------------------------------------------------
# debt-log: The debt log stays out of the repo, also when the record tool writes the entry
# ---------------------------------------------------------------------------


class NoFileInTheRepoFromALead(FindingsCase):

    def test_a_lead_writes_no_file_in_the_repo_but_the_records_of_the_change(self):
        # Scenario: No file in the repo
        # Fails when: the debt entry of a lead is written into a file of the repo, beside the records of the change
        self.start_pass()
        self.add_done("lead", SMELL_LEAD)
        folder = FINDINGS_FILE.parent.as_posix() + "/"
        stray = []
        for line in self.status():
            path = line[3:].strip().strip('"')
            if not path.startswith(folder) or "debt" in Path(path).name.lower():
                stray.append(line)
        self.assertEqual(stray, [], "the lead wrote these files in the repo")
        self.assertEqual(len(self.entries()), 1, "the entry is not in the debt log of the home")


# ---------------------------------------------------------------------------
# Finding F7 of verify (CWE-22): a change name that is a path is refused
# ---------------------------------------------------------------------------


class AChangeNameThatIsAPath(FindingsCase):
    """Pass 1 of the change `upload` holds the finding F1, and its change folder a design with a
    `## Docs` section. Three folders that a path reaches hold a copy of its `findings.yaml`: the
    folder of the main specs `openspec/specs/`, the archived change ARCHIVED, which also holds the
    design, and the folder `outside` of the temporary folder, outside the repo. So a command that
    follows the path finds the pass and the record that it needs, and only the name of the change
    can make it refuse."""

    def setUp(self):
        super().setUp()
        self.start_pass()
        (self.first_id,) = self.add_done("finding", TEST_FINDING)
        self.write("openspec/changes/upload/design.md", DOCS_DESIGN)
        self.write("openspec/specs/upload/spec.md", "# Upload\n\nA file is uploaded.\n")
        self.write("openspec/changes/%s/design.md" % ARCHIVED, DOCS_DESIGN)
        self.outside = self.tmp / "outside"
        self.outside.mkdir()
        records = (self.repo / FINDINGS_FILE).read_bytes()
        for folder in (self.repo / "openspec" / "specs",
                       self.repo / "openspec" / "changes" / ARCHIVED, self.outside):
            (folder / "findings.yaml").write_bytes(records)

    def command(self, name, change):
        """The arguments of a command of the record tool on the change `change`, each other option
        right for the records of setUp."""
        rest = {
            "pass": ["--base", BASE, "--rules", "none"],
            "add": ["--pass", "1", "--kind", "finding", "--check", DOCS_FIRST["check"],
                    "--cites", DOCS_FIRST["cites"], "--why", DOCS_FIRST["why"],
                    "--plain", DOCS_FIRST["plain"], "--where", DOCS_FIRST["where"]],
            "done": ["--pass", "1", "--check", "docs"],
            "set": ["--id", self.first_id, "--route", "fix"],
            "report": ["--pass", "1"],
            "docs": ["--base", BASE],
        }[name]
        return [name, "--change", change, *rest]

    def everything(self):
        """The bytes of each file under the temporary folder: the repo but its git folder, the home
        and the folder outside the repo."""
        git_folder = self.repo / ".git"
        return {str(path.relative_to(self.tmp)): path.read_bytes()
                for path in self.tmp.rglob("*")
                if path.is_file() and git_folder not in path.parents}

    def refused(self, name, change):
        """Run the command on the change and assert the refusal: exit 2, one line on stderr that
        starts with `findings:`, nothing on stdout, and each file as it was."""
        before = self.everything()
        done = self.findings(*self.command(name, change))
        self.assertEqual(done.returncode, 2, "%s --change %r\n%s"
                         % (name, change, self.where(done)))
        lines = [line for line in done.stderr.splitlines() if line.strip()]
        self.assertTrue(len(lines) == 1 and lines[0].startswith("findings:"),
                        "stderr is not one line that starts with findings:\n" + self.where(done))
        self.assertEqual(done.stdout.strip(), "", "a refusal printed on stdout\n"
                         + self.where(done))
        after = self.everything()
        changed = sorted(path for path in set(before) | set(after)
                         if before.get(path) != after.get(path))
        self.assertEqual(changed, [], "%s --change %r wrote these files" % (name, change))

    def test_pass_refuses_a_relative_path_to_a_folder_that_exists_and_writes_no_file(self):
        # Scenario: A change name that is a path is refused (CWE-22)
        # Fails when: `pass` takes a `--change` of `../specs`, `../../src` or `archive/<name>`, each of which reaches a folder that exists, and writes `findings.yaml` there, or exits other than 2
        for change in ("../specs", "../../src", ARCHIVED):
            with self.subTest(change=change):
                self.refused("pass", change)

    def test_pass_refuses_the_change_names_dot_dot_dot_and_empty_and_writes_no_file(self):
        # Scenario: A change name that is a path is refused (CWE-22)
        # Fails when: `pass` takes a `--change` of `.`, `..` or the empty value, and writes `findings.yaml` into `openspec/changes/` or `openspec/`, or exits other than 2
        for change in (".", "..", ""):
            with self.subTest(change=change):
                self.refused("pass", change)

    def test_pass_refuses_an_absolute_path_to_a_folder_outside_the_repo(self):
        # Scenario: A change name that is a path is refused (CWE-22)
        # Fails when: `pass` takes an absolute `--change` that names a folder outside the repo, and writes a pass into the `findings.yaml` of that folder, or exits other than 2
        self.refused("pass", str(self.outside))

    def test_add_refuses_a_path_to_a_folder_that_holds_the_pass_and_writes_no_record(self):
        # Scenario: A change name that is a path is refused (CWE-22)
        # Fails when: `add` of a finding takes a `--change` of `../specs`, `archive/<name>` or an absolute path outside the repo, each a folder whose `findings.yaml` holds pass 1, and writes the record there, or exits other than 2
        for change in ("../specs", ARCHIVED, str(self.outside)):
            with self.subTest(change=change):
                self.refused("add", change)

    def test_done_refuses_a_path_to_an_archived_change_and_marks_no_check(self):
        # Scenario: A change name that is a path is refused (CWE-22)
        # Fails when: `done` takes a `--change` of `archive/<name>`, a folder whose `findings.yaml` holds pass 1, and marks the check as run there, or exits other than 2
        self.refused("done", ARCHIVED)

    def test_set_refuses_a_path_to_an_archived_change_and_writes_no_route(self):
        # Scenario: A change name that is a path is refused (CWE-22)
        # Fails when: `set` takes a `--change` of `archive/<name>`, a folder whose `findings.yaml` holds the record of pass 1, and writes its route there, or exits other than 2
        self.refused("set", ARCHIVED)

    def test_report_refuses_a_path_to_an_archived_change_and_prints_no_report(self):
        # Scenario: A change name that is a path is refused (CWE-22)
        # Fails when: `report` takes a `--change` of `archive/<name>`, a folder whose `findings.yaml` holds pass 1, and prints its report, or exits other than 2
        self.refused("report", ARCHIVED)

    def test_docs_refuses_a_path_to_an_archived_change_with_a_design(self):
        # Scenario: A change name that is a path is refused (CWE-22)
        # Fails when: `docs` takes a `--change` of `archive/<name>`, a folder that holds a design with a `## Docs` section, and runs the docs checks on it, or exits other than 2
        self.refused("docs", ARCHIVED)

    def test_a_plain_change_name_still_works_for_each_command(self):
        # Scenario: A change name that is a path is refused (CWE-22)
        # Fails when: a command of the record tool refuses the plain name `upload` of a change folder that exists, or writes the records of `pass`, `add`, `done` and `set` elsewhere than into its `findings.yaml`
        for name in ("pass", "add", "done", "set", "report", "docs"):
            with self.subTest(command=name):
                self.assertDone(self.findings(*self.command(name, CHANGE)))
        passes, records = self.passes(), self.records()
        self.assertEqual([str(entry.get("number")) for entry in passes], ["1", "2"], passes)
        self.assertEqual(len(records), 2, records)
        self.assertEqual(self.record(self.first_id).get("route"), "fix", records)
        self.assertIn("docs", str(passes[0].get("ran")), passes[0])


# ---------------------------------------------------------------------------
# The Done when line of S1
# ---------------------------------------------------------------------------


class DoneWhenOfS1(FindingsCase):
    """In a temporary repo, a pass started with `findings.py pass` records the failed test
    command, run at the stage `Mechanical checks`, as a finding, and a lead whose entry stands in
    `debt.yaml` under the temporary home, and `findings.py report` lists both."""

    def test_a_failed_test_run_and_a_lead_reach_the_records_the_debt_log_and_the_report(self):
        # Scenario: Done when of S1
        # Fails when: in a pass started with `findings.py pass`, the failed run of the test command at the stage `Mechanical checks` and a lead of the smell check do not both stand in the report, the lead with its entry in `debt.yaml` under the temporary home
        run_folder = self.tmp / "run"
        run_folder.mkdir()
        match = self.pass_line(self.start_pass())
        self.assertEqual(match.group(1, 2), ("1", "full"))

        ran = self.tool(RUNNER, "run", "test", "--run", str(run_folder),
                        "--stage", "Mechanical checks")
        self.assertEqual(ran.returncode, 1, self.where(ran))
        lines = [json.loads(line) for line in
                 (run_folder / "commands.jsonl").read_text(encoding="utf-8").splitlines()
                 if line.strip()] if (run_folder / "commands.jsonl").is_file() else []
        self.assertEqual([(line.get("key"), line.get("stage"), line.get("exit"))
                          for line in lines], [("test", "Mechanical checks", 1)])

        (finding_id,) = self.add_done("finding", TEST_FINDING)
        lead_ids = self.add_done("lead", SMELL_LEAD)
        self.assertEqual(len(lead_ids), 2, lead_ids)
        lead_id, debt_id = lead_ids

        entries = entries_in(self.log_path())
        self.assertEqual([entry.get("id") for entry in entries], [debt_id],
                         "debt.yaml under the temporary home: %r" % entries)
        self.assertEqual((entries[0].get("found") or {}).get("finding"), lead_id, entries[0])

        text = self.report()
        sections = level_2_sections(text)
        tests = check_section(sections.get("Findings", ""), "test")
        self.assertIsNotNone(tests, "`## Findings` holds no section of the check test:\n%s"
                             % text)
        self.assertIn(TEST_FINDING["why"], flat(tests), text)
        leads = sections.get("Leads", "")
        self.assertIn(SMELL_LEAD["why"], flat(leads), text)
        self.assertIn(debt_id, DEBT_ID.findall(leads), text)
        self.assertNotEqual(finding_id, lead_id)


if __name__ == "__main__":
    unittest.main()
