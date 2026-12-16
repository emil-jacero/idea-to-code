"""Tests of the ship tool, slices S1 and S2 of phases-review-ship: the commands `verified` and
`unseen`.

Seam: the command line of `skills/slice-build/ship.py`, run as a process on a temporary git repo
(design.md, seam map, row The ship tool). Git and the file system are real. The temporary repo is
FindingsCase of maintainer/test_findings.py: the working branch `upload` left `main`, and the
change folder is `openspec/changes/upload/`. The passes and the records of the change are written
with the record tool, `skills/slice-build/findings.py`, as verify writes them, and the session's
commit of the change folder after a pass is a commit of the test. The home folder (the
environment variable `HOME`) is a temporary folder, so the debt entry of a lead lands there.

Expected values come from the ship-phase delta spec of the change (Ship takes in only a change
that verify passed; The ship tool refuses a name that git or gh could read as an option) and the
block The ship tool of the interface sheet of design.md:

- `verified --change <name>`: exit 0 and the line `verified: pass <n>` when the change holds a
  pass, no record of the kind `finding` is open, and no commit after the last pass changes a file
  outside the change folder.
- Exit 1 and one line that starts with `not verified:` when the change holds no pass; or findings
  are open, named by their ids; or a commit after the last pass changes a file outside the change
  folder, named with the commit and the file.
- Exit 2 is a refusal: one line on standard error that starts with `ship:`, nothing on standard
  output. A change name that is no plain name (an empty value, `.`, `..`, a path separator, an
  absolute path) is refused before the tool runs git.
- The tool runs inside the repo, from any folder of it.

The contract that these tests read beyond the interface sheet (the code writer follows it):

- The line of `verified`, for exit 0 and for exit 1, is the one line of standard output.
- The commit after the last pass is a commit of `<to of the last pass>..HEAD`, where `to` is the
  field of the last pass in `findings.yaml`. The line names it by its full hash or by a short
  hash of at least seven characters, and names the file by its path from the root of the repo.
- A record of the kind `finding` is open when its outcome is empty or `open`, as the report of
  the record tool reads it (`## Open from earlier passes`); `fixed`, `kept` and `answered` close
  it. A record of another kind (`lead`, `outside`, `answered`) never stops the change.
- The line for a change with no pass holds the words `no pass`, in any case.

The classes from UnseenCase on are slice S2: the command `unseen --base <branch> (--change <name>
| --since <commit>) [--patch]`. Their temporary repo is the repo of ShipCase with a bare repo as
its remote `origin`, which holds `main` and `upload` as pushed. The expected values come from the
ship-phase delta spec (The ship tool says what is unseen since a commit; The ship tool answers by
its exit code; The ship tool refuses a name that git or gh could read as an option), the block The
ship tool of the interface sheet, and the cases of
`openspec/changes/phases-review-ship/evidence/04-git-and-gh-for-ship/README.md`:

- With `--change`, the commit is the `commit` of the result record in `gates.json` of the change,
  and `gates.json` of the change is left out. With `--since`, the commit is as given.
- Exit 0 and no output: nothing is unseen. What the default branch brought in a merge is never
  unseen, also when the local default branch is behind its remote.
- Exit 1: the path of each file that holds something unseen, one on a line; with `--patch`, the
  patch in the form of `git diff` in place of the paths.
- A result record with an outcome and no commit: exit 0, nothing on standard output, one line on
  standard error that says that the record names no commit.
- No outcome of the result gate, or neither `--change` nor `--since`: exit 2.
- A value of `--base` or `--since` that starts with a dash is refused before git runs with it.

The contract that the classes of S2 read beyond the interface sheet (the code writer follows it):

- The tool reads `gates.json` of the change from the working tree, as `verified` reads
  `findings.yaml`, so a record that is not committed yet counts: that is how the head can be the
  approved commit itself.
- A path is printed from the root of the repo, one on a line, in any order, each once.
- The line on standard error of a record with no commit holds the word `commit`.
- With no merge in the range, `unseen --since <commit> --patch` prints what `git diff <commit>
  HEAD` prints (design.md, Risks: a test holds the two equal).
- A result record with no `outcome` (an empty mapping) is no outcome of the gate.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import json
import os
import re
import shlex
import shutil
import subprocess
import unittest

from maintainer.test_debt import SLICE_BUILD_DIR, UPLOAD
from maintainer.test_findings import BASE, CHANGE, FINDINGS_FILE, FindingsCase

SHIP = SLICE_BUILD_DIR / "ship.py"

CHANGE_FOLDER = "openspec/changes/%s" % CHANGE

# A finding of the test command and one of the docs check, as the readers of verify record them.
TEST_FINDING = {"check": "test", "cites": "Scenario: A file is uploaded",
                "why": "The test of the upload exits 1, so a file is not uploaded.",
                "where": "tests/test_upload.py:4"}
DOCS_FINDING = {"check": "docs", "cites": "Requirement: The guide names each flag",
                "why": "The guide names a dry run that the upload does not take.",
                "where": "docs/guide.md:4"}
# A lead and an item outside the change, which go to the debt log and never stop the change.
SMELL_LEAD = {"check": "smell", "type": "code",
              "why": "The name is checked here and again in the store, so the two drift apart.",
              "where": "src/upload.py:2"}
OUTSIDE_ITEM = {"check": "unasked", "type": "docs",
                "why": "The README names no command, and the change does not touch it.",
                "where": "README.md:1"}

VERIFIED = re.compile(r"^verified: pass (\d+)$")
HEX_WORD = re.compile(r"(?<![0-9a-f])[0-9a-f]{7,40}(?![0-9a-f])")


def lines(text):
    return [line for line in text.splitlines() if line.strip()]


def names_id(line, record_id):
    return re.search(r"(?<![\w])%s(?![\w])" % re.escape(record_id), line) is not None


def names_commit(line, full):
    """The line names the commit `full` by its full hash or a short hash of at least seven
    characters."""
    return any(full.startswith(word) for word in HEX_WORD.findall(line))


class ShipCase(FindingsCase):
    """FindingsCase with the ship tool and the record tool of verify."""

    def ship(self, *args, cwd=None):
        return self.tool(SHIP, *args, cwd=cwd)

    def verified(self, change=CHANGE, cwd=None):
        return self.ship("verified", "--change", change, cwd=cwd)

    def run_pass(self):
        """Start the next pass with the record tool; return the `to` commit of the pass, the
        HEAD."""
        self.start_pass()
        return self.head()

    def commit_records(self, title="docs(openspec): record pass of upload"):
        """The session's commit of `findings.yaml` after a pass: a commit of the change folder."""
        return self.commit(title)

    def set_outcome(self, record_id, outcome, *extra):
        done = self.findings("set", "--change", CHANGE, "--id", record_id, "--outcome", outcome,
                             *extra)
        self.assertDone(done)

    def assertVerified(self, done, number):
        """Exit 0 and the one line `verified: pass <number>`."""
        self.assertEqual(done.returncode, 0, msg=done.stdout + done.stderr)
        self.assertEqual(lines(done.stdout), ["verified: pass %d" % number],
                         msg=done.stdout + done.stderr)

    def assertNotVerified(self, done):
        """Exit 1 and one line on standard output that starts with `not verified:`; returns the
        line."""
        out = lines(done.stdout)
        self.assertEqual(len(out), 1, "standard output holds not one line:\n%s"
                         % (done.stdout + done.stderr))
        self.assertTrue(out[0].startswith("not verified:"),
                        "the line does not start with `not verified:`: %r\n%s"
                        % (out[0], done.stderr))
        self.assertEqual(done.returncode, 1, msg=done.stdout + done.stderr)
        return out[0]

    def assertRefused(self, done):
        """Exit 2, nothing on standard output, one line on standard error that starts with
        `ship:`."""
        err = lines(done.stderr)
        self.assertTrue(err and err[0].startswith("ship:"),
                        "standard error does not start with `ship:`:\n%s" % done.stderr)
        self.assertEqual(len(err), 1, msg=done.stderr)
        self.assertEqual(done.stdout, "", msg=done.stdout)
        self.assertEqual(done.returncode, 2, msg=done.stdout + done.stderr)


