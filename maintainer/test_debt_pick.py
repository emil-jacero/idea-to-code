"""Tests of the debt tool and the tree check, slice S1 of debt-skill: pick and release, with the
skill folder.

Seams (design.md, seam map):

- The debt tool: the command line of `skills/slice-build/debt.py`, run as a command inside a
  temporary git repo, with the home folder (the environment variable `HOME`) set to a temporary
  folder, as maintainer/test_debt_log.py runs it. Git and the file system are real. The temporary
  repo is RepoCase of maintainer/test_debt.py, with the helpers of DebtCase of
  maintainer/test_debt_log.py.
- The new skill folder: `maintainer/check_tree.py --tree`, run as a command on a copy of the repo
  tree (TreeCopy of maintainer/test_reference_docs.py), as maintainer/test_tree_check_rules.py
  runs it.

Expected values come from the debt-log spec of the change and from the interface sheet of
design.md, The debt tool:

- `pick <id> [<id> ...] --branch <name>` sets each named open entry to the state `picked` with
  `picked: { at, branch }`, all or none, and prints `<id> picked <branch>` per entry. It refuses
  an id that is not in the log, an entry that is picked already, and a branch that is empty or
  starts with `-`.
- `release <id> [<id> ...]` sets each named picked entry to the state `open` again and removes
  its `picked`, all or none, and prints `<id> open` per entry. It refuses an id that is not a
  picked entry.
- `add` refuses the place and the text of an entry that is open or picked.
- `list` leaves a picked entry out.
- `close` takes an open or a picked entry; a picked entry keeps its `picked` in the archive.
- Exit codes: 0 done; 2 a refusal, with one line on stderr that starts with `debt:`, and nothing
  written. Each write holds the lock of the debt folder and writes the whole file or nothing.

The contract that these tests read beyond the interface sheet (the code writer follows it), on
top of the contract of maintainer/test_debt_log.py:

- A line that `pick` or `release` prints splits at white space into its words: `<id>`, `picked`,
  `<branch>`, or `<id>`, `open`. The tests read the lines in any order.
- The time of a pick, `picked.at`, is an ISO 8601 time of the call, as the time of a found or a
  close is.
- After a release the entry holds no pick: the key `picked` is gone, or holds no value.
- A branch that starts with `-` reaches the tool as `--branch=<name>`, and as `--branch <name>`
  too; the tool refuses both.
- A refusal of `pick` or `release` is tested in a log where a pick of another entry was done
  first, so the refusal is the refusal of a command that the tool knows.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import shutil
import unittest
from datetime import datetime, timezone

from maintainer.test_debt import entries_in
from maintainer.test_debt_log import (A, B, C, D, FIXED_WHY, ROUNDS, DebtCase, fields, row)
from maintainer.test_reference_docs import TreeCopy, fail_lines, run_check_tree

# The branch of the scenario Two entries are picked, and a second branch of another piece of work.
BRANCH = "debt-findings-tidy"
OTHER_BRANCH = "debt-upload-names"

# A stand-in of the skill file, planted in a copy of the tree only while the repo has none, so the
# copy holds the folder `skills/debt/` that the tree check must take.
SKILL_STAND_IN = """\
---
name: debt
description: Tidy, sort and pick up the debt log of the project. The owner invokes it.
---

