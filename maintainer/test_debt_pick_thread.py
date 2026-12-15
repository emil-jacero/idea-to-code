"""Tests of the debt tool, slice S1 of debt-skill, fix round 2 after verify: the thread of a pick.

Seam (design.md, seam map, row The debt tool): the command line of `skills/slice-build/debt.py`,
run as a command inside a temporary git repo, with the home folder (the environment variable
`HOME`) set to a temporary folder, as maintainer/test_debt_log.py runs it. Git and the file system
are real. The temporary repo is RepoCase of maintainer/test_debt.py, with the helpers of DebtCase
of maintainer/test_debt_log.py and of PickCase of maintainer/test_debt_pick.py.

Expected values come from the debt-log spec of the change, requirement A pick names the thread
that works on it, and from the interface sheet of design.md, The debt tool:

- `pick <id> [<id> ...] --branch <name> [--thread-id <id>] [--thread-name <name>]` sets each named
  open entry to the state `picked` with `picked: { at, branch, thread_id, thread_name }`, the
  thread of the run that picks it, each `null` when the call gives none (as `add` writes the
  thread of `found`), all or none.
- The pick holds its thread beside the thread of the found, which stays as `add` wrote it.
- `release <id> [<id> ...]` sets each named picked entry to the state `open` again and removes
  its `picked`.
- `close` takes an open or a picked entry; a picked entry keeps its `picked` in the archive.

The contract that these tests read beyond the interface sheet (the code writer follows it), on
top of the contracts of maintainer/test_debt_log.py and maintainer/test_debt_pick.py:

- The thread of a pick stands in the mapping `picked` under the keys `thread_id` and
  `thread_name`. An empty one is YAML `null`, as in the found: the key stands, with no value.
- The thread id of the found of the scenario A pick names the thread that works on it is
  `msg_01`; the spec names only its name, `Verify change`.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line. A test that the code of S1 passes already is a guard test, and says so in a
`Guard:` line.
"""

import unittest

from maintainer.test_debt import entries_in
from maintainer.test_debt_log import A, C, MISSING, thread_of
from maintainer.test_debt_pick import BRANCH, OTHER_BRANCH, PickCase, pick_of

# The thread of the found, in the scenario A pick names the thread that works on it.
FOUND_ID = "msg_01"
FOUND_NAME = "Verify change"
FOUND = {"thread-id": FOUND_ID, "thread-name": FOUND_NAME}

# The thread of the run that picks the entry, in the same scenario.
PICK_ID = "msg_02"
PICK_NAME = "Findings tidy"

# The thread of a second run, which picks another entry.
OTHER_ID = "msg_03"
OTHER_NAME = "Upload names"

NO_THREAD = {"thread_id": None, "thread_name": None}


def thread_of_pick(entry):
    """The thread id and the thread name of the pick of an entry; MISSING for a key that the pick
    does not hold."""
    pick = pick_of(entry)
    return {key: pick.get(key, MISSING) for key in ("thread_id", "thread_name")}


def values_in(data):
    """Each value that is no mapping and no list, at any depth of the data."""
    if isinstance(data, dict):
        for value in data.values():
            yield from values_in(value)
    elif isinstance(data, list):
        for value in data:
            yield from values_in(value)
    else:
        yield data


class ThreadPickCase(PickCase):
    """PickCase with a pick that names a thread. The log holds `D1`, found in the thread `msg_01`
    `Verify change`, and `D2`, found in no thread, both open."""

    def setUp(self):
        super().setUp()
        self.add(A, **FOUND)
        self.add(C)

    def pick_in(self, *ids, thread_id=None, thread_name=None, branch=BRANCH):
        """`pick` with the thread options that are given."""
        args = ["pick", *ids, "--branch", branch]
        if thread_id is not None:
            args += ["--thread-id", thread_id]
        if thread_name is not None:
            args += ["--thread-name", thread_name]
        return self.debt(*args)

    def picked_in(self, *ids, **options):
        """`pick` with the thread options, which must be done."""
        done = self.pick_in(*ids, **options)
        self.assertDone(done)
        return done


# ---------------------------------------------------------------------------
# debt-log: A pick names the thread that works on it
# ---------------------------------------------------------------------------


