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


class HomeThroughASymlinkTest(S2Base):
    """Fix round after verify (S2): HOME names a folder that is reached through a symlink.

    The home folder is the folder that HOME names, in the text of HOME and in its resolved form.
    Here HOME is <tmp>/linkhome, a symlink to <tmp>/realhome."""

    def setUp(self):
        super().setUp()
        real = os.path.join(self.tmp.name, "realhome")
        os.makedirs(real)
        self.link = os.path.join(self.tmp.name, "linkhome")
        os.symlink(real, self.link)
        self.resolved = os.path.realpath(self.link)
        env = mock.patch.dict(os.environ, {"HOME": self.link})
        env.start()
        self.addCleanup(env.stop)

    def test_home_path_in_the_resolved_form_and_in_the_home_text_is_written_as_the_placeholder(self):
        import context_core
        body = {"text": "see " + self.resolved + "/notes/a.md and " + self.link + "/notes/b.md"}
        context_core.append(self.run_dir, "want", body, by="agent")
        raw = self.lines()[0]
        self.assertEqual(json.loads(raw)["body"]["text"], "see <home>/notes/a.md and <home>/notes/b.md")
        self.assertNotIn(self.resolved, raw)
        self.assertNotIn(self.link, raw)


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
        # The first release holds these ten; later changes add type files, so more may load.
        self.assertLessEqual(TEN_TYPES, set(loaded))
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


# S5 tests (appended): replay.
# Assumptions: `replay(records)` returns a State with the attributes `open_questions`,
# `needs_why`, `second_looks`, `critical`, `waiting` (lists of record ids in log order),
# `states` (id -> state word a status set) and `marks` (id of the first claim -> newest mark).
# A type file names the type it waits for with the key `waits_for`. A new type file is
# tried by pointing `context_core.TYPES_DIR` at a temporary copy of the types folder.
FIXTURES = os.path.join(ROOT, "maintainer", "fixtures", "context")
CHOICES = [{"label": "A", "pro": "p", "con": "c"}, {"label": "B", "pro": "p", "con": "c"}]
DECISION_CHOICES = [{"label": "A", "con": "c"}, {"label": "B", "con": "c"}]


class S5Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "project", "my-run")
        os.makedirs(self.run_dir)
        import context_core
        self.core = context_core

    def add(self, type, body, by="agent", about=()):
        return self.core.append(self.run_dir, type, body, by=by, about=list(about))["id"]

    def question(self, ask="Which one?", **extra):
        return self.add("question", dict({"ask": ask, "background": "b", "choice": CHOICES}, **extra))

    def state(self):
        return self.core.replay(self.core.read(self.run_dir)[0])


class ReadProblemsTest(S5Base):
    def raw(self, *lines):
        with open(os.path.join(self.run_dir, "log.jsonl"), "w", encoding="utf-8") as f:
            f.write("".join(line + "\n" for line in lines))

    def test_a_bad_line_is_skipped_and_reported_guard(self):
        # guard: A bad line is skipped and reported (S2 already reads this way).
        self.add("want", {"text": "first"})
        with open(os.path.join(self.run_dir, "log.jsonl"), "a", encoding="utf-8") as f:
            f.write("this is not json\n")
        self.add("want", {"text": "second"})
        records, problems = self.core.read(self.run_dir)
        self.assertEqual([r["body"]["text"] for r in records], ["first", "second"])
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0][0], 2)

    def test_a_newer_type_version_is_read_and_reported(self):
        self.add("want", {"text": "first"})
        newer = {"v": 1, "id": "r-aaaaaaaaaaaz", "at": "2026-03-01T10:00:00Z", "run": "my-run", "phase": "none",
                 "type": "want", "type_v": 99, "by": "agent", "source": "tool:x", "about": [],
                 "body": {"text": "from the future", "newfield": "kept as written"}}
        with open(os.path.join(self.run_dir, "log.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(newer) + "\n")
        records, problems = self.core.read(self.run_dir)
        self.assertEqual([r["body"]["text"] for r in records], ["first", "from the future"])
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0][0], 2)
        self.assertIn("99", str(problems[0][1]))


class ReplayQuestionTest(S5Base):
    def test_an_open_question_is_open_until_an_answer_names_it(self):
        q = self.question()
        self.assertEqual(self.state().open_questions, [q])
        self.add("answer", {"choice": "A"}, about=[q])
        self.assertEqual(self.state().open_questions, [])

    def test_a_kept_status_on_a_question_is_written_and_settles_nothing(self):
        """Fails when: the type `question` does not list the state `kept`, so a status `kept` that
        names a question is refused, or that status closes an open question or adds a second look."""
        q = self.question()
        self.add("status", {"state": "kept", "why": "still right"}, about=[q])
        state = self.state()
        self.assertEqual([r["body"].get("state") for r in state.named[q]["status"]], ["kept"])
        self.assertEqual(state.open_questions, [q])
        self.assertEqual(state.second_looks, [])

    def test_a_dropped_question_is_not_open(self):
        q = self.question()
        other = self.question("Another one?")
        self.add("status", {"state": "dropped"}, about=[q])
        self.assertEqual(self.state().open_questions, [other])

    def test_a_replaced_question_is_not_open(self):
        first = self.question()
        second = self.question("A better one?", replaces=first)
        self.assertEqual(self.state().open_questions, [second])

    def test_a_pick_of_another_label_with_no_why_needs_a_why(self):
        q = self.question(recommended="A")
        self.add("answer", {"choice": "B"}, by="owner", about=[q])
        state = self.state()
        self.assertEqual(state.open_questions, [])
        self.assertEqual(state.needs_why, [q])

    def test_the_recommended_label_needs_no_why(self):
        q = self.question(recommended="A")
        self.add("answer", {"choice": "A"}, by="owner", about=[q])
        self.assertEqual(self.state().needs_why, [])

    def test_a_later_answer_with_a_why_settles_the_need(self):
        q = self.question(recommended="A")
        self.add("answer", {"choice": "B"}, by="owner", about=[q])
        self.assertEqual(self.state().needs_why, [q])
        self.add("answer", {"choice": "B", "why": "it is simpler"}, by="owner", about=[q])
        self.assertEqual(self.state().needs_why, [])