class AChangeThatVerifyPassed(ShipCase):
    """Requirement: Ship takes in only a change that verify passed (exit 0)."""

    def test_a_last_pass_3_with_every_finding_closed_is_verified(self):
        """Scenario: A change that verify passed

        Done when of S1: `ship.py verified --change <name>` prints `verified: pass <n>` and exits
        0 in a temporary repo with a change whose last pass holds no open finding.

        Fails when: the tool prints another line than `verified: pass 3`, names another pass
        than the last, takes a closed finding of an earlier pass for an open one, or exits with
        another code than 0.
        """
        self.run_pass()
        first = self.add_done("finding", TEST_FINDING, 1)[0]
        self.commit_records()
        self.write("tests/test_upload.py", "print('the file is uploaded')\n")
        self.commit("fix(upload): upload the file")
        self.set_outcome(first, "fixed")
        self.run_pass()
        second = self.add_done("finding", DOCS_FINDING, 2)[0]
        self.commit_records()
        self.write("docs/guide.md", "# Guide\n\nRun `upload <name>` to upload a file.\n")
        self.commit("docs(upload): drop the dry run from the guide")
        self.set_outcome(second, "fixed")
        self.run_pass()
        self.commit_records()
        self.assertVerified(self.verified(), 3)

    def test_each_outcome_that_closes_a_finding_lets_the_change_pass(self):
        """Scenario: A change that verify passed
        The edge: each outcome that closes a finding, `fixed`, `answered` and `kept`.

        Fails when: the tool reads a finding with the outcome `fixed`, `kept` or `answered` as
        open, so a change whose last finding was kept as debt or answered is not verified.
        """
        self.run_pass()
        record = self.add_done("finding", TEST_FINDING, 1)[0]
        for outcome, extra in (("fixed", ()), ("answered", ()), ("kept", ("--type", "code"))):
            with self.subTest(outcome=outcome):
                self.set_outcome(record, outcome, *extra)
                self.assertVerified(self.verified(), 1)

    def test_an_open_lead_and_an_open_item_outside_the_change_do_not_stop_it(self):
        """Scenario: A change that verify passed
        The edge: only a record of the kind `finding` counts; a lead and an item outside the
        change with no outcome do not.

        Fails when: the tool reads a lead or an item outside the change with no outcome as an
        open finding, so a change with a lead in the debt log is not verified.
        """
        self.run_pass()
        self.add_done("lead", SMELL_LEAD, 1)
        self.add_done("outside", OUTSIDE_ITEM, 1)
        self.commit_records()
        self.assertVerified(self.verified(), 1)

    def test_the_tool_answers_from_a_folder_below_the_root(self):
        """Scenario: A change that verify passed
        The edge: the tool runs from a folder below the root of the repo.

        Fails when: the tool reads the change folder from the current folder in place of the
        root of the repo, so a call from `src/` finds no pass.
        """
        self.run_pass()
        self.commit_records()
        self.assertVerified(self.verified(cwd=self.repo / "src"), 1)

    def test_a_plain_name_with_a_dot_is_taken(self):
        """Scenario: A change name that is no plain name
        The edge: the side of the rule that is still a plain name, a name with a dot.

        Fails when: the refusal of `.` and `..` refuses every name that holds a dot, so the
        change `upload.v2` is refused.
        """
        self.write("openspec/changes/upload.v2/proposal.md", "# Proposal\n\nUpload again.\n")
        self.commit("docs(openspec): plan upload.v2")
        done = self.findings("pass", "--change", "upload.v2", "--base", BASE, "--rules", "none")
        self.assertDone(done)
        self.commit("docs(openspec): record pass 1 of upload.v2")
        self.assertVerified(self.verified("upload.v2"), 1)