class APickNamesTheThreadThatWorksOnIt(ThreadPickCase):

    def test_the_pick_holds_the_thread_given_and_the_found_still_names_its_own(self):
        # Scenario: A pick names the thread that works on it
        # Fails when: after `pick D1 --branch debt-findings-tidy --thread-id msg_02 --thread-name "Findings tidy"`, the pick of `D1` holds another thread id than `msg_02` or another thread name than `Findings tidy`, or its found no longer holds the thread name `Verify change`
        done = self.pick_in("D1", thread_id=PICK_ID, thread_name=PICK_NAME)
        entry = self.entry("D1")
        self.assertEqual((thread_of_pick(entry), thread_of(entry)["thread_name"]),
                         ({"thread_id": PICK_ID, "thread_name": PICK_NAME}, FOUND_NAME),
                         self.where(done))

    def test_a_pick_with_a_thread_leaves_the_found_as_it_was(self):
        # Scenario: A pick names the thread that works on it
        # Fails when: a pick with the thread `msg_02` `Findings tidy` writes that thread into the found of the entry, leaves out its thread id `msg_01`, or changes any other key of the found
        before = self.entry("D1").get("found")
        self.assertEqual((before or {}).get("thread_id"), FOUND_ID, before)
        done = self.picked_in("D1", thread_id=PICK_ID, thread_name=PICK_NAME)
        self.assertEqual(self.entry("D1").get("found"), before, self.where(done))

    def test_a_pick_of_two_entries_in_one_call_writes_the_one_thread_to_both(self):
        # Scenario: A pick names the thread that works on it
        # Fails when: `pick D1 D2` with the thread `msg_02` `Findings tidy` writes the thread into the pick of one entry only, or another thread into the pick of the second
        done = self.pick_in("D1", "D2", thread_id=PICK_ID, thread_name=PICK_NAME)
        thread = {"thread_id": PICK_ID, "thread_name": PICK_NAME}
        self.assertEqual({entry_id: thread_of_pick(self.entry(entry_id))
                          for entry_id in ("D1", "D2")},
                         {"D1": thread, "D2": thread}, self.where(done))

    def test_two_picks_with_two_threads_keep_each_its_own_thread(self):
        # Scenario: A pick names the thread that works on it
        # Fails when: a second pick, of `D2` with the thread `msg_03` `Upload names`, overwrites the thread that the first pick wrote into the pick of `D1`, or the pick of `D2` holds the thread of the first pick
        self.pick_in("D1", thread_id=PICK_ID, thread_name=PICK_NAME)
        done = self.pick_in("D2", thread_id=OTHER_ID, thread_name=OTHER_NAME, branch=OTHER_BRANCH)
        self.assertEqual({entry_id: thread_of_pick(self.entry(entry_id))
                          for entry_id in ("D1", "D2")},
                         {"D1": {"thread_id": PICK_ID, "thread_name": PICK_NAME},
                          "D2": {"thread_id": OTHER_ID, "thread_name": OTHER_NAME}},
                         self.where(done))


