"""Tests of skills/context/context-inbox.py (slice S1 of context-inbox), run as a subprocess.

Expected values come from the spec context-inbox and the interface sheet of the change. The
fixture Inbox is maintainer/fixtures/context/inbox/data: Plannotator 0.29.29 field names only,
with made-up text. It holds two projects; the project `wombat-repo` names the root of the
scratch checkout (the placeholder `__ROOT__` is replaced at copy time), the other names a folder
elsewhere. In the project of the checkout, thread LINKED gets a reaction that settles at seq 13,
thread UNLINKED gets one that settles at seq 9; the other project's thread OTHER gets one at seq 11.
The newest line of the project of the checkout is seq 14, and `seq.json` holds 20.

Every test copies the fixture into a scratch data folder, passes it by `--data-dir` and by
PLANNOTATOR_DATA_DIR, and sets HOME to a scratch folder, so no test reads the owner's Inbox.
The one exception is RealInboxTest (slice S10): there Plannotator itself writes a scratch data
folder, and the test is skipped where Plannotator is not installed.
The scratch checkout is a git repo and the working folder of the reader; its run folder stands
at `<home>/.i2c/runs/<root with / as ->/<run>`, as skills/grilling/RUN.md finds it.
"""
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INBOX = os.path.join(ROOT, "skills", "context", "context-inbox.py")
RECORD = os.path.join(ROOT, "skills", "context", "context-record.py")
FIXTURE = os.path.join(ROOT, "maintainer", "fixtures", "context", "inbox", "data")
MAIN_KEY = "wombat-repo-3f9a1c2b7d4e"
MAIN_MESSAGES = os.path.join(FIXTURE, "inbox", "projects", MAIN_KEY, "messages.jsonl")
LINKED = "msg_01HXTESTLINKED00000000000"
UNLINKED = "msg_01HXTESTUNLINKED000000000"
OTHER = "msg_01HXTESTOTHER00000000000"
SETTLED_SEQ = 13
NEWEST_SEQ = 14
SEQ_FILE_VALUE = 20
VERSION = "0.29.29"
LABEL = "Looks good"
ID = r"r-[a-z2-7]{12}"
FIXED_MTIME = 1_700_000_000


def fixture_lines(path, thread):
    """The raw lines (bytes, no newline) of a fixture file that belong to a thread."""
    with open(path, "rb") as f:
        raw = f.read().split(b"\n")
    return [line for line in raw if line and json.loads(line)["record"]["thread_id"] == thread]


def scalars(value):
    """Every key and scalar value of a JSON value, so a test can look for a value by itself."""
    if isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from scalars(item)
    elif isinstance(value, list):
        for item in value:
            yield from scalars(item)
    else:
        yield value


class InboxReadBase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = os.path.realpath(tmp.name)
        self.home = os.path.join(base, "home")
        self.repo = os.path.join(base, "repo")
        self.data = os.path.join(base, "pdata")
        os.makedirs(self.home)
        os.makedirs(self.repo)
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        shutil.copytree(FIXTURE, self.data)
        for folder, _dirs, files in os.walk(self.data):
            for name in files:
                path = os.path.join(folder, name)
                if name == "project.json":
                    with open(path, encoding="utf-8") as f:
                        text = f.read()
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(text.replace("__ROOT__", json.dumps(self.repo)[1:-1]))
                os.utime(path, (FIXED_MTIME, FIXED_MTIME))
        self.run_dir = os.path.join(self.home, ".i2c", "runs", self.repo.replace("/", "-"), "s1-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")

    def env(self):
        unset = ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW", "PLANNOTATOR_DATA_DIR")
        env = {k: v for k, v in os.environ.items() if k not in unset}
        env["HOME"] = self.home
        env["PLANNOTATOR_DATA_DIR"] = self.data
        return env

    def link(self, thread):
        done = subprocess.run([sys.executable, RECORD, "add", "event", "--kind", "thread", "--thread", thread,
                               "--run", self.run_dir], capture_output=True, text=True, env=self.env(),
                              cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)

    def read(self):
        return subprocess.run([sys.executable, INBOX, "read", "--run", self.run_dir, "--data-dir", self.data],
                              capture_output=True, text=True, env=self.env(), cwd=self.repo)

    def read_ok(self):
        done = self.read()
        self.assertEqual(done.returncode, 0, done.stderr)
        return done

    def log_bytes(self):
        with open(self.log, "rb") as f:
            return f.read()

    def records(self):
        return [json.loads(x) for x in self.log_bytes().decode("utf-8").splitlines()]

    def interactions(self):
        return [r for r in self.records() if r["type"] == "interaction"]

    def names(self, record, thread):
        return record["body"].get("of") == thread or thread in record["source"]

    def snapshot(self):
        found = {}
        for folder, _dirs, files in os.walk(self.data):
            for name in files:
                path = os.path.join(folder, name)
                with open(path, "rb") as f:
                    found[os.path.relpath(path, self.data)] = (f.read(), os.stat(path).st_mtime_ns)
        return found


class ProjectAndThreadTest(InboxReadBase):
    def test_project_is_found_by_its_root(self):
        # Scenario "The project is found by its root": the run links a thread of each project,
        # so a reader that read the other project would write a second interaction.
        self.link(LINKED)
        self.link(OTHER)
        self.read_ok()
        written = self.interactions()
        self.assertEqual([r["body"]["of"] for r in written], [LINKED])
        self.assertFalse([r for r in self.records() if self.names(r, OTHER)])

    def test_line_of_a_thread_that_no_event_links_is_ignored(self):
        # Scenario "A line of a thread that no event links is ignored": UNLINKED has a settled reaction.
        self.link(LINKED)
        self.read_ok()
        self.assertFalse([r for r in self.records() if self.names(r, UNLINKED)])
        self.assertEqual(len(self.interactions()), 1)


class SettledReactionTest(InboxReadBase):
    def test_settled_reaction_is_recorded(self):
        # Scenario "A settled reaction is recorded".
        self.link(LINKED)
        done = self.read_ok()
        written = self.interactions()
        self.assertEqual(len(written), 1)
        record = written[0]
        self.assertEqual(record["body"]["kind"], "reaction")
        self.assertEqual(record["body"]["reaction"], LABEL)
        self.assertEqual(record["body"]["of"], LINKED)
        self.assertEqual(record["by"], "owner")
        self.assertEqual(record["source"], "inbox:%s#%d" % (LINKED, SETTLED_SEQ))
        self.assertEqual(done.stdout.splitlines(),
                         ["%s interaction reaction" % record["id"], "cursor %d" % NEWEST_SEQ])


class CursorTest(InboxReadBase):
    def cursor(self):
        with open(os.path.join(self.run_dir, "inbox-cursor.json"), encoding="utf-8") as f:
            return json.load(f)

    def test_cursor_file_records_the_read(self):
        # Scenario "The cursor file records the read". The spec names what the file holds, not its
        # keys, so the test looks for each value: the newest seq, the seq.json value, the size of
        # each file read (by its name) and the Plannotator version.
        self.link(LINKED)
        self.read_ok()
        values = list(scalars(self.cursor()))
        self.assertIn(NEWEST_SEQ, values)
        self.assertIn(SEQ_FILE_VALUE, values)
        self.assertIn(VERSION, values)
        self.assertIn(os.path.getsize(MAIN_MESSAGES), values)
        strings = [v for v in values if isinstance(v, str)]
        for name in ("messages.jsonl", "questions.jsonl", "annotations.jsonl"):
            self.assertTrue(any(name in s for s in strings), name)

    def test_second_read_writes_nothing(self):
        # Scenario "A second read writes nothing".
        self.link(LINKED)
        self.read_ok()
        before = self.log_bytes()
        again = self.read_ok()
        self.assertEqual(again.stdout, "cursor %d\n" % NEWEST_SEQ)
        self.assertEqual(self.log_bytes(), before)

    def test_read_leaves_the_plannotator_files_as_they_were(self):
        # Scenario "A read leaves the Plannotator files as they were": same files, bytes and mtimes.
        self.link(LINKED)
        before = self.snapshot()
        self.read_ok()
        self.assertEqual(self.snapshot(), before)

    def test_done_when_one_settled_reaction_gives_one_record_a_cursor_and_a_quiet_second_read(self):
        # Done when: one interaction, the line `cursor <seq>`, an inbox-cursor.json, and a second
        # read writes nothing.
        self.link(LINKED)
        first = self.read_ok()
        self.assertEqual(len(self.interactions()), 1)
        self.assertEqual(first.stdout.splitlines()[-1], "cursor %d" % NEWEST_SEQ)
        self.assertTrue(os.path.isfile(os.path.join(self.run_dir, "inbox-cursor.json")))
        count = len(self.records())
        second = self.read_ok()
        self.assertEqual(second.stdout.splitlines(), ["cursor %d" % NEWEST_SEQ])
        self.assertEqual(len(self.records()), count)


class RawThreadTest(InboxReadBase):
    def raw_files(self):
        folder = os.path.join(self.run_dir, "inbox")
        found = {}
        for here, _dirs, files in os.walk(folder):
            for name in files:
                with open(os.path.join(here, name), "rb") as f:
                    found[os.path.relpath(os.path.join(here, name), folder)] = f.read()
        return found

    def test_each_line_of_a_linked_thread_is_copied_raw(self):
        # Scenario "Each line of a linked thread is copied raw": four lines of LINKED (seq 3, 7,
        # 13, 14), of which only seq 13 yields a record; each is copied byte for byte, in seq order.
        self.link(LINKED)
        self.read_ok()
        want = b"".join(line + b"\n" for line in fixture_lines(MAIN_MESSAGES, LINKED))
        path = os.path.join(self.run_dir, "inbox", LINKED + ".jsonl")
        with open(path, "rb") as f:
            self.assertEqual(f.read(), want)

    def test_line_of_an_unlinked_thread_is_not_copied(self):
        # Scenario "A line of an unlinked thread is not copied".
        self.link(LINKED)
        self.read_ok()
        files = self.raw_files()
        self.assertNotIn(UNLINKED + ".jsonl", files)
        for line in fixture_lines(MAIN_MESSAGES, UNLINKED):
            for name, data in files.items():
                self.assertNotIn(line, data, name)


FORMAT = os.path.join(ROOT, "maintainer", "fixtures", "context", "inbox", "format")
FORMAT_MESSAGE = "msg_01HXTESTFORMAT000000000"
BREAK_SEQ = 17


class FormatBreakTest(InboxReadBase):
    """Slice S2 of context-inbox: the reader stops on an unknown format.

    Each folder under maintainer/fixtures/context/inbox/format holds lines that a test appends to
    the files of the same name in the project of the checkout. Every case first adds, in thread
    LINKED, a new message FORMAT_MESSAGE (seq 15) with a settled reaction `Nice` (seq 16), so a
    reader that wrote records before it reached the break would write one. The break is at seq 17:
    `version-2` a message line of `v` 2, `unknown-kind` a line of kind `poll` in messages.jsonl,
    `no-prompt` a question line with no `prompt`. `extra-field` holds lines 15 and 16 with a field
    no fixture knew, at the line and in the record.
    """

    def append_case(self, case):
        folder = os.path.join(FORMAT, case)
        project = os.path.join(self.data, "inbox", "projects", MAIN_KEY)
        for name in sorted(os.listdir(folder)):
            with open(os.path.join(folder, name), "rb") as f:
                lines = f.read()
            with open(os.path.join(project, name), "ab") as f:
                f.write(lines)

    def break_line(self, case, name):
        with open(os.path.join(FORMAT, case, name), "rb") as f:
            return [x for x in f.read().split(b"\n") if x][-1]

    def cursor_bytes(self):
        path = os.path.join(self.run_dir, "inbox-cursor.json")
        if not os.path.exists(path):
            return None
        with open(path, "rb") as f:
            return f.read()

    def read_then_break(self, case):
        """A good first read, then the case's lines, then a second read. Returns the second read
        and the log and cursor bytes from before it."""
        self.link(LINKED)
        self.read_ok()
        log_before, cursor_before = self.log_bytes(), self.cursor_bytes()
        self.assertIsNotNone(cursor_before)
        self.append_case(case)
        return self.read(), log_before, cursor_before

    def assert_names(self, text, word):
        self.assertRegex(text, r"(?<![\w.-])%s(?![\w-])" % word.replace(".", r"\."))

    def test_line_of_version_2_stops_the_read(self):
        # Scenario "A line of version 2 stops the read": exit 1, the seq, the kind and the field
        # `v` on standard error, no new record, inbox-cursor.json as before.
        done, log_before, cursor_before = self.read_then_break("version-2")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assert_names(done.stderr, str(BREAK_SEQ))
        self.assert_names(done.stderr, "message")
        self.assert_names(done.stderr, "v")
        self.assertEqual(self.log_bytes(), log_before)
        self.assertEqual(self.cursor_bytes(), cursor_before)

    def test_line_of_version_2_on_a_first_read_writes_no_record_and_no_cursor(self):
        # Scenario "A line of version 2 stops the read", on a first read: the settled reaction of
        # seq 13 and the one of seq 16 come before the break, and still no record is written and
        # no cursor file appears (the cursor stays as it was: none).
        self.link(LINKED)
        self.append_case("version-2")
        log_before = self.log_bytes()
        done = self.read()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), log_before)
        self.assertEqual(self.interactions(), [])
        self.assertIsNone(self.cursor_bytes())

    def test_unknown_kind_in_a_file_it_reads_stops_the_read(self):
        # Scenario "An unknown kind in a file it reads stops the read": exit 1, standard error
        # names the seq, the kind `poll` and the file messages.jsonl, and nothing is written.
        done, log_before, cursor_before = self.read_then_break("unknown-kind")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assert_names(done.stderr, str(BREAK_SEQ))
        self.assert_names(done.stderr, "poll")
        self.assertIn("messages.jsonl", done.stderr)
        self.assertEqual(self.log_bytes(), log_before)
        self.assertEqual(self.cursor_bytes(), cursor_before)

    def test_known_record_without_a_field_the_reader_relies_on_stops_the_read(self):
        # Scenario "A known record without a field the reader relies on stops the read": a question
        # line with no `prompt`; exit 1, standard error names the seq, the kind `question` and the
        # field `prompt`, and nothing is written.
        done, log_before, cursor_before = self.read_then_break("no-prompt")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assert_names(done.stderr, str(BREAK_SEQ))
        self.assert_names(done.stderr, "question")
        self.assert_names(done.stderr, "prompt")
        self.assertEqual(self.log_bytes(), log_before)
        self.assertEqual(self.cursor_bytes(), cursor_before)

    def test_field_the_reader_does_not_know_is_ignored(self):
        # Scenario "A field the reader does not know is ignored" (guard: the reader of S1 already
        # reads such a line): the settled reaction of seq 16 carries an unknown field and is read
        # as usual, beside the one of seq 13.
        self.link(LINKED)
        self.append_case("extra-field")
        done = self.read_ok()
        sources = [r["source"] for r in self.interactions()]
        self.assertEqual(sources, ["inbox:%s#%d" % (LINKED, SETTLED_SEQ),
                                   "inbox:%s#%d" % (FORMAT_MESSAGE, 16)])
        self.assertEqual(self.interactions()[1]["body"]["reaction"], "Nice")
        self.assertEqual(done.stdout.splitlines()[-1], "cursor 16")

    def test_line_that_stops_the_read_is_still_copied(self):
        # Scenario "A line that stops the read is still copied": inbox/<thread id>.jsonl holds the
        # line of v 2, and the log gains no record.
        done, log_before, _cursor = self.read_then_break("version-2")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        with open(os.path.join(self.run_dir, "inbox", LINKED + ".jsonl"), "rb") as f:
            raw = f.read().split(b"\n")
        self.assertIn(self.break_line("version-2", "messages.jsonl"), raw)
        self.assertEqual(self.log_bytes(), log_before)

    def test_done_when_each_break_gives_exit_1_its_seq_kind_and_field_no_record_and_the_same_cursor(self):
        # Done when: a line of `v` 2, an unknown kind and a question missing `prompt` each give
        # exit 1, the seq, kind and field on standard error, no new record and an unchanged
        # cursor. The changed field of an unknown kind is `kind` (interface sheet: "the line's
        # seq, kind and the missing or changed field").
        cases = (("version-2", "message", "v"), ("unknown-kind", "poll", "kind"),
                 ("no-prompt", "question", "prompt"))
        for case, kind, field in cases:
            with self.subTest(case=case):
                self.setUp()
                done, log_before, cursor_before = self.read_then_break(case)
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
                self.assert_names(done.stderr, str(BREAK_SEQ))
                self.assert_names(done.stderr, kind)
                self.assert_names(done.stderr, field)
                self.assertEqual(self.log_bytes(), log_before)
                self.assertEqual(self.cursor_bytes(), cursor_before)


CARD = os.path.join(ROOT, "maintainer", "fixtures", "context", "inbox", "card")
CARD_MESSAGE = "msg_01HXTESTCARD0000000000000"
SAME_KEY = "which-file-holds-the-tally"
NORMALIZED_KEY = "where-does-the-count-live"


