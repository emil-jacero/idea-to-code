"""Tests of the debt tool, slice S2 of debt-skill: the sorted list.

Seam (design.md, seam map, row The debt tool): the command line of `skills/slice-build/debt.py`,
run as a command inside a temporary git repo, with the home folder (the environment variable
`HOME`) set to a temporary folder, as maintainer/test_debt_log.py runs it. Git and the file system
are real. The temporary repo is RepoCase of maintainer/test_debt.py, with the helpers of DebtCase
of maintainer/test_debt_log.py and of PickCase of maintainer/test_debt_pick.py.

Expected values come from the debt-log spec of the change and from the interface sheet of
design.md, The debt tool:

- `list --sorted` prints the open entries in the pick order. The security entries come first, as
  the group `security`. Then one group per file: the file with the most entries first, a tie going
  to the file with the oldest entry, then to the path. Each group starts with the line `<group>
  <count>`, and each entry follows on a line `  <id>  <type>  <where>  <text>`, oldest first, with
  the text cut at 100 characters. A picked entry is left out. It writes nothing.

The contract that these tests read beyond the interface sheet (the code writer follows it), on
top of the contracts of maintainer/test_debt_log.py and maintainer/test_debt_pick.py:

- A line of `list --sorted` is a group line or an entry line, and a blank line is not read. A
  group line starts with no white space, and splits at each run of two or more spaces, or of
  tabs, into the name of its group and its count, a whole number. An entry line starts with white
  space; after it, the line splits as a line of `list` does, into its id, type, place and text.
  No entry line stands before the first group line.
- The group of a file is named by the path of the places of its entries, the part of `where`
  before its `:`, so `docs/guide.md:3-4` and `docs/guide.md:7` stand in the group
  `docs/guide.md`. A security entry stands in the group `security` only, and the count of the
  group of its file leaves it out.
- The count of a group is the number of its entry lines. A group holds at least one entry: a file
  whose entries are all picked, and a log with no open security entry, print no group line for
  it.
- The age of an entry is the time of its found, `found.at`, to the second, as `add` writes it:
  the oldest entry has the earliest time, and two entries found in one second are of one age. A
  test that compares the age of two entries waits for the turn of the second between their adds.
  The test of a tie of age adds its two entries in one second, and checks that the log holds one
  time for both.
- The tests fix no order of two entries of one age in one group: where two entries of one group
  may be of one age, the order of their lines and the order of their ids agree.
- The text of an entry line is the first 100 characters of the text of the entry, with nothing
  added; a text of 100 characters or fewer is printed whole.
- `list --sorted` writes nothing: the two files of the log hold the same bytes after it as
  before.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import re
import time
import unittest

from maintainer.test_debt import DEBT_ID, as_time
from maintainer.test_debt_log import fields
from maintainer.test_debt_pick import PickCase

WHY = "Two checks of one rule drift apart."

# A text of 400 characters, as long as the text of an entry that repeats its why: its first 100
# characters, which end inside a word, and the 300 after them, which start with no space.
HEAD = ("Smell: Long Function. upload() checks the name, the size and the type of the file, then "
        "stores it, a")
TAIL = ("nd on an error it logs the name twice and returns None, so a caller cannot tell a refused "
        "upload from a store that failed. Split the checks from the store, and return the error of "
        "each step to the caller as a value of its own, as the guide of the store says in its "
        "section on the result of each call.")
LONG = HEAD + TAIL


def entry(where, kind="code", text=None):
    """An entry of the type `kind` at the place `where`. Its text names the place, so no two
    entries of a test share one."""
    return {"type": kind, "text": text or "The entry at %s names a smell." % where,
            "where": where, "why": WHY}


class SortedCase(PickCase):
    """PickCase with the command `list --sorted`."""

    def sorted_list(self):
        """The call `list --sorted`, which must be done, and the lines that it printed that are
        not blank."""
        done = self.debt("list", "--sorted")
        self.assertDone(done)
        return done, [line for line in done.stdout.splitlines() if line.strip()]

    def groups(self):
        """The call `list --sorted` and the groups that it printed, in their order: (name, count,
        [the fields of each entry line])."""
        done, lines = self.sorted_list()
        found = []
        for line in lines:
            if line[0].isspace():
                self.assertTrue(found, "an entry line stands before the first group line\n"
                                + self.where(done))
                parts = fields(line)
                self.assertEqual(len(parts), 4, "the entry line %r holds no id, type, place and "
                                 "text\n%s" % (line, self.where(done)))
                found[-1][2].append(parts)
            else:
                parts = re.split(r"\t+|\s{2,}", line.strip())
                self.assertTrue(len(parts) == 2 and parts[1].isdigit(),
                                "the group line %r holds no name and count\n%s"
                                % (line, self.where(done)))
                found.append((parts[0], int(parts[1]), []))
        return done, found

    def assertGroups(self, expected):
        """`list --sorted` prints the groups `expected`, each (name, count, [the ids of its
        entries]), in this order."""
        done, found = self.groups()
        self.assertEqual([(name, count, [parts[0] for parts in rows])
                          for name, count, rows in found], expected, self.where(done))
        return done

    def assertTexts(self, expected):
        """`list --sorted` prints one group with one entry line, whose text is `expected`."""
        done, found = self.groups()
        texts = [parts[3] for _, _, rows in found for parts in rows]
        self.assertEqual(texts, [expected], self.where(done))

    def later(self):
        """Wait for the turn of the second, so that the next add is found in a later second than
        every add before it."""
        time.sleep(1.02 - time.time() % 1)

    def one_second(self, *given):
        """Add the entries `given`, in this order, in one second of the clock; their ids. An
        attempt whose adds run past the turn of a second closes its entries and tries again."""
        for _ in range(5):
            self.later()
            ids = [self.add(item) for item in given]
            seconds = {as_time(self.entry(entry_id).get("found", {}).get("at"))
                       for entry_id in ids}
            if len(seconds) == 1:
                return ids
            for entry_id in ids:
                self.closed(entry_id, "dropped", "The add ran past the turn of a second.")
        self.fail("five attempts did not add %d entries in one second" % len(given))


# ---------------------------------------------------------------------------
# debt-log: The sorted list puts security first and groups the entries by file
# ---------------------------------------------------------------------------


class SecurityComesFirst(SortedCase):

    def test_the_group_of_the_security_entry_comes_before_the_group_of_three_code_entries(self):
        # Scenario: Security comes first
        # Fails when: the sorted list prints the group of `a.py`, which holds three `code` entries, before the group `security` of the one `security` entry in `b.py`, which was added last, or prints that entry in a group `b.py`
        for line in (1, 2, 3):
            self.add(entry("a.py:%d" % line))
        self.add(entry("b.py:1", "security"))
        self.assertGroups([("security", 1, ["D4"]), ("a.py", 3, ["D1", "D2", "D3"])])

    def test_a_security_entry_stands_only_in_the_group_security(self):
        # Scenario: Security comes first
        # Fails when: the `security` entry `D3` of `a.py` is also printed in the group of `a.py`, or counted in it, so that `a.py` shows 3 entries in place of its 2 of the type `code`
        self.add(entry("a.py:1"))
        self.add(entry("a.py:2"))
        self.add(entry("a.py:3", "security"))
        self.add(entry("b.py:1"))
        self.assertGroups([("security", 1, ["D3"]), ("a.py", 2, ["D1", "D2"]),
                           ("b.py", 1, ["D4"])])

    def test_the_security_entries_of_two_files_stand_in_one_group_oldest_first(self):
        # Scenario: Security comes first
        # Fails when: the `security` entries of `z.py` and `a.py` are printed in two groups, in one group in the order of their paths or lines rather than oldest first, or after the group of the file `m.py`
        self.add(entry("z.py:5", "security"))
        self.later()
        self.add(entry("a.py:1", "security"))
        self.add(entry("m.py:1"))
        self.assertGroups([("security", 2, ["D1", "D2"]), ("m.py", 1, ["D3"])])


class TheFileWithTheMostEntriesComesFirst(SortedCase):

    def test_b_py_with_two_entries_comes_before_a_py_with_one(self):
        # Scenario: The file with the most entries comes first
        # Fails when: the group of `a.py`, whose one entry is the oldest and whose path comes first, is printed before the group of `b.py` with its two entries, or a group line gives another count than 2 for `b.py` and 1 for `a.py`
        self.add(entry("a.py:1"))
        self.add(entry("b.py:1"))
        self.add(entry("b.py:2"))
        self.assertGroups([("b.py", 2, ["D2", "D3"]), ("a.py", 1, ["D1"])])

    def test_a_tie_in_the_count_goes_to_the_file_with_the_oldest_entry(self):
        # Scenario: The file with the most entries comes first
        # Fails when: of `z.py` and `a.py`, each with two entries, the group of `a.py` is printed first, as a tie that goes to the path, or to the file with the newest entry, while `z.py` holds the oldest entry
        self.add(entry("z.py:1"))
        self.later()
        self.add(entry("a.py:1"))
        self.add(entry("a.py:2"))
        self.later()
        self.add(entry("z.py:2"))
        self.assertGroups([("z.py", 2, ["D1", "D4"]), ("a.py", 2, ["D2", "D3"])])

    def test_a_tie_in_the_count_and_the_age_goes_to_the_path(self):
        # Scenario: The file with the most entries comes first
        # Fails when: of `z.py` and `a.py`, each with one entry found in the same second, the group of `z.py`, whose entry was added first, is printed before the group of `a.py`, as a tie that goes to the id or to the order of the log rather than to the path
        z_id, a_id = self.one_second(entry("z.py:1"), entry("a.py:1"))
        self.assertGroups([("a.py", 1, [a_id]), ("z.py", 1, [z_id])])


class TheOldestEntryComesFirstInItsGroup(SortedCase):

    def test_the_older_entry_comes_first_although_the_newer_one_has_the_lower_line(self):
        # Scenario: The oldest entry comes first in its group
        # Fails when: in the group of `a.py`, the newer entry `D2` at line 2 is printed before the older entry `D1` at line 9, as when a group is sorted by its places, or newest first
        self.add(entry("a.py:9"))
        self.later()
        self.add(entry("a.py:2"))
        self.assertGroups([("a.py", 2, ["D1", "D2"])])

    def test_three_entries_of_one_file_stand_in_the_order_of_their_age(self):
        # Scenario: The oldest entry comes first in its group
        # Fails when: the three entries of `a.py` at the lines 5, 9 and 2, found in that order, are printed in another order than `D1`, `D2`, `D3`, as an order by line, up or down, or newest first gives
        self.add(entry("a.py:5"))
        self.later()
        self.add(entry("a.py:9"))
        self.later()
        self.add(entry("a.py:2"))
        self.assertGroups([("a.py", 3, ["D1", "D2", "D3"])])


# ---------------------------------------------------------------------------
# debt-log: The sorted list shows one short line per entry
# ---------------------------------------------------------------------------


class APickedEntryIsNotSorted(SortedCase):

    def test_the_sorted_list_prints_the_two_open_entries_and_not_the_picked_one(self):
        # Scenario: A picked entry is not sorted
        # Fails when: the sorted list prints the picked entry `D3`, or leaves out one of the open entries `D1` and `D2`
        self.add(entry("a.py:1"))
        self.add(entry("b.py:1"))
        self.add(entry("a.py:2"))
        self.picked("D3")
        done = self.assertGroups([("a.py", 1, ["D1"]), ("b.py", 1, ["D2"])])
        self.assertNotIn("D3", DEBT_ID.findall(done.stdout), self.where(done))

    def test_a_picked_entry_is_not_counted_in_the_group_of_its_file(self):
        # Scenario: A picked entry is not sorted
        # Fails when: the two picked entries of `b.py` are counted in its group, so that `b.py` shows 3 entries and comes before `a.py` with its 2 open entries
        for where in ("a.py:1", "a.py:2", "b.py:1", "b.py:2", "b.py:3"):
            self.add(entry(where))
        self.picked("D4", "D5")
        self.assertGroups([("a.py", 2, ["D1", "D2"]), ("b.py", 1, ["D3"])])

    def test_a_group_whose_entries_are_all_picked_is_not_printed(self):
        # Scenario: A picked entry is not sorted
        # Fails when: the sorted list prints a line for the group `security` or for the group `z.py`, each of which holds only a picked entry, such as a group line with the count 0
        self.add(entry("s.py:1", "security"))
        self.add(entry("a.py:1"))
        self.add(entry("z.py:1"))
        self.picked("D1", "D3")
        self.assertGroups([("a.py", 1, ["D2"])])


class ALongTextIsCut(SortedCase):

    def test_the_line_of_a_text_of_400_characters_holds_its_first_100_characters(self):
        # Scenario: A long text is cut
        # Fails when: the line of an entry whose text holds 400 characters prints the whole text, another number of its characters than 100, characters from the end of the text, or the first 100 characters with a mark of the cut added
        self.assertEqual((len(HEAD), len(LONG)), (100, 400))
        self.add(entry("a.py:1", text=LONG))
        self.assertTexts(HEAD)

    def test_the_log_still_holds_the_whole_text_and_the_sorted_list_writes_nothing(self):
        # Scenario: A long text is cut
        # Fails when: `list --sorted` writes the cut text into the log, or changes either file of the log in any other way, so that the entry no longer holds its text of 400 characters
        self.add(entry("a.py:1", text=LONG))
        self.add(entry("a.py:2"))
        self.closed("D2")
        before = self.files()
        done, _ = self.sorted_list()
        self.assertEqual(self.files(), before,
                         "a file of the log is not as it was\n" + self.where(done))
        self.assertEqual(self.entry("D1").get("text"), LONG, self.where(done))

    def test_a_text_of_100_characters_is_printed_whole(self):
        # Scenario: A long text is cut
        # Fails when: a text of exactly 100 characters, which the cut leaves whole, loses a character, or gains a mark of a cut
        self.assertEqual(len(HEAD), 100)
        self.add(entry("a.py:1", text=HEAD))
        self.assertTexts(HEAD)

    def test_a_text_of_101_characters_loses_its_last_character(self):
        # Scenario: A long text is cut
        # Fails when: a text of 101 characters, the shortest that the cut takes, is printed whole, or cut to another length than its first 100 characters
        text = HEAD + TAIL[0]
        self.assertEqual(len(text), 101)
        self.add(entry("a.py:1", text=text))
        self.assertTexts(HEAD)


# ---------------------------------------------------------------------------
# Done when of S2: security first, then the files by count, oldest first, cut, no picked entry
# ---------------------------------------------------------------------------


class TheSortedListOfAMixedLog(SortedCase):
    """The log holds one entry of each type and three files, one entry with a text of 400
    characters, and one picked entry."""

    def setUp(self):
        super().setUp()
        self.add(entry("src/upload.py:9"))
        self.add(entry("docs/guide.md:3-4", "docs"))
        self.add(entry("src/upload.py:1", "security"))
        self.later()
        self.add(entry("src/upload.py:2", text=LONG))
        self.add(entry("docs/guide.md:7", "docs"))
        self.add(entry("tests/test_upload.py:4", "test"))
        self.add(entry("src/upload.py:12"))
        self.picked("D6")

    def test_the_sorted_list_prints_every_group_in_the_pick_order_with_its_short_lines(self):
        # Scenario: Done when of S2
        # Fails when: `list --sorted` prints the group of the security entry `D3` after a group of a file, the group `docs/guide.md` with 2 entries before `src/upload.py` with 3, an entry of a group out of the order of its age, the text of `D4` past its first 100 characters, an entry line without its id, type, place and text in that order, or a line of the picked entry `D6` and its file
        def line(entry_id, where, kind="code", text=None):
            return (entry_id, kind, where, text or "The entry at %s names a smell." % where)

        done, found = self.groups()
        self.assertEqual(found, [
            ("security", 1, [line("D3", "src/upload.py:1", "security")]),
            ("src/upload.py", 3, [line("D1", "src/upload.py:9"),
                                  line("D4", "src/upload.py:2", text=HEAD),
                                  line("D7", "src/upload.py:12")]),
            ("docs/guide.md", 2, [line("D2", "docs/guide.md:3-4", "docs"),
                                  line("D5", "docs/guide.md:7", "docs")]),
        ], self.where(done))


if __name__ == "__main__":
    unittest.main()