class ReplayDecisionTest(S5Base):
    def waiting_decision(self):
        first = self.question("Where first?")
        decision = self.add("decision", {"ask": "Where first?", "choice": DECISION_CHOICES, "pick": "A",
                                         "reason": "r", "opened_by": first})
        second = self.question("Where second?", replaces=first)
        self.assertEqual(self.state().second_looks, [], "no look while the replacement is open")
        self.add("answer", {"choice": "B", "why": "w"}, by="owner", about=[second])
        return decision

    def test_a_decision_waits_for_a_second_look(self):
        decision = self.waiting_decision()
        self.assertEqual(self.state().second_looks, [decision])
        for record in self.core.read(self.run_dir)[0]:
            self.assertEqual(record["type"] in ("status", "second_look"), False, "no mark record is written")
            for key in record["body"]:
                self.assertNotIn("second", key.lower(), "no stored second-look mark in a body key")

    def test_a_kept_status_ends_the_second_look(self):
        decision = self.waiting_decision()
        self.add("status", {"state": "kept"}, about=[decision])
        self.assertEqual(self.state().second_looks, [])

    def test_a_later_decision_ends_the_second_look(self):
        decision = self.waiting_decision()
        self.add("decision", {"ask": "Where?", "choice": DECISION_CHOICES, "pick": "B", "reason": "r",
                              "replaces": decision})
        self.assertEqual(self.state().second_looks, [])


class ReplaceAcrossTypesTest(S5Base):
    """Requirement Replay finds what is open: a `question` and a `decision` replace each other. The
    Idea phase writes a question that replaces a choice of the agent when the choice turns out to be
    the owner's, and the converter writes one for an old choice that an entry in question form replaced."""

    def decision(self, **extra):
        return self.add("decision", dict({"ask": "Where?", "choice": DECISION_CHOICES, "pick": "A", "reason": "r"},
                                         **extra))

    def test_a_question_replaces_a_decision(self):
        """Scenario: A question replaces a decision
        Fails when: the replay counts a replacement only between two records of one type, so a
        decision that a later question names in `replaces` still stands."""
        decision = self.decision()
        question = self.question("Where, in your view?", replaces=decision)
        self.assertEqual(self.state().replaced_by.get(decision), question)

    def test_a_decision_replaces_a_question(self):
        """Scenario: A decision replaces a question
        Fails when: an open question that a later decision names in `replaces` is still open."""
        question = self.question()
        decision = self.decision(replaces=question)
        state = self.state()
        self.assertEqual(state.replaced_by.get(question), decision)
        self.assertEqual(state.open_questions, [])

    def test_a_later_question_ends_the_second_look(self):
        """Scenario: A later question ends the second look
        Fails when: a decision that waits for a second look still waits after a question replaced it."""
        first = self.question("Which one first?")
        self.add("answer", {"choice": "A", "why": "w"}, by="owner", about=[first])
        decision = self.decision(opened_by=first)
        second = self.question("Which one now?", replaces=first)
        self.add("answer", {"choice": "B", "why": "w"}, by="owner", about=[second])
        self.assertEqual(self.state().second_looks, [decision])
        self.question("Where, in your view?", replaces=decision)
        self.assertEqual(self.state().second_looks, [])

    def test_a_record_of_a_type_with_no_replace_field_is_not_replaced(self):
        """Fails when: a `replaces` that names a record of a type that cannot be replaced (a `want`)
        counts as a replacement."""
        want = self.add("want", {"text": "w"})
        self.question(replaces=want)
        self.assertEqual(self.state().replaced_by, {})


class ReplayOtherRulesTest(S5Base):
    def test_a_claim_that_names_an_earlier_claim_updates_it(self):
        body = {"claim": "The gate runs first", "mark": "open", "source": "skills/x.py:3"}
        first = self.add("claim", body)
        self.assertEqual(self.state().marks[first], "open")
        self.add("claim", dict(body, mark="false"), about=[first])
        self.assertEqual(self.state().marks[first], "false")

    def test_a_critical_mark_holds_until_a_status_drops_it(self):
        body = {"behaviour": "Keep data", "criterion": "lost-data", "why": "w"}
        kept = self.add("critical", body)
        dropped = self.add("critical", dict(body, behaviour="Pay once", criterion="money"))
        self.assertEqual(self.state().critical, [kept, dropped])
        self.add("status", {"state": "dropped"}, about=[dropped])
        self.assertEqual(self.state().critical, [kept])