class CardMatchTest(InboxReadBase):
    """Slice S3 of context-inbox: a card is matched to an open question.

    Each folder under maintainer/fixtures/context/inbox/card holds lines that a test appends to the
    files of the same name in the project of the checkout. `same-line` and `normalized` each add, in
    thread LINKED, an agent message CARD_MESSAGE (seq 15) and one unanswered card of it (seq 16):
    `same-line` with the first line `Which file holds the tally?` and the key SAME_KEY,
    `normalized` with `**Where does the  COUNT live?**` and the key NORMALIZED_KEY. `changed-state`
    holds a later snapshot of the `normalized` card (seq 17): a new revision with another
    `holds_up`, still unanswered. Plannotator's question id is `<message id>/<key>`, so the `ref`
    of the `status` `sent` is that id. The asks come from the scenarios of the spec.
    """

    def append_case(self, case):
        folder = os.path.join(CARD, case)
        project = os.path.join(self.data, "inbox", "projects", MAIN_KEY)
        for name in sorted(os.listdir(folder)):
            with open(os.path.join(folder, name), "rb") as f:
                lines = f.read()
            with open(os.path.join(project, name), "ab") as f:
                f.write(lines)

    def ask(self, text):
        done = subprocess.run([sys.executable, RECORD, "add", "question", "--ask", text, "--background",
                               "A made-up background.", "--choice", "In the core", "--choice", "In the reader",
                               "--run", self.run_dir], capture_output=True, text=True, env=self.env(),
                              cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def sent(self):
        return [r for r in self.records() if r["type"] == "status" and r["body"].get("state") == "sent"]

    def test_card_matches_the_question_with_the_same_first_line(self):
        # Scenario "A card matches the question with the same first line": a status with state
        # `sent` names that question, its ref is `<message id>/<key>`, and the output has its line
        # `<id> status sent` (interface sheet: one line per record written).
        self.link(LINKED)
        question = self.ask("Which file holds the tally?")
        self.append_case("same-line")
        done = self.read_ok()
        sent = self.sent()
        self.assertEqual(len(sent), 1, sent)
        self.assertEqual(sent[0]["about"], [question])
        self.assertEqual(sent[0]["body"]["ref"], "%s/%s" % (CARD_MESSAGE, SAME_KEY))
        self.assertIn("%s status sent" % sent[0]["id"], done.stdout.splitlines())
        self.assertEqual(done.stdout.splitlines()[-1], "cursor 16")

    def test_case_emphasis_spacing_and_closing_punctuation_are_set_aside(self):
        # Scenario "Case, emphasis marks, spacing and closing punctuation are set aside": the card
        # line `**Where does the  COUNT live?**` matches the ask `where does the count live`. A
        # second open question whose first line differs by a word gets no status, so a reader that
        # names every open question, or the wrong one, fails.
        self.link(LINKED)
        question = self.ask("where does the count live")
        decoy = self.ask("where does the counter live")
        self.append_case("normalized")
        self.read_ok()
        sent = self.sent()
        self.assertEqual([r["about"] for r in sent], [[question]])
        self.assertFalse([r for r in self.records() if r["type"] == "status" and decoy in r["about"]])

    def test_card_seen_again_gets_no_second_status(self):
        # Scenario "A card seen again gets no second status": the question already has a status
        # `sent` for the card from an earlier read, and the card changes state.
        self.link(LINKED)
        question = self.ask("where does the count live")
        self.append_case("normalized")
        self.read_ok()
        self.assertEqual(len(self.sent()), 1)
        self.append_case("changed-state")
        again = self.read_ok()
        sent = self.sent()
        self.assertEqual(len(sent), 1, sent)
        self.assertEqual(sent[0]["about"], [question])
        self.assertNotRegex(again.stdout, r"(?m) status sent$")

    def test_card_seen_again_in_the_same_read_gets_no_second_status(self):
        # Scenario "A card seen again gets no second status", within one read: the card's first
        # snapshot and its changed state are both new, and one status `sent` is written.
        self.link(LINKED)
        question = self.ask("where does the count live")
        self.append_case("normalized")
        self.append_case("changed-state")
        done = self.read_ok()
        sent = self.sent()
        self.assertEqual([r["about"] for r in sent], [[question]])
        self.assertEqual(len(re.findall(r"(?m) status sent$", done.stdout)), 1)

    def test_done_when_a_card_that_differs_only_in_case_emphasis_spacing_and_punctuation_gives_one_sent(self):
        # Done when: a fixture thread with a card whose first line differs from the `ask` only in
        # case, emphasis, spacing and closing punctuation gives one `status` `sent` with
        # `<message id>/<key>` in `ref`.
        self.link(LINKED)
        question = self.ask("where does the count live")
        self.append_case("normalized")
        self.read_ok()
        statuses = [r for r in self.records() if r["type"] == "status"]
        self.assertEqual(len(statuses), 1, statuses)
        self.assertEqual(statuses[0]["body"]["state"], "sent")
        self.assertEqual(statuses[0]["body"]["ref"], "%s/%s" % (CARD_MESSAGE, NORMALIZED_KEY))
        self.assertEqual(statuses[0]["about"], [question])


ANSWER = os.path.join(ROOT, "maintainer", "fixtures", "context", "inbox", "answer")
TALLY = "Which file holds the tally?"
CURSOR_ASK = "Who writes the cursor file?"
SPLIT_ASK = "Where does the split go?"
NOTE = "The core already holds the log."
OWN_WORDS = "A new file of its own"
SENT_SEQ = 19


class AnswerTest(InboxReadBase):
    """Slice S4 of context-inbox: a sent answer becomes an answer record.

    Each folder under maintainer/fixtures/context/inbox/answer holds lines that a test appends to the
    files of the same name in the project of the checkout, as in CardMatchTest. `saved`, `sent-pick`,
    `sent-again` and `sent-other` are later snapshots of the card of S3's `card/same-line` fixture
    (agent message CARD_MESSAGE at seq 15, its unanswered card SAME_KEY at seq 16):
    `saved` (seq 17) the pick `In the core` with the note NOTE and no `sent_reply_id`;
    `sent-pick` the owner's reply (seq 18) and the same pick and note sent (seq 19);
    `sent-again` (seq 20) the sent snapshot again with only `holds_up` changed;
    `sent-other` the reply (seq 18) and the owner's own words OWN_WORDS sent in `answer.other` (seq 19).
    `skipped` is whole by itself: one agent message with two cards (TALLY, then CURSOR_ASK), and a
    reply that skips the first (`answer.skipped`, seq 19) and picks `The reader` on the second with a
    note (seq 20). `other-label` is whole by itself: a card of SPLIT_ASK recommending `At the file`
    (seq 15, 16), and a reply that sends `At the line` with no note (seq 17, 18).
    Plannotator's `answer` holds `selected`, `note`, `other`, `text` and `skipped`.
    """

    def append(self, folder, case):
        project = os.path.join(self.data, "inbox", "projects", MAIN_KEY)
        for name in sorted(os.listdir(os.path.join(folder, case))):
            with open(os.path.join(folder, case, name), "rb") as f:
                lines = f.read()
            with open(os.path.join(project, name), "ab") as f:
                f.write(lines)

    def ask(self, text, choices=("In the core", "In the reader"), recommended=None):
        args = [sys.executable, RECORD, "add", "question", "--ask", text, "--background", "A made-up background."]
        for label in choices:
            args += ["--choice", label]
        if recommended is not None:
            args += ["--recommended", recommended]
        done = subprocess.run(args + ["--run", self.run_dir], capture_output=True, text=True, env=self.env(),
                              cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def answers(self, question=None):
        return [r for r in self.records() if r["type"] == "answer" and (question is None or question in r["about"])]

    def sent(self, question):
        return [r for r in self.records() if r["type"] == "status" and r["body"].get("state") == "sent"
                and question in r["about"]]

    def state(self):
        # The replay of the core, its public reading of a log, tells whether a question is open or needs a why.
        sys.path.insert(0, os.path.join(ROOT, "skills", "context"))
        import context_core
        return context_core.replay(context_core.read(self.run_dir)[0])

    def assert_inbox_source(self, record, key, seq):
        # `source.ref` holds the message id, the key and the seq after a `#` (spec; the form of S1 and S3).
        self.assertTrue(record["source"].startswith("inbox:"), record["source"])
        self.assertIn(CARD_MESSAGE, record["source"])
        self.assertIn(key, record["source"])
        self.assertTrue(record["source"].endswith("#%d" % seq), record["source"])

    def test_sent_pick_becomes_an_owner_answer(self):
        # Scenario "A sent pick becomes an owner answer": an answer by owner names the question, with
        # the label in `choice`, the note in `why` and `quote`, and a source.ref of the message id,
        # the key and the seq; the output has its line (interface sheet: one line per record written).
        self.link(LINKED)
        question = self.ask(TALLY)
        self.append(CARD, "same-line")
        self.append(ANSWER, "sent-pick")
        done = self.read_ok()
        answers = self.answers()
        self.assertEqual(len(answers), 1, answers)
        answer = answers[0]
        self.assertEqual(answer["about"], [question])
        self.assertEqual(answer["by"], "owner")
        self.assertEqual(answer["body"]["choice"], "In the core")
        self.assertEqual(answer["body"]["why"], NOTE)
        self.assertEqual(answer["body"]["quote"], NOTE)
        self.assertNotIn("other", answer["body"])
        self.assert_inbox_source(answer, SAME_KEY, SENT_SEQ)
        self.assertTrue([x for x in done.stdout.splitlines() if re.match(r"%s answer(\s|$)" % answer["id"], x)],
                        done.stdout)

    def test_sent_answer_in_the_owners_own_words_becomes_an_other_answer(self):
        # Scenario "A sent answer in the owner's own words becomes an other answer".
        self.link(LINKED)
        question = self.ask(TALLY)
        self.append(CARD, "same-line")
        self.append(ANSWER, "sent-other")
        self.read_ok()
        answers = self.answers()
        self.assertEqual(len(answers), 1, answers)
        self.assertEqual(answers[0]["about"], [question])
        self.assertEqual(answers[0]["by"], "owner")
        self.assertEqual(answers[0]["body"]["other"], OWN_WORDS)
        self.assertNotIn("choice", answers[0]["body"])

    def test_pick_that_is_saved_and_not_sent_is_not_recorded(self):
        # Scenario "A pick that is saved and not sent is not recorded": after the saved snapshot no
        # answer and the question still open; the sent snapshot then gives the one answer, from its
        # own seq, so a reader that maps answers at all is shown to pass the saved one by.
        self.link(LINKED)
        question = self.ask(TALLY)
        self.append(CARD, "same-line")
        self.append(ANSWER, "saved")
        self.read_ok()
        self.assertEqual(self.answers(), [])
        self.assertIn(question, self.state().open_questions)
        self.append(ANSWER, "sent-pick")
        self.read_ok()
        answers = self.answers()
        self.assertEqual(len(answers), 1, answers)
        self.assert_inbox_source(answers[0], SAME_KEY, SENT_SEQ)

    def test_skipped_question_stays_open(self):
        # Scenario "A skipped question stays open": the reply skips the first card and picks on the
        # second; the first question gets no answer and stays open, the second gets its answer.
        self.link(LINKED)
        skipped = self.ask(TALLY)
        picked = self.ask(CURSOR_ASK, choices=("The reader", "The hook"))
        self.append(ANSWER, "skipped")
        self.read_ok()
        self.assertEqual(self.answers(skipped), [])
        self.assertIn(skipped, self.state().open_questions)
        answers = self.answers(picked)
        self.assertEqual(len(answers), 1, answers)
        self.assertEqual(answers[0]["body"]["choice"], "The reader")
        self.assertEqual(len(self.answers()), 1)

    def test_pick_of_another_label_with_no_note_is_written(self):
        # Scenario "A pick of another label with no note is written": the answer has no why, the
        # exit code is 0, and the replay lists the question as needing a why.
        self.link(LINKED)
        question = self.ask(SPLIT_ASK, choices=("At the file", "At the line"), recommended="At the file")
        self.append(ANSWER, "other-label")
        done = self.read()
        self.assertEqual(done.returncode, 0, done.stderr)
        answers = self.answers()
        self.assertEqual(len(answers), 1, answers)
        self.assertEqual(answers[0]["about"], [question])
        self.assertEqual(answers[0]["by"], "owner")
        self.assertEqual(answers[0]["body"]["choice"], "At the line")
        self.assertNotIn("why", answers[0]["body"])
        self.assertIn(question, self.state().needs_why)

    def test_each_change_of_a_record_is_written_once(self):
        # Scenario "Each change of a record is written once": three lines of one question
        # (unanswered, answered and saved, sent) in one read give one status sent and one answer.
        self.link(LINKED)
        question = self.ask(TALLY)
        self.append(CARD, "same-line")
        self.append(ANSWER, "saved")
        self.append(ANSWER, "sent-pick")
        self.read_ok()
        self.assertEqual(len(self.sent(question)), 1, self.sent(question))
        self.assertEqual(len(self.answers(question)), 1, self.answers(question))

    def test_each_change_of_a_record_is_written_once_across_reads(self):
        # Scenario "Each change of a record is written once", one read per snapshot, then a fourth
        # snapshot that repeats the sent answer and changes only `holds_up`: still one of each.
        self.link(LINKED)
        question = self.ask(TALLY)
        for folder, case in ((CARD, "same-line"), (ANSWER, "saved"), (ANSWER, "sent-pick"), (ANSWER, "sent-again")):
            self.append(folder, case)
            self.read_ok()
        self.assertEqual(len(self.sent(question)), 1, self.sent(question))
        answers = self.answers(question)
        self.assertEqual(len(answers), 1, answers)
        self.assert_inbox_source(answers[0], SAME_KEY, SENT_SEQ)

    def test_done_when_three_snapshots_give_one_sent_and_one_owner_answer_with_the_note(self):
        # Done when: a fixture question with three snapshots (unanswered, saved, sent) gives one
        # `status` `sent` and one `answer` by `owner` with the note as `why` and `quote`.
        self.link(LINKED)
        question = self.ask(TALLY)
        self.append(CARD, "same-line")
        self.append(ANSWER, "saved")
        self.append(ANSWER, "sent-pick")
        self.read_ok()
        self.assertEqual(len(self.sent(question)), 1)
        answers = self.answers()
        self.assertEqual(len(answers), 1, answers)
        self.assertEqual(answers[0]["about"], [question])
        self.assertEqual(answers[0]["by"], "owner")
        self.assertEqual(answers[0]["body"]["why"], NOTE)
        self.assertEqual(answers[0]["body"]["quote"], NOTE)


UNMATCHED_MESSAGE = "msg_01HXTESTUNMATCHED00000000"
UNMATCHED_KEY = "which-branch-holds-the-draft"
UNMATCHED_CARD = "%s/%s" % (UNMATCHED_MESSAGE, UNMATCHED_KEY)
UNMATCHED_LINE = "Which branch holds the draft?"
UNMATCHED_SEQ = 23


class UnmatchedCardTest(InboxReadBase):
    """Slice S5 of context-inbox: an answered card that matches no question of the run is a fault.

    maintainer/fixtures/context/inbox/unmatched holds, in thread LINKED, an agent message
    UNMATCHED_MESSAGE (seq 20) with one card whose first line UNMATCHED_LINE no question of the run
    has, its unanswered snapshot (seq 21), the owner's reply (seq 22) and its sent answer (seq 23,
    the last line). It comes after S4's `card/same-line` and `answer/sent-pick` (the question TALLY,
    answered and sent at seq 19), and after the settled reaction of the base fixture (seq 13), so in
    `seq` order a reaction and a matched answer come before the unmatched card. A test that appends
    it sets `seq.json` to 23, as a real Inbox holds a value at or above its newest line.
    The card is named by Plannotator's question id `<message id>/<key>` (UNMATCHED_CARD).
    """

    # The helpers of S4's AnswerTest, borrowed so its tests do not run again under this class.
    append = AnswerTest.append
    ask = AnswerTest.ask
    answers = AnswerTest.answers
    assert_inbox_source = AnswerTest.assert_inbox_source

    def append_unmatched(self):
        self.append(os.path.join(ROOT, "maintainer", "fixtures", "context", "inbox"), "unmatched")
        with open(os.path.join(self.data, "inbox", "seq.json"), "w", encoding="utf-8") as f:
            f.write('{"seq":%d}\n' % UNMATCHED_SEQ)

    def faults(self):
        return [r for r in self.records() if r["type"] == "status" and r["body"].get("state") == "fault"]

    def cursor_seq(self):
        with open(os.path.join(self.run_dir, "inbox-cursor.json"), encoding="utf-8") as f:
            cursor = json.load(f)
        return cursor["seq"]

    def assert_fault_of_the_card(self, fault):
        # The spec: a `status` with state `fault` and part `inbox` that names the card. A card is no
        # record of the log, so it is named in the body by its id `<message id>/<key>`, as the
        # `ref` of a `status` `sent` names a card.
        self.assertEqual(fault["body"]["part"], "inbox")
        named = [v for k, v in fault["body"].items() if k not in ("state", "part") and isinstance(v, str)]
        self.assertTrue([v for v in named if UNMATCHED_CARD in v], fault)

    def assert_lists_the_card(self, stderr):
        # Standard error lists the card: by its id or by its first line.
        self.assertTrue(UNMATCHED_CARD in stderr or UNMATCHED_LINE in stderr, stderr)

    def fault_after_reaction_and_answer(self):
        """The run links LINKED and asks TALLY; the Inbox then holds the settled reaction (seq 13),
        TALLY's card and its sent answer (seq 15 to 19) and the unmatched card (seq 20 to 23). One
        read. Returns the read and TALLY's question id."""
        self.link(LINKED)
        question = self.ask(TALLY)
        self.append(CARD, "same-line")
        self.append(ANSWER, "sent-pick")
        self.append_unmatched()
        return self.read(), question

    def test_unmatched_answered_card_writes_a_fault_and_exits_1(self):
        # Scenario "An unmatched answered card writes a fault and exits 1": the run holds the open
        # question TALLY, whose first line is not the card's.
        self.link(LINKED)
        self.ask(TALLY)
        self.append_unmatched()
        done = self.read()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        faults = self.faults()
        self.assertEqual(len(faults), 1, faults)
        self.assert_fault_of_the_card(faults[0])
        self.assert_lists_the_card(done.stderr)

    def test_records_before_the_unmatched_card_stay(self):
        # Scenario "Records before the unmatched card stay": the reaction of seq 13 and TALLY's answer
        # of seq 19 come before the card; after the exit both are in the log, ahead of the fault.
        done, question = self.fault_after_reaction_and_answer()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        records = self.records()
        interactions = self.interactions()
        self.assertEqual([r["source"] for r in interactions], ["inbox:%s#%d" % (LINKED, SETTLED_SEQ)])
        answers = self.answers()
        self.assertEqual(len(answers), 1, answers)
        self.assertEqual(answers[0]["about"], [question])
        self.assert_inbox_source(answers[0], SAME_KEY, SENT_SEQ)
        faults = self.faults()
        self.assertEqual(len(faults), 1, faults)
        ids = [r["id"] for r in records]
        self.assertLess(ids.index(interactions[0]["id"]), ids.index(faults[0]["id"]))
        self.assertLess(ids.index(answers[0]["id"]), ids.index(faults[0]["id"]))

    def test_fault_is_recorded_once(self):
        # Scenario "A fault is recorded once": a second read with no new line writes no second fault,
        # exits 0, and inbox-cursor.json holds a seq at or past the card's line (seq 23).
        self.link(LINKED)
        self.ask(TALLY)
        self.append_unmatched()
        first = self.read()
        self.assertEqual(first.returncode, 1, first.stdout + first.stderr)
        again = self.read()
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertEqual(len(self.faults()), 1, self.faults())
        self.assertNotRegex(again.stdout, r"(?m) status fault$")
        self.assertGreaterEqual(self.cursor_seq(), UNMATCHED_SEQ)

    def test_done_when_an_unmatched_card_gives_exit_1_one_fault_the_card_on_stderr_and_a_quiet_second_read(self):
        # Done when: exit 1, one `status` fault with part `inbox`, the card on standard error and the
        # earlier records in the log; a second read gives exit 0 and no second fault.
        done, question = self.fault_after_reaction_and_answer()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        faults = self.faults()
        self.assertEqual(len(faults), 1, faults)
        self.assert_fault_of_the_card(faults[0])
        self.assert_lists_the_card(done.stderr)
        self.assertEqual(len(self.interactions()), 1)
        self.assertEqual([r["about"] for r in self.answers()], [[question]])
        again = self.read()
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertEqual(len(self.faults()), 1, self.faults())


LATE = os.path.join(ROOT, "maintainer", "fixtures", "context", "inbox", "late")
LATE_MESSAGE = "msg_01HXTESTLATE0000000000000"
LATE_CARD = "%s/%s" % (LATE_MESSAGE, SAME_KEY)
CHAT_PICK = "In the core"
CHAT_WHY = "The core already holds the log."
SAME_NOTE = "Same as I said in the chat."
OTHER_PICK = "In the reader"
OTHER_NOTE = "The reader owns it now."
DROP_ASK = "Which hook runs the reader?"
DROP_MESSAGE = "msg_01HXTESTLATEDROP000000000"
DROP_CARD = "%s/%s" % (DROP_MESSAGE, "which-hook-runs-the-reader")
DROP_PICK = "The stop hook"
LATE_SEQ = 18


class LateAnswerTest(InboxReadBase):
    """Slice S11 of context-inbox: a card answered after its question was settled.

    Each folder under maintainer/fixtures/context/inbox/late is whole by itself and adds, in thread
    LINKED, an agent message with one card (seq 15), the card unanswered (seq 16), the owner's reply
    (seq 17) and the card's answer sent (seq 18, the last line):
    `same-pick`: the card TALLY (LATE_CARD, choices `In the core` and `In the reader`) sent with
    CHAT_PICK and the note SAME_NOTE;
    `other-pick`: the same card sent with OTHER_PICK and the note OTHER_NOTE;
    `dropped`: the card DROP_ASK (DROP_CARD, choices `The stop hook` and `The start hook`) sent with
    DROP_PICK and no note.
    Before the read the run settles the question in the chat (`context-record answer` by owner with
    CHAT_PICK) or drops it (a `status` `dropped`, as `context-record add status` writes it), so the
    card's answer comes after its question was settled. The card is named by Plannotator's question
    id `<message id>/<key>`, as the `ref` of a `status` `sent` and the fault of S5 name a card.
    """

    append = AnswerTest.append
    ask = AnswerTest.ask
    answers = AnswerTest.answers
    faults = UnmatchedCardTest.faults
    cursor_seq = UnmatchedCardTest.cursor_seq

    def record(self, *args):
        done = subprocess.run([sys.executable, RECORD, *args, "--run", self.run_dir], capture_output=True,
                              text=True, env=self.env(), cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def settled_in_chat(self):
        """The run asks TALLY and the owner answers it in the chat with CHAT_PICK. Returns the
        question id and the chat answer's id."""
        self.link(LINKED)
        question = self.ask(TALLY)
        answer = self.record("answer", question, "--by", "owner", "--choice", CHAT_PICK, "--why", CHAT_WHY,
                             "--quote", CHAT_WHY)
        return question, answer

    def dropped(self):
        """The run asks DROP_ASK and drops it. Returns the question id."""
        self.link(LINKED)
        question = self.ask(DROP_ASK, choices=("The stop hook", "The start hook"))
        self.record("add", "status", "--state", "dropped", "--about", question)
        return question

    def late_answers(self):
        return [r for r in self.interactions() if r["body"].get("kind") == "late-answer"]

    def named_in(self, record):
        """Every string a record holds in its `about` and its body, where it can name another record,
        a card or a pick."""
        return [v for v in scalars({"about": record.get("about"), "body": record.get("body")})
                if isinstance(v, str)]

    def assert_late_answer(self, record, question, card, pick):
        # The spec: an `interaction` of kind `late-answer` that names the question, with the card in
        # `of` and the pick in `pick`; by the owner, whose act in the Inbox it is.
        self.assertEqual(record["body"]["kind"], "late-answer")
        self.assertEqual(record["about"], [question])
        self.assertEqual(record["body"]["of"], card)
        self.assertEqual(record["body"]["pick"], pick)
        self.assertEqual(record["by"], "owner")
        self.assertTrue(record["source"].startswith("inbox:"), record["source"])
        self.assertIn(card, record["source"])

    def test_late_answer_with_the_same_pick(self):
        # Scenario "A late answer with the same pick": one `interaction` of kind `late-answer` names
        # the question, with the card in `of`, the pick in `pick` and the note in `text`; no `answer`
        # and no fault are written by the read, and the exit code is 0. The output has its line
        # `<id> interaction late-answer` (interface sheet: one line per record written).
        question, chat = self.settled_in_chat()
        self.append(LATE, "same-pick")
        done = self.read()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        late = self.late_answers()
        self.assertEqual(len(late), 1, late)
        self.assert_late_answer(late[0], question, LATE_CARD, CHAT_PICK)
        self.assertEqual(late[0]["body"]["text"], SAME_NOTE)
        self.assertEqual([r["id"] for r in self.answers()], [chat])
        self.assertEqual(self.faults(), [])
        self.assertIn("%s interaction late-answer" % late[0]["id"], done.stdout.splitlines())

    def test_late_answer_with_another_pick(self):
        # Scenario "A late answer with another pick": one `interaction` `late-answer` and one `status`
        # fault with part `inbox` that names the chat answer and the late answer; standard error names
        # both picks; exit 1. The spec does not say how a status names them: the chat answer by its id
        # or its pick, the late answer by its id, its pick or its card (the interface sheet: the fault
        # names the card and the settled answer).
        question, chat = self.settled_in_chat()
        self.append(LATE, "other-pick")
        done = self.read()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        late = self.late_answers()
        self.assertEqual(len(late), 1, late)
        self.assert_late_answer(late[0], question, LATE_CARD, OTHER_PICK)
        self.assertEqual(late[0]["body"]["text"], OTHER_NOTE)
        faults = self.faults()
        self.assertEqual(len(faults), 1, faults)
        self.assertEqual(faults[0]["body"]["part"], "inbox")
        named = self.named_in(faults[0])
        self.assertTrue([v for v in named if chat in v or CHAT_PICK in v], faults[0])
        self.assertTrue([v for v in named if late[0]["id"] in v or OTHER_PICK in v or LATE_CARD in v], faults[0])
        self.assertIn(CHAT_PICK, done.stderr)
        self.assertIn(OTHER_PICK, done.stderr)
        self.assertEqual([r["id"] for r in self.answers()], [chat])

    def test_late_answer_with_another_pick_is_faulted_once_and_the_cursor_moves_past_its_line(self):
        # Scenario "A late answer with another pick", with its requirement: the cursor moves past the
        # line of the card, so a second read with no new line exits 0 and writes no second
        # `late-answer` and no second fault.
        self.settled_in_chat()
        self.append(LATE, "other-pick")
        first = self.read()
        self.assertEqual(first.returncode, 1, first.stdout + first.stderr)
        self.assertEqual(len(self.late_answers()), 1, self.late_answers())
        self.assertGreaterEqual(self.cursor_seq(), LATE_SEQ)
        again = self.read()
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertEqual(len(self.late_answers()), 1, self.late_answers())
        self.assertEqual(len(self.faults()), 1, self.faults())

    def test_late_answer_on_a_dropped_question(self):
        # Scenario "A late answer on a dropped question": one `interaction` `late-answer` and one
        # `status` fault are written, and the exit code is 1. The question holds no answer, so the
        # fault names the late answer only, and standard error lists it (requirement "A late answer
        # that differs is a fault").
        question = self.dropped()
        self.append(LATE, "dropped")
        done = self.read()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        late = self.late_answers()
        self.assertEqual(len(late), 1, late)
        self.assert_late_answer(late[0], question, DROP_CARD, DROP_PICK)
        faults = self.faults()
        self.assertEqual(len(faults), 1, faults)
        self.assertEqual(faults[0]["body"]["part"], "inbox")
        named = self.named_in(faults[0])
        self.assertTrue([v for v in named if late[0]["id"] in v or DROP_PICK in v or DROP_CARD in v], faults[0])
        self.assertTrue(DROP_PICK in done.stderr or DROP_CARD in done.stderr, done.stderr)
        self.assertEqual(self.answers(), [])

    def test_done_when_a_card_answered_after_the_chat_gives_one_late_answer_and_another_pick_a_fault(self):
        # Done when: a fixture card answered after its question was settled in the chat gives one
        # `interaction` of kind `late-answer`, and with another pick also one `status` fault naming
        # both answers and exit 1.
        question, chat = self.settled_in_chat()
        self.append(LATE, "same-pick")
        same = self.read()
        self.assertEqual(same.returncode, 0, same.stdout + same.stderr)
        self.assertEqual([r["about"] for r in self.late_answers()], [[question]])
        self.assertEqual(self.faults(), [])
        self.setUp()  # a fresh scratch run and data folder for the other pick
        question, chat = self.settled_in_chat()
        self.append(LATE, "other-pick")
        other = self.read()
        self.assertEqual(other.returncode, 1, other.stdout + other.stderr)
        late = self.late_answers()
        self.assertEqual([r["about"] for r in late], [[question]])
        faults = self.faults()
        self.assertEqual(len(faults), 1, faults)
        named = self.named_in(faults[0])
        self.assertTrue([v for v in named if chat in v or CHAT_PICK in v], faults[0])
        self.assertTrue([v for v in named if late[0]["id"] in v or OTHER_PICK in v or LATE_CARD in v], faults[0])


INTERACTION =os.path.join(ROOT, "maintainer", "fixtures", "context", "inbox", "interaction")
PLAN_MESSAGE = "msg_01HXTESTPLANMSG0000000000"
COMMENT_ID = "ann_01HXTESTCOMMENT00000000000"
COMMENT_TEXT = "Count them twice, to be safe."
COMMENT_WORDS = "count each wombat once"
COMMENT_SENT_SEQ = 18
ATTACH_ID = "ann_01HXTESTATTACH000000000000"
ATTACHMENT = "att_01HXTESTPLANFILE000000000"
ATTACHMENT_PATH = "/srv/wombat-notes/plan.md"
GUIDE_ID = "ann_01HXTESTGUIDE0000000000000"
GUIDE_FILE = "skills/wombat/tally.py"
REMOVED_ID = "ann_01HXTESTREMOVED00000000000"
UNSENT_ID = "ann_01HXTESTUNSENT000000000000"
REVIEW_REPLY = "msg_01HXTESTREPLYREVIEW0000000"
VERDICT_REPLY = "msg_01HXTESTREPLYATTVERDICT000"
UNDONE_NOT_SENT = "msg_01HXTESTUNDONEA00000000000"
UNDONE_UNSETTLED = "msg_01HXTESTUNDONEB00000000000"


class CommentAnnotationVerdictTest(InboxReadBase):
    """Slice S6 of context-inbox: comments, annotations and verdicts become interaction records.

    Each folder under maintainer/fixtures/context/inbox/interaction holds lines that a test appends to
    the files of the same name in the project of the checkout, all in thread LINKED. `plan` (seq 15)
    is an agent message PLAN_MESSAGE that the comments and verdicts are on; every test appends it.
    Annotation records follow Plannotator 0.29.29 (`InboxAnnotationRecord`): the target is chosen by
    which optional field is set.
    `comment`: a comment on message text (`message {at}`, `attachment_id` empty, `path` the message id),
      first a draft with no `sent_reply_id` (seq 16), then the owner's reply (seq 17), then the same
      comment sent (seq 18); the comment is `annotation.text`, the selected words `annotation.originalText`.
    `attachment`: a sent comment on the file ATTACHMENT_PATH of the attachment ATTACHMENT (seq 19).
    `guide`: a sent comment on GUIDE_FILE lines 12 to 18 of a guided review (`guide {...}`, seq 20).
    `removed`: a comment on message text with `removed_at` set (seq 21); `unsent`: one with no
      `sent_reply_id` and no `removed_at` (seq 22).
    `review-verdict`: a reply of the owner with `review_verdict` `changes_requested` of PLAN_MESSAGE (seq 23).
    `attachment-verdict`: a reply of the owner with `attachment_verdict` `approved` of ATTACHMENT (seq 24).
    `undone`: two agent messages whose reaction was not delivered: `ack.not_sent` set (seq 25), and
      no `ack.settled_seq` (seq 26).
    The base fixture's settled reaction (seq 13) gives its own interaction in every test. A test that
    appends sets `seq.json` to its newest seq, as a real Inbox holds a value at or above its newest line.
    """

    def append(self, *cases):
        project = os.path.join(self.data, "inbox", "projects", MAIN_KEY)
        newest = SEQ_FILE_VALUE
        for case in ("plan",) + cases:
            folder = os.path.join(INTERACTION, case)
            for name in sorted(os.listdir(folder)):
                with open(os.path.join(folder, name), "rb") as f:
                    lines = f.read()
                newest = max([newest] + [json.loads(x)["seq"] for x in lines.split(b"\n") if x])
                with open(os.path.join(project, name), "ab") as f:
                    f.write(lines)
        with open(os.path.join(self.data, "inbox", "seq.json"), "w", encoding="utf-8") as f:
            f.write('{"seq":%d}\n' % newest)

    def of_kind(self, kind):
        return [r for r in self.interactions() if r["body"].get("kind") == kind]

    def mentions(self, ident):
        return [r for r in self.records() if ident in json.dumps(r)]

    def assert_one_line_of(self, done, record):
        # Interface sheet: one output line `<id> <type> <kind or state>` per record written.
        self.assertIn("%s interaction %s" % (record["id"], record["body"]["kind"]), done.stdout.splitlines())

    def assert_lines_in(self, of, first, last):
        for number in (first, last):
            self.assertRegex(of, r"(?<!\d)%d(?!\d)" % number)

    def test_sent_comment_on_message_text_becomes_a_comment(self):
        # Scenario "A sent comment on message text becomes a comment": an interaction of kind
        # `comment` by owner, with the comment in `text` and the selected words in `words`. It comes
        # from the sent snapshot (seq 18), not from the draft before it (seq 16).
        self.link(LINKED)
        self.append("comment")
        done = self.read_ok()
        comments = self.of_kind("comment")
        self.assertEqual(len(comments), 1, comments)
        comment = comments[0]
        self.assertEqual(comment["by"], "owner")
        self.assertEqual(comment["body"]["text"], COMMENT_TEXT)
        self.assertEqual(comment["body"]["words"], COMMENT_WORDS)
        self.assertIn(PLAN_MESSAGE, comment["body"]["of"])
        # source.ref of an inbox record: the annotation id after the message id, the seq after a `#`.
        self.assertTrue(comment["source"].startswith("inbox:"), comment["source"])
        self.assertIn(COMMENT_ID, comment["source"])
        self.assertTrue(comment["source"].endswith("#%d" % COMMENT_SENT_SEQ), comment["source"])
        self.assert_one_line_of(done, comment)

    def test_sent_comment_on_a_file_of_an_attachment_becomes_an_annotation(self):
        # Scenario "A sent comment on a file of an attachment becomes an annotation": kind
        # `annotation`, with the attachment and the path in `of`.
        self.link(LINKED)
        self.append("attachment")
        done = self.read_ok()
        annotations = self.of_kind("annotation")
        self.assertEqual(len(annotations), 1, annotations)
        record = annotations[0]
        self.assertEqual(record["by"], "owner")
        self.assertIn(ATTACHMENT, record["body"]["of"])
        self.assertIn(ATTACHMENT_PATH, record["body"]["of"])
        self.assertIn(ATTACH_ID, record["source"])
        self.assert_one_line_of(done, record)

    def test_comment_on_a_file_of_a_guided_review_becomes_an_annotation(self):
        # Scenario "A comment on a file of a guided review becomes an annotation": kind `annotation`,
        # with the file and the lines (12 to 18) in `of`.
        self.link(LINKED)
        self.append("guide")
        done = self.read_ok()
        annotations = self.of_kind("annotation")
        self.assertEqual(len(annotations), 1, annotations)
        record = annotations[0]
        self.assertEqual(record["by"], "owner")
        self.assertIn(GUIDE_FILE, record["body"]["of"])
        self.assert_lines_in(record["body"]["of"], 12, 18)
        self.assertIn(GUIDE_ID, record["source"])
        self.assert_one_line_of(done, record)

    def test_review_verdict_on_a_reply_becomes_a_verdict(self):
        # Scenario "A review verdict on a reply becomes a verdict": kind `verdict` by owner with
        # `verdict` `changes_requested`, `of` the message the review is of.
        self.link(LINKED)
        self.append("review-verdict")
        done = self.read_ok()
        verdicts = self.of_kind("verdict")
        self.assertEqual(len(verdicts), 1, verdicts)
        record = verdicts[0]
        self.assertEqual(record["by"], "owner")
        self.assertEqual(record["body"]["verdict"], "changes_requested")
        self.assertIn(PLAN_MESSAGE, record["body"]["of"])
        self.assertIn(REVIEW_REPLY, record["source"])
        self.assert_one_line_of(done, record)

    def test_verdict_on_an_attachment_becomes_a_verdict(self):
        # Scenario "A verdict on an attachment becomes a verdict": kind `verdict` with `verdict`
        # `approved` and the attachment in `of`.
        self.link(LINKED)
        self.append("attachment-verdict")
        done = self.read_ok()
        verdicts = self.of_kind("verdict")
        self.assertEqual(len(verdicts), 1, verdicts)
        record = verdicts[0]
        self.assertEqual(record["by"], "owner")
        self.assertEqual(record["body"]["verdict"], "approved")
        self.assertIn(ATTACHMENT, record["body"]["of"])
        self.assertIn(VERDICT_REPLY, record["source"])
        self.assert_one_line_of(done, record)

    def test_removed_comment_is_not_recorded(self):
        # Scenario "A removed or unsent comment is not recorded", `removed_at` set: beside the sent
        # comment, which gives its record, the removed one gives none.
        self.link(LINKED)
        self.append("comment", "removed")
        self.read_ok()
        comments = self.of_kind("comment")
        self.assertEqual(len(comments), 1, comments)
        self.assertIn(COMMENT_ID, comments[0]["source"])
        self.assertEqual(self.mentions(REMOVED_ID), [])

    def test_unsent_comment_is_not_recorded(self):
        # Scenario "A removed or unsent comment is not recorded", no `sent_reply_id`: beside the
        # sent comment, which gives its record, the unsent one gives none.
        self.link(LINKED)
        self.append("comment", "unsent")
        self.read_ok()
        comments = self.of_kind("comment")
        self.assertEqual(len(comments), 1, comments)
        self.assertIn(COMMENT_ID, comments[0]["source"])
        self.assertEqual(self.mentions(UNSENT_ID), [])

    def test_reaction_that_was_undone_is_not_recorded(self):
        # Scenario "A reaction that was undone is not recorded": an ack with `not_sent` set, and an
        # ack with no `settled_seq`. Guard: S1's reader already passes both by; only the base
        # fixture's settled reaction (seq 13) is recorded.
        self.link(LINKED)
        self.append("undone")
        self.read_ok()
        self.assertEqual([r["source"] for r in self.interactions()], ["inbox:%s#%d" % (LINKED, SETTLED_SEQ)])
        self.assertEqual(self.mentions(UNDONE_NOT_SENT), [])
        self.assertEqual(self.mentions(UNDONE_UNSETTLED), [])

    def test_done_when_each_target_and_verdict_gives_one_interaction_and_removed_unsent_undone_give_none(self):
        # Done when: the three annotation targets, a review verdict and an attachment verdict give
        # one interaction each, and a removed comment, an unsent comment and an undone reaction give
        # none. With the base reaction, the log holds six interactions.
        self.link(LINKED)
        self.append("comment", "attachment", "guide", "removed", "unsent", "review-verdict",
                    "attachment-verdict", "undone")
        self.read_ok()
        interactions = self.interactions()
        kinds = sorted(r["body"]["kind"] for r in interactions)
        self.assertEqual(kinds, ["annotation", "annotation", "comment", "reaction", "verdict", "verdict"])
        for ident in (COMMENT_ID, ATTACH_ID, GUIDE_ID, REVIEW_REPLY, VERDICT_REPLY):
            with self.subTest(source=ident):
                self.assertEqual(len([r for r in interactions if ident in r["source"]]), 1)
        for ident in (REMOVED_ID, UNSENT_ID, UNDONE_NOT_SENT, UNDONE_UNSETTLED):
            with self.subTest(none_for=ident):
                self.assertEqual(self.mentions(ident), [])


class InteractionTypeTest(unittest.TestCase):
    """The type file `interaction`, through `context-record add` on a scratch run folder."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        self.run_dir = os.path.join(self.tmp, "my-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")

    def add(self, *args):
        env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW")}
        env["HOME"] = self.tmp
        return subprocess.run([sys.executable, RECORD, "add", "interaction", *args, "--run", self.run_dir],
                              capture_output=True, text=True, env=env, cwd=self.tmp)

    def test_interaction_with_a_kind_and_an_of_is_accepted(self):
        # Scenario "An interaction with a kind and an of is accepted".
        done = self.add("--kind", "comment", "--of", LINKED)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertRegex(done.stdout, r"^%s\n$" % ID)
        with open(self.log, encoding="utf-8") as f:
            record = json.loads(f.read().splitlines()[-1])
        self.assertEqual(record["type"], "interaction")
        self.assertEqual(record["body"], {"kind": "comment", "of": LINKED})

    def test_interaction_without_an_of_is_refused(self):
        # Scenario "An interaction without an of is refused".
        done = self.add("--kind", "comment")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertRegex(done.stderr, r"(^|\W)of(\W|$)")
        self.assertFalse(os.path.exists(self.log))

    def test_interaction_of_an_unknown_kind_is_refused(self):
        # Scenario "An interaction of an unknown kind is refused".
        done = self.add("--kind", "shrug", "--of", LINKED)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertFalse(os.path.exists(self.log))



ARTIFACT = os.path.join(ROOT, "maintainer", "fixtures", "context", "inbox", "artifact")
AGENT_MESSAGE = "msg_01HXTESTATTACHAGENT00000000"
AGENT_BODY = "A made-up plan for the herd count, in the file below."
AGENT_REL_PATH = "wombat-notes/tally-plan.md"
AGENT_NAME = "tally-plan.md"
AGENT_SIZE = 812
AGENT_MEDIA_TYPE = "text/markdown"
AGENT_SHA256 = "1a2b3c4d5e6f1a2b3c4d5e6f1a2b3c4d5e6f1a2b3c4d5e6f1a2b3c4d5e6f1a2b"
OWNER_REPLY = "msg_01HXTESTATTACHOWNER00000000"
OWNER_BODY = "A rough sketch of the burrow, made up for the test."
OWNER_PATH = "/srv/wombat-notes/burrow-sketch.png"
FILE_CONTENT = "WOMBAT FILE CONTENT 7f3a: count each wombat once."


class AttachmentArtifactTest(InboxReadBase):
    """Slice S7 of context-inbox: an attachment becomes an artifact record.

    Each folder under maintainer/fixtures/context/inbox/artifact holds message lines that a test
    appends to `messages.jsonl` of the project of the checkout, all in thread LINKED. Attachments
    follow Plannotator 0.29.29 (the evidence 04-plannotator-log): a list `attachments` on the
    message record, each with `path`, `named_path`, `name`, `kind`, `media_type`, `size`, `sent_at`,
    `sent_mtime` and `sent_sha256`.
    `agent`: a message by an agent (seq 15) with one attachment whose path lies under the home folder
      (`__HOME__/wombat-notes/tally-plan.md`; `__HOME__` is the scratch HOME, put in at copy time).
    `agent-again`: a later snapshot of the same message (seq 16), read by the owner, same attachment.
    `owner`: a reply of the owner (seq 17) with one attachment at OWNER_PATH, outside the home folder.
    The base fixture's settled reaction (seq 13) gives its own interaction in every test. A test that
    appends sets `seq.json` to its newest seq.
    """

    def append(self, *cases):
        project = os.path.join(self.data, "inbox", "projects", MAIN_KEY)
        newest = SEQ_FILE_VALUE
        home = json.dumps(self.home)[1:-1].encode("utf-8")
        for case in cases:
            with open(os.path.join(ARTIFACT, case, "messages.jsonl"), "rb") as f:
                lines = f.read().replace(b"__HOME__", home)
            newest = max([newest] + [json.loads(x)["seq"] for x in lines.split(b"\n") if x])
            with open(os.path.join(project, "messages.jsonl"), "ab") as f:
                f.write(lines)
        with open(os.path.join(self.data, "inbox", "seq.json"), "w", encoding="utf-8") as f:
            f.write('{"seq":%d}\n' % newest)

    def artifacts(self):
        return [r for r in self.records() if r["type"] == "artifact"]

    def one_artifact(self):
        found = self.artifacts()
        self.assertEqual(len(found), 1, found)
        return found[0]

    def assert_one_line_of(self, done, record):
        # Interface sheet: one output line `<id> <type> <kind or state>` per record written.
        self.assertIn("%s artifact attachment" % record["id"], done.stdout.splitlines())

    def test_attachment_of_an_agent_is_recorded(self):
        # Scenario "An attachment of an agent is recorded": one artifact of kind `attachment`, author
        # `agent`, the path in `location` and `normalized` with the home folder as `<home>/`, and
        # `name`, `size`, `media_type` and `sha256` (Plannotator's `sent_sha256`) from the attachment.
        self.link(LINKED)
        self.append("agent")
        done = self.read_ok()
        record = self.one_artifact()
        body = record["body"]
        self.assertEqual(body["kind"], "attachment")
        self.assertEqual(body["author"], "agent")
        self.assertEqual(body["location"], "<home>/" + AGENT_REL_PATH)
        self.assertEqual(body["normalized"], "<home>/" + AGENT_REL_PATH)
        self.assertEqual(body["name"], AGENT_NAME)
        self.assertEqual(body["size"], AGENT_SIZE)
        self.assertEqual(body["media_type"], AGENT_MEDIA_TYPE)
        self.assertEqual(body["sha256"], AGENT_SHA256)
        self.assert_one_line_of(done, record)

    def test_attachment_seen_in_a_later_snapshot_of_its_message_is_recorded_once(self):
        # Scenario "An attachment of an agent is recorded" ("one artifact"), with the rule of the spec
        # that a change of one Plannotator record becomes one record: a later snapshot of the same
        # message, with the same attachment, writes no second artifact.
        self.link(LINKED)
        self.append("agent", "agent-again")
        self.read_ok()
        self.assertEqual(self.one_artifact()["body"]["author"], "agent")

    def test_attachment_of_the_owner_is_recorded(self):
        # Scenario "An attachment of the owner is recorded": one artifact of kind `attachment` with
        # author `owner`. Its path lies outside the home folder, so it stands as written.
        self.link(LINKED)
        self.append("owner")
        done = self.read_ok()
        record = self.one_artifact()
        self.assertEqual(record["body"]["kind"], "attachment")
        self.assertEqual(record["body"]["author"], "owner")
        self.assertEqual(record["body"]["location"], OWNER_PATH)
        self.assertEqual(record["body"]["normalized"], OWNER_PATH)
        self.assert_one_line_of(done, record)

    def test_artifact_record_holds_no_content_and_no_home_path(self):
        # Scenario "An artifact record holds no content and no home path": the attached file exists
        # under the scratch home with a known content; the record names it as `<home>/...`, and no
        # field holds the home folder, the file content or the text of either message.
        target = os.path.join(self.home, AGENT_REL_PATH)
        os.makedirs(os.path.dirname(target))
        with open(target, "w", encoding="utf-8") as f:
            f.write(FILE_CONTENT + "\n")
        self.link(LINKED)
        self.append("agent", "owner")
        self.read_ok()
        found = self.artifacts()
        self.assertEqual(sorted(r["body"]["author"] for r in found), ["agent", "owner"])
        agent = [r for r in found if r["body"]["author"] == "agent"][0]
        self.assertEqual(agent["body"]["normalized"], "<home>/" + AGENT_REL_PATH)
        for record in found:
            with self.subTest(author=record["body"]["author"]):
                strings = [v for v in scalars(record) if isinstance(v, str)]
                self.assertNotIn(self.home, json.dumps(record))
                for text in (FILE_CONTENT, AGENT_BODY, OWNER_BODY):
                    self.assertFalse([s for s in strings if text in s], text)

    def test_done_when_one_attachment_gives_one_artifact_with_its_home_path_and_an_unknown_kind_is_refused(self):
        # Done when: a fixture message with one attachment gives one `artifact` of kind `attachment`
        # with the path as `<home>/...`, and `context-record add artifact` refuses an unknown kind.
        self.link(LINKED)
        self.append("agent")
        self.read_ok()
        record = self.one_artifact()
        self.assertEqual(record["body"]["kind"], "attachment")
        self.assertEqual(record["body"]["normalized"], "<home>/" + AGENT_REL_PATH)
        before = self.log_bytes()
        refused = subprocess.run([sys.executable, RECORD, "add", "artifact", "--kind", "poster", "--location", "x",
                                  "--normalized", "x", "--run", self.run_dir],
                                 capture_output=True, text=True, env=self.env(), cwd=self.repo)
        self.assertEqual(refused.returncode, 1, refused.stderr)
        self.assertEqual(self.log_bytes(), before)


# Prints, for the record id in argv[2], each map of the replayed state of the run in argv[1] that
# holds a value for that id, so a test reads the replayed state without naming the map.
REPLAYED = (
    "import json, sys\n"
    "sys.path.insert(0, %r)\n"
    "import context_core\n"
    "state = context_core.replay(context_core.read(sys.argv[1])[0])\n"
    "print(json.dumps({k: v[sys.argv[2]] for k, v in vars(state).items()\n"
    "                  if isinstance(v, dict) and sys.argv[2] in v}))\n"
) % os.path.join(ROOT, "skills", "context")


class ArtifactTypeTest(unittest.TestCase):
    """The type file `artifact`, through `context-record add` on a scratch run folder."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        self.run_dir = os.path.join(self.tmp, "my-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")

    def env(self):
        env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW")}
        env["HOME"] = self.tmp
        return env

    def add(self, *args):
        return subprocess.run([sys.executable, RECORD, "add", "artifact", *args, "--run", self.run_dir],
                              capture_output=True, text=True, env=self.env(), cwd=self.tmp)

    def add_ok(self, *args):
        done = self.add(*args)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertRegex(done.stdout, r"^%s\n$" % ID)
        return done.stdout.strip()

    def replayed(self, ident):
        done = subprocess.run([sys.executable, "-c", REPLAYED, self.run_dir, ident],
                              capture_output=True, text=True, env=self.env(), cwd=self.tmp)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def test_artifact_with_its_required_fields_is_accepted(self):
        # Scenario "An artifact with its required fields is accepted".
        url = "https://example.org/wombat/tally"
        ident = self.add_ok("--kind", "url", "--location", url, "--normalized", url)
        with open(self.log, encoding="utf-8") as f:
            record = json.loads(f.read().splitlines()[-1])
        self.assertEqual(record["id"], ident)
        self.assertEqual(record["type"], "artifact")
        self.assertEqual(record["body"], {"kind": "url", "location": url, "normalized": url})

    def test_artifact_of_an_unknown_kind_is_refused(self):
        # Scenario "An artifact of an unknown kind is refused": exit 1, a value not allowed (an
        # unknown type or field would exit 2), and nothing written.
        done = self.add("--kind", "poster", "--location", "x", "--normalized", "x")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertFalse(os.path.exists(self.log))

    def test_later_artifact_record_stamps_an_earlier_one(self):
        # Scenario "A later artifact record stamps an earlier one": a `pr_or_issue` with the state
        # `pending`, then one of the same place with the state `merged` that names it in `about`;
        # the replayed state of the first record is `merged`.
        place = ("--kind", "pr_or_issue", "--location", "PR #12", "--normalized", "acme/wombat#12")
        first = self.add_ok(*place, "--state", "pending")
        self.assertIn("pending", self.replayed(first).values())
        self.add_ok(*place, "--state", "merged", "--about", first)
        values = list(self.replayed(first).values())
        self.assertIn("merged", values)
        self.assertNotIn("pending", values)



DELETED = os.path.join(ROOT, "maintainer", "fixtures", "context", "inbox", "deleted")
GONE = "msg_01HXTESTGONE0000000000000"
NEW_MESSAGE = "msg_01HXTESTNEWMSG00000000000"
GONE_SETTLED_SEQ = 16
NEW_SETTLED_SEQ = 16
BEFORE_NEWEST_SEQ = 17


class DeletedThreadTest(InboxReadBase):
    """Slice S8 of context-inbox: a deleted thread is not read twice.

    maintainer/fixtures/context/inbox/deleted holds a fixture pair for the project of the checkout.
    `before`: messages.jsonl is the base fixture's file and a thread GONE (seq 15 to 17: an agent
    message, its settled reaction at seq 16, the owner's note); `seq.json` holds 20. `after`: the same
    Inbox rewritten without GONE's lines (the base file, byte for byte), with a lower `seq.json` (14),
    as Plannotator's deletion rewrites its files (temp file and rename). `new`: two lines appended after
    the deletion, a follow-up agent message NEW_MESSAGE in thread LINKED (seq 15) and its settled
    reaction `Nice` at seq 16; their seqs repeat seqs that GONE held, and are at or below the cursor of
    the first read (17). The run links LINKED and GONE, so the first read writes the reactions of
    seq 13 (LINKED) and seq 16 (GONE): the log then names `inbox:<GONE>#16`, and the new reaction is
    `inbox:<NEW_MESSAGE>#16`, the same seq with another id.
    """

    def project_file(self, name):
        return os.path.join(self.data, "inbox", "projects", MAIN_KEY, name)

    def put(self, case, name="messages.jsonl"):
        shutil.copyfile(os.path.join(DELETED, case, name), self.project_file(name))

    def put_seq(self, case):
        shutil.copyfile(os.path.join(DELETED, case, "seq.json"), os.path.join(self.data, "inbox", "seq.json"))

    def append_new(self):
        with open(os.path.join(DELETED, "new", "messages.jsonl"), "rb") as f:
            lines = f.read()
        with open(self.project_file("messages.jsonl"), "ab") as f:
            f.write(lines)

    def first_read(self):
        """The `before` Inbox, both threads linked, one read. Returns the log bytes after it."""
        self.put("before")
        self.put_seq("before")
        self.link(LINKED)
        self.link(GONE)
        done = self.read_ok()
        self.assertEqual(done.stdout.splitlines()[-1], "cursor %d" % BEFORE_NEWEST_SEQ)
        self.assertEqual(sorted(r["source"] for r in self.interactions()),
                         sorted(["inbox:%s#%d" % (LINKED, SETTLED_SEQ), "inbox:%s#%d" % (GONE, GONE_SETTLED_SEQ)]))
        return self.log_bytes()

    def sources(self):
        return [r["source"] for r in self.records() if str(r.get("source", "")).startswith("inbox:")]

    def assert_each_source_once(self):
        sources = self.sources()
        self.assertEqual(sorted(sources), sorted(set(sources)), sources)

    def new_records(self, log_before):
        return [json.loads(x) for x in self.log_bytes()[len(log_before):].decode("utf-8").splitlines()]

    def test_smaller_file_writes_no_record_the_log_already_has(self):
        # Scenario "A smaller file is read from the start" (guard: the reader of S1 already writes
        # nothing for lines at or below its cursor; this test holds the dedupe once the reader reads
        # from the start): GONE is deleted, so messages.jsonl is smaller than in inbox-cursor.json,
        # LINKED's and UNLINKED's lines are unchanged and `seq.json` stays 20. Exit 0, no record.
        log_before = self.first_read()
        size_before = os.path.getsize(self.project_file("messages.jsonl"))
        self.put("after")
        self.assertLess(os.path.getsize(self.project_file("messages.jsonl")), size_before)
        self.read_ok()
        self.assertEqual(self.log_bytes(), log_before)

    def test_smaller_file_is_read_from_the_start(self):
        # Scenario "A smaller file is read from the start": GONE is deleted and NEW_MESSAGE's two
        # lines follow; the file is still smaller than in inbox-cursor.json and `seq.json` stays 20,
        # so only the size tells of the rewrite. The reaction of seq 16 lies at or below the cursor
        # (17): a reader that went on from the cursor misses it. Reading from the start writes it
        # once, and no second record for LINKED's seq 13 or GONE's seq 16.
        log_before = self.first_read()
        size_before = os.path.getsize(self.project_file("messages.jsonl"))
        self.put("after")
        self.append_new()
        self.assertLess(os.path.getsize(self.project_file("messages.jsonl")), size_before)
        self.read_ok()
        added = self.new_records(log_before)
        self.assertEqual([(r["type"], r["source"]) for r in added],
                         [("interaction", "inbox:%s#%d" % (NEW_MESSAGE, NEW_SETTLED_SEQ))])
        self.assertEqual(added[0]["body"]["reaction"], "Nice")
        # NEW_MESSAGE is a reply in LINKED, so `of` names it (scenario "A reaction on a reply names the reply").
        self.assertEqual(added[0]["body"]["of"], NEW_MESSAGE)
        self.assert_each_source_once()

    def test_seq_file_below_the_cursor_is_read_from_the_start(self):
        # Scenario "A seq file below the cursor is read from the start": no line is removed, so no
        # file is smaller; `seq.json` holds 14, below the cursor (17), and NEW_MESSAGE's lines (seq 15,
        # 16) are new since the last read. Its reaction gets its record once, over two reads.
        log_before = self.first_read()
        self.append_new()
        self.put_seq("after")
        self.read_ok()
        added = self.new_records(log_before)
        self.assertEqual([(r["type"], r["source"]) for r in added],
                         [("interaction", "inbox:%s#%d" % (NEW_MESSAGE, NEW_SETTLED_SEQ))])
        log_after = self.log_bytes()
        self.read_ok()
        self.assertEqual(self.log_bytes(), log_after)
        self.assert_each_source_once()

    def test_done_when_a_rewritten_inbox_gives_no_second_record_and_a_new_line_gives_its_record_once(self):
        # Done when: the `before` Inbox read once, then rewritten without GONE's lines (`after`, with
        # the lower `seq.json`), gives no second record for any line that the log already names, and a
        # new line (NEW_MESSAGE's reaction) gives its record once, also over a further read.
        log_before = self.first_read()
        named = set(self.sources())
        self.put("after")
        self.put_seq("after")
        self.append_new()
        self.read_ok()
        added = self.new_records(log_before)
        self.assertFalse([r for r in added if r.get("source") in named], added)
        self.assertEqual([r["source"] for r in added if r["type"] == "interaction"],
                         ["inbox:%s#%d" % (NEW_MESSAGE, NEW_SETTLED_SEQ)])
        log_after = self.log_bytes()
        self.read_ok()
        self.assertEqual(self.log_bytes(), log_after)
        self.assert_each_source_once()


class CutShortReadTest(InboxReadBase):
    """Slice S8 of context-inbox: a read cut short writes no record twice.

    A read that wrote its records and stopped before it wrote the cursor is made by putting back the
    inbox-cursor.json of the read before it. The Inbox is S5's: after a first read of the base fixture
    (cursor 14), the card of TALLY with its sent answer (seq 15 to 19) and the unmatched answered card
    (seq 20 to 23) are appended, so the second read writes a `status` `sent`, an `answer` and a `status`
    fault, each with an `inbox:` source that names its line's id and seq.
    """

    append = AnswerTest.append
    ask = AnswerTest.ask
    append_unmatched = UnmatchedCardTest.append_unmatched

    def cursor_path(self):
        return os.path.join(self.run_dir, "inbox-cursor.json")

    def test_read_cut_short_writes_no_record_twice(self):
        # Scenario "A read cut short writes no record twice": after the cut, the reader runs again;
        # no second record is written for any line, the fault of the unmatched card included.
        self.link(LINKED)
        self.ask(TALLY)
        self.read_ok()
        with open(self.cursor_path(), "rb") as f:
            cursor_before = f.read()
        self.append(CARD, "same-line")
        self.append(ANSWER, "sent-pick")
        self.append_unmatched()
        cut = self.read()
        self.assertEqual(cut.returncode, 1, cut.stdout + cut.stderr)
        log_cut = self.log_bytes()
        kinds = sorted((r["type"], r["body"].get("state", "")) for r in self.records()
                       if str(r.get("source", "")).startswith("inbox:%s/" % CARD_MESSAGE)
                       or str(r.get("source", "")).startswith("inbox:%s/" % UNMATCHED_MESSAGE))
        self.assertEqual(kinds, [("answer", ""), ("status", "fault"), ("status", "sent")])
        with open(self.cursor_path(), "wb") as f:
            f.write(cursor_before)
        self.read()
        again = [json.loads(x) for x in self.log_bytes()[len(log_cut):].decode("utf-8").splitlines()]
        self.assertEqual([(r["type"], r["body"].get("state"), r.get("source")) for r in again], [])
        self.assertEqual(self.log_bytes(), log_cut)


class BudgetTest(InboxReadBase):
    """Slice S8 of context-inbox: a read stops at its budget.

    The Inbox is S6's: the base fixture's settled reaction (seq 13) and, in thread LINKED, a sent
    comment on message text, a comment on a file of an attachment, a comment on a file of a guided
    review, a review verdict and an attachment verdict (seq 15 to 24): six new lines that each give
    one interaction.
    """

    append = CommentAnnotationVerdictTest.append

    def read_with(self, *extra):
        return subprocess.run([sys.executable, INBOX, "read", "--run", self.run_dir, "--data-dir", self.data]
                              + list(extra), capture_output=True, text=True, env=self.env(), cwd=self.repo)

    def test_read_stops_at_its_budget(self):
        # Scenario "A read stops at its budget": with `--budget 0` the read exits 0 and every line of
        # the log parses; a later read with no budget writes the record of each new line once.
        self.link(LINKED)
        self.append("comment", "attachment", "guide", "review-verdict", "attachment-verdict")
        cut = self.read_with("--budget", "0")
        self.assertEqual(cut.returncode, 0, cut.stdout + cut.stderr)
        for number, line in enumerate(self.log_bytes().decode("utf-8").splitlines(), 1):
            with self.subTest(line=number):
                json.loads(line)
        self.read_ok()
        interactions = self.interactions()
        self.assertEqual(sorted(r["body"]["kind"] for r in interactions),
                         ["annotation", "annotation", "comment", "reaction", "verdict", "verdict"])
        for ident in (LINKED, COMMENT_ID, ATTACH_ID, GUIDE_ID, REVIEW_REPLY, VERDICT_REPLY):
            with self.subTest(source=ident):
                self.assertEqual(len([r for r in interactions if "inbox:%s" % ident in r["source"]]), 1)


RECORD_LINE = r"(?m)^%s " % ID


class NoInboxAndWrongCallTest(InboxReadBase):
    """Slice S9 of context-inbox: no Inbox, no thread and wrong calls.

    "No Plannotator data folder" is the default place with nothing there: no `--data-dir`, no
    PLANNOTATOR_DATA_DIR, and a scratch HOME with no `.plannotator` (interface sheet: `--data-dir`
    defaults to PLANNOTATOR_DATA_DIR, else `<home>/.plannotator`). A `--data-dir` that names a folder
    that does not exist is a wrong call (exit 2), not "no data folder".
    The Inbox with answered cards is S5's: the settled reaction of the base fixture (seq 13), the card
    of TALLY with its sent answer (seq 15 to 19) and the unmatched answered card (seq 20 to 23).
    """

    append = AnswerTest.append
    ask = AnswerTest.ask
    append_unmatched = UnmatchedCardTest.append_unmatched

    def env_without_data(self):
        env = self.env()
        del env["PLANNOTATOR_DATA_DIR"]
        return env

    def read_without_data(self):
        self.assertFalse(os.path.exists(os.path.join(self.home, ".plannotator")))
        return subprocess.run([sys.executable, INBOX, "read", "--run", self.run_dir], capture_output=True,
                              text=True, env=self.env_without_data(), cwd=self.repo)

    def read_at(self, run, data):
        return subprocess.run([sys.executable, INBOX, "read", "--run", run, "--data-dir", data],
                              capture_output=True, text=True, env=self.env(), cwd=self.repo)

    def off_notes(self):
        return [r for r in self.records() if r["type"] == "status" and r["body"].get("part") == "inbox"
                and r["body"].get("state") == "off"]

    def test_read_before_a_thread_is_linked_writes_nothing(self):
        # Scenario "A read before a thread is linked writes nothing": the run has no `event` of kind
        # `thread` and the Inbox holds answered cards (a matched sent answer, an unmatched answered card
        # and a settled reaction). Exit 0, no record and no record line in the output; and, since the
        # requirement says the reader MUST write nothing for a run that has linked no thread, no raw
        # line is copied under `inbox/` and no `inbox-cursor.json` is written (a cursor written now
        # would skip the lines of a thread linked later).
        self.ask(TALLY)
        self.append(CARD, "same-line")
        self.append(ANSWER, "sent-pick")
        self.append_unmatched()
        before = self.log_bytes()
        done = self.read()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), before)
        self.assertNotRegex(done.stdout, RECORD_LINE)
        raw = os.path.join(self.run_dir, "inbox")
        self.assertFalse(os.path.isdir(raw) and os.listdir(raw), raw)
        self.assertFalse(os.path.exists(os.path.join(self.run_dir, "inbox-cursor.json")))

    def test_no_data_folder_writes_one_off_note(self):
        # Scenario "No data folder writes one off note": two reads with no Plannotator data folder;
        # the log holds exactly one `status` with part `inbox` and state `off`, and both exit 0. The
        # run links a thread, as a read before that writes nothing (interface sheet, Order). The
        # first read prints the record's line `<id> status off`; the second prints no record line.
        self.link(LINKED)
        first = self.read_without_data()
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        second = self.read_without_data()
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        off = self.off_notes()
        self.assertEqual(len(off), 1, off)
        self.assertIn("%s status off" % off[0]["id"], first.stdout.splitlines())
        self.assertNotRegex(second.stdout, RECORD_LINE)

    def test_no_data_folder_and_no_linked_thread_writes_nothing(self):
        # Requirement "The reader reads only the linked threads of the project of the run": it MUST
        # write nothing for a run that has linked no thread, so the `off` note waits for a link; and
        # the interface sheet gives exit 0 for no linked thread and for no data folder.
        self.ask(TALLY)
        before = self.log_bytes()
        done = self.read_without_data()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), before)
        self.assertNotRegex(done.stdout, RECORD_LINE)

    def test_data_dir_that_does_not_exist_exits_2(self):
        # Scenario "A data-dir that does not exist exits 2". It is a wrong call, not "no data folder",
        # so it writes no `off` note either.
        self.link(LINKED)
        before = self.log_bytes()
        done = self.read_at(self.run_dir, os.path.join(self.home, "no-such-data-folder"))
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_missing_run_folder_exits_2(self):
        # Scenario "A missing run folder exits 2": with a real data folder, and with none at all.
        missing = os.path.join(os.path.dirname(self.run_dir), "no-such-run")
        with self.subTest(data="fixture data folder"):
            self.assertEqual(self.read_at(missing, self.data).returncode, 2)
        with self.subTest(data="no data folder"):
            done = subprocess.run([sys.executable, INBOX, "read", "--run", missing], capture_output=True,
                                  text=True, env=self.env_without_data(), cwd=self.repo)
            self.assertEqual(done.returncode, 2, done.stdout + done.stderr)


