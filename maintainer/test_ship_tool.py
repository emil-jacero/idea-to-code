"""Tests of the ship tool, slice S1 of phases-review-ship: the command `verified`.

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

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import re
import unittest

from maintainer.test_debt import SLICE_BUILD_DIR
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


if __name__ == "__main__":
    unittest.main()
