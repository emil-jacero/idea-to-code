"""Tests of the core library skills/context/context_core (slice S1 of context-core).

Expected values come from the spec context-log: the eleven envelope fields, `v` is 1,
the fields of the type are in `body`, and `run` is the folder name.
Assumptions: `type_v` is checked as a positive integer (the spec gives no number);
`append` returns the record as a dict.
S2: `CONTEXT_NOW` and `at` are UTC times of the form 2026-03-01T10:00:00Z; the home folder is
the one that `HOME` names; the rewrite is by type-blind walk of the body, so the list and the
group are probed with extra keys of a `want` body (the S2 append does no field check yet).
"""
import json
import os
import sys
import re
import subprocess
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "skills", "context"))

ENVELOPE = {"v", "id", "at", "run", "phase", "type", "type_v", "by", "source", "about", "body"}


class AppendEnvelopeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "my-run")
        os.makedirs(self.run_dir)

    def last_line(self):
        with open(os.path.join(self.run_dir, "log.jsonl"), encoding="utf-8") as f:
            return json.loads(f.read().splitlines()[-1])

    def test_written_record_has_the_whole_envelope(self):
        import context_core
        context_core.append(self.run_dir, "want", {"text": "Keep wombats", "idea": True}, by="owner")
        line = self.last_line()
        self.assertEqual(set(line), ENVELOPE)
        self.assertEqual(line["v"], 1)
        self.assertIsInstance(line["type_v"], int)
        self.assertGreaterEqual(line["type_v"], 1)
        self.assertEqual(line["type"], "want")
        self.assertEqual(line["body"], {"text": "Keep wombats", "idea": True})

    def test_run_field_holds_the_folder_name(self):
        import context_core
        context_core.append(self.run_dir, "want", {"text": "Keep wombats"}, by="agent")
        self.assertEqual(self.last_line()["run"], "my-run")

    def test_append_returns_the_record_that_was_written(self):
        import context_core
        record = context_core.append(self.run_dir, "want", {"text": "Keep wombats"}, by="agent")
        self.assertEqual(record, self.last_line())


WRITER = (
    "import sys; sys.path.insert(0, sys.argv[1]); import context_core\n"
    "for i in range(int(sys.argv[3])):\n"
    "    context_core.append(sys.argv[2], 'want', {'text': sys.argv[4] + str(i) + 'x' * 3000}, by='agent')\n"
)
ID_FORM = re.compile(r"^r-[a-z2-7]{12}$")


class S2Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "my-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")
        self.home = os.path.join(self.tmp.name, "fakehome")
        os.makedirs(self.home)
        env = mock.patch.dict(os.environ, {"HOME": self.home})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("CONTEXT_NOW", None)

    def lines(self):
        with open(self.log, encoding="utf-8") as f:
            return f.read().splitlines()


class LogKeepsEveryRecordTest(S2Base):
    def test_two_writers_at_once_keep_both_records(self):
        procs = [
            subprocess.Popen([sys.executable, "-c", WRITER, os.path.join(ROOT, "skills", "context"),
                              self.run_dir, "40", tag], stderr=subprocess.PIPE, text=True)
            for tag in ("a", "b")
        ]
        for proc in procs:
            _, err = proc.communicate(timeout=120)
            self.assertEqual(proc.returncode, 0, err)
        lines = self.lines()
        self.assertEqual(len(lines), 80)
        records = [json.loads(line) for line in lines]
        texts = {r["body"]["text"][:-3000] for r in records}
        self.assertEqual(texts, {t + str(i) for t in "ab" for i in range(40)})
        self.assertEqual(len({r["id"] for r in records}), 80)
        self.assertTrue(os.path.exists(os.path.join(self.run_dir, "log.lock")))

    def test_torn_last_line_is_not_joined_to_the_next_record(self):
        import context_core
        with open(self.log, "w", encoding="utf-8") as f:
            f.write('{"v": 1, "id": "r-abc')
        context_core.append(self.run_dir, "want", {"text": "after the tear"}, by="agent")
        lines = self.lines()
        self.assertEqual(len(lines), 2)
        self.assertEqual(json.loads(lines[1])["body"], {"text": "after the tear"})
        records, problems = context_core.read(self.run_dir)
        self.assertEqual([r["body"]["text"] for r in records], ["after the tear"])
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0][0], 1)

    def test_record_is_on_disk_when_append_returns_guard(self):
        # guard: S1 already writes, flushes and syncs; this keeps it so.
        import context_core
        with mock.patch("os.fsync", wraps=os.fsync) as sync:
            record = context_core.append(self.run_dir, "want", {"text": "durable"}, by="agent")
        self.assertTrue(sync.called)
        with open(self.log, "rb") as other:
            data = other.read()
        self.assertTrue(data.endswith(b"\n"))
        self.assertEqual(json.loads(data.decode("utf-8")), record)