class RealInboxTest(unittest.TestCase):
    """Slice S10 of context-inbox: a real Inbox is read.

    Plannotator itself writes the Inbox, in a scratch data folder: an agent message through
    `plannotator inbox call send_message` (documented in `plannotator inbox --help`, Scripting the
    Inbox), and the person's reaction "Looks good" through the Inbox window's own route, a POST of
    `{"ack": true}` to `/api/inbox/messages/<message id>/ack` (the call the window makes; agents have
    no tool that reacts). Plannotator settles a reaction about ten seconds after it is made, so the
    test reads again until the reaction's `interaction` is written or a deadline passes; every read
    must exit 0.

    Plannotator runs in its own test mode (PLANNOTATOR_TEST_SANDBOX, with HOME a scratch folder),
    turned on for the scratch data folder only (PLANNOTATOR_TEST_INBOX_ON), with no agent connected
    (PLANNOTATOR_INBOX_CONNECT=0). The environment is built from nothing but PATH and TMPDIR, so no
    session id and no PLANNOTATOR_DATA_DIR of the shell reach it: the owner's Inbox is never read or
    written. The scratch Inbox is stopped by `plannotator inbox stop` with the same environment.
    The test is skipped where Plannotator is not installed.
    """

    SESSION = "s10-real-inbox-test"
    SETTLE_DEADLINE = 60

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = os.path.realpath(tmp.name)
        self.home = os.path.join(base, "home")
        self.repo = os.path.join(base, "repo")
        self.data = os.path.join(base, "pdata")
        for folder in (self.home, self.repo, self.data):
            os.makedirs(folder)
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        self.run_dir = os.path.join(self.home, ".i2c", "runs", self.repo.replace("/", "-"), "s10-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")
        self.addCleanup(self.stop_inbox)

    def env(self):
        return {
            "PATH": os.environ.get("PATH", ""),
            "TMPDIR": tempfile.gettempdir(),
            "HOME": self.home,
            "PLANNOTATOR_DATA_DIR": self.data,
            "PLANNOTATOR_TEST_SANDBOX": "1",
            "PLANNOTATOR_TEST_INBOX_ON": "1",
            "PLANNOTATOR_INBOX_CONNECT": "0",
        }

    def plannotator(self, *args):
        return subprocess.run(["plannotator", *args], capture_output=True, text=True, env=self.env(),
                              cwd=self.repo, timeout=120)

    def stop_inbox(self):
        if os.path.exists(os.path.join(self.data, "inbox", "inbox.json")):
            self.plannotator("inbox", "stop")

    def send_message(self):
        done = self.plannotator("inbox", "call", "--session", self.SESSION, "send_message",
                                json.dumps({"body": "A made-up message of the real-Inbox test.",
                                            "project_path": self.repo}))
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def react(self, message_id):
        status = self.plannotator("inbox", "status", "--json")
        self.assertEqual(status.returncode, 0, status.stdout + status.stderr)
        url = json.loads(status.stdout)["url"].rstrip("/")
        request = urllib.request.Request(
            "%s/api/inbox/messages/%s/ack" % (url, urllib.parse.quote(message_id)),
            data=json.dumps({"ack": True}).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(request, timeout=30) as response:
            self.assertEqual(response.status, 200)

    def link(self, thread):
        done = subprocess.run([sys.executable, RECORD, "add", "event", "--kind", "thread", "--thread", thread,
                               "--run", self.run_dir], capture_output=True, text=True, env=self.env(),
                              cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)

    def read(self):
        return subprocess.run([sys.executable, INBOX, "read", "--run", self.run_dir, "--data-dir", self.data],
                              capture_output=True, text=True, env=self.env(), cwd=self.repo, timeout=120)

    def interactions(self):
        with open(self.log, encoding="utf-8") as f:
            records = [json.loads(line) for line in f.read().splitlines()]
        return [r for r in records if r["type"] == "interaction"]

    @unittest.skipUnless(shutil.which("plannotator"), "Plannotator is not installed")
    def test_real_inbox_in_a_scratch_data_folder_is_read(self):
        # Scenario "A real Inbox in a scratch data folder is read", and the Done when line of S10:
        # a message and a reaction written by Plannotator give exit 0 and one `interaction`.
        sent = self.send_message()
        message_id, thread = sent["message_id"], sent["thread_id"]
        self.link(thread)
        self.react(message_id)
        outputs = []
        deadline = time.monotonic() + self.SETTLE_DEADLINE
        while True:
            done = self.read()
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            outputs.append(done.stdout)
            if self.interactions() or time.monotonic() > deadline:
                break
            time.sleep(1)
        written = self.interactions()
        self.assertEqual(len(written), 1, "reads: %r" % outputs)
        record = written[0]
        self.assertEqual(record["body"]["kind"], "reaction")
        self.assertEqual(record["body"]["of"], message_id)
        self.assertEqual(record["by"], "owner")
        self.assertIn("%s interaction reaction" % record["id"], outputs[-1].splitlines())
        again = self.read()
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertEqual(len(self.interactions()), 1)


# Fix round after verify pass 1 of context-inbox. Each class names its finding, its slice and the
# scenario of the spec that its tests take their expected values from.

FIXTURES = os.path.join(ROOT, "maintainer", "fixtures", "context", "inbox")
REACTION = os.path.join(FIXTURES, "reaction")
REACT_REPLY = "msg_01HXTESTREACTREPLY0000000"
REACT_REPLY_SEQ = 16
TWO_VERDICTS_REPLY = "msg_01HXTESTREPLYTWOVERDICTS00"
MALFORMED = os.path.join(FIXTURES, "malformed")
MALFORMED_A = "msg_01HXTESTMALFORMEDA00000000"
MALFORMED_B = "msg_01HXTESTMALFORMEDB00000000"
NOT_JSON = b"this line is not JSON, made up for the test"


class FixRoundBase(InboxReadBase):
    """Appends a fixture folder to the files of the same name in the project of the checkout, and
    raises `seq.json` to the newest whole-number seq it adds, as a real Inbox holds a value at or
    above its newest line."""

    def project_file(self, name):
        return os.path.join(self.data, "inbox", "projects", MAIN_KEY, name)

    def raise_seq_file(self, seq):
        path = os.path.join(self.data, "inbox", "seq.json")
        with open(path, encoding="utf-8") as f:
            now = json.load(f)["seq"]
        with open(path, "w", encoding="utf-8") as f:
            f.write('{"seq":%d}\n' % max(now, seq))

    def append_folder(self, folder):
        newest = 0
        for name in sorted(os.listdir(folder)):
            with open(os.path.join(folder, name), "rb") as f:
                lines = f.read()
            for raw in lines.split(b"\n"):
                try:
                    seq = json.loads(raw)["seq"]
                except (ValueError, KeyError, TypeError):
                    continue
                if isinstance(seq, int):
                    newest = max(newest, seq)
            with open(self.project_file(name), "ab") as f:
                f.write(lines)
        self.raise_seq_file(newest)

    def faults(self):
        return [r for r in self.records() if r["type"] == "status" and r["body"].get("state") == "fault"]


class RawQuestionLineTest(FixRoundBase):
    """Finding 1, slice S1: a question line belongs to the thread of its message.

    The run asks TALLY; the Inbox gets S3's `card/same-line` (the card's message, seq 15, and its
    unanswered question line, seq 16) and S4's `answer/sent-pick` (the owner's reply, seq 18, and the
    sent question line, seq 19). A question line has no `thread_id`: it belongs to LINKED through its
    `message_id`.
    """

    append = AnswerTest.append
    ask = AnswerTest.ask

    def test_card_and_its_answer_are_copied_raw(self):
        """Fails when a question line, whose record has no `thread_id`, is left out of the raw thread of its message."""
        # Scenario "A card and its answer are copied raw": each question line of the card, byte for
        # byte, in seq order among the message lines of LINKED.
        self.link(LINKED)
        self.ask(TALLY)
        self.append(CARD, "same-line")
        self.append(ANSWER, "sent-pick")
        self.read_ok()
        want = list(fixture_lines(MAIN_MESSAGES, LINKED))
        for folder in (os.path.join(CARD, "same-line"), os.path.join(ANSWER, "sent-pick")):
            for name in ("messages.jsonl", "questions.jsonl"):
                with open(os.path.join(folder, name), "rb") as f:
                    want += [x for x in f.read().split(b"\n") if x]
        want.sort(key=lambda raw: json.loads(raw)["seq"])
        with open(os.path.join(self.run_dir, "inbox", LINKED + ".jsonl"), "rb") as f:
            have = f.read()
        self.assertEqual([json.loads(x)["seq"] for x in have.split(b"\n") if x], [3, 7, 13, 14, 15, 16, 18, 19])
        self.assertEqual(have, b"".join(raw + b"\n" for raw in want))


class ReactionOnReplyTest(FixRoundBase):
    """Finding 2, slice S1: a reaction on a reply names the reply.

    `reaction/reply` adds, in thread LINKED, a reply of an agent REACT_REPLY (seq 15) and the same
    reply with its reaction `Nice` settled (seq 16). The reply is not the first message of the thread,
    so its id is not the thread id.
    """

    def test_reaction_on_a_reply_names_the_reply(self):
        """Fails when the `of` of a reaction on a reply names the thread, not the reply."""
        # Scenario "A reaction on a reply names the reply".
        self.link(LINKED)
        self.append_folder(os.path.join(REACTION, "reply"))
        self.read_ok()
        found = [r for r in self.interactions() if r["source"] == "inbox:%s#%d" % (REACT_REPLY, REACT_REPLY_SEQ)]
        self.assertEqual(len(found), 1, self.interactions())
        self.assertEqual(found[0]["body"]["reaction"], "Nice")
        self.assertEqual(found[0]["body"]["of"], REACT_REPLY)


class InboxAnswerIsNoLateAnswerTest(FixRoundBase):
    """Finding 3, slice S11: a card whose answer the reader wrote from the Inbox is no late answer.

    The first read writes TALLY's `answer` from S4's `answer/sent-pick` (seq 19). S4's
    `answer/sent-again` (seq 20) is a later line of the same card with only `holds_up` changed; by
    then the question is settled, by the Inbox's own answer.
    """

    append = AnswerTest.append
    ask = AnswerTest.ask
    answers = AnswerTest.answers
    late_answers = LateAnswerTest.late_answers

    def test_new_line_of_a_card_answered_in_the_inbox_is_no_late_answer(self):
        """Fails when a later line of a card whose answer the reader wrote from the Inbox writes a `late-answer`."""
        # Scenario "A new line of a card answered in the Inbox is no late answer": no `late-answer`,
        # no second `answer`, no fault, exit 0.
        self.link(LINKED)
        question = self.ask(TALLY)
        self.append(CARD, "same-line")
        self.append(ANSWER, "sent-pick")
        self.read_ok()
        self.assertEqual(len(self.answers(question)), 1)
        self.append(ANSWER, "sent-again")
        done = self.read()
        self.assertEqual(self.late_answers(), [])
        self.assertEqual(len(self.answers(question)), 1, self.answers(question))
        self.assertEqual(self.faults(), [])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


class VerdictOnceTest(FixRoundBase):
    """Finding 4, slice S6: a verdict is written once for each target.

    As in CommentAnnotationVerdictTest, `interaction/plan` (PLAN_MESSAGE, seq 15) comes first.
    `interaction/two-verdicts`: one reply of the owner TWO_VERDICTS_REPLY (seq 25) with a review
    verdict `changes_requested` of PLAN_MESSAGE and an attachment verdict `approved` of ATTACHMENT.
    `interaction/review-verdict-again`: S6's review-verdict reply REVIEW_REPLY again (seq 26), only
    `resolved_at` changed.
    """

    append = CommentAnnotationVerdictTest.append
    of_kind = CommentAnnotationVerdictTest.of_kind

    def test_reply_with_a_review_verdict_and_an_attachment_verdict_gives_two_verdicts(self):
        """Fails when the two verdicts of one reply share one dedupe key, so only the first is written."""
        # Scenario "A reply with a review verdict and an attachment verdict gives two verdicts".
        self.link(LINKED)
        self.append("two-verdicts")
        self.read_ok()
        verdicts = [r for r in self.of_kind("verdict") if TWO_VERDICTS_REPLY in r["source"]]
        self.assertEqual(len(verdicts), 2, verdicts)
        review = [r for r in verdicts if PLAN_MESSAGE in r["body"]["of"]]
        attached = [r for r in verdicts if ATTACHMENT in r["body"]["of"]]
        self.assertEqual([r["body"]["verdict"] for r in review], ["changes_requested"])
        self.assertEqual([r["body"]["verdict"] for r in attached], ["approved"])
        self.assertEqual({r["by"] for r in verdicts}, {"owner"})

    def test_later_line_of_a_reply_writes_no_second_verdict(self):
        """Fails when a later line of a reply that was read writes its verdict again under the new seq."""
        # Scenario "A later line of a reply writes no second verdict", over two reads.
        self.link(LINKED)
        self.append("review-verdict")
        self.read_ok()
        self.assertEqual(len(self.of_kind("verdict")), 1)
        self.append_folder(os.path.join(INTERACTION, "review-verdict-again"))
        self.read_ok()
        self.assertEqual(len(self.of_kind("verdict")), 1, self.of_kind("verdict"))

    def test_later_line_of_a_reply_in_the_same_read_writes_no_second_verdict(self):
        """Fails when two lines of one reply that are both new in one read each write a verdict."""
        # Scenario "A later line of a reply writes no second verdict", within one read.
        self.link(LINKED)
        self.append("review-verdict", "review-verdict-again")
        self.read_ok()
        self.assertEqual(len(self.of_kind("verdict")), 1, self.of_kind("verdict"))


class UnmatchedCardAgainTest(FixRoundBase):
    """Finding 5, slice S5: a new line of an unmatched card gives no second fault.

    After S5's `unmatched` (the card UNMATCHED_CARD sent at seq 23), `unmatched-again` adds the same
    card's sent snapshot again (seq 24), only `holds_up` changed.
    """

    append = AnswerTest.append
    ask = AnswerTest.ask
    append_unmatched = UnmatchedCardTest.append_unmatched

    def test_new_line_of_an_unmatched_card_gives_no_second_fault(self):
        """Fails when the fault of an unmatched card is keyed by its line, so a new line of the same card is faulted again."""
        # Scenario "A new line of an unmatched card gives no second fault": no second fault, exit 0.
        self.link(LINKED)
        self.ask(TALLY)
        self.append_unmatched()
        first = self.read()
        self.assertEqual(first.returncode, 1, first.stdout + first.stderr)
        self.assertEqual(len(self.faults()), 1, self.faults())
        self.append_folder(os.path.join(FIXTURES, "unmatched-again"))
        again = self.read()
        self.assertEqual(len(self.faults()), 1, self.faults())
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)


