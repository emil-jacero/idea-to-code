"""Tests of the debt tool, slice S2 of verify-passes-and-findings: the debt log in full.

Seam: the command line of `skills/slice-build/debt.py`, run as a command inside a temporary git
repo, with the home folder (the environment variable `HOME`) set to a temporary folder (design.md,
seam map, row The debt tool). Git and the file system are real. The temporary repo is RepoCase of
maintainer/test_debt.py.

Expected values come from the debt-log spec of the change and from the interface sheet of
design.md, The debt tool:

- `path` prints the path of the log, `<home>/.i2c/debt/<project>/debt.yaml`, where `<project>` is
  the path of the main checkout with each `/` turned into `-`, so every worktree of a repo writes
  one log. `--root <folder>` names another repo.
- `add --type <security|code|test|docs> --text <one line> --where <path>:<line>[-<line>] --why
  <one sentence> --commit <hash> [--change <name> --pass <n> --check <check> --finding <id>]
  [--thread-id <id>] [--thread-name <name>]` writes one open entry and prints its id. The thread
  is the thread of the run in the Inbox, as the caller gives it; the tool takes the project
  itself.
- `list [--type <type>] [--change <name>] [--archive]` prints one line per entry, `<id>  <type>
  <where>  <text>`, sorted by id; with `--archive`, the closed entries.
- `close <id> --as <fixed|dropped> --why <one sentence>` moves the entry from the log to
  `debt.archive.yaml` beside it, and prints its id and state.
- An entry holds `id`, `type`, `state` (`open`, `fixed` or `dropped`), `text`, `where`, `why`,
  `found: { at, commit, project, thread_id, thread_name, change, pass, check, finding }` and
  `closed: { at, why }`. The `project` of the found is the folder name of the main checkout of
  the repo, in the main checkout and in each worktree: not the `<project>` of the path of the
  log, and no path. `thread_id` and `thread_name` are empty when the caller gives none. The ids
  run `D1`, `D2` and on, and no id is used twice in a project, the archive included.
- Exit codes: 0 done; 1 a write that failed, with one line on stderr that starts with `debt:`, and
  both files as they were; 2 a refusal, with one line on stderr that starts with `debt:`, and
  nothing written: an unknown type or state, an empty text or why, a place with no line, no
  commit, an open entry with the same place and text, an id that is not open.
- Each write holds a lock and writes the whole file or nothing. A close writes the archive first,
  then the log; an id that stands in both files counts as closed, and the next write removes it
  from the log.

The contract that these tests read beyond the interface sheet (the code writer follows it):

- A file is read as RepoCase of maintainer/test_debt.py reads it: its entries are the mappings
  whose `id` is `D<n>`, and the form of the YAML beyond the fields stays hidden. No test writes
  either file by hand: a test that needs a state of the files makes it with the tool, and copies
  back the bytes that the tool wrote before.
- "Nothing written" and "as they were" are said of the two files of the log, `debt.yaml` and
  `debt.archive.yaml`: each holds the same bytes as before the call, or stays missing. A lock of
  the tool is neither of the two files.
- A line of `list` splits at each run of two or more spaces, or of tabs, into its id, type, place
  and text, in that order, with no line before or after the entries. A line of `list --archive`
  holds one id, and the state of its entry as a word of its own.
- `close` prints the id and the state, each as a word of its own.
- A refusal or a failed write prints one line on stderr, and it starts with `debt:`.
- A close of an id that stands in both files is the close of an id that is not open: exit 2.
- An empty thread id or thread name is YAML `null`, as `change` and `pass` are null in the found
  of an entry added with no `--change`: the key stands in the found, with no value. The folder
  name of the main checkout of RepoCase is `repo`, and the linked worktree of these tests stands
  in the folder `side` beside it.
- Two calls at once: each runs `debt.py` as its own process, as `__main__`, with its own folder
  first on `sys.path`; each waits at a start line until both are ready, so their reads and writes
  meet. A write that fails partway is a write past the limit of the size of a file
  (`RLIMIT_FSIZE`) of the process of the tool, a limit below the size of the old file, so a write
  in place that stops there leaves a part of the file.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path

from maintainer.test_debt import DEBT, DEBT_ID, RepoCase, entries_in

try:
    import resource
except ImportError:  # not a POSIX platform
    resource = None

LOG = "debt.yaml"
ARCHIVE = "debt.archive.yaml"

AS_ROOT = hasattr(os, "geteuid") and os.geteuid() == 0
ROOT_REASON = "root can write a folder with no write mode"
NO_LIMIT_REASON = "no limit of the size of a file on this platform"

# The entries of these tests. No text holds the word of a state.
A = {"type": "code", "text": "The upload checks the name in two places.",
     "where": "src/upload.py:2", "why": "Two checks of one rule drift apart."}
B = {"type": "docs", "text": "The guide names no dry run.",
     "where": "docs/guide.md:3-4", "why": "A reader cannot find the flag."}
C = {"type": "code", "text": "The upload returns what the store returns, unchecked.",
     "where": "src/upload.py:4", "why": "A store error reaches the caller raw."}
D = {"type": "test", "text": "The test asserts False with no input.",
     "where": "tests/test_upload.py:4", "why": "The test cannot pass, so it proves nothing."}
E = {"type": "security", "text": "The name reaches the store with no check for a path.",
     "where": "src/upload.py:1", "why": "A name like ../x writes outside the store."}
F = {"type": "docs", "text": "The guide does not say what an upload returns.",
     "where": "docs/guide.md:3", "why": "A reader guesses the result."}
G = {"type": "test", "text": "No test uploads a file with an empty name.",
     "where": "tests/test_upload.py:3", "why": "The refusal of an empty name has no test."}

FIXED_WHY = "The name is checked in one place now."
DROPPED_WHY = "The guide is rewritten in the next change."

# The thread of a run in the Inbox, as the session gives it: a Plannotator message id and a name
# of free text.
THREAD_ID = "msg_01ABCDEFGHJKMNPQRSTVWXYZ01"
THREAD_NAME = "Upload: Verify"
THREAD = {"thread-id": THREAD_ID, "thread-name": THREAD_NAME}
# The folder name of the main checkout that RepoCase makes, `<tmp>/repo`.
PROJECT = "repo"
# What origin() gives for a key that the found does not hold.
MISSING = "<no such key>"

ROUNDS = 6

# The start line of two calls at once: the process loads what the tool loads, says that it is
# ready, waits for the word go, and then runs the tool as its command line runs it.
START = """\
import os, sys, time
import argparse, datetime, pathlib, re, subprocess, tempfile, yaml
try:
    import fcntl