# Debt
"""


def pick_of(entry):
    """The mapping `picked` of an entry; an empty mapping when the entry holds none."""
    value = entry.get("picked") if isinstance(entry, dict) else None
    return value if isinstance(value, dict) else {}


def without(entry, *keys):
    """The entry with the keys left out."""
    return {key: value for key, value in entry.items() if key not in keys}


class PickCase(DebtCase):
    """DebtCase with the commands `pick` and `release`."""

    def pick(self, *ids, branch=BRANCH):
        return self.debt("pick", *ids, "--branch", branch)

    def picked(self, *ids, branch=BRANCH):
        """`pick`, which must be done."""
        done = self.pick(*ids, branch=branch)
        self.assertDone(done)
        return done

    def release(self, *ids):
        return self.debt("release", *ids)

    def released(self, *ids):
        """`release`, which must be done."""
        done = self.release(*ids)
        self.assertDone(done)
        return done

    def by_id(self, path=None):
        """The entries of a file of the log by their id; the log when no path is given."""
        return {entry.get("id"): entry for entry in entries_in(path or self.log_path())}

    def entry(self, entry_id):
        entry = self.by_id().get(entry_id)
        self.assertIsNotNone(entry, "the log holds no %s:\n%s" % (
            entry_id, self.log_path().read_text(encoding="utf-8")
            if self.log_path().is_file() else "<none>"))
        return entry

    def words(self, done):
        """The words of each line that a call printed, in the order of the sorted lines."""
        return sorted(tuple(line.split()) for line in done.stdout.splitlines() if line.strip())


# ---------------------------------------------------------------------------
# debt-log: Picking an entry marks it picked
# ---------------------------------------------------------------------------


class TwoEntriesArePicked(PickCase):

    def setUp(self):
        super().setUp()
        for entry in (A, B, C, D):
            self.add(entry)
        self.closed("D4")

    def test_a_pick_of_two_open_entries_sets_both_to_picked_with_the_branch(self):
        # Scenario: Two entries are picked
        # Fails when: after `pick D1 D2 --branch debt-findings-tidy`, either entry holds a state other than `picked`, or no branch `debt-findings-tidy` under `picked`
        done = self.picked("D1", "D2")
        self.assertEqual({entry_id: (self.entry(entry_id).get("state"),
                                     pick_of(self.entry(entry_id)).get("branch"))
                          for entry_id in ("D1", "D2")},
                         {"D1": ("picked", BRANCH), "D2": ("picked", BRANCH)}, self.where(done))

    def test_each_picked_entry_holds_the_time_of_the_pick(self):
        # Scenario: Two entries are picked
        # Fails when: a picked entry holds no time under `picked`, or a time that is not the time of the call to `pick`
        start = datetime.now(timezone.utc)
        self.picked("D1", "D2")
        end = datetime.now(timezone.utc)
        for entry_id in ("D1", "D2"):
            with self.subTest(entry=entry_id):
                self.assertTimeOfCall(pick_of(self.entry(entry_id)).get("at"), start, end,
                                      "the time under picked of %s" % entry_id)

    def test_every_other_entry_of_the_log_and_the_archive_is_as_it_was(self):
        # Scenario: Two entries are picked
        # Fails when: `pick D1 D2` changes the open entry `D3` that it does not name, or changes or loses the closed entry `D4` of the archive
        before, archive = self.by_id(), self.by_id(self.archive_path())
        done = self.picked("D1", "D2")
        self.assertEqual(self.by_id().get("D3"), before["D3"], self.where(done))
        self.assertEqual(self.by_id(self.archive_path()), archive, self.where(done))

    def test_the_picked_entries_keep_their_other_fields(self):
        # Scenario: Two entries are picked
        # Fails when: a pick changes or loses a field of a picked entry other than its state and its pick: its id, type, text, place, why, found or closed
        before = self.by_id()
        done = self.picked("D1", "D2")
        for entry_id in ("D1", "D2"):
            with self.subTest(entry=entry_id):
                self.assertEqual(without(self.entry(entry_id), "state", "picked"),
                                 without(before[entry_id], "state", "picked"), self.where(done))

    def test_pick_prints_one_line_per_entry_with_its_id_the_word_picked_and_the_branch(self):
        # Scenario: Two entries are picked
        # Fails when: `pick D1 D2 --branch debt-findings-tidy` prints no line `<id> picked <branch>` for one of the two entries, or a line for an entry that it did not pick
        done = self.picked("D1", "D2")
        self.assertEqual(self.words(done), [("D1", "picked", BRANCH), ("D2", "picked", BRANCH)],
                         self.where(done))


class AnEntryThatIsPickedAlready(PickCase):

    def setUp(self):
        super().setUp()
        self.add(A)
        self.add(B)
        self.picked("D2", branch=OTHER_BRANCH)

    def test_a_pick_of_an_open_and_a_picked_entry_is_refused_and_writes_nothing(self):
        # Scenario: An entry that is picked already
        # Fails when: `pick D1 D2`, where `D2` is picked already, exits other than 2, picks the open entry `D1`, moves `D2` to the new branch, or changes either file of the log
        before = self.files()
        self.assertRefused(self.pick("D1", "D2"), before)

    def test_the_refusal_names_the_picked_entry(self):
        # Scenario: An entry that is picked already
        # Fails when: the refusal of `pick D1 D2`, where `D2` is picked already, does not name `D2` on stderr
        done = self.pick("D1", "D2")
        self.assertEqual(done.returncode, 2, self.where(done))
        self.assertRegex(done.stderr, r"\bD2\b", self.where(done))

    def test_a_pick_of_a_picked_entry_with_its_own_branch_is_refused(self):
        # Scenario: An entry that is picked already
        # Fails when: a second pick of `D2` with the branch that it holds already is taken as a pick that changes nothing, or writes a new time of the pick
        before = self.files()
        self.assertRefused(self.pick("D2", branch=OTHER_BRANCH), before)

    def test_two_picks_of_one_open_entry_started_at_once_take_one_branch(self):
        # Scenario: An entry that is picked already
        # Fails when: two `pick` calls of one open entry that run at the same time are both done, so the branch of one overwrites the other, or both are refused
        for number in range(ROUNDS):
            entry_id = self.add(dict(A, text="Round %d: an entry that two sessions pick." % number,
                                     where="src/upload.py:%d" % (100 + number)))
            branches = ["debt-first-%d" % number, "debt-second-%d" % number]
            results = self.at_once([["pick", entry_id, "--branch", branch]
                                    for branch in branches])
            codes = [done.returncode for done in results]
            self.assertEqual(sorted(codes), [0, 2], "round %d: exits %s\n%s"
                             % (number, codes, self.where(results[-1])))
            winner = branches[codes.index(0)]
            entry = self.entry(entry_id)
            self.assertEqual((entry.get("state"), pick_of(entry).get("branch")),
                             ("picked", winner), self.where(results[-1]))


class AnIdThatIsNotInTheLog(PickCase):

    def setUp(self):
        super().setUp()
        for entry in (A, B, C):
            self.add(entry)
        self.closed("D3")
        self.picked("D2", branch=OTHER_BRANCH)

    def test_a_pick_of_an_id_that_no_entry_holds_is_refused_and_writes_nothing(self):
        # Scenario: An id that is not in the log
        # Fails when: `pick D9`, an id that no entry of the project holds, exits other than 2, prints no one line on stderr that starts with `debt:`, or writes either file of the log
        self.assertRefused(self.pick("D9"), self.files())

    def test_a_pick_of_an_open_entry_and_an_unknown_id_picks_neither(self):
        # Scenario: An id that is not in the log
        # Fails when: `pick D1 D9` picks the open entry `D1` and refuses only `D9`, so the call is not all or none, or exits other than 2
        self.assertRefused(self.pick("D1", "D9"), self.files())

    def test_a_pick_of_an_id_that_stands_only_in_the_archive_is_refused(self):
        # Scenario: An id that is not in the log
        # Fails when: `pick D3`, an id that `debt.yaml` does not hold because it was closed, puts it back into the log, changes it in the archive, or exits other than 2
        self.assertRefused(self.pick("D3"), self.files())


class APickWithNoBranch(PickCase):

    def setUp(self):
        super().setUp()
        self.add(A)
        self.add(B)
        self.picked("D2", branch=OTHER_BRANCH)

    def test_a_pick_with_an_empty_branch_is_refused_and_writes_nothing(self):
        # Scenario: A pick with no branch
        # Fails when: `pick D1 --branch ""` picks `D1` with an empty branch, exits other than 2, or changes either file of the log
        self.assertRefused(self.pick("D1", branch=""), self.files())

    def test_a_pick_with_no_branch_option_is_refused_and_writes_nothing(self):
        # Scenario: A pick with no branch
        # Fails when: `pick D1` with no `--branch` picks `D1` with no branch, exits other than 2, or changes either file of the log
        self.assertRefused(self.debt("pick", "D1"), self.files())

    def test_a_pick_with_a_branch_that_starts_with_a_dash_is_refused_and_writes_nothing(self):
        # Scenario: A pick with no branch
        # Fails when: a pick with a branch that starts with `-`, such as `-x`, `-` or `--force`, given as `--branch=<name>` or as `--branch <name>`, picks `D1`, exits other than 2, or changes either file of the log
        for name in ("-x", "-", "--force"):
            with self.subTest(branch=name, form="--branch=<name>"):
                self.assertRefused(self.debt("pick", "D1", "--branch=" + name), self.files())
            with self.subTest(branch=name, form="--branch <name>"):
                self.assertRefused(self.debt("pick", "D1", "--branch", name), self.files())

    def test_a_branch_of_one_character_is_taken(self):
        # Scenario: A pick with no branch
        # Fails when: `pick D1 --branch x`, the shortest branch that is not empty, is refused, or keeps another branch than `x`
        done = self.picked("D1", branch="x")
        self.assertEqual(pick_of(self.entry("D1")).get("branch"), "x", self.where(done))

    def test_a_branch_with_a_dash_after_its_first_character_is_taken(self):
        # Scenario: A pick with no branch
        # Fails when: `pick D1 --branch x-`, a branch whose dash is not its first character, is refused as if it started with `-`, or keeps another branch than `x-`
        done = self.picked("D1", branch="x-")
        self.assertEqual(pick_of(self.entry("D1")).get("branch"), "x-", self.where(done))


class APickAndAnAddAtTheSameTime(PickCase):

    def test_a_pick_and_an_add_started_at_once_keep_the_picked_entry_and_the_new_entry(self):
        # Scenario: A pick and an add at the same time
        # Fails when: a `pick` and an `add` that run at the same time lose the new entry, lose the pick, so the entry is open again or holds no branch, or leave an entry with a field missing
        picks, adds = {}, {}
        for number in range(ROUNDS):
            target = dict(A, text="Round %d: an entry to pick." % number,
                          where="src/upload.py:%d" % (100 + number))
            entry_id = self.add(target)
            picks[entry_id] = ("debt-round-%d" % number, target)
            added = dict(C, text="Round %d: an entry added during the pick." % number,
                         where="src/upload.py:%d" % (200 + number))
            adds[added["text"]] = added
            results = self.at_once([["pick", entry_id, "--branch", picks[entry_id][0]],
                                    self.add_args(added)])
            for done in results:
                self.assertEqual(done.returncode, 0, "round %d: exit %s\nstdout:\n%s\nstderr:\n"
                                 "%s\n%s" % (number, done.returncode, done.stdout, done.stderr,
                                             self.where(done)))
        entries = self.by_id()
        for entry_id, (branch, target) in picks.items():
            with self.subTest(picked=entry_id):
                entry = entries.get(entry_id, {})
                self.assertEqual((entry.get("state"), pick_of(entry).get("branch")),
                                 ("picked", branch), entry)
                self.assertWhole(entry, target)
        by_text = {entry.get("text"): entry for entry in entries.values()}
        for text, added in adds.items():
            with self.subTest(added=text):
                entry = by_text.get(text, {})
                self.assertEqual(entry.get("state"), "open", entry)
                self.assertWhole(entry, added)

    def assertWhole(self, entry, given):
        """The entry holds the type, the text, the place and the why that `add` was given."""
        self.assertEqual({key: entry.get(key) for key in ("type", "text", "why")},
                         {key: given[key] for key in ("type", "text", "why")}, entry)
        self.assertPlace(entry.get("where"), given["where"])


# ---------------------------------------------------------------------------
# debt-log: Releasing an entry puts it back to open
# ---------------------------------------------------------------------------


class APickedEntryIsReleased(PickCase):

    def setUp(self):
        super().setUp()
        for entry in (A, B, C):
            self.add(entry)
        self.before = self.by_id()
        self.picked("D1", "D2")

    def test_release_sets_the_entry_back_to_open_with_no_branch(self):
        # Scenario: A picked entry is released
        # Fails when: after `release D1`, `D1` holds a state other than `open`, or still holds a pick with a branch
        done = self.released("D1")
        entry = self.entry("D1")
        self.assertEqual(entry.get("state"), "open", self.where(done))
        self.assertFalse(entry.get("picked"), "the released entry still holds a pick: %r"
                         % entry.get("picked"))

    def test_the_list_prints_the_released_entry_again_and_leaves_the_picked_one_out(self):
        # Scenario: A picked entry is released
        # Fails when: after `pick D1 D2` and `release D1`, `list` leaves out `D1`, prints the entry `D2` that stays picked, or leaves out the open entry `D3`
        self.released("D1")
        self.assertEqual([fields(line) for line in self.listed()], [row("D1", A), row("D3", C)])

    def test_release_prints_the_id_and_the_word_open(self):
        # Scenario: A picked entry is released
        # Fails when: `release D1` prints no line `D1 open`, or a line for another entry
        done = self.released("D1")
        self.assertEqual(self.words(done), [("D1", "open")], self.where(done))

    def test_a_release_of_two_picked_entries_sets_both_back_to_open(self):
        # Scenario: A picked entry is released
        # Fails when: `release D1 D2` leaves one of the two picked, or keeps a pick in one of them
        done = self.released("D1", "D2")
        for entry_id in ("D1", "D2"):
            with self.subTest(entry=entry_id):
                entry = self.entry(entry_id)
                self.assertEqual(entry.get("state"), "open", self.where(done))
                self.assertFalse(entry.get("picked"), entry)

    def test_the_released_entry_is_as_it_was_before_the_pick(self):
        # Scenario: A picked entry is released
        # Fails when: a release changes or loses a field that the entry held before its pick: its id, type, text, place, why, found or closed
        done = self.released("D1")
        self.assertEqual(without(self.entry("D1"), "picked"), without(self.before["D1"], "picked"),
                         self.where(done))

    def test_the_release_leaves_the_other_picked_entry_as_it_was(self):
        # Scenario: A picked entry is released
        # Fails when: `release D1` also releases `D2`, or changes its branch or the time of its pick
        picked = self.entry("D2")
        done = self.released("D1")
        self.assertEqual(self.entry("D2"), picked, self.where(done))

    def test_a_released_entry_can_be_picked_again_with_another_branch(self):
        # Scenario: A picked entry is released
        # Fails when: a released entry keeps a mark that makes the next pick refuse it as picked already, or keeps its old branch after the new pick
        self.released("D1")
        done = self.picked("D1", branch=OTHER_BRANCH)
        self.assertEqual(pick_of(self.entry("D1")).get("branch"), OTHER_BRANCH, self.where(done))


class AnOpenEntryIsReleased(PickCase):

    def setUp(self):
        super().setUp()
        for entry in (A, B, C):
            self.add(entry)
        self.closed("D3")
        self.picked("D2")

    def test_a_release_of_an_open_entry_is_refused_and_writes_nothing(self):
        # Scenario: An open entry is released
        # Fails when: `release D1`, an entry whose state is `open`, exits other than 2, prints no one line on stderr that starts with `debt:`, or changes either file of the log
        self.assertRefused(self.release("D1"), self.files())

    def test_a_release_of_a_picked_and_an_open_entry_releases_neither(self):
        # Scenario: An open entry is released
        # Fails when: `release D2 D1` releases the picked entry `D2` and refuses only `D1`, so the call is not all or none, or exits other than 2
        self.assertRefused(self.release("D2", "D1"), self.files())

    def test_a_release_of_an_id_that_is_no_picked_entry_of_the_log_is_refused(self):
        # Scenario: An open entry is released
        # Fails when: `release` of `D9`, an id that no entry holds, or of `D3`, an id that stands only in the archive, writes either file of the log or exits other than 2
        for entry_id in ("D9", "D3"):
            with self.subTest(id=entry_id):
                self.assertRefused(self.release(entry_id), self.files())


# ---------------------------------------------------------------------------
# debt-log: An entry says what, where, why and at which commit it was found
# ---------------------------------------------------------------------------


class TheSameDebtAsAPickedEntry(PickCase):

    def setUp(self):
        super().setUp()
        self.add(A)
        self.add(B)
        self.picked("D1")

    def test_an_entry_with_the_place_and_text_of_a_picked_entry_is_refused_and_names_it(self):
        # Scenario: The same debt as a picked entry
        # Fails when: `add` with the place and the text of the picked entry `D1` writes a second entry, exits other than 2, or does not name `D1` on stderr
        before = self.files()
        done = self.debt(*self.add_args(A))
        self.assertRefused(done, before)
        self.assertRegex(done.stderr, r"\bD1\b", self.where(done))

    def test_the_same_place_with_another_text_is_taken_while_the_entry_is_picked(self):
        # Scenario: The same debt as a picked entry
        # Fails when: `add` refuses an entry that shares only its place with a picked entry, as if the place alone made it the same debt
        self.assertEqual(self.add(dict(C, where=A["where"])), "D3")

    def test_the_same_text_at_another_place_is_taken_while_the_entry_is_picked(self):
        # Scenario: The same debt as a picked entry
        # Fails when: `add` refuses an entry that shares only its text with a picked entry, as if the text alone made it the same debt
        self.assertEqual(self.add(dict(A, where="src/upload.py:3")), "D3")

    def test_the_place_and_text_of_a_picked_entry_that_was_closed_are_taken_again(self):
        # Scenario: The same debt as a picked entry
        # Fails when: after the picked entry `D1` is closed, `add` with its place and text is refused, as if the archive held debt that is still picked, or takes an id other than `D3`
        self.closed("D1")
        self.assertEqual(self.add(A), "D3")


# ---------------------------------------------------------------------------
# debt-log: Closing an entry moves it to the archive
# ---------------------------------------------------------------------------


class APickedEntryIsFixed(PickCase):

    def setUp(self):
        super().setUp()
        self.add(A)
        self.add(B)
        self.picked("D1")

    def test_close_of_a_picked_entry_as_fixed_removes_it_from_debt_yaml(self):
        # Scenario: A picked entry is fixed
        # Fails when: `close D1 --as fixed` of the picked entry `D1` is refused as if only an open entry could close, leaves `D1` in `debt.yaml`, or loses the open entry `D2`
        done = self.closed("D1")
        self.assertEqual(self.ids(self.log_path()), ["D2"], self.where(done))

    def test_the_archive_holds_the_entry_with_the_state_fixed_its_branch_the_time_and_the_why(self):
        # Scenario: A picked entry is fixed
        # Fails when: after `close D1 --as fixed` of the picked entry, `debt.archive.yaml` holds no `D1`, or holds it with another state than `fixed`, without the branch `debt-findings-tidy` under picked, with no time of the call under closed, or with another why under closed than the one given
        start = datetime.now(timezone.utc)
        done = self.closed("D1")
        end = datetime.now(timezone.utc)
        archived = entries_in(self.archive_path())
        self.assertEqual([entry.get("id") for entry in archived], ["D1"], self.where(done))
        entry = archived[0]
        self.assertEqual((entry.get("state"), pick_of(entry).get("branch")), ("fixed", BRANCH),
                         entry)
        closed = entry.get("closed")
        self.assertIsInstance(closed, dict, entry)
        self.assertEqual(closed.get("why"), FIXED_WHY, entry)
        self.assertTimeOfCall(closed.get("at"), start, end, "the time under closed")

    def test_the_archived_entry_keeps_the_pick_that_the_log_held(self):
        # Scenario: A picked entry is fixed
        # Fails when: the close of a picked entry changes the branch or the time of its pick in the archive, or leaves its pick out
        picked = pick_of(self.entry("D1"))
        self.assertTrue(picked, "the picked entry holds no pick")
        done = self.closed("D1")
        archived = {entry.get("id"): entry for entry in entries_in(self.archive_path())}
        self.assertEqual(pick_of(archived.get("D1")), picked, self.where(done))


# ---------------------------------------------------------------------------
# debt-log: The debt tool lists the open entries
# ---------------------------------------------------------------------------


class APickedEntryIsNotListed(PickCase):
    """The log holds `D1` (code) and `D2` (docs) open, and `D3` (code) picked, each found by the
    change `alpha`."""

    def setUp(self):
        super().setUp()
        for entry in (A, B, C):
            self.add(entry, change="alpha")
        self.picked("D3")

    def test_list_prints_the_two_open_entries_and_no_line_for_the_picked_entry(self):
        # Scenario: A picked entry is not listed
        # Fails when: `list` prints a line for the picked entry `D3`, or prints other than the two lines of the open entries `D1` and `D2`
        self.assertEqual([fields(line) for line in self.listed()], [row("D1", A), row("D2", B)])

    def test_list_of_a_type_leaves_out_a_picked_entry_of_that_type(self):
        # Scenario: A picked entry is not listed
        # Fails when: `list --type code` prints the picked entry `D3` of the type `code` beside the open entry `D1`
        self.assertEqual([fields(line) for line in self.listed("--type", "code")],
                         [row("D1", A)])

    def test_list_of_a_change_leaves_out_a_picked_entry_of_that_change(self):
        # Scenario: A picked entry is not listed
        # Fails when: `list --change alpha` prints the picked entry `D3` that the change `alpha` found
        self.assertEqual([fields(line) for line in self.listed("--change", "alpha")],
                         [row("D1", A), row("D2", B)])

    def test_list_archive_prints_no_picked_entry(self):
        # Scenario: A picked entry is not listed
        # Fails when: `list --archive` prints the picked entry `D3`, as if a pick closed it
        self.assertEqual(self.listed("--archive"), [])


# ---------------------------------------------------------------------------
# Done when of S1: the tree check passes with `skills/debt/` in its list
# ---------------------------------------------------------------------------


class TheSkillFolderOfTheDebtSkill(unittest.TestCase):
    """The tree check over a copy of the repo tree: `skills/` holds exactly the folders of its
    list."""

    def test_a_tree_without_skills_debt_fails_the_tree_check(self):
        # Scenario: Done when of S1
        # Fails when: the list of skill folders of the tree check does not name `debt`, so a copy of the tree without `skills/debt/` exits 0 or gives no FAIL line that names `debt`
        copy = TreeCopy(self)
        shutil.rmtree(copy.path("skills/debt"), ignore_errors=True)
        res = run_check_tree(copy.root)
        named = [line for line in fail_lines(res.stdout) if "debt" in line]
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertTrue(named, "no FAIL line names debt; FAIL lines:\n%s"
                        % "\n".join(fail_lines(res.stdout)))

    def test_a_tree_with_skills_debt_passes_the_tree_check(self):
        # Scenario: Done when of S1
        # Fails when: the tree check gives a FAIL line or exits non-zero on a copy of the tree that holds `skills/debt/`, as when its list of skill folders does not name `debt`
        copy = TreeCopy(self)
        skill = copy.path("skills/debt/SKILL.md")
        if not skill.is_file():
            skill.parent.mkdir(parents=True, exist_ok=True)
            skill.write_text(SKILL_STAND_IN, encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertEqual(fail_lines(res.stdout), [], msg=res.stdout + res.stderr)
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)


if __name__ == "__main__":
    unittest.main()
