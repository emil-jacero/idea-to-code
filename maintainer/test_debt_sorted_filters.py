"""Tests of the debt tool, slice S2 of debt-skill, fix round 1 after verify: the sorted list takes
the filters of the list.

Seam (design.md, seam map, row The debt tool): the command line of `skills/slice-build/debt.py`,
run as a command inside a temporary git repo, with the home folder (the environment variable
`HOME`) set to a temporary folder, as maintainer/test_debt_sorted.py runs it. Git and the file
system are real. The helpers are those of SortedCase of maintainer/test_debt_sorted.py, and
FilteredCase below gives its call `list --sorted` the options of a filter.

Expected values come from the debt-log spec of the change, the requirement The sorted list takes
the filters of the list, and from the interface sheet of design.md, The debt tool:

- `list --sorted` takes `--type` and `--change` as the plain `list` does, and sorts only the
  entries they keep, in the groups and the order of the sorted list: the group `security` first,
  then one group per file, the file with the most entries first, a tie going to the file with the
  oldest entry, then to the path.
- `list --sorted` refuses `--archive`: one line on stderr that starts with `debt:`, nothing
  written, exit 2.

The contract that these tests read beyond the interface sheet is the contract of
maintainer/test_debt_sorted.py, with one more point:

- The count of a group and the order of the groups come from the entries that the filters keep:
  an entry that a filter leaves out is in no group and in no count.

The code of S2 shows each of these behaviours already: each test is a guard test, and says so in
a `Guard:` line.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import unittest

from maintainer.test_debt import DEBT_ID
from maintainer.test_debt_sorted import SortedCase, entry


class FilteredCase(SortedCase):
    """SortedCase whose call `list --sorted` takes the options of a filter."""

    options = ()

    def sorted_list(self):
        """The call `list --sorted` with the options of the test, which must be done, and the
        lines that it printed that are not blank."""
        done = self.debt("list", "--sorted", *self.options)
        self.assertDone(done)
        return done, [line for line in done.stdout.splitlines() if line.strip()]

    def assertSorted(self, options, expected):
        """`list --sorted` with the options `options` prints the groups `expected`, each (name,
        count, [the ids of its entries]), in this order."""
        self.options = options
        return self.assertGroups(expected)


# ---------------------------------------------------------------------------
# debt-log: The sorted list takes the filters of the list
# ---------------------------------------------------------------------------


class ASortedListOfOneType(FilteredCase):

    def test_the_sorted_list_of_the_type_code_prints_a_py_and_b_py_each_with_one_entry(self):
        # Scenario: A sorted list of one type
        # Fails when: `list --sorted --type code` prints a line for the `test` entry `D2` of `a.py`, counts it in the group of `a.py`, or leaves out the `code` entry of `a.py` or of `b.py`
        # Guard: the code of S2 filters the sorted list by `--type` already.
        self.add(entry("a.py:1"))
        self.add(entry("a.py:2", "test"))
        self.add(entry("b.py:1"))
        done = self.assertSorted(("--type", "code"), [("a.py", 1, ["D1"]), ("b.py", 1, ["D3"])])
        self.assertNotIn("D2", DEBT_ID.findall(done.stdout), self.where(done))

    def test_the_groups_of_one_type_are_counted_and_ordered_by_the_entries_of_that_type(self):
        # Scenario: A sorted list of one type
        # Fails when: `list --sorted --type code` counts or orders the groups by every open entry of their file, so `a.py`, which holds one `code` entry and two `test` entries, comes before `b.py` with its two `code` entries
        # Guard: the code of S2 filters the entries before it groups and counts them.
        self.add(entry("a.py:1"))
        self.add(entry("a.py:2", "test"))
        self.add(entry("a.py:3", "test"))
        self.add(entry("b.py:1"))
        self.add(entry("b.py:2"))
        self.assertSorted(("--type", "code"), [("b.py", 2, ["D4", "D5"]), ("a.py", 1, ["D1"])])

    def test_the_sorted_list_of_the_type_security_prints_only_the_group_security(self):
        # Scenario: A sorted list of one type
        # Fails when: `list --sorted --type security` prints a group of a file, such as `a.py` or `b.py` with their `code` entries, beside the group `security`, or leaves out the `security` entry `D2`
        # Guard: the code of S2 filters the sorted list by `--type` already.
        self.add(entry("a.py:1"))
        self.add(entry("b.py:1", "security"))
        self.add(entry("b.py:2"))
        self.assertSorted(("--type", "security"), [("security", 1, ["D2"])])

    def test_the_sorted_list_of_the_type_code_prints_no_group_security(self):
        # Scenario: A sorted list of one type
        # Fails when: `list --sorted --type code` prints the group `security` of the `security` entry `D1`, as if the group `security` stood outside the filter of the type
        # Guard: the code of S2 filters the sorted list by `--type` already.
        self.add(entry("s.py:1", "security"))
        self.add(entry("a.py:1"))
        self.assertSorted(("--type", "code"), [("a.py", 1, ["D2"])])


class ASortedListOfOneChange(FilteredCase):

    def test_the_sorted_list_of_the_change_alpha_prints_its_two_entries_in_the_pick_order(self):
        # Scenario: A sorted list of one change
        # Fails when: `list --sorted --change alpha` prints a line for the entry `D3` that the change `beta` found, or counts it in the group of `b.py`, so that `b.py` comes first with the count 2, or leaves out an entry of `alpha`
        # Guard: the code of S2 filters the sorted list by `--change` already.
        self.add(entry("a.py:1"), change="alpha")
        self.add(entry("b.py:1"), change="alpha")
        self.add(entry("b.py:2"), change="beta")
        done = self.assertSorted(("--change", "alpha"),
                                 [("a.py", 1, ["D1"]), ("b.py", 1, ["D2"])])
        self.assertNotIn("D3", DEBT_ID.findall(done.stdout), self.where(done))

    def test_a_sorted_list_of_a_type_and_a_change_keeps_only_the_entries_that_match_both(self):
        # Scenario: A sorted list of one change
        # Fails when: `list --sorted --type code --change alpha` keeps the `test` entry `D2` of `alpha` or the `code` entry `D3` of `beta`, as when the sorted list applies only one of its two filters, or keeps an entry that either filter keeps
        # Guard: the code of S2 applies both filters to the sorted list already.
        self.add(entry("a.py:1"), change="alpha")
        self.add(entry("a.py:2", "test"), change="alpha")
        self.add(entry("a.py:3"), change="beta")
        self.assertSorted(("--type", "code", "--change", "alpha"), [("a.py", 1, ["D1"])])


class ASortedListOfTheArchive(SortedCase):

    def test_the_sorted_list_of_the_archive_is_refused_and_writes_nothing(self):
        # Scenario: A sorted list of the archive
        # Fails when: `list --sorted --archive` exits other than 2, prints other than one line on stderr that starts with `debt:`, prints an entry of the log or of the archive, or changes either file of the log
        # Guard: the code of S2 refuses `--sorted` with `--archive` already.
        self.add(entry("a.py:1"))
        self.add(entry("a.py:2"))
        self.closed("D2")
        before = self.files()
        done = self.debt("list", "--sorted", "--archive")
        self.assertRefused(done, before)
        self.assertEqual(DEBT_ID.findall(done.stdout), [], self.where(done))

    def test_the_sorted_list_of_the_archive_is_refused_in_a_project_with_no_log(self):
        # Scenario: A sorted list of the archive
        # Fails when: `list --sorted --archive` in a project with no log exits 0 and prints nothing, as when the refusal waits for a log to read, or writes a file of the log
        # Guard: the code of S2 refuses `--sorted` with `--archive` already.
        self.assertRefusedBothWays("list", "--sorted", "--archive")


if __name__ == "__main__":
    unittest.main()