class APickWithNoThread(ThreadPickCase):

    def test_a_pick_with_no_thread_holds_an_empty_thread_id_and_thread_name(self):
        # Scenario: A pick with no thread
        # Fails when: a pick with no `--thread-id` and no `--thread-name` leaves out the key `thread_id` or `thread_name` under `picked`, or holds a value other than null in one of them
        done = self.picked("D2")
        self.assertEqual(thread_of_pick(self.entry("D2")), NO_THREAD, self.where(done))

    def test_a_pick_with_no_thread_takes_no_thread_from_the_found(self):
        # Scenario: A pick with no thread
        # Fails when: a pick with no thread of an entry found in the thread `Verify change` copies the thread id `msg_01` or the thread name `Verify change` of the found into its pick, or leaves the thread keys out of its pick
        done = self.picked("D1")
        self.assertEqual(thread_of_pick(self.entry("D1")), NO_THREAD, self.where(done))

    def test_a_pick_with_no_thread_leaves_the_thread_of_the_found_as_it_was(self):
        # Scenario: A pick with no thread
        # Fails when: a pick with no thread writes its empty thread over the found of the entry, so the found loses the thread id `msg_01` or the thread name `Verify change`
        # Guard: the code of S1 leaves the found alone on a pick already; the fix that gives the pick its own thread must keep it.
        done = self.picked("D1")
        self.assertEqual(thread_of(self.entry("D1")),
                         {"thread_id": FOUND_ID, "thread_name": FOUND_NAME}, self.where(done))

    def test_a_thread_id_given_alone_is_kept_and_the_thread_name_of_the_pick_stays_empty(self):
        # Scenario: A pick with no thread
        # Fails when: a pick with `--thread-id msg_02` and no `--thread-name` loses the thread id, fills the thread name of the pick with the id, with the name `Verify change` of the found or any other value, or is refused as if the two options went only together
        done = self.pick_in("D1", thread_id=PICK_ID)
        self.assertEqual(thread_of_pick(self.entry("D1")),
                         {"thread_id": PICK_ID, "thread_name": None}, self.where(done))

    def test_a_thread_name_given_alone_is_kept_and_the_thread_id_of_the_pick_stays_empty(self):
        # Scenario: A pick with no thread
        # Fails when: a pick with `--thread-name "Findings tidy"` and no `--thread-id` loses the thread name, fills the thread id of the pick with the name, with the id `msg_01` of the found or any other value, or is refused as if a name needed an id
        done = self.pick_in("D1", thread_name=PICK_NAME)
        self.assertEqual(thread_of_pick(self.entry("D1")),
                         {"thread_id": None, "thread_name": PICK_NAME}, self.where(done))


# ---------------------------------------------------------------------------
# debt-log: Releasing an entry puts it back to open
# ---------------------------------------------------------------------------


class APickedEntryWithAThreadIsReleased(ThreadPickCase):

    def test_release_removes_the_pick_with_its_thread(self):
        # Scenario: A picked entry is released
        # Fails when: after a pick with the thread `msg_02` `Findings tidy` and `release D1`, the entry still holds a pick, or holds the thread id `msg_02` or the thread name `Findings tidy` under any key
        self.picked_in("D1", thread_id=PICK_ID, thread_name=PICK_NAME)
        done = self.released("D1")
        entry = self.entry("D1")
        left = [value for value in values_in(entry) if value in (PICK_ID, PICK_NAME)]
        self.assertEqual((entry.get("picked") or None, left), (None, []), self.where(done))

    def test_release_keeps_the_thread_of_the_found(self):
        # Scenario: A picked entry is released
        # Fails when: a release that removes the thread of the pick also clears or changes the thread of the found, `msg_01` `Verify change`
        self.picked_in("D1", thread_id=PICK_ID, thread_name=PICK_NAME)
        done = self.released("D1")
        self.assertEqual(thread_of(self.entry("D1")),
                         {"thread_id": FOUND_ID, "thread_name": FOUND_NAME}, self.where(done))


# ---------------------------------------------------------------------------
# debt-log: Closing an entry moves it to the archive
# ---------------------------------------------------------------------------


class APickedEntryWithAThreadIsFixed(ThreadPickCase):

    def archived(self, entry_id):
        archived = {entry.get("id"): entry for entry in entries_in(self.archive_path())}
        self.assertIn(entry_id, archived, "the archive holds no %s" % entry_id)
        return archived[entry_id]

    def test_the_archive_keeps_the_thread_of_the_pick(self):
        # Scenario: A picked entry is fixed
        # Fails when: the close of a picked entry whose pick names the thread `msg_02` `Findings tidy` leaves the thread out of its pick in `debt.archive.yaml`, or holds another thread id or thread name there
        self.picked_in("D1", thread_id=PICK_ID, thread_name=PICK_NAME)
        done = self.closed("D1")
        self.assertEqual(thread_of_pick(self.archived("D1")),
                         {"thread_id": PICK_ID, "thread_name": PICK_NAME}, self.where(done))

    def test_the_archive_keeps_the_empty_thread_of_a_pick_with_no_thread(self):
        # Scenario: A picked entry is fixed
        # Fails when: the close of an entry picked with no thread drops the key `thread_id` or `thread_name` from its pick in `debt.archive.yaml`, or fills one of them, with the thread of the found or any other value
        self.picked("D1")
        done = self.closed("D1")
        self.assertEqual(thread_of_pick(self.archived("D1")), NO_THREAD, self.where(done))


if __name__ == "__main__":
    unittest.main()