class AChangeWithAnOpenFinding(ShipCase):
    """Requirement: Ship takes in only a change that verify passed (open findings)."""

    def test_a_finding_with_no_outcome_is_named_and_exits_1(self):
        """Scenario: A change with an open finding

        Fails when: the tool passes a change that holds a finding with no outcome, or its line
        does not start with `not verified:` or does not name the id of the finding, or it exits
        with another code than 1.
        """
        self.run_pass()
        record = self.add_done("finding", TEST_FINDING, 1)[0]
        self.commit_records()
        line = self.assertNotVerified(self.verified())
        self.assertTrue(names_id(line, record), "the line names no %s: %r" % (record, line))

    def test_a_finding_with_the_outcome_open_is_named(self):
        """Scenario: A change with an open finding
        The edge: a finding with the outcome `open`, beside one with no outcome.

        Fails when: the tool takes any outcome as closed, so a finding that the owner left
        `open` lets the change pass.
        """
        self.run_pass()
        record = self.add_done("finding", TEST_FINDING, 1)[0]
        self.set_outcome(record, "open")
        self.commit_records()
        line = self.assertNotVerified(self.verified())
        self.assertTrue(names_id(line, record), "the line names no %s: %r" % (record, line))

    def test_an_open_finding_of_an_earlier_pass_stops_a_clean_last_pass(self):
        """Scenario: A change with an open finding
        The edge: the finding is of an earlier pass, and the last pass holds none.

        Fails when: the tool reads only the records of the last pass, so a finding of pass 1
        that no pass closed lets the change pass at a clean pass 2.
        """
        self.run_pass()
        record = self.add_done("finding", TEST_FINDING, 1)[0]
        self.commit_records()
        self.run_pass()
        self.commit_records("docs(openspec): record pass 2 of upload")
        line = self.assertNotVerified(self.verified())
        self.assertTrue(names_id(line, record), "the line names no %s: %r" % (record, line))

    def test_every_open_finding_is_named_and_no_closed_one(self):
        """Scenario: A change with an open finding
        The edge: two open findings and a closed one.

        Fails when: the line names only the first open finding, or names a finding that is
        closed.
        """
        self.run_pass()
        closed = self.add_done("finding", TEST_FINDING, 1)[0]
        first = self.add_done("finding", DOCS_FINDING, 1)[0]
        second = self.add_done("finding", dict(DOCS_FINDING, where="README.md:1"), 1)[0]
        self.set_outcome(closed, "fixed")
        self.commit_records()
        line = self.assertNotVerified(self.verified())
        for record in (first, second):
            self.assertTrue(names_id(line, record), "the line names no %s: %r" % (record, line))
        self.assertFalse(names_id(line, closed), "the line names the closed %s: %r"
                         % (closed, line))


class AChangeWithNoPass(ShipCase):
    """Requirement: Ship takes in only a change that verify passed (no pass)."""

    def test_a_change_with_no_findings_file_has_no_pass(self):
        """Scenario: A change with no pass

        Fails when: the tool passes a change whose folder holds no `findings.yaml`, or fails on
        it with a refusal (exit 2) or a trace, or its line does not say that the change has no
        pass.
        """
        self.assertFalse((self.repo / FINDINGS_FILE).exists())
        line = self.assertNotVerified(self.verified())
        self.assertIn("no pass", line.lower())

    def test_a_findings_file_with_an_empty_list_of_passes_has_no_pass(self):
        """Scenario: A change with no pass
        The edge: a file of records with an empty list of passes.

        Fails when: the tool takes the file for a pass, or reads the last pass of an empty
        list and fails with a trace.
        """
        self.write(str(FINDINGS_FILE), "passes: []\nfindings: []\n")
        self.commit("docs(openspec): an empty record of upload")
        line = self.assertNotVerified(self.verified())
        self.assertIn("no pass", line.lower())


class ACommitAfterTheLastPass(ShipCase):
    """Requirement: Ship takes in only a change that verify passed (the commits after the last
    pass)."""

    def assertNamesCommitAndFile(self, line, commit, path):
        self.assertTrue(names_commit(line, commit), "the line names no commit %s: %r"
                        % (commit, line))
        self.assertIn(path, line)

    def test_a_code_commit_after_the_last_pass_is_named_with_its_file(self):
        """Scenario: A code commit after the last pass

        Fails when: the tool passes a change whose branch holds a commit after the last pass
        that changes a file outside the change folder, or its line names no such commit or not
        the file, or it exits with another code than 1.
        """
        self.run_pass()
        self.commit_records()
        self.write("src/upload.py", self.read("src/upload.py") + "\n\ndef name(data):\n"
                   "    return data\n")
        code = self.commit("feat(upload): add the name of a file")
        line = self.assertNotVerified(self.verified())
        self.assertNamesCommitAndFile(line, code, "src/upload.py")

    def test_a_code_commit_before_a_commit_of_the_change_folder_is_still_named(self):
        """Scenario: A code commit after the last pass
        The edge: a commit of the change folder follows the code commit.

        Fails when: the tool reads only the last commit, so a commit of the change folder after
        the code commit hides it.
        """
        self.run_pass()
        self.commit_records()
        self.write("src/upload.py", self.read("src/upload.py") + "\n# A note.\n")
        code = self.commit("refactor(upload): add a note")
        self.write("%s/tasks.md" % CHANGE_FOLDER, "# Tasks\n\n- [x] 1.1 Upload a file\n")
        self.commit("docs(openspec): tick the task of upload")
        line = self.assertNotVerified(self.verified())
        self.assertNamesCommitAndFile(line, code, "src/upload.py")

    def test_a_file_of_another_change_folder_is_outside_the_change_folder(self):
        """Scenario: A code commit after the last pass
        The edge of the change folder: a file of another change folder.

        Fails when: the tool takes every file under `openspec/changes/` as a file of the change
        folder, so a commit to the folder of another change passes.
        """
        self.run_pass()
        self.commit_records()
        self.write("openspec/changes/other/proposal.md", "# Proposal\n\nAnother change.\n")
        code = self.commit("docs(openspec): plan another change")
        line = self.assertNotVerified(self.verified())
        self.assertNamesCommitAndFile(line, code, "openspec/changes/other/proposal.md")

    def test_a_folder_whose_name_starts_with_the_change_name_is_outside_it(self):
        """Scenario: A code commit after the last pass
        The edge of the change folder: a folder whose name starts with the change name.

        Fails when: the tool compares the path with the folder as a plain prefix, so a file of
        `openspec/changes/upload-later/` counts as a file of the change `upload`.
        """
        self.run_pass()
        self.commit_records()
        self.write("openspec/changes/upload-later/proposal.md", "# Proposal\n\nLater.\n")
        code = self.commit("docs(openspec): plan upload-later")
        line = self.assertNotVerified(self.verified())
        self.assertNamesCommitAndFile(line, code, "openspec/changes/upload-later/proposal.md")

    def test_a_commit_that_changes_the_change_folder_and_a_file_outside_it_is_named(self):
        """Scenario: A code commit after the last pass
        The edge: one commit changes a file of the change folder and a file outside it.

        Fails when: the tool passes a commit that holds a file of the change folder, so the code
        file beside it goes unseen.
        """
        self.run_pass()
        self.write("%s/tasks.md" % CHANGE_FOLDER, "# Tasks\n\n- [x] 1.1 Upload a file\n")
        self.write("docs/guide.md", "# Guide\n\nRun `upload <name>`.\n")
        code = self.commit("docs: tick the task and fix the guide")
        line = self.assertNotVerified(self.verified())
        self.assertNamesCommitAndFile(line, code, "docs/guide.md")


