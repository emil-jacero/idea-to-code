"""Tests of the ship tool, slices S1, S2, S4 and S5 of phases-review-ship: the commands
`verified`, `unseen`, `checks` and `merge`.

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

The classes from ChecksCase on are slice S4: the command `checks [--pr <number>] [--wait
<seconds>] [--every <seconds>] [--settle <seconds>]`. Their temporary repo is the repo of
UnseenCase, and a stand-in program named `gh`, first on the path, answers for the pull request 7
of the branch `upload` from a state file that the test writes. The host is an outside system: no
test calls the real `gh` or the network. The stand-in answers in the form of the recorded answers
of `openspec/changes/phases-review-ship/evidence/04-git-and-gh-for-ship/` and
`evidence/03-outside-tools/README.md`: `gh pr view --json <fields>` prints the fields asked of a
pull request (`headRefOid`, `mergeable`, `mergeStateStatus`, `statusCheckRollup` with a
`status`, a `conclusion` and a `detailsUrl` for each check, and more), and `gh pr checks --json
<fields>` prints a list with a `bucket`, a `name`, a `link` and a `state` for each check, or
leaves with exit 1 and `no checks reported on the 'upload' branch` when the host lists none. The
expected values come from the ship-phase delta spec (The ship tool reads the checks of the host;
The last line of checks gives one of five answers; The ship tool answers by its exit code; The
ship tool refuses a name that git or gh could read as an option) and the block The ship tool of
the interface sheet:

- One line for each check, `<bucket>  <name>  <link>`, the bucket one of `pass`, `fail`,
  `pending`, `skipping` and `cancel`, then one last line.
- Exit 0 with `checks: green` when every check passed or was skipped; exit 0 with `checks: none`
  when the host listed no check for `--settle` seconds; exit 1 with `checks: red` at the first
  check that failed; exit 1 with `checks: conflict` when the host says that the pull request
  does not merge; exit 3 with `checks: running` when a check has not finished after the wait. A
  cancelled check counts as running.
- Exit 2 when the head of the pull request is not the head of the local branch, when `gh` is
  missing or leaves with an error (with the error of `gh` in the line), and for a value of `--pr`
  that is no whole number, refused before `gh` runs.

The contract that the classes of S4 read beyond the interface sheet (the code writer follows it):

- The tool asks the host with `gh pr view` and `gh pr checks`, each with `--json <fields>` and,
  with `--pr`, the number as its one argument; without `--pr`, with no argument, for the pull
  request of the current branch. The stand-in takes no other call and no other flag (no `--jq`,
  no `--template`, no `--watch`, no `--required`), and leaves with exit 1 and a line on standard
  error for each; it answers an unknown field of `--json` as gh does, with exit 1.
- With `--json`, `gh pr checks` exits 0 when the host lists a check, whatever its bucket, as the
  JSON form of gh does; the tool reads the buckets from what it prints.
- `--wait`, `--every` and `--settle` take whole seconds; the tests give small ones, so the file
  runs in seconds.
- The lines of the checks are those of the last answer of the host, one for each check, each
  once, in any order, before the last line; the words of a line are split by white space, and no
  name of a check in these tests holds a space.
- With `checks: none` the last line is the one line of standard output.
- Whether the host lists a check comes from the count of the checks that `gh pr view` gives in
  `statusCheckRollup`, never from a message of gh (decisions.md, How does the ship tool read the
  checks of the host?): with a count of zero, an error of `gh pr checks` in any language still
  gives `checks: none` after the settle time; with a count above zero, an error of `gh pr checks`
  is a failure of gh. The stand-in can make `gh pr checks` alone leave with an error.
- The wait is a hard bound, also on the settle time: with a `--wait` under `--settle` and no
  check listed, the tool answers `checks: running` and exits 3 when the wait is over, and
  answers `checks: none` only when the host listed no check for the whole settle time (the
  ship-phase delta spec, The wait bounds the settle time).
- While the host shows another head for the pull request than the head of the local branch,
  the tool keeps asking every `--every` seconds, and refuses only when the host still shows
  another head after `--wait` seconds; a value of `--every` under one second and a value of
  `--wait`, `--every` or `--settle` that is no whole number are refused before gh runs (the
  ship-phase delta spec after the owner's answers in fix round 1).
- Exit 2 prints one line on standard error also where git or gh leaves with several lines on
  standard error; the line of a failure of gh names the first line of its error.
- The line on standard error for a pull request whose head is not the head of the local branch
  holds the words `not pushed`.
- A merge state that the host has not worked out yet (`mergeable` `UNKNOWN`) and a branch that is
  only behind the default branch (`mergeStateStatus` `BEHIND`) are no conflict.
- The answer of the stand-in changes at the seconds that a test names, counted from the first
  call of `gh` in a run of the tool.

The classes from MergeCase on are slice S5: the command `merge --base <branch>`. Their temporary
repo is the repo of UnseenCase, and a second clone of the bare remote pushes the commits that
stand on the remote alone, so the repo holds them in no branch and no remote-tracking branch until
it fetches. The expected values come from the ship-phase delta spec (The ship tool tests a merge
and writes nothing; The ship tool answers by its exit code) and the block The ship tool of the
interface sheet:

- `merge` fetches the branch from the remote `origin` where the repo has that remote, and tests
  the merge against what it fetched. It writes nothing to the working tree and nothing to the
  index.
- Exit 0 and the line `merge: clean, behind <n>`, where `<n>` is the count of the commits of the
  default branch that the head does not hold.
- Exit 1 and the line `merge: conflict`, then the path of each conflicted file, one on a line.
- A branch that neither the repo nor its remote holds: exit 2, with one line on standard error
  that starts with `ship:` and nothing on standard output.
- The tool changes no file, nothing of the index and no branch; the fetch of `merge` is its only
  write.

The contract that the classes of S5 read beyond the interface sheet (the code writer follows it):

- With exit 0, the line `merge: clean, behind <n>` is the one line of standard output.
- A conflicted path is printed from the root of the repo, each once, in any order, after the line
  `merge: conflict`; a file that the default branch changed and that merges cleanly is not
  printed.
- In a repo with no remote `origin`, and for a branch that the repo holds and the remote does
  not, the tool tests the merge against the local branch.
- What the tool leaves as it was: the files of the working tree, `git status`, the index (`git
  ls-files --stage` and the staged diff), the head and its branch, the local branches, the
  stash, no merge in progress, and the branches of the remote. The remote-tracking branches and
  the object store, which the fetch writes, are not read.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
import unittest

import yaml

from maintainer.test_debt import GUIDE, SLICE_BUILD_DIR, UPLOAD
from maintainer.test_findings import BASE, CHANGE, FINDINGS_FILE, FindingsCase

SHIP = SLICE_BUILD_DIR / "ship.py"

CHANGE_FOLDER = "openspec/changes/%s" % CHANGE

# A finding of the test command and one of the docs check, as the readers of verify record them.
TEST_FINDING = {"check": "test", "cites": "Scenario: A file is uploaded",
                "why": "The test of the upload exits 1, so a file is not uploaded.",
                "plain": "The test that sends a file to the store ends with an error. So the "
                         "change cannot show that a file reaches the store at all.",
                "where": "tests/test_upload.py:4"}
DOCS_FINDING = {"check": "docs", "cites": "Requirement: The guide names each flag",
                "why": "The guide names a dry run that the upload does not take.",
                "plain": "The guide tells the reader to try a dry run first. The command has no "
                         "such option, so a reader who follows the guide gets an error.",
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


# A name that names no commit of the repo, so git says so in three lines (git 2.56: `fatal:
# ambiguous argument`, then two lines on how to separate paths from revisions).
NO_SUCH_COMMIT = "no-such-commit"


def several_lines_of_git(case, *args):
    """Run the real git with `args` in the repo of `case`, and assert that it fails with more than
    one line on standard error: the premise of a test of a failure of git in several lines."""
    done = subprocess.run(["git", *args], cwd=case.repo, env=case.env(), capture_output=True,
                          text=True)
    case.assertNotEqual(done.returncode, 0, "git %s did not fail" % " ".join(args))
    case.assertGreater(len(lines(done.stderr)), 1, "git %s failed with less than two lines on "
                       "standard error, so the test proves nothing:\n%s"
                       % (" ".join(args), done.stderr))


class AFailureOfGitInSeveralLines(UnseenCase):
    """Requirement: The ship tool answers by its exit code (a failure of git): on exit 2, one line
    on standard error that starts with `ship:` and nothing on standard output, also where git
    leaves with several lines on standard error. Git is real. Each test first runs a call that the
    tool takes, and first shows that git itself fails in more than one line."""

    def test_verified_with_a_last_pass_whose_commit_git_does_not_know_prints_one_line(self):
        """Scenario: A refusal
        The edge of `verified`: the `to` of the last pass names no commit of the repo, so git
        fails on the range after the last pass with three lines on standard error.

        Fails when: `verified` passes the whole standard error of git into its refusal, so a
        `to` that git does not know gives three lines on standard error in place of one line
        that starts with `ship:`, or the tool exits with another code than 2 or prints on
        standard output
        """
        self.run_pass()
        self.commit_records()
        self.assertVerified(self.verified(), 1)
        path = self.repo / FINDINGS_FILE
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        data["passes"][-1]["to"] = NO_SUCH_COMMIT
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        self.commit_records("docs(openspec): a pass of upload at a lost commit")
        several_lines_of_git(self, "log", "%s..HEAD" % NO_SUCH_COMMIT)
        self.assertRefused(self.verified())

    def test_unseen_since_an_object_that_is_no_commit_prints_one_line(self):
        """Scenario: A refusal
        The edge of `unseen --since`: the value names the blob of a file, which git cannot take
        as a commit, and git says so in two lines.

        Fails when: `unseen --since` passes the whole standard error of git into its refusal, so
        a value that is no commit gives two lines on standard error in place of one line that
        starts with `ship:`, or the tool exits with another code than 2 or prints on standard
        output
        """
        self.assertNothingUnseen(self.unseen("--since", self.head()))
        blob = self.git("rev-parse", "HEAD:%s" % SOURCE).strip()
        several_lines_of_git(self, "rev-parse", "--verify", "%s^{commit}" % blob)
        self.assertRefused(self.unseen("--since", blob))

    def test_unseen_change_with_a_record_that_names_no_commit_object_prints_one_line(self):
        """Scenario: A refusal
        The edge of `unseen --change`: the `commit` of the result record names the blob of a
        file, so git fails on it with two lines on standard error.

        Fails when: `unseen --change` passes the whole standard error of git into its refusal,
        so a result record whose commit is no commit gives two lines on standard error in place
        of one line that starts with `ship:`, or the tool exits with another code than 2
        """
        self.approve()
        self.assertNothingUnseen(self.unseen_change())
        blob = self.git("rev-parse", "HEAD:%s" % SOURCE).strip()
        self.write_gates(reviewed(blob))
        several_lines_of_git(self, "rev-parse", "--verify", "%s^{commit}" % blob)
        self.assertRefused(self.unseen_change())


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


# The stand-in `gh` of the classes of S4. It logs the words of each call, one JSON list on a line,
# and answers from the state file: a list of phases, each with `after` (the seconds since the first
# call of gh in a run of the tool from which it holds), `number`, `branch`, `head`, `mergeable`,
# `merge_state` (None: worked out from `mergeable` and the buckets), `checks` (each with `bucket`,
# `name` and `link`), `error` (None, or the text that gh leaves with on exit 1 at each call) and
# `checks_error` (None, or the text that `gh pr checks` alone leaves with on exit 1, while `gh pr
# view` still lists the checks of `checks` in `statusCheckRollup`). A text may hold several lines.
GH_STAND_IN = r'''import json
import sys
import time

STATE, LOG, START = %r, %r, %r
args = sys.argv[1:]
with open(LOG, "a", encoding="utf-8") as log:
    log.write(json.dumps(args) + "\n")
try:
    with open(START, encoding="utf-8") as handle:
        start = float(handle.read())
except (OSError, ValueError):
    start = time.time()
    with open(START, "w", encoding="utf-8") as handle:
        handle.write(repr(start))
elapsed = time.time() - start
with open(STATE, encoding="utf-8") as handle:
    phases = json.load(handle)
now = [phase for phase in phases if phase["after"] <= elapsed][-1]


def leave(text):
    sys.stderr.write(text + "\n")
    sys.exit(1)


if now["error"]:
    leave(now["error"])
if args[:2] not in (["pr", "view"], ["pr", "checks"]):
    leave("the stand-in gh answers only pr view and pr checks, not: %%s" %% " ".join(args))
fields, target, rest, at = None, None, args[2:], 0
while at < len(rest):
    word = rest[at]
    if word == "--json" and at + 1 < len(rest):
        fields, at = rest[at + 1].split(","), at + 2
    elif word.startswith("--json="):
        fields, at = word[len("--json="):].split(","), at + 1
    elif word.startswith("-"):
        leave("unknown flag: %%s" %% word)
    elif target is None:
        target, at = word, at + 1
    else:
        leave("accepts at most 1 arg(s), received 2")
if target is not None and target not in (str(now["number"]), now["branch"]):
    leave("GraphQL: Could not resolve to a PullRequest with the number of %%s. "
          "(repository.pullRequest)" %% target)
if fields is None:
    leave("the stand-in gh answers only with --json <fields>")

ROLLUP = {"pass": ("COMPLETED", "SUCCESS"), "fail": ("COMPLETED", "FAILURE"),
          "pending": ("IN_PROGRESS", ""), "skipping": ("COMPLETED", "SKIPPED"),
          "cancel": ("COMPLETED", "CANCELLED")}
STATE_OF = {"pass": "SUCCESS", "fail": "FAILURE", "pending": "IN_PROGRESS",
            "skipping": "SKIPPED", "cancel": "CANCELLED"}
STARTED = "2026-12-16T10:00:00Z"
DONE = "2026-12-16T10:02:00Z"
NEVER = "0001-01-01T00:00:00Z"
checks = now["checks"]


def finished(check):
    return check["bucket"] != "pending"


if args[1] == "view":
    state = now["merge_state"]
    if state is None:
        if now["mergeable"] == "CONFLICTING":
            state = "DIRTY"
        elif now["mergeable"] == "UNKNOWN":
            state = "UNKNOWN"
        elif all(check["bucket"] in ("pass", "skipping") for check in checks):
            state = "CLEAN"
        else:
            state = "UNSTABLE"
    rollup = [{"__typename": "CheckRun", "name": check["name"],
               "status": ROLLUP[check["bucket"]][0], "conclusion": ROLLUP[check["bucket"]][1],
               "detailsUrl": check["link"], "workflowName": "CI", "startedAt": STARTED,
               "completedAt": DONE if finished(check) else NEVER} for check in checks]
    record = {"number": now["number"], "headRefName": now["branch"], "headRefOid": now["head"],
              "baseRefName": "main", "isDraft": True, "state": "OPEN",
              "mergeable": now["mergeable"], "mergeStateStatus": state,
              "url": "https://git.example/team/upload/pull/%%d" %% now["number"],
              "title": "feat(upload): add the size of a file", "statusCheckRollup": rollup}
    unknown = [field for field in fields if field not in record]
    if unknown:
        leave("Unknown JSON field: %%r" %% unknown[0])
    print(json.dumps({field: record[field] for field in fields}, indent=2))
    sys.exit(0)

if now.get("checks_error"):
    leave(now["checks_error"])
if not checks:
    leave("no checks reported on the '%%s' branch" %% now["branch"])
items = [{"bucket": check["bucket"], "name": check["name"], "link": check["link"],
          "state": STATE_OF[check["bucket"]], "description": "", "event": "pull_request",
          "workflow": "CI", "startedAt": STARTED,
          "completedAt": DONE if finished(check) else NEVER} for check in checks]
unknown = [field for field in fields if field not in items[0]]
if unknown:
    leave("Unknown JSON field: %%r" %% unknown[0])
print(json.dumps([{field: item[field] for field in fields} for item in items]))
sys.exit(0)
'''

PR_NUMBER = 7
# The options that keep a run of `checks` to seconds: a wait of 4, an ask every second and a settle
# time of 2.
FAST = ("--wait", "4", "--every", "1", "--settle", "2")
# A wait far longer than the answer that a test expects, so a tool that waits for it is slow
# enough to be told from one that does not.
LONG_WAIT = 30
# The options of a run of `checks` whose host shows another head to the end: a wait of 3 seconds,
# an ask every second. The refusal comes when the wait is over, not at the first ask.
BEHIND_SECONDS = 3
BEHIND_WAIT = ("--wait", str(BEHIND_SECONDS), "--every", "1", "--settle", "2")
# The line that the stand-in leaves with when the host fails.
HOST_ERROR = "HTTP 503: the stand-in host is down (https://git.example/api/graphql)"
UNKNOWN_PR_ERROR = ("GraphQL: Could not resolve to a PullRequest with the number of 8. "
                    "(repository.pullRequest)")
# An error of gh in two lines: the tool prints one line on standard error all the same.
HOST_ERROR_FIRST = "HTTP 502: the stand-in host answered with a bad gateway"
HOST_ERROR_LINES = HOST_ERROR_FIRST + "\nTry again in a minute, or read the state of the host."
# What `gh pr checks` leaves with for a pull request with no check (evidence/04-git-and-gh-for-ship),
# in English and as a gh in another language would say it: the tool reads no message of gh.
NO_CHECKS_ENGLISH = "no checks reported on the '%s' branch" % CHANGE
NO_CHECKS_GERMAN = "keine Checks für den Branch '%s' gemeldet" % CHANGE

BUILD_LINK = "https://ci.example/team/upload/runs/101"
CHECK_LINK = "https://ci.example/team/upload/runs/102"


def build(bucket):
    """The check `build` of the host in the bucket `bucket`."""
    return {"bucket": bucket, "name": "build", "link": BUILD_LINK}


def check(bucket):
    """The check `check` of the host in the bucket `bucket`."""
    return {"bucket": bucket, "name": "check", "link": CHECK_LINK}


class ChecksCase(UnseenCase):
    """UnseenCase with the stand-in `gh` first on the path. The host holds the pull request 7 of
    `upload` at the head that the branch pushed in setUp; `self.host(...)` sets what it answers."""

    def setUp(self):
        self.gh_bin = None
        self.no_gh = False
        super().setUp()
        self.host()

    def env(self):
        env = super().env()
        if self.gh_bin is None:
            self.gh_bin = self.tmp / "gh-bin"
            self.gh_bin.mkdir()
            self.gh_state = self.tmp / "gh-state.json"
            self.gh_log = self.tmp / "gh-calls.txt"
            self.gh_start = self.tmp / "gh-start.txt"
            stand_in = self.gh_bin / "gh"
            stand_in.write_text("#!%s\n" % sys.executable + GH_STAND_IN % (
                str(self.gh_state), str(self.gh_log), str(self.gh_start)), encoding="utf-8")
            stand_in.chmod(0o755)
            self.git_bin = self.tmp / "git-bin"
            self.git_bin.mkdir()
            (self.git_bin / "git").symlink_to(shutil.which("git", path=env.get("PATH")))
        if self.no_gh:
            env["PATH"] = str(self.git_bin)
        else:
            env["PATH"] = str(self.gh_bin) + os.pathsep + env.get("PATH", "")
        return env

    def phase(self, checks=(), after=0, head=None, mergeable="MERGEABLE", merge_state=None,
              error=None, checks_error=None):
        """One answer of the host, from `after` seconds on. The head is the head of the local
        branch when not given."""
        return {"after": after, "number": PR_NUMBER, "branch": CHANGE,
                "head": head or self.head(), "mergeable": mergeable,
                "merge_state": merge_state, "checks": list(checks), "error": error,
                "checks_error": checks_error}

    def host(self, *phases):
        """What the host answers: the phases in their order; with none, no check at the head."""
        phases = list(phases) or [self.phase()]
        self.gh_state.write_text(json.dumps(phases, indent=2), encoding="utf-8")

    def checks(self, *args):
        """Run `checks` with an empty log of the calls of gh and a fresh clock of the stand-in;
        return the result and the seconds that it took."""
        self.gh_log.write_text("", encoding="utf-8")
        if self.gh_start.exists():
            self.gh_start.unlink()
        began = time.monotonic()
        done = self.ship("checks", *args)
        return done, time.monotonic() - began

    def gh_calls(self):
        return [json.loads(line) for line in lines(self.gh_log.read_text(encoding="utf-8"))]

    def check_lines(self, done):
        """The lines of standard output before the last line."""
        return lines(done.stdout)[:-1]

    def assertAnswer(self, done, last, code):
        """The last line of standard output is `last`, and the exit code is `code`."""
        out = lines(done.stdout)
        self.assertTrue(out and out[-1] == last,
                        "the last line is not %r\nexit %s\nstdout:\n%s\nstderr:\n%s"
                        % (last, done.returncode, done.stdout, done.stderr))
        self.assertEqual(done.returncode, code, msg=done.stdout + done.stderr)

    def assertCheckLine(self, done, bucket, given):
        """A line before the last holds the bucket, the name and the link of the check `given`,
        in that order."""
        want = [bucket, given["name"], given["link"]]
        found = [line.split() for line in self.check_lines(done)]
        self.assertIn(want, found, "no line `%s` before the last line\nexit %s\nstdout:\n%s\n"
                      "stderr:\n%s" % ("  ".join(want), done.returncode, done.stdout,
                                       done.stderr))

    def assertFailsNaming(self, done, text):
        """Exit 2, nothing on standard output, one line on standard error that starts with
        `ship:` and holds `text`."""
        self.assertRefused(done)
        self.assertIn(text, done.stderr, "the line does not name %r: %r" % (text, done.stderr))


class OneLineForEachCheck(ChecksCase):
    """Requirement: The ship tool reads the checks of the host (one line for each check)."""

    def test_two_checks_give_two_lines_with_bucket_name_and_link_then_the_last_line(self):
        """Scenario: One line for each check

        Fails when: with two checks on the host, `checks` prints not exactly two lines before
        its last one, a line of a check lacks its bucket, its name or its link, or the last line
        does not start with `checks:`
        """
        self.host(self.phase([build("pass"), check("pass")]))
        done, _ = self.checks(*FAST)
        out = lines(done.stdout)
        self.assertEqual(len(out), 3, "not two lines of checks and a last line:\n%s\nstderr:\n%s"
                         % (done.stdout, done.stderr))
        self.assertTrue(out[-1].startswith("checks:"), "the last line is %r" % out[-1])
        self.assertEqual(sorted(line.split() for line in out[:-1]),
                         [["pass", "build", BUILD_LINK], ["pass", "check", CHECK_LINK]],
                         done.stdout)

    def test_a_check_that_the_host_reports_at_two_asks_stands_on_one_line(self):
        """Scenario: One line for each check
        The edge: the host answers more than once while a check runs, and the check then passes.

        Fails when: the tool prints the lines of the checks at each ask of the host, so a check
        that the host reported while it ran and again when it passed stands on two lines
        """
        self.host(self.phase([build("pending"), check("pass")]),
                  self.phase([build("pass"), check("pass")], after=1.5))
        done, _ = self.checks("--wait", "8", "--every", "1", "--settle", "2")
        self.assertAnswer(done, "checks: green", 0)
        self.assertEqual(sorted(line.split() for line in self.check_lines(done)),
                         [["pass", "build", BUILD_LINK], ["pass", "check", CHECK_LINK]],
                         done.stdout)


class EveryCheckIsGreen(ChecksCase):
    """Requirement: The last line of checks gives one of five answers (green)."""

    def test_two_passed_checks_print_a_line_each_and_green_and_exit_0(self):
        """Scenario: Every check is green

        Done when of S4: with a stand-in `gh` on the path, `ship.py checks` exits 0 with
        `checks: green`.

        Fails when: with two passed checks at the head of the pull request, `checks` prints
        another last line than `checks: green`, leaves out the line `pass` of a check, or exits
        with another code than 0
        """
        self.host(self.phase([build("pass"), check("pass")]))
        done, _ = self.checks(*FAST)
        self.assertAnswer(done, "checks: green", 0)
        self.assertCheckLine(done, "pass", build("pass"))
        self.assertCheckLine(done, "pass", check("pass"))

    def test_the_pull_request_named_with_pr_is_read(self):
        """Scenario: Every check is green
        The edge: the pull request is named with `--pr 7`, not found from the current branch.

        Fails when: the tool does not give the number of `--pr` to gh as the pull request to
        read, or answers another than `checks: green` and exit 0 for the pull request 7 with two
        passed checks
        """
        self.host(self.phase([build("pass"), check("pass")]))
        done, _ = self.checks("--pr", str(PR_NUMBER), *FAST)
        self.assertAnswer(done, "checks: green", 0)
        self.assertTrue(self.gh_calls(), "the tool ran no gh")


class ASkippedCheck(ChecksCase):
    """Requirement: The last line of checks gives one of five answers (a skipped check)."""

    def test_a_passed_and_a_skipped_check_print_green_and_exit_0(self):
        """Scenario: A skipped check

        Fails when: a check that the host skipped, beside one that passed, makes the last line
        another than `checks: green` or the exit code another than 0, or its line lacks the
        bucket `skipping`
        """
        self.host(self.phase([build("pass"), check("skipping")]))
        done, _ = self.checks(*FAST)
        self.assertAnswer(done, "checks: green", 0)
        self.assertCheckLine(done, "skipping", check("skipping"))

    def test_checks_that_were_all_skipped_are_green(self):
        """Scenario: A skipped check
        The edge: every check of the host was skipped, and none passed.

        Fails when: the tool needs one passed check for `checks: green`, so a pull request whose
        every check was skipped reads as running, red or none
        """
        self.host(self.phase([build("skipping"), check("skipping")]))
        done, _ = self.checks(*FAST)
        self.assertAnswer(done, "checks: green", 0)


class ACheckIsRed(ChecksCase):
    """Requirement: The last line of checks gives one of five answers (red)."""

    def test_a_failed_check_beside_a_running_one_prints_its_line_and_red_and_exits_1(self):
        """Scenario: A check is red

        Done when of S4: with a stand-in `gh` on the path, `ship.py checks` exits 1 with
        `checks: red`.

        Fails when: with one failed check and one that still runs, `checks` prints another last
        line than `checks: red`, exits with another code than 1, or prints no line with the
        bucket `fail`, the name and the link of the failed check
        """
        self.host(self.phase([build("fail"), check("pending")]))
        done, _ = self.checks(*FAST)
        self.assertAnswer(done, "checks: red", 1)
        self.assertCheckLine(done, "fail", build("fail"))

    def test_the_tool_leaves_at_the_failure_without_waiting_for_the_running_check(self):
        """Scenario: A check is red
        The edge: the wait is far longer than the first answer of the host.

        Fails when: the tool waits for the check that still runs, up to the end of `--wait`,
        before it answers `checks: red` for a check that failed at the first ask
        """
        self.host(self.phase([build("fail"), check("pending")]))
        done, took = self.checks("--wait", str(LONG_WAIT), "--every", "1", "--settle", "2")
        self.assertAnswer(done, "checks: red", 1)
        self.assertLess(took, LONG_WAIT / 2, "the tool took %.1f seconds" % took)

    def test_a_check_that_fails_at_a_later_ask_ends_the_wait_with_red(self):
        """Scenario: A check is red
        The edge: both checks run at the first ask, and one fails a second later.

        Fails when: the tool reads the buckets only once, or waits for the whole `--wait` after
        a check failed, so a failure at a later ask gives running, or red only after the wait
        """
        self.host(self.phase([build("pending"), check("pending")]),
                  self.phase([build("fail"), check("pending")], after=1.5))
        done, took = self.checks("--wait", str(LONG_WAIT), "--every", "1", "--settle", "2")
        self.assertAnswer(done, "checks: red", 1)
        self.assertCheckLine(done, "fail", build("fail"))
        self.assertLess(took, LONG_WAIT / 2, "the tool took %.1f seconds" % took)

    def test_a_failed_check_beside_a_passed_one_is_red(self):
        """Scenario: A check is red
        The edge: the other check passed and does not run.

        Fails when: the tool counts the passed checks against the failed one, so one failed and
        one passed check give `checks: green` or exit 0
        """
        self.host(self.phase([build("fail"), check("pass")]))
        done, _ = self.checks(*FAST)
        self.assertAnswer(done, "checks: red", 1)


class TheHostReportsNoCheck(ChecksCase):
    """Requirement: The last line of checks gives one of five answers (none)."""

    def test_no_check_for_the_settle_time_prints_only_none_and_exits_0(self):
        """Scenario: The host reports no check

        Done when of S4: with a stand-in `gh` on the path, `ship.py checks` exits 0 with
        `checks: none`.

        Fails when: with no check on the host during the settle time, `checks` prints another
        line than the one line `checks: none`, or exits with another code than 0
        """
        self.host(self.phase([]))
        done, _ = self.checks(*FAST)
        self.assertEqual(lines(done.stdout), ["checks: none"],
                         "stdout:\n%s\nstderr:\n%s" % (done.stdout, done.stderr))
        self.assertEqual(done.returncode, 0, msg=done.stdout + done.stderr)

    def test_a_check_that_the_host_lists_before_the_settle_time_is_over_is_read(self):
        """Scenario: The host reports no check
        The edge inside the settle time: the host lists its checks a second and a half after
        the first ask, and the settle time is 5 seconds.

        Fails when: the tool answers `checks: none` at the first ask that lists no check, not
        after `--settle` seconds, so checks that the host lists soon after a push are never read
        """
        self.host(self.phase([]), self.phase([build("pass"), check("pass")], after=1.5))
        done, _ = self.checks("--wait", "10", "--every", "1", "--settle", "5")
        self.assertAnswer(done, "checks: green", 0)

    def test_none_comes_at_the_end_of_the_settle_time_and_not_of_the_wait(self):
        """Scenario: The host reports no check
        The edge past the settle time: no check for 2 seconds, with a wait of 30.

        Fails when: the tool waits for the whole `--wait` before it answers `checks: none`, or
        reads a host that lists no check as one whose checks still run
        """
        self.host(self.phase([]))
        done, took = self.checks("--wait", str(LONG_WAIT), "--every", "1", "--settle", "2")
        self.assertAnswer(done, "checks: none", 0)
        self.assertLess(took, LONG_WAIT / 2, "the tool took %.1f seconds" % took)

    def test_no_check_in_the_count_of_gh_pr_view_is_none_whatever_gh_pr_checks_says(self):
        """Scenario: The host reports no check
        The edge of the count of the checks at zero: `gh pr view` lists no check in
        `statusCheckRollup`, and `gh pr checks` leaves with exit 1 and a text in another
        language than English, as a gh with another language would.

        Fails when: the tool tells no check from a failure of gh by the English text `no checks
        reported` of `gh pr checks` and not by the count of the checks that `gh pr view` gives,
        so a host with no check whose gh speaks German gives exit 2 in place of `checks: none`
        after the settle time
        """
        self.host(self.phase([], checks_error=NO_CHECKS_GERMAN))
        done, took = self.checks("--wait", "4", "--every", "1", "--settle", "2")
        self.assertAnswer(done, "checks: none", 0)
        self.assertGreaterEqual(took, 2, "`checks: none` came after %.1f seconds, before the "
                                "settle time of 2 was over" % took)


class TheWaitIsShorterThanTheSettleTime(ChecksCase):
    """Requirement: The wait bounds the settle time. When the wait is over before the settle
    time and the host has listed no check, `checks` prints `checks: running` and exits 3; it
    prints `checks: none` only when the host listed no check for the whole settle time."""

    def test_no_check_when_a_short_wait_is_over_gives_running_and_not_none(self):
        """Scenario: The wait is shorter than the settle time
        `--wait 1` with no check on the host; the settle time is 8 seconds (the scenario names
        4; 8 leaves room for a machine under load between the end of the wait and the end of
        the settle time).

        Fails when: with a `--wait` shorter than `--settle` and no check on the host, `checks`
        answers `checks: none` when the wait is over, though the host has not listed no check
        for the whole settle time, or keeps asking past the wait until the settle time is over,
        in place of `checks: running` and exit 3 when the wait is over
        """
        self.host(self.phase([]))
        done, took = self.checks("--wait", "1", "--every", "1", "--settle", "8")
        self.assertNotIn("checks: none", done.stdout)
        self.assertAnswer(done, "checks: running", 3)
        self.assertGreaterEqual(took, 1, "the answer came after %.1f seconds, before the wait "
                                "of 1 was over" % took)
        self.assertLess(took, 8, "the answer came after %.1f seconds, at the end of the settle "
                        "time of 8 and not of the wait of 1" % took)


class TheChecksStillRunAfterTheWait(ChecksCase):
    """Requirement: The last line of checks gives one of five answers (running)."""

    def test_a_check_that_runs_to_the_end_of_the_wait_prints_running_and_exits_3(self):
        """Scenario: The checks still run after the wait

        Done when of S4: with a stand-in `gh` on the path, `ship.py checks` exits 3 with
        `checks: running`.

        Fails when: with a check that still runs when the wait of 2 seconds is over, `checks`
        prints another last line than `checks: running`, exits with another code than 3, or
        prints no line with the bucket `pending` for that check
        """
        self.host(self.phase([build("pending"), check("pass")]))
        done, _ = self.checks("--wait", "2", "--every", "1", "--settle", "1")
        self.assertAnswer(done, "checks: running", 3)
        self.assertCheckLine(done, "pending", build("pending"))

    def test_a_check_that_passes_before_the_wait_is_over_is_green(self):
        """Scenario: The checks still run after the wait
        The edge inside the wait: the running check passes a second and a half after the first
        ask, and the wait is 8 seconds.

        Fails when: the tool answers `checks: running` at the first ask that finds a running
        check, not asking the host again every `--every` seconds up to `--wait`
        """
        self.host(self.phase([build("pending"), check("pass")]),
                  self.phase([build("pass"), check("pass")], after=1.5))
        done, _ = self.checks("--wait", "8", "--every", "1", "--settle", "2")
        self.assertAnswer(done, "checks: green", 0)


class ACancelledCheck(ChecksCase):
    """Requirement: The last line of checks gives one of five answers (a cancelled check)."""

    def test_a_check_cancelled_to_the_end_of_the_wait_is_running_and_not_red(self):
        """Scenario: A cancelled check

        Fails when: a check that stays cancelled until the wait is over, beside a passed one,
        gives `checks: red` or another last line than `checks: running`, another exit code than
        3, or no line with the bucket `cancel`
        """
        self.host(self.phase([build("cancel"), check("pass")]))
        done, _ = self.checks("--wait", "2", "--every", "1", "--settle", "1")
        self.assertNotIn("checks: red", done.stdout)
        self.assertAnswer(done, "checks: running", 3)
        self.assertCheckLine(done, "cancel", build("cancel"))

    def test_a_cancelled_check_that_passes_on_a_rerun_before_the_wait_is_over_is_green(self):
        """Scenario: A cancelled check
        The edge: the check does not stay cancelled; it runs again and passes within the wait.

        Fails when: the tool takes a cancelled check for an end, as a failure or as a pass,
        and stops asking, so a check that ran again and passed within the wait is not green
        """
        self.host(self.phase([build("cancel"), check("pass")]),
                  self.phase([build("pass"), check("pass")], after=1.5))
        done, _ = self.checks("--wait", "8", "--every", "1", "--settle", "2")
        self.assertAnswer(done, "checks: green", 0)

    def test_a_cancelled_check_beside_a_failed_one_is_red(self):
        """Scenario: A cancelled check
        The edge: the host reports a cancelled check and a failed one.

        Fails when: a cancelled check hides a failed one, so a cancelled and a failed check give
        `checks: running` or exit 3 in place of `checks: red` and exit 1
        """
        self.host(self.phase([build("cancel"), check("fail")]))
        done, _ = self.checks(*FAST)
        self.assertAnswer(done, "checks: red", 1)


class TheHostSaysThatThePullRequestDoesNotMerge(ChecksCase):
    """Requirement: The last line of checks gives one of five answers (conflict). A pull request
    with a conflict shows no check (evidence/04-git-and-gh-for-ship/README.md)."""

    def test_a_conflicting_pull_request_prints_conflict_and_exits_1(self):
        """Scenario: The host says that the pull request does not merge

        Done when of S4: with a stand-in `gh` on the path, `ship.py checks` exits 1 with
        `checks: conflict`.

        Fails when: with `mergeable` `CONFLICTING` and no check on the host, `checks` prints
        another last line than `checks: conflict`, such as `checks: none`, or exits with another
        code than 1
        """
        self.host(self.phase([], mergeable="CONFLICTING"))
        done, _ = self.checks("--wait", "20", "--every", "1", "--settle", "20")
        self.assertAnswer(done, "checks: conflict", 1)

    def test_a_merge_state_that_the_host_has_not_worked_out_is_no_conflict(self):
        """Scenario: The host says that the pull request does not merge
        The edge: `mergeable` is `UNKNOWN`, which says neither that it merges nor that it does
        not.

        Fails when: the tool reads every `mergeable` but `MERGEABLE` as a conflict, so a pull
        request whose merge state the host has not worked out yet, with two passed checks, gives
        `checks: conflict`
        """
        self.host(self.phase([build("pass"), check("pass")], mergeable="UNKNOWN"))
        done, _ = self.checks(*FAST)
        self.assertAnswer(done, "checks: green", 0)

    def test_a_branch_that_is_only_behind_the_default_branch_is_no_conflict(self):
        """Scenario: The host says that the pull request does not merge
        The edge: `mergeStateStatus` is `BEHIND` and `mergeable` is `MERGEABLE`.

        Fails when: the tool reads the merge state `BEHIND`, a branch that is only behind the
        default branch, as a conflict, so two passed checks give `checks: conflict`
        """
        self.host(self.phase([build("pass"), check("pass")], merge_state="BEHIND"))
        done, _ = self.checks(*FAST)
        self.assertAnswer(done, "checks: green", 0)


class ThePullRequestIsBehindTheBranch(ChecksCase):
    """Requirement: The ship tool waits for the host to show the pushed head. While the host shows
    another head for the pull request than the head of the local branch, `checks` keeps asking
    every `--every` seconds; when the host still shows another head after `--wait` seconds, it
    exits 2 and says that the branch is not pushed. Each test first runs a call that the tool
    takes, with the host at the head of the local branch. The stand-in shows a head per phase, so
    a head that changes between two phases is two phases with two heads."""

    def test_a_local_commit_that_is_not_pushed_exits_2_and_says_not_pushed(self):
        """Scenario: The pull request is behind the branch

        Done when of S4: `ship.py checks` exits 2 when the pull request is not at the head of
        the branch.

        Fails when: with a commit on the local branch after the head that the host still holds
        when the wait of 3 seconds is over, `checks` answers from the checks of the old head,
        exits with another code than 2, prints on standard output, prints not one line on
        standard error that starts with `ship:` and says that the branch is not pushed, or
        refuses before the wait is over, while it answers green at the head
        """
        pushed = self.head()
        self.host(self.phase([build("pass"), check("pass")]))
        self.assertAnswer(self.checks(*FAST)[0], "checks: green", 0)
        self.append(SOURCE, "# A line that is not pushed.", "fix(upload): mend the size")
        self.host(self.phase([build("pass"), check("pass")], head=pushed))
        done, took = self.checks(*BEHIND_WAIT)
        self.assertFailsNaming(done, "not pushed")
        self.assertGreaterEqual(took, BEHIND_SECONDS, "the refusal came after %.1f seconds, "
                                "before the wait of %d was over" % (took, BEHIND_SECONDS))
        self.assertLess(took, LONG_WAIT / 2, "the tool took %.1f seconds" % took)

    def test_a_head_on_the_host_that_the_local_branch_does_not_hold_exits_2(self):
        """Scenario: The pull request is behind the branch
        The edge: the host holds a commit after the local head, so the two heads differ the
        other way, until the wait of 3 seconds is over.

        Fails when: the tool refuses only a local head that is ahead of the pull request, so a
        pull request whose head the local branch does not hold is answered from its checks, or
        the tool refuses that pull request at the first ask and not when the wait is over
        """
        self.host(self.phase([build("pass"), check("pass")]))
        self.assertAnswer(self.checks(*FAST)[0], "checks: green", 0)
        ahead = self.append(SOURCE, "# A line of the host only.", "fix(upload): mend the size")
        self.git("reset", "-q", "--hard", "HEAD~1")
        self.host(self.phase([build("pass"), check("pass")], head=ahead))
        done, took = self.checks(*BEHIND_WAIT)
        self.assertRefused(done)
        self.assertGreaterEqual(took, BEHIND_SECONDS, "the refusal came after %.1f seconds, "
                                "before the wait of %d was over" % (took, BEHIND_SECONDS))


class TheHostShowsThePushedHeadAMomentLater(ChecksCase):
    """Requirement: The ship tool waits for the host to show the pushed head (the head that comes
    within the wait)."""

    def test_the_old_head_at_the_first_ask_and_the_pushed_head_later_is_green(self):
        """Scenario: The host shows the pushed head a moment later
        The host shows the head before the last push at the first ask, and the head of the
        local branch with two passed checks a second and a half later, within a wait of 8.

        Fails when: `checks` refuses at the first ask that shows an older head than the head of
        the local branch, and does not ask again within the wait, so a host that shows the
        pushed head a moment after the push gives exit 2 in place of `checks: green` and exit 0
        """
        pushed = self.head()
        new = self.append(SOURCE, "# A line just pushed.", "fix(upload): mend the size")
        self.host(self.phase([build("pass"), check("pass")], head=pushed),
                  self.phase([build("pass"), check("pass")], head=new, after=1.5))
        done, _ = self.checks("--wait", "8", "--every", "1", "--settle", "2")
        self.assertAnswer(done, "checks: green", 0)
        self.assertEqual(done.stderr, "", msg=done.stderr)

    def test_the_pushed_head_with_a_failed_check_later_is_red_from_that_head(self):
        """Scenario: The host shows the pushed head a moment later
        The edge: the old head showed passed checks, and the pushed head that comes a second
        and a half later shows a failed one.

        Fails when: the tool answers from the checks of the old head that the host showed at
        the first ask, so the pushed head with a failed check gives `checks: green`, or the
        tool refuses in place of `checks: red` and exit 1
        """
        pushed = self.head()
        new = self.append(SOURCE, "# A line just pushed.", "fix(upload): mend the size")
        self.host(self.phase([build("pass"), check("pass")], head=pushed),
                  self.phase([build("fail"), check("pass")], head=new, after=1.5))
        done, _ = self.checks("--wait", "8", "--every", "1", "--settle", "2")
        self.assertAnswer(done, "checks: red", 1)
        self.assertCheckLine(done, "fail", build("fail"))

    def test_the_settle_time_counts_from_the_ask_that_shows_the_pushed_head(self):
        """Scenario: The pushed head shows late
        The host shows the head before the last push for 3 seconds, longer than the settle time
        of 2, and then the head of the local branch with no check; the wait is 12. The answer
        can come no sooner than 3 + 2 = 5 seconds after the first ask, and only later on a
        slow machine.

        Fails when: `checks` counts the settle time from the start of the call and not from the
        first ask that shows the head of the local branch, so it prints `checks: none` at the
        first ask that shows the pushed head, before the host has had the whole settle time to
        list a check of that head
        """
        pushed = self.head()
        new = self.append(SOURCE, "# A line just pushed.", "fix(upload): mend the size")
        self.host(self.phase([], head=pushed), self.phase([], head=new, after=3))
        done, took = self.checks("--wait", "12", "--every", "1", "--settle", "2")
        self.assertAnswer(done, "checks: none", 0)
        self.assertGreaterEqual(took, 5, "`checks: none` came after %.1f seconds, before the "
                                "settle time of 2 was over since the pushed head showed at 3"
                                % took)
        self.assertLess(took, 12, "the answer came after %.1f seconds, not before the wait of "
                        "12 was over" % took)


class AWaitValueThatCannotWork(ChecksCase):
    """Requirement: The ship tool refuses a wait value that cannot work: a value of `--every`
    under one second, and a value of `--wait`, `--every` or `--settle` that is no whole number of
    seconds, refused with exit 2 before the tool asks the host. The log of the stand-in shows
    each call of gh. Each test first runs a call that the tool takes, with `--every 1`."""

    def assertAsksTheHostNothing(self, done):
        self.assertRefused(done)
        self.assertEqual(self.gh_calls(), [], "gh ran for a refused wait value")

    def test_every_0_is_refused_and_asks_the_host_nothing_while_every_1_is_taken(self):
        """Scenario: No pause between two asks
        The edges: `--every 0`, the first value out of the rule, and `--every 1`, the last
        value still in it.

        Fails when: `checks --every 0` is taken, so the tool would ask the host with no pause,
        or is refused with another code than 2, a line on standard output or not one line on
        standard error that starts with `ship:`, or the tool runs gh before it refuses, while
        `checks --every 1` asks the host and is taken
        """
        self.host(self.phase([build("pass"), check("pass")]))
        self.assertAnswer(self.checks("--wait", "4", "--every", "1", "--settle", "2")[0],
                          "checks: green", 0)
        self.assertTrue(self.gh_calls(), "the taken call ran no gh, so the log shows nothing")
        done, _ = self.checks("--wait", "4", "--every", "0", "--settle", "2")
        self.assertAsksTheHostNothing(done)

    def test_wait_1_5_is_refused_and_asks_the_host_nothing(self):
        """Scenario: A wait value that is no whole number

        Fails when: `checks --wait 1.5` is taken, rounded or cut to a whole number, or refused
        with another code than 2, a line on standard output or not one line on standard error
        that starts with `ship:`, or the tool runs gh before it refuses
        """
        self.host(self.phase([build("pass"), check("pass")]))
        self.assertAnswer(self.checks(*FAST)[0], "checks: green", 0)
        done, _ = self.checks("--wait", "1.5", "--every", "1", "--settle", "2")
        self.assertAsksTheHostNothing(done)

    def test_each_wait_value_that_is_no_whole_number_is_refused_for_each_option(self):
        """Scenario: A wait value that is no whole number
        The edge: each of `--wait`, `--every` and `--settle`, with values that are no whole
        number, though some of them hold digits.

        Fails when: the tool takes, or runs gh with, a `--wait`, `--every` or `--settle` that is
        a fraction, a word, an empty value, two numbers, a hexadecimal number, a number with an
        underscore or a number in the form of a power of ten, as a check by `int()` or
        `float()` of Python would take some of them
        """
        self.host(self.phase([build("pass"), check("pass")]))
        self.assertAnswer(self.checks(*FAST)[0], "checks: green", 0)
        given = {"--wait": "4", "--every": "1", "--settle": "2"}
        for option in ("--wait", "--every", "--settle"):
            for value in ("1.5", "two", "", "2 3", "0x2", "1_0", "1e1"):
                with self.subTest(option=option, value=value):
                    args = ["%s=%s" % (name, value if name == option else given[name])
                            for name in ("--wait", "--every", "--settle")]
                    done, _ = self.checks(*args)
                    self.assertAsksTheHostNothing(done)


class TheHostProgramFails(ChecksCase):
    """Requirement: The ship tool answers by its exit code (a failure of `gh`). Each test first
    runs a call that the tool takes."""

    def test_gh_that_leaves_with_an_error_gives_exit_2_with_its_error_in_the_line(self):
        """Scenario: The host program fails

        Fails when: with gh that leaves with exit 1 and an error at each call, `checks` exits
        with another code than 2, prints on standard output, or prints not one line on standard
        error that starts with `ship:` and holds the error of gh, while it answers green when gh
        answers
        """
        self.host(self.phase([build("pass"), check("pass")]))
        self.assertAnswer(self.checks(*FAST)[0], "checks: green", 0)
        self.host(self.phase([build("pass"), check("pass")], error=HOST_ERROR))
        done, _ = self.checks(*FAST)
        self.assertFailsNaming(done, HOST_ERROR)

    def test_gh_that_fails_while_the_tool_waits_gives_exit_2(self):
        """Scenario: The host program fails
        The edge: gh answers at the first ask, with a check that runs, and fails a second and a
        half later.

        Fails when: the tool reads a failure of gh during the wait as a check that still runs,
        or as no check, so it exits 3 or 0 in place of 2 with the error of gh
        """
        self.host(self.phase([build("pending"), check("pass")]),
                  self.phase([build("pending"), check("pass")], after=1.5, error=HOST_ERROR))
        done, _ = self.checks("--wait", "8", "--every", "1", "--settle", "2")
        self.assertFailsNaming(done, HOST_ERROR)

    def test_a_pull_request_number_that_the_host_does_not_know_gives_exit_2(self):
        """Scenario: The host program fails
        The edge: `--pr 8`, a whole number that names no pull request of the host, beside the
        pull request 7 that it holds.

        Fails when: the tool answers for the pull request of the current branch in place of the
        one of `--pr`, or reads the error of gh for an unknown pull request as no check, so
        `checks --pr 8` exits 0 in place of 2 with the error of gh
        """
        self.host(self.phase([build("pass"), check("pass")]))
        self.assertAnswer(self.checks("--pr", str(PR_NUMBER), *FAST)[0], "checks: green", 0)
        done, _ = self.checks("--pr", "8", *FAST)
        self.assertFailsNaming(done, UNKNOWN_PR_ERROR)

    def test_an_error_of_gh_pr_checks_with_a_check_in_the_count_is_a_failure_and_never_none(self):
        """Scenario: The host program fails
        The edge of the count of the checks first above zero: `gh pr view` lists one passed
        check in `statusCheckRollup`, and `gh pr checks` leaves with exit 1 and the English text
        that gh gives for a pull request with no check.

        Fails when: the tool reads the text `no checks reported` of `gh pr checks` as no check
        and not the count of the checks that `gh pr view` gives, so an error of `gh pr checks`
        for a pull request with a check gives `checks: none` and exit 0 in place of exit 2 with
        the error of gh
        """
        self.host(self.phase([build("pass")]))
        self.assertAnswer(self.checks(*FAST)[0], "checks: green", 0)
        self.host(self.phase([build("pass")], checks_error=NO_CHECKS_ENGLISH))
        done, _ = self.checks(*FAST)
        self.assertNotIn("checks: none", done.stdout)
        self.assertFailsNaming(done, NO_CHECKS_ENGLISH)

    def test_an_error_of_gh_pr_view_in_two_lines_gives_one_line_on_standard_error(self):
        """Scenario: The host program fails
        The edge of an error of gh that holds more than one line: gh leaves with exit 1 and two
        lines on standard error at each call.

        Fails when: the tool passes the whole standard error of gh into its refusal, so an error
        of gh in two lines gives two lines on standard error in place of one line that starts
        with `ship:` and names the first line of the error of gh, or the tool exits with another
        code than 2 or prints on standard output
        """
        self.host(self.phase([build("pass"), check("pass")]))
        self.assertAnswer(self.checks(*FAST)[0], "checks: green", 0)
        self.host(self.phase([build("pass"), check("pass")], error=HOST_ERROR_LINES))
        done, _ = self.checks(*FAST)
        self.assertFailsNaming(done, HOST_ERROR_FIRST)

    def test_an_error_of_gh_pr_checks_in_two_lines_gives_one_line_on_standard_error(self):
        """Scenario: The host program fails
        The edge of the second call of gh: `gh pr view` answers with a check in its count, and
        `gh pr checks` alone leaves with exit 1 and two lines on standard error.

        Fails when: the tool passes the whole standard error of `gh pr checks` into its refusal,
        so it prints two lines on standard error in place of one line that starts with `ship:`
        and names the first line of the error of gh, or reads the error as no check
        """
        self.host(self.phase([build("pass"), check("pass")]))
        self.assertAnswer(self.checks(*FAST)[0], "checks: green", 0)
        self.host(self.phase([build("pass"), check("pass")], checks_error=HOST_ERROR_LINES))
        done, _ = self.checks(*FAST)
        self.assertFailsNaming(done, HOST_ERROR_FIRST)


class AHostThatTheToolCannotAsk(ChecksCase):
    """Requirement: Ship stops when the checks do not finish or cannot be read. The share of the
    ship tool: with no `gh` on the path, `checks` exits 2 with one line (the interface sheet, `gh`
    is missing). What Ship then says and asks is skill text."""

    def test_no_gh_on_the_path_gives_exit_2_with_one_line_that_names_gh(self):
        """Scenario: A host that the tool cannot ask

        Fails when: with no program `gh` on the path, `checks` crashes with a trace, exits with
        another code than 2, prints on standard output, or prints not one line on standard error
        that starts with `ship:` and names gh, while it answers green with the stand-in on the
        path
        """
        self.host(self.phase([build("pass"), check("pass")]))
        self.assertAnswer(self.checks(*FAST)[0], "checks: green", 0)
        self.no_gh = True
        done, _ = self.checks(*FAST)
        self.assertFailsNaming(done, "gh")


class AFailureOfGitInSeveralLinesWhileTheChecksAreRead(ChecksCase):
    """Requirement: The ship tool answers by its exit code (a failure of git in `checks`). Git is
    real. The test first runs a call that the tool takes, and first shows that git itself fails in
    more than one line."""

    def test_checks_on_a_branch_with_no_commit_prints_one_line(self):
        """Scenario: A refusal
        The edge of `checks`: the current branch holds no commit yet, so git cannot name the
        head of the local branch and says so in three lines on standard error.

        Fails when: `checks` passes the whole standard error of git into its refusal, so a head
        that git cannot name gives three lines on standard error in place of one line that
        starts with `ship:`, or the tool exits with another code than 2 or prints on standard
        output
        """
        pushed = self.head()
        self.host(self.phase([build("pass"), check("pass")]))
        self.assertAnswer(self.checks(*FAST)[0], "checks: green", 0)
        self.git("checkout", "-q", "--orphan", "no-commit-yet")
        self.host(self.phase([build("pass"), check("pass")], head=pushed))
        several_lines_of_git(self, "rev-parse", "HEAD")
        done, _ = self.checks(*FAST)
        self.assertRefused(done)


class APullRequestThatIsNoNumber(ChecksCase):
    """Requirement: The ship tool refuses a name that git or gh could read as an option. The log
    of the stand-in shows each call of gh. Each test first runs a call that the tool takes."""

    def assertReachedNoGh(self, done):
        self.assertRefused(done)
        self.assertEqual(self.gh_calls(), [], "gh ran for a refused --pr")

    def test_pr_web_is_refused_and_runs_no_gh(self):
        """Scenario: A pull request that is no number

        Fails when: `checks --pr=--web` is not refused with exit 2 and one line on standard
        error, or the tool runs gh before it refuses, while `checks --pr 7` runs gh and is taken
        """
        self.host(self.phase([build("pass"), check("pass")]))
        self.assertAnswer(self.checks("--pr", str(PR_NUMBER), *FAST)[0], "checks: green", 0)
        self.assertTrue(self.gh_calls(), "the taken call ran no gh, so the log shows nothing")
        done, _ = self.checks("--pr=--web", *FAST)
        self.assertReachedNoGh(done)

    def test_each_value_of_pr_that_is_no_whole_number_is_refused_and_runs_no_gh(self):
        """Scenario: A pull request that is no number
        The edge: values that are no whole number, though some of them hold digits.

        Fails when: the tool takes, or runs gh with, a `--pr` that is a negative number, a
        fraction, a word, an empty value, two numbers, a hexadecimal number or a number with an
        underscore, as a check by `int()` of Python would take some of them
        """
        self.host(self.phase([build("pass"), check("pass")]))
        self.assertAnswer(self.checks("--pr", str(PR_NUMBER), *FAST)[0], "checks: green", 0)
        for value in ("-7", "7.5", "seven", "", "7 8", "0x7", "7_0"):
            with self.subTest(pr=value):
                done, _ = self.checks("--pr=" + value, *FAST)
                self.assertReachedNoGh(done)


# ---------------------------------------------------------------------------
# Slice S5: the command `merge`
# ---------------------------------------------------------------------------

# A line that the default branch adds to the guide, a file that the working branch does not change.
MAIN_GUIDE_LINE = "A line of the guide on main, after the branch."
# The line 3 of the guide as the working branch and as the default branch change it, so a merge of
# the two conflicts in the guide too.
GUIDE_LINE_3 = "Run `upload --dry-run` to see what would be uploaded."
BRANCH_GUIDE_LINE_3 = "Run `upload --dry-run <name>` to see what one file would upload."
MAIN_GUIDE_LINE_3 = "Run `upload --check` to see what would be uploaded."
# A branch that neither the repo nor its remote holds, and two that only one of them holds.
NO_BRANCH = "no-such-branch"
REMOTE_ONLY_BRANCH = "release"
LOCAL_ONLY_BRANCH = "trunk"
# The changes of the owner that stand in the repo while the tool runs: a stash entry, an unstaged
# change of the README (which the default branch changes too), a staged change of the guide and an
# untracked file.
STASHED_LINE = "A line of the guide that the owner stashed."
UNSTAGED_LINE = "A line of the README in the working tree, not staged."
STAGED_LINE = "A line of the guide in the index, not committed."
UNTRACKED_FILE = "notes.txt"


class MergeCase(UnseenCase):
    """UnseenCase with a second clone `other` of the bare remote, made on the first use. A commit
    that a test pushes from it stands on the remote and in no branch and no remote-tracking branch
    of the repo, until the repo fetches."""

    def setUp(self):
        self.other = None
        super().setUp()

    def merge_test(self, base=BASE, cwd=None):
        return self.ship("merge", "--base", base, cwd=cwd)

    def git_at(self, path, *args):
        done = subprocess.run(["git", *args], cwd=path, env=self.env(), capture_output=True,
                              text=True, check=True)
        return done.stdout

    def in_other(self, *args):
        if self.other is None:
            self.other = self.tmp / "other"
            self.git_at(self.tmp, "clone", "-q", "-b", BASE, str(self.origin), str(self.other))
        return self.git_at(self.other, *args)

    def remote_commit(self, rel, text, branch=BASE):
        """A commit that writes `rel` on `branch` of the remote, pushed from the second clone;
        `branch` starts at the tip of `main` when the remote does not hold it. Return the
        commit."""
        held = self.in_other("ls-remote", "--heads", "origin", branch).strip()
        self.in_other("fetch", "-q", "origin")
        self.in_other("checkout", "-q", "-B", branch, "origin/%s" % (branch if held else BASE))
        path = self.other / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        self.in_other("add", "-A")
        self.in_other("commit", "-q", "-m", "a commit on %s of the remote" % branch)
        self.in_other("push", "-q", "origin", branch)
        return self.in_other("rev-parse", "HEAD").strip()

    def assertNotFetched(self, commit):
        """No branch and no remote-tracking branch of the repo holds `commit`: the repo has not
        even fetched it."""
        found = subprocess.run(["git", "cat-file", "-e", "%s^{commit}" % commit], cwd=self.repo,
                               env=self.env(), capture_output=True, text=True)
        self.assertNotEqual(found.returncode, 0, "the repo already holds the commit of the remote")

    def push_main(self):
        self.git("push", "-q", "origin", BASE)

    def assertClean(self, done, behind):
        """Exit 0 and the one line `merge: clean, behind <behind>`."""
        self.assertEqual(lines(done.stdout), ["merge: clean, behind %d" % behind],
                         "exit %s\nstdout:\n%s\nstderr:\n%s"
                         % (done.returncode, done.stdout, done.stderr))
        self.assertEqual(done.returncode, 0, msg=done.stdout + done.stderr)

    def assertConflict(self, done, *paths):
        """Exit 1, the line `merge: conflict`, then the path of each file of `paths`, one on a
        line, each once."""
        out = lines(done.stdout)
        self.assertEqual(out[:1], ["merge: conflict"], "exit %s\nstdout:\n%s\nstderr:\n%s"
                         % (done.returncode, done.stdout, done.stderr))
        self.assertEqual(sorted(out[1:]), sorted(paths), msg=done.stdout + done.stderr)
        self.assertEqual(done.returncode, 1, msg=done.stdout + done.stderr)

    def state(self):
        """What the tool must leave as it was: the files of the working tree, `git status`, the
        index, the head and its branch, the local branches, the stash, a merge in progress, and
        the branches of the remote."""
        merging = subprocess.run(["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"],
                                 cwd=self.repo, env=self.env(), capture_output=True, text=True)
        return {
            "the files of the working tree": self.tree_files(),
            "git status": self.status(),
            "the index": self.git("ls-files", "--stage"),
            "the staged diff": self.git("diff", "--cached", "--no-color"),
            "the head": self.head(),
            "the branch of the head": self.git("symbolic-ref", "-q", "HEAD"),
            "the local branches": self.git("for-each-ref", "--format=%(refname) %(objectname)",
                                           "refs/heads"),
            "the stash": self.git("stash", "list", "--format=%H %gs"),
            "a merge in progress": merging.returncode == 0,
            "the branches of the remote": self.git_at(self.origin, "for-each-ref",
                                                      "--format=%(refname) %(objectname)"),
        }

    def assertSameState(self, before):
        after = self.state()
        for key, value in before.items():
            self.assertEqual(after[key], value, "the tool changed %s" % key)


class TheBranchMergesCleanly(MergeCase):
    """Requirement: The ship tool tests a merge and writes nothing (a branch that holds the tip of
    the default branch). The branch `fresh` leaves `main` at its tip, on the repo and on the
    remote, and changes the guide."""

    def fresh_branch(self):
        self.git("checkout", "-q", "-b", "fresh", BASE)
        self.append(GUIDE_FILE, "Run `upload --size <name>`.", "docs(upload): name the size")

    def test_a_branch_that_left_the_tip_of_main_prints_clean_behind_0(self):
        """Scenario: The branch merges cleanly

        Fails when: for a branch that holds the tip of the default branch on the repo and on the
        remote, `merge` prints another line than `merge: clean, behind 0`, another count than 0,
        or exits with another code than 0
        """
        self.fresh_branch()
        self.assertClean(self.merge_test(), 0)

    def test_merge_answers_from_a_folder_below_the_root(self):
        """Scenario: The branch merges cleanly
        The edge: the tool runs from the folder `src/` of the repo, as the interface sheet lets
        it.

        Fails when: `merge` reads the folder that it runs from as the root of the repo, so it
        refuses or answers otherwise from `src/` than from the root
        """
        self.fresh_branch()
        self.assertClean(self.merge_test(cwd=self.repo / "src"), 0)


class TheBranchIsOnlyBehind(MergeCase):
    """Requirement: The ship tool tests a merge and writes nothing (a branch that is behind). In
    the fixture, `main` already holds one commit after the branch left it, the line of the
    README."""

    def test_two_commits_of_main_on_other_files_print_clean_behind_2(self):
        """Scenario: The branch is only behind

        Fails when: the default branch gained two commits on the README and the guide, which the
        branch does not change, and `merge` prints another count than 2, a conflict, or exits
        with another code than 0
        """
        self.main_commit(GUIDE_FILE, self.read(GUIDE_FILE) + MAIN_GUIDE_LINE + "\n",
                         "docs: add a line to the guide on main")
        self.push_main()
        self.assertClean(self.merge_test(), 2)

    def test_a_branch_that_is_behind_is_not_merged_by_the_tool(self):
        """Scenario: The branch is only behind
        The tool half of `Ship pushes without a merge`: the test of the merge merges nothing into
        the working branch.

        Fails when: `merge` merges the default branch into the working branch, or moves it to
        another commit, so its head or its file of the default branch changes
        """
        head = self.head()
        self.main_commit(GUIDE_FILE, self.read(GUIDE_FILE) + MAIN_GUIDE_LINE + "\n",
                         "docs: add a line to the guide on main")
        self.push_main()
        self.assertClean(self.merge_test(), 2)
        self.assertEqual(self.head(), head, "the head of the working branch moved")
        self.assertNotIn(MAIN_GUIDE_LINE, self.read(GUIDE_FILE))

    def test_a_commit_that_only_the_remote_holds_is_counted(self):
        """Scenario: The branch is only behind
        The edge: the second commit of the default branch stands on the remote alone, not in the
        local `main` and not in `origin/main` of the repo.

        Fails when: `merge` counts the commits of the local default branch or of its
        remote-tracking branch as it stood before the call, with no fetch, so it prints
        `behind 1`
        """
        commit = self.remote_commit(GUIDE_FILE, GUIDE + MAIN_GUIDE_LINE + "\n")
        self.assertNotFetched(commit)
        self.assertClean(self.merge_test(), 2)

    def test_a_repo_with_no_remote_tests_its_local_default_branch(self):
        """Scenario: The branch is only behind
        The edge: a repo with no remote `origin`, where the tool fetches nothing.

        Fails when: `merge` refuses or fails in a repo that has no remote `origin`, in place of
        testing the merge against the local default branch and printing `behind 1`
        """
        self.git("remote", "remove", "origin")
        self.assertClean(self.merge_test(), 1)


class TheBranchHasAConflict(MergeCase):
    """Requirement: The ship tool tests a merge and writes nothing (a conflict). `main` changes
    `src/upload.py` at the place where `upload` changed it, and holds the line of the README
    that merges cleanly; the repo pushes it to the remote."""

    def conflict_on_main(self):
        self.main_commit(SOURCE, MAIN_SOURCE, "feat: add the kind of a file on main")
        self.push_main()

    def test_the_same_line_changed_on_both_branches_prints_conflict_and_the_file(self):
        """Scenario: The branch has a conflict

        Fails when: for a file that both branches changed at the same line, `merge` prints no
        `merge: conflict`, leaves out `src/upload.py`, lists the README that merges cleanly, or
        exits with another code than 1
        """
        self.conflict_on_main()
        self.assertConflict(self.merge_test(), SOURCE)

    def test_a_conflict_leaves_the_working_tree_and_the_index_as_they_were(self):
        """Scenario: The branch has a conflict
        The edge: the working tree and the index after the answer, in a clean repo.

        Fails when: the test of a conflicting merge leaves conflict markers or the file of the
        default branch in `src/upload.py`, a merge in progress, a conflicted or a staged entry in
        the index, or a file that the merge brought
        """
        self.conflict_on_main()
        before = self.state()
        self.assertEqual(before["git status"], [], "the repo is not clean before the call")
        self.assertConflict(self.merge_test(), SOURCE)
        self.assertSameState(before)
        self.assertEqual(self.read(SOURCE), BRANCH_SOURCE)

    def test_each_of_two_conflicted_files_stands_on_a_line_of_its_own(self):
        """Scenario: The branch has a conflict
        The edge: both branches changed the line 3 of the guide too, so two files conflict.

        Fails when: `merge` names only the first conflicted file, or puts the two paths on one
        line, or names a file twice
        """
        self.assertIn(GUIDE_LINE_3, self.read(GUIDE_FILE))
        self.write(GUIDE_FILE, self.read(GUIDE_FILE).replace(GUIDE_LINE_3, BRANCH_GUIDE_LINE_3))
        self.commit("docs(upload): name the file of the dry run")
        self.git("checkout", "-q", BASE)
        self.write(GUIDE_FILE, self.read(GUIDE_FILE).replace(GUIDE_LINE_3, MAIN_GUIDE_LINE_3))
        self.write(SOURCE, MAIN_SOURCE)
        self.commit("feat: add the kind of a file and the check on main")
        self.git("checkout", "-q", CHANGE)
        self.push_main()
        self.assertConflict(self.merge_test(), SOURCE, GUIDE_FILE)


class TheDefaultBranchMovedOnTheRemote(MergeCase):
    """Requirement: The ship tool tests a merge and writes nothing (it fetches the default branch
    from the remote `origin`). The commit that conflicts stands on `main` of the remote alone,
    pushed from the second clone."""

    def test_a_conflicting_commit_that_only_the_remote_holds_prints_conflict(self):
        """Scenario: The default branch moved on the remote
        The Done when line of S5: exit 1 with `merge: conflict` and the file for a conflict that
        only the remote holds.

        Fails when: `merge` tests the merge against the local default branch or against
        `origin/main` as the repo held it before the call, with no fetch, so it prints
        `merge: clean, behind 1` for a conflict that the remote holds
        """
        commit = self.remote_commit(SOURCE, MAIN_SOURCE)
        self.assertNotFetched(commit)
        self.assertConflict(self.merge_test(), SOURCE)

    def test_a_remote_that_cannot_be_reached_exits_2_and_answers_nothing(self):
        """Scenario: The default branch moved on the remote
        The edge: the conflicting commit stands on the remote, and the remote cannot be reached
        at the call, so the tool cannot see it. The exit code is the one of a failure of git,
        from the requirement The ship tool answers by its exit code.

        Fails when: `merge` passes over a fetch that fails because the remote cannot be reached,
        and answers from what the repo held before the call, so it prints `merge: clean` with
        exit 0 for a default branch whose remote holds a conflicting commit, in place of exit 2,
        one line on standard error that starts with `ship:` and nothing on standard output
        """
        self.assertClean(self.merge_test(), 1)
        commit = self.remote_commit(SOURCE, MAIN_SOURCE)
        self.assertNotFetched(commit)
        # Cut the remote off: its URL names an empty folder, which holds no repo, so the fetch
        # fails at once and with no network.
        gone = self.tmp / "gone.git"
        gone.mkdir()
        self.git("remote", "set-url", "origin", str(gone))
        self.assertTrue(self.git("rev-parse", "origin/%s" % BASE).strip(),
                        "the repo holds no remote-tracking branch of main from the earlier fetch")
        done = self.merge_test()
        self.assertEqual(done.stdout, "", "exit %s: the tool answered from what the repo held:\n%s"
                         % (done.returncode, done.stdout))
        self.assertRefused(done)

    def test_the_fetch_moves_no_local_branch(self):
        """Scenario: The default branch moved on the remote
        The edge: the local default branch after the fetch of the remote.

        Fails when: the fetch of `merge` moves the local `main` to the commit of the remote, as
        `git fetch origin main:main` or a pull would, or moves the working branch
        """
        commit = self.remote_commit(SOURCE, MAIN_SOURCE)
        branches = self.git("for-each-ref", "--format=%(refname) %(objectname)", "refs/heads")
        self.assertConflict(self.merge_test(), SOURCE)
        self.assertEqual(self.git("for-each-ref", "--format=%(refname) %(objectname)",
                                  "refs/heads"), branches, "a local branch moved")
        self.assertNotEqual(self.git("rev-parse", BASE).strip(), commit)


class ABranchThatTheRepoDoesNotHold(MergeCase):
    """Requirement: The ship tool answers by its exit code (a refusal of `merge`). Each test first
    runs a call that the tool takes, so the refusal is the one of the branch, not of the
    command."""

    def test_a_branch_that_neither_the_repo_nor_its_remote_holds_exits_2(self):
        """Scenario: A branch that the repo does not hold

        Fails when: `merge --base no-such-branch` is answered with a clean merge or a conflict,
        or refused with a line on standard output, with more than one line on standard error or
        with a trace, while `merge --base main` is taken
        """
        self.assertClean(self.merge_test(), 1)
        self.assertRefused(self.merge_test(NO_BRANCH))

    def test_a_branch_that_only_the_remote_holds_is_taken(self):
        """Scenario: A branch that the repo does not hold
        The edge still inside the rule: the default branch `release` stands on the remote alone,
        one commit after the tip of `main`.

        Fails when: `merge` looks for the branch in the repo before it fetches, so it refuses a
        default branch that only the remote holds, or counts another number than 2
        """
        commit = self.remote_commit(GUIDE_FILE, GUIDE + MAIN_GUIDE_LINE + "\n",
                                    branch=REMOTE_ONLY_BRANCH)
        self.assertNotFetched(commit)
        self.assertClean(self.merge_test(REMOTE_ONLY_BRANCH), 2)

    def test_a_branch_that_only_the_repo_holds_is_taken(self):
        """Scenario: A branch that the repo does not hold
        The edge still inside the rule: the default branch `trunk` stands in the repo alone, at
        the tip of `main`, and the remote does not hold it.

        Fails when: the failed fetch of a branch that the remote does not hold ends `merge` with
        exit 2, though the repo holds the branch
        """
        self.git("branch", LOCAL_ONLY_BRANCH, BASE)
        self.assertClean(self.merge_test(LOCAL_ONLY_BRANCH), 1)

    def test_merge_on_a_branch_with_no_commit_prints_one_line_for_the_failure_of_git(self):
        """Scenario: A branch that the repo does not hold
        The edge of a failure of git in several lines: the current branch holds no commit yet,
        so git cannot take the head and says so in three lines on standard error, while the
        repo and its remote hold `main`.

        Fails when: `merge` passes the whole standard error of git into its refusal, so a head
        that git cannot take gives three lines on standard error in place of one line that
        starts with `ship:`, or the tool exits with another code than 2 or prints on standard
        output
        """
        self.assertClean(self.merge_test(), 1)
        self.git("checkout", "-q", "--orphan", "no-commit-yet")
        several_lines_of_git(self, "rev-parse", "HEAD")
        self.assertRefused(self.merge_test())


class TheToolLeavesTheRepoAsItWas(MergeCase):
    """Requirement: The ship tool answers by its exit code (the tool changes no file, nothing of
    the index and no branch; the fetch of `merge` is its only write). Each test records a pass,
    so `verified` answers; stashes a change of the owner; leaves an unstaged change of the
    README, which the default branch changes too, a staged change of the guide and an untracked
    file; and runs `verified`, `unseen` and `merge`, each with the answer that it must give. The
    remote-tracking branches and the object store, which the fetch writes, are not read."""

    def owner_changes(self):
        """Record a pass, then leave the changes of the owner in the repo; return the state."""
        self.run_pass()
        self.commit_records()
        self.write(GUIDE_FILE, self.read(GUIDE_FILE) + STASHED_LINE + "\n")
        self.git("stash", "push", "-q", "-m", "kept by the owner")
        self.write("README.md", self.read("README.md") + UNSTAGED_LINE + "\n")
        self.write(GUIDE_FILE, self.read(GUIDE_FILE) + STAGED_LINE + "\n")
        self.git("add", GUIDE_FILE)
        self.write(UNTRACKED_FILE, "A note of the owner, not tracked.\n")
        before = self.state()
        self.assertTrue(before["the stash"].strip(), "the stash holds no entry of the owner")
        self.assertEqual(len(before["git status"]), 3, before["git status"])
        return before

    def run_the_tool(self):
        """`verified`, `unseen` with and without `--patch`; return the result of `merge`."""
        self.assertVerified(self.verified(), 1)
        self.assertNothingUnseen(self.unseen("--since", self.head()))
        self.assertNothingUnseen(self.unseen("--since", self.head(), "--patch"))
        return self.merge_test()

    def test_a_clean_merge_leaves_the_repo_as_it_was(self):
        """Scenario: The tool leaves the repo as it was
        The edge: a clean merge, with a commit of the guide that only the remote holds.

        Fails when: after `verified`, `unseen` and a clean `merge`, a file of the working tree,
        `git status`, the index, the head or its branch, a local branch, the stash or a branch of
        the remote differs, or a merge is in progress, as after a trial `git merge` and an abort,
        or a stash of the changes and a pop
        """
        self.remote_commit(GUIDE_FILE, GUIDE + MAIN_GUIDE_LINE + "\n")
        before = self.owner_changes()
        self.assertClean(self.run_the_tool(), 2)
        self.assertSameState(before)

    def test_a_conflict_leaves_the_repo_as_it_was(self):
        """Scenario: The tool leaves the repo as it was
        The edge: a merge with a conflict in `src/upload.py`, with the commit that conflicts on
        the remote alone.

        Fails when: after `verified`, `unseen` and a `merge` that finds a conflict, a file of the
        working tree, `git status`, the index, the head or its branch, a local branch, the stash
        or a branch of the remote differs, or the merge is left in progress with its conflict
        markers
        """
        self.remote_commit(SOURCE, MAIN_SOURCE)
        before = self.owner_changes()
        self.assertConflict(self.run_the_tool(), SOURCE)
        self.assertSameState(before)


class AMergeBaseThatStartsWithADash(MergeCase):
    """Requirement: The ship tool refuses a name that git or gh could read as an option (the
    value of `--base` of `merge`). A stand-in `git` first on the path logs the words of each call
    and runs the real git, as in ABaseOrACommitThatStartsWithADash. Each test first runs a call
    that the tool takes."""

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

    def test_a_merge_base_that_starts_with_a_dash_is_refused_and_reaches_no_git(self):
        """Scenario: A base or a commit that starts with a dash
        The edge first out of the rule: `merge --base=--output=x`.

        Fails when: `merge --base=--output=x` is not refused with exit 2, one line on standard
        error and nothing on standard output, or the tool runs git, its fetch included, with
        `--output=x`, or the file `x` appears, while `merge --base main` is taken
        """
        self.assertClean(self.merge_test(), 1)
        done, calls = self.ship_logged("merge", "--base=" + DASH_VALUE)
        self.assertRefused(done)
        self.assertEqual([call for call in calls if DASH_VALUE in call], [],
                         "git ran with %s" % DASH_VALUE)
        self.assertFalse((self.repo / DASH_FILE).exists(), "git wrote the file %s" % DASH_FILE)

    def test_a_merge_base_with_a_dash_inside_its_name_is_taken(self):
        """Scenario: A base or a commit that starts with a dash
        The edge still inside the rule: `merge --base release-1`, a branch of the repo and of its
        remote whose name holds a dash that it does not start with.

        Fails when: `merge` refuses each value of `--base` that holds a dash, not only one that
        starts with a dash, so the default branch `release-1` is refused or not answered with
        `merge: clean, behind 1`
        """
        self.git("branch", "release-1", BASE)
        self.git("push", "-q", "origin", "release-1")
        self.assertClean(self.merge_test("release-1"), 1)


if __name__ == "__main__":
    unittest.main()
