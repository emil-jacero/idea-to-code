"""Tests of the debt tool, slice S3 of debt-skill: an issue from an entry.

Seam (design.md, seam map, row The host calls of the debt tool): the command line of
`skills/slice-build/debt.py`, run as a command inside a temporary git repo, with the home folder
(the environment variable `HOME`) set to a temporary folder, as maintainer/test_debt_log.py runs
it, and with a stand-in `gh` first on the PATH of the tool's process. Git and the file system are
real. The temporary repo is RepoCase of maintainer/test_debt.py, with the helpers of DebtCase of
maintainer/test_debt_log.py and of PickCase of maintainer/test_debt_pick.py.

Expected values come from the debt-log spec of the change and from the interface sheet of
design.md, The host calls of the debt tool:

- `issue <id>` opens the GitHub issue of an open or picked entry, writes `issue: <link>` into the
  entry, and prints the link. It runs `gh issue create --title <title> --body-file <file>` with a
  list of arguments and no shell, from the root of the repo, with the body in a temporary file
  outside the repo that it removes after the call. The link is the last line that `gh` prints.
- The title is `<id>: ` and the text cut at 70 characters. The body holds the type, the place
  with the short found commit, the text, the why when it differs from the text, the project, and
  the change, pass and check of the found. It holds no thread id and no thread name.
- Exit codes: 0 done; 1 `gh` exits other than 0, with one line on stderr that starts with
  `debt:`, and nothing written; 2 a refusal of `issue`: an id that is not in the log, or an entry
  that holds an issue already, with nothing written and no call to `gh`.
- `issue` holds the lock of the debt folder from its check of the entry to the write of the link.

The contract that these tests read beyond the interface sheet (the code writer follows it), on
top of the contracts of maintainer/test_debt_log.py and maintainer/test_debt_pick.py:

- The stand-in `gh` is the file `bin/gh` of the temporary folder, first on the PATH. It records
  each call: the words after `gh`, the folder that it runs in, and the real path and the bytes of
  the file that `--body-file` names, read while the call runs. Then it prints the answer that the
  test set, on stdout and on stderr, and exits with the code that the test set.
- The words of the call are `issue`, `create`, then the options `--title` and `--body-file`, each
  once, each as `--<name> <value>` or as `--<name>=<value>`, and no other word.
- The title is `<id>: ` and the first 70 characters of the text, with nothing added: a text of 70
  characters or fewer stands whole.
- The body holds the text as its UTF-8 bytes, unchanged: no escape, no cut. It holds the type,
  the place as `where` gave it, the first seven characters of the found commit and not its whole
  hash, the project (the folder name of the main checkout), the change, the pass and the check,
  each as a word of its own. With a why that differs from the text, it holds the why; with a why
  that is the text, the text stands once in it.
- The link is the last line that the stand-in prints on stdout. The entry holds it as `issue`, the
  link alone, and keeps every other field as it was. `issue` prints the link as a word of its own
  on stdout.
- The folder that `gh` runs in is the root of the working tree of the repo, also when the tool
  runs in a folder below it. The body file stands outside the repo and is gone when the tool
  exits, after a call that is done and after one that failed.
- A refusal of `issue` prints one line on stderr that starts with `debt:` and names the id that is
  not in the log, or the link of the entry that holds an issue. A refusal is tested in a log
  where an issue of another entry was opened first, or it asserts that name, so the refusal is
  the refusal of a command that the tool knows.
- A `gh` that fails: the tool's stderr holds one line, its own, that starts with `debt:`, though
  the stand-in prints a line of its own on stderr. Both files of the log hold the same bytes as
  before, even when the stand-in printed a link before it failed.
- Two `issue` calls of one entry started at once: one is done and one is refused, and the
  stand-in records one call.

No test calls the real host: the stand-in is first on the PATH, the environment of the tool holds
no token of GitHub and points `GH_CONFIG_DIR` at an empty folder of the temporary folder, and the
temporary repo has no remote.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import json
import os
import re
import shlex
import sys
import unittest

from maintainer.test_debt import DEBT
from maintainer.test_debt_log import A, B, C, THREAD, THREAD_ID, THREAD_NAME, thread_of
from maintainer.test_debt_pick import OTHER_BRANCH, PickCase, pick_of, without

# The answer of the stand-in on a call that is done: a first line, a blank line, and the link of
# the new issue as the last line.
LINK = "https://github.com/owner/repo/issues/42"
PRINTED = "Creating issue in owner/repo\n\n%s\n" % LINK
# The line of the stand-in on stderr when it fails.
FAILED = "HTTP 401: Bad credentials (https://api.github.com/graphql)\n"

# A text with code spans in backticks, as the text of an entry from the smell check holds them.
CODE_SPAN = "The call `upload(name, data)` checks `name` twice, in `upload` and in `store`."

# A text that a shell would run or split: backticks, `$(...)`, `; `, quotes, a backslash and a
# character of more than one byte. Its first 70 characters, the cut of the title, end inside a
# pair of quotes; the commands past them stand only in the body. Each command touches a marker
# file in the home folder of the tool's process.
SHELL_TEXT = ("Run `touch $HOME/tick` → $(touch $HOME/dollar); touch $HOME/semi \"q\" 'a' \\ "
              "then `touch $HOME/body` and $(touch $HOME/body2) past the cut, as found.")
SHELL_TITLE = ("D1: Run `touch $HOME/tick` → $(touch $HOME/dollar); touch $HOME/semi "
               "\"q\" '")
MARKERS = ("tick", "dollar", "semi", "body", "body2")

# A text of 70 characters, the last that the title holds whole, and one of 71.
TEXT_70 = "The upload checks the name and the size of a file in two places today."
TEXT_71 = "The upload checks the name and the size of a file in two places, today."
TITLE_71 = "D1: The upload checks the name and the size of a file in two places, today"

# A text of the length of an entry whose text repeats its why, as the record tool writes it.
LONG_TEXT = ("Smell: Long Function. upload() checks the name, the size and the type of the file, "
             "then stores it, and on an error it logs the name twice and returns None, so a caller "
             "cannot tell a refused upload from a store that failed. Split the checks from the "
             "store, and return the error of each step to the caller as a value of its own.")

# The stand-in `gh`: a shell line that hands its words, unchanged, to the recorder below.
GH = "#!/bin/sh\nexec {python} -I {script} {answer} {record} \"$@\"\n"

RECORDER = r'''
import json, os, sys, time

answer_path, record_path = sys.argv[1], sys.argv[2]
words = sys.argv[3:]
body_file = None
for number, word in enumerate(words):
    if word == "--body-file" and number + 1 < len(words):
        body_file = words[number + 1]
    elif word.startswith("--body-file="):
        body_file = word[len("--body-file="):]
body = None
if body_file is not None and os.path.isfile(body_file):
    with open(body_file, "rb") as handle:
        body = handle.read().hex()
record = {"words": words, "cwd": os.getcwd(),
          "body_file": None if body_file is None else os.path.realpath(body_file),
          "body": body}
with open(record_path, "a", encoding="utf-8") as handle:
    handle.write(json.dumps(record) + "\n")
with open(answer_path, encoding="utf-8") as handle:
    answer = json.load(handle)
time.sleep(answer["sleep"])
sys.stdout.write(answer["stdout"])
sys.stderr.write(answer["stderr"])
sys.exit(answer["code"])
'''

# The environment variables that would give a real `gh` a login.
TOKENS = ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN")


def inside(path, folder):
    """Whether the real path `path` stands in the folder `folder` or is it."""
    folder = os.path.realpath(str(folder))
    return os.path.commonpath([path, folder]) == folder


class IssueCase(PickCase):
    """PickCase with the command `issue` and a stand-in `gh` first on the PATH."""

    def setUp(self):
        super().setUp()
        self.bin().mkdir()
        (self.tmp / "gh-config").mkdir()
        recorder = self.tmp / "gh_recorder.py"
        recorder.write_text(RECORDER, encoding="utf-8")
        gh = self.bin() / "gh"
        gh.write_text(GH.format(python=shlex.quote(sys.executable),
                                script=shlex.quote(str(recorder)),
                                answer=shlex.quote(str(self.answer_path())),
                                record=shlex.quote(str(self.record_path()))), encoding="utf-8")
        gh.chmod(0o755)
        self.answer()

    def bin(self):
        """The folder of the stand-in `gh`, first on the PATH."""
        return self.tmp / "bin"

    def answer_path(self):
        return self.tmp / "gh-answer.json"

    def record_path(self):
        return self.tmp / "gh-calls.jsonl"

    def env(self):
        env = super().env()
        for name in TOKENS:
            env.pop(name, None)
        env["GH_CONFIG_DIR"] = str(self.tmp / "gh-config")
        env["PATH"] = str(self.bin()) + os.pathsep + env.get("PATH", os.defpath)
        return env

    def answer(self, stdout=PRINTED, stderr="", code=0, sleep=0):
        """Set what the stand-in prints and the code that it exits with."""
        self.answer_path().write_text(json.dumps(
            {"stdout": stdout, "stderr": stderr, "code": code, "sleep": sleep}), encoding="utf-8")

    def calls(self):
        """Each call of the stand-in, in order."""
        path = self.record_path()
        if not path.is_file():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
                if line.strip()]

    def where(self, done):
        return "%s\ncalls of gh:\n%s" % (super().where(done), json.dumps(self.calls(), indent=1))

    def issue(self, entry_id, cwd=None):
        return self.tool(DEBT, "issue", entry_id, cwd=cwd)

    def issued(self, entry_id, cwd=None):
        """`issue`, which must be done."""
        done = self.issue(entry_id, cwd=cwd)
        self.assertDone(done)
        return done

    def the_call(self, done):
        """The one call of the stand-in."""
        calls = self.calls()
        self.assertEqual(len(calls), 1, "gh was called %d times\n%s"
                         % (len(calls), self.where(done)))
        return calls[0]

    def options(self, call, done):
        """The options of a call of `gh issue create`, by name."""
        words = call["words"]
        self.assertEqual(words[:2], ["issue", "create"], self.where(done))
        rest, options = words[2:], {}
        while rest:
            word = rest.pop(0)
            if word.startswith("--") and "=" in word:
                name, value = word.split("=", 1)
            elif word.startswith("--") and rest:
                name, value = word, rest.pop(0)
            else:
                self.fail("the word %r of the call of gh is no option with a value\n%s"
                          % (word, self.where(done)))
            self.assertNotIn(name, options, "the option %s stands twice\n%s"
                             % (name, self.where(done)))
            options[name] = value
        return options

    def title(self, call, done):
        title = self.options(call, done).get("--title")
        self.assertIsNotNone(title, "the call of gh holds no --title\n" + self.where(done))
        return title

    def body(self, call, done):
        """The bytes of the body file, as the stand-in read them."""
        self.assertIsNotNone(call["body_file"],
                             "the call of gh names no body file\n" + self.where(done))
        self.assertIsNotNone(call["body"], "the body file %s was not there when gh ran\n%s"
                             % (call["body_file"], self.where(done)))
        return bytes.fromhex(call["body"])


# ---------------------------------------------------------------------------
# debt-log: An issue from an entry passes its text to no shell
# ---------------------------------------------------------------------------


class AnIssueFromAnEntry(IssueCase):

    def test_a_text_that_a_shell_would_run_reaches_gh_as_written_and_runs_nothing(self):
        # Scenario: An issue from an entry
        # Fails when: the tool passes the text of the entry to `gh` through a shell, or builds the command line of `gh` from the text, so a shell runs a command of its backticks, its `$(...)` or its `; `, or splits or changes the title, or the body file does not hold the whole text byte for byte
        entry_id = self.add(dict(A, text=SHELL_TEXT))
        done = self.issued(entry_id)
        ran = [name for name in MARKERS if (self.home / name).exists()]
        self.assertEqual(ran, [], "a shell ran a command of the text\n" + self.where(done))
        self.assertEqual(self.status(), [], self.where(done))
        call = self.the_call(done)
        self.assertEqual(self.title(call, done), SHELL_TITLE, self.where(done))
        self.assertIn(SHELL_TEXT.encode("utf-8"), self.body(call, done), self.where(done))

    def test_gh_gets_issue_create_with_a_title_and_a_body_file_and_no_other_word(self):
        # Scenario: An issue from an entry
        # Fails when: the call of `gh` is not `issue create`, lacks `--title` or `--body-file`, passes the body on the command line with `--body`, or holds a word that the interface sheet does not give
        self.add(A)
        done = self.issued("D1")
        call = self.the_call(done)
        self.assertEqual(sorted(self.options(call, done)), ["--body-file", "--title"],
                         self.where(done))

    def test_the_body_file_holds_the_text_with_its_backticks_as_written(self):
        # Scenario: An issue from an entry
        # Fails when: the body file holds the text of the entry with a backtick dropped, escaped or turned into another mark, or holds the text cut
        self.add(dict(A, text=CODE_SPAN))
        done = self.issued("D1")
        self.assertIn(CODE_SPAN.encode("utf-8"), self.body(self.the_call(done), done),
                      self.where(done))

    def test_the_entry_holds_the_link_that_gh_printed_last_and_keeps_its_other_fields(self):
        # Scenario: An issue from an entry
        # Fails when: after `issue D1` the entry holds no `issue`, holds another line of the output of `gh` than its last, holds the link with more around it, or changes or loses another field
        self.add(A)
        before = self.entry("D1")
        done = self.issued("D1")
        entry = self.entry("D1")
        self.assertEqual(entry.get("issue"), LINK, self.where(done))
        self.assertEqual(without(entry, "issue"), without(before, "issue"), self.where(done))

    def test_issue_prints_the_link(self):
        # Scenario: An issue from an entry
        # Fails when: `issue D1` prints no link, or another link than the one that `gh` printed
        self.add(A)
        done = self.issued("D1")
        self.assertIn(LINK, done.stdout.split(), self.where(done))

    def test_a_picked_entry_takes_its_issue_and_keeps_its_pick(self):
        # Scenario: An issue from an entry
        # Fails when: `issue` refuses a picked entry, or the issue of a picked entry changes its state `picked` or its pick, or writes no link into it
        self.add(A)
        self.add(B)
        self.picked("D2", branch=OTHER_BRANCH)
        before = self.entry("D2")
        done = self.issued("D2")
        entry = self.entry("D2")
        self.assertEqual((entry.get("state"), pick_of(entry), entry.get("issue")),
                         ("picked", pick_of(before), LINK), self.where(done))

    def test_every_other_entry_and_the_archive_are_as_they_were(self):
        # Scenario: An issue from an entry
        # Fails when: `issue D1` writes the link into another entry, or changes or loses the open entry `D2` or the closed entry `D3` of the archive
        for entry in (A, B, C):
            self.add(entry)
        self.closed("D3")
        before, archive = self.by_id(), self.by_id(self.archive_path())
        done = self.issued("D1")
        self.assertEqual(self.by_id().get("D2"), before["D2"], self.where(done))
        self.assertEqual(self.by_id(self.archive_path()), archive, self.where(done))

    def test_a_text_of_70_characters_stands_whole_in_the_title(self):
        # Scenario: An issue from an entry
        # Fails when: the title of an entry whose text holds 70 characters, the last length that the title holds whole, is not `D1: ` and the whole text, so the cut falls before the 70th character or adds a mark
        self.add(dict(A, text=TEXT_70))
        done = self.issued("D1")
        self.assertEqual(self.title(self.the_call(done), done), "D1: " + TEXT_70,
                         self.where(done))

    def test_a_text_of_71_characters_is_cut_at_70_in_the_title(self):
        # Scenario: An issue from an entry
        # Fails when: the title of an entry whose text holds 71 characters holds the 71st character, holds fewer than the first 70, or holds a mark added at the cut
        self.add(dict(A, text=TEXT_71))
        done = self.issued("D1")
        self.assertEqual(self.title(self.the_call(done), done), TITLE_71, self.where(done))

    def test_gh_runs_in_the_root_of_the_repo_when_the_tool_runs_in_a_folder_below_it(self):
        # Scenario: An issue from an entry
        # Fails when: the tool runs `gh` in the folder that the tool was called in, or in any folder other than the root of the repo
        self.add(A)
        done = self.issued("D1", cwd=self.repo / "src")
        self.assertEqual(os.path.realpath(self.the_call(done)["cwd"]),
                         os.path.realpath(str(self.repo)), self.where(done))

    def test_the_body_file_stands_outside_the_repo_and_is_gone_after_the_call(self):
        # Scenario: An issue from an entry
        # Fails when: the tool writes the body file inside the repo, or leaves it behind after the call
        self.add(A)
        done = self.issued("D1")
        call = self.the_call(done)
        self.body(call, done)
        self.assertFalse(inside(call["body_file"], self.repo),
                         "the body file stands in the repo\n" + self.where(done))
        self.assertFalse(os.path.exists(call["body_file"]),
                         "the body file is left after the call\n" + self.where(done))
        self.assertEqual(self.status(), [], self.where(done))


# ---------------------------------------------------------------------------
# debt-log: An issue holds the entry but not its thread
# ---------------------------------------------------------------------------


class TheIssueHoldsNoThread(IssueCase):

    def setUp(self):
        super().setUp()
        self.add(A, **THREAD)

    def test_neither_the_title_nor_the_body_holds_the_thread_id_or_the_thread_name(self):
        # Scenario: The issue holds no thread
        # Fails when: the title or the body file of the issue of an entry whose found holds a thread holds the thread id or the thread name
        done = self.issued("D1")
        call = self.the_call(done)
        title, body = self.title(call, done), self.body(call, done).decode("utf-8")
        for part, text in (("title", title), ("body", body)):
            for value in (THREAD_ID, THREAD_NAME):
                with self.subTest(part=part, thread=value):
                    self.assertNotIn(value, text, self.where(done))

    def test_the_entry_still_holds_the_thread_id_and_the_thread_name(self):
        # Scenario: The issue holds no thread
        # Fails when: the issue of an entry removes or empties the thread id or the thread name of its found, so the thread no longer stands in the log
        done = self.issued("D1")
        self.assertEqual(thread_of(self.entry("D1")),
                         {"thread_id": THREAD_ID, "thread_name": THREAD_NAME}, self.where(done))


class TheBodyHoldsTheEntry(IssueCase):
    """The repo stands in the folder `quillwort`, so the project of its entries is a name that no
    other field of the body holds."""

    PROJECT = "quillwort"
    ENTRY = {"type": "security", "text": "The upload logs the name of a refused file twice.",
             "where": "src/upload.py:2",
             "why": "A reader of the log cannot tell two refusals from one.",
             "change": "kestrel-names", "pass": "7", "check": "smell"}

    def setUp(self):
        super().setUp()
        moved = self.tmp / self.PROJECT
        self.repo.rename(moved)
        self.repo = moved

    def test_the_body_holds_the_type_place_commit_text_why_project_change_pass_and_check(self):
        # Scenario: The issue holds no thread
        # Fails when: the body file lacks the type, the place, the short found commit, the text, the why that differs from the text, the project, the change, the pass or the check of the entry, or holds the whole hash of the commit
        self.add(self.ENTRY, **THREAD)
        commit = self.head()
        done = self.issued("D1")
        body = self.body(self.the_call(done), done).decode("utf-8")
        checks = {"type": r"\bsecurity\b", "place": re.escape("src/upload.py:2"),
                  "short commit": re.escape(commit[:7]), "text": re.escape(self.ENTRY["text"]),
                  "why": re.escape(self.ENTRY["why"]), "project": r"\bquillwort\b",
                  "change": r"\bkestrel-names\b", "pass": r"\b7\b", "check": r"\bsmell\b"}
        for name, pattern in checks.items():
            with self.subTest(field=name):
                self.assertRegex(body, pattern, self.where(done))
        with self.subTest(field="whole commit"):
            self.assertNotIn(commit, body, "the body holds the whole hash %s\n%s"
                             % (commit, self.where(done)))

    def test_a_why_that_is_the_text_leaves_the_text_once_in_the_body(self):
        # Scenario: The issue holds no thread
        # Fails when: the body file of an entry whose why is its text holds the text twice, once as the text and once as the why, or does not hold it
        self.add(dict(self.ENTRY, text=LONG_TEXT, why=LONG_TEXT))
        done = self.issued("D1")
        body = self.body(self.the_call(done), done).decode("utf-8")
        self.assertEqual(body.count(LONG_TEXT), 1, self.where(done))


# ---------------------------------------------------------------------------
# debt-log: An issue from an entry passes its text to no shell (refusals and failures)
# ---------------------------------------------------------------------------


class AnEntryWithAnIssue(IssueCase):

    def setUp(self):
        super().setUp()
        self.add(A)
        self.add(B)

    def test_a_second_issue_of_an_entry_is_refused_writes_nothing_and_calls_no_gh(self):
        # Scenario: An entry with an issue
        # Fails when: `issue D1` of an entry that holds a link exits other than 2, prints no one line on stderr that starts with `debt:`, opens a second issue, writes a new link, or changes either file of the log
        self.issued("D1")
        before = self.files()
        self.answer(stdout="https://github.com/owner/repo/issues/43\n")
        done = self.issue("D1")
        self.assertRefused(done, before)
        self.assertEqual(len(self.calls()), 1, "gh was called again\n" + self.where(done))

    def test_the_refusal_names_the_link(self):
        # Scenario: An entry with an issue
        # Fails when: the refusal of the issue of an entry that holds a link does not name that link on stderr
        self.issued("D1")
        done = self.issue("D1")
        self.assertEqual(done.returncode, 2, self.where(done))
        self.assertIn(LINK, done.stderr, self.where(done))

    def test_two_issues_of_one_entry_started_at_once_open_one_issue(self):
        # Scenario: An entry with an issue
        # Fails when: two `issue` calls of one entry that run at the same time both call `gh`, so the entry gets two issues and keeps the link of one, or both are refused
        self.answer(sleep=0.3)
        for number in range(3):
            entry_id = self.add(dict(A, text="Round %d: an entry that two sessions link." % number,
                                     where="src/upload.py:%d" % (100 + number)))
            calls = len(self.calls())
            results = self.at_once([["issue", entry_id], ["issue", entry_id]])
            codes = sorted(done.returncode for done in results)
            self.assertEqual(codes, [0, 2], "round %d\n%s" % (number, self.where(results[-1])))
            self.assertEqual(len(self.calls()) - calls, 1, "round %d: gh was called %d times\n%s"
                             % (number, len(self.calls()) - calls, self.where(results[-1])))
            self.assertEqual(self.entry(entry_id).get("issue"), LINK, self.where(results[-1]))


class AnIssueForAnIdThatIsNotInTheLog(IssueCase):

    def setUp(self):
        super().setUp()
        for entry in (A, B, C):
            self.add(entry)
        self.closed("D3")

    def test_an_issue_of_an_id_that_no_entry_holds_is_refused_and_calls_no_gh(self):
        # Scenario: An issue for an id that is not in the log
        # Fails when: `issue D9`, an id that no entry of the project holds, exits other than 2, prints no one line on stderr that starts with `debt:`, calls `gh`, or changes either file of the log
        self.issued("D1")
        before = self.files()
        done = self.issue("D9")
        self.assertRefused(done, before)
        self.assertEqual(len(self.calls()), 1, "gh was called for D9\n" + self.where(done))

    def test_the_refusal_names_the_id(self):
        # Scenario: An issue for an id that is not in the log
        # Fails when: the refusal of `issue D9` does not name `D9` on stderr
        done = self.issue("D9")
        self.assertEqual(done.returncode, 2, self.where(done))
        self.assertRegex(done.stderr, r"\bD9\b", self.where(done))

    def test_an_issue_of_an_id_that_stands_only_in_the_archive_is_refused(self):
        # Scenario: An issue for an id that is not in the log
        # Fails when: `issue D3`, an id that `debt.yaml` does not hold because it was closed, calls `gh`, writes a link into the archive or puts the entry back into the log, or exits other than 2
        self.issued("D1")
        before = self.files()
        done = self.issue("D3")
        self.assertRefused(done, before)
        self.assertRegex(done.stderr, r"\bD3\b", self.where(done))
        self.assertEqual(len(self.calls()), 1, "gh was called for D3\n" + self.where(done))


class AnIssueInAProjectWithNoLog(IssueCase):

    def test_an_issue_in_a_project_with_no_log_is_refused_and_calls_no_gh(self):
        # Scenario: An issue for an id that is not in the log
        # Fails when: `issue D1` in a project with no log exits other than 2, does not name `D1` on stderr, calls `gh`, or writes either file of the log
        before = self.files()
        self.assertEqual(before, {"debt.yaml": None, "debt.archive.yaml": None})
        done = self.issue("D1")
        self.assertRefused(done, before)
        self.assertRegex(done.stderr, r"\bD1\b", self.where(done))
        self.assertEqual(self.calls(), [], self.where(done))


class TheHostFails(IssueCase):

    def setUp(self):
        super().setUp()
        self.add(A)
        self.add(B)

    def test_gh_that_exits_1_makes_the_tool_exit_1_with_one_line_and_no_link(self):
        # Scenario: The host fails
        # Fails when: the tool exits other than 1 when `gh issue create` exits 1, prints other than one line on stderr that starts with `debt:` (passing on the line of `gh` too), writes a link into the entry, or changes either file of the log
        self.answer(stdout="", stderr=FAILED, code=1)
        before = self.files()
        done = self.issue("D1")
        self.assertRefused(done, before, code=1)
        self.assertEqual(len(self.calls()), 1, self.where(done))
        self.assertNotIn("issue", self.entry("D1"), self.where(done))

    def test_a_link_that_a_failed_gh_prints_is_not_written(self):
        # Scenario: The host fails
        # Fails when: the tool reads the link from the output of a `gh` that exited 1 and writes it into the entry, or exits other than 1
        self.answer(stdout=PRINTED, stderr=FAILED, code=1)
        before = self.files()
        done = self.issue("D1")
        self.assertRefused(done, before, code=1)
        self.assertNotIn("issue", self.entry("D1"), self.where(done))

    def test_gh_that_exits_2_or_4_makes_the_tool_exit_1(self):
        # Scenario: The host fails
        # Fails when: the tool passes on the exit code of a `gh` that exits 2 or 4 instead of exiting 1, takes a code other than 0 and 1 as done, or writes a link
        for code in (2, 4):
            with self.subTest(code=code):
                self.answer(stdout=PRINTED, stderr=FAILED, code=code)
                before = self.files()
                self.assertRefused(self.issue("D1"), before, code=1)

    def test_the_body_file_is_gone_after_a_failed_call(self):
        # Scenario: The host fails
        # Fails when: the tool leaves the body file behind when `gh` exits 1
        self.answer(stdout="", stderr=FAILED, code=1)
        done = self.issue("D1")
        self.assertEqual(done.returncode, 1, self.where(done))
        call = self.the_call(done)
        self.body(call, done)
        self.assertFalse(os.path.exists(call["body_file"]),
                         "the body file is left after the failed call\n" + self.where(done))


if __name__ == "__main__":
    unittest.main()