class NoDataFolderCursorTest(FixRoundBase):
    """Finding 6, slice S9: a read with no data folder prints its cursor line.

    "No data folder" is as in NoInboxAndWrongCallTest: no `--data-dir`, no PLANNOTATOR_DATA_DIR and
    no `.plannotator` in the scratch HOME.
    """

    read_without_data = NoInboxAndWrongCallTest.read_without_data
    env_without_data = NoInboxAndWrongCallTest.env_without_data
    off_notes = NoInboxAndWrongCallTest.off_notes

    def test_read_with_no_data_folder_prints_cursor_0_when_the_run_has_no_cursor_file(self):
        """Fails when a read with no data folder prints no `cursor` line, or a seq other than 0 for a run with no inbox-cursor.json."""
        # Scenario "A read with no data folder prints its cursor line": `<id> status off`, then
        # `cursor 0`; a second read prints only `cursor 0`.
        self.link(LINKED)
        first = self.read_without_data()
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        off = self.off_notes()
        self.assertEqual(len(off), 1, off)
        self.assertEqual(first.stdout.splitlines(), ["%s status off" % off[0]["id"], "cursor 0"])
        second = self.read_without_data()
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertEqual(second.stdout, "cursor 0\n")

    def test_read_with_no_data_folder_prints_the_seq_of_the_cursor_file(self):
        """Fails when a read with no data folder prints no `cursor` line, or not the seq that inbox-cursor.json holds."""
        # Scenario "A read with no data folder prints its cursor line", with an inbox-cursor.json:
        # a read of the fixture Inbox leaves the cursor at NEWEST_SEQ; then the data folder is gone.
        self.link(LINKED)
        self.read_ok()
        first = self.read_without_data()
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        off = self.off_notes()
        self.assertEqual(len(off), 1, off)
        self.assertEqual(first.stdout.splitlines(), ["%s status off" % off[0]["id"], "cursor %d" % NEWEST_SEQ])
        second = self.read_without_data()
        self.assertEqual(second.stdout, "cursor %d\n" % NEWEST_SEQ)