class ACommitOfTheChangeFolderAfterTheLastPass(ShipCase):
    """Requirement: Ship takes in only a change that verify passed (commits of the change
    folder)."""

    def test_commits_of_the_change_folder_after_the_last_pass_pass(self):
        """Scenario: A commit of the change folder after the last pass

        Fails when: the tool takes any commit after the last pass for code that no pass read,
        so the commit of the records, of a task box or of a spec of the change stops the
        change.
        """
        self.run_pass()
        self.commit_records()
        self.write("%s/tasks.md" % CHANGE_FOLDER, "# Tasks\n\n- [x] 1.1 Upload a file\n")
        self.write("%s/specs/upload/spec.md" % CHANGE_FOLDER,
                   "# Spec Delta\n\n## ADDED Requirements\n")
        self.commit("docs(openspec): tick the task of upload")
        self.assertVerified(self.verified(), 1)

    def test_the_head_at_the_last_pass_is_verified(self):
        """Scenario: A commit of the change folder after the last pass
        The edge: no commit follows the last pass.

        Fails when: the tool needs a commit after the pass, or reads the uncommitted records
        file as a change outside the change folder.
        """
        self.run_pass()
        self.assertVerified(self.verified(), 1)


class AChangeNameThatIsNoPlainName(ShipCase):
    """Requirement: The ship tool refuses a name that git or gh could read as an option.

    The folder `openspec/other/`, which `--change ../other` reaches, holds the records of a
    clean pass at the head, so a tool that reads it would print `verified: pass 1`."""

    def setUp(self):
        super().setUp()
        self.write("openspec/other/proposal.md", "# Proposal\n\nOutside the changes.\n")
        self.commit("docs(openspec): a folder outside the change folders")
        head = self.head()
        self.write("openspec/other/findings.yaml",
                   "passes:\n- number: 1\n  kind: full\n  base: main\n  rules: none\n"
                   "  from: %s\n  to: %s\n  at: '2026-12-16T09:00:00Z'\n  ran: []\n"
                   "  notes: []\nfindings: []\n" % (self.merge_base, head))
        self.commit("docs(openspec): records outside the change folders")
        self.run_pass()
        self.commit_records()

    def test_a_name_that_climbs_out_of_the_change_folders_is_refused(self):
        """Scenario: A change name that is no plain name

        Fails when: the tool takes `../other` as a change and reads `openspec/other/`, so it
        prints a line on standard output or exits 0 or 1, or it refuses with no line on standard
        error that starts with `ship:`, or with more than one.
        """
        self.assertRefused(self.verified("../other"))

    def test_each_name_that_is_no_plain_name_is_refused(self):
        """Scenario: A change name that is no plain name
        The edges: each kind of name that is no plain name.

        Fails when: one of the empty value, `.`, `..`, a value with a path separator or an
        absolute path is taken as a change, so the tool reads a folder that is no change folder
        (the folder of the changes itself, the folder above it, the folder of the change through
        its absolute path) and answers.
        """
        absolute = str((self.repo / CHANGE_FOLDER).resolve())
        for name in ("", ".", "..", "%s/specs" % CHANGE, "../other", absolute):
            with self.subTest(name=name):
                self.assertRefused(self.verified(name))

    def test_a_refusal_writes_nothing(self):
        """Scenario: A change name that is no plain name
        The edge: the refused call changes no file of the repo.

        Fails when: a refused call writes or changes a file of the repo.
        """
        before = self.status()
        self.assertRefused(self.verified("../other"))
        self.assertEqual(self.status(), before)


# ---------------------------------------------------------------------------
# Slice S2: the command `unseen`
# ---------------------------------------------------------------------------

GATES_FILE = "%s/gates.json" % CHANGE_FOLDER
TASKS_FILE = "%s/tasks.md" % CHANGE_FOLDER
SOURCE = "src/upload.py"
GUIDE_FILE = "docs/guide.md"

# The source file as the working branch `upload` holds it after the fixture of FindingsCase.
BRANCH_SOURCE = UPLOAD + "\n\ndef size(data):\n    return len(data)\n"
# The same file as `main` changes it at the same place, so a merge of `main` conflicts there.
MAIN_SOURCE = UPLOAD + "\n\ndef kind(data):\n    return type(data).__name__\n"
# The line that the writer of the merge adds by hand to resolve the conflict.
RESOLUTION_LINE = "# The size and the kind of a file, both kept by hand."
RESOLVED_SOURCE = (BRANCH_SOURCE + "\n\ndef kind(data):\n    return type(data).__name__\n\n\n"
                   + RESOLUTION_LINE + "\n")
# The line that `main` adds to the README in the fixture of FindingsCase: the second file that the
# default branch changed.
MAIN_README_LINE = "A line of main after the branch."

PLAN_RECORD = {"outcome": "reviewed", "source": "criteria", "criteria": ["assumption"],
               "reason": "The plan stores the name check in a new module.",
               "result": "approve", "comments": [], "datetime": "2026-12-16T09:00:00Z"}


def reviewed(commit):
    """The result record of an approved final review at `commit`, with no criterion."""
    return {"outcome": "reviewed", "source": "always", "criteria": [],
            "reason": "No criterion of the result gate holds for the change.",
            "result": "approve", "comments": [], "datetime": "2026-12-16T10:00:00Z",
            "commit": commit}


# Result records with an outcome and no commit: a gate that is off, a gate that the owner skipped,
# and two records from before the field `commit`, of the outcomes `passed` and `reviewed`.
OFF_RECORD = {"outcome": "off", "source": "i2c.yaml"}
SKIPPED_RECORD = {"outcome": "skipped", "source": "owner",
                  "reason": "The owner said to skip the result gate for this change.",
                  "datetime": "2026-12-16T10:00:00Z"}
OLD_PASSED_RECORD = {"outcome": "passed", "source": "criteria", "criteria": [],
                     "reason": "No criterion of the result gate held.",
                     "datetime": "2026-12-01T10:00:00Z"}
OLD_REVIEWED_RECORD = {"outcome": "reviewed", "source": "criteria", "criteria": ["fix-round"],
                       "reason": "Verify needed a fix round.", "result": "approve",
                       "comments": [], "datetime": "2026-12-01T10:00:00Z"}

# A value that git reads as an option: `git diff --output=x` writes the file `x`.
DASH_VALUE = "--output=x"
DASH_FILE = "x"


