"""Tests of the verify record tool, slice S10 of verify-passes-and-findings: the route and the
outcome of a record.

Seam: the command line of `skills/slice-build/findings.py`, run as a command on the change folder
`openspec/changes/upload/` of a temporary git repo, with the home folder (the environment variable
`HOME`) set to a temporary folder, so the debt entry of a kept finding lands in the debt log of
that home (design.md, seam map, row The verify record tool). Git and the file system are real. The
temporary repo is RecordCase of maintainer/test_finding_records.py: the working branch `upload`
left `main` at `merge_base`, its HEAD is `tip`, and `main` holds one commit more.

Expected values come from the fix-rounds, finding-records and debt-log specs of the change and
from the interface sheet of design.md, The verify record tool and The debt tool:

- `set --change <name> --id <F<n>> [--route <fix|test-first|owner|past-commit|docs|merge>]
  [--outcome <fixed|kept|answered|open>] [--type <type>] [--thread-id <id>] [--thread-name
  <name>]` writes the route or the outcome of a record. The outcome `kept` needs `--type` and
  adds a debt entry that names the record, with the thread. The thread goes to the debt entry
  only, and into no file of the repo.
- `findings.yaml` holds `findings`, each with `id`, `pass`, `check`, `kind`, `cites`, `why`,
  `where`, `introduced_by`, `type`, `route`, `outcome` and `debt`. A place stands at the `to`
  commit of its pass. It holds no thread of the Inbox.
- A debt entry holds `id`, `type`, `state` (`open` while it is open), `text`, `where`, `why` and
  `found: { at, commit, project, thread_id, thread_name, change, pass, check, finding }`; for an
  entry of verify, its found names the change, the pass, the check and the record, and the
  thread that the call gave.
- Exit 2 is a refusal, with one line on stderr that starts with `findings:`, and nothing written:
  an unknown route, outcome or type, a missing type, an id that does not exist, a change folder
  that does not exist.
- The route `merge` is the sixth route, slice S7 of phases-review-ship: a finding of the check
  `merge` takes the route `merge` (fix-rounds delta spec of that change, A finding of the check
  merge takes the route merge, and Each record of a round gets its route and its outcome), and the
  refusal of a route that the tool does not take names each of the six routes, `merge` among
  them. A finding of the check `merge` is MERGE_FINDING of maintainer/test_finding_records.py,
  with no place.
- A change to code or tests that the owner asks for at the result gate is a record of the kind
  `finding` of the last pass, with the check of the owner `result_gate`, that cites the owner's
  comment (the fix-rounds spec, requirement Each record of a round gets its route and its outcome,
  and the line of the checks of the interface sheet). It gets its route and its outcome with `set`
  like any finding. The checks that `--check` takes, the refusals of a change of the owner, its
  count and its line in the report of the next pass are tested in
  maintainer/test_finding_records.py.

The contract that these tests read beyond the interface sheet (the code writer follows it):

- All that the docstrings of maintainer/test_findings.py and maintainer/test_finding_records.py
  say of the two files, of a refusal and of "nothing written".
- `set` exits 0 when it writes; what it prints is not read.
- `set` writes the route into the field `route` and the outcome into the field `outcome` of the
  record that `--id` names, as the text that the option gave. A `set` of the route leaves the
  outcome of the record as it was, a `set` of the outcome leaves its route as it was, and a `set`
  changes no other record and no other field of the record, but the field `debt`, which a kept
  outcome may fill with the id of its entry.
- The debt entry of a kept finding stands at the place of the record, and its found names the
  `to` commit of the pass of the record, as the entry of a lead does: the place of a record stands
  at that commit, not at the HEAD of the call to `set`.
- Only the outcome `kept` adds a debt entry: a route and the outcomes `fixed`, `answered` and
  `open` add none.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import unittest

from maintainer.test_debt_log import THREAD_ID, THREAD_NAME, thread_of
from maintainer.test_finding_records import (CODE_FINDING, MERGE_FINDING, OWNER_CHANGE,
                                             RecordCase, names)
from maintainer.test_findings import CHANGE, DOCS_FIRST, DOCS_SECOND, RECORD_ID, TEST_FINDING

ROUTES = ("fix", "test-first", "owner", "past-commit", "docs", "merge")
OUTCOMES = ("fixed", "kept", "answered", "open")
TYPES = ("security", "code", "test", "docs")

# The docs finding of the pass after a fix round, still open: the one that the owner keeps.
STILL_OPEN = dict(DOCS_FIRST, why="The guide still names a dry run that the upload does not take.")
# A fifth finding beside the four of the other test files, at a place of its own.
SIZE_FINDING = {"check": "test", "cites": "Scenario: The size of a file",
                "why": "No test asserts the size of an empty file, which the change added.",
                "plain": "The change added a way to measure a file, but no test tries it on an "
                         "empty one. A mistake there would go out unseen.",
                "where": "src/upload.py:7"}


class RouteCase(RecordCase):
    """RecordCase with `set`. In `set`, a value None leaves its option out."""

    def set_args(self, record_id, route=None, outcome=None, kind=None, change=CHANGE,
                 thread_id=None, thread_name=None):
        args = ["set", "--change", change, "--id", record_id]
        for option, value in (("--route", route), ("--outcome", outcome), ("--type", kind),
                              ("--thread-id", thread_id), ("--thread-name", thread_name)):
            if value is not None:
                args += [option, value]
        return args

    def set(self, record_id, **given):
        return self.findings(*self.set_args(record_id, **given))

    def set_done(self, record_id, **given):
        """`set`, which must exit 0."""
        done = self.set(record_id, **given)
        self.assertDone(done)
        return done

    def record_ids(self, records, number=1):
        """`add` of each finding on the pass; the id of each record, in order."""
        found = []
        for record in records:
            (record_id,) = self.add_done("finding", record, number)
            found.append(record_id)
        return found


# ---------------------------------------------------------------------------
# fix-rounds: Each record of a round gets its route and its outcome
# ---------------------------------------------------------------------------


class TheRoutesOfARound(RouteCase):
    """Pass 1 holds a finding of the code review, `fix_id`, and one of the docs check,
    `docs_id`."""

    def setUp(self):
        super().setUp()
        self.start_pass()
        self.fix_id, self.docs_id = self.record_ids((CODE_FINDING, DOCS_FIRST))

    def test_a_round_of_fix_and_docs_leaves_both_records_with_their_route_and_fixed(self):
        # Scenario: The routes of a round
        # Fails when: after a round writes the route `fix` into one record and `docs` into the other before its writers, and the outcome `fixed` into both after them, a record holds another route or outcome than its own, or none
        self.set_done(self.fix_id, route="fix")
        self.set_done(self.docs_id, route="docs")
        self.fix()
        self.set_done(self.fix_id, outcome="fixed")
        self.set_done(self.docs_id, outcome="fixed")
        got = {record_id: (self.record(record_id).get("route"),
                           self.record(record_id).get("outcome"))
               for record_id in (self.fix_id, self.docs_id)}
        self.assertEqual(got, {self.fix_id: ("fix", "fixed"), self.docs_id: ("docs", "fixed")},
                         self.records())

    def test_the_route_written_before_the_writers_leaves_the_outcome_as_it_was(self):
        # Scenario: The routes of a round
        # Fails when: a `set` of the route alone also writes an outcome into the record, such as `fixed` before the writers of the round ran
        before = {record_id: self.record(record_id).get("outcome")
                  for record_id in (self.fix_id, self.docs_id)}
        self.set_done(self.fix_id, route="fix")
        self.set_done(self.docs_id, route="docs")
        after = {record_id: self.record(record_id).get("outcome")
                 for record_id in (self.fix_id, self.docs_id)}
        self.assertEqual(after, before, self.records())
        self.assertNotIn("fixed", after.values(), self.records())

    def test_set_writes_only_the_route_of_the_record_that_it_names(self):
        # Scenario: The routes of a round
        # Fails when: a `set` of the route of one record writes a route into the other record, or changes another field of a record (its id, pass, check, kind, citation, why, place, type, outcome or debt entry)
        first = dict(self.record(self.fix_id))
        second = dict(self.record(self.docs_id))
        self.set_done(self.fix_id, route="fix")
        self.assertEqual(self.record(self.fix_id), dict(first, route="fix"))
        self.assertEqual(self.record(self.docs_id), second)

    def test_each_of_the_six_routes_is_written_as_given(self):
        # Scenario: The routes of a round
        # Fails when: `set` refuses one of the six routes (`fix`, `test-first`, `owner`, `past-commit`, `docs` and `merge`, the route of a finding of the check `merge`), or writes it into the record as another text
        ids = [self.fix_id, self.docs_id] + self.record_ids((TEST_FINDING, DOCS_SECOND,
                                                             SIZE_FINDING, MERGE_FINDING))
        for record_id, route in zip(ids, ROUTES):
            with self.subTest(route=route):
                self.set_done(record_id, route=route)
        self.assertEqual([self.record(record_id).get("route") for record_id in ids],
                         list(ROUTES), self.records())

    def test_a_route_outside_the_six_is_refused_and_writes_nothing(self):
        # Scenario: The routes of a round
        # Fails when: `set` writes a route that is not one of the six, such as `review`, `Fix`, `test_first` or an empty one, or exits other than 2 for it, while it writes the route `fix`
        before = self.files()
        for route in ("review", "Fix", "test_first", ""):
            with self.subTest(route=route):
                self.assertRefused(self.set(self.fix_id, route=route), before)
        self.set_done(self.fix_id, route="fix")
        self.assertEqual(self.record(self.fix_id).get("route"), "fix")

    def test_the_refusal_of_a_route_close_to_merge_names_each_of_the_six_routes(self):
        # Scenario: The routes of a round
        # Done when of S7: `set` with a route that the tool does not take still exits 2, writes nothing, and names each route that the tool takes, `merge` among them.
        # The edge: `Merge`, the first value out of the route `merge`, which the test of A conflict is resolved takes.
        # Fails when: the refusal of the route `Merge` leaves out of its line on stderr one of the six routes, `merge` included, or exits other than 2, or changes `findings.yaml` or a file of the debt log, as if the tool matched the route `merge` loosely
        before = self.files()
        done = self.set(self.fix_id, route="Merge")
        self.assertRefused(done, before)
        missing = [route for route in ROUTES if not names(done.stderr, route)]
        self.assertEqual(missing, [], "the refusal names not each route:\n" + self.where(done))

    def test_an_outcome_outside_the_four_is_refused_and_writes_nothing(self):
        # Scenario: The routes of a round
        # Fails when: `set` writes an outcome that is not one of the four, such as `done`, `Fixed`, `closed` or an empty one, or exits other than 2 for it, while it writes the outcome `fixed`
        before = self.files()
        for outcome in ("done", "Fixed", "closed", ""):
            with self.subTest(outcome=outcome):
                self.assertRefused(self.set(self.fix_id, outcome=outcome), before)
        self.set_done(self.fix_id, outcome="fixed")
        self.assertEqual(self.record(self.fix_id).get("outcome"), "fixed")


class AChangeThatTheOwnerAsksForAtTheResultGate(RouteCase):
    """Pass 1 holds one finding; after a fix commit, the scoped pass 2 is the last pass, and the
    owner asks at the result gate for one change, OWNER_CHANGE of
    maintainer/test_finding_records.py, which the round records on pass 2."""

    def setUp(self):
        super().setUp()
        self.start_pass()
        self.record_ids((TEST_FINDING,))
        self.next_pass()

    def test_the_change_is_held_as_a_finding_of_pass_2_with_the_check_result_gate(self):
        # Scenario: A change that the owner asks for at the result gate
        # Fails when: `add --check result_gate --kind finding` on pass 2, the last pass, with the owner's comment as its citation, exits non-zero or prints not one record id, or its record names another pass than 2, another check than `result_gate` or another kind than `finding`, or lacks the owner's comment, the why or the place given
        done = self.add("finding", OWNER_CHANGE, number=2)
        self.assertDone(done)
        ids = RECORD_ID.findall(done.stdout)
        self.assertEqual(len(ids), 1, self.where(done))
        record = self.record(ids[0])
        self.assertSameNumber(record.get("pass"), 2, "the pass of the record")
        self.assertEqual({key: record.get(key) for key in ("check", "kind", "cites", "why")},
                         {"check": "result_gate", "kind": "finding",
                          "cites": OWNER_CHANGE["cites"], "why": OWNER_CHANGE["why"]}, record)
        self.assertPlace(record.get("where"), OWNER_CHANGE["where"])

    def test_set_writes_the_route_before_the_writers_and_the_outcome_open_after_the_round(self):
        # Scenario: A change that the owner asks for at the result gate
        # Fails when: `set --route test-first` or `set --outcome open` on the finding of the check `result_gate` is refused, or leaves the record with another route or outcome than the one given, such as an outcome before the writers ran or no route after the round that leaves the change open
        (owner_id,) = self.add_done("finding", OWNER_CHANGE, number=2)
        outcome = self.record(owner_id).get("outcome")
        self.set_done(owner_id, route="test-first")
        self.assertEqual((self.record(owner_id).get("route"), self.record(owner_id).get("outcome")),
                         ("test-first", outcome), self.records())
        self.fix()
        self.set_done(owner_id, outcome="open")
        self.assertEqual((self.record(owner_id).get("route"), self.record(owner_id).get("outcome")),
                         ("test-first", "open"), self.records())


# ---------------------------------------------------------------------------
# fix-rounds: A finding of the check merge takes the route merge (slice S7 of phases-review-ship)
# ---------------------------------------------------------------------------


class AConflictIsResolved(RouteCase):
    """Pass 1 holds a finding of the check `merge` with no place, `merge_id`, as Ship records a
    conflict with the default branch."""

    def setUp(self):
        super().setUp()
        self.start_pass()
        (self.merge_id,) = self.record_ids((MERGE_FINDING,))

    def test_set_route_merge_on_a_finding_of_the_check_merge_writes_the_route_merge(self):
        # Scenario: A conflict is resolved
        # Done when of S7: `findings.py set --change <name> --id <id> --route merge` on a finding of the check `merge` exits 0 and the record holds the route `merge`.
        # Fails when: `set --route merge` on the finding of the check `merge` is refused, so the session cannot write the route of the merge round into its record before the round starts, or leaves the record with another route than `merge`, or changes another field of the record
        before = dict(self.record(self.merge_id))
        self.set_done(self.merge_id, route="merge")
        self.assertEqual(self.record(self.merge_id), dict(before, route="merge"), self.records())


# ---------------------------------------------------------------------------
# fix-rounds: The owner's answer after the third round starts the next round
# ---------------------------------------------------------------------------


class TheOwnerKeepsAFinding(RouteCase):
    """The debt log of the project holds one entry before the pass, written by `debt.py add` on
    its own. Pass 1 holds the finding `first_id`; after a fix commit, the scoped pass 2, whose
    last commit is `second_to`, holds the finding `kept_id`, still open. One more commit,
    `later`, moves HEAD past pass 2 before the owner answers."""

    def setUp(self):
        super().setUp()
        self.assertDone(self.add_entry(type="docs", text="The guide is old.",
                                       where="docs/guide.md:2", why="It names an old flag."))
        self.before = self.entries()
        self.start_pass()
        (self.first_id,) = self.record_ids((TEST_FINDING,))
        _, self.second_to = self.next_pass()
        (self.kept_id,) = self.record_ids((STILL_OPEN,), number=2)
        self.later = self.fix()

    def new_entries(self):
        old = {entry.get("id") for entry in self.before}
        return [entry for entry in self.entries() if entry.get("id") not in old]

    def keep(self, record_id=None, kind="docs", **thread):
        """`set --outcome kept`, which must exit 0; `thread` gives `thread_id` and `thread_name`."""
        return self.set_done(record_id or self.kept_id, outcome="kept", kind=kind, **thread)

    def only_new_entry(self):
        new = self.new_entries()
        self.assertEqual(len(new), 1, "the debt log holds %d new entries: %r"
                         % (len(new), self.entries()))
        return new[0]

    def test_the_record_holds_the_outcome_kept(self):
        # Scenario: The owner keeps a finding
        # Fails when: `set --outcome kept --type docs` exits non-zero, or leaves the record with another outcome than `kept`
        self.keep()
        self.assertEqual(self.record(self.kept_id).get("outcome"), "kept", self.records())

    def test_keep_adds_one_more_open_entry_of_the_type_given_to_the_log_of_the_project(self):
        # Scenario: The owner keeps a finding
        # Fails when: keeping a finding adds no entry to the debt log of the project under the home folder, more than one, an entry of another type than `--type` gave or of a state other than `open`, or loses an entry that the log held
        self.keep()
        self.assertEqual(len(self.entries()), len(self.before) + 1, self.entries())
        entry = self.only_new_entry()
        self.assertEqual((entry.get("type"), entry.get("state")), ("docs", "open"), entry)
        self.assertEqual([e for e in self.entries() if e.get("id") == self.before[0].get("id")],
                         self.before, self.entries())

    def test_the_found_of_the_entry_names_the_change_the_pass_the_check_and_the_record(self):
        # Scenario: The owner keeps a finding
        # Fails when: the found of the debt entry of a kept finding lacks the change, the pass, the check or the id of the record, or names another record, another pass or another check than the one kept
        self.keep()
        found = self.only_new_entry().get("found")
        self.assertIsInstance(found, dict, "the entry holds no found: %r" % self.entries())
        self.assertSameNumber(found.get("pass"), 2, "the pass of the found")
        self.assertEqual({key: found.get(key) for key in ("change", "check", "finding")},
                         {"change": CHANGE, "check": "docs", "finding": self.kept_id}, found)

    def test_the_entry_stands_at_the_place_of_the_record_and_the_last_commit_of_its_pass(self):
        # Scenario: The owner keeps a finding
        # Fails when: the debt entry of a kept finding stands at another place than its record, or names the HEAD of the call to `set`, or the last commit of another pass, in place of the last commit of the pass of the record
        self.keep()
        entry = self.only_new_entry()
        self.assertPlace(entry.get("where"), STILL_OPEN["where"])
        commit = (entry.get("found") or {}).get("commit")
        self.assertCommit(commit, self.second_to, "the commit of the found")
        self.assertFalse(self.later.startswith(str(commit)),
                         "the found names the HEAD of the call, not the last commit of the pass")

    def test_keep_with_no_type_or_a_type_outside_the_four_is_refused_and_writes_nothing(self):
        # Scenario: The owner keeps a finding
        # Fails when: `set --outcome kept` with no `--type`, an empty one or the type `design` writes the outcome or a debt entry, or exits other than 2, while the same call with `--type docs` is taken
        before = self.files()
        for kind in (None, "", "design"):
            with self.subTest(type=kind):
                self.assertRefused(self.set(self.kept_id, outcome="kept", kind=kind), before)
        self.keep(kind="docs")
        self.assertEqual(self.record(self.kept_id).get("outcome"), "kept", self.records())

    def test_each_of_the_four_types_gives_an_entry_of_that_type(self):
        # Scenario: The owner keeps a finding
        # Fails when: keeping a finding refuses one of the four types `security`, `code`, `test` and `docs`, or adds an entry of another type than the one given
        ids = [self.kept_id] + self.record_ids((DOCS_SECOND, CODE_FINDING, SIZE_FINDING),
                                               number=2)
        for record_id, kind in zip(ids, TYPES):
            with self.subTest(type=kind):
                self.keep(record_id, kind=kind)
        got = {(entry.get("found") or {}).get("finding"): entry.get("type")
               for entry in self.new_entries()}
        self.assertEqual(got, dict(zip(ids, TYPES)), self.entries())

    def test_a_route_and_the_outcomes_other_than_kept_add_no_debt_entry(self):
        # Scenario: The owner keeps a finding
        # Fails when: the route `owner`, or the outcome `fixed`, `answered` or `open`, adds an entry to the debt log, as if every answer of the owner made debt, or `set` refuses one of them
        (open_id,) = self.record_ids((DOCS_SECOND,), number=2)
        self.set_done(self.kept_id, route="owner")
        self.set_done(self.first_id, outcome="fixed")
        self.set_done(self.kept_id, outcome="answered")
        self.set_done(open_id, outcome="open")
        self.assertEqual(self.entries(), self.before)

    def test_keep_with_the_thread_passes_it_to_the_debt_entry(self):
        # Scenario: The thread stays out of the repo
        # Fails when: the debt entry of a finding that the owner keeps with `set --outcome kept --thread-id <id> --thread-name <name>` lacks the thread id or the thread name, or holds another value than the one given
        self.keep(thread_id=THREAD_ID, thread_name=THREAD_NAME)
        self.assertEqual(thread_of(self.only_new_entry()),
                         {"thread_id": THREAD_ID, "thread_name": THREAD_NAME}, self.entries())

    def test_keep_with_the_thread_writes_it_into_no_file_of_the_repo(self):
        # Scenario: The thread stays out of the repo
        # Fails when: after `set --outcome kept` with `--thread-id` and `--thread-name`, `findings.yaml` or another file of the working tree of the repo holds the thread id or the thread name, as if the kept record held the thread beside the id of its entry
        self.keep(thread_id=THREAD_ID, thread_name=THREAD_NAME)
        self.assertEqual(self.record(self.kept_id).get("outcome"), "kept", self.records())
        self.assertNoThreadInTheRepo()


# ---------------------------------------------------------------------------
# The Done when line of S10
# ---------------------------------------------------------------------------


class DoneWhenOfS10(RouteCase):
    """`findings.py set` writes the route and the outcome of a record, and the outcome `kept` adds
    a debt entry that names the record. Pass 1 holds four findings."""

    def setUp(self):
        super().setUp()
        self.start_pass()
        self.ids = self.record_ids((TEST_FINDING, DOCS_FIRST, DOCS_SECOND, CODE_FINDING))

    def test_each_of_the_four_outcomes_is_written_as_given(self):
        # Scenario: Done when of S10
        # Fails when: `set` refuses one of the four outcomes of the interface sheet (`fixed`, `kept` with a type, `answered`, `open`), or writes it into the record as another text
        for record_id, outcome in zip(self.ids, OUTCOMES):
            with self.subTest(outcome=outcome):
                self.set_done(record_id, outcome=outcome,
                              kind="code" if outcome == "kept" else None)
        self.assertEqual([self.record(record_id).get("outcome") for record_id in self.ids],
                         list(OUTCOMES), self.records())

    def test_set_on_an_id_or_a_change_that_does_not_exist_is_refused_and_writes_nothing(self):
        # Scenario: Done when of S10
        # Fails when: `set` on an id that `findings.yaml` does not hold, or in a change folder that does not exist, exits other than 2 or writes a file, while it writes the route of a record that the change holds
        before = self.files()
        for args in (self.set_args("F9", route="fix"),
                     self.set_args("D1", route="fix"),
                     self.set_args(self.ids[0], route="fix", change="no-such-change")):
            with self.subTest(args=args):
                self.assertRefused(self.findings(*args), before)
        self.assertFalse((self.repo / "openspec" / "changes" / "no-such-change").exists())
        self.set_done(self.ids[0], route="fix")
        self.assertEqual(self.record(self.ids[0]).get("route"), "fix")


if __name__ == "__main__":
    unittest.main()