class AttachmentKindTest(FixRoundBase):
    """Finding 7, slice S7: the kind of an attachment is kept.

    S7's `artifact/agent`: one attachment whose own `kind` is `markdown`.
    """

    append = AttachmentArtifactTest.append
    artifacts = AttachmentArtifactTest.artifacts
    one_artifact = AttachmentArtifactTest.one_artifact

    def test_kind_of_an_attachment_is_kept(self):
        """Fails when the attachment's own `kind` is not written to `subkind` of its artifact."""
        # Scenario "The kind of an attachment is kept".
        self.link(LINKED)
        self.append("agent")
        self.read_ok()
        body = self.one_artifact()["body"]
        self.assertEqual(body["kind"], "attachment")
        self.assertEqual(body.get("subkind"), "markdown", body)


class ProjectRootTest(FixRoundBase):
    """Finding 8, slice S1: the project root is found as the run folder is found.

    The checkouts are made in the scratch folder: a linked worktree of the scratch repo (its project
    names the primary checkout, the fixture's `__ROOT__`), and a checkout made with
    `git init --separate-git-dir`, whose project names the top of that checkout. The reader runs with
    the checkout as its working folder. Either way the run links LINKED, so the project that is found
    gives the settled reaction of seq 13, and a wrong root gives no record.
    """

    def plain_env(self):
        return {k: v for k, v in self.env().items() if not k.startswith("GIT_")}

    def git(self, cwd, *args):
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
                       cwd=cwd, check=True, capture_output=True, env=self.plain_env())

    def read_in(self, folder):
        return subprocess.run([sys.executable, INBOX, "read", "--run", self.run_dir, "--data-dir", self.data],
                              capture_output=True, text=True, env=self.plain_env(), cwd=folder)

    def name_root(self, root):
        path = self.project_file("project.json")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace(json.dumps(self.repo)[1:-1], json.dumps(root)[1:-1]))

    def test_linked_worktree_finds_the_project_of_its_primary_checkout_guard(self):
        """Guard (the root of the primary checkout of a linked worktree is found before this change). Fails when the reader takes the top of the worktree as the root, so it finds no project."""
        # Scenario "A linked worktree finds the project of its primary checkout".
        self.git(self.repo, "commit", "-q", "--allow-empty", "-m", "A made-up first commit")
        worktree = os.path.join(os.path.dirname(self.repo), "worktree")
        self.git(self.repo, "worktree", "add", "-q", worktree)
        self.link(LINKED)
        done = self.read_in(worktree)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual([r["source"] for r in self.interactions()], ["inbox:%s#%d" % (LINKED, SETTLED_SEQ)])

    def test_checkout_with_its_git_folder_elsewhere_finds_its_own_root(self):
        """Fails when the root is the folder that holds the git folder, so a checkout made with `--separate-git-dir` finds no project."""
        # Scenario "A checkout with its git folder elsewhere finds its own root".
        base = os.path.join(os.path.dirname(self.repo), "separate")
        checkout = os.path.join(base, "checkout")
        os.makedirs(base)
        self.git(base, "init", "-q", "--separate-git-dir", os.path.join(base, "gitdir"), checkout)
        self.name_root(checkout)
        self.link(LINKED)
        done = self.read_in(checkout)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual([r["source"] for r in self.interactions()], ["inbox:%s#%d" % (LINKED, SETTLED_SEQ)])