class UnseenCase(ShipCase):
    """ShipCase with the bare repo `origin.git` as the remote `origin`, which holds `main` and
    `upload` as pushed. `upload` holds BRANCH_SOURCE; `main` holds one commit after the branch left
    it, the line MAIN_README_LINE of the README."""

    def setUp(self):
        super().setUp()
        self.origin = self.tmp / "origin.git"
        self.git("init", "--bare", "-q", "-b", BASE, str(self.origin))
        self.git("remote", "add", "origin", str(self.origin))
        self.git("push", "-q", "origin", BASE, CHANGE)
        self.git("fetch", "-q", "origin")

    def unseen(self, *args):
        return self.ship("unseen", "--base", BASE, *args)

    def unseen_change(self, *extra):
        return self.unseen("--change", CHANGE, *extra)

    def write_gates(self, result=None):
        """Write `gates.json` of the change with the plan record and, when given, the result
        record."""
        data = {"plan": PLAN_RECORD}
        if result is not None:
            data["result"] = result
        self.write(GATES_FILE, json.dumps(data, indent=2) + "\n")

    def approve(self):
        """The owner approves the final review at the head: write its result record, not
        committed yet; return the approved commit."""
        approved = self.head()
        self.write_gates(reviewed(approved))
        return approved

    def approve_and_record(self):
        """`approve`, then the commit of `gates.json` alone, as the owner-gate skill makes it."""
        approved = self.approve()
        self.commit("docs(openspec): record the result gate of upload")
        return approved

    def append(self, rel, line, title):
        self.write(rel, self.read(rel) + line + "\n")
        return self.commit(title)

    def main_commit(self, rel, text, title):
        """A commit on `main` that writes `rel`; the working branch `upload` stays checked out."""
        self.git("checkout", "-q", BASE)
        self.write(rel, text)
        commit = self.commit(title)
        self.git("checkout", "-q", CHANGE)
        return commit

    def merge(self, ref):
        """A merge of `ref` that git makes with no conflict."""
        self.git("merge", "-q", "--no-edit", ref)

    def changed_since(self, commit):
        return set(lines(self.git("diff", "--name-only", commit, "HEAD")))

    def assertNothingUnseen(self, done):
        """Exit 0 and nothing on standard output."""
        self.assertEqual(done.stdout, "", "standard output is not empty:\n%s\nstderr:\n%s"
                         % (done.stdout, done.stderr))
        self.assertEqual(done.returncode, 0, msg=done.stdout + done.stderr)

    def assertUnseen(self, done, *paths):
        """Exit 1 and the path of each file of `paths`, one on a line, each once."""
        self.assertEqual(sorted(lines(done.stdout)), sorted(paths),
                         "exit %s\nstdout:\n%s\nstderr:\n%s"
                         % (done.returncode, done.stdout, done.stderr))
        self.assertEqual(done.returncode, 1, msg=done.stdout + done.stderr)


class NothingFollowsTheApprovedCommit(UnseenCase):
    """Requirement: The ship tool says what is unseen since a commit (the head is the approved
    commit). The record of the gate stands in the working tree, not committed yet."""

    def test_the_head_at_the_approved_commit_leaves_nothing_unseen(self):
        """Scenario: Nothing follows the approved commit

        Fails when: the tool prints a path or exits with another code than 0 when the head is
        the commit that the result record names
        """
        self.approve()
        self.assertNothingUnseen(self.unseen_change())

    def test_with_patch_the_head_at_the_approved_commit_prints_no_patch(self):
        """Scenario: Nothing follows the approved commit
        The edge: the same call with `--patch`.

        Fails when: with `--patch` the tool prints a patch, a header or an empty diff block when
        the head is the approved commit, or exits with another code than 0
        """
        self.approve()
        self.assertNothingUnseen(self.unseen_change("--patch"))


class OnlyTheRecordOfTheGateFollows(UnseenCase):
    """Requirement: The ship tool says what is unseen since a commit (`gates.json` of the change
    is left out)."""

    def test_a_commit_of_gates_json_alone_leaves_nothing_unseen(self):
        """Scenario: Only the record of the gate follows
        The Done when line of S2: exit 0 after a commit of `gates.json` alone.

        Fails when: the tool counts the commit of `gates.json` of the change after the approved
        commit as unseen, so it prints the path of `gates.json` or exits 1
        """
        self.approve_and_record()
        self.assertNothingUnseen(self.unseen_change())

    def test_a_file_of_the_change_folder_beside_gates_json_is_unseen(self):
        """Scenario: Only the record of the gate follows
        The edge first out of the rule: a commit that changes `gates.json` and the tasks file of
        the change.

        Fails when: the tool leaves out more than `gates.json` of the change, the whole change
        folder or the whole commit that holds the record, so the tasks file beside it goes
        unseen, or it prints `gates.json` beside the tasks file
        """
        self.approve()
        self.write(TASKS_FILE, "# Tasks\n\n- [x] 1.1 Upload a file\n")
        self.commit("docs(openspec): record the gate and tick the task of upload")
        self.assertUnseen(self.unseen_change(), TASKS_FILE)

    def test_gates_json_of_another_change_is_unseen(self):
        """Scenario: Only the record of the gate follows
        The edge first out of the rule: `gates.json` of another change.

        Fails when: the tool leaves out every file named `gates.json`, not only the one of the
        change that `--change` names, so the record of another change goes unseen
        """
        self.approve_and_record()
        other = "openspec/changes/other/gates.json"
        self.write(other, json.dumps({"result": OFF_RECORD}) + "\n")
        self.commit("docs(openspec): record the gate of another change")
        self.assertUnseen(self.unseen_change(), other)