class GeneralRuleTest(S5Base):
    def use_types(self, **files):
        import shutil
        folder = os.path.join(self.tmp.name, "types")
        shutil.copytree(self.core.TYPES_DIR, folder)
        for name, text in files.items():
            with open(os.path.join(folder, name + ".yaml"), "w", encoding="utf-8") as f:
                f.write(text)
        patch = mock.patch.object(self.core, "TYPES_DIR", folder)
        patch.start()
        self.addCleanup(patch.stop)

    def test_a_new_type_file_needs_no_change_of_the_core(self):
        self.use_types(job="name: job\nversion: 1\nabout: [any]\nfields:\n  text: {type: string, required: true}\n"
                            "states: [done]\n")
        job = self.add("job", {"text": "wash"})
        self.add("status", {"state": "done"}, about=[job])
        self.assertEqual(self.state().states[job], "done")

    def test_a_record_waits_until_a_record_of_the_type_it_waits_for_names_it(self):
        self.use_types(
            need="name: need\nversion: 1\nabout: [any]\nwaits_for: tick\nfields:\n"
                 "  text: {type: string, required: true}\nstates: []\n",
            tick="name: tick\nversion: 1\nabout: [need]\nfields:\n  text: {type: string}\nstates: []\n")
        need = self.add("need", {"text": "wait"})
        self.assertEqual(self.state().waiting, [need])
        self.add("tick", {"text": "seen"}, about=[need])
        self.assertEqual(self.state().waiting, [])


class FixtureReplayTest(S5Base):
    def test_done_when_a_replay_of_a_fixture_log_gives_the_four_lists(self):
        shutil_copy = __import__("shutil").copyfile
        shutil_copy(os.path.join(FIXTURES, "replay-rules.jsonl"), os.path.join(self.run_dir, "log.jsonl"))
        records, problems = self.core.read(self.run_dir)
        self.assertEqual(problems, [])
        state = self.core.replay(records)
        self.assertEqual(state.open_questions, ["r-aaaaaaaaaaa4"])
        self.assertEqual(state.needs_why, ["r-aaaaaaaaaaa2"])
        self.assertEqual(state.second_looks, ["r-aaaaaaaaaaa8"])
        self.assertEqual(state.critical, ["r-aaaaaaaaaab3"])


class LineSeparatorInsideATextTest(S5Base):
    def envelope(self, rid, text):
        return {"v": 1, "id": rid, "at": "2026-03-01T10:00:00Z", "run": "my-run", "phase": "none",
                "type": "want", "type_v": 1, "by": "agent", "source": "tool:x", "about": [],
                "body": {"text": text}}

    def test_done_when_a_raw_line_separator_in_a_text_keeps_its_record(self):
        first = "before \u2028 middle \u2029 after"
        lines = [json.dumps(self.envelope("r-aaaaaaaaaaa1", first), ensure_ascii=False),
                 json.dumps(self.envelope("r-aaaaaaaaaaa2", "second"), ensure_ascii=False)]
        raw = "".join(line + "\n" for line in lines)
        self.assertIn("\u2028", raw)
        self.assertIn("\u2029", raw)
        with open(os.path.join(self.run_dir, "log.jsonl"), "w", encoding="utf-8", newline="") as f:
            f.write(raw)
        records, problems = self.core.read(self.run_dir)
        self.assertEqual(problems, [])
        self.assertEqual([r["id"] for r in records], ["r-aaaaaaaaaaa1", "r-aaaaaaaaaaa2"])
        self.assertEqual(records[0]["body"]["text"], first)


class RunOfSessionTest(unittest.TestCase):
    """S13: the run whose newest event names a session. Assumption: `project_runs` is a list of
    run folder paths; the newest event is the last one by `at`."""

    def setUp(self):
        import context_core
        self.core = context_core
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def run_with(self, name, events):
        folder = os.path.join(self.tmp.name, name)
        os.makedirs(folder)
        for at, session in events:
            self.core.append(folder, "event", {"kind": "started", "step": "idea", "session": session},
                             by="tool", at=at)
        return folder

    def test_the_lookup_returns_the_run_whose_newest_event_names_the_session(self):
        one = self.run_with("run-one", [("2026-03-01T10:00:00Z", "s0")])
        two = self.run_with("run-two", [("2026-03-01T11:00:00Z", "s1")])
        self.assertEqual(self.core.run_of_session([one, two], "s1"), two)
        self.assertEqual(self.core.run_of_session([one, two], "s0"), one)

    def test_no_run_names_the_session(self):
        one = self.run_with("run-one", [("2026-03-01T10:00:00Z", "s0")])
        two = self.run_with("run-two", [("2026-03-01T11:00:00Z", "s2")])
        self.assertIsNone(self.core.run_of_session([one, two], "s1"))

    def test_no_run_folder_has_events(self):
        empty = os.path.join(self.tmp.name, "empty")
        os.makedirs(empty)
        self.assertIsNone(self.core.run_of_session([empty], "s1"))

    def test_a_later_event_of_another_session_takes_the_run(self):
        one = self.run_with("run-one", [("2026-03-01T10:00:00Z", "s1"),
                                        ("2026-03-01T12:00:00Z", "s2")])
        two = self.run_with("run-two", [("2026-03-01T09:00:00Z", "s0")])
        self.assertIsNone(self.core.run_of_session([one, two], "s1"))
        self.assertEqual(self.core.run_of_session([one, two], "s2"), one)

    def test_two_runs_name_the_session(self):
        """Fails when the lookup returns the first run in the order given, not the one whose event that
        names the session has the newest `at`."""
        first = self.run_with("run-one", [("2026-03-01T10:00:00Z", "s1")])
        second = self.run_with("run-two", [("2026-03-01T11:00:00Z", "s1")])
        self.assertEqual(self.core.run_of_session([first, second], "s1"), second)
        self.assertEqual(self.core.run_of_session([second, first], "s1"), second)


