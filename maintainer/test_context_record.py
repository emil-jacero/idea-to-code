"""Tests of skills/context/context-record.py (slice S1 of context-core), run as a subprocess.

Expected values come from the spec context-record and context-log.
Assumptions: `--idea` is a bare flag that sets the boolean field `idea` to true; with no
CLAUDE_CODE_SESSION_ID the source is `tool:context-record`; the script is named
`context-record.py` (hyphen), as task 1.3 gives it.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "context", "context-record.py")
ENVELOPE = {"v", "id", "at", "run", "phase", "type", "type_v", "by", "source", "about", "body"}


class AddWantTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "my-run")
        os.makedirs(self.run_dir)

    def command(self, *args):
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_SESSION_ID"}
        env["HOME"] = self.tmp.name
        return subprocess.run([sys.executable, SCRIPT, *args, "--run", self.run_dir],
                              capture_output=True, text=True, env=env, cwd=self.tmp.name)

    def log_lines(self):
        with open(os.path.join(self.run_dir, "log.jsonl"), encoding="utf-8") as f:
            return [json.loads(x) for x in f.read().splitlines()]

    def test_want_is_added_and_its_id_is_printed(self):
        done = self.command("add", "want", "--text", "Keep wombats", "--idea")
        self.assertEqual(done.returncode, 0, done.stderr)
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1)
        self.assertRegex(printed[0], r"^r-[a-z2-7]{12}$")
        lines = self.log_lines()
        self.assertEqual(len(lines), 1)
        self.assertEqual(lines[0]["id"], printed[0])

    def test_done_when_add_want_idea_writes_one_line_with_the_whole_envelope(self):
        done = self.command("add", "want", "--text", "Keep wombats", "--idea")
        self.assertEqual(done.returncode, 0, done.stderr)
        with open(os.path.join(self.run_dir, "log.jsonl"), encoding="utf-8") as f:
            raw = f.read().splitlines()
        self.assertEqual(len(raw), 1)
        line = json.loads(raw[0])
        self.assertEqual(set(line), ENVELOPE)
        self.assertEqual(line["v"], 1)
        self.assertEqual(line["type"], "want")
        self.assertEqual(line["by"], "agent")
        self.assertEqual(line["source"], "tool:context-record")
        self.assertEqual(line["about"], [])
        self.assertEqual(line["run"], "my-run")
        self.assertEqual(line["body"], {"text": "Keep wombats", "idea": True})


# S3 tests (appended)
CLAIM_BODY = {"claim": "The gate runs first", "mark": "true", "source": "skills/x.py:3", "read_at": "abc1234"}
MISSING_ID = "r-aaaaaaaaaaaa"
ID_LINE = re.compile(r"^r-[a-z2-7]{12}$")


class S3Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "project", "my-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")

    def command(self, *args, env=None, stdin=None, run=True, unset=("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW")):
        full = {k: v for k, v in os.environ.items() if k not in unset}
        full["HOME"] = self.tmp.name
        full.update(env or {})
        argv = [sys.executable, SCRIPT, *args] + (["--run", self.run_dir] if run else [])
        return subprocess.run(argv, capture_output=True, text=True, env=full, cwd=self.tmp.name, input=stdin)

    def log_bytes(self):
        if not os.path.exists(self.log):
            return None
        with open(self.log, "rb") as f:
            return f.read()

    def records(self):
        data = self.log_bytes() or b""
        return [json.loads(x) for x in data.decode("utf-8").splitlines()]

    def add_ok(self, *args, **kw):
        done = self.command("add", *args, **kw)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def seed(self):
        self.add_ok("want", "--text", "seed")
        return self.log_bytes()


class WrongCallTest(S3Base):
    def test_unknown_subcommand_guard(self):
        # guard: S1 already answers exit 2 for a subcommand it does not know.
        done = self.command("frobnicate")
        self.assertEqual(done.returncode, 2)
        self.assertIsNone(self.log_bytes())

    def test_no_run_folder_guard(self):
        # guard: S1 already answers exit 2 and names the folder.
        gone = os.path.join(self.tmp.name, "no-such-run")
        done = subprocess.run([sys.executable, SCRIPT, "add", "want", "--text", "x", "--run", gone],
                              capture_output=True, text=True, cwd=self.tmp.name)
        self.assertEqual(done.returncode, 2)
        self.assertIn(gone, done.stderr)

    def test_unknown_type_is_a_wrong_call_guard(self):
        # guard: S1 already answers exit 2 and names the type.
        done = self.command("add", "wombat", "--text", "x")
        self.assertEqual(done.returncode, 2)
        self.assertIn("wombat", done.stderr)
        self.assertIsNone(self.log_bytes())

    def test_unknown_field_is_a_wrong_call_guard(self):
        # guard: S1 already answers exit 2 and names the option.
        before = self.seed()
        done = self.command("add", "want", "--text", "x", "--wombat", "y")
        self.assertEqual(done.returncode, 2)
        self.assertIn("--wombat", done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_bad_source_form(self):
        before = self.seed()
        for bad in ("nocolon", "bogus:ref"):
            done = self.command("add", "want", "--text", "x", "--source", bad)
            self.assertEqual(done.returncode, 2, bad)
        self.assertEqual(self.log_bytes(), before)
        self.add_ok("want", "--text", "y", "--source", "chat:s1")
        self.assertEqual(self.records()[-1]["source"], "chat:s1")

    def test_options_and_a_body_file_together_are_a_wrong_call(self):
        before = self.seed()
        self.add_ok("want", "--body-file", "-", stdin='{"text": "control"}')  # control: alone it works
        before = self.log_bytes()
        done = self.command("add", "want", "--text", "x", "--body-file", "-", stdin='{"text": "y"}')
        self.assertEqual(done.returncode, 2)
        self.assertEqual(self.log_bytes(), before)

    def test_body_file_that_is_not_an_object_or_is_missing(self):
        self.add_ok("want", "--body-file", "-", stdin='{"text": "control"}')  # control: an object works
        before = self.log_bytes()
        done = self.command("add", "want", "--body-file", "-", stdin='["text", "x"]')
        self.assertEqual(done.returncode, 2)
        done = self.command("add", "want", "--body-file", os.path.join(self.tmp.name, "nothing.json"))
        self.assertEqual(done.returncode, 2)
        self.assertEqual(self.log_bytes(), before)


class RefusalTest(S3Base):
    def test_refusal_leaves_the_files_unchanged(self):
        before = self.seed()
        done = self.command("add", "want")
        self.assertEqual(done.returncode, 1)
        self.assertIn("text", done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_value_that_is_not_allowed_is_refused_and_the_log_is_unchanged(self):
        # Done when: a value that is not allowed, exit 1, no change to the log.
        before = self.seed()
        bad_claim = dict(CLAIM_BODY, mark="maybe")
        done = self.command("add", "claim", "--body-file", "-", stdin=json.dumps(bad_claim))
        self.assertEqual(done.returncode, 1)
        self.assertIn("mark", done.stderr)
        done = self.command("add", "event", "--kind", "bogus")
        self.assertEqual(done.returncode, 1)
        self.assertIn("kind", done.stderr)
        done = self.command("add", "critical", "--behaviour", "b", "--criterion", "fame", "--why", "w")
        self.assertEqual(done.returncode, 1)
        self.assertIn("criterion", done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_missing_required_field_of_each_type_is_refused(self):
        # Done when: a record with a missing field is refused with exit 1 and no change.
        before = self.seed()
        cases = [("like", [], "text"), ("correction", [], "text"), ("critical", ["--behaviour", "b"], "criterion"),
                 ("event", [], "kind"), ("status", [], "state")]
        for type_name, args, field in cases:
            done = self.command("add", type_name, *args)
            self.assertEqual(done.returncode, 1, type_name)
            self.assertIn(field, done.stderr, type_name)
        done = self.command("add", "claim", "--body-file", "-", stdin=json.dumps({"claim": "no mark"}))
        self.assertEqual(done.returncode, 1)
        self.assertIn("mark", done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_record_by_owner_needs_a_quote(self):
        before = self.seed()
        done = self.command("add", "want", "--text", "x", "--by", "owner")
        self.assertEqual(done.returncode, 1)
        self.assertIn("quote", done.stderr)
        self.assertEqual(self.log_bytes(), before)
        self.add_ok("want", "--text", "x", "--by", "owner", "--quote", "as the owner said it")
        record = self.records()[-1]
        self.assertEqual(record["by"], "owner")
        self.assertEqual(record["body"]["quote"], "as the owner said it")

    def test_stopped_event_needs_a_note(self):
        before = self.seed()
        done = self.command("add", "event", "--kind", "stopped")
        self.assertEqual(done.returncode, 1)
        self.assertIn("note", done.stderr)
        self.assertEqual(self.log_bytes(), before)
        self.add_ok("event", "--kind", "stopped", "--note", "waits for the owner")
        self.add_ok("event", "--kind", "ended")

    def test_about_id_that_names_no_record(self):
        before = self.seed()
        done = self.command("add", "claim", "--about", MISSING_ID, "--body-file", "-",
                            stdin=json.dumps(CLAIM_BODY))
        self.assertEqual(done.returncode, 1)
        self.assertIn(MISSING_ID, done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_a_status_that_names_no_record_and_no_part_is_refused_guard(self):
        # guard: spec context-log, A status that names no record and no part is refused.
        before = self.seed()
        done = self.command("add", "status", "--state", "sent")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("names no record and no part", done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_command_refuses_a_state_the_type_lacks(self):
        mark = self.add_ok("critical", "--behaviour", "Lost writes", "--criterion", "lost-data", "--why", "w")
        want = self.add_ok("want", "--text", "w")
        before = self.log_bytes()
        done = self.command("add", "status", "--state", "fixed", "--about", mark)
        self.assertEqual(done.returncode, 1)
        self.assertIn("dropped", done.stderr)
        done = self.command("add", "status", "--state", "fixed", "--about", want)
        self.assertEqual(done.returncode, 1)
        self.assertEqual(self.log_bytes(), before)
        self.add_ok("status", "--state", "dropped", "--about", mark)


class AddTest(S3Base):
    def test_each_simple_type_is_added(self):
        ids = [
            self.add_ok("want", "--text", "w"),
            self.add_ok("like", "--text", "l"),
            self.add_ok("correction", "--text", "c", "--of", "skills/x.py"),
            self.add_ok("claim", "--body-file", "-", stdin=json.dumps(CLAIM_BODY)),
            self.add_ok("critical", "--behaviour", "Lost writes", "--criterion", "lost-data", "--why", "w"),
            self.add_ok("event", "--kind", "started", "--step", "idea"),
        ]
        ids.append(self.add_ok("status", "--state", "dropped", "--about", ids[4]))
        for printed in ids:
            self.assertRegex(printed, ID_LINE)
        records = self.records()
        self.assertEqual([r["type"] for r in records],
                         ["want", "like", "correction", "claim", "critical", "event", "status"])
        self.assertEqual([r["id"] for r in records], ids)
        self.assertEqual(records[3]["body"], CLAIM_BODY)
        self.assertEqual(records[6]["about"], [ids[4]])
        self.assertEqual(records[6]["body"]["state"], "dropped")

    def test_list_field_takes_the_option_again(self):
        self.add_ok("like", "--text", "t", "--applies-to", "skills/a", "--applies-to", "build")
        self.assertEqual(self.records()[0]["body"], {"text": "t", "applies_to": ["skills/a", "build"]})

    def test_body_file_gives_the_body(self):
        body = {"text": "it's $(rm x) `y` \"z\" ; | & * \\n done", "idea": True}
        self.add_ok("want", "--body-file", "-", stdin=json.dumps(body))
        self.assertEqual(self.records()[0]["body"], body)
        path = os.path.join(self.tmp.name, "body.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"text": "from a file"}, f)
        self.add_ok("want", "--body-file", path)
        self.assertEqual(self.records()[1]["body"], {"text": "from a file"})

    def test_phase_defaults_to_the_step_of_the_newest_started_event(self):
        self.add_ok("want", "--text", "before any start")
        self.assertEqual(self.records()[-1]["phase"], "none")
        self.add_ok("event", "--kind", "started", "--step", "idea", env={"CONTEXT_NOW": "2026-03-01T10:00:00Z"})
        self.add_ok("event", "--kind", "started", "--step", "build", env={"CONTEXT_NOW": "2026-03-01T11:00:00Z"})
        self.add_ok("want", "--text", "after the start")
        self.assertEqual(self.records()[-1]["phase"], "build")
        self.add_ok("want", "--text", "given", "--phase", "ship")
        self.assertEqual(self.records()[-1]["phase"], "ship")

    def test_source_defaults_from_the_session(self):
        self.add_ok("want", "--text", "with a session", env={"CLAUDE_CODE_SESSION_ID": "s1"})
        self.assertEqual(self.records()[-1]["source"], "chat:s1")
        self.add_ok("want", "--text", "with none")
        self.assertEqual(self.records()[-1]["source"], "tool:context-record")


# S4 tests (appended)
# Assumptions: the group option of a question and a decision is `--choice`, the body key is `choice`
# (a list of objects with `label`, `pro`, `con`), as docs/design/context-system.md names it; the
# answer written by `add answer` takes `--choice <label>` as a plain string.
# The four answers of a question, each no (writing-for-owner, task 1.6): `add question` needs the four tests.
FOUR_NO = ["--test", "new=no", "--test", "shape=no", "--test", "weight=no", "--test", "fork=no"]
Q_ARGS = ["--ask", "Where does the key live?", "--background", "b", *FOUR_NO]
TWO = ["--choice", "A key in the service config", "--pro", "p1", "--con", "c1",
       "--choice", "A constant in the code", "--pro", "p2", "--con", "c2"]
TWO_BODY = [{"label": "A key in the service config", "pro": "p1", "con": "c1"},
            {"label": "A constant in the code", "pro": "p2", "con": "c2"}]
D_ARGS = ["--ask", "Which store?", "--choice", "File", "--con", "slow", "--choice", "Database", "--con", "heavy",
          "--pick", "File", "--reason", "it is enough"]


class S4Test(S3Base):
    def test_a_question_with_a_group_of_choices(self):
        """Scenario: A question with a group of choices
        Fails when: a question with the ask, the background, the four answers and two choices, each with its
        pro and its con, is refused, or its body does not hold the two choices with their label, pro and con.
        """
        self.add_ok("question", "--ask", "Where does the key live?", "--background", "b", *FOUR_NO, *TWO)
        record = self.records()[-1]
        self.assertEqual(record["type"], "question")
        self.assertEqual(record["body"]["ask"], "Where does the key live?")
        self.assertEqual(record["body"]["background"], "b")
        self.assertEqual(record["body"]["choice"], TWO_BODY)

    def test_a_choice_with_no_label(self):
        self.add_ok("question", *Q_ARGS, *TWO)  # control: with labels it works
        before = self.log_bytes()
        done = self.command("add", "question", "--ask", "Another ask?", "--background", "b", *FOUR_NO,
                            "--pro", "p", "--choice", "X", "--con", "c")
        self.assertEqual(done.returncode, 2)
        self.assertEqual(self.log_bytes(), before)

    def test_a_recommended_label_that_is_no_choice(self):
        self.add_ok("question", *Q_ARGS, *TWO, "--recommended", "A constant in the code")  # control
        before = self.log_bytes()
        done = self.command("add", "question", "--ask", "Another ask?", "--background", "b", *TWO, *FOUR_NO,
                            "--recommended", "A label nobody has")
        self.assertEqual(done.returncode, 1)
        self.assertIn("A label nobody has", done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_a_pick_that_is_no_choice(self):
        self.add_ok("decision", *D_ARGS)  # control: a pick that is a label works
        before = self.log_bytes()
        done = self.command("add", "decision", "--ask", "Which store?", "--choice", "File", "--con", "slow",
                            "--choice", "Database", "--con", "heavy", "--pick", "Nothing", "--reason", "r")
        self.assertEqual(done.returncode, 1)
        self.assertEqual(self.log_bytes(), before)

    def test_a_text_question_needs_no_choices(self):
        """Scenario: A text question needs no choices
        Fails when: a question of the kind text with the four answers and no choice exits other than 0, as if
        the four answers or a choice were missing.
        """
        done = self.command("add", "question", "--ask", "Where does the key live?", "--background", "b",
                            "--kind", "text", *FOUR_NO)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertRegex(done.stdout.strip(), ID_LINE)
        self.assertEqual(self.records()[-1]["body"]["kind"], "text")

    def test_a_question_that_is_not_text_needs_choices_and_its_ask_and_background(self):
        self.add_ok("question", *Q_ARGS, "--kind", "text")  # control
        before = self.log_bytes()
        for args, field in ((["--ask", "Q?", "--background", "b"], "choice"),
                            (["--background", "b", *TWO], "ask"),
                            (["--ask", "Q?", *TWO], "background")):
            done = self.command("add", "question", *args, *FOUR_NO)
            self.assertEqual(done.returncode, 1, field)
            self.assertIn(field, done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_the_links_add_to_about(self):
        want = self.add_ok("want", "--text", "w")
        first = self.add_ok("question", *Q_ARGS, *TWO)
        second = self.add_ok("question", "--ask", "A different ask?", "--background", "b", *TWO, *FOUR_NO,
                             "--opened-by", want, "--replaces", first)
        record = self.records()[-1]
        self.assertEqual(record["id"], second)
        self.assertEqual(sorted(record["about"]), sorted([want, first]))
        self.assertEqual(len(record["about"]), 2)
        self.assertEqual(record["body"]["opened_by"], want)
        self.assertEqual(record["body"]["replaces"], first)

    def test_a_decision_of_the_agent_is_recorded(self):
        done = self.command("add", "decision", *D_ARGS)
        self.assertEqual(done.returncode, 0, done.stderr)
        record = self.records()[-1]
        self.assertEqual(record["id"], done.stdout.strip())
        self.assertEqual(record["type"], "decision")
        self.assertEqual(record["by"], "agent")
        self.assertEqual(record["body"]["choice"], [{"label": "File", "con": "slow"},
                                                    {"label": "Database", "con": "heavy"}])
        self.assertEqual(record["body"]["pick"], "File")
        self.assertEqual(record["body"]["reason"], "it is enough")

    def test_done_when_a_question_an_answer_and_a_decision_are_written_by_command_lines(self):
        question = self.add_ok("question", *Q_ARGS, *TWO)
        answer = self.add_ok("answer", "--choice", "A constant in the code", "--about", question)
        decision = self.add_ok("decision", *D_ARGS)
        records = self.records()
        self.assertEqual([r["type"] for r in records], ["question", "answer", "decision"])
        self.assertEqual([r["id"] for r in records], [question, answer, decision])
        self.assertEqual(records[0]["body"]["choice"], TWO_BODY)
        self.assertEqual(records[1]["about"], [question])
        self.assertEqual(records[1]["body"]["choice"], "A constant in the code")


# S5 tests (appended)
class DuplicateQuestionTest(S3Base):
    def test_a_second_open_question_with_the_same_first_line_is_refused(self):
        first = self.add_ok("question", *Q_ARGS, *TWO)
        before = self.log_bytes()
        done = self.command("add", "question", "--ask", "  **where   DOES the key live**  ",
                            "--background", "other", *TWO, *FOUR_NO)
        self.assertEqual(done.returncode, 1)
        self.assertIn(first, done.stderr)
        self.assertEqual(self.log_bytes(), before)


# S6 tests (appended)
# Assumptions: an owner answer always carries --quote (the S3 rule for a record by owner), so the
# tests give it where the scenario does not say; the line "needs a why" is found on either output
# stream, as a line of its own that holds the words "why"; the state of a question is read with
# context_core.replay from the log the command wrote.
sys.path.insert(0, os.path.join(ROOT, "skills", "context"))
import context_core  # noqa: E402

LABEL_A = "A key in the service config"
LABEL_B = "A constant in the code"


class S6Base(S3Base):
    def ask(self, *extra, ask="Where does the key live?"):
        return self.add_ok("question", "--ask", ask, "--background", "b", *TWO, *FOUR_NO, *extra)

    def state(self):
        return context_core.replay(self.records())

    def answer(self, question, *args, **kw):
        return self.command("answer", question, *args, **kw)


class AnswerTest(S6Base):
    def test_a_chat_answer_settles_a_question(self):
        q = self.ask()
        done = self.answer(q, "--by", "owner", "--choice", LABEL_B, "--why", "it is simpler",
                           "--quote", "the constant, it is simpler")
        self.assertEqual(done.returncode, 0, done.stderr)
        printed = done.stdout.strip()
        self.assertRegex(printed, ID_LINE)
        record = self.records()[-1]
        self.assertEqual(record["id"], printed)
        self.assertEqual(record["type"], "answer")
        self.assertEqual(record["by"], "owner")
        self.assertEqual(record["about"], [q])
        self.assertEqual(record["body"]["choice"], LABEL_B)
        self.assertEqual(record["body"]["why"], "it is simpler")
        self.assertEqual(record["body"]["quote"], "the constant, it is simpler")
        self.assertNotIn(q, self.state().open_questions)

    def test_a_letter_picks_a_label(self):
        q = self.ask()
        self.assertEqual(self.answer(q, "--by", "owner", "--choice", "b", "--why", "w", "--quote", "b").returncode, 0)
        self.assertEqual(self.records()[-1]["body"]["choice"], LABEL_B)
        q2 = self.ask(ask="Which other place?")
        done = self.answer(q2, "--by", "agent", "--choice", "a")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.records()[-1]["body"]["choice"], LABEL_A)

    def test_own_words_answer_a_question(self):
        q = self.ask()
        done = self.answer(q, "--by", "owner", "--other", "something else", "--quote", "something else")
        self.assertEqual(done.returncode, 0, done.stderr)
        body = self.records()[-1]["body"]
        self.assertEqual(body["other"], "something else")
        self.assertNotIn("choice", body)
        self.assertNotIn(q, self.state().open_questions)

    def test_a_pick_of_another_label_with_no_why_is_written_and_flagged(self):
        q = self.ask("--recommended", LABEL_A)
        done = self.answer(q, "--by", "owner", "--choice", LABEL_B, "--quote", "the constant")
        self.assertEqual(done.returncode, 0, done.stderr)
        new_id = self.records()[-1]["id"]
        lines = (done.stdout + done.stderr).splitlines()
        self.assertIn(new_id, done.stdout.splitlines())
        notes = [x for x in lines if x.strip() != new_id and "why" in x.lower()]
        self.assertEqual(len(notes), 1, lines)
        self.assertIn(q, self.state().needs_why)
        self.assertNotIn(q, self.state().open_questions)
        later = self.answer(q, "--by", "owner", "--choice", LABEL_B, "--why", "it is simpler",
                            "--quote", "the constant, it is simpler")
        self.assertEqual(later.returncode, 0, later.stderr)
        self.assertNotIn(q, self.state().needs_why)

    def test_the_recommended_label_with_no_why_needs_no_why_guard(self):
        # guard: the scenario holds only for a label other than the recommended one.
        q = self.ask("--recommended", LABEL_A)
        done = self.answer(q, "--by", "owner", "--choice", LABEL_A, "--quote", "the key")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("why", (done.stdout + done.stderr).replace(self.records()[-1]["id"], "").lower())
        self.assertNotIn(q, self.state().needs_why)

    def test_both_or_neither_of_choice_and_other_is_refused(self):
        q = self.ask()
        before = self.log_bytes()
        both = self.answer(q, "--by", "agent", "--choice", LABEL_A, "--other", "words")
        neither = self.answer(q, "--by", "agent")
        self.assertEqual(both.returncode, 1, both.stderr)
        self.assertEqual(neither.returncode, 1, neither.stderr)
        for done in (both, neither):
            self.assertIn("--other", done.stderr)
            self.assertIn("--choice", done.stderr)
        self.assertEqual(self.log_bytes(), before)
        self.assertEqual(self.answer(q, "--by", "agent", "--choice", LABEL_A).returncode, 0)  # control

    def test_a_label_that_is_not_the_questions_is_refused_with_the_labels_listed(self):
        q = self.ask()
        before = self.log_bytes()
        for bad in ("A label nobody has", "c", "z"):
            done = self.answer(q, "--by", "agent", "--choice", bad)
            self.assertEqual(done.returncode, 1, (bad, done.stderr))
            self.assertIn(LABEL_A, done.stderr)
            self.assertIn(LABEL_B, done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_a_settled_dropped_or_replaced_question_is_refused(self):
        answered = self.ask(ask="First ask?")
        self.assertEqual(self.answer(answered, "--by", "agent", "--choice", "a").returncode, 0)
        dropped = self.ask(ask="Second ask?")
        self.add_ok("status", "--state", "dropped", "--about", dropped)
        old = self.ask(ask="Third ask?")
        self.add_ok("question", "--ask", "Third ask, reworded?", "--background", "b", *TWO, *FOUR_NO,
                    "--replaces", old)
        before = self.log_bytes()
        for target in (answered, dropped, old):
            done = self.answer(target, "--by", "agent", "--choice", "a")
            self.assertEqual(done.returncode, 1, (target, done.stderr))
            self.assertIn(target, done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_an_id_that_no_record_has_is_exit_2_and_named(self):
        self.ask()
        before = self.log_bytes()
        done = self.answer(MISSING_ID, "--by", "agent", "--choice", "a")
        self.assertEqual(done.returncode, 2)
        self.assertIn(MISSING_ID, done.stderr)
        self.assertNotIn("unknown subcommand", done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_a_rule_answer_names_its_rule(self):
        q = self.ask()
        before = self.log_bytes()
        done = self.answer(q, "--by", "rule", "--choice", "a")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("rule", done.stderr)
        self.assertEqual(self.log_bytes(), before)
        done = self.answer(q, "--by", "rule", "--choice", "a", "--rule", "autonomy-full")
        self.assertEqual(done.returncode, 0, done.stderr)
        record = self.records()[-1]
        self.assertEqual(record["by"], "rule")
        self.assertEqual(record["body"]["rule"], "autonomy-full")

    def test_a_delegated_answer_is_by_the_agent(self):
        q = self.ask()
        done = self.answer(q, "--by", "agent", "--delegated", "--choice", "b")
        self.assertEqual(done.returncode, 0, done.stderr)
        record = self.records()[-1]
        self.assertEqual(record["by"], "agent")
        self.assertIs(record["body"]["delegated"], True)
        self.assertEqual(record["body"]["choice"], LABEL_B)

    def test_a_rule_with_another_by_is_refused_guard(self):
        # guard: spec context-record, answer refuses a by that does not fit its option.
        q = self.ask()
        before = self.log_bytes()
        done = self.answer(q, "--by", "agent", "--rule", "some-rule", "--choice", "a")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_a_delegated_answer_by_owner_or_rule_is_refused_guard(self):
        # guard: spec context-record, answer refuses a by that does not fit its option.
        q = self.ask()
        before = self.log_bytes()
        for args in (("--by", "owner", "--quote", "mine"), ("--by", "rule", "--rule", "some-rule")):
            done = self.answer(q, "--delegated", *args, "--choice", "a")
            self.assertEqual(done.returncode, 1, "%s: %s" % (args, done.stderr))
            self.assertEqual(self.log_bytes(), before)

    def test_the_phase_of_an_answer_guard(self):
        # guard: spec context-record, answer takes the phase as add does.
        self.add_ok("event", "--kind", "started", "--step", "idea")
        q1, q2 = self.ask(ask="One?"), self.ask(ask="Two?")
        done = self.answer(q1, "--by", "agent", "--choice", "a", "--phase", "build")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.records()[-1]["phase"], "build")
        done = self.answer(q2, "--by", "agent", "--choice", "a")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.records()[-1]["phase"], "idea")

    def test_done_when_by_label_letter_or_words_and_a_settled_question_is_exit_1(self):
        q1, q2, q3 = self.ask(ask="One?"), self.ask(ask="Two?"), self.ask(ask="Three?")
        self.assertEqual(self.answer(q1, "--by", "agent", "--choice", LABEL_A).returncode, 0)
        self.assertEqual(self.answer(q2, "--by", "agent", "--choice", "b").returncode, 0)
        self.assertEqual(self.answer(q3, "--by", "owner", "--other", "mine", "--quote", "mine").returncode, 0)
        self.assertEqual(self.state().open_questions, [])
        before = self.log_bytes()
        self.assertEqual(self.answer(q1, "--by", "agent", "--choice", "a").returncode, 1)
        self.assertEqual(self.log_bytes(), before)


if __name__ == "__main__":
    unittest.main()


# S7 tests (appended): `check`, `check --settled`, `check --claims`.
# Assumptions: a hand-edited log is made by adding records with the command and then rewriting
# lines of log.jsonl; a finding line names the record id, the line number (as a whole number) or
# the claim id; for `--claims` a source `<file>:<line>` is read from the folder the command runs in,
# which is the root of the scratch git repo that also holds the run folder.
class S7Base(S3Base):
    def rewrite(self, edit):
        """Apply edit(list of record dicts) to the log and write it back, one line per record."""
        records = self.records()
        edit(records)
        with open(self.log, "w", encoding="utf-8") as f:
            for record in records:
                f.write(json.dumps(record) + "\n")

    def check(self, *flags, **kw):
        return self.command("check", *flags, **kw)

    def lines(self, done):
        return [x for x in done.stdout.splitlines() if x.strip()]


class CheckTest(S7Base):
    def test_a_clean_log(self):
        self.add_ok("want", "--text", "one")
        self.add_ok("like", "--text", "two", "--applies-to", "x")
        done = self.check()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.check("--settled").returncode, 0)

    def test_a_bad_line_and_a_torn_last_line(self):
        self.add_ok("want", "--text", "one")
        self.add_ok("want", "--text", "two")
        with open(self.log, encoding="utf-8") as f:
            first, second = f.read().splitlines()
        with open(self.log, "w", encoding="utf-8") as f:
            f.write(first + "\nthis is not json\n" + second + "\n" + second[:30])
        before = self.log_bytes()
        done = self.check()
        self.assertEqual(done.returncode, 1, done.stderr)
        found = self.lines(done)
        self.assertEqual(len(found), 2, done.stdout)
        self.assertTrue(any(re.search(r"\b2\b", x) for x in found), done.stdout)
        self.assertTrue(any(re.search(r"\b4\b", x) for x in found), done.stdout)
        self.assertEqual(self.log_bytes(), before, "check writes nothing")

    def test_a_record_that_does_not_fit_its_type(self):
        self.add_ok("want", "--text", "one")
        bad = self.add_ok("want", "--text", "two")

        def edit(records):
            del records[1]["body"]["text"]
        self.rewrite(edit)
        done = self.check()
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(len(self.lines(done)), 1, done.stdout)
        self.assertIn(bad, done.stdout)

    def test_a_home_path_in_a_record(self):
        self.add_ok("want", "--text", "one")
        bad = self.add_ok("want", "--text", "two")
        home = self.tmp.name

        def edit(records):
            records[1]["body"]["text"] = "see " + home + "/notes/secret.txt now"
        self.rewrite(edit)
        done = self.check()
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(len(self.lines(done)), 1, done.stdout)
        self.assertIn(bad, done.stdout)

    def test_an_about_id_that_does_not_resolve(self):
        self.add_ok("want", "--text", "one")
        bad = self.add_ok("want", "--text", "two")

        def edit(records):
            records[1]["about"] = [MISSING_ID]
        self.rewrite(edit)
        done = self.check()
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn(bad, done.stdout)
        self.assertIn(MISSING_ID, done.stdout)

    def test_a_run_folder_that_is_missing_is_exit_2(self):
        gone = os.path.join(self.tmp.name, "no-such-run")
        done = subprocess.run([sys.executable, SCRIPT, "check", "--run", gone],
                              capture_output=True, text=True, cwd=self.tmp.name)
        self.assertEqual(done.returncode, 2)
        self.assertIn(gone, done.stderr)


class CheckSettledTest(S7Base):
    def test_settled_finds_an_open_question(self):
        q = self.add_ok("question", *Q_ARGS, *TWO)
        self.assertEqual(self.check().returncode, 0, "an open question is no fault of the plain check")
        done = self.check("--settled")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn(q, done.stdout)
        self.assertEqual(len(self.lines(done)), 1, done.stdout)
        answered = self.command("answer", q, "--by", "owner", "--choice", "a", "--quote", "the key")
        self.assertEqual(answered.returncode, 0, answered.stderr)
        again = self.check("--settled")
        self.assertEqual(again.returncode, 0, again.stdout)
        self.assertEqual(again.stdout, "")

    def test_settled_finds_a_question_that_needs_a_why(self):
        q = self.add_ok("question", *Q_ARGS, *TWO, "--recommended", "A key in the service config")
        answered = self.command("answer", q, "--by", "owner", "--choice", "A constant in the code",
                                "--quote", "the constant")
        self.assertEqual(answered.returncode, 0, answered.stderr)
        done = self.check("--settled")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn(q, done.stdout)

    def test_settled_finds_a_second_look(self):
        first = self.add_ok("question", *Q_ARGS, *TWO)
        decision = self.add_ok("decision", *D_ARGS, "--opened-by", first)
        second = self.add_ok("question", "--ask", "Where else?", "--background", "b", *TWO, *FOUR_NO,
                             "--replaces", first)
        answered = self.command("answer", second, "--by", "owner", "--choice", "b", "--why", "simpler",
                                "--quote", "the constant")
        self.assertEqual(answered.returncode, 0, answered.stderr)
        done = self.check("--settled")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn(decision, done.stdout)
        self.assertEqual(self.check().returncode, 0, "a second look is no fault of the plain check")


class CheckClaimsTest(S7Base):
    def setUp(self):
        super().setUp()
        self.repo = self.tmp.name
        os.makedirs(os.path.join(self.repo, "skills"))
        self.source = os.path.join(self.repo, "skills", "x.py")
        with open(self.source, "w", encoding="utf-8") as f:
            f.write("a = 1\nb = 2\nc = 3\n")
        self.git("init", "-q")
        self.git("add", "skills/x.py")
        self.git("commit", "-q", "-m", "first")
        self.sha = self.git("rev-parse", "--short", "HEAD").stdout.strip()

    def git(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(HOME=self.tmp.name, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
        done = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
                               "-c", "commit.gpgsign=false", *args],
                              capture_output=True, text=True, cwd=self.repo, env=env)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done

    def add_claim(self):
        body = dict(CLAIM_BODY, read_at=self.sha)
        return self.add_ok("claim", "--body-file", "-", stdin=json.dumps(body))

    def test_claims_finds_a_changed_source(self):
        claim = self.add_claim()
        with open(self.source, "w", encoding="utf-8") as f:
            f.write("a = 1\nb = 2\nc = 4\n")
        self.git("commit", "-q", "-am", "second")
        done = self.check("--claims")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn(claim, done.stdout)
        self.assertEqual(len(self.lines(done)), 1, done.stdout)

    def test_a_claim_whose_source_did_not_change(self):
        self.add_claim()
        with open(os.path.join(self.repo, "other.txt"), "w", encoding="utf-8") as f:
            f.write("unrelated\n")
        self.git("add", "other.txt")
        self.git("commit", "-q", "-m", "other file")
        done = self.check("--claims")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")


# Slice S12: `check --change <change folder>` on the fixture change folder change-clean (its log is
# decisions-full.jsonl, which holds the live critical "Never lose a sighting" and a dropped critical
# "Keep the camera key secret"). The test copies the folder, writes `decisions.md` with the decisions
# print (`context-print decisions --out`), and breaks one thing at a time.
# Assumptions: a dropped critical needs no requirement name; a finding line holds the file name (and
# its line number as a whole number) or the name it is about; the message of exit 2 holds
# "no change folder".
import shutil  # noqa: E402

CHANGE_FIXTURE = os.path.join(ROOT, "maintainer", "fixtures", "context", "change-clean")
CHANGE_LOG = os.path.join(ROOT, "maintainer", "fixtures", "context", "decisions-full.jsonl")
PRINT_SCRIPT = os.path.join(ROOT, "skills", "context", "context-print.py")
CRITICAL = "Never lose a sighting"
DROPPED = "Keep the camera key secret"


class CheckChangeTest(S7Base):
    def setUp(self):
        super().setUp()
        shutil.copy(CHANGE_LOG, self.log)
        self.change = os.path.join(self.tmp.name, "change")
        shutil.copytree(CHANGE_FIXTURE, self.change)
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_SESSION_ID"}
        env["HOME"] = self.tmp.name
        printed = subprocess.run([sys.executable, PRINT_SCRIPT, "decisions", "--run", self.run_dir,
                                  "--out", os.path.join(self.change, "decisions.md")],
                                 capture_output=True, text=True, env=env, cwd=self.tmp.name)
        self.assertEqual(printed.returncode, 0, printed.stderr)

    def check_change(self):
        return self.check("--change", self.change)

    def path(self, *parts):
        return os.path.join(self.change, *parts)

    def read(self, *parts):
        with open(self.path(*parts), encoding="utf-8") as f:
            return f.read()

    def write(self, text, *parts):
        with open(self.path(*parts), "w", encoding="utf-8") as f:
            f.write(text)

    def line_number(self, text, needle):
        for number, line in enumerate(text.splitlines(), 1):
            if needle in line:
                return number
        self.fail("no line holds %r" % needle)

    def put_id_in_proposal(self):
        text = self.read("proposal.md") + "\nSee r-wantaaaaaaaa for the wish.\n"
        self.write(text, "proposal.md")
        return self.line_number(text, "r-wantaaaaaaaa")

    def drop_requirement(self):
        self.write(self.read("specs", "counter", "spec.md").replace(CRITICAL, "Keep every sighting"),
                   "specs", "counter", "spec.md")

    def move_docs_after_slices(self):
        text = self.read("design.md")
        docs, slices = text.index("## Docs"), text.index("## Slices")
        self.write(text[:docs] + text[slices:] + "\n" + text[docs:slices].rstrip() + "\n", "design.md")

    def name_unknown_seam(self):
        text = self.read("design.md").replace("Seam: The widget; The store", "Seam: The widget; The gadget")
        self.write(text, "design.md")
        return self.line_number(text, "The gadget")

    def edit_decisions(self):
        self.write(self.read("decisions.md") + "\nA line added by hand.\n", "decisions.md")

    def test_a_clean_change_folder(self):
        done = self.check_change()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")

    def test_a_record_id_in_a_change_file(self):
        number = self.put_id_in_proposal()
        done = self.check_change()
        self.assertEqual(done.returncode, 1, done.stderr)
        found = [x for x in self.lines(done) if "proposal.md" in x]
        self.assertEqual(len(found), 1, done.stdout)
        self.assertRegex(found[0], r"\b%d\b" % number)

    def test_a_record_id_in_a_spec_of_the_change(self):
        text = self.read("specs", "counter", "spec.md") + "\nSee r-wantaaaaaaaa.\n"
        self.write(text, "specs", "counter", "spec.md")
        done = self.check_change()
        self.assertEqual(done.returncode, 1, done.stderr)
        found = [x for x in self.lines(done) if "spec.md" in x]
        self.assertEqual(len(found), 1, done.stdout)
        self.assertRegex(found[0], r"\b%d\b" % self.line_number(text, "r-wantaaaaaaaa"))

    def test_a_record_id_in_a_text_file_that_is_not_markdown(self):
        # Fix round after verify (S12): "a file of the change folder" is every file, not only `.md`.
        text = "schema: spec-driven\nsource: r-wantaaaaaaaa\n"
        self.write(text, "notes.yaml")
        done = self.check_change()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        found = [x for x in self.lines(done) if "notes.yaml" in x]
        self.assertEqual(len(found), 1, done.stdout)
        self.assertRegex(found[0], r"\b%d\b" % self.line_number(text, "r-wantaaaaaaaa"))

    def test_a_record_id_in_the_decisions_file(self):
        # Fix round after verify (S12): the top-level `decisions.md` is a file of the change folder.
        # The hand edit also makes the file differ from its print; that finding has no line number.
        text = self.read("decisions.md") + "\nSee r-wantaaaaaaaa for the wish.\n"
        self.write(text, "decisions.md")
        done = self.check_change()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        number = self.line_number(text, "r-wantaaaaaaaa")
        found = [x for x in self.lines(done) if "decisions.md" in x and re.search(r"\b%d\b" % number, x)]
        self.assertEqual(len(found), 1, done.stdout)

    def test_a_critical_behaviour_with_no_requirement(self):
        self.drop_requirement()
        done = self.check_change()
        self.assertEqual(done.returncode, 1, done.stderr)
        found = self.lines(done)
        self.assertEqual(len(found), 1, done.stdout)
        self.assertIn(CRITICAL, found[0])
        self.assertNotIn(DROPPED, done.stdout)

    def test_sections_out_of_order(self):
        text = self.read("design.md")
        seam, sheet = text.index("## Seam map"), text.index("## Interface sheet")
        libraries = text.index("## Libraries")
        self.write(text[:seam] + text[sheet:libraries] + text[seam:sheet] + text[libraries:], "design.md")
        done = self.check_change()
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertTrue("Interface sheet" in done.stdout or "Seam map" in done.stdout, done.stdout)

    def test_a_section_after_slices(self):
        self.move_docs_after_slices()
        done = self.check_change()
        self.assertEqual(done.returncode, 1, done.stderr)
        found = self.lines(done)
        self.assertEqual(len(found), 1, done.stdout)
        self.assertIn("Docs", found[0])

    def test_a_missing_section(self):
        text = self.read("design.md").replace("## Libraries\n\nnone\n\n", "")
        self.write(text, "design.md")
        done = self.check_change()
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("Libraries", done.stdout)

    def test_a_seam_name_that_is_no_row(self):
        number = self.name_unknown_seam()
        done = self.check_change()
        self.assertEqual(done.returncode, 1, done.stderr)
        found = self.lines(done)
        self.assertEqual(len(found), 1, done.stdout)
        self.assertIn("The gadget", found[0])
        self.assertRegex(found[0], r"\b%d\b" % number)

    def test_a_decisions_file_that_differs_from_its_print(self):
        self.edit_decisions()
        done = self.check_change()
        self.assertEqual(done.returncode, 1, done.stderr)
        found = self.lines(done)
        self.assertEqual(len(found), 1, done.stdout)
        self.assertIn("decisions.md", found[0])

    def test_no_change_folder(self):
        done = self.check("--change", os.path.join(self.tmp.name, "no-such-change"))
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("no change folder", done.stderr)

    # Fix round 3 after verify (S12): check --change reads the design as the old lint did. The rest of
    # the fixture folder is clean, so a clean design gives exit 0 and no output.
    def test_a_small_change_design(self):
        """Fails when a design with no `## Slices` gets a finding for a section it does not hold."""
        self.write("## Context\n\nA counter of wombats.\n\n## Libraries\n\nnone\n", "design.md")
        done = self.check_change()
        self.assertNotIn("design.md", done.stdout)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")

    def test_a_seam_line_in_a_code_fence(self):
        """Fails when a `Seam:` line inside a code fence of a slice block is read as a seam name."""
        text = self.read("design.md")
        self.assertIn("Seam: The widget; The store", text)
        self.write(text.rstrip("\n") + "\n\n```text\nSeam: Nothing real\n```\n", "design.md")
        done = self.check_change()
        self.assertNotIn("Nothing real", done.stdout)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")

    def test_a_seam_line_outside_the_slices(self):
        """Fails when a `Seam:` line in `## Context`, before `## Slices`, is read as a seam name."""
        text = self.read("design.md").replace("A counter of wombats.\n",
                                              "A counter of wombats.\nSeam: The gadget\n", 1)
        self.assertIn("Seam: The gadget", text)
        self.assertLess(text.index("Seam: The gadget"), text.index("## Slices"))
        self.write(text, "design.md")
        done = self.check_change()
        self.assertNotIn("The gadget", done.stdout)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")

    def test_done_when_one_line_for_each_of_the_five_faults(self):
        number = self.put_id_in_proposal()
        self.drop_requirement()
        self.move_docs_after_slices()
        gadget = self.name_unknown_seam()
        self.edit_decisions()
        done = self.check_change()
        self.assertEqual(done.returncode, 1, done.stderr)
        found = self.lines(done)
        self.assertEqual(len(found), 5, done.stdout)
        for marker in ("proposal.md", CRITICAL, "Docs", "The gadget", "decisions.md"):
            self.assertEqual(len([x for x in found if marker in x]), 1, "%s in:\n%s" % (marker, done.stdout))
        self.assertRegex([x for x in found if "proposal.md" in x][0], r"\b%d\b" % number)
        self.assertRegex([x for x in found if "The gadget" in x][0], r"\b%d\b" % gadget)


# Fix round 2 after verify (S2, S6): a clock that is not in the clock form, and a choice on a text
# question. Assumptions: "says that its labels are none" is read as standard error holding the words
# `labels` and `none`; "one line" is one non-empty line of standard error.
class ClockFormCommandTest(S3Base):
    def test_a_clock_that_is_not_in_the_clock_form_is_refused(self):
        """Fails when `CONTEXT_NOW=yesterday` ends in a traceback or writes a line to the log."""
        before = self.seed()
        done = self.command("add", "want", "--text", "late", env={"CONTEXT_NOW": "yesterday"})
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        lines = [ln for ln in done.stderr.splitlines() if ln.strip()]
        self.assertEqual(len(lines), 1, done.stderr)
        self.assertIn("CONTEXT_NOW", lines[0])
        self.assertEqual(self.log_bytes(), before)


class ChoiceOnATextQuestionTest(S6Base):
    def test_a_choice_on_a_text_question(self):
        """Fails when `answer --choice` on a question of kind text ends in a traceback or writes a line."""
        q = self.add_ok("question", *Q_ARGS, "--kind", "text")
        before = self.log_bytes()
        done = self.answer(q, "--by", "agent", "--choice", "x")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertIn("labels", done.stderr)
        self.assertIn("none", done.stderr)
        self.assertEqual(self.log_bytes(), before)


# Fix round 3 after verify (S2): a torn last line that stops inside a character of two bytes. The
# finding names the line by its number, as the other line findings of check do.
class CheckTornCharacterTest(S7Base):
    def test_check_reports_a_torn_line_that_cuts_a_character(self):
        """Fails when a last line that is not UTF-8 makes `check` end in a traceback, or goes unreported."""
        self.add_ok("want", "--text", "one")
        with open(self.log, "ab") as f:
            f.write(b'{"v": 1, "id": "r-abc", "body": {"text": "sm\xc3')
        before = self.log_bytes()
        done = self.check()
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        found = self.lines(done)
        self.assertEqual(len(found), 1, done.stdout)
        self.assertRegex(found[0], r"\b2\b")
        self.assertEqual(self.log_bytes(), before, "check writes nothing")


# Fix round after verify pass 1 of context-inbox (finding 10): an option whose field has the type
# `integer` (spec context-record of that change, "add writes a whole-number option as a number").
# Both tests are guards: `add` holds the type already.
class IntegerOptionTest(S3Base):
    ATTACHMENT = ("add", "artifact", "--kind", "attachment", "--location", "a.md", "--normalized", "a.md")

    def test_a_size_is_written_as_a_number_guard(self):
        """Guard. Fails when `add` writes the value of an `integer` option as a text, or refuses it."""
        # Scenario "A size is written as a number".
        done = self.command(*self.ATTACHMENT, "--size", "2048")
        self.assertEqual(done.returncode, 0, done.stderr)
        size = self.records()[-1]["body"]["size"]
        self.assertEqual(size, 2048)
        self.assertIs(type(size), int)

    def test_a_size_that_is_not_a_whole_number_is_refused_guard(self):
        """Guard. Fails when `add` writes a value of an `integer` option that is not a whole number, or exits other than 1."""
        # Scenario "A size that is not a whole number is refused": exit 1, standard error names `size`.
        done = self.command(*self.ATTACHMENT, "--size", "big")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertRegex(done.stderr, r"(^|\W)size(\W|$)")
        self.assertIsNone(self.log_bytes())


# Slice S15 of context-reconcile: the `event` kinds `thread` and `part` and their refusals, and the
# criterion of a project's test strategy on `add critical` (seam: The context commands of the
# interface sheet of design.md). Expected values come from the delta specs context-log and
# context-skills of the change and the interface sheet.
#
# Assumptions:
# - `criterion_from` holds the path of the test strategy document as `i2c.yaml` names it
#   (`repo.test_strategy`, a path from the root of the repo): the log holds no home path.
# - A criterion of the four built in writes no `criterion_from`: the interface sheet gives the field
#   only to a name of the document.
# - The repo of a `critical` test is the current folder of the call, a scratch git repo; the run
#   folder lies outside it.
class PartEventTest(S3Base):
    """Requirement: The thread and the part of a run are events."""

    def seed_events(self):
        self.add_ok("event", "--kind", "started", "--step", "idea")
        self.add_ok("event", "--kind", "ended", "--step", "idea")
        return self.log_bytes()

    def part(self, *args):
        return self.command("add", "event", "--kind", "part", *args)

    def assertRefusedUnchanged(self, done, before):
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(self.log_bytes(), before, "a refused part changed the log")

    def test_the_thread_is_recorded_guard(self):
        """Guard, delivered early (changes 1 to 5 built the kind `thread`).
        Scenario: The thread is recorded
        Fails when: on a log of two events, `add event --kind thread --name "PR Rewrite" --thread
        msg_01` does not append a third `event` of the kind `thread` with that name and thread, or
        changes the two events before it.
        """
        before = self.seed_events()
        self.add_ok("event", "--kind", "thread", "--name", "PR Rewrite", "--thread", "msg_01")
        after = self.log_bytes()
        self.assertTrue(after.startswith(before), "the events before the thread changed")
        records = self.records()
        self.assertEqual(len(records), 3)
        self.assertEqual(records[-1]["type"], "event")
        self.assertEqual(records[-1]["body"], {"kind": "thread", "name": "PR Rewrite", "thread": "msg_01"})

    def test_the_part_is_recorded_guard(self):
        """Guard, delivered early (S14 added the kind `part` and its fields).
        Scenario: The part is recorded
        Fails when: `add event --kind part --number 4 --of 6 --after context-artifacts` is refused,
        or the `event` it writes does not hold the number 4 and the total 6 as whole numbers and
        `after` `context-artifacts`.
        """
        self.seed_events()
        done = self.part("--number", "4", "--of", "6", "--after", "context-artifacts")
        self.assertEqual(done.returncode, 0, done.stderr)
        body = self.records()[-1]["body"]
        self.assertEqual(body, {"kind": "part", "number": 4, "of": 6, "after": "context-artifacts"})
        self.assertIs(type(body["number"]), int)
        self.assertIs(type(body["of"]), int)

    def test_a_part_out_of_range(self):
        """Scenario: A part out of range
        Fails when: `--number 7 --of 6 --after context-leads` exits other than 1, or writes a line to
        the log.
        """
        before = self.seed_events()
        self.assertRefusedUnchanged(self.part("--number", "7", "--of", "6", "--after", "context-leads"), before)

    def test_a_part_numbered_zero_is_out_of_range(self):
        """Scenario: A part out of range (the rule "a number out of 1 to the total", at its low edge)
        Fails when: `--number 0 --of 6` exits other than 1, or writes a line to the log.
        """
        before = self.seed_events()
        self.assertRefusedUnchanged(self.part("--number", "0", "--of", "6"), before)

    def test_the_last_part_is_in_range_guard(self):
        """Guard: the side of the range rule that passes (no rule of range is in force yet).
        Scenario: A part out of range (the number equal to the total is in range)
        Fails when: `--number 6 --of 6 --after context-leads` is refused.
        """
        self.seed_events()
        done = self.part("--number", "6", "--of", "6", "--after", "context-leads")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.records()[-1]["body"]["number"], 6)

    def test_a_later_part_with_no_part_before_it(self):
        """Scenario: A later part with no part before it
        Fails when: `--number 2 --of 6` with no `--after` exits other than 1, or writes a line to the
        log.
        """
        before = self.seed_events()
        self.assertRefusedUnchanged(self.part("--number", "2", "--of", "6"), before)

    def test_the_first_part_needs_no_part_before_it_guard(self):
        """Guard: the side of the rule "a number above 1 with no after" that passes.
        Scenario: A later part with no part before it (part 1 needs no `after`)
        Fails when: `--number 1 --of 6` with no `--after` is refused.
        """
        self.seed_events()
        done = self.part("--number", "1", "--of", "6")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.records()[-1]["body"], {"kind": "part", "number": 1, "of": 6})

    def test_a_total_below_two(self):
        """Scenario: A total below two
        Fails when: `--number 1 --of 1` exits other than 1, or writes a line to the log.
        """
        before = self.seed_events()
        self.assertRefusedUnchanged(self.part("--number", "1", "--of", "1"), before)

    def test_a_total_of_two_guard(self):
        """Guard: the side of the rule "a total below 2" that passes.
        Scenario: A total below two (a total of 2 is a cut run)
        Fails when: `--number 1 --of 2` is refused.
        """
        self.seed_events()
        done = self.part("--number", "1", "--of", "2")
        self.assertEqual(done.returncode, 0, done.stderr)


STRATEGY = "docs/test-strategy.md"
STRATEGY_TEXT = (
    "# Test strategy of the heron counter\n\n"
    "## Criteria of a critical behaviour\n\n"
    "- destructive operation: a command that deletes the counts of a day.\n\n"
    "## Seams\n\n"
    "- availability: the counter keeps counting at night.\n"
)
BUILT_IN = ("money", "lost-data", "security", "public-contract")


class StrategyCriterionTest(S3Base):
    """Scenarios of context-skills: A critical mark by a criterion of the test strategy; A repo with
    no test strategy."""

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.tmp.name, "repo")
        os.makedirs(os.path.join(self.repo, "docs"))
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env["HOME"] = self.tmp.name
        done = subprocess.run(["git", "init", "-q"], capture_output=True, text=True, cwd=self.repo, env=env)
        self.assertEqual(done.returncode, 0, done.stderr)

    def write(self, rel, text):
        with open(os.path.join(self.repo, rel), "w", encoding="utf-8") as handle:
            handle.write(text)

    def with_strategy(self):
        self.write("i2c.yaml", "version: 7\nrepo:\n  test_strategy: \"%s\"\n" % STRATEGY)
        self.write(STRATEGY, STRATEGY_TEXT)

    def critical(self, criterion):
        full = {k: v for k, v in os.environ.items()
                if not k.startswith("GIT_") and k not in ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW")}
        full["HOME"] = self.tmp.name
        return subprocess.run([sys.executable, SCRIPT, "add", "critical", "--run", self.run_dir,
                               "--behaviour", "A count is never deleted by a retry",
                               "--criterion", criterion, "--why", "A deleted count cannot be counted again"],
                              capture_output=True, text=True, env=full, cwd=self.repo)

    def assertRefusedWithTheCriteria(self, done, criteria):
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        for name in criteria:
            self.assertIn(name, done.stderr)
        self.assertIsNone(self.log_bytes(), "a refused critical wrote the log")

    def test_a_criterion_of_the_test_strategy_is_accepted(self):
        """Scenario: A critical mark by a criterion of the test strategy
        Fails when: `add critical --criterion "destructive operation"`, a name that the document of
        `repo.test_strategy` lists under `## Criteria of a critical behaviour`, is refused, or the
        record does not hold that criterion and `criterion_from` with the path of the document.
        """
        self.with_strategy()
        done = self.critical("destructive operation")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        body = self.records()[-1]["body"]
        self.assertEqual(body["criterion"], "destructive operation")
        self.assertEqual(body["criterion_from"], STRATEGY)

    def test_a_criterion_that_neither_list_holds_is_refused(self):
        """Scenario: A critical mark by a criterion of the test strategy (the refusal)
        Fails when: a criterion that neither the four nor the document holds is written, or the
        refusal does not exit 1 or does not list on standard error the criteria it accepts: the four
        and `destructive operation`.
        """
        self.with_strategy()
        self.assertRefusedWithTheCriteria(self.critical("weather"), BUILT_IN + ("destructive operation",))

    def test_a_name_outside_the_section_of_criteria_is_refused(self):
        """Scenario: A critical mark by a criterion of the test strategy (the edge of the section: a
        name the document lists under another heading)
        Fails when: `availability`, which the document lists under `## Seams` and not under
        `## Criteria of a critical behaviour`, is written, or the refusal does not list
        `destructive operation` among the criteria it accepts.
        """
        self.with_strategy()
        done = self.critical("availability")
        self.assertRefusedWithTheCriteria(done, BUILT_IN + ("destructive operation",))

    def test_a_built_in_criterion_beside_a_test_strategy_guard(self):
        """Guard, delivered early (change 1 built the four criteria).
        Scenario: A critical mark by a criterion of the test strategy (a criterion of the four still
        holds where the repo has a test strategy)
        Fails when: `--criterion lost-data` in a repo with a test strategy is refused, or the record
        holds `criterion_from`.
        """
        self.with_strategy()
        done = self.critical("lost-data")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        body = self.records()[-1]["body"]
        self.assertEqual(body["criterion"], "lost-data")
        self.assertNotIn("criterion_from", body)

    def test_a_repo_with_no_test_strategy_guard(self):
        """Guard, delivered early (change 1 refuses a criterion outside the four).
        Scenario: A repo with no test strategy
        Fails when: in a repo whose `i2c.yaml` names no test strategy document, `--criterion
        "destructive operation"` exits other than 1, writes the log, or the output does not list
        the four criteria.
        """
        self.write("i2c.yaml", "version: 7\nrepo:\n  specs: on\n")
        self.write(STRATEGY, STRATEGY_TEXT)
        self.assertRefusedWithTheCriteria(self.critical("destructive operation"), BUILT_IN)


# Slice S4 of message-tool (appended): the record type `stage` through `context-record add stage`.
# Expected values come from the delta spec context-log of the change (The stage of a run is a record of its
# own type) and from the block The stage record of its interface sheet: the fields `name` (required),
# `slice` and `session`; a name that the phase of the envelope does not hold is refused with exit 1. The
# stage names of a phase are those of docs/reference/README.md, The phases and their stages: `Fix round`
# is a stage of verify and of no other phase.
# Assumption: the phase of the envelope is that of every record, so `--phase verify` gives a record of
# verify in a run whose newest `started` event has the step `idea`.
class StageRecordTest(S3Base):
    def setUp(self):
        super().setUp()
        self.add_ok("event", "--kind", "started", "--step", "idea")

    def stages(self):
        return [r for r in self.records() if r["type"] == "stage"]

    def test_a_stage_record_is_written(self):
        # Scenario: A stage record is written
        # Fails when: `context-record add stage --name "Program design"` in a run whose phase is `idea`
        # exits other than 0, or the log holds no `stage` record with that name, or more than one.
        done = self.command("add", "stage", "--name", "Program design")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        stages = self.stages()
        self.assertEqual([(r["body"].get("name"), r["phase"]) for r in stages], [("Program design", "idea")])
        self.assertEqual(done.stdout.strip(), stages[0]["id"])

    def test_a_stage_record_holds_the_slice_and_the_session(self):
        # Scenario: A stage record is written (the fields of the interface sheet: `name`, `slice`, `session`)
        # Fails when: `add stage` refuses `--slice` or `--session`, or the body of the record does not hold
        # the name, the slice and the session as given.
        self.add_ok("event", "--kind", "started", "--step", "build")
        done = self.command("add", "stage", "--name", "Tests first", "--slice", "S2", "--session", "s4-session")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual([r["body"] for r in self.stages()],
                         [{"name": "Tests first", "slice": "S2", "session": "s4-session"}])

    def test_a_name_that_the_phase_does_not_hold_is_refused(self):
        # Scenario: A name that the phase does not hold is refused
        # Fails when: `add stage --name "Fix round"` in a run whose phase is `idea` exits other than 1, its
        # standard error does not name the field `name`, or the log changes.
        before = self.log_bytes()
        done = self.command("add", "stage", "--name", "Fix round")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertRegex(done.stderr, r"\bname\b")
        self.assertEqual(self.log_bytes(), before)

    def test_the_same_name_in_the_phase_that_holds_it_is_written(self):
        # Scenario: A name that the phase does not hold is refused (the other side of the rule)
        # Fails when: `Fix round` is refused in a record whose envelope has the phase `verify`, which holds
        # it, so the check reads the name against another list than the stages of the phase of the envelope.
        done = self.command("add", "stage", "--name", "Fix round", "--phase", "verify")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual([(r["body"].get("name"), r["phase"]) for r in self.stages()], [("Fix round", "verify")])

    def test_a_stage_record_with_no_name_is_refused(self):
        # Scenario: A stage record is written (the interface sheet: `name` is required)
        # Fails when: `add stage` with no `--name` exits other than 1, names no field `name`, or writes.
        before = self.log_bytes()
        done = self.command("add", "stage", "--slice", "S2")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertRegex(done.stderr, r"\bname\b")
        self.assertEqual(self.log_bytes(), before)


# writing-for-owner S1 tests (appended): the four tests of a question and the part of a yes.
# The seam is The question record of the seam map: the command line of `context-record add question` and
# of `context-record check`, run on a temporary run folder. Expected values come from the delta spec
# context-record of the change and from the block The question record of its interface sheet.
# The part of the test `new` is the option `--topic` and the field `topic` of the body; the envelope option
# `--about <id>` keeps its meaning on a question, a link to an earlier record (decisions.md, "Under which name
# does a caller give the part of the test new").
# Assumptions: a test is named on standard error by its key as a word of its own (`new`, `shape`, `weight`,
# `fork`), and a part by its name (`topic`, `shows`, `cost`, `leads`); the shown part of `shape` may be named
# as `shows` or as `--shows-file`, both of which hold the word `shows`; a question from before the change
# is a `question` record of the type version 2, the version of the type file before the change.
WHERE = ["--ask", "Where does the key live?", "--background", "b"]
TOPIC_TEXT = "The service config is the YAML file that every node reads at start; the thread has not named it."


def answers(new="no", shape="no", weight="no", fork="no"):
    """The four `--test` options with the answer of each test."""
    return ["--test", "new=" + new, "--test", "shape=" + shape, "--test", "weight=" + weight,
            "--test", "fork=" + fork]


class FourTestsOfAQuestionTest(S3Base):
    def assert_refused(self, done, before, *words):
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), before, "a refused question changed the log")
        for word in words:
            self.assertRegex(done.stderr, r"\b%s\b" % word, "standard error names no %r" % word)

    def test_a_yes_with_its_part_is_written(self):
        """Scenario: A yes with its part is written
        Fails when: a question with the four answers, `new` as yes and a `--topic` text exits other than 0,
        or its body does not hold the four answers and the `topic` text.
        """
        done = self.command("add", "question", *WHERE, *TWO, *answers(new="yes"), "--topic", TOPIC_TEXT)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        body = self.records()[-1]["body"]
        self.assertEqual(body.get("tests"), {"new": "yes", "shape": "no", "weight": "no", "fork": "no"})
        self.assertEqual(body.get("topic"), TOPIC_TEXT)

    def test_the_topic_text_stands_in_the_body_beside_a_link_of_about(self):
        """Scenario: A yes with its part is written
        Fails when: `--topic` and the envelope option `--about <id>` on one question clash, so that the topic
        text stands in the `about` list, the id stands in the body, or the topic is lost.
        """
        want = self.add_ok("want", "--text", "w")
        done = self.command("add", "question", *WHERE, *TWO, *answers(new="yes"), "--topic", TOPIC_TEXT,
                            "--about", want)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        record = self.records()[-1]
        self.assertEqual(record["about"], [want])
        self.assertEqual(record["body"].get("topic"), TOPIC_TEXT)
        self.assertNotIn("about", record["body"])

    def test_about_on_a_question_still_links_an_earlier_record(self):
        """Scenario: The links add to about
        Guard of the requirement add writes a record of any type: `--about` keeps the default of the envelope
        on a question, now that the part of the test `new` is named `topic`.
        Fails when: `--about <id>` on `add question` is read as the part of the test `new`, so that the id
        stands in the body as `about` and not in the `about` list of the record.
        """
        want = self.add_ok("want", "--text", "w")
        done = self.command("add", "question", *WHERE, *TWO, *answers(), "--about", want)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        record = self.records()[-1]
        self.assertEqual(record["about"], [want])
        self.assertNotIn("about", record["body"])

    def test_a_yes_with_no_part_is_refused(self):
        """Scenario: A yes with no part is refused
        Fails when: a question with the four answers, `weight` as yes and no cost is written, exits other
        than 1, or standard error does not name the test `weight` and the part `cost`.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, *TWO, *answers(weight="yes"))
        self.assert_refused(done, before, "weight", "cost")

    def test_a_yes_for_new_with_no_topic_is_refused(self):
        """Scenario: A yes with no part is refused
        The edge of the test `new` (task 1.3).
        Fails when: a question with `new` as yes and no `--topic` is written, exits other than 1, or
        standard error does not name the test `new` and the part `topic`.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, *TWO, *answers(new="yes"))
        self.assert_refused(done, before, "new", "topic")

    def test_a_yes_for_shape_with_no_shown_block_is_refused(self):
        """Scenario: A yes with no part is refused
        The edge of the test `shape`.
        Fails when: a question with `shape` as yes and no shows file is written, exits other than 1, or
        standard error does not name the test `shape` and the part `shows`.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, *TWO, *answers(shape="yes"))
        self.assert_refused(done, before, "shape", "shows")

    def test_a_yes_for_fork_with_no_leads_is_refused(self):
        """Scenario: A yes with no part is refused
        The edge of the test `fork`.
        Fails when: a question of one pick with `fork` as yes and no `leads` on its choices is written, exits
        other than 1, or standard error does not name the test `fork` and the part `leads`.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, *TWO, *answers(fork="yes"))
        self.assert_refused(done, before, "fork", "leads")

    def test_two_answers_are_refused_and_the_two_missing_tests_named(self):
        """Scenario: Fewer than four answers are refused
        Fails when: a question that answers `new` and `shape` and no other test is written, exits other than
        1, or standard error does not name the tests `weight` and `fork` that have no answer.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, *TWO, "--test", "new=no", "--test", "shape=no")
        self.assert_refused(done, before, "weight", "fork")

    def test_a_question_that_answers_no_test_is_refused_and_the_four_named(self):
        """Scenario: Fewer than four answers are refused
        Fails when: a question with no `--test` at all is written as before the change, exits other than 1,
        or standard error does not name each of the four tests.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, *TWO)
        self.assert_refused(done, before, "new", "shape", "weight", "fork")

    def test_three_answers_are_refused_and_the_fourth_named(self):
        """Scenario: Fewer than four answers are refused
        The edge next to four answers.
        Fails when: a question that answers three tests and not `fork` is taken as whole and written, exits
        other than 1, or standard error does not name the test `fork`.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, *TWO, "--test", "new=no", "--test", "shape=no",
                            "--test", "weight=no")
        self.assert_refused(done, before, "fork")

    def test_a_text_question_with_no_answer_is_refused(self):
        """Scenario: Fewer than four answers are refused
        A text question, which needs no choices.
        Fails when: a question of the kind text with no `--test` is written, as if a question with no
        choices needed no answers either, or standard error does not name the four tests.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, "--kind", "text")
        self.assert_refused(done, before, "new", "shape", "weight", "fork")


class QuestionFromBeforeTheChangeTest(S7Base):
    """Scenario A question from before the change passes the check: the log holds questions of the type
    version before the change, written by hand as a log of an older run holds them."""

    OLD_ONE = "r-oldquestiona"
    OLD_TEXT = "r-oldquestionb"

    def setUp(self):
        super().setUp()
        old = [{"v": 1, "id": self.OLD_ONE, "at": "2026-12-01T10:00:00Z", "run": "my-run", "phase": "idea",
                "type": "question", "type_v": 2, "by": "agent", "source": "tool:context-record", "about": [],
                "body": {"ask": "Where does the key live?", "background": "b",
                         "choice": [{"label": "A key in the service config", "pro": "p1", "con": "c1"},
                                    {"label": "A constant in the code", "pro": "p2", "con": "c2"}],
                         "recommended": "A key in the service config"}},
               {"v": 1, "id": self.OLD_TEXT, "at": "2026-12-01T10:01:00Z", "run": "my-run", "phase": "idea",
                "type": "question", "type_v": 2, "by": "agent", "source": "tool:context-record", "about": [],
                "body": {"ask": "What name does the new column get?", "background": "b", "kind": "text"}}]
        with open(self.log, "w", encoding="utf-8") as f:
            for record in old:
                f.write(json.dumps(record) + "\n")

    def test_the_check_names_no_fault_for_a_question_with_no_answer(self):
        """Scenario: A question from before the change passes the check
        Fails when: `context-record check` names a fault (a missing answer of a test or a missing part) for
        a question of the type version before the change, which holds no answer of a test.
        """
        before = self.log_bytes()
        done = self.check()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.log_bytes(), before, "check writes nothing")

    def test_the_replay_lists_the_questions_from_before_as_open(self):
        """Scenario: A question from before the change passes the check
        Fails when: the replay drops a question with no answer of a test from the open questions, so that a
        question of an older log no longer waits as it did before the change.
        """
        self.assertEqual(context_core.replay(self.records()).open_questions, [self.OLD_ONE, self.OLD_TEXT])


# writing-for-owner S2 tests (appended): every part of a question. The seam is The question record of the
# seam map: the command line of `context-record add question`, run on a temporary run folder. Expected values
# come from the delta spec context-record of the change and from the block The question record of its
# interface sheet: `--shows-file <file>` (a file of the caller with exactly one fenced block, kept in the
# record as `shows` with its fence and with no path of the file), `--cost <text>`, and `--leads <text>` after
# a `--choice`.
# Assumptions: a shows file of one fenced block is kept as that block, compared with no white space at its two
# ends; a refusal of a shows file says `one fenced block` in those words; a refusal of a yes for `fork` on a
# question of the kind `multi` or `text` names the test `fork` and the kind; a path that names no file stands
# on standard error, as every other context command names a file that it cannot read.
SHOWN = "```mermaid\nflowchart LR\n  Node --> Config[service config]\n```"
COST_TEXT = "A wrong pick moves the key twice, and each node restarts once more."
LEADS_A = "Each node reads the key at start, and a change needs a restart."
LEADS_B = "The key ships with the code, and a change needs a release."


class EveryPartOfAQuestionTest(S3Base):
    def shows_file(self, text, name="shows.md"):
        path = os.path.join(self.tmp.name, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def assert_refused(self, done, before, *words):
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), before, "a refused question changed the log")
        for word in words:
            self.assertRegex(done.stderr, r"\b%s\b" % word, "standard error names no %r" % word)

    def two_choices_with_leads(self):
        return ["--choice", LABEL_A, "--pro", "p1", "--con", "c1", "--leads", LEADS_A,
                "--choice", LABEL_B, "--pro", "p2", "--con", "c2", "--leads", LEADS_B]

    # A test or an answer that does not exist is refused

    def test_a_test_that_does_not_exist_is_refused_and_the_four_tests_named(self):
        """Scenario: A test or an answer that does not exist is refused
        Fails when: a question with `--test size=yes` beside the four answers is written, exits other than 1,
        or standard error does not name each of the four tests `new`, `shape`, `weight` and `fork`.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, *TWO, *answers(), "--test", "size=yes")
        self.assert_refused(done, before, "new", "shape", "weight", "fork")

    def test_an_answer_that_does_not_exist_is_refused_and_the_two_answers_named(self):
        """Scenario: A test or an answer that does not exist is refused
        Fails when: a question with `--test new=maybe` and the three other answers is written, exits other
        than 1, or standard error does not name the two answers `yes` and `no`.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, *TWO, "--test", "new=maybe", "--test", "shape=no",
                            "--test", "weight=no", "--test", "fork=no")
        self.assert_refused(done, before, "yes", "no")

    # A part whose test is no is refused: the part of each test, on the side out of the rule

    def test_a_cost_with_four_answers_of_no_is_refused(self):
        """Scenario: A part whose test is no is refused
        Fails when: a question with four answers of no and a `--cost` text is written, exits other than 1, or
        standard error does not name the part `cost` and the test `weight`.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, *TWO, *answers(), "--cost", COST_TEXT)
        self.assert_refused(done, before, "cost", "weight")

    def test_a_shows_file_with_shape_as_no_is_refused(self):
        """Scenario: A part whose test is no is refused
        The edge of the test `shape`.
        Fails when: a question with four answers of no and a shows file of one fenced block is written, exits
        other than 1, or standard error does not name the part `shows` and the test `shape`.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, *TWO, *answers(),
                            "--shows-file", self.shows_file(SHOWN + "\n"))
        self.assert_refused(done, before, "shows", "shape")

    def test_leads_with_fork_as_no_are_refused(self):
        """Scenario: A part whose test is no is refused
        The edge of the test `fork`.
        Fails when: a question with four answers of no and a `--leads` text on each choice is written, exits
        other than 1, or standard error does not name the part `leads` and the test `fork`.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, *self.two_choices_with_leads(), *answers())
        self.assert_refused(done, before, "leads", "fork")

    def test_a_cost_with_weight_as_yes_is_written(self):
        """Scenario: A part whose test is no is refused
        The side of the rule that is still in it: the same `--cost` text with `weight` as yes.
        Fails when: a question with `weight` as yes and a `--cost` text exits other than 0, or its body does
        not hold the `cost` text.
        """
        done = self.command("add", "question", *WHERE, *TWO, *answers(weight="yes"), "--cost", COST_TEXT)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.records()[-1]["body"].get("cost"), COST_TEXT)

    # A shows file with no fenced block is refused

    def test_a_shows_file_of_plain_text_is_refused(self):
        """Scenario: A shows file with no fenced block is refused
        Fails when: a question with `shape` as yes and a shows file of plain text with no fenced block is
        written, exits other than 1, or standard error does not say that the file must hold one fenced block.
        """
        before = self.seed()
        path = self.shows_file("Each node reads the service config at start.\n")
        done = self.command("add", "question", *WHERE, *TWO, *answers(shape="yes"), "--shows-file", path)
        self.assert_refused(done, before)
        self.assertRegex(done.stderr, r"(?i)\bone fenced block\b")

    def test_a_shows_file_of_two_fenced_blocks_is_refused(self):
        """Scenario: A shows file with no fenced block is refused
        The edge above one block.
        Fails when: a question with `shape` as yes and a shows file of two fenced blocks is written (with the
        first block, or both), exits other than 1, or standard error does not say that the file must hold one
        fenced block.
        """
        before = self.seed()
        path = self.shows_file(SHOWN + "\n\n```text\nnode-1 reads config.yaml\n```\n")
        done = self.command("add", "question", *WHERE, *TWO, *answers(shape="yes"), "--shows-file", path)
        self.assert_refused(done, before)
        self.assertRegex(done.stderr, r"(?i)\bone fenced block\b")

    def test_a_shows_file_of_one_fenced_block_is_written_as_shows(self):
        """Scenario: A shows file with no fenced block is refused
        The side of the rule that is still in it: exactly one fenced block.
        Fails when: a question with `shape` as yes and a shows file of one fenced block exits other than 0, or
        its body does not hold that block, with its fence, as `shows`.
        """
        path = self.shows_file(SHOWN + "\n")
        done = self.command("add", "question", *WHERE, *TWO, *answers(shape="yes"), "--shows-file", path)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(str(self.records()[-1]["body"].get("shows")).strip(), SHOWN)

    # A shows file that does not exist

    def test_a_shows_file_that_does_not_exist_exits_2(self):
        """Scenario: A shows file that does not exist
        Fails when: a `--shows-file` path that names no file writes a question, exits other than 2, or exits 2
        for another cause than the missing file, so that standard error does not name the path.
        """
        before = self.seed()
        path = os.path.join(self.tmp.name, "no-such-shows.md")
        done = self.command("add", "question", *WHERE, *TWO, *answers(shape="yes"), "--shows-file", path)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), before, "a refused question changed the log")
        self.assertIn(path, done.stderr)

    # A yes for fork on a card is refused

    def test_a_yes_for_fork_on_a_card_of_several_picks_is_refused(self):
        """Scenario: A yes for fork on a card is refused
        Fails when: a question of the kind multi with `fork` as yes is written, exits other than 1, or standard
        error does not name the test `fork` and the kind `multi`.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, "--kind", "multi",
                            "--choice", LABEL_A, "--detail", "d1", "--choice", LABEL_B, "--detail", "d2",
                            "--recommended-picks", LABEL_A, *answers(fork="yes"))
        self.assert_refused(done, before, "fork", "multi")

    def test_a_yes_for_fork_on_a_card_with_leads_on_each_box_is_refused(self):
        """Scenario: A yes for fork on a card is refused
        A card that gives a `--leads` text on each box: the kind still has no choice that leads to other work.
        Fails when: a question of the kind multi with `fork` as yes and `--leads` on each box is written,
        exits other than 1, or standard error does not name the test `fork` and the kind `multi`.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, "--kind", "multi",
                            "--choice", LABEL_A, "--detail", "d1", "--leads", LEADS_A,
                            "--choice", LABEL_B, "--detail", "d2", "--leads", LEADS_B,
                            "--recommended-picks", LABEL_A, *answers(fork="yes"))
        self.assert_refused(done, before, "fork", "multi")

    def test_a_yes_for_fork_on_a_text_question_is_refused(self):
        """Scenario: A yes for fork on a card is refused
        The kind text.
        Fails when: a question of the kind text with `fork` as yes is written, exits other than 1, or standard
        error does not name the test `fork` and the kind `text`.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE, "--kind", "text", *answers(fork="yes"))
        self.assert_refused(done, before, "fork", "text")

    # The options of add question take the four tests

    def test_the_options_of_add_question_take_the_four_tests(self):
        """Scenario: The options of add question take the four tests
        Fails when: a question with four answers of yes, `--topic`, `--shows-file` of one fenced block, `--cost`
        and `--leads` after each of its two choices exits other than 0, or its body lacks the four answers, the
        `topic` text, the block as `shows`, the `cost` text, or the `leads` text of each choice.
        """
        path = self.shows_file(SHOWN + "\n")
        done = self.command("add", "question", *WHERE, *self.two_choices_with_leads(),
                            "--test", "new=yes", "--test", "shape=yes", "--test", "weight=yes",
                            "--test", "fork=yes", "--topic", TOPIC_TEXT, "--shows-file", path,
                            "--cost", COST_TEXT)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        body = self.records()[-1]["body"]
        self.assertEqual(body.get("tests"), {"new": "yes", "shape": "yes", "weight": "yes", "fork": "yes"})
        self.assertEqual(body.get("topic"), TOPIC_TEXT)
        self.assertEqual(str(body.get("shows")).strip(), SHOWN)
        self.assertEqual(body.get("cost"), COST_TEXT)
        self.assertEqual([c.get("leads") for c in body.get("choice", [])], [LEADS_A, LEADS_B])

    def test_the_record_holds_no_path_of_the_shows_file(self):
        """Scenario: The options of add question take the four tests
        The interface sheet: the record holds no path of the shows file.
        Fails when: the record keeps the path of the shows file (as `shows_file` or in any field) beside, or in
        place of, the block that the file holds.
        """
        path = self.shows_file(SHOWN + "\n", name="shown-config.md")
        done = self.command("add", "question", *WHERE, *TWO, *answers(shape="yes"), "--shows-file", path)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertNotIn("shown-config.md", self.log_bytes().decode("utf-8"))

    def test_leads_on_one_of_two_choices_are_refused(self):
        """Scenario: The options of add question take the four tests
        The edge of `leads` on each choice: one choice of two with no `--leads`.
        Fails when: a question of one pick with `fork` as yes and `--leads` after the first of its two choices
        only is written, exits other than 1, or standard error does not name the test `fork` and the part
        `leads`.
        """
        before = self.seed()
        done = self.command("add", "question", *WHERE,
                            "--choice", LABEL_A, "--pro", "p1", "--con", "c1", "--leads", LEADS_A,
                            "--choice", LABEL_B, "--pro", "p2", "--con", "c2", *answers(fork="yes"))
        self.assert_refused(done, before, "fork", "leads")


# writing-for-owner S7 tests (appended): a question that replaces an open one keeps its first line. The seam is
# The question record of the seam map: the command line of `context-record add question`, run on a temporary run
# folder. Expected values come from the delta spec context-record of the change (the requirement A question and
# a decision carry groups of choices) and from the block The send command of the interface sheet (a replacing
# question may keep the first line of the open question that it replaces).
# Assumptions: a question replaces another with `--replaces <id>`, the field `replaces` of the type file of the
# question; the replay is `context_core.replay` of the log that the command wrote, as the S6 tests read it.
PORT_ASK = "Which port does the service open?"


class ReplacingQuestionKeepsItsFirstLineTest(S6Base):
    def test_a_question_that_replaces_the_open_one_with_its_first_line_is_written(self):
        """Scenario: A question that replaces an open one keeps its first line
        Fails when: `add question` with `--replaces` set to the id of an open question and the same first line
        as that question is refused by the first-line check, or exits other than 0.
        """
        old = self.ask()
        done = self.command("add", "question", "--ask", "Where does the key live?", "--background", "b2", *TWO,
                            *FOUR_NO, "--replaces", old)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_the_replay_lists_the_new_question_as_open_and_the_replaced_one_not(self):
        """Scenario: A question that replaces an open one keeps its first line
        Fails when: after the replacing question is written, the replay does not list it as open, or still
        lists the question that it replaced as open.
        """
        old = self.ask()
        done = self.command("add", "question", "--ask", "Where does the key live?", "--background", "b2", *TWO,
                            *FOUR_NO, "--replaces", old)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.state().open_questions, [done.stdout.strip()])

    def test_a_question_that_replaces_another_open_question_is_still_refused(self):
        """Scenario: A question that replaces an open one keeps its first line
        Edge: the first line of an open question that the new question does not replace.
        Guard: the first-line check refuses this question today; the test holds the refusal while the check
        learns to pass a question that replaces the open question of that first line.
        Fails when: a question with the first line of one open question and `--replaces` set to the id of
        another open question is written, exits other than 1, or standard error does not name the open
        question of that first line.
        """
        same = self.ask()
        other = self.ask(ask=PORT_ASK)
        before = self.log_bytes()
        done = self.command("add", "question", "--ask", "Where does the key live?", "--background", "b2", *TWO,
                            *FOUR_NO, "--replaces", other)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(same, done.stderr)
        self.assertEqual(self.log_bytes(), before)


# writing-for-owner fix round 6 tests (appended), finding F109: a status withdrawn closes no open question. The seam
# is The question record of the seam map: the command line of `context-record add status`, run on a temporary run
# folder. Expected values come from the delta spec context-record of the change, the requirement A status withdrawn
# closes no open question.
# Assumptions: the line on standard error that refuses the status holds the id of the question and the word "open";
# the replay is `context_core.replay` of the log that the command wrote, as the S6 tests read it; a question with a
# card is one that holds a `status` `sent` whose `ref` is `<message id>/<key>`, as the send command writes it.
class WithdrawnClosesNoOpenQuestionTest(S6Base):
    def withdraw(self, question):
        return self.command("add", "status", "--state", "withdrawn", "--ref", "msg_1/q-1", "--about", question)

    def assert_refused_as_open(self, question):
        before = self.log_bytes()
        done = self.withdraw(question)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), before)
        lines = [x for x in done.stderr.splitlines() if x.strip()]
        self.assertEqual(len(lines), 1, lines)
        self.assertIn(question, lines[0])
        self.assertIn("open", lines[0].lower())

    def assert_written_and_closed(self, question):
        count = len(self.records())
        done = self.withdraw(question)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        records = self.records()
        self.assertEqual(len(records), count + 1)
        self.assertEqual(records[-1]["type"], "status")
        self.assertEqual(records[-1]["body"]["state"], "withdrawn")
        self.assertEqual(records[-1]["about"], [question])
        self.assertNotIn(question, self.state().open_questions)

    def test_a_withdrawal_of_an_open_question_is_refused(self):
        """Scenario: A withdrawal of an open question is refused
        Fails when: `add status --state withdrawn` about a question with no answer, no drop and no replacing
        question is written, exits other than 1, or its one line on standard error does not name the question
        and say that it is still open.
        """
        q = self.ask()
        self.assert_refused_as_open(q)

    def test_a_withdrawal_of_an_open_question_with_a_card_is_refused(self):
        """Scenario: A withdrawal of an open question is refused
        Edge: the question was sent as a card of the thread, so its card is still open in the Inbox.
        Fails when: `add status --state withdrawn` about an open question that holds a `status` `sent` with a card
        is written, or exits other than 1.
        """
        q = self.ask()
        self.add_ok("status", "--state", "sent", "--ref", "msg_1/q-1", "--about", q)
        self.assert_refused_as_open(q)

    def test_the_refused_question_stays_open(self):
        """Scenario: A withdrawal of an open question is refused
        Fails when: after `add status --state withdrawn` about an open question, the replay no longer lists the
        question as open (the status closed it with no answer).
        """
        q = self.ask()
        self.withdraw(q)
        self.assertEqual(self.state().open_questions, [q])

    def test_a_withdrawal_of_an_answered_question_is_written_guard(self):
        """Scenario: A withdrawal of a settled question is written
        Edge: the question is closed by an answer.
        Guard: the status is written today; the test holds it while the refusal of an open question comes in.
        Fails when: `add status --state withdrawn` about a question that an answer settled is refused, writes
        other than one new `status` `withdrawn` for it, or leaves the question open.
        """
        q = self.ask()
        self.add_ok("status", "--state", "sent", "--ref", "msg_1/q-1", "--about", q)
        self.assertEqual(self.answer(q, "--by", "agent", "--choice", "a").returncode, 0)
        self.assert_written_and_closed(q)

    def test_a_withdrawal_of_a_dropped_question_is_written_and_it_stays_closed_guard(self):
        """Scenario: A withdrawal of a settled question is written
        Edge: the question is closed by a `status` `dropped`, and `withdrawn` is then its newest status.
        Guard: the status is written today and the question stays closed; the test holds both while the
        refusal of an open question comes in.
        Fails when: `add status --state withdrawn` about a dropped question is refused, writes other than one new
        `status` `withdrawn` for it, or reopens the question.
        """
        q = self.ask()
        self.add_ok("status", "--state", "sent", "--ref", "msg_1/q-1", "--about", q)
        self.add_ok("status", "--state", "dropped", "--about", q)
        self.assert_written_and_closed(q)
        self.assertEqual(self.state().open_questions, [])

    def test_a_withdrawal_of_a_replaced_question_is_written_guard(self):
        """Scenario: A withdrawal of a settled question is written
        Edge: the question is closed by a later question that replaces it.
        Guard: the status is written today; the test holds it while the refusal of an open question comes in.
        Fails when: `add status --state withdrawn` about a replaced question is refused, writes other than one new
        `status` `withdrawn` for it, reopens it, or closes the question that replaced it.
        """
        old = self.ask()
        self.add_ok("status", "--state", "sent", "--ref", "msg_1/q-1", "--about", old)
        new = self.add_ok("question", "--ask", "Where does the key live?", "--background", "b2", *TWO,
                          *FOUR_NO, "--replaces", old)
        self.assert_written_and_closed(old)
        self.assertEqual(self.state().open_questions, [new])