class ASourceFileChangesAfterTheApprovedCommit(UnseenCase):
    """Requirement: The ship tool says what is unseen since a commit (a commit of code)."""

    def test_a_source_commit_after_the_record_prints_its_path_and_exits_1(self):
        """Scenario: A source file changes after the approved commit

        Fails when: a commit after the approved commit and its record changes `src/upload.py`,
        and the tool prints nothing, another path than `src/upload.py`, or exits with another
        code than 1
        """
        self.approve_and_record()
        self.append(SOURCE, "# A fix after the approval.", "fix(upload): note the fix")
        self.assertUnseen(self.unseen_change(), SOURCE)

    def test_each_file_of_two_commits_after_the_approved_commit_is_printed_once(self):
        """Scenario: A source file changes after the approved commit
        The edge: two commits after the approved commit, which both change the source file and
        one of which changes the guide too.

        Fails when: the tool reads only the last commit after the approved one, so the file of an
        earlier commit goes unseen, or it prints a path once for each commit that changed it
        """
        self.approve_and_record()
        self.append(SOURCE, "# A first fix.", "fix(upload): a first fix")
        self.write(GUIDE_FILE, self.read(GUIDE_FILE) + "Run `upload --size <name>`.\n")
        self.append(SOURCE, "# A second fix.", "fix(upload): a second fix")
        self.assertUnseen(self.unseen_change(), SOURCE, GUIDE_FILE)

    def test_with_patch_the_patch_holds_the_change_of_the_source_file(self):
        """Scenario: A source file changes after the approved commit
        The edge: the same commit with `--patch`.

        Fails when: with `--patch` the tool prints the paths in place of a patch in the form of
        `git diff`, or a patch that holds no added line of the change of `src/upload.py`, or exits
        with another code than 1
        """
        self.approve_and_record()
        self.append(SOURCE, "# A fix after the approval.", "fix(upload): note the fix")
        done = self.unseen_change("--patch")
        self.assertIn("diff --git a/%s b/%s" % (SOURCE, SOURCE), done.stdout,
                      msg=done.stdout + done.stderr)
        self.assertIn("\n+# A fix after the approval.\n", done.stdout)
        self.assertEqual(done.returncode, 1, msg=done.stdout + done.stderr)


class ACommitFollowsTheApprovedCommit(UnseenCase):
    """Requirement: An approval of the final review covers one commit (the tool half: what
    `unseen --change` prints; the review of the new commits is skill text)."""

    def test_after_a_second_approval_only_a_commit_after_it_is_unseen(self):
        """Scenario: A commit follows the approved commit
        The edge: the result record names the second of two approved commits, as after the
        review of a fix.

        Fails when: the tool counts from the first approved commit or from the first commit of
        `gates.json`, not from the commit that the result record names now, so the fix that the
        second review showed is unseen again
        """
        self.approve_and_record()
        self.append(GUIDE_FILE, "Run `upload --size <name>`.", "docs(upload): name the size")
        self.approve_and_record()
        self.assertNothingUnseen(self.unseen_change())
        self.append(SOURCE, "# A fix after the second approval.", "fix(upload): note the fix")
        self.assertUnseen(self.unseen_change(), SOURCE)


class ACleanMergeOfTheDefaultBranchFollows(UnseenCase):
    """Requirement: The ship tool says what is unseen since a commit (a merge that git made with
    no conflict)."""

    def merge_main(self):
        """After the approval, `main` changes the guide, and `upload` merges `main` with no
        conflict; the merge brings the README and the guide."""
        approved = self.approve_and_record()
        self.main_commit(GUIDE_FILE, self.read(GUIDE_FILE) + "A line of the guide on main.\n",
                         "docs: add a line to the guide on main")
        self.merge(BASE)
        self.assertTrue({"README.md", GUIDE_FILE} <= self.changed_since(approved),
                        "the merge brought not the README and the guide")
        return approved

    def test_a_clean_merge_that_brought_other_files_leaves_nothing_unseen(self):
        """Scenario: A clean merge of the default branch follows
        The Done when line of S2: exit 0 after a clean merge of the default branch.

        Fails when: the tool counts what a clean merge of the default branch brought as unseen,
        so it prints `README.md` or `docs/guide.md`, as `git diff <approved>..HEAD` would
        """
        self.merge_main()
        self.assertNothingUnseen(self.unseen_change())

    def test_with_patch_a_clean_merge_prints_no_patch(self):
        """Scenario: A clean merge of the default branch follows
        The edge: the same merge with `--patch`.

        Fails when: with `--patch` the tool prints the diff that the clean merge brought from the
        default branch
        """
        self.merge_main()
        self.assertNothingUnseen(self.unseen_change("--patch"))

    def test_a_source_commit_before_a_clean_merge_is_still_unseen_and_alone(self):
        """Scenario: A clean merge of the default branch follows
        The edge: a commit of code between the approved commit and the clean merge.

        Fails when: a clean merge after a commit of code hides that commit, or the tool prints a
        file that the merge brought beside the file of that commit
        """
        self.approve_and_record()
        self.append(SOURCE, "# A fix before the merge.", "fix(upload): note the fix")
        self.main_commit(GUIDE_FILE, self.read(GUIDE_FILE) + "A line of the guide on main.\n",
                         "docs: add a line to the guide on main")
        self.merge(BASE)
        self.assertUnseen(self.unseen_change(), SOURCE)


class AMergeWithAResolutionFollows(UnseenCase):
    """Requirement: The ship tool says what is unseen since a commit (a merge with a resolution
    made by hand). After the approval, `main` changes `src/upload.py` at the place where `upload`
    changed it; the merge of `main` conflicts there, the writer resolves it by hand with the line
    RESOLUTION_LINE, and the merge also brings the README, the second file that `main` changed."""

    def setUp(self):
        super().setUp()
        self.approved = self.approve_and_record()
        self.main_commit(SOURCE, MAIN_SOURCE, "feat: add the kind of a file on main")
        merge = subprocess.run(["git", "merge", "-q", "--no-edit", BASE], cwd=self.repo,
                               env=self.env(), capture_output=True, text=True)
        self.assertNotEqual(merge.returncode, 0, "the merge of main did not conflict")
        self.write(SOURCE, RESOLVED_SOURCE)
        self.commit("merge main into upload")
        self.assertIn("README.md", self.changed_since(self.approved),
                      "the merge brought no README")

    def test_only_the_resolved_file_is_unseen(self):
        """Scenario: A merge with a resolution follows
        The Done when line of S2: exit 1 with only the resolved file after a merge with a
        conflict.

        Fails when: the tool prints nothing for a merge whose conflict a writer resolved, or
        prints the README that the default branch also changed, or exits with another code
        than 1
        """
        self.assertUnseen(self.unseen_change(), SOURCE)

    def test_with_patch_the_patch_holds_the_resolution_and_no_line_of_the_second_file(self):
        """Scenario: A merge with a resolution follows
        The edge: the same merge with `--patch`.

        Fails when: the patch of `--patch` lacks the line that the writer added to resolve the
        conflict, or holds a line or the name of the README that the default branch also
        changed
        """
        done = self.unseen_change("--patch")
        self.assertIn("\n+" + RESOLUTION_LINE + "\n", done.stdout, msg=done.stdout + done.stderr)
        self.assertNotIn("README.md", done.stdout)
        self.assertNotIn(MAIN_README_LINE, done.stdout)
        self.assertEqual(done.returncode, 1, msg=done.stdout + done.stderr)