class ModelCallTest(unittest.TestCase):
    """S13: the model call. Assumptions: with `CONTEXT_MODEL` set, the call returns the stdout of
    the command; the text goes on standard input whole."""

    def setUp(self):
        import context_core
        self.core = context_core
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.stub = os.path.join(self.tmp.name, "stub.py")
        self.seen = os.path.join(self.tmp.name, "seen.json")
        with open(self.stub, "w", encoding="utf-8") as f:
            f.write("import json, sys\n"
                    "json.dump({'argv': sys.argv[1:], 'stdin': sys.stdin.read()}, open(%r, 'w'))\n"
                    "print('answer')\n" % self.seen)

    def test_the_text_goes_on_standard_input_and_no_shell_runs(self):
        marker = os.path.join(self.tmp.name, "marker")
        text = "a $(touch %s); `touch %s` | cat > x & \"q\" 'r' *\nline two" % (marker, marker)
        command = "%s %s --flag" % (sys.executable, self.stub)
        with mock.patch.dict(os.environ, {"CONTEXT_MODEL": command}):
            out = self.core.model("Say ok", text)
        with open(self.seen, encoding="utf-8") as f:
            seen = json.load(f)
        self.assertIn(text, seen["stdin"])
        self.assertEqual(seen["argv"], ["--flag"])
        self.assertFalse(os.path.exists(marker))
        self.assertEqual(out.strip(), "answer")

    def test_no_model_command_raises_model_off(self):
        env = {k: v for k, v in os.environ.items() if k != "CONTEXT_MODEL"}
        env["PATH"] = self.tmp.name
        with mock.patch.dict(os.environ, env, clear=True):
            with self.assertRaises(self.core.ModelOff):
                self.core.model("Say ok", "text")


# Fix round 2 after verify (S2, S3, S5): the clock form, the core with no code for one type, and the
# lists of the replayed state from replay rules. Assumptions: the refusal of a type file with an
# unknown replay kind may be of any error class, so it is told by its message, which holds the file
# name `<type>.yaml` and the kind; the type files of a test give `until: []` so that no key of an
# `open` rule is left to a default.
CORE_DIR = os.path.join(ROOT, "skills", "context", "context_core")


class ClockFormTest(S3Base):
    def test_a_given_time_that_is_not_in_the_clock_form_is_refused(self):
        """Fails when an `at` that is not `YYYY-MM-DDTHH:MM:SSZ` ends in a ValueError or is written."""
        import context_core
        before = self.seed()
        with self.assertRaises(Exception) as caught:
            context_core.append(self.run_dir, "want", {"text": "late"}, by="agent", at="2026-12-12 10:00")
        self.assertIsInstance(caught.exception, context_core.Refused, repr(caught.exception))
        self.assertRegex(str(caught.exception), r"\bat\b")
        self.assertEqual(self.log_bytes(), before)


class CoreNamesNoTypeTest(unittest.TestCase):
    def test_the_core_names_no_type(self):
        """Fails when a string constant of a `.py` file of the core is the name of a type file."""
        import ast
        type_names = {name[:-len(".yaml")] for name in os.listdir(os.path.join(CORE_DIR, "types"))
                      if name.endswith(".yaml")}
        self.assertIn("question", type_names)
        sources = []
        for folder, dirs, files in os.walk(CORE_DIR):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            sources += [os.path.join(folder, f) for f in files if f.endswith(".py")]
        self.assertTrue(sources)
        found = []
        for path in sorted(sources):
            with open(path, encoding="utf-8") as handle:
                tree = ast.parse(handle.read(), path)
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in type_names:
                    found.append("%s:%d %r" % (os.path.relpath(path, ROOT), node.lineno, node.value))
        self.assertEqual(found, [])


LEAD = ("name: lead\nversion: 1\nabout: []\nfields:\n  text: {type: string, required: true}\n"
        "states: [fixed]\n")


class ReplayRuleTest(S5Base):
    def use_types(self, **files):
        import shutil
        folder = os.path.join(self.tmp.name, "types")
        shutil.copytree(self.core.TYPES_DIR, folder)
        for name, text in files.items():
            with open(os.path.join(folder, name + ".yaml"), "w", encoding="utf-8") as f:
                f.write(text)
        patch = mock.patch.object(self.core, "TYPES_DIR", folder)
        patch.start()
        self.addCleanup(patch.stop)

    def test_a_replay_rule_of_an_unknown_kind_is_refused(self):
        """Fails when the core loads a type file whose replay rule is of a kind it does not know."""
        self.use_types(lead=LEAD + "replay:\n  - {rule: wobble, list: open_leads}\n")
        with self.assertRaises(Exception) as caught:
            self.core.types()
        self.assertIn("lead.yaml", str(caught.exception))
        self.assertIn("wobble", str(caught.exception))

    def test_a_new_type_gets_its_list_from_its_replay_rule(self):
        """Fails when a list of the replayed state comes from the code, not from an `open` rule of a type file."""
        self.use_types(lead=LEAD + "replay:\n  - {rule: open, list: open_leads, until: [], states: [fixed]}\n")
        self.assertEqual(getattr(self.core.replay([]), "open_leads", None), [])
        lead = self.add("lead", {"text": "the flaky test"})
        self.assertEqual(getattr(self.state(), "open_leads", None), [lead])
        self.add("status", {"state": "fixed"}, about=[lead])
        self.assertEqual(self.state().states[lead], "fixed")
        self.assertEqual(getattr(self.state(), "open_leads", None), [])


CHECK_TREE = os.path.join(ROOT, "maintainer", "check_tree.py")