class HomeRewriteTest(S2Base):
    def test_home_path_in_a_body_is_written_as_the_placeholder(self):
        import context_core
        context_core.append(self.run_dir, "want", {"text": "see " + self.home + "/notes/a.md"}, by="agent")
        raw = self.lines()[0]
        self.assertIn("<home>/notes/a.md", raw)
        self.assertNotIn(self.home, raw)

    def test_home_path_inside_a_list_and_a_group_is_rewritten(self):
        import context_core
        body = {"text": "x", "files": [self.home + "/one", "plain"],
                "choices": [{"label": "L", "pro": self.home + "/two"}]}
        context_core.append(self.run_dir, "want", body, by="agent")
        raw = self.lines()[0]
        self.assertNotIn(self.home, raw)
        written = json.loads(raw)["body"]
        self.assertEqual(written["files"], ["<home>/one", "plain"])
        self.assertEqual(written["choices"], [{"label": "L", "pro": "<home>/two"}])

    def test_path_outside_the_home_folder_is_kept_guard(self):
        # guard: a path outside the home folder is written as it was.
        import context_core
        body = {"text": "/etc/hosts and /srv/repo/skills/context/x.py"}
        context_core.append(self.run_dir, "want", body, by="agent")
        self.assertEqual(json.loads(self.lines()[0])["body"], body)


class IdAndClockTest(S2Base):
    def test_id_has_the_id_form_guard(self):
        # guard: S1 already makes `r-` and 12 base32 characters.
        import context_core
        for _ in range(5):
            record = context_core.append(self.run_dir, "want", {"text": "t"}, by="agent")
            self.assertRegex(record["id"], ID_FORM)

    def test_ids_sort_by_time(self):
        import context_core
        for hour in range(10):
            with mock.patch.dict(os.environ, {"CONTEXT_NOW": "2026-03-01T%02d:00:00Z" % (hour * 2)}):
                early = context_core.append(self.run_dir, "want", {"text": "e"}, by="agent")
            with mock.patch.dict(os.environ, {"CONTEXT_NOW": "2026-03-01T%02d:00:00Z" % (hour * 2 + 1)}):
                late = context_core.append(self.run_dir, "want", {"text": "l"}, by="agent")
            self.assertLess(early["id"], late["id"])

    def test_clock_is_set_by_the_environment(self):
        import context_core
        with mock.patch.dict(os.environ, {"CONTEXT_NOW": "2026-03-01T10:20:30Z"}):
            record = context_core.append(self.run_dir, "want", {"text": "t"}, by="agent")
        self.assertEqual(record["at"], "2026-03-01T10:20:30Z")
        self.assertEqual(json.loads(self.lines()[0])["at"], "2026-03-01T10:20:30Z")

    def test_a_given_time_takes_the_place_of_the_clock(self):
        import context_core
        with mock.patch.dict(os.environ, {"CONTEXT_NOW": "2026-03-01T10:00:00Z"}):
            for _ in range(10):
                old = context_core.append(self.run_dir, "want", {"text": "o"}, by="agent",
                                          at="2025-03-01T10:00:00Z")
                new = context_core.append(self.run_dir, "want", {"text": "n"}, by="agent")
                self.assertEqual(old["at"], "2025-03-01T10:00:00Z")
                self.assertLess(old["id"], new["id"])


# S3 tests (appended)
CLAIM = {"claim": "The gate runs first", "mark": "true", "source": "skills/x.py:3"}
MISSING_ID = "r-aaaaaaaaaaaa"