class TheLocalDefaultBranchIsBehindItsRemote(UnseenCase):
    """Requirement: The ship tool says what is unseen since a commit (the local branch and its
    remote-tracking branch)."""

    def test_a_clean_merge_from_the_remote_leaves_nothing_unseen(self):
        """Scenario: The local default branch is behind its remote

        Fails when: the tool reads only the local default branch, so what the merge of the
        remote default branch brought, which the local one does not hold, shows as unseen
        """
        self.approve_and_record()
        self.git("checkout", "-q", "-b", "ahead", "origin/%s" % BASE)
        self.write(GUIDE_FILE, self.read(GUIDE_FILE) + "A line of the guide on the remote.\n")
        self.commit("docs: add a line to the guide on the remote")
        self.git("push", "-q", "origin", "ahead:%s" % BASE)
        self.git("checkout", "-q", CHANGE)
        self.git("branch", "-q", "-D", "ahead")
        self.git("fetch", "-q", "origin")
        self.merge("origin/%s" % BASE)
        local = self.git("rev-parse", BASE).strip()
        remote = self.git("rev-parse", "origin/%s" % BASE).strip()
        self.assertNotEqual(local, remote, "the local main is not behind its remote")
        self.assertIn(GUIDE_FILE, self.changed_since(local),
                      "the local main already holds the line of the guide of the remote")
        self.assertNothingUnseen(self.unseen_change())

    def test_a_clean_merge_of_a_local_default_branch_ahead_of_its_remote_leaves_nothing_unseen(
            self):
        """Scenario: The local default branch is behind its remote
        The edge on the other side: the local default branch is ahead of its remote-tracking
        branch, and the working branch merged the local one.

        Fails when: the tool reads only the remote-tracking branch of the default branch, so what
        a merge of the local default branch brought shows as unseen
        """
        self.approve_and_record()
        self.main_commit(GUIDE_FILE, self.read(GUIDE_FILE) + "A line of the guide on main.\n",
                         "docs: add a line to the guide on main")
        self.merge(BASE)
        self.assertNotEqual(self.git("rev-parse", BASE).strip(),
                            self.git("rev-parse", "origin/%s" % BASE).strip(),
                            "the local main is not ahead of its remote")
        self.assertNothingUnseen(self.unseen_change())


class SinceANamedCommit(UnseenCase):
    """Requirement: The ship tool says what is unseen since a commit (`--since`)."""

    def test_a_commit_after_the_named_commit_prints_its_path(self):
        """Scenario: Since a named commit

        Fails when: `unseen --since <commit>` prints nothing or another path than the file that
        the one commit after it changed, or exits with another code than 1
        """
        since = self.head()
        self.append(SOURCE, "# A fix after the named commit.", "fix(upload): note the fix")
        self.assertUnseen(self.unseen("--since", since), SOURCE)

    def test_the_head_named_by_since_leaves_nothing_unseen(self):
        """Scenario: Since a named commit
        The edge: `--since` names the head.

        Fails when: the tool prints a file of the commit that `--since` names, or of a commit
        before it, so the head itself shows as unseen
        """
        self.assertNothingUnseen(self.unseen("--since", self.head()))

    def test_with_no_merge_the_patch_of_since_is_the_diff_of_git(self):
        """Scenario: Since a named commit
        The edge: `--patch` over two commits and no merge, which the scoped pass of verify reads
        in place of `git diff <from> <to>`.

        Fails when: with no merge in the range, the patch of `unseen --since <commit> --patch`
        differs from what `git diff <commit> HEAD` prints
        """
        since = self.head()
        self.append(SOURCE, "# A first fix.", "fix(upload): a first fix")
        self.append(GUIDE_FILE, "Run `upload --size <name>`.", "docs(upload): name the size")
        done = self.unseen("--since", since, "--patch")
        self.assertEqual(done.stdout, self.git("diff", since, "HEAD"), msg=done.stderr)
        self.assertEqual(done.returncode, 1, msg=done.stdout + done.stderr)

    def test_with_since_a_clean_merge_of_the_default_branch_is_not_unseen(self):
        """Scenario: Since a named commit
        The edge of the rule that what the default branch brought in a merge is never unseen,
        with `--since`.

        Fails when: with `--since`, what a clean merge of the default branch brought after the
        named commit shows as unseen, so a scoped pass would read the files of the default
        branch
        """
        since = self.head()
        self.main_commit(GUIDE_FILE, self.read(GUIDE_FILE) + "A line of the guide on main.\n",
                         "docs: add a line to the guide on main")
        self.merge(BASE)
        self.assertNothingUnseen(self.unseen("--since", since))


class ARecordWithNoCommit(UnseenCase):
    """Requirement: The ship tool says what is unseen since a commit (a result record with an
    outcome and no commit). A commit of code follows the record, so a tool that counted from any
    commit would print its file."""

    def call_with(self, record):
        self.write_gates(record)
        self.commit("docs(openspec): record the result gate of upload")
        self.append(SOURCE, "# A commit after the record.", "fix(upload): note the fix")
        return self.unseen_change()

    def assertNoCommitNamed(self, done):
        """Exit 0, nothing on standard output, one line on standard error that names the
        missing commit."""
        self.assertEqual(done.stdout, "", "standard output is not empty:\n%s" % done.stdout)
        self.assertEqual(done.returncode, 0, msg=done.stdout + done.stderr)
        err = lines(done.stderr)
        self.assertEqual(len(err), 1, "standard error holds not one line:\n%s" % done.stderr)
        self.assertIn("commit", err[0].lower())

    def test_a_record_of_the_outcome_off_prints_nothing_and_says_so_on_stderr(self):
        """Scenario: A record with no commit

        Fails when: for a result record `off` from `i2c.yaml`, which holds no commit, the tool
        refuses (exit 2), prints a path, or says nothing on standard error
        """
        self.assertNoCommitNamed(self.call_with(OFF_RECORD))

    def test_each_other_record_with_an_outcome_and_no_commit_is_taken_as_well(self):
        """Scenario: A record with no commit
        The edges: a record `skipped` of the owner, and the records `passed` and `reviewed` from
        before the field `commit`.

        Fails when: the tool takes only the outcome `off` as a record with no commit, so a
        skipped gate or a record from before this change is refused or prints a path
        """
        for name, record in (("skipped", SKIPPED_RECORD), ("old passed", OLD_PASSED_RECORD),
                             ("old reviewed", OLD_REVIEWED_RECORD)):
            with self.subTest(record=name):
                self.assertNoCommitNamed(self.call_with(record))