class MalformedLineTest(FixRoundBase):
    """Finding 9, slice S2: a malformed line that is not the last line is a fault.

    `malformed/middle`: in thread LINKED, a reply MALFORMED_A with its reaction `Nice` settled (seq 15),
    the line NOT_JSON, and a reply MALFORMED_B with its reaction `Thanks` settled (seq 17); every line
    ends with a line break. `malformed/no-seq`: the same, with a message line whose `seq` is the text
    "16" in the middle. The torn case cuts `reaction/reply`'s second line (seq 16) in half.
    """

    def sources(self):
        return sorted(r["source"] for r in self.interactions())

    def middle_line(self, case):
        with open(os.path.join(MALFORMED, case, "messages.jsonl"), "rb") as f:
            return f.read().split(b"\n")[1]

    def assert_fault_names_the_file_and_the_line(self, fault, line):
        # The spec: the fault names the file and the sha256 of the line. It does not say where in the
        # record; the test looks in the body and the source, and takes the sha256 of the line with or
        # without its line break.
        self.assertEqual(fault["body"]["part"], "inbox")
        strings = [v for v in scalars({"body": fault["body"], "source": fault.get("source")}) if isinstance(v, str)]
        self.assertTrue([s for s in strings if "messages.jsonl" in s], fault)
        digests = (hashlib.sha256(line).hexdigest(), hashlib.sha256(line + b"\n").hexdigest())
        self.assertTrue([s for s in strings if any(d in s for d in digests)], fault)

    def assert_a_fault_for(self, case):
        self.link(LINKED)
        self.append_folder(os.path.join(MALFORMED, case))
        done = self.read()
        self.assertEqual(self.sources(), sorted(["inbox:%s#%d" % (LINKED, SETTLED_SEQ),
                                                 "inbox:%s#15" % MALFORMED_A, "inbox:%s#17" % MALFORMED_B]))
        faults = self.faults()
        self.assertEqual(len(faults), 1, faults)
        self.assert_fault_names_the_file_and_the_line(faults[0], self.middle_line(case))
        self.assertIn("messages.jsonl", done.stderr)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)

    def test_line_that_is_not_json_in_the_middle_of_a_file_is_a_fault(self):
        """Fails when a line that ends with a line break and is not JSON is skipped with no fault, no message and exit 0."""
        # Scenario "A malformed line in the middle of a file is a fault".
        self.assert_a_fault_for("middle")

    def test_line_with_no_whole_number_seq_in_the_middle_of_a_file_is_a_fault(self):
        """Fails when a JSON line whose `seq` is no whole number is skipped with no fault, no message and exit 0."""
        # Requirement "A malformed line that is not the last line is a fault" (no whole-number `seq`),
        # with the scenario "A malformed line in the middle of a file is a fault".
        self.assert_a_fault_for("no-seq")

    def test_torn_last_line_is_no_fault_guard(self):
        """Guard (the reader before this change skips a last line it cannot parse). Fails when a last line with no line break is faulted, or is not read once it is whole."""
        # Scenario "A torn last line is no fault".
        self.link(LINKED)
        with open(os.path.join(REACTION, "reply", "messages.jsonl"), "rb") as f:
            whole, settled_line = [x for x in f.read().split(b"\n") if x]
        half = len(settled_line) // 2
        with open(self.project_file("messages.jsonl"), "ab") as f:
            f.write(whole + b"\n" + settled_line[:half])
        self.raise_seq_file(REACT_REPLY_SEQ)
        done = self.read()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.faults(), [])
        self.assertEqual(self.sources(), ["inbox:%s#%d" % (LINKED, SETTLED_SEQ)])
        with open(self.project_file("messages.jsonl"), "ab") as f:
            f.write(settled_line[half:] + b"\n")
        self.read_ok()
        self.assertEqual(self.faults(), [])
        self.assertEqual(self.sources(), sorted(["inbox:%s#%d" % (LINKED, SETTLED_SEQ),
                                                 "inbox:%s#%d" % (REACT_REPLY, REACT_REPLY_SEQ)]))

    def test_malformed_line_gets_one_fault(self):
        """Fails when a read on the same files faults the same malformed line again, or exits 1 again."""
        # Scenario "A malformed line gets one fault".
        self.link(LINKED)
        self.append_folder(os.path.join(MALFORMED, "middle"))
        first = self.read()
        self.assertEqual(len(self.faults()), 1, self.faults())
        self.assertEqual(first.returncode, 1, first.stdout + first.stderr)
        again = self.read()
        self.assertEqual(len(self.faults()), 1, self.faults())
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertNotRegex(again.stdout, r"(?m) status fault$")