except ImportError:
    pass
script, ready, go = sys.argv[1:4]
open(ready, "w").close()
while not os.path.exists(go):
    time.sleep(0.001)
sys.argv = [script] + sys.argv[4:]
sys.path[0] = os.path.dirname(script)
import runpy
runpy.run_path(script, run_name="__main__")
"""


def fields(line):
    """The fields of a line of `list`: id, type, place and text."""
    return tuple(re.split(r"\t+|\s{2,}", line.strip(), maxsplit=3))


def row(entry_id, entry):
    return (entry_id, entry["type"], entry["where"], entry["text"])


def origin(entry):
    """The project, the thread id and the thread name of the found of an entry; MISSING for a key
    that the found does not hold."""
    found = entry.get("found")
    found = found if isinstance(found, dict) else {}
    return {key: found.get(key, MISSING) for key in ("project", "thread_id", "thread_name")}


def thread_of(entry):
    """The thread id and the thread name of the found of an entry."""
    return {key: value for key, value in origin(entry).items() if key != "project"}


class DebtCase(RepoCase):
    """RepoCase with the archive of the log, and the commands `close` and `list`."""

    def archive_path(self):
        return self.log_path().parent / ARCHIVE

    def ids(self, path):
        return [entry.get("id") for entry in entries_in(path)]

    def files(self):
        """The bytes of the two files of the log; None for a file that is missing."""
        return {path.name: path.read_bytes() if path.is_file() else None
                for path in (self.log_path(), self.archive_path())}

    def where(self, done):
        archive = self.archive_path()
        return "%s\ndebt.archive.yaml:\n%s" % (
            super().where(done),
            archive.read_text(encoding="utf-8") if archive.is_file() else "<none>")

    def add(self, entry, **extra):
        """`add` of the entry, which must be done; the one id that it printed."""
        done = self.add_entry(**dict(entry, **extra))
        self.assertDone(done)
        printed = DEBT_ID.findall(done.stdout)
        self.assertEqual(len(printed), 1, self.where(done))
        return printed[0]

    def add_in(self, folder, entry):
        args = ["add"]
        for key, value in dict(entry, commit=self.head()).items():
            args += ["--" + key, value]
        return self.tool(DEBT, *args, cwd=folder)

    def the_entry(self, done):
        """The one entry of the log, after the call `done`, which must be done."""
        self.assertDone(done)
        entries = self.entries()
        self.assertEqual(len(entries), 1, "the log holds %d entries\n%s"
                         % (len(entries), self.where(done)))
        return entries[0]

    def add_args(self, entry, **given):
        """The words of `add` for the entry; a value None leaves its option out."""
        options = dict(entry, commit=self.head())
        options.update(given)
        args = ["add"]
        for key, value in options.items():
            if value is not None:
                args += ["--" + key, value]
        return args

    def close(self, entry_id, state="fixed", why=FIXED_WHY):
        return self.debt("close", entry_id, "--as", state, "--why", why)

    def closed(self, entry_id, state="fixed", why=FIXED_WHY):
        """`close`, which must be done."""
        done = self.close(entry_id, state, why)
        self.assertDone(done)
        return done

    def listed(self, *options):
        """The lines that `list` prints, which must be done."""
        done = self.debt("list", *options)
        self.assertDone(done)
        return [line for line in done.stdout.splitlines() if line.strip()]

    def assertRefused(self, done, before, code=2):
        self.assertEqual(done.returncode, code, self.where(done))
        lines = [line for line in done.stderr.splitlines() if line.strip()]
        self.assertTrue(len(lines) == 1 and lines[0].startswith("debt:"),
                        "stderr is not one line that starts with debt:\n" + self.where(done))
        self.assertEqual(self.files(), before,
                         "a file of the log is not as it was\n" + self.where(done))

    def assertRefusedBothWays(self, *args):
        """The call is refused in a project with no log, and again when its log holds an entry."""
        before = self.files()
        self.assertEqual(before, {LOG: None, ARCHIVE: None})
        self.assertRefused(self.debt(*args), before)
        self.add(D)
        before = self.files()
        self.assertRefused(self.debt(*args), before)

    def read_only(self, folder):
        folder.chmod(0o555)
        self.addCleanup(folder.chmod, 0o755)

    def debt_limited(self, limit, *args):
        """The debt tool in a process that cannot write a file past `limit` bytes."""
        def cap():
            resource.setrlimit(resource.RLIMIT_FSIZE, (limit, limit))
        return subprocess.run([sys.executable, str(DEBT), *args], cwd=self.repo, env=self.env(),
                              capture_output=True, text=True, timeout=120, preexec_fn=cap)

    def at_once(self, calls):
        """Run each call of the debt tool in a process of its own, all started at one time."""
        folder = Path(tempfile.mkdtemp(prefix="start-", dir=self.tmp))
        go = folder / "go"
        started = []
        for number, args in enumerate(calls):
            ready = folder / ("ready-%d" % number)
            started.append((ready, subprocess.Popen(
                [sys.executable, "-c", START, str(DEBT), str(ready), str(go), *args],
                cwd=self.repo, env=self.env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True)))
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline and not all(ready.exists() for ready, _ in started):
            if any(process.poll() is not None for _, process in started):
                break
            time.sleep(0.01)
        go.write_text("", encoding="utf-8")
        results = []
        for _, process in started:
            out, err = process.communicate(timeout=120)
            results.append(subprocess.CompletedProcess(process.args, process.returncode, out,
                                                       err))
        return results


# ---------------------------------------------------------------------------
# debt-log: The debt log is one file per project
# ---------------------------------------------------------------------------


class TwoWorktreesOfOneRepo(DebtCase):

    def setUp(self):
        super().setUp()
        self.side = self.tmp / "side"
        self.git("worktree", "add", "-q", "-b", "side", str(self.side))

    def test_an_entry_of_the_main_checkout_and_one_of_a_linked_worktree_stand_in_one_log(self):
        # Scenario: Two worktrees of one repo
        # Fails when: an entry added in a linked worktree in another folder lands in a log of its own, beside the log of the main checkout, so the two entries of one repo stand in two logs
        self.add(A)
        done = self.add_in(self.side, C)
        self.assertDone(done)
        self.assertEqual(sorted(entry.get("text") for entry in self.entries()),
                         sorted([A["text"], C["text"]]), self.where(done))
        self.assertEqual(sorted(os.listdir(self.home / ".i2c" / "debt")), [self.project()],
                         self.where(done))

    def test_a_worktree_inside_the_folder_of_the_main_checkout_writes_the_same_log(self):
        # Scenario: Two worktrees of one repo
        # Fails when: an entry added in a worktree that stands inside the folder of the main checkout, as `.claude/worktrees/<name>` does, lands in another log than the log of the main checkout
        nested = self.repo / ".claude" / "worktrees" / "nested"
        nested.parent.mkdir(parents=True)
        self.git("worktree", "add", "-q", "-b", "nested", str(nested))
        self.add(A)
        done = self.add_in(nested, C)
        self.assertDone(done)
        self.assertEqual(sorted(entry.get("text") for entry in self.entries()),
                         sorted([A["text"], C["text"]]), self.where(done))

    def test_path_prints_one_log_in_the_main_checkout_and_in_a_linked_worktree(self):
        # Scenario: Two worktrees of one repo
        # Fails when: `path` prints another log in a linked worktree than in the main checkout of the same repo
        main = self.debt("path")
        side = self.tool(DEBT, "path", cwd=self.side)
        self.assertDone(main)
        self.assertDone(side)
        self.assertEqual(os.path.realpath(side.stdout.strip()),
                         os.path.realpath(main.stdout.strip()), self.where(side))

    def test_list_in_a_linked_worktree_prints_the_entry_of_the_main_checkout(self):
        # Scenario: Two worktrees of one repo
        # Fails when: `list` in a linked worktree leaves out an open entry that was added in the main checkout of the same repo
        first = self.add(A)
        done = self.tool(DEBT, "list", cwd=self.side)
        self.assertDone(done)
        lines = [line for line in done.stdout.splitlines() if line.strip()]
        self.assertEqual([fields(line) for line in lines], [row(first, A)], self.where(done))

    def test_a_clone_in_another_folder_keeps_a_log_of_its_own(self):
        # Scenario: Two worktrees of one repo
        # Fails when: an entry added in a clone of the repo, which is a main checkout of its own in another folder, lands in the log of the first repo as if the clone were a worktree of it
        clone = self.tmp / "clone"
        self.git("clone", "-q", str(self.repo), str(clone))
        done = self.add_in(clone, C)
        self.assertDone(done)
        clone_log = self.log_path(str(clone.resolve()).replace("/", "-"))
        self.assertEqual([entry.get("text") for entry in entries_in(clone_log)], [C["text"]],
                         self.where(done))
        self.assertFalse(self.log_path().exists(), self.where(done))


class ThePathOfTheLog(DebtCase):

    def test_path_prints_debt_yaml_in_the_debt_folder_of_the_project(self):
        # Scenario: The path of the log
        # Fails when: `path` prints no path, more than one line, or another path than `<home>/.i2c/debt/<project>/debt.yaml`, or exits non-zero
        done = self.debt("path")
        self.assertDone(done)
        lines = done.stdout.strip().splitlines()
        self.assertEqual(len(lines), 1, self.where(done))
        self.assertEqual(os.path.realpath(lines[0].strip()), os.path.realpath(self.log_path()),
                         self.where(done))

    def test_the_file_that_path_prints_is_the_file_that_add_writes(self):
        # Scenario: The path of the log
        # Fails when: `add` writes its entry into another file than the one that `path` prints
        printed = self.debt("path")
        self.assertDone(printed)
        self.add(A)
        self.assertEqual([entry.get("text") for entry in entries_in(printed.stdout.strip())],
                         [A["text"]], self.where(printed))

    def test_path_with_root_names_the_log_of_that_repo_from_a_folder_outside_it(self):
        # Scenario: The path of the log
        # Fails when: `path --root <repo>`, run in a folder outside every repo, prints another path than the log of that repo, or exits non-zero
        elsewhere = self.tmp / "elsewhere"
        elsewhere.mkdir()
        done = self.tool(DEBT, "--root", str(self.repo), "path", cwd=elsewhere)
        self.assertDone(done)
        self.assertEqual(os.path.realpath(done.stdout.strip()), os.path.realpath(self.log_path()),
                         self.where(done))


# ---------------------------------------------------------------------------
# debt-log: An entry says what, where, why and at which commit it was found
# ---------------------------------------------------------------------------


class AnEntryWithNoCommit(DebtCase):

    def test_add_with_no_commit_option_is_refused_with_exit_2_and_writes_nothing(self):
        # Scenario: An entry with no commit
        # Fails when: `add` with no `--commit` writes an entry or creates a file of the log, exits other than 2, or prints no one line on stderr that starts with `debt:`
        self.assertRefusedBothWays(*self.add_args(A, commit=None))

    def test_add_with_an_empty_or_blank_commit_is_refused_with_exit_2_and_writes_nothing(self):
        # Scenario: An entry with no commit
        # Fails when: `add` with an empty or blank `--commit` value takes the entry as if a commit were given
        for value in ("", "   "):
            with self.subTest(commit=value):
                self.assertRefused(self.debt(*self.add_args(A, commit=value)), self.files())
        self.add(D)
        for value in ("", "   "):
            with self.subTest(commit=value, log="holds an entry"):
                self.assertRefused(self.debt(*self.add_args(A, commit=value)), self.files())


class AnEntryWithNoWhy(DebtCase):

    def test_add_with_an_empty_or_blank_why_is_refused_with_exit_2_and_writes_nothing(self):
        # Scenario: An entry with no why
        # Fails when: `add` with an empty or blank `--why` writes an entry or creates a file of the log, or exits other than 2
        for value in ("", "  "):
            with self.subTest(why=value):
                self.assertRefused(self.debt(*self.add_args(A, why=value)), self.files())
        self.add(D)
        for value in ("", "  "):
            with self.subTest(why=value, log="holds an entry"):
                self.assertRefused(self.debt(*self.add_args(A, why=value)), self.files())

    def test_add_with_no_why_option_is_refused_with_exit_2_and_writes_nothing(self):
        # Scenario: An entry with no why
        # Fails when: `add` with no `--why` option at all takes the entry with no sentence on why it is debt
        self.assertRefusedBothWays(*self.add_args(A, why=None))

    def test_add_with_a_place_that_names_no_line_is_refused_with_exit_2_and_writes_nothing(self):
        # Scenario: An entry with no why
        # Fails when: `add` takes a place that names a file and no line, such as `src/upload.py`, `src/upload.py:` or `src/upload.py:two`, and writes the entry
        places = ("src/upload.py", "src/upload.py:", "src/upload.py:two")
        for place in places:
            with self.subTest(where=place):
                self.assertRefused(self.debt(*self.add_args(A, where=place)), self.files())
        self.add(D)
        for place in places:
            with self.subTest(where=place, log="holds an entry"):
                self.assertRefused(self.debt(*self.add_args(A, where=place)), self.files())


class AnUnknownType(DebtCase):

    def test_add_with_the_type_design_is_refused_with_exit_2_and_writes_nothing(self):
        # Scenario: An unknown type
        # Fails when: `add --type design` writes an entry or creates a file of the log, or exits other than 2
        self.assertRefusedBothWays(*self.add_args(A, type="design"))

    def test_the_refusal_of_the_type_design_names_the_four_types(self):
        # Scenario: An unknown type
        # Fails when: the refusal of `add --type design` does not name each of the types `security`, `code`, `test` and `docs` on stderr
        done = self.debt(*self.add_args(A, type="design"))
        self.assertEqual(done.returncode, 2, self.where(done))
        for kind in ("security", "code", "test", "docs"):
            with self.subTest(type=kind):
                self.assertRegex(done.stderr, r"\b%s\b" % kind, self.where(done))

    def test_each_of_the_four_types_is_taken(self):
        # Scenario: An unknown type
        # Fails when: `add` refuses one of the four types `security`, `code`, `test` and `docs`, or keeps another type than the one given
        for entry in (E, A, D, B):
            with self.subTest(type=entry["type"]):
                self.add(entry)
        self.assertEqual([entry.get("type") for entry in self.entries()],
                         ["security", "code", "test", "docs"])


class TheSameDebtTwice(DebtCase):

    def test_an_entry_with_the_place_and_text_of_an_open_entry_is_refused_and_names_it(self):
        # Scenario: The same debt twice
        # Fails when: `add` with the place and the text of an open entry writes a second entry, exits other than 2, or does not name the open entry `D1` on stderr
        self.add(A)
        before = self.files()
        done = self.debt(*self.add_args(A))
        self.assertRefused(done, before)
        self.assertRegex(done.stderr, r"\bD1\b", self.where(done))

    def test_the_same_place_and_text_with_another_type_why_and_commit_is_refused(self):
        # Scenario: The same debt twice
        # Fails when: `add` takes an entry whose place and text are those of an open entry because its type, its why or its commit differ
        self.add(A)
        self.write("README.md", "A second commit.\n")
        self.commit("docs: change the readme")
        before = self.files()
        done = self.debt(*self.add_args(A, type="test", why="Another reader saw it too."))
        self.assertRefused(done, before)

    def test_the_same_place_with_another_text_is_taken(self):
        # Scenario: The same debt twice
        # Fails when: `add` refuses an entry that shares only its place with an open entry, as if the place alone made it the same debt
        self.add(A)
        self.add(dict(C, where=A["where"]))
        self.assertEqual(self.ids(self.log_path()), ["D1", "D2"])

    def test_the_same_text_at_another_place_is_taken(self):
        # Scenario: The same debt twice
        # Fails when: `add` refuses an entry that shares only its text with an open entry, as if the text alone made it the same debt
        self.add(A)
        self.add(dict(A, where="src/upload.py:3"))
        self.assertEqual(self.ids(self.log_path()), ["D1", "D2"])

    def test_the_place_and_text_of_a_closed_entry_are_taken_again_with_a_new_id(self):
        # Scenario: The same debt twice
        # Fails when: after the open entry is closed, `add` with its place and text is refused, or the new entry takes the id of the closed one
        self.add(A)
        self.closed("D1")
        self.assertEqual(self.add(A), "D2")
        self.assertEqual(self.ids(self.log_path()), ["D2"])


# ---------------------------------------------------------------------------
# debt-log: An entry names its project and the thread of its run
# ---------------------------------------------------------------------------


class AnEntryNamesItsProjectAndItsThread(DebtCase):
    """The linked worktree `side` stands in a folder of its own beside the main checkout `repo`,
    as in TwoWorktreesOfOneRepo."""

    def setUp(self):
        super().setUp()
        self.side = self.tmp / "side"
        self.git("worktree", "add", "-q", "-b", "side", str(self.side))

    def test_an_entry_added_in_a_linked_worktree_names_the_folder_of_the_main_checkout(self):
        # Scenario: An entry names its project and its thread
        # Fails when: the found of an entry added with a thread in a linked worktree in another folder holds as its project the folder name of the worktree, `side`, a path, or anything but `repo`, the folder name of the main checkout
        done = self.add_in(self.side, dict(A, **THREAD))
        entry = self.the_entry(done)
        self.assertEqual(origin(entry)["project"], PROJECT, self.where(done))

    def test_an_entry_added_in_a_linked_worktree_holds_the_thread_id_and_name_given(self):
        # Scenario: An entry names its project and its thread
        # Fails when: the found of an entry added in a linked worktree with `--thread-id` and `--thread-name` lacks the thread id or the thread name, holds one in the place of the other, or holds another value than the one given
        done = self.add_in(self.side, dict(A, **THREAD))
        entry = self.the_entry(done)
        self.assertEqual(thread_of(entry), {"thread_id": THREAD_ID, "thread_name": THREAD_NAME},
                         self.where(done))


class AnEntryWithNoThread(DebtCase):

    def test_an_entry_added_in_the_main_checkout_with_no_thread_names_its_folder(self):
        # Scenario: An entry with no thread
        # Fails when: the found of an entry added in the main checkout with no thread holds no project, a path such as the path of the main checkout or the `<project>` of the log folder, or another project than `repo`, the folder name of the main checkout
        entry = self.the_entry(self.add_entry(**A))
        self.assertEqual(origin(entry)["project"], PROJECT, entry)

    def test_an_entry_with_no_thread_holds_an_empty_thread_id_and_thread_name(self):
        # Scenario: An entry with no thread
        # Fails when: the found of an entry added with no `--thread-id` and no `--thread-name` leaves out the key `thread_id` or `thread_name`, or holds a value other than null in one of them
        entry = self.the_entry(self.add_entry(**A))
        self.assertEqual(thread_of(entry), {"thread_id": None, "thread_name": None}, entry)

    def test_a_thread_id_given_alone_is_kept_and_the_thread_name_stays_empty(self):
        # Scenario: An entry with no thread
        # Fails when: an entry added with `--thread-id` and no `--thread-name` loses the thread id, fills the thread name with the id or any other value, or is refused as if the two options went only together
        entry = self.the_entry(self.add_entry(**dict(A, **{"thread-id": THREAD_ID})))
        self.assertEqual(thread_of(entry), {"thread_id": THREAD_ID, "thread_name": None}, entry)

    def test_a_thread_name_given_alone_is_kept_and_the_thread_id_stays_empty(self):
        # Scenario: An entry with no thread
        # Fails when: an entry added with `--thread-name` and no `--thread-id` loses the thread name, fills the thread id with the name or any other value, or is refused as if a name needed an id
        entry = self.the_entry(self.add_entry(**dict(A, **{"thread-name": THREAD_NAME})))
        self.assertEqual(thread_of(entry), {"thread_id": None, "thread_name": THREAD_NAME},
                         entry)


# ---------------------------------------------------------------------------
# debt-log: Closing an entry moves it to the archive
# ---------------------------------------------------------------------------


class AnEntryIsFixed(DebtCase):

    def setUp(self):
        super().setUp()
        self.add(A)
        self.add(B)

    def test_close_as_fixed_removes_the_entry_from_debt_yaml(self):
        # Scenario: An entry is fixed
        # Fails when: after `close D1 --as fixed`, `debt.yaml` still holds `D1`, or loses the open entry `D2`
        done = self.closed("D1")
        self.assertEqual(self.ids(self.log_path()), ["D2"], self.where(done))

    def test_close_as_fixed_writes_the_entry_into_the_archive_with_the_state_the_time_and_the_why(self):
        # Scenario: An entry is fixed
        # Fails when: after `close D1 --as fixed`, `debt.archive.yaml` beside the log holds no `D1`, or holds it with another state than `fixed`, with no time of the call under closed, or with another why under closed than the one given
        start = datetime.now(timezone.utc)
        done = self.closed("D1")
        end = datetime.now(timezone.utc)
        archived = entries_in(self.archive_path())
        self.assertEqual([entry.get("id") for entry in archived], ["D1"], self.where(done))
        entry = archived[0]
        self.assertEqual(entry.get("state"), "fixed", self.where(done))
        closed = entry.get("closed")
        self.assertIsInstance(closed, dict, self.where(done))
        self.assertEqual(closed.get("why"), FIXED_WHY, self.where(done))
        self.assertTimeOfCall(closed.get("at"), start, end, "the time under closed")

    def test_the_archived_entry_keeps_its_type_text_place_why_and_found(self):
        # Scenario: An entry is fixed
        # Fails when: the entry that a close moves into the archive loses or changes its type, its text, its place, its why or the commit of its found
        done = self.closed("D1")
        archived = entries_in(self.archive_path())
        self.assertEqual(len(archived), 1, self.where(done))
        entry = archived[0]
        self.assertEqual({key: entry.get(key) for key in ("type", "text", "why")},
                         {key: A[key] for key in ("type", "text", "why")}, entry)
        self.assertPlace(entry.get("where"), A["where"])
        found = entry.get("found")
        self.assertIsInstance(found, dict, entry)
        self.assertCommit(found.get("commit"), self.head(), "the commit of the found")

    def test_close_prints_the_id_and_the_state(self):
        # Scenario: An entry is fixed
        # Fails when: `close D1 --as fixed` prints no `D1`, another id beside it, or not the state `fixed`
        done = self.closed("D1")
        self.assertEqual(DEBT_ID.findall(done.stdout), ["D1"], self.where(done))
        self.assertRegex(done.stdout, r"\bfixed\b", self.where(done))

    def test_a_second_close_keeps_the_first_closed_entry_in_the_archive(self):
        # Scenario: An entry is fixed
        # Fails when: a second close replaces the archive with its own entry, so the entry of the first close is lost from `debt.archive.yaml`
        self.closed("D1")
        done = self.closed("D2", "dropped", DROPPED_WHY)
        self.assertEqual(sorted(self.ids(self.archive_path())), ["D1", "D2"], self.where(done))
        self.assertEqual(self.ids(self.log_path()), [], self.where(done))

    def test_close_as_dropped_writes_the_state_dropped_into_the_archive(self):
        # Scenario: Done when of S2
        # Fails when: `close --as dropped` leaves the entry in `debt.yaml`, or writes it into the archive with another state than `dropped` or with another why under closed than the one given
        done = self.closed("D2", "dropped", DROPPED_WHY)
        self.assertEqual(self.ids(self.log_path()), ["D1"], self.where(done))
        archived = entries_in(self.archive_path())
        self.assertEqual([entry.get("id") for entry in archived], ["D2"], self.where(done))
        self.assertEqual(archived[0].get("state"), "dropped", self.where(done))
        self.assertEqual((archived[0].get("closed") or {}).get("why"), DROPPED_WHY,
                         self.where(done))

    def test_close_with_an_unknown_state_is_refused_and_writes_nothing(self):
        # Scenario: Done when of S2
        # Fails when: `close` with a state other than `fixed` or `dropped`, such as `done`, `open` or an empty one, moves the entry, writes either file of the log, or exits other than 2
        self.closed("D2", "dropped", DROPPED_WHY)
        for state in ("done", "open", ""):
            with self.subTest(state=state):
                self.assertRefused(self.close("D1", state), self.files())

    def test_close_with_an_empty_why_or_none_is_refused_and_writes_nothing(self):
        # Scenario: Done when of S2
        # Fails when: `close` with an empty or blank `--why`, or with no `--why`, moves the entry, writes either file of the log, or exits other than 2
        self.closed("D2", "dropped", DROPPED_WHY)
        for why in ("", "   "):
            with self.subTest(why=why):
                self.assertRefused(self.close("D1", "fixed", why), self.files())
        with self.subTest(why=None):
            self.assertRefused(self.debt("close", "D1", "--as", "fixed"), self.files())


class AnIdThatIsNotOpen(DebtCase):

    def setUp(self):
        super().setUp()
        for entry in (A, B, C):
            self.add(entry)

    def test_close_of_an_id_that_no_entry_holds_is_refused_and_writes_nothing(self):
        # Scenario: An id that is not open
        # Fails when: `close D9`, an id that no entry of the project holds, writes either file of the log or exits other than 2
        self.closed("D3")
        self.assertRefused(self.close("D9"), self.files())

    def test_close_of_an_id_that_stands_only_in_the_archive_is_refused(self):
        # Scenario: An id that is not open
        # Fails when: a second close of `D3`, which stands only in the archive, writes it into the archive twice, changes its state or why there, or exits other than 2
        self.closed("D3")
        self.assertRefused(self.close("D3", "dropped", DROPPED_WHY), self.files())
        archived = entries_in(self.archive_path())
        self.assertEqual([(entry.get("id"), entry.get("state")) for entry in archived],
                         [("D3", "fixed")])


class TheNextIdAfterAClose(DebtCase):

    def test_the_entry_after_the_highest_id_is_closed_takes_the_next_id(self):
        # Scenario: The next id after a close
        # Fails when: after the highest id `D3` is closed, the next `add` gives its entry `D3` again or any id other than `D4`
        for entry in (A, B, C):
            self.add(entry)
        self.closed("D3")
        self.assertEqual(self.add(D), "D4")
        self.assertEqual(self.ids(self.log_path()), ["D1", "D2", "D4"])
        self.assertEqual(self.ids(self.archive_path()), ["D3"])

    def test_an_add_after_every_entry_is_closed_takes_the_id_after_the_highest_of_the_archive(self):
        # Scenario: The next id after a close
        # Fails when: when every entry of the project is closed and `debt.yaml` holds none, the next `add` starts again at `D1`, or takes any id other than one past the highest id of the archive
        self.add(A)
        self.add(B)
        self.closed("D2")
        self.closed("D1")
        self.assertEqual(self.add(C), "D3")

    def test_closing_a_lower_id_leaves_the_next_id_one_past_the_highest(self):
        # Scenario: The next id after a close
        # Fails when: after `D1` is closed while `D2` and `D3` stay open, the next `add` reuses `D1`, or takes any id other than `D4`
        for entry in (A, B, C):
            self.add(entry)
        self.closed("D1")
        self.assertEqual(self.add(D), "D4")

    def test_no_id_stands_twice_in_the_log_and_its_archive(self):
        # Scenario: The next id after a close
        # Fails when: a run of adds and closes gives one id to two entries, across `debt.yaml` and `debt.archive.yaml` together
        printed = [self.add(A), self.add(B)]
        self.closed("D2")
        printed.append(self.add(C))
        self.closed("D3")
        self.closed("D1")
        printed.append(self.add(D))
        printed.append(self.add(E))
        self.assertEqual(printed, ["D1", "D2", "D3", "D4", "D5"])
        every = self.ids(self.log_path()) + self.ids(self.archive_path())
        self.assertEqual(sorted(every), ["D1", "D2", "D3", "D4", "D5"], every)


# ---------------------------------------------------------------------------
# debt-log: The debt tool writes the whole log or nothing
# ---------------------------------------------------------------------------


class AWriteThatFails(DebtCase):

    def test_add_in_a_read_only_debt_folder_exits_1_and_leaves_debt_yaml_as_it_was(self):
        # Scenario: A write that fails
        # Fails when: an `add` whose new `debt.yaml` cannot be written exits other than 1, prints no one line on stderr that starts with `debt:`, or leaves `debt.yaml` with other bytes than it held before
        if AS_ROOT:
            self.skipTest(ROOT_REASON)
        self.add(A)
        self.add(B)
        before = self.files()
        self.read_only(self.log_path().parent)
        self.assertRefused(self.debt(*self.add_args(C)), before, code=1)

    def test_an_add_that_stops_partway_through_the_new_file_leaves_the_old_file_whole(self):
        # Scenario: A write that fails
        # Fails when: an `add` whose write of the new `debt.yaml` stops partway, at a limit of the size of a file, leaves `debt.yaml` with a part of the new entry or without an entry that it held before
        if resource is None:
            self.skipTest(NO_LIMIT_REASON)
        self.add(A)
        self.add(B)
        before = self.files()
        # Below the size of the old file: a write in place that stops here leaves a part of it.
        limit = len(before[LOG]) // 2
        done = self.debt_limited(limit, *self.add_args(C))
        self.assertRefused(done, before, code=1)
        self.assertEqual([entry.get("text") for entry in self.entries()],
                         [A["text"], B["text"]], self.where(done))

    def test_close_in_a_read_only_debt_folder_exits_1_and_leaves_both_files_as_they_were(self):
        # Scenario: Done when of S2
        # Fails when: a `close` that cannot write its files exits other than 1, or leaves `debt.yaml` or `debt.archive.yaml` with other bytes than they held before
        if AS_ROOT:
            self.skipTest(ROOT_REASON)
        for entry in (A, B, C):
            self.add(entry)
        self.closed("D3")
        before = self.files()
        self.read_only(self.log_path().parent)
        self.assertRefused(self.close("D1"), before, code=1)

    def test_a_close_whose_archive_write_stops_partway_leaves_both_files_as_they_were(self):
        # Scenario: Done when of S2
        # Fails when: a `close` whose write of the new archive stops partway leaves the archive with a part of an entry, or `debt.yaml` without the entry that it was closing
        if resource is None:
            self.skipTest(NO_LIMIT_REASON)
        for entry in (A, B, C, D, E, F, G):
            self.add(entry)
        for entry_id in ("D3", "D4", "D5", "D6", "D7"):
            self.closed(entry_id)
        before = self.files()
        # Below the size of the old archive, so a write of it in place leaves a part of it, and
        # above the size of the old log, so a close that writes the log first can write it.
        limit = len(before[ARCHIVE]) // 2
        self.assertLess(len(before[LOG]), limit, "the old log is not smaller than the limit")
        self.assertRefused(self.debt_limited(limit, "close", "D1", "--as", "fixed", "--why",
                                             FIXED_WHY), before, code=1)


class TwoWritesAtOnce(DebtCase):

    def assertAllDone(self, results):
        for done in results:
            self.assertEqual(done.returncode, 0, "exit %s\nstdout:\n%s\nstderr:\n%s\n%s" % (
                done.returncode, done.stdout, done.stderr, self.where(done)))

    def test_two_adds_started_at_once_keep_both_entries_with_two_ids(self):
        # Scenario: Two writes at once
        # Fails when: two `add` calls that run at the same time leave one entry of the two in the log, or give their two entries one id
        texts, printed = [], []
        for number in range(ROUNDS):
            calls = []
            for reader in (1, 2):
                text = "Round %d, reader %d: the upload checks the name twice." % (number, reader)
                where = "src/upload.py:%d" % (10 * number + reader)
                texts.append(text)
                calls.append(self.add_args(dict(A, text=text, where=where)))
            results = self.at_once(calls)
            self.assertAllDone(results)
            for done in results:
                printed += DEBT_ID.findall(done.stdout)
        entries = self.entries()
        self.assertEqual(sorted(entry.get("text") for entry in entries), sorted(texts),
                         self.where(results[-1]))
        ids = [entry.get("id") for entry in entries]
        self.assertEqual(len(set(ids)), 2 * ROUNDS, ids)
        self.assertEqual(sorted(printed), sorted(ids), printed)

    def test_eight_adds_started_at_once_keep_eight_entries_with_eight_ids(self):
        # Scenario: Two writes at once
        # Fails when: of eight `add` calls that run at the same time, one loses its entry from the log or shares its id with another
        calls = [self.add_args(dict(A, text="Reader %d: the name is checked twice." % reader,
                                    where="src/upload.py:%d" % reader))
                 for reader in range(1, 9)]
        results = self.at_once(calls)
        self.assertAllDone(results)
        ids = [entry.get("id") for entry in self.entries()]
        self.assertEqual(sorted(ids, key=lambda value: int(value[1:])),
                         ["D%d" % number for number in range(1, 9)], self.where(results[-1]))

    def test_a_close_and_an_add_started_at_once_keep_the_new_entry_and_the_move(self):
        # Scenario: Two writes at once
        # Fails when: a `close` and an `add` that run at the same time lose the new entry, put the closed entry back into `debt.yaml`, or lose it from the archive
        closing, adding = [], []
        for number in range(ROUNDS):
            closing.append(self.add(dict(A, text="Round %d: an entry to close." % number,
                                         where="src/upload.py:%d" % (100 + number))))
            text = "Round %d: an entry added during the close." % number
            adding.append(text)
            results = self.at_once([["close", closing[-1], "--as", "fixed", "--why", FIXED_WHY],
                                    self.add_args(dict(A, text=text,
                                                       where="src/upload.py:%d" % number))])
            self.assertAllDone(results)
        self.assertEqual(sorted(entry.get("text") for entry in self.entries()), sorted(adding),
                         self.where(results[-1]))
        self.assertEqual(sorted(self.ids(self.archive_path())), sorted(closing),
                         self.where(results[-1]))


class ACloseStoppedBetweenTheTwoFiles(DebtCase):

    def setUp(self):
        super().setUp()
        self.add(A)
        self.add(B)

    def stop_between(self, entry_id):
        """The state that a close of the entry leaves when it stops after the archive and before
        the log: the tool closes it, and the log gets back the bytes that it held before."""
        log = self.log_path()
        before = log.read_bytes()
        self.closed(entry_id)
        log.write_bytes(before)
        self.assertIn(entry_id, self.ids(log))
        self.assertIn(entry_id, self.ids(self.archive_path()))

    def test_the_next_add_removes_the_entry_from_the_log_and_keeps_it_in_the_archive(self):
        # Scenario: A close stopped between the two files
        # Fails when: after a close that wrote the archive and stopped before the log, the next `add` leaves `D1` in `debt.yaml`, loses it from `debt.archive.yaml`, or gives the new entry an id that one of the two files holds
        self.stop_between("D1")
        self.assertEqual(self.add(C), "D3")
        self.assertEqual(self.ids(self.log_path()), ["D2", "D3"])
        self.assertEqual(self.ids(self.archive_path()), ["D1"])

    def test_list_after_the_stop_leaves_out_the_entry_as_closed(self):
        # Scenario: A close stopped between the two files
        # Fails when: after a close that stopped between the two files, `list` prints `D1` as an open entry
        self.stop_between("D1")
        self.assertEqual([fields(line) for line in self.listed()], [row("D2", B)])

    def test_the_next_close_of_another_entry_removes_the_stopped_entry_from_the_log(self):
        # Scenario: A close stopped between the two files
        # Fails when: after a close that stopped between the two files, the close of another entry leaves the stopped entry `D1` in `debt.yaml`
        self.stop_between("D1")
        done = self.closed("D2", "dropped", DROPPED_WHY)
        self.assertEqual(self.ids(self.log_path()), [], self.where(done))
        self.assertEqual(sorted(self.ids(self.archive_path())), ["D1", "D2"], self.where(done))

    def test_a_second_close_of_the_stopped_entry_is_refused_and_keeps_one_archived_entry(self):
        # Scenario: A close stopped between the two files
        # Fails when: after a close that stopped between the two files, a second close of `D1` writes it into the archive twice, changes its state there from `fixed`, or exits other than 2
        self.stop_between("D1")
        done = self.close("D1", "dropped", DROPPED_WHY)
        self.assertEqual(done.returncode, 2, self.where(done))
        archived = entries_in(self.archive_path())
        self.assertEqual([(entry.get("id"), entry.get("state")) for entry in archived],
                         [("D1", "fixed")], self.where(done))


# ---------------------------------------------------------------------------
# debt-log: The debt tool lists the open entries
# ---------------------------------------------------------------------------


class TheOpenEntriesOfOneType(DebtCase):

    def setUp(self):
        super().setUp()
        for entry in (A, B, C):
            self.add(entry)

    def test_list_of_the_type_code_prints_one_line_per_entry_with_its_id_type_place_and_text(self):
        # Scenario: The open entries of one type
        # Fails when: `list --type code` prints another number of lines than the two entries of the type `code`, the line of the entry of the type `docs`, or a line without its id, type, place and text in that order
        self.assertEqual([fields(line) for line in self.listed("--type", "code")],
                         [row("D1", A), row("D3", C)])

    def test_list_with_no_option_prints_every_open_entry_sorted_by_id(self):
        # Scenario: Done when of S2
        # Fails when: `list` with no option leaves out an open entry, or prints the lines out of the order of their ids
        self.assertEqual([fields(line) for line in self.listed()],
                         [row("D1", A), row("D2", B), row("D3", C)])

    def test_list_of_an_unknown_type_is_refused(self):
        # Scenario: Done when of S2
        # Fails when: `list --type design` exits other than 2, prints a line of an entry, or writes a file of the log
        self.listed("--type", "code")
        before = self.files()
        done = self.debt("list", "--type", "design")
        self.assertRefused(done, before)
        self.assertEqual(DEBT_ID.findall(done.stdout), [], self.where(done))


class AProjectWithNoLog(DebtCase):

    def test_list_in_a_project_with_no_log_prints_nothing_and_exits_0(self):
        # Scenario: Done when of S2
        # Fails when: `list` in a project whose log does not exist yet exits non-zero or prints a line
        self.assertEqual(self.listed(), [])


class TheEntriesOfOneChange(DebtCase):

    def setUp(self):
        super().setUp()
        self.add(A, change="alpha")
        self.add(B, change="alpha")
        self.add(C, change="beta")
        self.add(D)

    def test_list_of_one_change_prints_only_the_entries_whose_found_names_it(self):
        # Scenario: The entries of one change
        # Fails when: `list --change alpha` prints an entry found by the change `beta` or by no change, or leaves out an entry found by `alpha`
        self.assertEqual([fields(line) for line in self.listed("--change", "alpha")],
                         [row("D1", A), row("D2", B)])

    def test_list_of_a_type_and_a_change_prints_only_the_entries_that_match_both(self):
        # Scenario: Done when of S2
        # Fails when: `list --type code --change alpha` prints an entry of another type or of another change, as if one of its two options were left out
        self.assertEqual([fields(line) for line in self.listed("--type", "code", "--change",
                                                               "alpha")],
                         [row("D1", A)])


class TheClosedEntries(DebtCase):

    def setUp(self):
        super().setUp()
        for entry in (A, B, C):
            self.add(entry)

    def close_two(self):
        self.closed("D1", "fixed", FIXED_WHY)
        self.closed("D2", "dropped", DROPPED_WHY)

    def test_list_archive_prints_the_fixed_and_the_dropped_entry_each_with_its_state(self):
        # Scenario: The closed entries
        # Fails when: `list --archive` leaves out the fixed or the dropped entry, prints the open entry `D3`, or prints a line without the state of its entry
        self.close_two()
        lines = self.listed("--archive")
        by_id = {}
        for line in lines:
            found = DEBT_ID.findall(line)
            self.assertEqual(len(found), 1, lines)
            by_id[found[0]] = line
        self.assertEqual(sorted(by_id), ["D1", "D2"], lines)
        self.assertEqual(len(lines), 2, lines)
        self.assertRegex(by_id["D1"], r"\bfixed\b")
        self.assertRegex(by_id["D2"], r"\bdropped\b")

    def test_list_without_archive_leaves_out_the_closed_entries(self):
        # Scenario: Done when of S2
        # Fails when: `list` with no `--archive` prints an entry that was closed as `fixed` or `dropped`
        self.close_two()
        self.assertEqual([fields(line) for line in self.listed()], [row("D3", C)])


if __name__ == "__main__":
    unittest.main()