class TreeCheckAcceptsTheContextFolderTest(unittest.TestCase):
    """Spec context-log, The tree check accepts the context folder (kept behaviour).

    The tree check runs with `--tree` on a temporary tree whose `skills/` holds one folder for
    each folder of `skills/` in this repo, each with one file, because check 9 counts the folders
    of the files of the tree; only the lines of check 9 are read. The folder names come from the
    repo tree, not from the lists of the check."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.tree = os.path.join(self.tmp.name, "tree")
        skills = os.path.join(ROOT, "skills")
        self.names = sorted(n for n in os.listdir(skills)
                            if os.path.isdir(os.path.join(skills, n)) and n != "__pycache__")
        for name in self.names:
            os.makedirs(os.path.join(self.tree, "skills", name))
            with open(os.path.join(self.tree, "skills", name, "keep.txt"), "w") as f:
                f.write("a file, so that check 9 counts the folder\n")

    def check_9(self):
        done = subprocess.run([sys.executable, "-I", "-B", CHECK_TREE, "--tree", self.tree],
                              capture_output=True, text=True, cwd=ROOT,
                              env={k: v for k, v in os.environ.items() if k != "CI"})
        return [ln for ln in done.stdout.splitlines() if ln.startswith("FAIL") and " check 9 " in ln], done.stdout

    def test_the_tree_check_accepts_the_context_folder_guard(self):
        # guard: check 9 already counts `context`; this keeps it so.
        # Scenario: The tree check accepts the context folder
        # Fails when: check 9 reports an extra or a missing folder on a tree that holds the
        # folders of the repo, `context` among them, or no `context` as missing on a tree without it.
        # The count of the folders is that of the tree-check spec: twenty-five since
        # writing-for-owner (S3), which adds `skills/writing-for-owner/`.
        self.assertIn("context", self.names)
        self.assertEqual(len(self.names), 25, self.names)
        fails, out = self.check_9()
        self.assertEqual(fails, [], out)
        os.remove(os.path.join(self.tree, "skills", "context", "keep.txt"))
        os.rmdir(os.path.join(self.tree, "skills", "context"))
        fails, out = self.check_9()
        self.assertEqual(len(fails), 1, out)
        self.assertRegex(fails[0], r"missing: [^)]*\bcontext\b", out)


# Fix round 3 after verify (S2, S13): a torn last line that cuts a character and a short write (here),
# and two runs whose newest events name the session (in RunOfSessionTest). Assumptions: the cause of a
# line that is not UTF-8 holds the words `not UTF-8`, as the read sheet of design.md writes it; the
# short write is made by a stand-in for `os.write` that writes the first half of the bytes at its first
# call and passes every later call to the real `os.write`.
# Half a line that stops after the first of the two bytes of "\u00f6".
CUT = b'{"v": 1, "id": "r-abc", "body": {"text": "sm\xc3'


class TornCharacterTest(S2Base):
    def test_a_torn_last_line_that_cuts_a_character_is_not_joined_to_the_next_record(self):
        """Fails when a last line that stops inside a character of two bytes makes the append or the read
        raise, joins the next record to it, or is not reported as not UTF-8 with its number."""
        import context_core
        self.assertRaises(UnicodeDecodeError, CUT.decode, "utf-8")
        with open(self.log, "wb") as f:
            f.write(CUT)
        context_core.append(self.run_dir, "want", {"text": "after the tear"}, by="agent")
        with open(self.log, "rb") as f:
            raw = f.read().split(b"\n")
        self.assertEqual(raw[0], CUT)
        self.assertEqual(raw[2:], [b""])
        self.assertEqual(json.loads(raw[1].decode("utf-8"))["body"], {"text": "after the tear"})
        records, problems = context_core.read(self.run_dir)
        self.assertEqual([r["body"]["text"] for r in records], ["after the tear"])
        self.assertEqual(len(problems), 1, problems)
        self.assertEqual(problems[0][0], 1)
        self.assertIn("not UTF-8", problems[0][1])

    def test_a_read_skips_a_torn_line_that_cuts_a_character_and_reads_the_other_lines(self):
        """Fails when one line that is not UTF-8 makes `read` raise or drop the whole lines around it."""
        import context_core
        context_core.append(self.run_dir, "want", {"text": "before the tear"}, by="agent")
        with open(self.log, "ab") as f:
            f.write(CUT)
        records, problems = context_core.read(self.run_dir)
        self.assertEqual([r["body"]["text"] for r in records], ["before the tear"])
        self.assertEqual(len(problems), 1, problems)
        self.assertEqual(problems[0][0], 2)
        self.assertIn("not UTF-8", problems[0][1])


class ShortWriteTest(S2Base):
    def test_a_short_write_is_completed(self):
        """Fails when `append` ignores what `os.write` returns, so a short first write leaves half a line."""
        import context_core
        real_write = os.write
        calls = []

        def short_first(fd, data):
            calls.append(len(data))
            if len(calls) == 1:
                return real_write(fd, bytes(data[:len(data) // 2]))
            return real_write(fd, data)

        with mock.patch("os.write", side_effect=short_first):
            record = context_core.append(self.run_dir, "want", {"text": "whole" + "x" * 200}, by="agent")
        with open(self.log, "rb") as f:
            data = f.read()
        self.assertTrue(data.endswith(b"\n"), data)
        self.assertEqual(data.count(b"\n"), 1, data)
        self.assertEqual(json.loads(data.decode("utf-8")), record)



# Fix round after verify pass 1 of context-inbox (finding 10): the field type `integer`, which the
# `size` of the type file `artifact` brings (spec context-log of that change, "A field of a type file
# may be a whole number"). Both tests are guards: the core holds the type already.
ATTACHMENT = {"kind": "attachment", "location": "a.md", "normalized": "a.md"}


class IntegerFieldTest(S3Base):
    def test_a_whole_number_is_accepted_guard(self):
        """Guard. Fails when the type check refuses a whole number for a field of the type `integer`."""
        # Scenario "A whole number is accepted": an `artifact` of kind `attachment` with `size` 2048.
        import context_core
        record = context_core.append(self.run_dir, "artifact", dict(ATTACHMENT, size=2048), by="agent")
        self.assertEqual(record["body"]["size"], 2048)
        with open(os.path.join(self.run_dir, "log.jsonl"), encoding="utf-8") as f:
            self.assertEqual(json.loads(f.read().splitlines()[-1])["body"]["size"], 2048)

    def test_a_value_that_is_not_a_whole_number_is_refused_guard(self):
        """Guard. Fails when the type check takes a text, a number with a fraction or true for a field of the type `integer`."""
        # Scenario "A value that is not a whole number is refused": `size` "2048", 1.5 or true; the
        # check names the field `size`, and the log stays as it was.
        before = self.seed()
        for value in ("2048", 1.5, True):
            with self.subTest(size=value):
                message = self.refused("artifact", dict(ATTACHMENT, size=value))
                self.assertRegex(message, r"(^|\W)size(\W|$)")
                self.assertEqual(self.log_bytes(), before)


# Slice S17 of context-reconcile: the owner's note of an answer (requirement "An answer keeps the
# owner's note" of the delta spec context-log). Assumption: "a log holds an owner answer with a note"
# is written by `context-record add answer --note`, since `note` is a field of the type `answer`;
# `context-record answer` takes no `--note` (spec context-record).
RECORD = os.path.join(ROOT, "skills", "context", "context-record.py")
PRINT = os.path.join(ROOT, "skills", "context", "context-print.py")


class AnswerNoteTest(S5Base):
    def record(self, *args):
        env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW")}
        env["HOME"] = self.tmp.name
        return subprocess.run([sys.executable, RECORD, *args, "--run", self.run_dir], capture_output=True,
                              text=True, env=env, cwd=self.tmp.name)

    def test_a_note_on_an_answer(self):
        """Scenario: A note on an answer
        Fails when: the type `answer` holds no field `note`, so `context-record add answer --note`
        is refused, or `context-record check` finds the answer with a note and no why, or the
        replayed answer does not hold the note.
        """
        q = self.question(recommended="A")
        note = "Keep A, the wombats like it."
        done = self.record("add", "answer", "--by", "owner", "--about", q, "--choice", "A", "--note", note,
                           "--quote", note)
        self.assertEqual(done.returncode, 0, done.stderr)
        check = self.record("check")
        self.assertEqual((check.returncode, check.stdout), (0, ""), check.stderr)
        answers = self.state().named[q]["answer"]
        self.assertEqual(len(answers), 1, answers)
        self.assertEqual(answers[0]["body"].get("note"), note)
        self.assertNotIn("why", answers[0]["body"])

    def test_a_note_meets_the_need_of_a_why(self):
        """Scenario: A note meets the need of a why
        Fails when: an owner answer that picks a label other than the recommended one and holds a
        note and no why is listed as needing a why, or the question stays open.
        """
        q = self.question(recommended="A")
        self.add("answer", {"choice": "B", "note": "B reads better.", "quote": "B reads better."},
                 by="owner", about=[q])
        state = self.state()
        self.assertEqual(state.open_questions, [])
        self.assertEqual(state.needs_why, [])


# Fix round 2 of context-reconcile (verify findings F40 and F46; the owner's answer q116: an optional
# `doubt` field on the answer type, as on a decision): requirement "An answer of the agent keeps its
# doubt apart from the owner's note" of the delta spec context-log. Assumption: "a log holds an answer
# by `agent` with a `doubt`" is written by `context-record add answer --doubt`, since the requirement
# makes `doubt` a field of the type `answer`, as `note` is written by `--note` above. (`check` reads a
# field the type does not list without a finding, so a line written by hand would not show the missing
# field.)
class AgentAnswerDoubtTest(S5Base):
    DOUBT = "A flood may cover the stone."
    record = AnswerNoteTest.record

    def test_a_doubt_on_an_answer_of_the_agent(self):
        """Scenario: A doubt on an answer of the agent
        Fails when: the type `answer` holds no field `doubt`, so `context-record add answer --doubt`
        is refused, or `context-record check` on the log with that answer by `agent` and no `note`
        does not exit 0 with nothing printed, or the replayed answer does not hold the doubt, or holds
        it as a `note`, or `context-print decisions` on that log does not exit 0, does not show the
        question with `A` as its decision, or shows a `**Note:**` line in its block (the doubt as a
        note of the owner).
        """
        # Fix round 3 (verify finding F59): the test runs the whole THEN, the print included; the
        # question takes the scope `product` so that the print shows it under Product design.
        ask = "Which mark keeps the tally?"
        q = self.question(ask=ask, recommended="A", scope="product")
        done = self.record("add", "answer", "--by", "agent", "--about", q, "--choice", "A", "--doubt", self.DOUBT)
        self.assertEqual(done.returncode, 0, done.stderr)
        check = self.record("check")
        self.assertEqual((check.returncode, check.stdout), (0, ""), check.stderr)
        answers = self.state().named[q]["answer"]
        self.assertEqual(len(answers), 1, answers)
        self.assertEqual(answers[0]["body"].get("doubt"), self.DOUBT)
        self.assertNotIn("note", answers[0]["body"])
        printed = self.print_decisions()
        self.assertEqual(printed.returncode, 0, printed.stderr)
        lines = printed.stdout.splitlines()
        start = lines.index("## Product design") + 1
        end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
        section = lines[start:end]
        self.assertIn("### " + ask, section, printed.stdout)
        begin = section.index("### " + ask) + 1
        block = section[begin:next((i for i in range(begin, len(section)) if section[i].startswith("#")),
                                   len(section))]
        self.assertIn("> A", block, printed.stdout)
        self.assertEqual([ln for ln in block if ln.startswith("**Note:**")], [], printed.stdout)

    def print_decisions(self):
        env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW")}
        env["HOME"] = self.tmp.name
        return subprocess.run([sys.executable, PRINT, "decisions", "--run", self.run_dir], capture_output=True,
                              text=True, env=env, cwd=self.tmp.name)



# Slice S4 of message-tool (appended): the record type `stage` in the core. Expected values come from the
# delta spec context-log of the change (The stage of a run is a record of its own type; A stage record is
# no event) and from the block The stage record of its interface sheet.
# Assumptions:
# - The replayed state is read through its public print, `context-print resume`: the interface sheet names
#   no attribute of the state for the stage, and the resume print shows the stage of the run. A run whose
#   only stage names are `Facts` and then `Product design` shows the stage by a line that holds
#   `Product design`, and no line of its print holds `Facts`.
# - A `stage` record of the scenario A stage record after a started event is written by
#   `context-record add stage`, with no `--session` and no CLAUDE_CODE_SESSION_ID, at a later time than the
#   `started` event.
CONTEXT_DIR = os.path.join(ROOT, "skills", "context")
RECORD_SCRIPT = os.path.join(CONTEXT_DIR, "context-record.py")
PRINT_SCRIPT = os.path.join(CONTEXT_DIR, "context-print.py")
STAGE_SESSION = "s4-stage-session"


def envelope(ident, at, phase, type_name, body):
    """One record of a log, in the envelope that `append` writes."""
    return {"v": 1, "id": ident, "at": at, "run": "my-run", "phase": phase, "type": type_name, "type_v": 1,
            "by": "agent", "source": "tool:context-record", "about": [], "body": body}


class StageCommandBase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "project", "my-run")
        os.makedirs(self.run_dir)

    def script(self, path, *args, now=None):
        env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW")}
        env["HOME"] = self.tmp.name
        if now:
            env["CONTEXT_NOW"] = now
        return subprocess.run([sys.executable, path, *args, "--run", self.run_dir], capture_output=True,
                              text=True, env=env, cwd=self.tmp.name)

    def write_log(self, records):
        with open(os.path.join(self.run_dir, "log.jsonl"), "w", encoding="utf-8") as f:
            for record in records:
                f.write(json.dumps(record) + "\n")


class NewestStageTest(StageCommandBase):
    def test_the_newest_stage_is_the_stage_of_the_run(self):
        # Scenario: The newest stage is the stage of the run
        # Fails when: the replayed state of a log that holds a `stage` record `Facts` and a later one
        # `Product design` gives `Facts` as the stage of the run, or no stage at all.
        self.write_log([
            envelope("r-aaaaaaaaaaab", "2026-03-01T10:00:00Z", "none", "event", {"kind": "started", "step": "idea"}),
            envelope("r-aaaaaaaaaaac", "2026-03-01T10:01:00Z", "idea", "stage", {"name": "Facts"}),
            envelope("r-aaaaaaaaaaad", "2026-03-01T10:02:00Z", "idea", "stage", {"name": "Product design"}),
        ])
        done = self.script(PRINT_SCRIPT, "resume")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len([ln for ln in done.stdout.splitlines() if "Product design" in ln]), 1, done.stdout)
        self.assertNotIn("Facts", done.stdout)


# Fix round 3 after verify (F84): the replay of the core gives the stage of a run. Expected values come from
# the block The stage record of the interface sheet: the state that `context_core.replay(records)` returns
# holds the list `stages`, the ids of the `stage` records in log order; the record of the last id is the
# stage of the run; a log with no `stage` record gives an empty list.
# Assumption: the record of an id is found in the records that `context_core.read` gives, as the state
# holds ids and no records.
class ReplayedStagesTest(StageCommandBase):
    def setUp(self):
        super().setUp()
        import context_core
        self.core = context_core

    def replayed(self, records):
        self.write_log(records)
        read, problems = self.core.read(self.run_dir)
        self.assertEqual(problems, [])
        return read, self.core.replay(read)

    def test_the_replay_lists_the_stage_records_and_the_last_is_the_stage_of_the_run(self):
        # Scenario: The newest stage is the stage of the run
        # Fails when: the replayed state holds no list `stages`, or the list does not hold the ids of the
        # `stage` records `Facts` and then `Product design` in log order, so the last id is not the record of
        # the stage `Product design`.
        read, state = self.replayed([
            envelope("r-aaaaaaaaaaab", "2026-03-01T10:00:00Z", "none", "event", {"kind": "started", "step": "idea"}),
            envelope("r-aaaaaaaaaaac", "2026-03-01T10:01:00Z", "idea", "stage", {"name": "Facts"}),
            envelope("r-aaaaaaaaaaad", "2026-03-01T10:02:00Z", "idea", "stage", {"name": "Product design"}),
        ])
        stages = getattr(state, "stages", None)
        self.assertEqual(stages, ["r-aaaaaaaaaaac", "r-aaaaaaaaaaad"])
        by_id = {record["id"]: record for record in read}
        self.assertEqual(by_id[stages[-1]]["body"]["name"], "Product design")

    def test_the_replay_of_a_log_with_no_stage_record_gives_an_empty_list_of_stages(self):
        # Scenario: The newest stage is the stage of the run
        # Fails when: the replay of a log that holds no `stage` record gives no list `stages`, or a list that
        # is not empty, in place of an empty list.
        _, state = self.replayed([
            envelope("r-aaaaaaaaaaab", "2026-03-01T10:00:00Z", "none", "event", {"kind": "started", "step": "idea"}),
        ])
        self.assertEqual(getattr(state, "stages", None), [])


class StageIsNoEventTest(StageCommandBase):
    def setUp(self):
        super().setUp()
        import context_core
        self.core = context_core
        context_core.append(self.run_dir, "event", {"kind": "started", "step": "idea", "session": STAGE_SESSION},
                            by="tool", at="2026-03-01T10:00:00Z")
        self.added = self.script(RECORD_SCRIPT, "add", "stage", "--name", "Facts", now="2026-03-01T11:00:00Z")

    def test_the_run_of_the_session_is_still_found_after_a_stage_record(self):
        # Scenario: A stage record after a started event
        # Fails when: a `stage` record with no session, written after the `started` event of a session,
        # is refused, or takes the place of that event as the newest record of the run, so that the run of
        # the session is no longer found from the log.
        self.assertEqual(self.added.returncode, 0, self.added.stdout + self.added.stderr)
        self.assertEqual(self.core.run_of_session([self.run_dir], STAGE_SESSION), self.run_dir)

    def test_the_resume_print_shows_the_started_event_as_the_last_event(self):
        # Scenario: A stage record after a started event
        # Fails when: the `stage` record is refused, or the resume print shows it, or nothing, as the last
        # event in place of the `started` event.
        self.assertEqual(self.added.returncode, 0, self.added.stdout + self.added.stderr)
        done = self.script(PRINT_SCRIPT, "resume")
        self.assertEqual(done.returncode, 0, done.stderr)
        last = [ln for ln in done.stdout.splitlines() if ln.startswith("Last event:")]
        self.assertEqual(len(last), 1, done.stdout)
        self.assertIn("started", last[0])


# Fix round 3 of writing-for-owner, finding F83: an empty object in an optional field.
# The base spec context-log, Requirement "A record is checked against its type", says that an append
# checks each value against its type file. An empty object is no string and no list: the append refuses
# it in every field but `tests` of a question, whose answers check refuses it and names the four tests.
# Assumption: the refusal names the field and the words "must be a string" or "must be a list", as the
# core said before the change.
F83_DECISION = {"ask": "Where does the key live?", "choice": DECISION_CHOICES, "pick": "A", "reason": "r"}
F83_TESTS = {"new": "no", "shape": "no", "weight": "no", "fork": "no"}


class EmptyObjectInAnOptionalFieldTest(S3Base):
    def test_empty_object_in_doubt_of_a_decision_is_refused(self):
        """Scenario: A value that is not allowed is refused (context-log, A record is checked against its type)
        Fails when: a decision whose optional string field doubt is {} is written into the log as {}"""
        before = self.seed()
        message = self.refused("decision", dict(F83_DECISION, doubt={}))
        self.assertIn("doubt must be a string", message)
        self.assertEqual(self.log_bytes(), before)

    def test_empty_object_in_scope_of_a_decision_is_refused(self):
        """Scenario: A value that is not allowed is refused (context-log, A record is checked against its type)
        Fails when: a decision whose optional field scope, a string with allowed values, is {} is written"""
        before = self.seed()
        message = self.refused("decision", dict(F83_DECISION, scope={}))
        self.assertIn("scope must be a string", message)
        self.assertEqual(self.log_bytes(), before)

    def test_empty_object_in_evidence_of_a_decision_is_refused(self):
        """Scenario: A value that is not allowed is refused (context-log, A record is checked against its type)
        Fails when: a decision whose optional list field evidence is {} is written into the log as {}"""
        before = self.seed()
        message = self.refused("decision", dict(F83_DECISION, evidence={}))
        self.assertIn("evidence must be a list", message)
        self.assertEqual(self.log_bytes(), before)

    def test_empty_object_in_stakes_of_a_question_is_refused(self):
        """Scenario: A value that is not allowed is refused (context-log, A record is checked against its type)
        Fails when: a question whose optional string field stakes is {} is written into the log as {}"""
        before = self.seed()
        message = self.refused("question", dict(QUESTION, tests=F83_TESTS, stakes={}))
        self.assertIn("stakes must be a string", message)
        self.assertEqual(self.log_bytes(), before)

    def test_empty_string_in_doubt_of_a_decision_stays_absent_guard(self):
        """guard: the other side of the edge; an empty string stays absent, as REFERENCE.md lists.
        Scenario: A value that is not allowed is refused (context-log, A record is checked against its type)
        Fails when: the fix refuses an empty string in an optional field, which counts as absent"""
        import context_core
        record = context_core.append(self.run_dir, "decision", dict(F83_DECISION, doubt=""), by="agent")
        self.assertEqual(json.loads(self.log_bytes().splitlines()[-1])["id"], record["id"])

    def test_empty_tests_object_of_a_question_names_the_four_tests_guard(self):
        """guard: the field the fix leaves out; an empty tests object stays refused by its answers check.
        Scenario: Fewer than four answers are refused (context-record, A question takes the four tests and a part for each yes)
        Fails when: a question whose tests is {} is written, or its refusal names no test"""
        import context_core
        before = self.seed()
        # The newest version, as context-record add question passes it; with no version the core takes
        # the older form that a question with no answers fills.
        newest = context_core.types()["question"]["version"]
        message = self.refused("question", dict(QUESTION, tests={}), version=newest)
        for key in ("new", "shape", "weight", "fork"):
            self.assertIn(key, message)
        self.assertEqual(self.log_bytes(), before)


if __name__ == "__main__":
    unittest.main()