# Fix round after verify pass 2 of context-inbox. Each class names its finding, its slice and the
# scenario of the spec that its tests take their expected values from.

SECOND_CARD = "msg_01HXTESTCARDTWO0000000000"
SECOND_CARD_ID = "%s/%s" % (SECOND_CARD, SAME_KEY)
SECOND_CARD_SEQ = 33
FIRST_PICK = "In the core"
SECOND_PICK = "In the reader"
BUDGET = os.path.join(FIXTURES, "budget")
BADGER = "msg_01HXTESTBADGER0000000000"
BADGER_SETTLED_SEQ = 24
BADGER_NEWEST_SEQ = 25
# Runs the reader with a stand-in for its clock: each time the reader's own code reads
# `time.monotonic` (or `time.perf_counter`), the clock moves on by one second; a call from any other
# module reads the real clock. With `--budget 1.5` the clock reads 1 when the read starts, 2 at the
# first line (budget not spent) and 3 at the second (spent), so the read stops after its first line
# however fast the machine is.
STAND_IN_CLOCK = """
import runpy, sys, time
script = sys.argv[1]
ticks = [0.0]
real = {"monotonic": time.monotonic, "perf_counter": time.perf_counter}
def stand_in(name):
    def clock():
        if sys._getframe(1).f_code.co_filename != script:
            return real[name]()
        ticks[0] += 1.0
        return ticks[0]
    return clock
time.monotonic = stand_in("monotonic")
time.perf_counter = stand_in("perf_counter")
sys.argv = sys.argv[1:]
runpy.run_path(script, run_name="__main__")
"""


class TwoCardsInOneReadTest(FixRoundBase):
    """Finding W1, slice S11: two cards of one first line answered before one read.

    The run asks TALLY. The Inbox gets S3's `card/same-line` (the first card CARD_MESSAGE, seq 15 and
    16) and S4's `answer/sent-pick` (the owner's reply, seq 18, and the first card sent with
    FIRST_PICK, seq 19), then `late/second-card`: the same card sent again as SECOND_CARD (seq 31),
    the owner's reply to it (seq 32) and the second card sent with SECOND_PICK and the note
    OTHER_NOTE (seq 33). The second card has the first line of the first, so it matches TALLY, which
    the first card's answer settled.
    """

    ask = AnswerTest.ask
    answers = AnswerTest.answers
    late_answers = LateAnswerTest.late_answers
    named_in = LateAnswerTest.named_in
    assert_late_answer = LateAnswerTest.assert_late_answer

    def first_card(self):
        self.append_folder(os.path.join(CARD, "same-line"))
        self.append_folder(os.path.join(ANSWER, "sent-pick"))

    def second_card(self):
        self.append_folder(os.path.join(LATE, "second-card"))

    def assert_first_answer_late_answer_and_fault(self, question, done):
        answers = self.answers()
        self.assertEqual(len(answers), 1, answers)
        self.assertEqual(answers[0]["about"], [question])
        self.assertEqual(answers[0]["body"]["choice"], FIRST_PICK)
        self.assertIn(CARD_MESSAGE, answers[0]["source"])
        late = self.late_answers()
        self.assertEqual(len(late), 1, late)
        self.assert_late_answer(late[0], question, SECOND_CARD_ID, SECOND_PICK)
        faults = self.faults()
        self.assertEqual(len(faults), 1, faults)
        self.assertEqual(faults[0]["body"]["part"], "inbox")
        named = self.named_in(faults[0])
        self.assertTrue([v for v in named if answers[0]["id"] in v or FIRST_PICK in v], faults[0])
        self.assertTrue([v for v in named if late[0]["id"] in v or SECOND_PICK in v or SECOND_CARD_ID in v],
                        faults[0])
        self.assertIn(FIRST_PICK, done.stderr)
        self.assertIn(SECOND_PICK, done.stderr)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)

    def test_two_cards_of_one_first_line_answered_before_one_read(self):
        """Fails when, in one read, the second card's answer is dropped in silence: no late answer, no fault and exit 0, because the first card's answer of the same read already settled the question."""
        # Scenario "Two cards of one first line answered before one read": one read writes the
        # `answer` of the first card, an `interaction` of kind `late-answer` and a `status` fault for
        # the second, standard error names both picks, and the exit code is 1.
        self.link(LINKED)
        question = self.ask(TALLY)
        self.first_card()
        self.second_card()
        done = self.read()
        self.assert_first_answer_late_answer_and_fault(question, done)

    def test_two_cards_of_one_first_line_answered_over_two_reads_guard(self):
        """Guard (two reads give the late answer and its fault before this change). Fails when the second card, read in a later read than the first, gives no late answer or no fault."""
        # Scenario "Two cards of one first line answered before one read", its comparison: "as when the
        # two cards are read in two reads".
        self.link(LINKED)
        question = self.ask(TALLY)
        self.first_card()
        self.read_ok()
        self.second_card()
        done = self.read()
        self.assert_first_answer_late_answer_and_fault(question, done)


class BudgetAcrossProjectsTest(FixRoundBase):
    """Finding 3, slice S8: a budget stops the read across every project of the root.

    A second project, `budget/badger-repo-5c7e9a1b3d2f`, is copied into the scratch data folder; it
    names the root of the scratch checkout (the placeholder `__ROOT__`), as the project of the
    checkout does. Its thread BADGER, which the run links beside LINKED, holds new lines of seq 21 to
    25 with a settled reaction at seq BADGER_SETTLED_SEQ; the project of the checkout holds its base
    lines of seq 3 to 14 with the settled reaction of LINKED at seq SETTLED_SEQ. `seq.json` is raised
    to BADGER_NEWEST_SEQ. The second project's folder sorts before the first, so a reader that reads
    one project after another reads seq 21 first. The read with a budget runs under STAND_IN_CLOCK, so
    it stops after its first line.
    """

    def add_second_project(self):
        target = os.path.join(self.data, "inbox", "projects", "badger-repo-5c7e9a1b3d2f")
        shutil.copytree(os.path.join(BUDGET, "badger-repo-5c7e9a1b3d2f"), target)
        path = os.path.join(target, "project.json")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace("__ROOT__", json.dumps(self.repo)[1:-1]))
        self.raise_seq_file(BADGER_NEWEST_SEQ)

    def read_on_the_stand_in_clock(self, budget):
        return subprocess.run([sys.executable, "-c", STAND_IN_CLOCK, INBOX, "read", "--run", self.run_dir,
                               "--data-dir", self.data, "--budget", budget],
                              capture_output=True, text=True, env=self.env(), cwd=self.repo)

    def test_budget_stops_the_read_across_every_project_of_the_root(self):
        """Fails when the budget stops the lines of one project only, so the cursor moves past unread lines of the other project of the root and a later read never writes their records."""
        # Scenario "A budget stops the read across every project of the root": two projects name the
        # root, each with new lines of a linked thread, and a read stops at its budget after the first
        # line; a later read with no budget writes the record of each new line of both projects once.
        self.add_second_project()
        self.link(LINKED)
        self.link(BADGER)
        cut = self.read_on_the_stand_in_clock("1.5")
        self.assertEqual(cut.returncode, 0, cut.stdout + cut.stderr)
        for number, line in enumerate(self.log_bytes().decode("utf-8").splitlines(), 1):
            with self.subTest(line=number):
                json.loads(line)
        # The stand-in clock stopped the read before it reached both settled reactions.
        self.assertLess(len(self.interactions()), 2, self.interactions())
        self.read_ok()
        sources = sorted(r["source"] for r in self.interactions())
        self.assertEqual(sources, sorted(["inbox:%s#%d" % (LINKED, SETTLED_SEQ),
                                          "inbox:%s#%d" % (BADGER, BADGER_SETTLED_SEQ)]))



BATCH = os.path.join(FIXTURES, "batch")
BATCH_MESSAGE = "msg_01HXTESTBATCH000000000000"
RULE_NOTE = "Every report of the kit should follow it."
OWN_TYPE_WORDS = "this is a like"
OWN_NO_TYPE_WORDS = "Fine by me, it can stay."
# The proposals that the batch cards of the fixtures ask about: name -> (type, summary, quote, card key).
# The first line of each card is the one the batch print gives: `Keep this as a <type>: <summary>?`.
BATCH_PROPOSALS = {
    "like": ("like", "The owner likes a table more than a list in a report",
             "In a report I like a table far more than a long list of bullets.", "keep-like-table"),
    "want": ("want", "The owner wants each report to end with a short summary",
             "End each report with a short summary, please.", "keep-want-summary"),
    "correction": ("correction", "The tally counts each sighting once",
                   "No, the tally counts each sighting once, not twice.", "keep-correction-once"),
    "decision": ("decision", "The reader keeps its cursor in the run folder",
                 "Keep the cursor in the run folder.", "keep-decision-cursor"),
    "claim": ("claim", "A sighting is one line of the tally",
              "A sighting is one line of the tally.", "keep-claim-sighting"),
    "want2": ("want", "The owner wants a sound at each sighting",
              "Play a sound at each sighting.", "keep-want-sound"),
    "unsure": ("unsure", "The owner prefers short commit titles",
               "Short commit titles read better to me.", "keep-unsure-titles"),
}


class BatchCardConfirmTest(FixRoundBase):
    """Slice S7 of context-capture: the owner's word on a batch card becomes a confirm.

    Expected values come from the spec context-propose of the change context-capture (Requirements "The Inbox
    reader maps an answered batch card to a confirm" and "An answer in the owner's own words gives the type")
    and the block ### The Inbox reader of its interface sheet. Each folder under
    maintainer/fixtures/context/inbox/batch is whole by itself and adds, in thread LINKED, an agent message
    BATCH_MESSAGE (seq 15) whose body is the batch print of its cards, the unanswered snapshot of each card,
    the owner's reply, and the sent snapshot of each answered card (Plannotator 0.29.29 field names only,
    made-up text). The card of a proposal has the key of BATCH_PROPOSALS and the first line
    `Keep this as a <type>: <summary>?`; its choices are the six of the batch print, in order.
    `keep`: cards of `like` and `want`; `like` sent with the pick `keep as it is` and no note, `want` not answered.
    `rule`: the card of `like` sent with `keep, and make it a rule` and the note RULE_NOTE.
    `drop`: the card of `like` sent with `drop`.
    `own-words`: the card of `unsure` sent with the owner's own words OWN_TYPE_WORDS (`answer.other`).
    `own-words-no-type`: the card of `unsure` sent with the own words OWN_NO_TYPE_WORDS, which name no type.
    `all`: the cards of all seven proposals, each sent: `like` keep as it is; `want` a rule with RULE_NOTE;
    `correction` a check; `decision` a decision record; `claim` a glossary term; `want2` drop; `unsure` the
    own words OWN_TYPE_WORDS.
    The run's proposals are written by `model` with `context-record add proposal`, as the proposer writes them.
    Whether a proposal still waits is read through the replay of the core, the public reading of a log.
    """

    def propose(self, name):
        type_, summary, quote, _key = BATCH_PROPOSALS[name]
        done = subprocess.run([sys.executable, RECORD, "add", "proposal", "--by", "model", "--type", type_,
                               "--summary", summary, "--quote", quote, "--run", self.run_dir],
                              capture_output=True, text=True, env=self.env(), cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def setup_case(self, case, names):
        """Links LINKED, writes the proposals of `names`, appends the fixture folder; returns name -> id."""
        self.link(LINKED)
        ids = {name: self.propose(name) for name in names}
        self.append_folder(os.path.join(BATCH, case))
        return ids

    def confirms(self):
        return [r for r in self.records() if r["type"] == "confirm"]

    def one_confirm(self):
        confirms = self.confirms()
        self.assertEqual(len(confirms), 1, self.records())
        return confirms[0]

    def waiting(self):
        sys.path.insert(0, os.path.join(ROOT, "skills", "context"))
        import context_core
        return context_core.replay(context_core.read(self.run_dir)[0]).waiting

    def test_a_keep_card_becomes_an_owner_confirm_with_keep_true_and_output_none(self):
        """Fails when an answered batch card writes no confirm, a confirm not by the owner, or one that names another proposal than the card's, or keep as it is gives another output than none."""
        # Scenario "A keep card becomes a confirm": the owner sends "keep as it is" on the card of the
        # waiting `like` proposal; the run also holds a waiting `want` whose card is not answered.
        ids = self.setup_case("keep", ["like", "want"])
        done = self.read()
        confirm = self.one_confirm()
        self.assertEqual(confirm["by"], "owner")
        self.assertEqual(confirm["about"], [ids["like"]])
        self.assertIs(confirm["body"]["keep"], True)
        self.assertEqual(confirm["body"]["output"], "none")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_a_kept_proposal_no_longer_waits_and_the_other_still_does(self):
        """Fails when the confirm leaves the kept proposal waiting, or the reader confirms a proposal whose card was not answered."""
        # Scenario "A keep card becomes a confirm": "and the proposal no longer waits".
        ids = self.setup_case("keep", ["like", "want"])
        self.assertIn(ids["like"], self.waiting())
        self.read()
        waiting = self.waiting()
        self.assertNotIn(ids["like"], waiting)
        self.assertIn(ids["want"], waiting)

    def test_the_confirm_comes_from_the_card_and_is_printed(self):
        """Fails when the confirm carries no Inbox source that names the card, or the read prints no line for it."""
        # Scenario "A keep card becomes a confirm", with the forms of the reader (skills/context/REFERENCE.md,
        # 5.3): a record of a card has the source `inbox:<message id>/<key>#<seq>`, and the output holds one
        # line for each record written, the id first.
        self.setup_case("keep", ["like", "want"])
        done = self.read()
        confirm = self.one_confirm()
        card = "%s/%s" % (BATCH_MESSAGE, BATCH_PROPOSALS["like"][3])
        self.assertTrue(confirm["source"].startswith("inbox:%s#" % card), confirm["source"])
        self.assertTrue([x for x in done.stdout.splitlines() if re.match(r"%s confirm(\s|$)" % confirm["id"], x)],
                        done.stdout)

    def test_a_card_that_makes_a_rule_gives_output_rule_and_the_note_as_why(self):
        """Fails when "keep, and make it a rule" gives another output than rule, or the note is not the why."""
        # Scenario "A card that makes a rule".
        ids = self.setup_case("rule", ["like"])
        self.read()
        confirm = self.one_confirm()
        self.assertEqual(confirm["about"], [ids["like"]])
        self.assertIs(confirm["body"]["keep"], True)
        self.assertEqual(confirm["body"]["output"], "rule")
        self.assertEqual(confirm["body"]["why"], RULE_NOTE)

    def test_a_drop_card_gives_keep_false(self):
        """Fails when "drop" writes no confirm or a confirm that keeps the proposal."""
        # Scenario "A drop card".
        ids = self.setup_case("drop", ["like"])
        self.read()
        confirm = self.one_confirm()
        self.assertEqual(confirm["about"], [ids["like"]])
        self.assertEqual(confirm["by"], "owner")
        self.assertIs(confirm["body"]["keep"], False)

    def test_a_batch_card_writes_no_fault_and_exits_0(self):
        """Fails when an answered batch card is taken for a card that matches no question: a fault and exit 1."""
        # Scenario "A batch card is no fault": the run holds no question, so the card can match only a proposal.
        self.setup_case("drop", ["like"])
        done = self.read()
        self.assertEqual(self.faults(), [])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertNotIn("matches no question", done.stderr)

    def test_a_card_answered_in_the_owners_own_words_gives_the_type_they_name(self):
        """Fails when own words on a batch card write no confirm, drop the proposal, or leave out the type the words name or the words as why."""
        # Scenario "A card answered in the owner's own words": the card of an `unsure` proposal, answered
        # "this is a like".
        ids = self.setup_case("own-words", ["unsure"])
        done = self.read()
        confirm = self.one_confirm()
        self.assertEqual(confirm["about"], [ids["unsure"]])
        self.assertEqual(confirm["by"], "owner")
        self.assertIs(confirm["body"]["keep"], True)
        self.assertEqual(confirm["body"]["type"], "like")
        self.assertEqual(confirm["body"]["why"], OWN_TYPE_WORDS)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_own_words_that_name_no_type_give_a_confirm_with_no_type(self):
        """Fails when own words that name no type write no confirm, or a confirm with a type the owner never named."""
        # Requirement "An answer in the owner's own words gives the type": keep true and the words as why, and
        # `type` set only when the words name one of the five types.
        ids = self.setup_case("own-words-no-type", ["unsure"])
        self.read()
        confirm = self.one_confirm()
        self.assertEqual(confirm["about"], [ids["unsure"]])
        self.assertIs(confirm["body"]["keep"], True)
        self.assertEqual(confirm["body"]["why"], OWN_NO_TYPE_WORDS)
        self.assertNotIn("type", confirm["body"])

    def test_done_when_each_answered_batch_card_gives_one_confirm_with_its_pick_and_no_fault(self):
        """Fails when a pick of the six choices or the owner's own words maps to the wrong keep, output or type, when a card gives no confirm or two, or when a batch card writes a fault."""
        # Done when: a fixture thread with answered batch cards gives one `confirm` per card with the `keep`,
        # `output` and `type` that the pick gives, and no fault. The outputs of the four keeps that make one
        # come from the requirement text: "each keep that makes an output SHALL give keep true and that output".
        names = ["like", "want", "correction", "decision", "claim", "want2", "unsure"]
        ids = self.setup_case("all", names)
        done = self.read()
        expected = {
            "like": {"keep": True, "output": "none"},
            "want": {"keep": True, "output": "rule", "why": RULE_NOTE},
            "correction": {"keep": True, "output": "check"},
            "decision": {"keep": True, "output": "decision-record"},
            "claim": {"keep": True, "output": "glossary-term"},
            "want2": {"keep": False},
            "unsure": {"keep": True, "type": "like", "why": OWN_TYPE_WORDS},
        }
        confirms = self.confirms()
        self.assertEqual(sorted(i for c in confirms for i in c["about"]), sorted(ids.values()), confirms)
        for name in names:
            with self.subTest(card=name):
                mine = [c for c in confirms if c["about"] == [ids[name]]]
                self.assertEqual(len(mine), 1, confirms)
                self.assertEqual(mine[0]["by"], "owner")
                for field, value in expected[name].items():
                    self.assertEqual(mine[0]["body"].get(field), value, mine[0]["body"])
        self.assertEqual(self.faults(), [])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.waiting(), [])


