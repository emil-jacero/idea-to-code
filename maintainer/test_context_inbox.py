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
The scratch checkout is a git repo and the working folder of the reader; its run folder stands
at `<home>/.i2c/runs/<root with / as ->/<run>`, as skills/grilling/RUN.md finds it.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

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


if __name__ == "__main__":
    unittest.main()