class S3Base(unittest.TestCase):
    """Two run folders of one project: tmp/project/run-a and tmp/project/run-b."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = os.path.join(self.tmp.name, "project")
        self.run_dir = os.path.join(self.project, "run-a")
        self.other_run = os.path.join(self.project, "run-b")
        os.makedirs(self.run_dir)
        os.makedirs(self.other_run)
        env = mock.patch.dict(os.environ, {"HOME": os.path.join(self.tmp.name, "home")})
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("CONTEXT_NOW", None)

    def log_bytes(self, run=None):
        path = os.path.join(run or self.run_dir, "log.jsonl")
        if not os.path.exists(path):
            return None
        with open(path, "rb") as f:
            return f.read()

    def seed(self):
        """A log that holds one good want, so that 'unchanged' means more than 'empty'."""
        import context_core
        context_core.append(self.run_dir, "want", {"text": "seed"}, by="agent")
        return self.log_bytes()

    def refused(self, type_name, body, **kw):
        import context_core
        with self.assertRaises(context_core.Refused) as caught:
            context_core.append(self.run_dir, type_name, body, by="agent", **kw)
        return str(caught.exception)


class TypeCheckTest(S3Base):
    def test_unknown_type_is_refused_guard(self):
        # guard: scenario "An unknown type is refused"; S1 already refuses and names the type.
        before = self.seed()
        message = self.refused("wombat", {"text": "x"})
        self.assertIn("wombat", message)
        self.assertEqual(self.log_bytes(), before)

    def test_missing_required_field_is_refused(self):
        before = self.seed()
        message = self.refused("want", {"quote": "no text here"})
        self.assertIn("text", message)
        self.assertEqual(self.log_bytes(), before)

    def test_value_that_is_not_allowed_is_refused(self):
        message = self.refused("claim", dict(CLAIM, mark="maybe"))
        for word in ("mark", "true", "false", "open"):
            self.assertIn(word, message)

    def test_failed_record_leaves_the_log_byte_for_byte(self):
        before = self.seed()
        self.assertIn("mark", self.refused("claim", {"claim": "no mark and no source"}))
        self.assertIn("mark", self.refused("claim", dict(CLAIM, mark="maybe")))
        self.assertEqual(self.log_bytes(), before)

    def test_about_id_that_names_no_record_is_refused(self):
        before = self.seed()
        message = self.refused("claim", CLAIM, about=[MISSING_ID])
        self.assertIn(MISSING_ID, message)
        self.assertEqual(self.log_bytes(), before)

    def test_status_state_the_type_does_not_list_is_refused(self):
        import context_core
        mark = context_core.append(self.run_dir, "critical",
                                   {"behaviour": "Lost writes", "criterion": "lost-data", "why": "w"}, by="agent")
        before = self.log_bytes()
        message = self.refused("status", {"state": "fixed"}, about=[mark["id"]])
        self.assertIn("dropped", message)
        self.assertEqual(self.log_bytes(), before)

    def test_status_state_on_a_want_is_refused(self):
        import context_core
        want = context_core.append(self.run_dir, "want", {"text": "w"}, by="agent")
        before = self.log_bytes()
        message = self.refused("status", {"state": "fixed"}, about=[want["id"]])
        self.assertIn("want", message)
        self.assertEqual(self.log_bytes(), before)

    def test_about_id_of_another_run_resolves(self):
        import context_core
        first = context_core.append(self.other_run, "claim", CLAIM, by="agent")
        second = context_core.append(self.run_dir, "claim", dict(CLAIM, mark="false"), by="agent",
                                     about=[first["id"]])
        self.assertEqual(second["about"], [first["id"]])
        self.assertEqual(json.loads(self.log_bytes().splitlines()[-1])["about"], [first["id"]])


class PartNoteTest(S3Base):
    def test_note_on_a_part(self):
        import context_core
        record = context_core.append(self.run_dir, "status", {"part": "inbox", "state": "off"}, by="agent")
        self.assertEqual(record["type"], "status")
        self.assertEqual(record["body"], {"part": "inbox", "state": "off"})
        self.assertEqual(record["about"], [])

    def test_part_note_with_a_state_of_a_record_is_refused(self):
        before = self.seed()
        message = self.refused("status", {"part": "capture", "state": "dropped"})
        self.assertIn("off", message)
        self.assertIn("fault", message)
        self.assertEqual(self.log_bytes(), before)

    def test_part_note_that_names_a_record_sets_no_state(self):
        # The replayed half ("state of the record as before") is S5; here the append must not
        # check `fault` against the states of the named record's type.
        import context_core
        mark = context_core.append(self.run_dir, "critical",
                                   {"behaviour": "Lost writes", "criterion": "lost-data", "why": "w"}, by="agent")
        note = context_core.append(self.run_dir, "status", {"part": "inbox", "state": "fault"}, by="agent",
                                   about=[mark["id"]])
        self.assertEqual(note["about"], [mark["id"]])
        self.assertEqual(note["body"], {"part": "inbox", "state": "fault"})


# S4 tests (appended)
TEN_TYPES = {"want", "like", "correction", "claim", "critical", "event", "status",
             "question", "answer", "decision"}
QUESTION = {"ask": "Where does the key live?", "background": "b",
            "choice": [{"label": "A key in the service config", "pro": "p", "con": "c"},
                       {"label": "A constant in the code", "pro": "p", "con": "c"}]}


class S4TypesTest(S3Base):
    def test_the_ten_type_files_load(self):
        import context_core
        loaded = context_core.types()
        self.assertEqual(set(loaded), TEN_TYPES)
        for name, spec in loaded.items():
            self.assertEqual(spec["name"], name)
            self.assertIsInstance(spec["version"], int)
            self.assertGreaterEqual(spec["version"], 1)
            self.assertTrue(spec["fields"], name)

    def test_about_id_of_a_type_that_is_not_allowed_is_refused(self):
        import context_core
        question = context_core.append(self.run_dir, "question", QUESTION, by="agent")
        # control: an answer that names its question is allowed
        context_core.append(self.run_dir, "answer", {"choice": "A constant in the code"}, by="agent",
                            about=[question["id"]])
        want = context_core.append(self.run_dir, "want", {"text": "w"}, by="agent")
        before = self.log_bytes()
        message = self.refused("answer", {"choice": "A constant in the code"}, about=[want["id"]])
        self.assertIn("want", message)
        self.assertEqual(self.log_bytes(), before)


if __name__ == "__main__":
    unittest.main()