PRINT = os.path.join(ROOT, "skills", "context", "context-print.py")
OUTPUT = os.path.join(ROOT, "skills", "context", "context-output.py")
GH_STUB = os.path.join(ROOT, "maintainer", "fixtures", "context", "artifacts", "gh")
MODEL_STUB = os.path.join(ROOT, "maintainer", "fixtures", "context", "propose", "model")
NO_CANDIDATES = os.path.join(ROOT, "maintainer", "fixtures", "context", "propose", "no-candidates.json")
LEAD_CARDS = os.path.join(FIXTURES, "lead")
LEAD_MESSAGE = "msg_01HXTESTLEADCARD000000000"
LEAD_SEND_MESSAGE = "msg_01HXTESTLEADSEND000000000"
# The leads that the lead cards of the fixtures ask about: name -> (text, file, card key, pick, note).
# The first line of each card is the one `context-print leads --cards` gives: `<text> (<file>)`.
LEADS = {
    "plan": ("The tally skips a night with no sighting", "skills/wombat/tally.py:12", "the-tally-skips-a-night",
             "fix it later", "Fix it with the night split."),
    "send": ("The burrow map has no legend", "docs/burrow.md:3", "the-burrow-map-has-no-legend",
             "send as an issue", "Track it with the map faults."),
    "keep": ("The count rounds down at the half", "skills/wombat/count.py:30", "the-count-rounds-down",
             "keep as it is", "Rounding down is fine here."),
    "drop": ("The report names the wrong herd", "docs/report.md:8", "the-report-names-the-wrong-herd",
             "drop", "That herd is gone now."),
    "wait": ("The log line of a sighting has no time", "skills/wombat/log.py:5", "the-log-line-has-no-time",
             None, None),
}
# The state that each choice of a lead card gives, one to one, from the requirement "The Inbox reader maps an
# answered lead card to a status" of the spec context-leads.
LEAD_STATES = {"plan": "planned", "send": "sent", "keep": "kept", "drop": "dropped"}


class LeadCardCase(FixRoundBase):
    """The stubs, the leads and the readers of the lead card tests; LeadCardStatusTest says what the
    fixtures hold."""

    def env(self):
        env = super().env()
        env["CONTEXT_GH"] = shlex.join([sys.executable, GH_STUB, os.path.join(self.home, "gh-calls.jsonl"),
                                        "fail", "acme/tools#42"])
        env["CONTEXT_MODEL"] = shlex.join([sys.executable, MODEL_STUB, os.path.join(self.home, "model-calls.jsonl"),
                                           NO_CANDIDATES])
        return env

    def add_lead(self, name):
        text, file_, _key, _pick, _note = LEADS[name]
        done = subprocess.run([sys.executable, RECORD, "add", "lead", "--run", self.run_dir, "--text", text,
                               "--file", file_, "--found-by", "code review", "--phase", "verify"],
                              capture_output=True, text=True, env=self.env(), cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def setup_case(self, case, names):
        """Links LINKED, writes the leads of `names`, appends the fixture folder; returns name -> lead id."""
        self.link(LINKED)
        ids = {name: self.add_lead(name) for name in names}
        self.append_folder(os.path.join(LEAD_CARDS, case))
        return ids

    def statuses_of(self, lead):
        return [r for r in self.records() if r["type"] == "status" and lead in (r.get("about") or [])]

    def leads_print(self, *flags):
        done = subprocess.run([sys.executable, PRINT, "leads", "--run", self.run_dir, *flags],
                              capture_output=True, text=True, env=self.env(), cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def printed_status(self, name):
        """The Status cell of the row of the lead `name` in the table of `context-print leads`."""
        text = LEADS[name][0]
        rows = [[c.strip() for c in line.strip().strip("|").split("|")]
                for line in self.leads_print().splitlines() if text in line]
        self.assertEqual(len(rows), 1, rows)
        return rows[0][3]


class LeadCardStatusTest(LeadCardCase):
    """Slice S11 of context-leads: the owner's choice on a lead card becomes a status.

    Expected values come from the spec context-leads of the change context-leads (Requirement "The Inbox reader
    maps an answered lead card to a status") and the block ### The Inbox reader of its interface sheet. Each
    folder under maintainer/fixtures/context/inbox/lead is whole by itself and adds, in thread LINKED, an agent
    message (seq 15) whose body is the lead cards as `context-print leads --cards` prints them, the unanswered
    snapshot of each card, the owner's reply, and the sent snapshot of each answered card (Plannotator 0.29.29
    field names only, made-up text). The card of a lead has the key of LEADS, the first line `<text> (<file>)`
    and the four choices of a lead card, in order.
    `all`: LEAD_MESSAGE with the cards of `plan`, `send`, `keep` and `drop`, each sent with its pick and note.
    `send`: LEAD_SEND_MESSAGE with the cards of `send` and `wait`; only `send` is sent, with "send as an issue"
    and its note; `wait` is not answered.
    The run's leads are written with `context-record add lead`, as a verify run writes them. Whether a lead is
    open, and its state, is read through `context-print leads`, the public print of the leads.
    """

    def test_each_choice_of_a_lead_card_gives_its_state_by_the_owner_with_the_note_as_why(self):
        """Fails when a pick of a lead card writes no status on its lead, a status not by the owner, a state other than the one the pick gives (fix it later planned, send as an issue sent, keep as it is kept, drop dropped), or a why other than the note."""
        # Scenario "Each choice of a lead card gives its state".
        ids = self.setup_case("all", ["plan", "send", "keep", "drop"])
        self.read()
        for name, state in LEAD_STATES.items():
            with self.subTest(card=name):
                mine = self.statuses_of(ids[name])
                self.assertEqual(len(mine), 1, self.records())
                self.assertEqual(mine[0]["by"], "owner")
                self.assertEqual(mine[0]["about"], [ids[name]])
                self.assertEqual(mine[0]["body"].get("state"), state, mine[0]["body"])
                self.assertEqual(mine[0]["body"].get("why"), LEADS[name][4], mine[0]["body"])

    def test_no_lead_is_open_after_the_four_cards_are_answered(self):
        """Fails when a lead whose card the owner answered is still open: the lead cards print still holds a card."""
        # Scenario "Each choice of a lead card gives its state": "and none is open". With no open lead,
        # `context-print leads --cards` prints nothing (spec context-leads, Scenario "No open lead").
        self.setup_case("all", ["plan", "send", "keep", "drop"])
        self.assertNotEqual(self.leads_print("--cards"), "")
        self.read()
        self.assertEqual(self.leads_print("--cards"), "")

    def test_a_send_card_gives_one_sent_status_with_no_issue_in_ref_and_leaves_the_unanswered_lead_open(self):
        """Fails when "send as an issue" writes no status sent on the lead, more than one, one that holds a ref (which `context-output issue` reads as an issue already made), or when the card that was shown and not answered writes a status on its lead."""
        # Scenario "A send card lets the issue be printed": one `status` `sent` with no issue in `ref` names the
        # lead. The requirement maps an answered card: the card of `wait` is not answered, so its lead stays open.
        ids = self.setup_case("send", ["send", "wait"])
        self.read()
        mine = self.statuses_of(ids["send"])
        self.assertEqual(len(mine), 1, self.records())
        self.assertEqual(mine[0]["by"], "owner")
        self.assertEqual(mine[0]["body"].get("state"), "sent")
        self.assertFalse(mine[0]["body"].get("ref"), mine[0]["body"])
        self.assertEqual(self.statuses_of(ids["wait"]), [])
        self.assertEqual(self.printed_status("wait"), "open")

    def test_the_issue_of_a_lead_the_owner_sent_is_printed(self):
        """Fails when the lead the owner sent is not shown as sent by the leads print, or `context-output issue` on it does not exit 0 with a title line, a blank line and a body that holds the lead text and its file, or calls gh."""
        # Scenario "A send card lets the issue be printed": "and `context-output issue` prints the lead". The issue
        # print gives a title line, a blank line and a body that holds the lead text and its file (Requirement
        # "A lead can be followed through every command"); it creates nothing, so the stub gh is not called.
        ids = self.setup_case("send", ["send", "wait"])
        self.read()
        self.assertEqual(self.printed_status("send"), "sent")
        done = subprocess.run([sys.executable, OUTPUT, "issue", "--run", self.run_dir, "--lead", ids["send"]],
                              capture_output=True, text=True, env=self.env(), cwd=self.repo, timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        lines = done.stdout.splitlines()
        self.assertGreaterEqual(len(lines), 3, done.stdout)
        self.assertTrue(lines[0].strip(), done.stdout)
        self.assertEqual(lines[1], "", done.stdout)
        body = "\n".join(lines[2:])
        self.assertIn(LEADS["send"][0], body)
        self.assertIn(LEADS["send"][1], body)
        self.assertFalse(os.path.exists(os.path.join(self.home, "gh-calls.jsonl")), "the stub gh was called")

    def test_a_lead_card_writes_no_fault_and_exits_0(self):
        """Fails when an answered lead card is taken for a card that matches no question: a fault and exit 1."""
        # Scenario "A lead card is no fault": the run holds no question and no proposal, so the card can match
        # only a lead.
        self.setup_case("send", ["send", "wait"])
        done = self.read()
        self.assertEqual(self.faults(), [])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertNotIn("matches no question", done.stderr)

    def test_the_status_of_a_lead_card_comes_from_the_card_and_is_printed(self):
        """Fails when the status of a lead card carries no Inbox source that names the card, or the read prints no line for it."""
        # Scenario "A send card lets the issue be printed", with the forms of the reader (skills/context/REFERENCE.md,
        # 5.3), which the interface sheet keeps ("The command line of context-inbox read does not change"): a record
        # of a card has the source `inbox:<message id>/<key>#<seq>`, and the output holds `<id> status <state>`.
        ids = self.setup_case("send", ["send", "wait"])
        done = self.read()
        mine = self.statuses_of(ids["send"])
        self.assertEqual(len(mine), 1, self.records())
        card = "%s/%s" % (LEAD_SEND_MESSAGE, LEADS["send"][2])
        self.assertTrue(mine[0]["source"].startswith("inbox:%s#" % card), mine[0]["source"])
        self.assertIn("%s status sent" % mine[0]["id"], done.stdout.splitlines())

    def test_done_when_answered_lead_cards_give_one_status_each_with_the_state_of_the_pick_and_no_fault(self):
        """Fails when a lead card gives no status or two (in one read or over two), a pick maps to another state than the one the requirement gives, or a lead card writes a fault or exits other than 0."""
        # Done when: `context-inbox read` on a fixture thread with answered lead cards writes one `status` per card
        # on its lead, with the state that the pick gives one to one, and no fault.
        ids = self.setup_case("all", ["plan", "send", "keep", "drop"])
        done = self.read()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.faults(), [])
        for name, state in LEAD_STATES.items():
            with self.subTest(card=name):
                self.assertEqual([s["body"].get("state") for s in self.statuses_of(ids[name])], [state])
                self.assertEqual(self.printed_status(name), state)
        before = self.log_bytes()
        again = self.read()
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertEqual(self.log_bytes(), before)


SECOND_LEAD_MESSAGE = "msg_01HXTESTLEADSECOND0000000"
SECOND_DROP_NOTE = "The map is gone from the docs now."


class SecondLeadCardTest(LeadCardCase):
    """Fix round 1 of context-leads, verify finding 1: a second card of a lead sets its state.

    Expected values come from the requirement "A second card of a lead sets its state" of the spec context-leads
    (Scenario "A second card of the same lead"): the owner answers "send as an issue" on the card of a lead, and
    later "drop" on a second card of the same lead; the lead gets two `status` records by `owner`, `sent` and then
    `dropped`, its state is `dropped`, the reader writes no `status` fault and exits 0.
    The first card is the card of `send` in the folder `send` (seq 15 to 19). The folder
    maintainer/fixtures/context/inbox/lead/second-drop adds, in thread LINKED, a second agent message
    SECOND_LEAD_MESSAGE (seq 20) with the card of the same lead, the same first line and key, its unanswered
    snapshot, the owner's reply and its sent snapshot (seq 23) with the pick "drop" and the note
    SECOND_DROP_NOTE (Plannotator 0.29.29 field names only, made-up text). The state of the lead is read through
    the Status cell of `context-print leads`.
    """

    def owner_states(self, lead):
        return [(s["by"], s["body"].get("state")) for s in self.statuses_of(lead)]

    def assert_second_card_sets_the_state(self, ids, done):
        self.assertEqual(self.owner_states(ids["send"]), [("owner", "sent"), ("owner", "dropped")],
                         self.statuses_of(ids["send"]) + self.faults())
        self.assertEqual(self.printed_status("send"), "dropped")
        self.assertEqual(self.faults(), [])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_a_second_card_of_the_same_lead_in_one_read_gives_sent_then_dropped_and_no_fault(self):
        """Fails when, with both cards of a lead new in one read, the second card writes a fault or exits 1 in place of a second status by owner, or the lead does not end `dropped`."""
        ids = self.setup_case("send", ["send", "wait"])
        self.append_folder(os.path.join(LEAD_CARDS, "second-drop"))
        done = self.read()
        self.assert_second_card_sets_the_state(ids, done)

    def test_a_second_card_of_the_same_lead_in_a_later_read_gives_sent_then_dropped_and_no_fault(self):
        """Fails when a card of a lead that an earlier read settled as `sent` is read as a card that matches no question: a fault and exit 1, in place of a status `dropped` by owner."""
        ids = self.setup_case("send", ["send", "wait"])
        self.read_ok()
        self.assertEqual(self.printed_status("send"), "sent")
        self.append_folder(os.path.join(LEAD_CARDS, "second-drop"))
        done = self.read()
        self.assert_second_card_sets_the_state(ids, done)

    def test_the_status_of_the_second_card_names_its_own_card_and_holds_its_note(self):
        """Fails when the status of the second card carries no Inbox source that names the second card, or a why other than its note."""
        # Requirement "The Inbox reader maps an answered lead card to a status": the note is the `why`; the source
        # of a record of a card is `inbox:<message id>/<key>#<seq>` (skills/context/REFERENCE.md, 5.3).
        ids = self.setup_case("send", ["send", "wait"])
        self.read_ok()
        self.append_folder(os.path.join(LEAD_CARDS, "second-drop"))
        self.read()
        dropped = [s for s in self.statuses_of(ids["send"]) if s["body"].get("state") == "dropped"]
        self.assertEqual(len(dropped), 1, self.statuses_of(ids["send"]) + self.faults())
        card = "%s/%s" % (SECOND_LEAD_MESSAGE, LEADS["send"][2])
        self.assertTrue(dropped[0]["source"].startswith("inbox:%s#" % card), dropped[0]["source"])
        self.assertEqual(dropped[0]["body"].get("why"), SECOND_DROP_NOTE, dropped[0]["body"])

    def test_a_read_after_the_second_card_writes_nothing_and_the_lead_stays_dropped(self):
        """Fails when a read after the one that wrote the status of the second card writes a record again, or the lead does not hold `sent` then `dropped` once each."""
        # Requirement "Each change of a record is written once" of the spec context-inbox: a later read finds no
        # new line, so the log stays as it is.
        ids = self.setup_case("send", ["send", "wait"])
        self.append_folder(os.path.join(LEAD_CARDS, "second-drop"))
        self.read()
        before = self.log_bytes()
        again = self.read()
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertEqual(self.log_bytes(), before)
        self.assertEqual(self.owner_states(ids["send"]), [("owner", "sent"), ("owner", "dropped")],
                         self.statuses_of(ids["send"]) + self.faults())


if __name__ == "__main__":
    unittest.main()