class AChangeWithNoOutcomeOfTheGate(UnseenCase):
    """Requirement: The ship tool says what is unseen since a commit (no outcome of the result
    gate). Each test also runs the same call once the result record names the head, so the
    refusal is the one of the missing outcome, not of the call."""

    def assertNoOutcome(self, done):
        """Exit 2 with one line on standard error that starts with `ship:`, and nothing on
        standard output."""
        self.assertRefused(done)

    def assertTakenWithARecord(self):
        self.approve()
        self.assertNothingUnseen(self.unseen_change())

    def test_a_gates_json_with_only_the_plan_record_exits_2(self):
        """Scenario: A change with no outcome of the gate

        Fails when: the tool answers for a change whose `gates.json` holds the plan record and no
        result record, or refuses `unseen --change` for another reason, so the same change with
        its result record is refused too
        """
        self.write_gates()
        self.commit("docs(openspec): record the plan gate of upload")
        self.assertNoOutcome(self.unseen_change())
        self.assertTakenWithARecord()

    def test_a_change_with_no_gates_json_exits_2(self):
        """Scenario: A change with no outcome of the gate
        The edge: the change folder holds no `gates.json` at all.

        Fails when: the tool reads a missing `gates.json` as nothing unseen or fails on it with a
        trace, in place of one line on standard error and exit 2
        """
        self.assertFalse((self.repo / GATES_FILE).exists())
        self.assertNoOutcome(self.unseen_change())
        self.assertTakenWithARecord()

    def test_a_result_record_with_no_outcome_exits_2(self):
        """Scenario: A change with no outcome of the gate
        The edge: a result record that holds no outcome.

        Fails when: the tool takes a result record with no `outcome` for an outcome of the gate,
        and answers as for a record with no commit
        """
        self.write_gates({})
        self.commit("docs(openspec): an empty result record of upload")
        self.assertNoOutcome(self.unseen_change())
        self.assertTakenWithARecord()


class AnUnseenRefusal(UnseenCase):
    """Requirement: The ship tool answers by its exit code (a refusal of `unseen`). Each test
    first runs a call that the tool takes, so the refusal is the one of the missing option, not
    of the command."""

    def test_unseen_with_neither_change_nor_since_is_refused(self):
        """Scenario: A refusal

        Fails when: `unseen --base main` with neither `--change` nor `--since` is answered, or
        refused with a line on standard output or with no line on standard error that starts
        with `ship:`, while `unseen --base main --since <head>` is taken
        """
        self.assertNothingUnseen(self.unseen("--since", self.head()))
        self.assertRefused(self.unseen())

    def test_unseen_with_only_patch_is_refused(self):
        """Scenario: A refusal
        The edge: `--patch` with neither `--change` nor `--since`.

        Fails when: the tool takes `--patch` alone as a way to name the commit, so `unseen --base
        main --patch` prints a patch or exits 0 or 1
        """
        self.assertNothingUnseen(self.unseen("--since", self.head(), "--patch"))
        self.assertRefused(self.unseen("--patch"))


class ABaseOrACommitThatStartsWithADash(UnseenCase):
    """Requirement: The ship tool refuses a name that git or gh could read as an option. A
    stand-in `git` first on the path logs the words of each call and runs the real git, so the
    tests see each call of git that the tool makes. Each test first runs a call that the tool
    takes."""

    def setUp(self):
        self.bin = None
        super().setUp()

    def env(self):
        env = super().env()
        if self.bin is None:
            real = shutil.which("git", path=env.get("PATH"))
            self.bin = self.tmp / "bin"
            self.bin.mkdir()
            self.calls = self.tmp / "git-calls.txt"
            wrapper = self.bin / "git"
            wrapper.write_text("#!/bin/sh\nprintf '%%s\\n' \"$*\" >> %s\nexec %s \"$@\"\n"
                               % (shlex.quote(str(self.calls)), shlex.quote(real)),
                               encoding="utf-8")
            wrapper.chmod(0o755)
        env["PATH"] = str(self.bin) + os.pathsep + env.get("PATH", "")
        return env

    def ship_logged(self, *args):
        """Run the ship tool with an empty log of the calls of git; return it and the calls."""
        self.calls.write_text("", encoding="utf-8")
        done = self.ship(*args)
        return done, lines(self.calls.read_text(encoding="utf-8"))

    def assertReachedNoGit(self, done, calls):
        self.assertRefused(done)
        self.assertEqual([call for call in calls if DASH_VALUE in call], [],
                         "git ran with %s" % DASH_VALUE)
        self.assertFalse((self.repo / DASH_FILE).exists(), "git wrote the file %s" % DASH_FILE)

    def test_a_since_that_starts_with_a_dash_is_refused_and_reaches_no_git(self):
        """Scenario: A base or a commit that starts with a dash

        Fails when: `unseen --base main --since=--output=x` is not refused with exit 2 and one
        line on standard error, or the tool runs git with `--output=x`, while the same call with
        the head as `--since` is taken
        """
        self.assertNothingUnseen(self.unseen("--since", self.head()))
        done, calls = self.ship_logged("unseen", "--base", BASE, "--since=" + DASH_VALUE)
        self.assertReachedNoGit(done, calls)

    def test_a_base_that_starts_with_a_dash_is_refused_and_reaches_no_git(self):
        """Scenario: A base or a commit that starts with a dash
        The edge: the value of `--base`.

        Fails when: `unseen --base=--output=x --since <head>` is not refused with exit 2 and one
        line on standard error, or the tool runs git with `--output=x` as the base
        """
        head = self.head()
        self.assertNothingUnseen(self.unseen("--since", head))
        done, calls = self.ship_logged("unseen", "--base=" + DASH_VALUE, "--since", head)
        self.assertReachedNoGit(done, calls)

    def test_a_base_with_a_dash_inside_its_name_is_taken(self):
        """Scenario: A base or a commit that starts with a dash
        The edge still inside the rule: a branch whose name holds a dash that it does not start
        with.

        Fails when: the tool refuses each value that holds a dash, not only one that starts with
        a dash, so the default branch `release-1` is refused
        """
        self.git("branch", "release-1", BASE)
        done = self.ship("unseen", "--base", "release-1", "--since", self.head())
        self.assertNothingUnseen(done)


if __name__ == "__main__":
    unittest.main()
