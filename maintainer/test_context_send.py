"""Tests of skills/context/context-send.py (slice S1 of message-tool), run as a subprocess.

The seam is The send command of the seam map of design.md: the command line of `context-send`, run on a
temporary run folder, with the stand-in program maintainer/fixtures/context/send/plannotator named by
CONTEXT_PLANNOTATOR. Expected values come from the delta spec context-send of the change and from the
block The send command of its interface sheet; the form of the call and of its result comes from
evidence/plannotator-script-command/help.md. The text of each round is made up.

Every test sets HOME to a scratch folder and puts a fake `plannotator` first on PATH, which records its
calls to a folder of its own; the tests of the stand-in check that it was never run, so no test can reach
the Inbox of the person. The scratch checkout is a git repo whose `i2c.yaml` sets `global.plannotator` on,
and it is the working folder of the command. The shell names a session (CLAUDE_CODE_SESSION_ID is set), so
the command sends.

Assumptions:
- The thread of a send is the `reply_to` of the JSON on standard input: the interface sheet lists `body`,
  `reply_to`, `idempotency_key`, `steps`, `attachments` and `pulls`, and says that with no `--reply-to`
  the message is a reply in the thread of the run.
- The stand-in is run as `<program> inbox call --session <session> send_message -`, the words of the
  interface sheet, where `<session>` is the value of CLAUDE_CODE_SESSION_ID.
- The line that `ask` prints starts with the word, and holds the message id and the id of the question as
  words of their own (the interface sheet: the word, the message id, and the id of each record written).
- The key and the block that `context-print cards` gives for the same questions are read from a copy of
  the log with its `status` records left out, so that the question waits there as before the send.
- The test of the real `plannotator` that slice S2 adds holds `real_plannotator` in its name; the test of
  "CI has no plannotator" reads the skip of the tests of that name.
"""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTEXT = os.path.join(ROOT, "skills", "context")
SEND = os.path.join(CONTEXT, "context-send.py")
RECORD = os.path.join(CONTEXT, "context-record.py")
PRINT = os.path.join(CONTEXT, "context-print.py")
INBOX = os.path.join(CONTEXT, "context-inbox.py")
STAND_IN = os.path.join(ROOT, "maintainer", "fixtures", "context", "send", "plannotator")

SESSION = "s1-send-test-session"
THREAD = "msg_01HXSENDTHREAD00000000000"
OLD_THREAD = "msg_01HXSENDOLDTHREAD0000000"
MESSAGE = "msg_01HXSENDROUND000000000000"
KEY = "q-7a709f04"
ASK = "Which store holds the sightings?"
# The four answers of a question, each no (writing-for-owner, task 1.6): an item of `context-send ask` and a
# question of `context-record add question` must answer the four tests.
TESTS_NO = {"new": "no", "shape": "no", "weight": "no", "fork": "no"}
FOUR_NO = ["--test", "new=no", "--test", "shape=no", "--test", "weight=no", "--test", "fork=no"]
ITEM = {"ask": ASK,
        "background": "The camera trap writes one sighting each night, and the report reads them.",
        "choice": [{"label": "A file", "pro": "A file needs no server", "con": "Two writers clash"},
                   {"label": "A table", "pro": "A table takes two writers", "con": "A table needs a server"}],
        "recommended": "A file",
        "why": "One writer runs at a time.",
        "tests": TESTS_NO}
UNSET = ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW", "CONTEXT_PLANNOTATOR", "PLANNOTATOR_DATA_DIR")
INNER = "CONTEXT_SEND_INNER_RUN"


def result(prompts, message=MESSAGE, keys=None, replayed=False):
    """A result of `send_message` in the form of the evidence file, with one entry for each question."""
    keys = keys or [KEY] + ["q-%08x" % n for n in range(1, len(prompts))]
    return {"message_id": message, "thread_id": THREAD, "new_thread": False, "thread_name": "Wombat count",
            "project": {"id": "prj_01HXSENDPROJECT0000000000", "name": "repo", "root": "<root of the project>"},
            "questions": [{"key": k, "kind": "single", "prompt": p} for k, p in zip(keys, prompts)],
            "attachments": [], "superseded": [], "replayed": replayed, "cursor": 18010,
            "url": "http://localhost:19432/inbox/%s" % THREAD}


class SendBase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = os.path.realpath(tmp.name)
        self.home = os.path.join(self.base, "home")
        self.repo = os.path.join(self.base, "repo")
        self.state = os.path.join(self.base, "stand-in")
        self.path_state = os.path.join(self.base, "path-plannotator")
        self.bin = os.path.join(self.base, "bin")
        for folder in (self.home, self.repo, self.state, self.path_state, self.bin):
            os.makedirs(folder)
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        with open(os.path.join(self.repo, "i2c.yaml"), "w", encoding="utf-8") as f:
            f.write("global:\n  plannotator: on\n")
        self.run_dir = os.path.join(self.home, ".i2c", "runs", self.repo.replace("/", "-"), "my-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")
        # The `plannotator` of the search path: it runs the stand-in with a state folder of its own.
        self.write_wrapper(os.path.join(self.bin, "plannotator"), self.path_state)
        self.program = shlex.join([sys.executable, STAND_IN, self.state])

    def write_wrapper(self, path, state):
        with open(path, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\nexec %s \"$@\"\n" % shlex.join([sys.executable, STAND_IN, state]))
        os.chmod(path, 0o755)

    def env(self, program=True):
        env = {k: v for k, v in os.environ.items() if k not in UNSET}
        env["HOME"] = self.home
        env["CLAUDE_CODE_SESSION_ID"] = SESSION
        env["PATH"] = self.bin + os.pathsep + os.environ.get("PATH", "")
        if program is True:
            env["CONTEXT_PLANNOTATOR"] = self.program
        elif program:
            env["CONTEXT_PLANNOTATOR"] = program
        return env

    def record(self, *args):
        done = subprocess.run([sys.executable, RECORD, *args, "--run", self.run_dir], capture_output=True,
                              text=True, env=self.env(), cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def start(self):
        self.record("add", "event", "--kind", "started", "--step", "idea")

    def link(self, thread=THREAD, name="Wombat count"):
        self.record("add", "event", "--kind", "thread", "--thread", thread, "--name", name)

    def answer(self, value):
        with open(os.path.join(self.state, "answer.json"), "w", encoding="utf-8") as f:
            json.dump(value, f)

    def round_file(self, items, name="round.json"):
        path = os.path.join(self.base, name)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(items, f)
        return path

    def send(self, *args, env=None):
        return subprocess.run([sys.executable, SEND, *args], capture_output=True, text=True,
                              env=env if env is not None else self.env(), cwd=self.repo)

    def ask(self, items=(ITEM,), env=None):
        """A run with a thread, the stand-in set to take the round, and `ask` with a file of the items."""
        return self.send("ask", "--run", self.run_dir, "--file", self.round_file(list(items)), env=env)

    def calls(self, state=None):
        path = os.path.join(state or self.state, "calls.jsonl")
        if not os.path.exists(path):
            return []
        with open(path, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def sent_json(self, call):
        return json.loads(call["stdin"])

    def actions(self, state=None):
        """The action of each call of the stand-in, in order: `send_message`, `steps`, or None."""
        return [c.get("action") for c in self.calls(state)]

    def message_calls(self):
        """The calls of the stand-in that sent a message: those of the action `send_message`."""
        return [c for c in self.calls() if c.get("action") == "send_message"]

    def log_bytes(self):
        if not os.path.exists(self.log):
            return b""
        with open(self.log, "rb") as f:
            return f.read()

    def records(self, type_=None):
        found = [json.loads(x) for x in self.log_bytes().decode("utf-8").splitlines() if x.strip()]
        return [r for r in found if type_ is None or r["type"] == type_]

    def sent_statuses(self):
        return [r for r in self.records("status") if r["body"].get("state") == "sent"]

    def ready(self, prompts=(ASK,)):
        self.start()
        self.link()
        self.answer({"result": result(list(prompts))})

    def assert_not_called(self):
        self.assertEqual(self.calls(), [], "the stand-in was called")
        self.assertEqual(self.calls(self.path_state), [], "the plannotator of the search path was run")


class WrongCallTest(SendBase):
    def test_an_unknown_word_exits_2(self):
        # Scenario: An unknown word
        # Fails when: a word that the command does not know exits other than 2, writes to the log or
        # calls Plannotator.
        self.ready()
        before = self.log_bytes()
        done = self.send("frobnicate", "--run", self.run_dir)
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(self.log_bytes(), before)
        self.assert_not_called()

    def test_a_known_word_in_another_case_is_an_unknown_word(self):
        # Scenario: An unknown word
        # Fails when: the command takes `Ask` for the word `ask` (the words are a public contract), and so
        # writes or sends.
        self.ready()
        before = self.log_bytes()
        done = self.send("Ask", "--run", self.run_dir, "--file", self.round_file([ITEM]))
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(self.log_bytes(), before)
        self.assert_not_called()

    def test_no_run_folder_exits_2_and_names_the_folder(self):
        # Scenario: No run folder
        # Fails when: a `--run` folder that does not exist exits other than 2, or standard error does not
        # name the folder.
        self.answer({"result": result([ASK])})
        missing = os.path.join(self.base, "no-such-run")
        done = self.send("ask", "--run", missing, "--file", self.round_file([ITEM]))
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertIn(missing, done.stderr)
        self.assertFalse(os.path.exists(missing))
        self.assert_not_called()

    def test_a_run_path_that_is_a_file_is_no_run_folder(self):
        # Scenario: No run folder
        # Fails when: a `--run` path that names a file and no folder is taken as a run folder, or exits
        # other than 2 without naming it.
        self.answer({"result": result([ASK])})
        plain = os.path.join(self.base, "a-file")
        with open(plain, "w", encoding="utf-8") as f:
            f.write("not a run folder\n")
        done = self.send("ask", "--run", plain, "--file", self.round_file([ITEM]))
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertIn(plain, done.stderr)
        self.assert_not_called()

    def test_a_run_with_no_thread_exits_1_and_writes_and_sends_nothing(self):
        # Scenario: A run with no thread
        # Fails when: `ask` on a run whose log holds no `thread` event writes the question, calls
        # Plannotator, exits other than 1, or does not say that the run has no thread.
        self.start()
        self.answer({"result": result([ASK])})
        before = self.log_bytes()
        done = self.ask()
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertRegex(done.stderr.lower(), r"no thread")
        self.assertEqual(self.records("question"), [])
        self.assertEqual(self.log_bytes(), before)
        self.assert_not_called()


class RoundOfOneQuestionTest(SendBase):
    """Scenario A round of one question, one test for each of its outcomes."""

    def setUp(self):
        super().setUp()
        self.ready()
        self.done = self.ask()

    def question_id(self):
        questions = self.records("question")
        self.assertEqual(len(questions), 1, questions)
        return questions[0]["id"]

    def test_the_log_holds_one_new_question(self):
        # Scenario: A round of one question
        # Fails when: the item of the file is not written as one `question` record with its ask.
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        questions = self.records("question")
        self.assertEqual(len(questions), 1, questions)
        self.assertEqual(questions[0]["body"]["ask"], ASK)
        self.assertEqual([c["label"] for c in questions[0]["body"]["choice"]], ["A file", "A table"])

    def test_plannotator_received_one_message_with_one_question_block_whose_first_line_is_the_ask(self):
        # Scenario: A round of one question
        # Fails when: the round goes out as more than one message, the body holds no block or more than
        # one, or the first line of the block is not the ask.
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        calls = self.calls()
        self.assertEqual(len(calls), 1, calls)
        body = self.sent_json(calls[0])["body"]
        openings = re.findall(r"(?m)^:::question.*$", body)
        self.assertEqual(len(openings), 1, body)
        after = body.split(openings[0], 1)[1].lstrip("\n").splitlines()
        self.assertEqual(after[0].strip(), ASK, body)

    def test_the_block_is_the_block_of_the_cards_print(self):
        # Scenario: A round of one question
        # Fails when: the block of the message differs from the block that `context-print cards` prints
        # for the same question (the requirement: one block each, in the form of the cards print).
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        printed = CardsPrintOfCopy(self).cards()
        self.assertEqual(printed.returncode, 0, printed.stderr)
        self.assertTrue(printed.stdout.strip(), "the cards print of the copy printed no block")
        body = self.sent_json(self.calls()[0])["body"]
        self.assertIn(printed.stdout.strip(), body)

    def test_the_log_holds_one_status_sent_with_the_card_id_in_ref(self):
        # Scenario: A round of one question
        # Fails when: no `status` `sent` names the question, there is more than one, or its `ref` is not
        # `<message id>/<key>` of the result of Plannotator.
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        statuses = self.sent_statuses()
        self.assertEqual(len(statuses), 1, statuses)
        self.assertEqual(statuses[0]["about"], [self.question_id()])
        self.assertEqual(statuses[0]["body"]["ref"], "%s/%s" % (MESSAGE, KEY))

    def test_the_status_is_written_by_the_tool_with_the_source_of_the_send_command(self):
        # Scenario: A round of one question
        # Fails when: the `status` `sent` claims another writer than the send command (decisions.md: by
        # tool, with the source tool:context-send), so the reader cannot tell who wrote it.
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        statuses = self.sent_statuses()
        self.assertEqual(len(statuses), 1, statuses)
        self.assertEqual(statuses[0]["by"], "tool")
        self.assertEqual(statuses[0]["source"], "tool:context-send")

    def test_the_exit_code_is_0_and_one_line_names_the_word_the_message_and_the_question(self):
        # Scenario: A round of one question
        # Fails when: the exit code is not 0, standard output holds other than one line, or the line
        # lacks the word `ask`, the message id or the id of the question.
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        lines = self.done.stdout.splitlines()
        self.assertEqual(len(lines), 1, self.done.stdout)
        words = lines[0].split()
        self.assertEqual(words[0], "ask", lines[0])
        self.assertIn(MESSAGE, words)
        self.assertIn(self.question_id(), words)


class CardsPrintOfCopy:
    """`context-print cards` on a copy of the run's log with its `status` records left out."""

    def __init__(self, case):
        self.case = case

    def cards(self):
        copy = os.path.join(self.case.base, "copy", "my-run")
        os.makedirs(copy)
        with open(os.path.join(copy, "log.jsonl"), "w", encoding="utf-8") as f:
            for r in self.case.records():
                if r["type"] != "status":
                    f.write(json.dumps(r) + "\n")
        return subprocess.run([sys.executable, PRINT, "cards", "--run", copy], capture_output=True, text=True,
                              env=self.case.env(), cwd=self.case.repo)


class SecondCallTest(SendBase):
    def test_a_second_call_posts_nothing_new(self):
        # Scenario: A second call posts nothing new
        # Fails when: `ask` with no `--file` after the round was sent calls Plannotator again, prints, exits
        # other than 0 or writes to the log.
        self.ready()
        first = self.ask()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(len(self.calls()), 1)
        before = self.log_bytes()
        again = self.send("ask", "--run", self.run_dir)
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(again.stdout, "")
        self.assertEqual(len(self.calls()), 1, self.calls())
        self.assertEqual(self.log_bytes(), before)

    def test_a_question_that_another_writer_marked_sent_waits_no_more(self):
        # Scenario: A second call posts nothing new
        # Fails when: a question whose `status` `sent` another writer wrote (the Inbox reader) is sent
        # again by `ask` with no `--file`.
        self.ready()
        question = self.record("add", "question", "--ask", ASK, "--background", ITEM["background"],
                               "--choice", "A file", "--choice", "A table", *FOUR_NO)
        self.record("add", "status", "--state", "sent", "--ref", "msg_01HXSENDEARLIER0000000000/q-1",
                    "--about", question, "--by", "tool", "--source", "inbox:msg_01HXSENDEARLIER0000000000/q-1#3")
        before = self.log_bytes()
        done = self.send("ask", "--run", self.run_dir)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assert_not_called()
        self.assertEqual(self.log_bytes(), before)

    def test_an_answered_question_waits_no_more(self):
        # Scenario: A second call posts nothing new
        # Fails when: a question that was answered in the chat and never sent is taken for an open
        # question and sent by `ask` with no `--file`.
        self.ready()
        question = self.record("add", "question", "--ask", ASK, "--background", ITEM["background"],
                               "--choice", "A file", "--choice", "A table", *FOUR_NO)
        self.record("answer", question, "--by", "owner", "--choice", "A file", "--why", "One writer",
                    "--quote", "A file, one writer runs at a time")
        before = self.log_bytes()
        done = self.send("ask", "--run", self.run_dir)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assert_not_called()
        self.assertEqual(self.log_bytes(), before)


class ThreadAndKeyTest(SendBase):
    def test_the_send_names_the_thread_of_the_newest_thread_event(self):
        # Scenario: The thread and the key of a round
        # Fails when: the send goes to an older thread of the run, or names no thread.
        self.start()
        self.link(OLD_THREAD, "Wombat count, first try")
        self.link(THREAD, "Wombat count")
        self.answer({"result": result([ASK])})
        done = self.ask()
        self.assertEqual(done.returncode, 0, done.stderr)
        calls = self.calls()
        self.assertEqual(len(calls), 1, calls)
        self.assertEqual(self.sent_json(calls[0]).get("reply_to"), THREAD)

    def test_the_key_is_the_key_of_the_cards_print_for_the_same_questions(self):
        # Scenario: The thread and the key of a round
        # Fails when: the send carries no idempotency key, or one that differs from the key that
        # `context-print cards` prints for the same questions.
        self.ready()
        done = self.ask()
        self.assertEqual(done.returncode, 0, done.stderr)
        printed = CardsPrintOfCopy(self).cards()
        self.assertEqual(printed.returncode, 0, printed.stderr)
        keys = [ln.split(":", 1)[1].strip() for ln in printed.stderr.splitlines()
                if ln.startswith("idempotency_key:")]
        self.assertEqual(len(keys), 1, printed.stderr)
        self.assertEqual(self.sent_json(self.calls()[0]).get("idempotency_key"), keys[0])


class ShellCharactersTest(SendBase):
    SHELL_ASK = "Does `touch pwned-tick` or $(touch pwned) run when the store is named?"

    def no_pwned_file(self):
        for folder in (self.base, self.repo, self.run_dir, self.home, self.state, ROOT):
            for name in os.listdir(folder):
                self.assertFalse(name.startswith("pwned"), "a shell ran: %s" % os.path.join(folder, name))

    def test_shell_characters_in_the_ask_reach_plannotator_unchanged(self):
        # Scenario: Shell characters in a question
        # Fails when: the ask reaches Plannotator other than as written, a shell runs `$(touch pwned)` or
        # the backticks, or the ask stands on the command line of the call.
        self.ready([self.SHELL_ASK])
        done = self.ask([dict(ITEM, ask=self.SHELL_ASK)])
        self.assertEqual(done.returncode, 0, done.stderr)
        calls = self.calls()
        self.assertEqual(len(calls), 1, calls)
        self.assertIn(self.SHELL_ASK, self.sent_json(calls[0])["body"])
        self.assertFalse([w for w in calls[0]["argv"] if "pwned" in w], calls[0]["argv"])
        self.no_pwned_file()

    def test_shell_characters_in_a_label_and_the_background_reach_plannotator_unchanged(self):
        # Scenario: Shell characters in a question
        # Fails when: the text of an option or of the background goes through a shell, or reaches
        # Plannotator other than as written.
        label = "A file at $(touch pwned-label)"
        background = "The report runs `touch pwned-background`; then it reads the store."
        self.ready()
        item = dict(ITEM, background=background, recommended=label,
                    choice=[{"label": label, "pro": "No server", "con": "Two writers clash"},
                            {"label": "A table", "pro": "Two writers", "con": "A server"}])
        done = self.ask([item])
        self.assertEqual(done.returncode, 0, done.stderr)
        body = self.sent_json(self.calls()[0])["body"]
        self.assertIn(label, body)
        self.assertIn(background, body)
        self.no_pwned_file()

    def test_shell_characters_in_the_path_of_the_file_reach_no_shell(self):
        # Scenario: Shell characters in a question
        # Fails when: the path of `--file` goes through a shell, so the file is not read or a command in
        # its name runs.
        self.ready()
        path = self.round_file([ITEM], name="round $(touch pwned-path) `touch pwned-path-tick`.json")
        done = self.send("ask", "--run", self.run_dir, "--file", path)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([q["body"]["ask"] for q in self.records("question")], [ASK])
        self.no_pwned_file()


class ProgramTest(SendBase):
    def test_the_program_of_the_variable_is_run_with_inbox_call_send_message(self):
        # Scenario: The program is named by the environment
        # Fails when: the command runs another program than the one of CONTEXT_PLANNOTATOR, runs the
        # `plannotator` of the search path, or calls it with other words than
        # `inbox call --session <session> send_message -`.
        self.ready()
        done = self.ask()
        self.assertEqual(done.returncode, 0, done.stderr)
        calls = self.calls()
        self.assertEqual(len(calls), 1, calls)
        self.assertEqual(calls[0]["argv"], ["inbox", "call", "--session", SESSION, "send_message", "-"])
        self.assertEqual(self.calls(self.path_state), [], "the plannotator of the search path was run")

    def test_the_value_of_the_variable_is_split_as_a_shell_splits_it(self):
        # Scenario: The program is named by the environment
        # Fails when: the value of CONTEXT_PLANNOTATOR is split on every space, and not as a shell splits
        # it, so a quoted path that holds a space names no program.
        self.ready()
        spaced = os.path.join(self.base, "stand in", "plannotator")
        os.makedirs(os.path.dirname(spaced))
        shutil.copy(STAND_IN, spaced)
        done = self.ask(env=self.env(program=shlex.join([sys.executable, spaced, self.state])))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.calls()), 1, self.calls())
        self.assertEqual(self.calls(self.path_state), [])

    def test_plannotator_of_the_search_path_runs_when_the_variable_is_not_set(self):
        # Scenario: The program is named by the environment
        # Fails when: with no CONTEXT_PLANNOTATOR the command runs no program, or another one than the
        # `plannotator` of the search path.
        self.start()
        self.link()
        with open(os.path.join(self.path_state, "answer.json"), "w", encoding="utf-8") as f:
            json.dump({"result": result([ASK])}, f)
        done = self.ask(env=self.env(program=None))
        self.assertEqual(done.returncode, 0, done.stderr)
        calls = self.calls(self.path_state)
        self.assertEqual(len(calls), 1, calls)
        self.assertEqual(calls[0]["argv"], ["inbox", "call", "--session", SESSION, "send_message", "-"])
        self.assertEqual(len(self.sent_statuses()), 1, self.sent_statuses())


@unittest.skipIf(os.environ.get(INNER), "the run of the tests inside this test")
class CiHasNoPlannotatorTest(unittest.TestCase):
    def test_the_tests_pass_with_the_stand_in_where_no_plannotator_is_installed(self):
        # Scenario: CI has no plannotator
        # Fails when: a test of this file needs the real `plannotator` (it fails, or is skipped, on a
        # search path with no `plannotator`), or a test of the real `plannotator` runs there and is not
        # reported as skipped.
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        bare = os.path.join(tmp.name, "bin")
        os.makedirs(bare)
        os.symlink(sys.executable, os.path.join(bare, "python3"))
        os.symlink(shutil.which("git"), os.path.join(bare, "git"))
        os.symlink(shutil.which("sh") or "/bin/sh", os.path.join(bare, "sh"))
        env = {k: v for k, v in os.environ.items() if k not in UNSET}
        env["PATH"] = bare
        env[INNER] = "1"
        code = ("import json, unittest\n"
                "suite = unittest.defaultTestLoader.loadTestsFromName('maintainer.test_context_send')\n"
                "def ids(s):\n"
                "    for item in s:\n"
                "        yield from (ids(item) if isinstance(item, unittest.TestSuite) else [item.id()])\n"
                "every = list(ids(suite))\n"
                "result = unittest.TestResult()\n"
                "suite.run(result)\n"
                "print('RESULT ' + json.dumps({'every': every,"
                " 'skipped': [t.id() for t, _ in result.skipped],"
                " 'failed': [t.id() for t, _ in result.failures + result.errors]}))\n")
        done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=ROOT,
                              timeout=600)
        lines = [ln for ln in done.stdout.splitlines() if ln.startswith("RESULT ")]
        self.assertEqual(len(lines), 1, done.stdout + done.stderr)
        found = json.loads(lines[0][len("RESULT "):])
        self.assertEqual(found["failed"], [], done.stderr[-4000:])
        stand_in = [t for t in found["every"] if "real_plannotator" not in t and "CiHasNoPlannotatorTest" not in t]
        self.assertTrue(stand_in, found)
        self.assertEqual([t for t in stand_in if t in found["skipped"]], [], "a test of the stand-in was skipped")
        real = [t for t in found["every"] if "real_plannotator" in t]
        self.assertEqual([t for t in real if t not in found["skipped"]], [],
                         "a test of the real plannotator ran with no plannotator installed")



# Slice S2 of message-tool: every kind of question, and a round that cannot be sent.
#
# Expected values come from the delta spec context-send (the requirements "ask writes a round...", "ask
# checks a round...", "A send that fails leaves the round to send again" and "With the switch off or with
# no session the command prints"), from the requirement "The form of a multi-choice card" of the delta
# spec plannotator-inbox, and from the block The send command of the interface sheet.
#
# Assumptions of S2:
# - "Lettered choices" are the lines `a. <label>`, `b. <label>` of the chat form of `context-print cards
#   --chat`, the one lettered form of a round that the repo has.
# - The item that the checks refuse is named on standard error by its place in the file (2, for the second
#   item) or by its ask; the field is named by its name, `background`.
# - A replayed send whose questions hold a status `sent` already can only arise when another writer (the
#   Inbox reader) writes that status while the send is under way, since `ask` sends only questions with
#   no status `sent`. The stand-in stands for that writer with the `run` list of its answer.
# - With `global.plannotator: off` a run with no thread is no refusal: the requirement of the switch says
#   that the command prints and exits 0, and the scenario "A run with no thread" is "with Plannotator on".
# - A question whose background holds a home path stands in the log when another writer wrote it under
#   another home folder; `context-record` writes `<home>` for the home folder of its own environment.
# - The test of the real `plannotator` points it at a scratch Inbox as RealInboxTest of
#   maintainer/test_context_inbox.py does (PLANNOTATOR_TEST_SANDBOX, a scratch HOME and a scratch
#   PLANNOTATOR_DATA_DIR), and the shell of `context-send` names a made-up session, so that it sends.

ASK_TWO = "Which clock stamps a sighting?"
ITEM_TWO = {"ask": ASK_TWO,
            "background": "The camera and the report each keep a clock, and they drift apart by night.",
            "choice": [{"label": "The camera clock", "pro": "It stamps the photo", "con": "It drifts"},
                       {"label": "The report clock", "pro": "It keeps network time", "con": "It reads late"}],
            "recommended": "The camera clock",
            "why": "The photo and its stamp stay together.",
            "tests": TESTS_NO}
MULTI_ASK = "Which sensors does the first camera trap carry?"
MULTI = {"ask": MULTI_ASK,
         "background": "The first trap stands by the creek, and each sensor costs one night of battery.",
         "kind": "multi",
         "choice": [{"label": "A heat sensor", "detail": "Wakes the camera when a warm body passes"},
                    {"label": "A light sensor", "detail": "Stops the flash at dusk"},
                    {"label": "A rain gauge", "detail": "Marks the wet nights in the report"}],
         "recommended_picks": ["A heat sensor", "A rain gauge"],
         "why": "The heat sensor finds the wombats, and the rain gauge explains the empty nights.",
         "stakes": "The order of the sensors waits on this.",
         "tests": TESTS_NO}
MULTI_BLOCK = (":::question-multi\n"
               "Which sensors does the first camera trap carry?\n"
               "\n"
               "The first trap stands by the creek, and each sensor costs one night of battery.\n"
               "\n"
               "- [ ] A heat sensor — Wakes the camera when a warm body passes\n"
               "- [ ] A light sensor — Stops the flash at dusk\n"
               "- [ ] A rain gauge — Marks the wet nights in the report\n"
               "- [ ] None of these\n"
               "\n"
               "Recommended: A heat sensor and A rain gauge\n"
               "Why: The heat sensor finds the wombats, and the rain gauge explains the empty nights.\n"
               "Stakes: The order of the sensors waits on this.\n"
               ":::\n")
TEXT_ASK = "What name does the report give a night with no sighting?"
TEXT = {"ask": TEXT_ASK,
        "background": "The report lists each night, and a night with no wombat has no name yet.",
        "kind": "text",
        "tests": TESTS_NO}
INTRO = "Three questions on the camera trap follow; the first one holds up the order of the parts.\n"
REFUSED = {"exit": 1, "code": "validation_error", "message": "the made-up Inbox refused this round"}


def blocks_of(body):
    """The question blocks of a body, each from its opening line to its closing `:::` line."""
    return re.findall(r"(?ms)^:::question(?:-multi)?\n.*?^:::$", body)


def first_lines(body):
    """The first line after the opening line of each question block of a body."""
    return [b.split("\n", 2)[1].strip() for b in blocks_of(body)]


class RoundBase(SendBase):
    def cards_of_copy(self, chat=False, name="copy"):
        """`context-print cards` (with `--chat` when asked) on a copy of the log with its `status` records
        left out, so that the questions wait there as before a send."""
        copy = os.path.join(self.base, name, "my-run")
        os.makedirs(copy)
        with open(os.path.join(copy, "log.jsonl"), "w", encoding="utf-8") as f:
            for r in self.records():
                if r["type"] != "status":
                    f.write(json.dumps(r) + "\n")
        args = [sys.executable, PRINT, "cards", "--run", copy] + (["--chat"] if chat else [])
        return subprocess.run(args, capture_output=True, text=True, env=self.env(), cwd=self.repo)

    def key_line(self, text):
        keys = [ln.split(":", 1)[1].strip() for ln in text.splitlines() if ln.startswith("idempotency_key:")]
        self.assertEqual(len(keys), 1, text)
        return keys[0]

    def bodies(self):
        return [self.sent_json(c)["body"] for c in self.calls()]

    def switch_off(self):
        with open(os.path.join(self.repo, "i2c.yaml"), "w", encoding="utf-8") as f:
            f.write("global:\n  plannotator: off\n")

    def no_session_env(self):
        env = self.env()
        del env["CLAUDE_CODE_SESSION_ID"]
        return env

    def question_ids(self):
        return [q["id"] for q in self.records("question")]

    def assert_lettered(self, out, ask, labels):
        """The chat form of one question in `out`: its ask, then its labels lettered from a."""
        self.assertIn(ask, out)
        for number, label in enumerate(labels):
            self.assertRegex(out, r"(?m)^%s\. %s$" % (chr(ord("a") + number), re.escape(label)), out)


class RoundOfThreeQuestionsTest(RoundBase):
    """Scenario A round of three questions, one test for each of its outcomes."""

    def setUp(self):
        super().setUp()
        self.ready([ASK, MULTI_ASK, TEXT_ASK])
        self.done = self.ask([ITEM, MULTI, TEXT])

    def test_plannotator_received_one_message_with_three_blocks_in_the_order_of_the_file(self):
        # Scenario: A round of three questions
        # Fails when: the three questions go out as more than one message, the body holds other than three
        # question blocks, or the blocks stand in another order than the items of the file.
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        bodies = self.bodies()
        self.assertEqual(len(bodies), 1, bodies)
        self.assertEqual(first_lines(bodies[0]), [ASK, MULTI_ASK, TEXT_ASK], bodies[0])

    def test_the_log_holds_one_status_sent_for_each_question(self):
        # Scenario: A round of three questions
        # Fails when: a question of the round gets no `status` `sent`, or two, or the status of a question
        # names the card of another question.
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        ids = self.question_ids()
        self.assertEqual(len(ids), 3, self.records("question"))
        statuses = self.sent_statuses()
        self.assertEqual(sorted(s["about"][0] for s in statuses), sorted(ids), statuses)
        keys = [KEY, "q-00000001", "q-00000002"]
        refs = {s["about"][0]: s["body"]["ref"] for s in statuses}
        self.assertEqual([refs[i] for i in ids], ["%s/%s" % (MESSAGE, k) for k in keys])


class CardOfSeveralPicksTest(RoundBase):
    def setUp(self):
        super().setUp()
        self.ready([MULTI_ASK])
        self.done = self.ask([MULTI])

    def the_block(self):
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        bodies = self.bodies()
        self.assertEqual(len(bodies), 1, bodies)
        blocks = blocks_of(bodies[0])
        self.assertEqual(len(blocks), 1, bodies[0])
        return blocks[0]

    def test_the_block_is_the_multi_block_of_the_cards_print(self):
        # Scenario: A card of several picks
        # Fails when: the block of an item of the kind `multi` in the message differs from the
        # `:::question-multi` block that `context-print cards` prints for the same question.
        block = self.the_block()
        printed = self.cards_of_copy()
        self.assertEqual(printed.returncode, 0, printed.stderr)
        self.assertEqual(block + "\n", printed.stdout)

    def test_a_built_multi_choice_card_has_four_plain_labels_and_one_recommended_line(self):
        # Scenario: A built multi-choice card
        # Fails when: the card of three boxes, the first and the third recommended, is no
        # `:::question-multi` block, lacks the box `None of these` last, marks a recommended label, or does
        # not name the first and the third label on one `Recommended:` line.
        block = self.the_block()
        self.assertTrue(block.startswith(":::question-multi\n"), block)
        boxes = re.findall(r"(?m)^- \[ \] (.*)$", block)
        labels = [b.split(" — ", 1)[0] for b in boxes]
        self.assertEqual(labels, ["A heat sensor", "A light sensor", "A rain gauge", "None of these"], block)
        self.assertEqual(re.findall(r"(?m)^Recommended:.*$", block),
                         ["Recommended: A heat sensor and A rain gauge"], block)

    def test_a_built_multi_choice_card_holds_no_pros_or_cons(self):
        # Scenario: A built multi-choice card
        # Fails when: a card of several picks holds a `Pros:` or a `Cons:` line, or lacks its `Why:` or its
        # `Stakes:` line (the form of the requirement of plannotator-inbox).
        block = self.the_block()
        self.assertNotRegex(block, r"(?m)^\s*(Pros|Cons):", block)
        self.assertEqual(block + "\n", MULTI_BLOCK)


class TextQuestionTest(RoundBase):
    def test_a_text_question_holds_the_ask_and_the_background_and_no_choice(self):
        # Scenario: A text question
        # Fails when: the block of an item of the kind `text` lacks its ask or its background, or holds a
        # box, a lettered choice or a `Recommended:` line.
        self.ready([TEXT_ASK])
        done = self.ask([TEXT])
        self.assertEqual(done.returncode, 0, done.stderr)
        bodies = self.bodies()
        self.assertEqual(len(bodies), 1, bodies)
        blocks = blocks_of(bodies[0])
        self.assertEqual(len(blocks), 1, bodies[0])
        self.assertEqual(blocks[0].split("\n", 2)[1], TEXT_ASK, blocks[0])
        self.assertIn(TEXT["background"], blocks[0])
        self.assertNotRegex(blocks[0], r"(?m)^- \[ \]", blocks[0])
        self.assertNotRegex(blocks[0], r"(?m)^Recommended:", blocks[0])


class WordsBeforeTheCardsTest(RoundBase):
    def intro_file(self, text=INTRO):
        path = os.path.join(self.base, "intro.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_the_body_holds_the_text_of_the_intro_file_before_the_first_block(self):
        # Scenario: The words before the cards
        # Fails when: `--intro-file` is refused, its text is not in the body, or it stands after the first
        # question block.
        self.ready([ASK, ASK_TWO])
        done = self.send("ask", "--run", self.run_dir, "--file", self.round_file([ITEM, ITEM_TWO]),
                         "--intro-file", self.intro_file())
        self.assertEqual(done.returncode, 0, done.stderr)
        bodies = self.bodies()
        self.assertEqual(len(bodies), 1, bodies)
        body = bodies[0]
        self.assertIn(INTRO.strip(), body)
        self.assertLess(body.index(INTRO.strip()), body.index(":::question"), body)
        self.assertEqual(first_lines(body), [ASK, ASK_TWO], body)

    def test_the_intro_goes_before_the_blocks_of_a_round_sent_with_no_file(self):
        # Scenario: The words before the cards
        # Fails when: `--intro-file` with no `--file`, the call that sends what waits, drops the text or
        # refuses the option.
        self.ready()
        self.record("add", "question", "--ask", ASK, "--background", ITEM["background"],
                    "--choice", "A file", "--choice", "A table", *FOUR_NO)
        done = self.send("ask", "--run", self.run_dir, "--intro-file", self.intro_file())
        self.assertEqual(done.returncode, 0, done.stderr)
        body = self.bodies()[0]
        self.assertLess(body.index(INTRO.strip()), body.index(":::question"), body)

    def test_an_intro_with_a_home_path_and_blocks_with_none_is_sent(self):
        # Scenario: The words before the cards (the edge of the requirement ask checks a round before it
        # writes or sends: the refusal of a home path covers the blocks of a round, not its intro)
        # Fails when: a round whose `--intro-file` text holds a path under the home folder, and whose blocks
        # hold none, is refused, is not sent as one message with the intro before its block, or gets no
        # `status` `sent`.
        self.ready()
        nights = os.path.join(self.home, "traps", "nights.log")
        done = self.send("ask", "--run", self.run_dir, "--file", self.round_file([ITEM]),
                         "--intro-file", self.intro_file("The trap writes its nights to %s.\n" % nights))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        bodies = self.bodies()
        self.assertEqual(len(bodies), 1, bodies)
        self.assertLess(bodies[0].index(nights), bodies[0].index(":::question"), bodies[0])
        self.assertEqual([s["about"] for s in self.sent_statuses()], [self.question_ids()])


class ItemThatTheChecksRefuseTest(RoundBase):
    def assert_refused_and_nothing_written(self, done, before, ask_of_item):
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(self.records("question"), [])
        self.assertEqual(self.log_bytes(), before)
        self.assert_not_called()
        self.assertTrue(re.search(r"\b2\b", done.stderr) or ask_of_item in done.stderr,
                        "standard error names no item: %r" % done.stderr)

    def test_a_second_item_with_no_background_writes_neither_question(self):
        # Scenario: An item that the checks refuse
        # Fails when: the first item is written before the second is checked, the exit code is not 1,
        # standard error does not name the item and the field `background`, or Plannotator is called.
        self.ready([ASK, ASK_TWO])
        before = self.log_bytes()
        second = {k: v for k, v in ITEM_TWO.items() if k != "background"}
        done = self.ask([ITEM, second])
        self.assert_refused_and_nothing_written(done, before, ASK_TWO)
        self.assertIn("background", done.stderr)

    def test_a_second_item_whose_picks_name_no_box_writes_neither_question(self):
        # Scenario: An item that the checks refuse
        # Fails when: a check of `context-record add question` other than a missing field (a recommended
        # pick that names no box) lets the first item be written, or lets the round be sent.
        self.ready([ASK, MULTI_ASK])
        before = self.log_bytes()
        second = dict(MULTI, recommended_picks=["A heat sensor", "A wind vane"])
        done = self.ask([ITEM, second])
        self.assert_refused_and_nothing_written(done, before, MULTI_ASK)
        self.assertIn("recommended_picks", done.stderr)

    def test_a_refused_item_sends_no_question_that_waited(self):
        # Scenario: An item that the checks refuse
        # Fails when: a refused round still sends the questions of the run that waited from before.
        self.ready([ASK, ASK_TWO])
        self.record("add", "question", "--ask", ASK, "--background", ITEM["background"],
                    "--choice", "A file", "--choice", "A table", *FOUR_NO)
        before = self.log_bytes()
        done = self.ask([{k: v for k, v in ITEM_TWO.items() if k != "background"}])
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), before)
        self.assert_not_called()


class RoundThatHoldsAHomePathTest(RoundBase):
    def write_question_as_another_writer(self, background):
        """A question written by `context-record` under another home folder, so that the home folder of
        the send stands in its background as written."""
        env = self.env()
        env["HOME"] = os.path.join(self.base, "another-home")
        done = subprocess.run([sys.executable, RECORD, "add", "question", "--ask", ASK, "--background",
                               background, "--choice", "A file", "--choice", "A table", *FOUR_NO,
                               "--run", self.run_dir],
                              capture_output=True, text=True, env=env, cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_waiting_question_with_a_home_path_is_not_sent(self):
        # Scenario: A round that holds a home path
        # Guard: S1 refuses this round already; the test holds the refusal while S2 rebuilds the message.
        # Fails when: a round whose block holds a path under the home folder is sent, the exit code is not
        # 1, standard error does not say that the message would hold a home path, or the log changes.
        self.ready()
        self.write_question_as_another_writer(
            "The trap writes its nights to %s." % os.path.join(self.home, "traps", "nights.log"))
        before = self.log_bytes()
        done = self.send("ask", "--run", self.run_dir)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertRegex(done.stderr.lower(), r"home (folder|path)")
        self.assert_not_called()
        self.assertEqual(self.log_bytes(), before)

    def test_a_path_beside_the_home_folder_is_sent(self):
        # Scenario: A round that holds a home path
        # Guard: the first value out of the rule; S1 sends it already.
        # Fails when: a path that only starts with the name of the home folder (a sibling folder) is taken
        # for a path under it, and the round is refused.
        self.ready()
        beside = self.home + "-archive"
        self.write_question_as_another_writer("The old nights stand in %s." % os.path.join(beside, "nights.log"))
        done = self.send("ask", "--run", self.run_dir)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(len(self.calls()), 1, self.calls())
        self.assertIn(beside, self.bodies()[0])


class FileThatDoesNotParseTest(RoundBase):
    def ask_text(self, text):
        path = os.path.join(self.base, "round.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return self.send("ask", "--run", self.run_dir, "--file", path)

    def test_a_file_that_is_no_json_exits_2(self):
        # Scenario: A file that does not parse
        # Guard: S1 refuses such a file already; the test holds the exit code of the public contract.
        # Fails when: a file that is no JSON exits other than 2, writes to the log or calls Plannotator.
        self.ready()
        before = self.log_bytes()
        done = self.ask_text("ask: Which store holds the sightings?\n")
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(self.log_bytes(), before)
        self.assert_not_called()

    def test_a_json_object_that_is_no_list_exits_2(self):
        # Scenario: A file that does not parse
        # Guard: the edge of the rule next to a list; S1 refuses it already.
        # Fails when: one JSON object, the form of a single item, is taken as a round of one question.
        self.ready()
        before = self.log_bytes()
        done = self.ask_text(json.dumps(ITEM))
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(self.log_bytes(), before)
        self.assert_not_called()


class PlannotatorRefusesTheSendTest(RoundBase):
    """Scenario Plannotator refuses the send: a round of two questions, and Plannotator exits 1."""

    def setUp(self):
        super().setUp()
        self.start()
        self.link()
        self.answer(REFUSED)
        self.done = self.ask([ITEM, ITEM_TWO])

    def test_the_exit_code_is_1_and_standard_error_holds_the_code_and_the_message(self):
        # Scenario: Plannotator refuses the send
        # Fails when: a refused send exits other than 1, or standard error lacks the code or the message
        # that Plannotator wrote.
        self.assertEqual(self.done.returncode, 1, self.done.stdout + self.done.stderr)
        self.assertIn(REFUSED["message"], self.done.stderr)
        self.assertIn(REFUSED["code"], self.done.stderr)

    def test_standard_output_holds_both_questions_with_lettered_choices(self):
        # Scenario: Plannotator refuses the send
        # Fails when: a refused send prints no chat form on standard output, or one that lacks a question
        # of the round or the letters of its choices.
        self.assertEqual(self.done.returncode, 1, self.done.stdout + self.done.stderr)
        self.assert_lettered(self.done.stdout, ASK, ["A file", "A table"])
        self.assert_lettered(self.done.stdout, ASK_TWO, ["The camera clock", "The report clock"])
        self.assertNotIn(":::question", self.done.stdout)

    def test_the_log_holds_both_questions_and_no_status_sent(self):
        # Scenario: Plannotator refuses the send
        # Fails when: a refused send writes a `status` `sent`, or leaves a question of the round unwritten.
        self.assertEqual(self.done.returncode, 1, self.done.stdout + self.done.stderr)
        self.assertEqual([q["body"]["ask"] for q in self.records("question")], [ASK, ASK_TWO])
        self.assertEqual(self.sent_statuses(), [])

    def test_a_program_that_cannot_run_prints_the_chat_form_and_exits_1(self):
        # Scenario: Plannotator refuses the send
        # Fails when: a send that fails because the program of Plannotator cannot run exits other than 1,
        # prints no chat form, or writes a `status` `sent`.
        missing = os.path.join(self.base, "no-such-plannotator")
        done = self.send("ask", "--run", self.run_dir, env=self.env(program=missing))
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assert_lettered(done.stdout, ASK, ["A file", "A table"])
        self.assert_lettered(done.stdout, ASK_TWO, ["The camera clock", "The report clock"])
        self.assertEqual(self.sent_statuses(), [])


class RoundIsSentAgainTest(RoundBase):
    def test_the_same_two_blocks_go_out_under_the_same_key(self):
        # Scenario: The round is sent again
        # Guard: S1 writes each question before its send and keys a round by its questions, so the resend
        # holds already; the test holds it while S2 adds the chat form to the failed send.
        # Fails when: `ask` with no `--file` after a refused send sends other blocks, or another
        # idempotency key, than the refused send, or writes other than one `status` `sent` per question.
        self.start()
        self.link()
        self.answer(REFUSED)
        first = self.ask([ITEM, ITEM_TWO])
        self.assertEqual(first.returncode, 1, first.stdout + first.stderr)
        # A `validation_error` on the call with the list is tried again with no list, so the refused send
        # may be two calls; the send again is the one call after them.
        refused = len(self.calls())
        self.answer({"result": result([ASK, ASK_TWO])})
        again = self.send("ask", "--run", self.run_dir)
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        calls = [self.sent_json(c) for c in self.calls()]
        self.assertEqual(len(calls), refused + 1, calls)
        self.assertEqual(blocks_of(calls[-1]["body"]), blocks_of(calls[0]["body"]))
        self.assertEqual(len(blocks_of(calls[-1]["body"])), 2, calls[-1]["body"])
        self.assertEqual(calls[-1]["idempotency_key"], calls[0]["idempotency_key"])
        self.assertEqual(sorted(s["about"][0] for s in self.sent_statuses()), sorted(self.question_ids()))

    def test_done_when_a_round_of_three_kinds_is_refused_then_sent_under_the_same_key(self):
        # Scenario: The round is sent again (the Done when line of S2)
        # Guard: S1 holds the resend already; the test holds it for a round of the three kinds.
        # Fails when: a round of a single, a multi and a text question that Plannotator refused leaves a
        # question unwritten or one sent, or the same command with no file sends them as more than one
        # message or under another key.
        self.start()
        self.link()
        self.answer(REFUSED)
        first = self.ask([ITEM, MULTI, TEXT])
        self.assertEqual(first.returncode, 1, first.stdout + first.stderr)
        self.assertEqual(len(self.question_ids()), 3, self.records("question"))
        self.assertEqual(self.sent_statuses(), [])
        refused = len(self.calls())
        self.answer({"result": result([ASK, MULTI_ASK, TEXT_ASK])})
        again = self.send("ask", "--run", self.run_dir)
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        calls = [self.sent_json(c) for c in self.calls()]
        self.assertEqual(len(calls), refused + 1, calls)
        self.assertEqual(first_lines(calls[-1]["body"]), [ASK, MULTI_ASK, TEXT_ASK], calls[-1]["body"])
        self.assertEqual(calls[-1]["idempotency_key"], calls[0]["idempotency_key"])
        self.assertEqual(len(self.sent_statuses()), 3, self.sent_statuses())


class ReplayedSendTest(RoundBase):
    READER_SOURCE = "inbox:%s/%s#5"

    def waiting_questions(self, prompts):
        ids = []
        for ask in prompts:
            ids.append(self.record("add", "question", "--ask", ask, "--background", ITEM["background"],
                                   "--choice", "A file", "--choice", "A table", *FOUR_NO))
        return ids

    def test_a_replay_of_a_round_whose_questions_hold_a_status_gives_no_new_status(self):
        # Scenario: A replayed send is recorded once
        # Fails when: a send that Plannotator names as replayed writes a second `status` `sent` for a
        # question that holds one already, or exits other than 0.
        self.start()
        self.link()
        ids = self.waiting_questions([ASK, ASK_TWO])
        keys = [KEY, "q-00000001"]
        writer = [[sys.executable, RECORD, "add", "status", "--state", "sent", "--ref", "%s/%s" % (MESSAGE, k),
                   "--about", i, "--by", "tool", "--source", self.READER_SOURCE % (MESSAGE, k),
                   "--run", self.run_dir] for i, k in zip(ids, keys)]
        self.answer({"run": writer, "result": result([ASK, ASK_TWO], replayed=True)})
        done = self.send("ask", "--run", self.run_dir)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(len(self.calls()), 1, self.calls())
        statuses = self.records("status")
        self.assertEqual(len(statuses), 2, statuses)
        self.assertEqual([s["source"] for s in statuses],
                         [self.READER_SOURCE % (MESSAGE, k) for k in keys], statuses)

    def test_a_replay_of_a_round_with_no_status_records_each_question_once(self):
        # Scenario: A replayed send is recorded once
        # Guard: the other side of the rule; S1 records a replayed send already.
        # Fails when: a send that Plannotator names as replayed, for questions that hold no status, writes
        # no `status` `sent`, or two for one question.
        self.start()
        self.link()
        ids = self.waiting_questions([ASK, ASK_TWO])
        self.answer({"result": result([ASK, ASK_TWO], replayed=True)})
        done = self.send("ask", "--run", self.run_dir)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(sorted(s["about"][0] for s in self.sent_statuses()), sorted(ids))


class RoundWithPlannotatorOffTest(RoundBase):
    def test_the_round_is_printed_in_the_chat_form_and_not_sent(self):
        # Scenario: A round with Plannotator off
        # Fails when: with `global.plannotator: off` the command calls Plannotator, prints no lettered
        # chat form, exits other than 0, leaves the question unwritten or writes a `status` `sent`.
        self.ready()
        self.switch_off()
        done = self.ask()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_lettered(done.stdout, ASK, ["A file", "A table"])
        self.assert_not_called()
        self.assertEqual([q["body"]["ask"] for q in self.records("question")], [ASK])
        self.assertEqual(self.sent_statuses(), [])

    def test_the_chat_form_is_that_of_the_cards_print(self):
        # Scenario: A round with Plannotator off
        # Fails when: the printed round differs from the chat form that `context-print cards --chat`
        # prints for the same question (a card of several picks included), or holds an Inbox block.
        self.ready()
        self.switch_off()
        done = self.ask([ITEM, MULTI])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        printed = self.cards_of_copy(chat=True)
        self.assertEqual(printed.returncode, 0, printed.stderr)
        self.assertIn(printed.stdout.strip(), done.stdout)
        self.assertNotIn(":::question", done.stdout)

    def test_a_run_with_no_thread_is_printed_with_the_switch_off(self):
        # Scenario: A round with Plannotator off
        # Fails when: with the switch off, a run with no `thread` event is refused as with the switch on,
        # though nothing is sent.
        self.start()
        self.switch_off()
        done = self.ask()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_lettered(done.stdout, ASK, ["A file", "A table"])
        self.assert_not_called()


class ShellNamesNoSessionTest(RoundBase):
    def setUp(self):
        super().setUp()
        self.ready()
        self.done = self.ask(env=self.no_session_env())

    def test_the_body_is_printed_with_its_key_and_not_sent(self):
        # Scenario: The shell names no session
        # Fails when: with no CLAUDE_CODE_SESSION_ID the command calls Plannotator, exits other than 0,
        # prints no question block, or prints no `idempotency_key:` line on standard error.
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        self.assert_not_called()
        self.assertEqual(first_lines(self.done.stdout), [ASK], self.done.stdout)
        self.assertTrue(self.key_line(self.done.stderr))

    def test_the_question_is_written_and_no_status_sent(self):
        # Scenario: The shell names no session
        # Fails when: the print writes a `status` `sent`, or leaves the question of the file unwritten.
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        self.assertEqual([q["body"]["ask"] for q in self.records("question")], [ASK])
        self.assertEqual(self.sent_statuses(), [])

    def test_the_printed_block_and_key_are_those_of_the_cards_print(self):
        # Scenario: The shell names no session
        # Fails when: the printed body or its key differs from the block and the key that
        # `context-print cards` gives for the same question, so a session that sends it by hand posts
        # another round.
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        printed = self.cards_of_copy()
        self.assertEqual(printed.returncode, 0, printed.stderr)
        self.assertIn(printed.stdout.strip(), self.done.stdout)
        self.assertEqual(self.key_line(self.done.stderr), self.key_line(printed.stderr))


class RealPlannotatorRoundTest(unittest.TestCase):
    """Scenario A round through the real plannotator.

    Plannotator runs in its own test mode, as in RealInboxTest of maintainer/test_context_inbox.py:
    PLANNOTATOR_TEST_SANDBOX with a scratch HOME, PLANNOTATOR_TEST_INBOX_ON for a scratch data folder named
    by PLANNOTATOR_DATA_DIR, and PLANNOTATOR_INBOX_CONNECT=0. The environment is built from nothing but
    PATH and TMPDIR, so no session id, no CONTEXT_PLANNOTATOR and no data folder of the shell reach it; the
    shell of `context-send` names a made-up session, so that the command sends. The scratch Inbox is
    stopped with the same environment. The test is skipped where `plannotator` is not installed.
    """

    SESSION = "s2-real-plannotator-send-test"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = os.path.realpath(tmp.name)
        self.home = os.path.join(self.base, "home")
        self.repo = os.path.join(self.base, "repo")
        self.data = os.path.join(self.base, "pdata")
        for folder in (self.home, self.repo, self.data):
            os.makedirs(folder)
        subprocess.run(["git", "init", "-q", self.repo], check=True)
        with open(os.path.join(self.repo, "i2c.yaml"), "w", encoding="utf-8") as f:
            f.write("global:\n  plannotator: on\n")
        self.run_dir = os.path.join(self.home, ".i2c", "runs", self.repo.replace("/", "-"), "s2-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")
        self.addCleanup(self.stop_inbox)

    def env(self, session=False):
        env = {"PATH": os.environ.get("PATH", ""), "TMPDIR": tempfile.gettempdir(), "HOME": self.home,
               "PLANNOTATOR_DATA_DIR": self.data, "PLANNOTATOR_TEST_SANDBOX": "1",
               "PLANNOTATOR_TEST_INBOX_ON": "1", "PLANNOTATOR_INBOX_CONNECT": "0"}
        if session:
            env["CLAUDE_CODE_SESSION_ID"] = self.SESSION
        return env

    def run_here(self, args, session=False):
        return subprocess.run(args, capture_output=True, text=True, env=self.env(session), cwd=self.repo,
                              timeout=120)

    def stop_inbox(self):
        if os.path.exists(os.path.join(self.data, "inbox", "inbox.json")):
            self.run_here(["plannotator", "inbox", "stop"])

    def records(self, type_):
        with open(self.log, encoding="utf-8") as f:
            return [r for r in (json.loads(x) for x in f if x.strip()) if r["type"] == type_]

    def scratch_text(self):
        found = []
        for folder, _dirs, names in os.walk(self.data):
            for name in names:
                if name.endswith(".jsonl"):
                    with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as f:
                        found.append(f.read())
        return "\n".join(found)

    @unittest.skipUnless(shutil.which("plannotator"), "Plannotator is not installed")
    def test_real_plannotator_round_is_read_back_with_no_second_status(self):
        # Scenario: A round through the real plannotator
        # Guard: S1 sends a round of one pick and its reader writes no second status already; the test
        # holds both against the real program, for a round of the three kinds.
        # Fails when: the real `plannotator` does not take the round of the command, the round does not
        # land in the scratch Inbox, or `context-inbox read` writes a second `status` `sent` for a card
        # that the command recorded.
        first = self.run_here(["plannotator", "inbox", "call", "--session", self.SESSION, "send_message",
                               json.dumps({"body": "The first message of a made-up thread of the S2 test.",
                                           "project_path": self.repo})])
        self.assertEqual(first.returncode, 0, first.stderr)
        thread = json.loads(first.stdout)["thread_id"]
        for args in (["add", "event", "--kind", "started", "--step", "idea"],
                     ["add", "event", "--kind", "thread", "--thread", thread]):
            done = self.run_here([sys.executable, RECORD, *args, "--run", self.run_dir])
            self.assertEqual(done.returncode, 0, done.stderr)
        path = os.path.join(self.base, "round.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump([ITEM, MULTI, TEXT], f)
        sent = self.run_here([sys.executable, SEND, "ask", "--run", self.run_dir, "--file", path], session=True)
        self.assertEqual(sent.returncode, 0, sent.stdout + sent.stderr)
        message = sent.stdout.split()[1]
        self.assertIn(message, self.scratch_text(), "the round is not in the scratch Inbox")
        self.assertEqual(len(self.records("status")), 3, self.records("status"))
        read = self.run_here([sys.executable, INBOX, "read", "--run", self.run_dir, "--data-dir", self.data])
        self.assertEqual(read.returncode, 0, read.stdout + read.stderr)
        statuses = [s for s in self.records("status") if s["body"].get("state") == "sent"]
        self.assertEqual(len(statuses), 3, statuses)
        self.assertEqual({s["source"] for s in statuses}, {"tool:context-send"})
        self.assertTrue(all(s["body"]["ref"].startswith(message + "/") for s in statuses), statuses)


# Slice S3 of message-tool: a free message, and where a run talks.
#
# Expected values come from the delta spec context-send (the requirements "say sends a free message", "A
# message goes to the thread of the run under one key" and "With the switch off or with no session the
# command prints") and from the block The send command of the interface sheet. The scenarios of the delta
# spec plannotator-inbox that S3 delivers are rules of skill text and of what a session sends, which no
# seam reaches (the seam map, The text of the skills), so they have no test here.
#
# Assumptions of S3:
# - "Unchanged" is byte for byte: the body that Plannotator received equals the text of the file, its last
#   newline included.
# - A free message "in the thread of the run" is a send whose `reply_to` is the thread of the newest
#   `thread` event, as for a round (the interface sheet: with no `--reply-to`, the message is a reply in
#   that thread); with `--reply-to M` the `reply_to` is M.
# - `--attach` and `--pull` reach Plannotator as the lists `attachments` and `pulls` of the JSON on standard
#   input, each value as it was given (`plan.md` stays `plan.md`), as the interface sheet names them.
# - The line of a free message holds the word `say` and the message id and nothing else, since `say`
#   writes no record (the interface sheet: the word, the message id, and the id of each record written).
# - With the switch off, the requirement of the switch holds for `say` as for a round: Plannotator is not
#   called, and a run with no `thread` event is no refusal.
# - A missing file is named on standard error by its path, which the refusal of an unknown word does not
#   hold; this tells the refusal of the built word from the refusal of today.

NOTE = ("S2 of the camera trap is closed, and its tests pass.\n"
        "\n"
        "The next slice adds the rain gauge; nothing waits on you.\n")
ACTION = (":::action\n"
          "Merge the release pull request of the camera trap\n"
          "The release holds S1 and S2. I close this item when the merge is done.\n"
          "\n"
          "Stopped: the run waits for the merge\n"
          "Watching: the state of the pull request; I close this item when it is merged\n"
          ":::\n")
REPLY_TO = "msg_01HXSAYREPLYTARGET0000000"
SAY_MESSAGE = "msg_01HXSAYFREEMESSAGE0000000"
PULL = "owner/repo#12"


class SayBase(RoundBase):
    def note_file(self, text=NOTE, name="note.md"):
        path = os.path.join(self.base, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def take_message(self):
        """The stand-in takes a free message: a result with no question entries."""
        self.answer({"result": result([], message=SAY_MESSAGE)})

    def say_ready(self):
        """A run with a thread, the stand-in set to take one free message."""
        self.start()
        self.link()
        self.take_message()

    def say(self, *extra, text=NOTE, env=None):
        return self.send("say", "--run", self.run_dir, "--file", self.note_file(text), *extra, env=env)

    def one_send(self):
        calls = self.calls()
        self.assertEqual(len(calls), 1, calls)
        return self.sent_json(calls[0])


class FreeMessageTest(SayBase):
    def test_plannotator_received_one_message_whose_body_is_the_text_of_the_file(self):
        # Scenario: A free message
        # Fails when: `say` sends no message, more than one, a message by another call than
        # `inbox call --session <session> send_message -`, or a body that differs from the text of the file
        # in any byte.
        self.say_ready()
        done = self.say()
        calls = self.calls()
        self.assertEqual(len(calls), 1, done.stdout + done.stderr)
        self.assertEqual(calls[0]["argv"], ["inbox", "call", "--session", SESSION, "send_message", "-"])
        self.assertEqual(self.sent_json(calls[0]).get("body"), NOTE)

    def test_the_message_goes_to_the_thread_of_the_newest_thread_event(self):
        # Scenario: A free message
        # Fails when: a free message with no `--reply-to` goes to an older thread of the run, or names no
        # thread.
        self.start()
        self.link(OLD_THREAD, "Wombat count, first try")
        self.link(THREAD, "Wombat count")
        self.take_message()
        done = self.say()
        self.assertEqual(len(self.calls()), 1, done.stdout + done.stderr)
        self.assertEqual(self.one_send().get("reply_to"), THREAD)

    def test_the_exit_code_is_0_and_one_line_names_say_and_the_message_id(self):
        # Scenario: A free message
        # Fails when: a sent free message exits other than 0, or standard output is not one line of the
        # word `say` and the message id that Plannotator gave.
        self.say_ready()
        done = self.say()
        self.assertEqual(done.stdout.split(), ["say", SAY_MESSAGE], done.stdout + done.stderr)
        self.assertEqual(len(done.stdout.splitlines()), 1, done.stdout)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_the_log_is_unchanged(self):
        # Scenario: A free message
        # Fails when: a sent free message writes a record to the log of the run.
        self.say_ready()
        before = self.log_bytes()
        done = self.say()
        self.assertEqual(len(self.calls()), 1, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), before)


class FreeMessageWithActionItemTest(SayBase):
    def test_the_body_holds_the_action_block_unchanged(self):
        # Scenario: A free message with an action item
        # Fails when: the `:::action` block of the file does not reach Plannotator as it stands in the
        # file, a line of it changed, dropped or moved.
        self.say_ready()
        done = self.say(text="The run is parked until the release is merged.\n\n" + ACTION)
        self.assertEqual(len(self.calls()), 1, done.stdout + done.stderr)
        self.assertIn(ACTION, self.one_send().get("body", ""))


class MissingFileTest(SayBase):
    def test_a_missing_file_exits_2_names_the_file_and_calls_no_plannotator(self):
        # Scenario: A missing file
        # Fails when: `say` with a `--file` that does not exist exits other than 2, calls Plannotator, or
        # gives a refusal that does not name the file (the refusal of an unknown word exits 2 too).
        self.say_ready()
        before = self.log_bytes()
        missing = os.path.join(self.base, "no-such-note.md")
        done = self.send("say", "--run", self.run_dir, "--file", missing)
        self.assertIn("no-such-note.md", done.stderr)
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assert_not_called()
        self.assertEqual(self.log_bytes(), before)


class FreeMessageWithPlannotatorOffTest(SayBase):
    def test_the_text_of_the_file_is_printed_and_not_sent(self):
        # Scenario: A free message with Plannotator off
        # Fails when: with `global.plannotator: off` `say` does not print the text of the file on standard
        # output, exits other than 0, calls Plannotator or writes to the log.
        self.say_ready()
        self.switch_off()
        before = self.log_bytes()
        done = self.say()
        self.assertIn(NOTE, done.stdout, done.stderr)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_not_called()
        self.assertEqual(self.log_bytes(), before)

    def test_a_run_with_no_thread_is_printed_with_the_switch_off(self):
        # Scenario: A free message with Plannotator off
        # Fails when: with the switch off, `say` in a run with no `thread` event is refused as with the
        # switch on, though nothing is sent.
        self.start()
        self.switch_off()
        self.take_message()
        done = self.say()
        self.assertIn(NOTE, done.stdout, done.stderr)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_not_called()


class PrintOptionTest(SayBase):
    def test_say_with_print_prints_the_text_and_calls_no_plannotator(self):
        # Scenario: The print option
        # Fails when: `say --print` in a shell that names a session sends the message, prints other than
        # the text of the file, exits other than 0 or writes to the log.
        self.say_ready()
        before = self.log_bytes()
        done = self.say("--print")
        self.assertIn(NOTE, done.stdout, done.stderr)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_not_called()
        self.assertEqual(self.log_bytes(), before)

    def test_say_in_a_shell_that_names_no_session_prints_the_text(self):
        # Scenario: The print option
        # Fails when: `say` with no CLAUDE_CODE_SESSION_ID and no `--print` calls Plannotator, prints other
        # than the text of the file, or exits other than 0 (the requirement prints in both cases).
        self.say_ready()
        done = self.say(env=self.no_session_env())
        self.assertIn(NOTE, done.stdout, done.stderr)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_not_called()

    def test_ask_with_print_prints_the_body_and_its_key_and_calls_no_plannotator(self):
        # Scenario: The print option
        # Guard: `ask` takes `--print` since S2; the requirement holds for every word, and S3 must keep it.
        # Fails when: `ask --print` in a shell that names a session sends the round, prints no question
        # block or no `idempotency_key:` line, exits other than 0, or writes a `status` `sent`.
        self.ready()
        done = self.send("ask", "--run", self.run_dir, "--file", self.round_file([ITEM]), "--print")
        self.assertEqual(first_lines(done.stdout), [ASK], done.stdout + done.stderr)
        self.assertTrue(self.key_line(done.stderr))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_not_called()
        self.assertEqual(self.sent_statuses(), [])


class ReplyAttachmentAndPullTest(SayBase):
    def setUp(self):
        super().setUp()
        with open(os.path.join(self.repo, "plan.md"), "w", encoding="utf-8") as f:
            f.write("The plan of the camera trap.\n")
        with open(os.path.join(self.repo, "design.md"), "w", encoding="utf-8") as f:
            f.write("The design of the camera trap.\n")

    def test_say_passes_the_reply_the_attachment_and_the_pull_request(self):
        # Scenario: A reply, an attachment and a pull request
        # Fails when: the send of `say --reply-to M --attach plan.md --pull owner/repo#12` does not reply
        # to M, lacks `plan.md` among its attachments or `owner/repo#12` among its pull requests.
        self.say_ready()
        done = self.say("--reply-to", REPLY_TO, "--attach", "plan.md", "--pull", PULL)
        self.assertEqual(len(self.calls()), 1, done.stdout + done.stderr)
        sent = self.one_send()
        self.assertEqual(sent.get("reply_to"), REPLY_TO)
        self.assertIn("plan.md", sent.get("attachments") or [])
        self.assertIn(PULL, sent.get("pulls") or [])

    def test_say_passes_done_and_supersedes_as_lists_in_their_order(self):
        # Scenario: A free message that closes an item
        # Fails when: `say --done msg_1/a-1 --supersedes msg_1/q-2 --supersedes msg_2` is refused, or its
        # message does not hold `done` as the list of `msg_1/a-1` and `supersedes` as the list of
        # `msg_1/q-2` and `msg_2`, in that order.
        self.say_ready()
        done = self.say("--done", "msg_1/a-1", "--supersedes", "msg_1/q-2", "--supersedes", "msg_2")
        self.assertEqual(len(self.calls()), 1, done.stdout + done.stderr)
        sent = self.one_send()
        self.assertEqual(sent.get("done"), ["msg_1/a-1"], sent)
        self.assertEqual(sent.get("supersedes"), ["msg_1/q-2", "msg_2"], sent)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_say_passes_each_done_as_often_as_given(self):
        # Scenario: A free message that closes an item (the rule: each option as often as needed)
        # Fails when: `say` with two `--done` passes on only the last item to close, or adds a list
        # `supersedes` that no option gave.
        self.say_ready()
        done = self.say("--done", "msg_1/a-1", "--done", "msg_2/a-3")
        self.assertEqual(len(self.calls()), 1, done.stdout + done.stderr)
        sent = self.one_send()
        self.assertEqual(sent.get("done"), ["msg_1/a-1", "msg_2/a-3"], sent)
        self.assertNotIn("supersedes", sent)

    def test_say_with_neither_option_sends_neither_list(self):
        # Scenario: A free message that closes an item (the other side: no option, no list)
        # Guard: `say` sends neither key today; the test holds it while the two options are added.
        # Fails when: `say` with no `--done` and no `--supersedes` sends a message that holds the key `done`
        # or the key `supersedes`, even as an empty list.
        self.say_ready()
        done = self.say()
        self.assertEqual(len(self.calls()), 1, done.stdout + done.stderr)
        sent = self.one_send()
        self.assertNotIn("done", sent)
        self.assertNotIn("supersedes", sent)

    def test_say_passes_each_attachment_and_each_pull_request_as_often_as_given(self):
        # Scenario: A reply, an attachment and a pull request
        # Fails when: `say` with two `--attach` and two `--pull` passes on only one of each, or one twice.
        self.say_ready()
        done = self.say("--attach", "plan.md", "--attach", "design.md",
                        "--pull", PULL, "--pull", "owner/repo#13")
        self.assertEqual(len(self.calls()), 1, done.stdout + done.stderr)
        sent = self.one_send()
        self.assertEqual(sorted(sent.get("attachments") or []), ["design.md", "plan.md"])
        self.assertEqual(sorted(sent.get("pulls") or []), [PULL, "owner/repo#13"])

    def test_ask_passes_the_reply_the_attachments_and_the_pull_request(self):
        # Scenario: A reply, an attachment and a pull request
        # Guard: `ask` passes the three options on since S1; the requirement holds for every message, and
        # S3 must keep it.
        # Fails when: the send of a round with `--reply-to M`, two `--attach` and `--pull owner/repo#12`
        # does not reply to M, or lacks an attachment or the pull request.
        self.ready()
        done = self.send("ask", "--run", self.run_dir, "--file", self.round_file([ITEM]),
                         "--reply-to", REPLY_TO, "--attach", "plan.md", "--attach", "design.md", "--pull", PULL)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        sent = self.one_send()
        self.assertEqual(sent.get("reply_to"), REPLY_TO)
        self.assertEqual(sorted(sent.get("attachments") or []), ["design.md", "plan.md"])
        self.assertEqual(sent.get("pulls"), [PULL])


# Slice S4 of message-tool: the word `stage`, the record it writes and the opener of a design level.
# Expected values come from the delta spec context-send of the change (A stage opener goes out where the
# phase has one; stage records the stage of a run) and from the block The send command of its interface
# sheet. The stage names of the phases are those of docs/reference/README.md, The phases and their stages.
#
# Assumptions:
# - The diagram of an opener is a fenced block ```mermaid of the body. A stage is a node with its name as
#   its label (`A[Intake]`, `A["Intake"]` or `A(Intake)`), and the stages stand in the order of the phase
#   by the first place of each node in the text. A mark is a class of Mermaid (a `class <ids> <name>` line
#   or `<id>:::<name>`) or a `style <id> <css>` line, as the diagram of design.md marks the stages with
#   `class A,B,C done` and `class D now`. The names of the classes are free: the test asks that the stages
#   before the named one share one mark, that the named one has a mark of its own, and that the stages
#   after it hold neither.
# - The line of a stage is the word `stage`, then the message id where a message was sent, then the id of
#   the record, as words of their own (the interface sheet: the word, the message id, and the id of each
#   record written; a stage with no opener prints the word and the id of the record).
# - With the switch off, the line of the stages names each stage of the phase in its order, with the
#   current one alone in square brackets; standard output may hold other lines beside it.
IDEA_STAGES = ("Intake", "Facts", "Product design", "Architecture design", "Program design",
               "Slices and tests", "Write", "Checks and gate")
BUILD_STAGES = ("Intake", "Set-up", "Tests first", "Code", "Whole suite and docs", "Report and hand-off")
STAGE_MESSAGE = "msg_01HXSTAGEOPENER000000000"
WORDS = ("The design of the camera trap reads its sightings from one file; the questions of this level\n"
         "settle the parts that write it.\n")
NODE = re.compile(r"\b([A-Za-z][\w-]*)\s*(?:\[\"?([^\]\"]+)\"?\]|\(\"?([^)\"]+)\"?\))")
INLINE_CLASS = re.compile(r"\b([A-Za-z][\w-]*)(?:\[[^\]]*\]|\([^)]*\))?:::([\w-]+)")


def mermaid_of(body):
    """The text of the first fenced Mermaid block of a body, or None."""
    found = re.search(r"(?ms)^```mermaid[ \t]*\n(.*?)^```[ \t]*$", body)
    return found.group(1) if found else None


def stages_and_marks(diagram):
    """The labels of the nodes of a Mermaid flowchart in the order of their first place, and the marks of
    each label: the names of its classes and the text of each `style` line of its node."""
    order, label_of, marks = [], {}, {}
    for node in NODE.finditer(diagram):
        ident, label = node.group(1), (node.group(2) or node.group(3)).strip()
        if ident not in label_of:
            label_of[ident] = label
            order.append(ident)
    for found in INLINE_CLASS.finditer(diagram):
        marks.setdefault(found.group(1), set()).add("class:" + found.group(2))
    for line in diagram.splitlines():
        found = re.match(r"\s*class\s+([\w,\s-]+?)\s+([\w-]+)\s*;?\s*$", line)
        if found:
            for ident in re.split(r"[\s,]+", found.group(1).strip()):
                marks.setdefault(ident, set()).add("class:" + found.group(2))
        found = re.match(r"\s*style\s+([\w-]+)\s+(.+?)\s*;?\s*$", line)
        if found:
            marks.setdefault(found.group(1), set()).add("style:" + found.group(2))
    return [label_of[i] for i in order], {label_of[i]: frozenset(marks.get(i, ())) for i in order}


class StageBase(SayBase):
    def stage_ready(self):
        """A run of the Idea phase with a thread, the stand-in set to take one message."""
        self.start()
        self.link()
        self.answer({"result": result([], message=STAGE_MESSAGE)})

    def stage(self, name, *extra, env=None):
        return self.send("stage", name, "--run", self.run_dir, *extra, env=env)

    def one_stage_record(self):
        found = self.records("stage")
        self.assertEqual(len(found), 1, found)
        return found[0]

    def opener_body(self, done):
        calls = self.calls()
        self.assertEqual(len(calls), 1, done.stdout + done.stderr)
        self.assertEqual(calls[0]["argv"], ["inbox", "call", "--session", SESSION, "send_message", "-"])
        return self.sent_json(calls[0])["body"]

    def assert_marked(self, body, stages, current):
        """The body holds a Mermaid diagram of the stages in order, the ones before `current` marked as
        done, `current` marked as current, the ones after it marked as neither."""
        diagram = mermaid_of(body)
        self.assertIsNotNone(diagram, "the body holds no ```mermaid block:\n%s" % body)
        labels, marks = stages_and_marks(diagram)
        self.assertEqual(labels, list(stages), diagram)
        before = stages[:stages.index(current)]
        after = stages[stages.index(current) + 1:]
        done_mark = frozenset()  # the first stage of a phase has no stage before it to mark as done
        if before:
            done_marks = {marks[s] for s in before}
            self.assertEqual(len(done_marks), 1,
                             "the stages before %s are not marked alike:\n%s" % (current, diagram))
            done_mark = done_marks.pop()
            self.assertTrue(done_mark, "the stages before %s hold no mark:\n%s" % (current, diagram))
        self.assertTrue(marks[current], "%s holds no mark:\n%s" % (current, diagram))
        self.assertNotEqual(marks[current], done_mark, "%s is marked as a stage done:\n%s" % (current, diagram))
        for stage in after:
            self.assertFalse(marks[stage] & (done_mark | marks[current]),
                             "%s, after %s, is marked as done or current:\n%s" % (stage, current, diagram))


class DesignLevelOpensTest(StageBase):
    """Scenario A design level opens, one test for each of its outcomes, and the edges of the rule of the
    four design levels: Product design is the first stage with an opener, Slices and tests the last."""

    def setUp(self):
        super().setUp()
        self.stage_ready()
        self.done = self.stage("Architecture design")

    def test_the_log_holds_one_new_stage_record_with_the_name(self):
        # Scenario: A design level opens
        # Fails when: `stage "Architecture design"` writes no `stage` record, more than one, or one with
        # another name.
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        self.assertEqual(self.one_stage_record()["body"].get("name"), "Architecture design")

    def test_the_record_is_written_in_the_phase_of_the_newest_started_event(self):
        # Scenario: A design level opens
        # Fails when: the `stage` record of a run whose newest `started` event has the step `idea` stands
        # in another phase.
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        self.assertEqual(self.one_stage_record()["phase"], "idea")

    def test_plannotator_received_one_message_with_the_eight_stages_and_the_marks(self):
        # Scenario: A design level opens
        # Fails when: the opener is not one message, holds no Mermaid diagram, its diagram lacks one of the
        # eight stages of the Idea phase or holds them out of order, or Intake, Facts and Product design are
        # not marked as done and Architecture design as current.
        body = self.opener_body(self.done)
        self.assert_marked(body, IDEA_STAGES, "Architecture design")

    def test_the_opener_goes_to_the_thread_of_the_run(self):
        # Scenario: A design level opens
        # Fails when: the opener with no `--reply-to` names another thread than that of the newest `thread`
        # event of the run (the interface sheet: Where the message goes).
        self.opener_body(self.done)
        self.assertEqual(self.sent_json(self.calls()[0]).get("reply_to"), THREAD)

    def test_one_line_names_stage_the_message_and_the_record(self):
        # Scenario: A design level opens
        # Fails when: standard output is not one line, or the line is not the word `stage`, the message id
        # that Plannotator gave and the id of the `stage` record, or the exit code is not 0.
        self.assertEqual(self.done.returncode, 0, self.done.stderr)
        lines = self.done.stdout.splitlines()
        self.assertEqual(len(lines), 1, self.done.stdout)
        self.assertEqual(lines[0].split(), ["stage", STAGE_MESSAGE, self.one_stage_record()["id"]])


class FirstAndLastDesignLevelTest(StageBase):
    def test_product_design_opens_with_intake_and_facts_done(self):
        # Scenario: A design level opens
        # Fails when: Product design, the first design level and the first stage of the Idea phase with an
        # opener, sends no opener, or its diagram does not mark Intake and Facts as done and Product design
        # as current.
        self.stage_ready()
        done = self.stage("Product design")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_marked(self.opener_body(done), IDEA_STAGES, "Product design")

    def test_slices_and_tests_opens_with_the_four_stages_before_it_done(self):
        # Scenario: A design level opens
        # Fails when: Slices and tests, the last design level, sends no opener, or its diagram does not mark
        # the five stages before it as done and Slices and tests as current.
        self.stage_ready()
        done = self.stage("Slices and tests")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_marked(self.opener_body(done), IDEA_STAGES, "Slices and tests")


class StageWithNoOpenerTest(StageBase):
    def test_facts_writes_a_record_sends_nothing_and_prints_stage_and_the_id(self):
        # Scenario: A stage with no opener
        # Guard: the code calls no Plannotator at a stage with no opener today; the test holds the run with
        # no thread while the stage learns to update the checklist of a run that has one.
        # Fails when: `stage Facts` in the Idea phase of a run with no thread writes no `stage` record,
        # calls Plannotator, exits other than 0, or standard output is not one line of the word `stage` and
        # the id of the record.
        self.start()
        self.answer({"result": result([], message=STAGE_MESSAGE)})
        done = self.stage("Facts")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        record = self.one_stage_record()
        self.assertEqual(record["body"].get("name"), "Facts")
        self.assert_not_called()
        self.assertEqual(done.stdout.splitlines(), ["stage %s" % record["id"]])

    def test_write_after_the_last_design_level_sends_nothing(self):
        # Scenario: A stage with no opener (in a run with a thread, the update of the checklist of the
        # requirement stage updates the checklist of the thread)
        # Fails when: Write, the first stage after the four design levels, sends an opener, writes no
        # `stage` record, or makes no call of the action `steps` in a run with a thread.
        self.stage_ready()
        done = self.stage("Write")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.one_stage_record()["body"].get("name"), "Write")
        self.assertEqual(self.actions(), ["steps"], self.calls())

    def test_a_stage_of_the_build_takes_the_phase_of_the_newest_started_event(self):
        # Scenario: A stage with no opener
        # Fails when: in a run whose newest `started` event has the step `build`, after one of the step
        # `idea`, `stage "Tests first"` is refused, writes its record in another phase than `build` (the
        # requirement: in the phase of the newest `started` event), or sends a message where it updates the
        # checklist of the thread.
        self.stage_ready()
        self.record("add", "event", "--kind", "started", "--step", "build")
        done = self.stage("Tests first")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        record = self.one_stage_record()
        self.assertEqual((record["body"].get("name"), record["phase"]), ("Tests first", "build"))
        self.assertEqual(self.actions(), ["steps"], self.calls())


class StageNameThePhaseDoesNotHoldTest(StageBase):
    def assert_refused(self, done, before, stages):
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        for stage in stages:
            self.assertIn(stage, done.stderr)
        self.assertEqual(self.log_bytes(), before)
        self.assert_not_called()

    def test_fix_round_in_the_idea_phase_exits_2_and_names_the_stages_of_idea(self):
        # Scenario: A name that the phase does not hold
        # Fails when: `stage "Fix round"` in a run whose newest `started` event has the step `idea` exits
        # other than 2, its standard error does not name each of the eight stages of the Idea phase, it
        # writes to the log, or it calls Plannotator.
        self.stage_ready()
        before = self.log_bytes()
        self.assert_refused(self.stage("Fix round"), before, IDEA_STAGES)

    def test_a_stage_of_idea_in_a_build_run_names_the_stages_of_the_build(self):
        # Scenario: A name that the phase does not hold
        # Fails when: in a run whose newest `started` event has the step `build`, `stage "Architecture
        # design"` is taken by the phase of an older `started` event, or the refusal does not name the six
        # stages of the build.
        self.stage_ready()
        self.record("add", "event", "--kind", "started", "--step", "build")
        before = self.log_bytes()
        self.assert_refused(self.stage("Architecture design"), before, BUILD_STAGES)


class WordsAfterTheDiagramTest(StageBase):
    def test_the_body_holds_the_diagram_first_and_the_words_after_it(self):
        # Scenario: Words after the diagram
        # Fails when: the opener of `stage "Program design" --file words.md` lacks the diagram or the text
        # of words.md, or holds the text before the diagram.
        self.stage_ready()
        done = self.stage("Program design", "--file", self.note_file(WORDS, name="words.md"))
        self.assertEqual(done.returncode, 0, done.stderr)
        body = self.opener_body(done)
        self.assert_marked(body, IDEA_STAGES, "Program design")
        words = WORDS.strip()
        self.assertIn(words, body)
        fence = re.search(r"(?ms)^```mermaid[ \t]*\n.*?^```[ \t]*$", body)
        self.assertLess(fence.end(), body.index(words), body)


class OpenerWithPlannotatorOffTest(StageBase):
    def setUp(self):
        super().setUp()
        self.stage_ready()
        self.switch_off()
        self.done = self.stage("Product design")

    def test_the_log_holds_the_stage_record_and_plannotator_is_not_called(self):
        # Scenario: An opener with Plannotator off
        # Fails when: with `global.plannotator: off` `stage "Product design"` writes no `stage` record of
        # that name, exits other than 0, or calls Plannotator.
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        self.assertEqual(self.one_stage_record()["body"].get("name"), "Product design")
        self.assert_not_called()

    def test_one_line_names_the_stages_in_order_with_the_current_one_in_brackets(self):
        # Scenario: An opener with Plannotator off
        # Fails when: standard output holds no line that names the eight stages of the Idea phase, holds
        # more than one, names them out of order, or does not set Product design alone in square brackets.
        lines = [ln for ln in self.done.stdout.splitlines() if all(s in ln for s in IDEA_STAGES)]
        self.assertEqual(len(lines), 1, self.done.stdout + self.done.stderr)
        line = lines[0]
        places = [line.index(s) for s in IDEA_STAGES]
        self.assertEqual(places, sorted(places), line)
        self.assertEqual(re.findall(r"\[([^\]]*)\]", line), ["Product design"], line)


class DoneWhenStageTest(StageBase):
    def test_done_when_an_opener_of_architecture_design_and_the_resume_print_show_the_stage(self):
        # Scenario: Done when (`context-send stage "Architecture design"` writes a `stage` record and sends
        # an opener whose diagram marks Architecture design as current, `context-print resume` shows that
        # stage)
        # Fails when: the command writes no record of the stage, sends no opener with Architecture design
        # marked as current, or the resume print of the run holds no line with Architecture design.
        self.stage_ready()
        done = self.stage("Architecture design")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.one_stage_record()["body"].get("name"), "Architecture design")
        self.assert_marked(self.opener_body(done), IDEA_STAGES, "Architecture design")
        printed = subprocess.run([sys.executable, PRINT, "resume", "--run", self.run_dir], capture_output=True,
                                 text=True, env=self.env(), cwd=self.repo)
        self.assertEqual(printed.returncode, 0, printed.stderr)
        self.assertTrue([ln for ln in printed.stdout.splitlines() if "Architecture design" in ln],
                        printed.stdout)



# Slice S5 of message-tool: the option `--slice` of `stage`, and the checklist that the command builds for
# every message it sends. Expected values come from the delta spec context-send of the change (A stage of
# the build names its slice; The command builds the checklist of the thread; A step of a slice follows the
# log and the task file), from the delta spec plannotator-inbox (The checklist of a build holds one step per
# slice), and from the block The send command of the interface sheet. The states of a step and the limit of
# twelve steps come from evidence/plannotator-script-command/help.md (todo, doing, done; at most 12 steps).
# The change folders of these tests are made up.
#
# Assumptions:
# - The checklist is the list `steps` of the JSON on standard input of the stand-in, each step an object
#   with `step` (its name) and `status`, in the form of the evidence file. A step that is neither doing nor
#   done is `todo`.
# - The change folder of a run is `openspec/changes/<name of the run folder>/` under the working folder of
#   the command, the root of the scratch checkout. Its slices are the headings `### S<n>: <title>` of the
#   section `## Slices` of its `design.md`, and the section of slice S<n> in `tasks.md` is the section
#   `## <n>. <title>`, whose boxes are `- [ ]` and `- [x]` lines, as in the change folder of message-tool.
# - "The first stage of the build" is a `stage` record in the phase `build`. The setup writes the stage
#   records and the events with `context-record add`, so that each test fails on the checklist and not on
#   the option `--slice`, and so that an opener of Intake (slice S6) does not change what the tests read.
# - A slice whose boxes are all ticked is `done` even when the newest `stage` record names it, as the
#   scenario A change with four slices gives: the message of the closed slice S2 shows `Build: S2` done
#   while the newest stage (Code of S2) still names it.
# - The scenario The first stage of a build names the opener of a build, which slice S6 adds: these tests
#   read the checklist from a free message sent after the first `stage` record of the build.
# - A slice is refused in any form other than `S` and a number: the refusal names the form `S<n>` on
#   standard error.
SLICE_TITLES = ("The first sighting", "The night report", "The second camera", "The weekly sum",
                "The map of the burrows", "The battery alarm", "The export", "The archive", "The old nights")


def design_text(count):
    lines = ["# Design: the camera trap", "", "## Context", "", "The camera trap writes one sighting a night.",
             "", "## Slices", ""]
    for number in range(1, count + 1):
        lines += ["### S%d: %s" % (number, SLICE_TITLES[(number - 1) % len(SLICE_TITLES)]),
                  "Delivers: A sighting is kept",
                  "Seam: The report command",
                  "Depends on: %s" % ("S%d" % (number - 1) if number > 1 else "none"), ""]
    return "\n".join(lines)


def tasks_text(sections):
    """`tasks.md` with one section per slice: `sections` holds `(ticked, total)` for each section."""
    lines = ["# Tasks", ""]
    for number, (ticked, total) in enumerate(sections, 1):
        lines += ["## %d. %s" % (number, SLICE_TITLES[(number - 1) % len(SLICE_TITLES)]), ""]
        for task in range(1, total + 1):
            lines.append("- [%s] %d.%d Write part %d of the slice" % ("x" if task <= ticked else " ", number,
                                                                     task, task))
        lines.append("")
    return "\n".join(lines)


class ChecklistBase(StageBase):
    def change_folder(self, sections, name="my-run"):
        """A change folder in the scratch checkout, with one slice in `design.md` and one section in
        `tasks.md` for each `(ticked, total)` of `sections`."""
        folder = os.path.join(self.repo, "openspec", "changes", name)
        os.makedirs(folder)
        with open(os.path.join(folder, "design.md"), "w", encoding="utf-8") as f:
            f.write(design_text(len(sections)))
        with open(os.path.join(folder, "tasks.md"), "w", encoding="utf-8") as f:
            f.write(tasks_text(sections))

    def event(self, kind, step):
        self.record("add", "event", "--kind", kind, "--step", step)

    def stage_record(self, name, slice_=None):
        self.record("add", "stage", "--name", name, *(["--slice", slice_] if slice_ else []))

    def build_started(self):
        """A run with a thread whose Idea phase ended and whose build started, the stand-in set to take one
        free message."""
        self.say_ready()
        self.event("ended", "idea")
        self.event("started", "build")

    def steps_of(self, done):
        """The steps of the one message sent, as `(step, status)` pairs. A call of the action `steps` (the
        update of the checklist at a stage with no opener) is no message, and is left out."""
        calls = self.message_calls()
        self.assertEqual(len(calls), 1, done.stdout + done.stderr)
        steps = self.sent_json(calls[0]).get("steps")
        self.assertIsInstance(steps, list, "the send holds no list `steps`: %s" % calls[0]["stdin"])
        return [(s.get("step"), s.get("status")) for s in steps]

    def assert_steps(self, done, expected):
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.steps_of(done), expected)


FOUR_PHASES_IDEA_DOING = [("Idea", "doing"), ("Build", "todo"), ("Verify", "todo"), ("Ship", "todo")]
FOUR_PHASES_BUILD_DOING = [("Idea", "done"), ("Build", "doing"), ("Verify", "todo"), ("Ship", "todo")]


class StageOfSliceTest(ChecklistBase):
    def test_tests_first_with_slice_s2_writes_the_name_and_the_slice_into_the_record(self):
        # Scenario: A stage of a slice
        # Fails when: `stage "Tests first" --slice S2` in a run of the build is refused, writes no `stage`
        # record, or writes one that lacks the name `Tests first` or the slice `S2`.
        self.build_started()
        done = self.stage("Tests first", "--slice", "S2")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        body = self.one_stage_record()["body"]
        self.assertEqual((body.get("name"), body.get("slice")), ("Tests first", "S2"))

    def test_a_slice_of_two_digits_is_taken(self):
        # Scenario: A stage of a slice
        # Fails when: `--slice S12`, a slice whose number has two digits and so is still of the form
        # `S<n>`, is refused or written as another slice.
        self.build_started()
        done = self.stage("Code", "--slice", "S12")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.one_stage_record()["body"].get("slice"), "S12")


class SliceInAnotherFormTest(ChecklistBase):
    def assert_refused(self, form):
        self.build_started()
        before = self.log_bytes()
        done = self.stage("Code", "--slice", form)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("S<n>", done.stderr)
        self.assertEqual(self.log_bytes(), before)
        self.assert_not_called()

    def test_slice_two_exits_2_names_the_form_and_leaves_the_log_unchanged(self):
        # Scenario: A slice in another form
        # Fails when: `stage Code --slice two` exits other than 2, writes to the log, calls Plannotator, or
        # exits 2 with no word of the form `S<n>` (as an unknown option does).
        self.assert_refused("two")

    def test_a_slice_in_small_letters_is_refused(self):
        # Scenario: A slice in another form
        # Fails when: `--slice s2`, one letter away from the form `S<n>`, is taken, or refused without the
        # form `S<n>` named on standard error.
        self.assert_refused("s2")

    def test_a_slice_with_no_number_is_refused(self):
        # Scenario: A slice in another form
        # Fails when: `--slice S`, the letter of the form with no number, is taken, or refused without the
        # form `S<n>` named on standard error.
        self.assert_refused("S")


class BeforeTheBuildTest(ChecklistBase):
    def test_a_free_message_in_the_idea_phase_holds_four_steps_with_idea_doing(self):
        # Scenario: Before the build
        # Fails when: a message sent in a run whose only `started` event has the step `idea` carries no
        # checklist, or one other than `Idea` doing and `Build`, `Verify` and `Ship` to do, in that order.
        self.say_ready()
        self.assert_steps(self.say(), FOUR_PHASES_IDEA_DOING)

    def test_a_change_folder_before_the_first_stage_of_the_build_adds_no_slice_step(self):
        # Scenario: Before the build
        # Fails when: the change folder of the run, which the Idea phase writes, adds a step `Build: S<n>`
        # before the first stage of the build.
        self.say_ready()
        self.stage_record("Write")
        self.change_folder([(0, 2)] * 4)
        self.assert_steps(self.say(), FOUR_PHASES_IDEA_DOING)

    def test_a_build_with_no_stage_yet_holds_the_four_steps_with_build_doing(self):
        # Scenario: Before the build
        # Fails when: in a run whose build started and holds no `stage` record of the build yet, the
        # checklist holds a step of a slice, or `Idea` is not done from its `ended` event and `Build` doing
        # from its `started` event.
        self.build_started()
        self.change_folder([(0, 2)] * 4)
        self.assert_steps(self.say(), FOUR_PHASES_BUILD_DOING)


class FirstStageOfBuildTest(ChecklistBase):
    def test_the_first_stage_of_a_build_of_four_slices_holds_seven_steps(self):
        # Scenario: The first stage of a build
        # Fails when: after the first stage of the build of a change with four slices, the checklist does
        # not hold exactly `Idea` done, `Build: S1` to `Build: S4` to do, `Verify` and `Ship` to do, in that
        # order.
        self.build_started()
        self.change_folder([(0, 3)] * 4)
        self.stage_record("Intake")
        self.assert_steps(self.say(), [("Idea", "done"), ("Build: S1", "todo"), ("Build: S2", "todo"),
                                       ("Build: S3", "todo"), ("Build: S4", "todo"), ("Verify", "todo"),
                                       ("Ship", "todo")])

    def test_a_build_of_nine_slices_holds_twelve_steps_one_per_slice(self):
        # Scenario: The first stage of a build
        # Fails when: a change of nine slices, whose checklist of twelve steps does not pass twelve, does
        # not get one step `Build: S<n>` for each slice between `Idea` and `Verify`.
        self.build_started()
        self.change_folder([(0, 2)] * 9)
        self.stage_record("Intake")
        expected = ([("Idea", "done")] + [("Build: S%d" % n, "todo") for n in range(1, 10)]
                    + [("Verify", "todo"), ("Ship", "todo")])
        self.assert_steps(self.say(), expected)


class BuildOfFourSlicesTest(ChecklistBase):
    def test_s1_done_s2_doing_s3_and_s4_to_do(self):
        # Scenario: A build of four slices
        # Fails when: with every box of section 1 ticked and the newest `stage` record naming S2, the
        # checklist does not show `Build: S1` done, `Build: S2` doing and `Build: S3` and `Build: S4` to do.
        self.build_started()
        self.change_folder([(3, 3), (0, 4), (0, 2), (0, 3)])
        self.stage_record("Intake")
        self.stage_record("Tests first", "S1")
        self.stage_record("Code", "S1")
        self.stage_record("Tests first", "S2")
        self.assert_steps(self.say(), [("Idea", "done"), ("Build: S1", "done"), ("Build: S2", "doing"),
                                       ("Build: S3", "todo"), ("Build: S4", "todo"), ("Verify", "todo"),
                                       ("Ship", "todo")])

    def test_a_section_with_one_box_open_is_not_done(self):
        # Scenario: A build of four slices
        # Fails when: a slice whose section of `tasks.md` holds one open box among three is shown as done
        # (the rule: done when every box of its section is ticked).
        self.build_started()
        self.change_folder([(2, 3), (0, 4), (0, 2), (0, 3)])
        self.stage_record("Code", "S1")
        self.stage_record("Tests first", "S2")
        self.assert_steps(self.say(), [("Idea", "done"), ("Build: S1", "todo"), ("Build: S2", "doing"),
                                       ("Build: S3", "todo"), ("Build: S4", "todo"), ("Verify", "todo"),
                                       ("Ship", "todo")])

    def test_only_the_newest_stage_makes_a_slice_doing(self):
        # Scenario: A build of four slices
        # Fails when: a slice that an older `stage` record names, and not the newest, is shown as doing.
        self.build_started()
        self.change_folder([(3, 3), (0, 4), (0, 2), (0, 3)])
        self.stage_record("Tests first", "S3")
        self.stage_record("Tests first", "S2")
        self.assert_steps(self.say(), [("Idea", "done"), ("Build: S1", "done"), ("Build: S2", "doing"),
                                       ("Build: S3", "todo"), ("Build: S4", "todo"), ("Verify", "todo"),
                                       ("Ship", "todo")])


class ChangeWithFourSlicesTest(ChecklistBase):
    def test_the_message_of_the_closed_slice_s2_shows_s1_and_s2_done(self):
        # Scenario: A change with four slices
        # Fails when: the message of the closed slice S2, sent with every box of sections 1 and 2 ticked,
        # does not show `Build: S1` and `Build: S2` done and `Build: S3` and `Build: S4` to do, or shows S2
        # as doing because the newest `stage` record still names it.
        self.build_started()
        self.change_folder([(3, 3), (4, 4), (0, 2), (0, 3)])
        self.stage_record("Tests first", "S2")
        self.stage_record("Code", "S2")
        done = self.say(text="S2 closed: the night report. S2 of 4 done · 7/12 tasks\n")
        self.assert_steps(done, [("Idea", "done"), ("Build: S1", "done"), ("Build: S2", "done"),
                                 ("Build: S3", "todo"), ("Build: S4", "todo"), ("Verify", "todo"),
                                 ("Ship", "todo")])


class NoChangeFolderTest(ChecklistBase):
    def test_a_build_with_no_change_folder_holds_the_phases_alone_and_exits_0(self):
        # Scenario: No change folder
        # Fails when: in a build whose checkout holds no change folder of the name of the run folder, the
        # send holds a step of a slice, lacks a step of a phase, or the command exits other than 0.
        self.build_started()
        self.stage_record("Tests first", "S1")
        self.assert_steps(self.say(), FOUR_PHASES_BUILD_DOING)

    def test_a_change_folder_of_another_name_is_not_read(self):
        # Scenario: No change folder
        # Fails when: the command reads the slices of a change folder whose name is not that of the run
        # folder.
        self.build_started()
        self.change_folder([(0, 2)] * 4, name="other-run")
        self.stage_record("Tests first", "S1")
        self.assert_steps(self.say(), FOUR_PHASES_BUILD_DOING)


class StepOfAPhaseTest(ChecklistBase):
    def test_verify_is_doing_from_its_started_event_after_the_build_ended(self):
        # Scenario: The first stage of a build (the rule: a step of a phase is doing from the `started`
        # event of its step and done from its `ended` event)
        # Fails when: after the build ended and verify started, `Verify` is not doing, a slice whose boxes
        # are all ticked is not done, or `Ship` is not to do.
        self.build_started()
        self.change_folder([(2, 2)] * 4)
        self.stage_record("Report and hand-off")
        self.event("ended", "build")
        self.event("started", "verify")
        self.assert_steps(self.say(), [("Idea", "done"), ("Build: S1", "done"), ("Build: S2", "done"),
                                       ("Build: S3", "done"), ("Build: S4", "done"), ("Verify", "doing"),
                                       ("Ship", "todo")])

    def test_every_phase_is_done_from_its_ended_event(self):
        # Scenario: Before the build (the rule: a step of a phase is done from its `ended` event)
        # Fails when: a phase whose `ended` event the log holds is not shown as done, Ship included.
        self.build_started()
        self.event("ended", "build")
        self.event("started", "verify")
        self.event("ended", "verify")
        self.event("started", "ship")
        self.event("ended", "ship")
        self.assert_steps(self.say(), [("Idea", "done"), ("Build", "done"), ("Verify", "done"),
                                       ("Ship", "done")])


class EveryMessageCarriesTheChecklistTest(ChecklistBase):
    def test_a_round_carries_the_checklist(self):
        # Scenario: Done when (every message that the command sends carries the checklist built from the
        # log and from `tasks.md`)
        # Fails when: the message of a round sent with `ask` in the Idea phase carries no checklist, or one
        # other than the four steps of the phases with `Idea` doing.
        self.ready()
        self.assert_steps(self.ask(), FOUR_PHASES_IDEA_DOING)

    def test_a_round_in_a_build_carries_one_step_per_slice(self):
        # Scenario: Done when (one step for each slice in a build)
        # Fails when: the message of a round sent with `ask` during the build of a change with four slices
        # does not carry one step `Build: S<n>` per slice with the state of each.
        self.build_started()
        self.answer({"result": result([ASK])})
        self.change_folder([(2, 2), (0, 3), (0, 2), (0, 3)])
        self.stage_record("Tests first", "S2")
        self.assert_steps(self.ask(), [("Idea", "done"), ("Build: S1", "done"), ("Build: S2", "doing"),
                                       ("Build: S3", "todo"), ("Build: S4", "todo"), ("Verify", "todo"),
                                       ("Ship", "todo")])

    def test_a_stage_opener_carries_the_checklist(self):
        # Scenario: Done when (every message that the command sends carries the checklist)
        # Fails when: the opener that `stage "Product design"` sends carries no checklist, or one other than
        # the four steps of the phases with `Idea` doing.
        self.stage_ready()
        self.assert_steps(self.stage("Product design"), FOUR_PHASES_IDEA_DOING)



# The fold of a checklist past twelve steps (the requirement "A checklist past twelve steps folds around the
# open slices" of the delta spec context-send). The expected lists follow the order of the folds that the
# requirement gives: `Verify` and `Ship` into `Verify and ship`, then each run of two or more done slices in a
# row into one step `Build: S<first> to S<last>`, then the open slices furthest ahead into one last step of
# that form, each fold only while the list still passes twelve steps.
#
# Assumptions:
# - The progress line in the note of the step of the done slices has the form
#   `S<n> of <total> done · <done>/<all> tasks` of skills/inbox/SKILL.md and of the scenario A build of
#   eleven slices; `S<n>` is the last done slice, and `<done>` counts every ticked box of `tasks.md`, a
#   ticked box of the slice in work included.
# - A step of a fold has the state of what it folds: the done slices are `done`, the open slices furthest
#   ahead are `todo`, and `Verify and ship` is `todo` while neither phase started.
# - A build with one done slice gains no step by the fold of the done slices, so the folds go on to the
#   open slices furthest ahead; the name of the step of that one slice is left open.
def slice_steps(first, last, status="todo"):
    return [("Build: S%d" % n, status) for n in range(first, last + 1)]


class FoldBase(ChecklistBase):
    def build_of(self, sections, slice_=None):
        """A build of a change of one slice for each `(ticked, total)` of `sections`, past its first
        stage; with `slice_`, the newest `stage` record names that slice. Returns the free message sent."""
        self.build_started()
        self.change_folder(sections)
        self.stage_record("Intake")
        if slice_:
            self.stage_record("Tests first", slice_)
        return self.say()

    def note_of(self, done, name):
        """The note of the step `name` of the one send."""
        self.steps_of(done)
        steps = self.sent_json(self.message_calls()[0])["steps"]
        found = [s for s in steps if s.get("step") == name]
        self.assertEqual(len(found), 1, "the send holds no one step %r: %s" % (name, steps))
        return found[0].get("note") or ""


class BuildOfElevenSlicesTest(FoldBase):
    ELEVEN = [(3, 3)] * 3 + [(0, 4)] * 7 + [(0, 3)]

    def test_eleven_slices_with_three_done_hold_eleven_steps_around_the_slice_in_work(self):
        # Scenario: A build of eleven slices
        # Fails when: with the first three of eleven slices done and the newest `stage` record naming S4,
        # the send does not hold exactly `Idea` done, `Build: S1 to S3` done, `Build: S4` doing, `Build: S5`
        # to `Build: S11` to do and `Verify and ship` to do, or still holds a step `Build` or `Build: S1`.
        done = self.build_of(self.ELEVEN, "S4")
        self.assert_steps(done, [("Idea", "done"), ("Build: S1 to S3", "done"), ("Build: S4", "doing")]
                          + slice_steps(5, 11) + [("Verify and ship", "todo")])

    def test_the_step_of_the_done_slices_holds_the_progress_line_in_its_note(self):
        # Scenario: A build of eleven slices
        # Fails when: the note of the step `Build: S1 to S3` does not hold the progress line
        # `S3 of 11 done · 9/40 tasks` of a build of eleven slices and forty tasks with nine boxes ticked.
        done = self.build_of(self.ELEVEN, "S4")
        self.assertIn("S3 of 11 done · 9/40 tasks", self.note_of(done, "Build: S1 to S3"))


class BuildOfTenSlicesWithNoneDoneTest(FoldBase):
    def test_ten_slices_with_none_done_hold_twelve_steps_with_verify_and_ship(self):
        # Scenario: A build of ten slices with none done
        # Fails when: a build of ten slices with none done, whose list would hold thirteen steps, does not
        # fold `Verify` and `Ship` into one step `Verify and ship`, or folds a slice as well.
        done = self.build_of([(0, 2)] * 10)
        self.assert_steps(done, [("Idea", "done")] + slice_steps(1, 10) + [("Verify and ship", "todo")])

    def test_done_slices_keep_their_steps_when_verify_and_ship_bring_the_list_to_twelve(self):
        # Scenario: A build of ten slices with none done (the rule: fold `Verify` and `Ship` first, and stop
        # when twelve steps hold the list)
        # Fails when: in a build of ten slices with S1 and S2 done, where `Verify and ship` alone brings the
        # list to twelve steps, the done slices are folded too, or folded before `Verify` and `Ship`.
        done = self.build_of([(2, 2)] * 2 + [(0, 2)] * 8, "S3")
        self.assert_steps(done, [("Idea", "done"), ("Build: S1", "done"), ("Build: S2", "done"),
                                 ("Build: S3", "doing")] + slice_steps(4, 10) + [("Verify and ship", "todo")])


class BuildOfFourteenSlicesWithNoneDoneTest(FoldBase):
    def test_fourteen_slices_with_none_done_fold_s10_to_s14_into_one_step(self):
        # Scenario: A build of fourteen slices with none done
        # Fails when: a build of fourteen slices with none done does not hold exactly twelve steps: `Idea`,
        # `Build: S1` to `Build: S9`, `Build: S10 to S14` to do and `Verify and ship`.
        done = self.build_of([(0, 2)] * 14)
        self.assert_steps(done, [("Idea", "done")] + slice_steps(1, 9)
                          + [("Build: S10 to S14", "todo"), ("Verify and ship", "todo")])

    def test_eleven_slices_with_none_done_fold_the_last_two_into_one_step(self):
        # Scenario: A build of fourteen slices with none done (the edge: the first build past ten slices
        # with no done slice to fold)
        # Fails when: a build of eleven slices with none done, which `Verify and ship` leaves at thirteen
        # steps, does not fold the two open slices furthest ahead into `Build: S10 to S11`, or folds more.
        done = self.build_of([(0, 2)] * 11)
        self.assert_steps(done, [("Idea", "done")] + slice_steps(1, 9)
                          + [("Build: S10 to S11", "todo"), ("Verify and ship", "todo")])


class FoldOfTheDoneSlicesTest(FoldBase):
    def test_eleven_slices_with_two_done_fold_no_open_slice(self):
        # Scenario: A build of eleven slices (the rule: stop when twelve steps hold the list, after the
        # fold of the done slices)
        # Fails when: in a build of eleven slices with S1 and S2 done and S3 in work, where the fold of the
        # done slices brings the list to twelve steps, the open slices furthest ahead are folded too.
        done = self.build_of([(2, 2)] * 2 + [(0, 2)] * 9, "S3")
        self.assert_steps(done, [("Idea", "done"), ("Build: S1 to S2", "done"), ("Build: S3", "doing")]
                          + slice_steps(4, 11) + [("Verify and ship", "todo")])

    def test_twelve_slices_with_two_done_fold_the_last_two_open_slices(self):
        # Scenario: A build of eleven slices (the edge: one slice more than the fold of the done slices
        # can hold in twelve steps)
        # Fails when: in a build of twelve slices with S1 and S2 done and S3 in work, which the fold of the
        # done slices leaves at thirteen steps, the two open slices furthest ahead are not folded into
        # `Build: S11 to S12`, or the slice in work or the open slices next to it lose a step of their own.
        done = self.build_of([(2, 2)] * 2 + [(0, 2)] * 10, "S3")
        self.assert_steps(done, [("Idea", "done"), ("Build: S1 to S2", "done"), ("Build: S3", "doing")]
                          + slice_steps(4, 10) + [("Build: S11 to S12", "todo"), ("Verify and ship", "todo")])

    def test_one_done_slice_still_folds_the_open_slices_furthest_ahead(self):
        # Scenario: A build of eleven slices (the edge: a fold of one done slice gains no step)
        # Fails when: in a build of eleven slices with S1 done and S2 in work, the list passes twelve steps,
        # or the two open slices furthest ahead are not folded into `Build: S10 to S11`.
        done = self.build_of([(2, 2)] + [(0, 2)] * 10, "S2")
        steps = self.steps_of(done)
        self.assertEqual(len(steps), 12, steps)
        self.assertEqual(steps[0], ("Idea", "done"))
        self.assertEqual(steps[1][1], "done", steps)
        self.assertTrue(steps[1][0].startswith("Build: S1"), steps)
        self.assertEqual(steps[2:], [("Build: S2", "doing")] + slice_steps(3, 9)
                         + [("Build: S10 to S11", "todo"), ("Verify and ship", "todo")])


class AllThreeFoldsTest(FoldBase):
    TWENTY = [(2, 2)] * 10 + [(1, 3)] + [(0, 3)] * 9

    def test_twenty_slices_with_ten_done_fold_three_times_around_the_slice_in_work(self):
        # Scenario: A build of fourteen slices with none done (the rule: all three folds, in their order)
        # Fails when: in a build of twenty slices with S1 to S10 done and S11 in work, the list is not
        # `Idea`, `Build: S1 to S10` done, `Build: S11` doing, `Build: S12` to `Build: S18` to do,
        # `Build: S19 to S20` to do and `Verify and ship`.
        done = self.build_of(self.TWENTY, "S11")
        self.assert_steps(done, [("Idea", "done"), ("Build: S1 to S10", "done"), ("Build: S11", "doing")]
                          + slice_steps(12, 18) + [("Build: S19 to S20", "todo"), ("Verify and ship", "todo")])

    def test_the_progress_line_counts_every_ticked_box_of_the_build(self):
        # Scenario: A build of eleven slices (the progress line of the build in the note of the step of the
        # done slices)
        # Fails when: the note of `Build: S1 to S10` does not hold `S10 of 20 done · 21/50 tasks` for twenty
        # slices of fifty tasks, ten done with twenty boxes and one more box ticked in the slice in work.
        done = self.build_of(self.TWENTY, "S11")
        self.assertIn("S10 of 20 done · 21/50 tasks", self.note_of(done, "Build: S1 to S10"))


class FoldAroundTheOpenSlicesTest(FoldBase):
    """The fold of the done slices wherever they stand, and the open slice right after the slice in work
    (findings F55, F56 and F57 of verify).

    Assumptions:
    - The progress line in the note of the last step of done slices is read up to its `S<n>`, which the
      spec leaves open when an open slice stands before done ones: the test asks for
      ` of <total> done · <done>/<all> tasks`.
    - "The progress line in the note of the last such step" is read as in that step only: an earlier step
      of done slices holds no progress line.
    """

    def first_list(self, done):
        """The steps of the first call that holds `steps`, as `(step, status)` pairs: the list that the
        command builds, whatever Plannotator then does with it."""
        holding = [self.sent_json(c) for c in self.message_calls() if "steps" in self.sent_json(c)]
        self.assertTrue(holding, "no call holds a list `steps`: %s" % (done.stdout + done.stderr))
        return [(s.get("step"), s.get("status")) for s in holding[0]["steps"]]

    def test_done_slices_after_an_open_slice_fold_into_one_step(self):
        # Scenario: Done slices after an open slice
        # Fails when: in a build of fourteen slices with S1 open, S2 to S12 done and S13 in work, the done
        # slices are not folded because they do not start at S1, so the send holds other than the six steps
        # `Idea`, `Build: S1` to do, `Build: S2 to S12` done, `Build: S13` doing, `Build: S14` to do and
        # `Verify and ship`.
        done = self.build_of([(0, 2)] + [(2, 2)] * 11 + [(1, 2), (0, 2)], "S13")
        self.assert_steps(done, [("Idea", "done"), ("Build: S1", "todo"), ("Build: S2 to S12", "done"),
                                 ("Build: S13", "doing"), ("Build: S14", "todo"), ("Verify and ship", "todo")])

    def test_the_step_of_done_slices_after_an_open_slice_holds_the_progress_line(self):
        # Scenario: Done slices after an open slice (the progress line in the note of the step of the done
        # slices)
        # Fails when: the note of `Build: S2 to S12`, in a build of fourteen slices and twenty-eight tasks
        # with twenty-three boxes ticked, does not hold the progress line ` of 14 done · 23/28 tasks`.
        done = self.build_of([(0, 2)] + [(2, 2)] * 11 + [(1, 2), (0, 2)], "S13")
        self.assertRegex(self.note_of(done, "Build: S2 to S12"), r"S\d+ of 14 done · 23/28 tasks")

    def test_a_run_of_two_done_slices_folds_and_one_done_slice_alone_keeps_its_step(self):
        # Scenario: Done slices after an open slice (the edge: a run of two done slices folds, one done slice
        # alone does not)
        # Fails when: in a build of sixteen slices with S1 done, S2 open, S3 and S4 done and S5 in work, S1
        # is folded or renamed, S3 and S4 are not folded into `Build: S3 to S4`, or the open slices furthest
        # ahead are folded other than into `Build: S11 to S16`.
        done = self.build_of([(2, 2), (0, 2), (2, 2), (2, 2), (1, 3)] + [(0, 3)] * 11, "S5")
        self.assert_steps(done, [("Idea", "done"), ("Build: S1", "done"), ("Build: S2", "todo"),
                                 ("Build: S3 to S4", "done"), ("Build: S5", "doing")] + slice_steps(6, 10)
                          + [("Build: S11 to S16", "todo"), ("Verify and ship", "todo")])

    def test_two_runs_of_done_slices_put_the_progress_line_in_the_note_of_the_last(self):
        # Scenario: Done slices after an open slice (the rule: the progress line in the note of the last
        # step of done slices)
        # Fails when: in a build of sixteen slices with S1 and S2 done, S3 open, S4 and S5 done and S6 in
        # work, the step `Build: S4 to S5` is missing or holds no progress line ` of 16 done · 9/43 tasks`,
        # or the step `Build: S1 to S2` holds it too.
        done = self.build_of([(2, 2), (2, 2), (0, 2), (2, 2), (2, 2), (1, 3)] + [(0, 3)] * 10, "S6")
        self.assertRegex(self.note_of(done, "Build: S4 to S5"), r"S\d+ of 16 done · 9/43 tasks")
        self.assertNotIn("tasks", self.note_of(done, "Build: S1 to S2"))

    def test_the_open_slice_after_the_slice_in_work_keeps_its_own_step(self):
        # Scenario: The open slice after the slice in work
        # Fails when: in a build of fourteen slices with none done and S9 in work, the list that the command
        # builds folds S10 with the open slices furthest ahead, or is not `Idea`, `Build: S1` to `Build: S8`,
        # `Build: S9` doing, `Build: S10` to do, `Build: S11 to S14` to do and `Verify and ship`.
        done = self.build_of([(0, 2)] * 14, "S9")
        self.assertEqual(self.first_list(done), [("Idea", "done")] + slice_steps(1, 8)
                         + [("Build: S9", "doing"), ("Build: S10", "todo"), ("Build: S11 to S14", "todo"),
                            ("Verify and ship", "todo")])



# Slice S6 of message-tool: the openers of build, verify and Ship. Expected values come from the delta spec
# context-send of the change (A stage opener goes out where the phase has one: Intake of the build,
# Mechanical checks of verify and Final review of Ship; The command builds the checklist of the thread), from
# the delta specs slice-build, verify-passes and ship-phase (the scenarios that the command can show), and
# from the block The send command of the interface sheet. The stages of each phase are those of
# docs/reference/README.md, The phases and their stages, in the order of the type file of the stage record.
#
# Assumptions:
# - The marks of a diagram are read as the tests of S4 read them. Intake of the build and Final review of
#   Ship are the first stage of their phase, so no stage is marked as done: the test asks that the current
#   stage holds a mark and that no later stage shares it.
# - The runs of these tests hold the events of a run that went through the phases before: `ended` of each
#   phase before the newest `started` one, as the step commands write them.
# - A second pass of verify is a second `stage "Mechanical checks"` after the stages of the first pass and a
#   `stage "Fix round"`, which the setup writes with `context-record add`.
# - "Ship opens before the review" is shown by the command as far as a seam reaches: the opener of Final
#   review goes to the thread of a run whose verify ended, and the command exits at once. That the session
#   sends it before it submits the guided review is a rule of skill text (seam map).
VERIFY_STAGES = ("Intake", "Mechanical checks", "Reading checks", "Report and verdict", "Fix round")
SHIP_STAGES = ("Final review", "Push and checks", "Archive", "Ready and merge")
SECOND_PASS_MESSAGE = "msg_01HXSTAGESECONDPASS00000"
REVIEW_WORDS = ("The final review of the camera trap follows in this thread: six slices, one chapter each.\n")


class OpenerOfAPhaseBase(ChecklistBase):
    def phase_started(self, step):
        """A run with a thread whose phases before `step` ended and whose `step` started, the stand-in set
        to take one message as STAGE_MESSAGE."""
        self.stage_ready()
        for before, after in (("idea", "build"), ("build", "verify"), ("verify", "ship")):
            self.event("ended", before)
            self.event("started", after)
            if after == step:
                return
        raise AssertionError("no phase %r" % step)

    def assert_sends_nothing(self, name):
        """`stage <name>` writes its record in the phase of the run, sends no message (an update of the
        checklist with the action `steps` is no message), and prints the word `stage` and the id of the
        record alone."""
        done = self.stage(name)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        record = self.one_stage_record()
        self.assertEqual(record["body"].get("name"), name)
        self.assertNotIn("send_message", self.actions(), self.calls())
        self.assertEqual(done.stdout.splitlines(), ["stage %s" % record["id"]])


class BuildOpensTest(OpenerOfAPhaseBase):
    def test_plannotator_received_one_opener_with_the_six_stages_of_the_build_and_intake_current(self):
        # Scenario: The build opens
        # Fails when: `stage Intake` in a run whose newest `started` event has the step `build` sends no
        # opener, more than one message, or an opener whose diagram does not hold the six stages of the build
        # in order with Intake marked as current.
        self.phase_started("build")
        done = self.stage("Intake")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_marked(self.opener_body(done), BUILD_STAGES, "Intake")

    def test_one_line_names_stage_the_message_and_the_record_of_the_build(self):
        # Scenario: The build opens
        # Fails when: the record of `stage Intake` does not stand in the phase `build`, or standard output
        # is not one line of the word `stage`, the message id of the opener and the id of the record.
        self.phase_started("build")
        done = self.stage("Intake")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        record = self.one_stage_record()
        self.assertEqual((record["body"].get("name"), record["phase"]), ("Intake", "build"))
        self.assertEqual([ln.split() for ln in done.stdout.splitlines()],
                         [["stage", STAGE_MESSAGE, record["id"]]])

    def test_the_opener_of_the_build_goes_to_the_thread_of_the_run(self):
        # Scenario: The build opens
        # Fails when: the opener of the build with no `--reply-to` names another thread than that of the
        # newest `thread` event of the run, or is not sent at all.
        self.phase_started("build")
        done = self.stage("Intake")
        self.opener_body(done)
        self.assertEqual(self.sent_json(self.calls()[0]).get("reply_to"), THREAD)

    def test_the_opener_of_a_build_of_four_slices_carries_seven_steps(self):
        # Scenario: The first stage of a build
        # Fails when: the opener that `stage Intake` sends in the build of a change with four slices is not
        # sent, or its checklist is not `Idea` done, `Build: S1` to `Build: S4` to do, and `Verify` and
        # `Ship` to do, in that order.
        self.phase_started("build")
        self.change_folder([(0, 3)] * 4)
        self.assert_steps(self.stage("Intake"), [("Idea", "done"), ("Build: S1", "todo"), ("Build: S2", "todo"),
                                                 ("Build: S3", "todo"), ("Build: S4", "todo"),
                                                 ("Verify", "todo"), ("Ship", "todo")])

    def test_set_up_after_intake_of_the_build_sends_nothing(self):
        # Scenario: The build opens (guard: the edge after Intake, the one stage of the build with an
        # opener; the code before S6 sends nothing at any stage of the build and must keep that here)
        # Fails when: `stage Set-up` in the build sends a message, writes no record, or prints more than
        # the word `stage` and the id of the record.
        self.phase_started("build")
        self.assert_sends_nothing("Set-up")

    def test_intake_of_the_idea_phase_sends_nothing(self):
        # Scenario: The build opens (guard: the opener is Intake of the build, not every stage named Intake;
        # the code before S6 sends nothing at Intake of the Idea phase and must keep that)
        # Fails when: `stage Intake` in a run whose newest `started` event has the step `idea` sends an
        # opener.
        self.stage_ready()
        self.assert_sends_nothing("Intake")


class PassOfVerifyOpensTest(OpenerOfAPhaseBase):
    def two_passes(self):
        """Two passes of verify: `stage "Mechanical checks"`, the other stages of the first pass and a fix
        round, then `stage "Mechanical checks"` again, with SECOND_PASS_MESSAGE as the second message id.
        Returns the two results."""
        self.phase_started("verify")
        self.stage_record("Intake")
        first = self.stage("Mechanical checks")
        for name in ("Reading checks", "Report and verdict", "Fix round"):
            self.stage_record(name)
        self.answer({"result": result([], message=SECOND_PASS_MESSAGE)})
        return first, self.stage("Mechanical checks")

    def test_two_passes_send_two_openers_with_the_five_stages_and_mechanical_checks_current(self):
        # Scenario: A pass of verify opens
        # Fails when: two runs of `stage "Mechanical checks"` in one verify run do not send two messages, or
        # either opener lacks the five stages of verify in order with Intake marked as done and Mechanical
        # checks as current.
        first, second = self.two_passes()
        self.assertEqual((first.returncode, second.returncode), (0, 0), first.stderr + second.stderr)
        calls = self.calls()
        self.assertEqual(len(calls), 2, first.stdout + second.stdout)
        for call in calls:
            self.assert_marked(self.sent_json(call)["body"], VERIFY_STAGES, "Mechanical checks")

    def test_each_pass_prints_its_line_with_its_message_and_its_record(self):
        # Scenario: A pass of verify opens
        # Fails when: either run of `stage "Mechanical checks"` does not print one line of the word `stage`,
        # the message id of its opener and the id of its own record in the phase `verify`.
        first, second = self.two_passes()
        records = [r for r in self.records("stage") if r["body"].get("name") == "Mechanical checks"]
        self.assertEqual([r["phase"] for r in records], ["verify", "verify"], records)
        self.assertEqual([ln.split() for ln in first.stdout.splitlines()],
                         [["stage", STAGE_MESSAGE, records[0]["id"]]])
        self.assertEqual([ln.split() for ln in second.stdout.splitlines()],
                         [["stage", SECOND_PASS_MESSAGE, records[1]["id"]]])

    def test_the_second_pass_after_a_fix_round_sends_a_second_opener_to_the_thread(self):
        # Scenario: A second pass opens
        # Fails when: `stage "Mechanical checks"` after a `stage "Fix round"` sends no second opener, or
        # sends it to another thread than that of the run.
        self.two_passes()
        calls = self.calls()
        self.assertEqual(len(calls), 2, calls)
        self.assertEqual([self.sent_json(c).get("reply_to") for c in calls], [THREAD, THREAD])

    def test_intake_of_verify_sends_nothing(self):
        # Scenario: A pass of verify opens (guard: the edge before Mechanical checks; the code before S6
        # sends nothing at any stage of verify and must keep that here)
        # Fails when: `stage Intake` in verify sends a message, writes no record, or prints more than the
        # word `stage` and the id of the record.
        self.phase_started("verify")
        self.assert_sends_nothing("Intake")

    def test_reading_checks_after_mechanical_checks_sends_nothing(self):
        # Scenario: A pass of verify opens (guard: the edge after Mechanical checks; the code before S6
        # sends nothing at any stage of verify and must keep that here)
        # Fails when: `stage "Reading checks"` in verify sends a message.
        self.phase_started("verify")
        self.assert_sends_nothing("Reading checks")


class ShipOpensTest(OpenerOfAPhaseBase):
    def test_plannotator_received_one_opener_with_the_four_stages_of_ship_and_final_review_current(self):
        # Scenario: Ship opens
        # Fails when: `stage "Final review"` in a run whose newest `started` event has the step `ship` sends
        # no opener, more than one message, or an opener whose diagram does not hold the four stages of Ship
        # in order with Final review marked as current.
        self.phase_started("ship")
        done = self.stage("Final review")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_marked(self.opener_body(done), SHIP_STAGES, "Final review")

    def test_one_line_names_stage_the_message_and_the_record_of_ship(self):
        # Scenario: Ship opens
        # Fails when: the record of `stage "Final review"` does not stand in the phase `ship`, or standard
        # output is not one line of the word `stage`, the message id of the opener and the id of the record.
        self.phase_started("ship")
        done = self.stage("Final review")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        record = self.one_stage_record()
        self.assertEqual((record["body"].get("name"), record["phase"]), ("Final review", "ship"))
        self.assertEqual([ln.split() for ln in done.stdout.splitlines()],
                         [["stage", STAGE_MESSAGE, record["id"]]])

    def test_the_words_of_the_file_follow_the_diagram_of_ship(self):
        # Scenario: Ship opens (the requirement: the diagram, then the text of `--file` when given)
        # Fails when: the opener of `stage "Final review" --file words.md` lacks the diagram of Ship or the
        # text of words.md, or holds the text before the diagram.
        self.phase_started("ship")
        done = self.stage("Final review", "--file", self.note_file(REVIEW_WORDS, name="words.md"))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        body = self.opener_body(done)
        self.assert_marked(body, SHIP_STAGES, "Final review")
        words = REVIEW_WORDS.strip()
        self.assertIn(words, body)
        fence = re.search(r"(?ms)^```mermaid[ \t]*\n.*?^```[ \t]*$", body)
        self.assertLess(fence.end(), body.index(words), body)

    def test_the_opener_of_ship_goes_to_the_thread_of_a_run_that_verify_passed(self):
        # Scenario: Ship opens before the review (the part that the command shows: the opener reaches the
        # thread of the run, and stops nothing)
        # Fails when: in a run whose verify ended and whose Ship started, `stage "Final review"` sends no
        # opener, sends it to another thread than that of the run, exits other than 0, or its checklist does
        # not show `Verify` done and `Ship` doing.
        self.phase_started("ship")
        done = self.stage("Final review")
        self.assert_steps(done, [("Idea", "done"), ("Build", "done"), ("Verify", "done"), ("Ship", "doing")])
        self.assertEqual(self.sent_json(self.calls()[0]).get("reply_to"), THREAD)

    def test_push_and_checks_after_final_review_sends_nothing(self):
        # Scenario: Ship opens (guard: the edge after Final review, the one stage of Ship with an opener;
        # the code before S6 sends nothing at any stage of Ship and must keep that here)
        # Fails when: `stage "Push and checks"` in Ship sends a message.
        self.phase_started("ship")
        self.assert_sends_nothing("Push and checks")


class ChecklistFollowsTheSliceTest(OpenerOfAPhaseBase):
    def test_the_message_after_tests_first_of_s3_shows_build_s3_doing(self):
        # Scenario: The checklist follows the slice (guard: S5 built the step of the slice from the newest
        # `stage` record; S6 delivers the scenario for the call that the slice-build skill names, and the
        # command must keep it)
        # Fails when: after `context-send stage "Tests first" --slice S3` the next message of the run does
        # not show `Build: S3` as `doing`, or the stage Tests first sends a message of its own.
        self.phase_started("build")
        self.change_folder([(3, 3), (2, 2), (0, 4), (0, 2)])
        self.stage_record("Code", "S2")
        staged = self.stage("Tests first", "--slice", "S3")
        self.assertEqual(staged.returncode, 0, staged.stdout + staged.stderr)
        self.answer({"result": result([], message=SAY_MESSAGE)})
        done = self.say()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn(("Build: S3", "doing"), self.steps_of(done))



# The fix round after the first pass of verify of message-tool. Expected values come from the delta spec
# context-send of the change (the requirements The command names the session of the shell to Plannotator, A
# refused checklist never stops a message, stage updates the checklist of the thread, stage records the stage
# of a run, and ask writes a round, sends it as one message and records the send), from the block The send
# command of the interface sheet, and from the experiment of 2026-12-19 with the real Plannotator that
# decisions.md records (How does the command name its session to Plannotator?).
#
# Assumptions:
# - The update of the checklist at a stage is the call `<program> inbox call --session <session> steps -`
#   with one JSON object on standard input that holds `thread_id` and `steps` and no `body` (design.md, How
#   the part calls Plannotator); its list is the list that a message of the same moment would carry.
# - The line on standard error that says the checklist was refused holds the words `checklist` and a form
#   of `refuse`; the line of a refused or failed update of the checklist names the refusal by a form of
#   `refuse` or by the code of Plannotator, or names the failure by `cannot` or `fail`. Each is one line.
# - "Standard error says that one question was sent and not recorded" is a line that holds the count `1` (or
#   the word `one`) and the words `not recorded`.
# - "Standard error says that the run has no phase and names the `started` event" is a text that holds the
#   word `phase` and the word `started`.
# - The stand-in refuses the list with the words of the real program: `validation_error: agent_session:
#   steps belong to an agent session (the connection fills it).`, exit code 1.
AGENT_SESSION = {"code": "validation_error",
                 "message": "agent_session: steps belong to an agent session (the connection fills it)."}
STEPS_REFUSED = {"exit": 1, "code": AGENT_SESSION["code"], "message": AGENT_SESSION["message"]}
# A list past twelve steps, or a step or a note past 80 characters, is refused with `validation_error` and a
# message that names the step (evidence/plannotator-script-command/help.md, section steps); the words are made up.
TOO_LONG = {"code": "validation_error",
            "message": "steps[2].step: \"Build: S2 to S12 and the slices after them\" is past 80 characters"}
# A refusal of the message itself, on the call with no list; the words are made up.
BODY_REFUSED = {"exit": 1, "code": "validation_error", "message": "subject: one line of plain text"}
# Codes other than `validation_error` that the real program names (section Scripting the Inbox).
SESSION_MISMATCH = {"exit": 1, "code": "session_mismatch",
                    "message": "--session is not the session this shell names; nothing was sent"}
AMBIGUOUS_NAMING_AGENT_SESSION = {"code": "session_ambiguous",
                                  "message": "agent_session: this shell carries two sessions; pass --session"}


def stderr_lines(done):
    return [ln for ln in done.stderr.splitlines() if ln.strip()]


class CallNamesTheSessionTest(SayBase):
    def test_a_round_names_the_session_of_the_shell_on_its_call(self):
        # Scenario: The call names the session
        # Fails when: `ask` in a shell whose CLAUDE_CODE_SESSION_ID is `s-1` runs the stand-in with other
        # words than `inbox call --session s-1 send_message -`, so Plannotator files the checklist under no
        # session.
        self.ready()
        env = self.env()
        env["CLAUDE_CODE_SESSION_ID"] = "s-1"
        done = self.ask(env=env)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        calls = self.calls()
        self.assertEqual(len(calls), 1, calls)
        self.assertEqual(calls[0]["argv"], ["inbox", "call", "--session", "s-1", "send_message", "-"])


class RefusedChecklistOfAMessageTest(SayBase):
    """Scenario Plannotator refuses the checklist of a message: a free message, and the stand-in refuses the
    call that holds `steps` with an error that names `agent_session` and takes the same message with none."""

    def setUp(self):
        super().setUp()
        self.say_ready()
        self.answer({"result": result([], message=SAY_MESSAGE), "refuse_steps": AGENT_SESSION})
        self.done = self.say()

    def test_standard_error_says_that_the_checklist_was_refused(self):
        # Scenario: Plannotator refuses the checklist of a message
        # Fails when: the command sends the message again with no list and says nothing on standard error,
        # or writes other than one line there, or that line does not say that the checklist was refused.
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        lines = stderr_lines(self.done)
        self.assertEqual(len(lines), 1, self.done.stderr)
        self.assertRegex(lines[0].lower(), r"checklist", self.done.stderr)
        self.assertRegex(lines[0].lower(), r"refus", self.done.stderr)

    def test_the_message_goes_again_with_no_steps_and_counts_as_sent(self):
        # Scenario: Plannotator refuses the checklist of a message
        # Guard: the command sends the message again with no list today; the test holds it while the line
        # on standard error is added.
        # Fails when: after the refusal of the list the command sends no second call, a second call with
        # another body or thread or still with `steps`, prints no line `say <message id>`, or exits other
        # than 0.
        calls = [self.sent_json(c) for c in self.message_calls()]
        self.assertEqual(len(calls), 2, self.calls())
        self.assertIn("steps", calls[0])
        self.assertNotIn("steps", calls[1])
        self.assertEqual((calls[1]["body"], calls[1]["reply_to"]), (NOTE, THREAD))
        self.assertEqual(self.done.stdout.split(), ["say", SAY_MESSAGE], self.done.stdout + self.done.stderr)
        self.assertEqual(self.done.returncode, 0, self.done.stderr)


class RefusedChecklistEdgesTest(SayBase):
    def test_a_refusal_of_another_code_is_not_sent_again(self):
        # Scenario: A refusal of another kind
        # Guard: the command sends again only on an error that names `agent_session` today, and a
        # `session_mismatch` names none.
        # Fails when: a send that Plannotator refuses with the code `session_mismatch`, on the call with the
        # list and on any other, is sent a second time, or exits other than 1.
        self.say_ready()
        self.answer(SESSION_MISMATCH)
        done = self.say()
        self.assertEqual(len(self.calls()), 1, self.calls())
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)

    def test_a_refusal_of_the_list_with_another_code_is_not_sent_again(self):
        # Scenario: A refusal of another kind (the edge: the code of the error decides, not its words)
        # Fails when: a call with the list that Plannotator refuses with the code `session_ambiguous`, whose
        # message names `agent_session`, is sent again with no list, though a call with no list would be
        # taken, or the send exits other than 1.
        self.say_ready()
        self.answer({"result": result([], message=SAY_MESSAGE), "refuse_steps": AMBIGUOUS_NAMING_AGENT_SESSION})
        done = self.say()
        self.assertEqual(len(self.calls()), 1, self.calls())
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)

    def test_a_round_whose_checklist_is_refused_is_recorded_as_sent_and_says_so(self):
        # Scenario: Plannotator refuses the checklist of a message (the rule for a round: the message is
        # treated as sent)
        # Fails when: a round whose list Plannotator refused and whose message it took writes no `status`
        # `sent`, exits other than 0, or says nothing on standard error of the refused checklist.
        self.start()
        self.link()
        self.answer({"result": result([ASK]), "refuse_steps": AGENT_SESSION})
        done = self.ask()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(len(self.sent_statuses()), 1, self.records("status"))
        self.assertRegex(done.stderr.lower(), r"checklist[^\n]*refus|refus[^\n]*checklist", done.stderr)


class RefusedListForItsSizeTest(SayBase):
    """Scenario Plannotator refuses a list for its size: a free message, and the stand-in refuses the call
    that holds `steps` with a `validation_error` that names a step, and takes the same message with none."""

    def setUp(self):
        super().setUp()
        self.say_ready()
        self.answer({"result": result([], message=SAY_MESSAGE), "refuse_steps": TOO_LONG})
        self.done = self.say()

    def test_a_list_refused_for_its_size_goes_again_with_no_steps(self):
        # Scenario: Plannotator refuses a list for its size
        # Fails when: a message whose list Plannotator refuses with a `validation_error` that names a step
        # and no `agent_session` is not sent a second time with the same body and thread and no `steps`,
        # prints no line `say <message id>`, or exits other than 0.
        calls = [self.sent_json(c) for c in self.message_calls()]
        self.assertEqual(len(calls), 2, self.done.stdout + self.done.stderr)
        self.assertIn("steps", calls[0])
        self.assertNotIn("steps", calls[1])
        self.assertEqual((calls[1]["body"], calls[1]["reply_to"]), (NOTE, THREAD))
        self.assertEqual(self.done.stdout.split(), ["say", SAY_MESSAGE], self.done.stdout + self.done.stderr)
        self.assertEqual(self.done.returncode, 0, self.done.stderr)

    def test_a_list_refused_for_its_size_is_named_on_standard_error(self):
        # Scenario: Plannotator refuses a list for its size
        # Fails when: a list refused for its size leaves standard error with other than one line, or with a
        # line that does not say that the checklist was refused.
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        lines = stderr_lines(self.done)
        self.assertEqual(len(lines), 1, self.done.stderr)
        self.assertRegex(lines[0].lower(), r"checklist", self.done.stderr)
        self.assertRegex(lines[0].lower(), r"refus", self.done.stderr)


# Slice S1 of plannotator-0-29-47: a list refused by the inbox call command goes again with no list.
#
# Expected values come from the delta spec context-send of plannotator-0-29-47 (the requirement "A refused
# checklist never stops a message", the scenarios "The inbox call command refuses a list for its size" and
# "A refusal of another kind"). The refusal of a 13-step list is the text that the sandbox runs printed for
# 0.29.30 and 0.29.47 alike (evidence/01-sandbox/refusals.md).
#
# Assumptions of S1:
# - The stand-in prints the refusal as `<code>: <message>`, so INBOX_CALL_TOO_BIG prints the exact line of
#   the spec: `invalid_arguments: Input validation error: Invalid arguments for tool send_message: steps:
#   Too big: expected array to have <=12 items`.
# - An `invalid_arguments` whose message does not name `steps` is one that names another field of the call
#   (`subject`) in the same form; its words are made up.
INBOX_CALL_TOO_BIG = {"code": "invalid_arguments",
                      "message": "Input validation error: Invalid arguments for tool send_message: steps: "
                                 "Too big: expected array to have <=12 items"}
INBOX_CALL_OTHER_FIELD = {"code": "invalid_arguments",
                          "message": "Input validation error: Invalid arguments for tool send_message: subject: "
                                     "Too big: expected string to have <=120 characters"}


class InboxCallRefusesListForItsSizeTest(SayBase):
    """Scenario The inbox call command refuses a list for its size: a free message, and the stand-in refuses
    the call that holds `steps` with the `invalid_arguments` of the inbox call command, and takes the same
    message with none."""

    def setUp(self):
        super().setUp()
        self.say_ready()
        self.answer({"result": result([], message=SAY_MESSAGE), "refuse_steps": INBOX_CALL_TOO_BIG})
        self.done = self.say()

    def test_a_list_refused_with_invalid_arguments_goes_again_with_no_steps(self):
        # Scenario: The inbox call command refuses a list for its size
        # Fails when: a message whose list the inbox call command refuses with `invalid_arguments` naming
        # `steps` is not sent a second time with the same body and thread and no `steps`, or exits other
        # than 0 (the fallback fires only on `validation_error`).
        calls = [self.sent_json(c) for c in self.message_calls()]
        self.assertEqual(len(calls), 2, self.done.stdout + self.done.stderr)
        self.assertIn("steps", calls[0])
        self.assertNotIn("steps", calls[1])
        self.assertEqual((calls[1]["body"], calls[1]["reply_to"]), (NOTE, THREAD))
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)

    def test_a_list_refused_with_invalid_arguments_is_named_on_standard_error(self):
        # Scenario: The inbox call command refuses a list for its size
        # Fails when: a list refused with `invalid_arguments` naming `steps` leaves standard error with other
        # than one line, or with a line that does not say that the checklist was refused, or the send exits
        # other than 0.
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        lines = stderr_lines(self.done)
        self.assertEqual(len(lines), 1, self.done.stderr)
        self.assertRegex(lines[0].lower(), r"checklist", self.done.stderr)
        self.assertRegex(lines[0].lower(), r"refus", self.done.stderr)


class InvalidArgumentsNotNamingStepsTest(SayBase):
    def test_invalid_arguments_that_names_no_steps_is_not_sent_again(self):
        # Scenario: A refusal of another kind
        # Guard: the command sends again only on `validation_error` today, so an `invalid_arguments` is not
        # sent again; the test holds that while `invalid_arguments` naming `steps` is added.
        # Fails when: a call with the list that Plannotator refuses with `invalid_arguments` whose message
        # names `subject` and not `steps` is sent again with no list, though a call with no list would be
        # taken, or the send exits other than 1.
        self.say_ready()
        self.answer({"result": result([], message=SAY_MESSAGE), "refuse_steps": INBOX_CALL_OTHER_FIELD})
        done = self.say()
        self.assertEqual(len(self.calls()), 1, self.calls())
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)

    def test_invalid_arguments_of_another_field_that_uses_the_word_steps_is_not_sent_again(self):
        # Scenario: A refusal of another kind
        # Fails when: a call with the list that Plannotator refuses with `invalid_arguments` whose message
        # names the field `subject` and holds the bare word steps in its text, but not the field prefix
        # `steps:`, is sent again with no list, or the send exits other than 1 (finding F1: the word steps
        # anywhere in the message counts as a refusal of the list).
        self.say_ready()
        self.answer({"result": result([], message=SAY_MESSAGE), "refuse_steps": INBOX_CALL_WORD_STEPS})
        done = self.say()
        self.assertEqual(len(self.calls()), 1, self.calls())
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)


# Fix round 1 of plannotator-0-29-47, finding F1: an `invalid_arguments` refusal counts as a refusal of the
# list only when its message holds the field prefix `steps:` (decisions.md, Program design: "Where does the
# test of a refused list read its code?"). The refusal names another field and uses the word steps in its
# text; its words are made up, in the form of the inbox call command.
INBOX_CALL_WORD_STEPS = {"code": "invalid_arguments",
                         "message": "Input validation error: Invalid arguments for tool send_message: subject: "
                                    "too many steps in the title"}


class MessageRefusedWithAndWithoutTheListTest(SayBase):
    def refused_twice(self, first):
        """A free message whose call with the list Plannotator refuses with `first`, and whose call with no
        list it refuses with BODY_REFUSED."""
        self.say_ready()
        self.answer(dict(BODY_REFUSED, refuse_steps=first))
        return self.say()

    def test_a_message_refused_with_and_without_the_list_fails_with_the_second_error(self):
        # Scenario: The message is refused with and without the list
        # Fails when: a message whose call with the list and whose call with no list Plannotator both refuse
        # with a `validation_error` is not tried twice, exits other than 1, or its standard error lacks the
        # code and the message of the second call.
        done = self.refused_twice(TOO_LONG)
        self.assertEqual(len(self.message_calls()), 2, self.calls())
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("%s: %s" % (BODY_REFUSED["code"], BODY_REFUSED["message"]), done.stderr)

    def test_a_message_refused_twice_says_nothing_of_a_refused_checklist(self):
        # Scenario: The message is refused with and without the list
        # Fails when: the line that says the checklist was refused is written though the send with no list
        # failed too, as when that line goes out before the second call is answered.
        done = self.refused_twice(AGENT_SESSION)
        self.assertEqual(len(self.message_calls()), 2, self.calls())
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(BODY_REFUSED["message"], done.stderr)
        self.assertNotRegex(done.stderr.lower(), r"checklist", done.stderr)


# Slice S2 of plannotator-0-29-47: refused supersedes refs go again with none.
#
# Expected values come from the delta spec context-send of plannotator-0-29-47 (the requirement "Refused
# supersedes refs never stop a message" and its three scenarios). The refusal of a ref on a ticked, unsent
# card follows the text that the sandbox run printed for 0.29.47 (evidence/01-sandbox/refusals.md), cut to
# the words of the spec.
#
# Assumptions of S2:
# - The stand-in answers a call that holds `supersedes` with the answer `refuse_supersedes`, and checks
#   `refuse_steps` first, so a call that holds both meets the refusal of the list (the order of the fallbacks
#   in decisions.md: the checklist first, then the supersedes refs).
# - "Standard error names `msg_1/q-2` as not withdrawn" is one line that holds `msg_1/q-2` and a form of
#   `withdraw`; with two refs, the one line names both, since the resend withdraws neither.
# - "The rest unchanged": the second call holds every key of the first, with the same values, but
#   `supersedes` (body, thread, `done`, `steps` and the key of the send).
# - "Another error" on the call with no `supersedes` is a code that is neither `invalid_supersedes` nor a
#   refusal of the list, so no fallback of the list can add a call; its words are made up.
TICKED = {"code": "invalid_supersedes",
          "message": "supersedes msg_1/q-2: the person has picked \"Build\" on msg_1/q-2 and it may still be "
                     "sent, so it was not replaced."}
THREAD_GONE = {"exit": 1, "code": "thread_not_found",
               "message": "reply_to: no thread %s in this project; nothing was sent" % THREAD}
SUPERSEDES_OTHER = {"code": "invalid_arguments",
                    "message": "Input validation error: Invalid arguments for tool send_message: supersedes: "
                               "expected <message id>/<key>"}


def withdrawn_lines(done, *refs):
    """The lines of standard error that hold each of `refs` and a form of `withdraw`."""
    return [ln for ln in stderr_lines(done)
            if all(r in ln for r in refs) and re.search(r"withdr", ln.lower())]


class OwnerTickedTheWithdrawnCardTest(SayBase):
    """Scenario The owner ticked the card that a message withdraws: `say --done msg_1/a-1 --supersedes
    msg_1/q-2`, and the stand-in refuses the call that holds `supersedes` with `invalid_supersedes` and takes
    the same message with none."""

    def setUp(self):
        super().setUp()
        self.say_ready()
        self.answer({"result": result([], message=SAY_MESSAGE), "refuse_supersedes": TICKED})
        self.done = self.say("--done", "msg_1/a-1", "--supersedes", "msg_1/q-2")

    def test_the_message_goes_again_with_the_same_body_and_done_and_no_supersedes(self):
        # Scenario: The owner ticked the card that a message withdraws
        # Fails when: after the refusal `invalid_supersedes` the command sends no second call, or a second
        # call that still holds `supersedes`, or whose body, thread, `done` or other keys differ from those
        # of the first call.
        calls = [self.sent_json(c) for c in self.message_calls()]
        self.assertEqual(len(calls), 2, self.done.stdout + self.done.stderr)
        self.assertEqual(calls[0].get("supersedes"), ["msg_1/q-2"], calls[0])
        self.assertNotIn("supersedes", calls[1])
        self.assertEqual(calls[1]["body"], NOTE)
        self.assertEqual(calls[1].get("done"), ["msg_1/a-1"], calls[1])
        first = dict(calls[0])
        first.pop("supersedes")
        self.assertEqual(calls[1], first)

    def test_the_message_counts_as_sent(self):
        # Scenario: The owner ticked the card that a message withdraws
        # Fails when: a message whose refs Plannotator refused and whose send with no refs it took prints no
        # line `say <message id>`, or exits other than 0.
        self.assertEqual(self.done.stdout.split(), ["say", SAY_MESSAGE], self.done.stdout + self.done.stderr)
        self.assertEqual(self.done.returncode, 0, self.done.stderr)

    def test_standard_error_names_the_ref_not_withdrawn_in_one_line(self):
        # Scenario: The owner ticked the card that a message withdraws
        # Fails when: standard error holds other than one line, or that line does not name `msg_1/q-2` as
        # not withdrawn.
        lines = stderr_lines(self.done)
        self.assertEqual(len(lines), 1, self.done.stderr)
        self.assertEqual(len(withdrawn_lines(self.done, "msg_1/q-2")), 1, self.done.stderr)

    def test_no_call_replaces_the_ticked_card(self):
        # Scenario: The owner ticked the card that a message withdraws (the rule: the command never replaces
        # a card that the owner ticked)
        # Fails when: a call after the refusal carries a `supersedes`, such as the `msg_1/q-2@1` that the
        # refusal of Plannotator offers, or the message is not sent again at all.
        calls = [self.sent_json(c) for c in self.message_calls()]
        self.assertEqual(len(calls), 2, self.done.stdout + self.done.stderr)
        for call in calls[1:]:
            self.assertNotIn("supersedes", call)
            self.assertNotIn("msg_1/q-2@", json.dumps(call), call)


class TwoRefsNotWithdrawnTest(SayBase):
    def test_standard_error_names_every_ref_that_the_resend_drops(self):
        # Scenario: The owner ticked the card that a message withdraws (two refs: the resend withdraws
        # neither)
        # Fails when: `say --supersedes msg_1/q-2 --supersedes msg_2` refused with `invalid_supersedes` that
        # names `msg_1/q-2` is not sent again with no `supersedes`, exits other than 0, or its line on
        # standard error does not name both refs as not withdrawn.
        self.say_ready()
        self.answer({"result": result([], message=SAY_MESSAGE), "refuse_supersedes": TICKED})
        done = self.say("--supersedes", "msg_1/q-2", "--supersedes", "msg_2")
        calls = [self.sent_json(c) for c in self.message_calls()]
        self.assertEqual(len(calls), 2, done.stdout + done.stderr)
        self.assertNotIn("supersedes", calls[1])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(len(withdrawn_lines(done, "msg_1/q-2", "msg_2")), 1, done.stderr)


class MessageRefusedWithAndWithoutTheRefsTest(SayBase):
    def setUp(self):
        super().setUp()
        self.say_ready()
        self.answer(dict(THREAD_GONE, refuse_supersedes=TICKED))
        self.done = self.say("--done", "msg_1/a-1", "--supersedes", "msg_1/q-2")

    def test_a_message_refused_with_and_without_the_refs_fails_with_the_second_error(self):
        # Scenario: The message is refused with and without the refs
        # Fails when: a message whose call with `supersedes` Plannotator refuses with `invalid_supersedes`
        # and whose call with none it refuses with another error is not tried exactly twice, exits other
        # than 1, or its standard error lacks the code and the message of the second call.
        calls = [self.sent_json(c) for c in self.message_calls()]
        self.assertEqual(len(calls), 2, self.done.stdout + self.done.stderr)
        self.assertNotIn("supersedes", calls[1])
        self.assertEqual(self.done.returncode, 1, self.done.stdout + self.done.stderr)
        self.assertIn("%s: %s" % (THREAD_GONE["code"], THREAD_GONE["message"]), self.done.stderr)

    def test_a_message_refused_twice_says_nothing_of_refs_not_withdrawn(self):
        # Scenario: The message is refused with and without the refs (the rule: the line on the refs is
        # written only when Plannotator takes the send with none)
        # Guard: the command writes no line on refs today; the test holds that while the fallback is added.
        # Fails when: the line that names the refs not withdrawn is written though the send with no refs
        # failed too, or the send prints a line `say <message id>`.
        self.assertEqual(self.done.returncode, 1, self.done.stdout + self.done.stderr)
        self.assertEqual(withdrawn_lines(self.done, "msg_1/q-2"), [], self.done.stderr)
        self.assertNotIn(SAY_MESSAGE, self.done.stdout)


class RefusalOfTheRefsOfAnotherKindTest(SayBase):
    def test_a_call_with_supersedes_refused_with_another_code_is_not_sent_again(self):
        # Scenario: The message is refused with and without the refs (the edge of the rule: only
        # `invalid_supersedes` sends the message again with no refs)
        # Guard: the command sends no message again on a refusal that is neither `invalid_supersedes` nor a
        # refusal of the list today; the test holds that while the fallback of the refs is added.
        # Fails when: a call with `supersedes` that Plannotator refuses with `invalid_arguments` naming
        # `supersedes` and not `steps` is sent again with no refs, though a call with none would be taken,
        # or the send exits other than 1.
        self.say_ready()
        self.answer({"result": result([], message=SAY_MESSAGE), "refuse_supersedes": SUPERSEDES_OTHER})
        done = self.say("--supersedes", "msg_1/q-2")
        self.assertEqual(len(self.calls()), 1, self.calls())
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)


class ListAndRefsBothRefusedTest(SayBase):
    """Scenario The list and the refs are both refused: the stand-in refuses the call that holds `steps` and
    `supersedes` with the `invalid_arguments` of the inbox call command, the call with no `steps` with
    `invalid_supersedes`, and takes the call with neither."""

    def setUp(self):
        super().setUp()
        self.say_ready()
        self.answer({"result": result([], message=SAY_MESSAGE), "refuse_steps": INBOX_CALL_TOO_BIG,
                     "refuse_supersedes": TICKED})
        self.done = self.say("--done", "msg_1/a-1", "--supersedes", "msg_1/q-2")

    def test_three_calls_the_last_with_neither_steps_nor_supersedes(self):
        # Scenario: The list and the refs are both refused
        # Fails when: the command makes other than three calls, the second still holds `steps` or lacks
        # `supersedes`, the last holds `steps` or `supersedes`, its body or `done` differ, or the send exits
        # other than 0.
        calls = [self.sent_json(c) for c in self.message_calls()]
        self.assertEqual(len(calls), 3, self.done.stdout + self.done.stderr)
        self.assertIn("steps", calls[0])
        self.assertIn("supersedes", calls[0])
        self.assertNotIn("steps", calls[1])
        self.assertIn("supersedes", calls[1])
        self.assertNotIn("steps", calls[2])
        self.assertNotIn("supersedes", calls[2])
        self.assertEqual((calls[2]["body"], calls[2].get("done")), (NOTE, ["msg_1/a-1"]))
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)

    def test_standard_error_holds_one_line_for_the_checklist_and_one_for_the_refs(self):
        # Scenario: The list and the refs are both refused
        # Fails when: standard error holds other than two lines, or not one that says the checklist was
        # refused and one that names `msg_1/q-2` as not withdrawn, or the send prints no line `say <message
        # id>`.
        lines = stderr_lines(self.done)
        self.assertEqual(len(lines), 2, self.done.stderr)
        checklist = [ln for ln in lines if re.search(r"checklist", ln.lower()) and re.search(r"refus", ln.lower())]
        self.assertEqual(len(checklist), 1, self.done.stderr)
        self.assertEqual(len(withdrawn_lines(self.done, "msg_1/q-2")), 1, self.done.stderr)
        self.assertEqual(self.done.stdout.split(), ["say", SAY_MESSAGE], self.done.stdout + self.done.stderr)


class StageUpdatesTheChecklistTest(ChecklistBase):
    """Requirement stage updates the checklist of the thread, its scenarios and the edges of its rule: the
    update goes out only at a stage with no opener, with Plannotator on, a session in the shell, a thread of
    the run and no `--print`."""

    def stage_tests_first_of_s3(self, *extra, env=None):
        """A build of four slices whose run has a thread, S1 and S2 done, then `stage "Tests first" --slice
        S3`."""
        self.build_started()
        self.change_folder([(3, 3), (2, 2), (0, 4), (0, 2)])
        self.stage_record("Intake")
        self.stage_record("Code", "S2")
        return self.stage("Tests first", "--slice", "S3", *extra, env=env)

    def test_tests_first_of_s3_makes_one_steps_call_and_sends_no_message(self):
        # Scenario: A stage of a slice turns its step to in work
        # Fails when: `stage "Tests first" --slice S3` in a build whose run has a thread makes no call of
        # the action `steps`, more than one call, a call with other words than
        # `inbox call --session <session> steps -`, sends a message, or exits other than 0.
        done = self.stage_tests_first_of_s3()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        calls = self.calls()
        self.assertEqual(len(calls), 1, calls)
        self.assertEqual(calls[0]["argv"], ["inbox", "call", "--session", SESSION, "steps", "-"])

    def test_the_steps_call_names_the_thread_and_holds_build_s3_doing(self):
        # Scenario: A stage of a slice turns its step to in work
        # Fails when: the call of the action `steps` names another thread than that of the run, holds a
        # `body`, or its list is not `Idea` done, `Build: S1` and `Build: S2` done, `Build: S3` doing,
        # `Build: S4` to do, and `Verify` and `Ship` to do.
        done = self.stage_tests_first_of_s3()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        calls = [c for c in self.calls() if c.get("action") == "steps"]
        self.assertEqual(len(calls), 1, self.calls())
        sent = self.sent_json(calls[0])
        self.assertEqual(sent.get("thread_id"), THREAD, sent)
        self.assertNotIn("body", sent)
        self.assertEqual([(s.get("step"), s.get("status")) for s in sent.get("steps") or []],
                         [("Idea", "done"), ("Build: S1", "done"), ("Build: S2", "done"), ("Build: S3", "doing"),
                          ("Build: S4", "todo"), ("Verify", "todo"), ("Ship", "todo")])

    def test_a_refused_update_keeps_the_record_names_the_refusal_and_exits_0(self):
        # Scenario: The update of the checklist is refused
        # Fails when: `stage Facts` in a run with a thread makes no call of the action `steps`, or, when
        # Plannotator refuses that call, loses the `stage` record, exits other than 0, writes no line or
        # more than one on standard error, a line that does not name the refusal, or prints other than the
        # line of the stage.
        self.stage_ready()
        self.answer(STEPS_REFUSED)
        done = self.stage("Facts")
        self.assertEqual(self.actions(), ["steps"], self.calls())
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        record = self.one_stage_record()
        self.assertEqual(record["body"].get("name"), "Facts")
        lines = stderr_lines(done)
        self.assertEqual(len(lines), 1, done.stderr)
        self.assertRegex(lines[0].lower(), r"refus|validation_error", done.stderr)
        self.assertEqual(done.stdout.splitlines(), ["stage %s" % record["id"]])

    def test_an_update_whose_program_cannot_run_exits_0_with_one_line_on_standard_error(self):
        # Scenario: The update of the checklist is refused (the rule: a failed update, not only a refused
        # one, does not fail the call)
        # Fails when: `stage Facts` in a run with a thread, whose program of Plannotator cannot run, exits
        # other than 0, loses its `stage` record, or writes no line or more than one on standard error.
        self.stage_ready()
        missing = os.path.join(self.base, "no-such-plannotator")
        done = self.stage("Facts", env=self.env(program=missing))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.one_stage_record()["body"].get("name"), "Facts")
        lines = stderr_lines(done)
        self.assertEqual(len(lines), 1, done.stderr)
        self.assertRegex(lines[0].lower(), r"refus|cannot|fail|no-such-plannotator", done.stderr)

    def test_a_printed_stage_writes_its_record_and_calls_no_plannotator(self):
        # Scenario: A printed stage updates no checklist
        # Guard: the code calls no Plannotator at a stage with no opener today; the test holds the edge of
        # `--print` while the update of the checklist is added.
        # Fails when: `stage Facts --print` in a run with a thread writes no `stage` record, calls
        # Plannotator, or exits other than 0.
        self.stage_ready()
        done = self.stage("Facts", "--print")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.one_stage_record()["body"].get("name"), "Facts")
        self.assert_not_called()

    def test_a_stage_with_plannotator_off_makes_no_steps_call(self):
        # Scenario: A printed stage updates no checklist (the edge of the switch: the update goes out only
        # with Plannotator on)
        # Guard: the code calls no Plannotator at a stage with no opener today.
        # Fails when: `stage Facts` in a run with a thread and `global.plannotator: off` calls Plannotator,
        # writes no `stage` record, or exits other than 0.
        self.stage_ready()
        self.switch_off()
        done = self.stage("Facts")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.one_stage_record()["body"].get("name"), "Facts")
        self.assert_not_called()

    def test_a_stage_in_a_shell_that_names_no_session_makes_no_steps_call(self):
        # Scenario: A printed stage updates no checklist (the edge of the session: the update goes out only
        # with a session in the shell)
        # Guard: the code calls no Plannotator at a stage with no opener today.
        # Fails when: `stage "Tests first" --slice S3` in a run with a thread, in a shell with no
        # CLAUDE_CODE_SESSION_ID, calls Plannotator or exits other than 0.
        done = self.stage_tests_first_of_s3(env=self.no_session_env())
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_not_called()

    def test_a_stage_with_an_opener_makes_no_steps_call(self):
        # Scenario: A stage of a slice turns its step to in work (the edge of the opener: a stage with an
        # opener carries the list in its message and makes no call of the action `steps`)
        # Guard: the code sends one message at a stage with an opener today and no other call.
        # Fails when: `stage "Product design"` in a run with a thread makes a call of the action `steps`
        # beside its opener, or sends other than one message.
        self.stage_ready()
        done = self.stage("Product design")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.actions(), ["send_message"], self.calls())


class AnswerThatNamesNoCardTest(RoundBase):
    def test_a_round_whose_answer_names_one_card_of_two_records_one_and_exits_1(self):
        # Scenario: An answer that names no card
        # Guard: kept as built on the owner's answer (decisions.md, Two error cases that the plan does not
        # name); the test holds the behaviour that the spec now names.
        # Fails when: a round of two questions whose answer names a card for the first only writes a
        # `status` `sent` for the second or none for the first, prints no line of the round, says nothing
        # of the question sent and not recorded, or exits other than 1.
        self.start()
        self.link()
        self.answer({"result": result([ASK])})
        done = self.ask([ITEM, ITEM_TWO])
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        first, second = self.question_ids()
        self.assertEqual([s["about"] for s in self.sent_statuses()], [[first]])
        lines = done.stdout.splitlines()
        self.assertEqual(len(lines), 1, done.stdout)
        self.assertEqual(lines[0].split()[:2], ["ask", MESSAGE], lines[0])
        self.assertRegex(done.stderr.lower(), r"not recorded", done.stderr)
        self.assertRegex(done.stderr.lower(), r"\b(1|one)\b", done.stderr)


class RunWithNoStartedEventTest(StageBase):
    def test_a_stage_on_a_run_with_no_started_event_exits_1_and_writes_nothing(self):
        # Scenario: A run with no started event
        # Guard: kept as built on the owner's answer (decisions.md, Two error cases that the plan does not
        # name); the test holds the behaviour that the spec now names.
        # Fails when: `stage Facts` on a run whose log holds a thread and no `started` event exits other
        # than 1, writes to the log, calls Plannotator, or its standard error does not say that the run has
        # no phase and name the `started` event.
        self.link()
        self.answer({"result": result([], message=STAGE_MESSAGE)})
        before = self.log_bytes()
        done = self.stage("Facts")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), before)
        self.assert_not_called()
        self.assertRegex(done.stderr.lower(), r"phase", done.stderr)
        self.assertIn("started", done.stderr)


# writing-for-owner S1 tests (appended): the four tests of an item of `ask`, and the section of an explained
# question. The seams are The question record and The round of the seam map: the command line of
# `context-send ask` on a temporary run folder, with the stand-in program for Plannotator. Expected values
# come from the delta spec context-send of the change and from the block The round of its interface sheet:
# the section is the heading `### <first line of the question>`, then the paragraph
# `**What this is about.** <topic>`, then the `:::question` block. The part of the test `new` is the field
# `topic` of an item (decisions.md, "Under which name does a caller give the part of the test new").
# Assumptions: a refusal names the item as `item <n>` and each test by its key as a word of its own; a
# blank line or more may stand between the heading, the paragraph and the block.
TOPIC = ("The sightings store is where the camera trap leaves each night's photos before the report reads "
         "them; no message of the thread has named it yet.")
TESTS_NEW = {"new": "yes", "shape": "no", "weight": "no", "fork": "no"}


class ItemWithNoAnswersTest(RoundBase):
    def assert_refused_and_nothing_written(self, done, before):
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(self.records("question"), [])
        self.assertEqual(self.log_bytes(), before)
        self.assert_not_called()

    def test_an_item_with_no_answers_is_refused(self):
        # Scenario: An item with no answers is refused
        # Fails when: a round whose second item holds no `tests` writes a question or calls Plannotator,
        # exits other than 1, or standard error does not name `item 2` and the four tests.
        self.ready([ASK, ASK_TWO])
        before = self.log_bytes()
        second = {k: v for k, v in ITEM_TWO.items() if k != "tests"}
        done = self.ask([ITEM, second])
        self.assert_refused_and_nothing_written(done, before)
        self.assertIn("item 2", done.stderr)
        for test in ("new", "shape", "weight", "fork"):
            self.assertRegex(done.stderr, r"\b%s\b" % test, "standard error names no test %r" % test)

    def test_an_item_with_two_answers_is_refused(self):
        # Scenario: An item with no answers is refused
        # The checks of a question: fewer than four answers.
        # Fails when: a second item whose `tests` answer only `new` and `shape` is taken as whole, so that a
        # question is written or the round is sent, or standard error does not name `item 2`, `weight` and
        # `fork`.
        self.ready([ASK, ASK_TWO])
        before = self.log_bytes()
        second = dict(ITEM_TWO, tests={"new": "no", "shape": "no"})
        done = self.ask([ITEM, second])
        self.assert_refused_and_nothing_written(done, before)
        self.assertIn("item 2", done.stderr)
        for test in ("weight", "fork"):
            self.assertRegex(done.stderr, r"\b%s\b" % test, "standard error names no test %r" % test)

    def test_an_item_with_a_yes_and_no_part_is_refused(self):
        # Scenario: A yes with no part is refused
        # Done when: `context-send ask` ... refuses an item with no answers and an item with a yes and no
        # part, with nothing written. (The scenario through an item of `ask`.)
        # Fails when: an item with `new` as yes and no `topic` is written or sent, exits other than 1, or
        # standard error does not name `item 1`, the test `new` and the part `topic`.
        self.ready([ASK])
        before = self.log_bytes()
        done = self.ask([dict(ITEM, tests=TESTS_NEW)])
        self.assert_refused_and_nothing_written(done, before)
        self.assertIn("item 1", done.stderr)
        self.assertRegex(done.stderr, r"\bnew\b")
        self.assertRegex(done.stderr, r"\btopic\b")


class QuestionWithOneYesTest(RoundBase):
    """Scenario A question with one yes goes out as a section: one item with `new` as yes and a `topic`
    text, one test for each of its outcomes."""

    def setUp(self):
        super().setUp()
        self.ready([ASK])
        self.done = self.ask([dict(ITEM, tests=TESTS_NEW, topic=TOPIC)])

    def body(self):
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        bodies = self.bodies()
        self.assertEqual(len(bodies), 1, bodies)
        return bodies[0]

    def test_the_section_stands_above_the_card_in_one_message(self):
        # Scenario: A question with one yes goes out as a section
        # Done when: `context-send ask` sends a question with the four answers and a yes for `new` as a
        # section above its card.
        # Fails when: the message holds no heading `### <first line of the question>`, no paragraph that
        # opens with the bold words `What this is about.` and holds the `topic` text, or they do not stand in
        # that order right above the `:::question` block.
        body = self.body()
        section = r"(?m)^### %s\n\n+\*\*What this is about\.\*\* %s\n\n+:::question\n%s\n" % (
            re.escape(ASK), re.escape(TOPIC), re.escape(ASK))
        self.assertRegex(body, section)

    def test_the_section_stands_once(self):
        # Scenario: A question with one yes goes out as a section
        # Fails when: the heading or the paragraph on what the question is about stands more than once in the
        # message, or the card of the question goes out twice.
        body = self.body()
        self.assertEqual(len(re.findall(r"(?m)^### %s$" % re.escape(ASK), body)), 1, body)
        self.assertEqual(body.count("**What this is about.**"), 1, body)
        self.assertEqual(first_lines(body), [ASK], body)

    def test_the_log_holds_the_question_and_one_status_sent(self):
        # Scenario: A question with one yes goes out as a section
        # Guard: before the change `ask` already writes the fields of an item as they stand and one `status`
        # `sent` for its question; the test holds that while the checks of the four tests are added.
        # Fails when: the log holds no question with the four answers and the `topic` text of the item, or
        # it holds no `status` `sent` for it, or more than one.
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        questions = self.records("question")
        self.assertEqual(len(questions), 1, questions)
        self.assertEqual(questions[0]["body"].get("tests"), TESTS_NEW)
        self.assertEqual(questions[0]["body"].get("topic"), TOPIC)
        self.assertEqual([s["about"] for s in self.sent_statuses()], [[questions[0]["id"]]])



# writing-for-owner S2 tests (appended): the shows file of an item, and a round of explained questions and quick
# questions. The seams are The question record and The round of the seam map: the command line of
# `context-send ask` on a temporary run folder, with the stand-in program for Plannotator. Expected values come
# from the delta spec context-send of the change and from the blocks The question record and The round of its
# interface sheet: an item names a file of one fenced block as `shows_file`, and the record keeps the block as
# `shows` with no path of the file; a section is `### <first line of the question>`, then
# `**What this is about.** <topic>`, the fenced block, `**What a wrong pick costs.** <cost>`, and
# `**What each choice leads to.**` with one line `- **<label>:** <leads>` for each choice, then the
# `:::question` block; the quick questions stand after the sections under the heading `### Quick questions`.
# Assumptions: the block kept as `shows` is compared with no white space at its two ends; one blank line or more
# may stand between the parts of a section; the shows file is written into the temporary folder of the test.
SHOWN_MERMAID = "```mermaid\nflowchart LR\n  Camera --> Clock[camera clock] --> Report\n```"
COST = "A wrong pick stamps a month of sightings with the wrong night, and the report must be run again."
LEADS_CAMERA = "Each photo keeps the stamp of its own camera, and the report corrects the drift."
LEADS_REPORT = "The report stamps each sighting when it reads it, and the camera keeps no clock."
TESTS_SHAPE = {"new": "no", "shape": "yes", "weight": "no", "fork": "no"}
TESTS_ALL = {"new": "yes", "shape": "yes", "weight": "yes", "fork": "yes"}


class ShowsFileBase(RoundBase):
    def shows_file(self, text=SHOWN_MERMAID + "\n", name="shown-clock.md"):
        path = os.path.join(self.base, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def explained_item(self):
        """ITEM_TWO with four answers of yes and every part: the topic, a shows file, the cost and the leads."""
        choice = [dict(ITEM_TWO["choice"][0], leads=LEADS_CAMERA), dict(ITEM_TWO["choice"][1], leads=LEADS_REPORT)]
        return dict(ITEM_TWO, tests=TESTS_ALL, topic=TOPIC, shows_file=self.shows_file(), cost=COST, choice=choice)

    def section_pattern(self):
        """The section of the explained item, from its heading to the first line of its block."""
        return (r"(?m)^### %s\n\n+\*\*What this is about\.\*\* %s\n\n+%s\n\n+\*\*What a wrong pick costs\.\*\* %s"
                r"\n\n+\*\*What each choice leads to\.\*\*\n\n+- \*\*The camera clock:\*\* %s\n+"
                r"- \*\*The report clock:\*\* %s\n\n+:::question\n%s\n") % (
            re.escape(ASK_TWO), re.escape(TOPIC), re.escape(SHOWN_MERMAID), re.escape(COST),
            re.escape(LEADS_CAMERA), re.escape(LEADS_REPORT), re.escape(ASK_TWO))

    def one_body(self, done):
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        bodies = self.bodies()
        self.assertEqual(len(bodies), 1, bodies)
        return bodies[0]


class ItemNamesItsShowsFileTest(ShowsFileBase):
    def setUp(self):
        super().setUp()
        self.ready([ASK])
        self.done = self.ask([dict(ITEM, tests=TESTS_SHAPE, shows_file=self.shows_file())])

    def test_the_record_holds_the_block_of_the_file_as_shows(self):
        # Scenario: An item names its shows file
        # Fails when: an item with `shape` as yes and a `shows_file` of one Mermaid block is refused, or the new
        # question record does not hold that block, with its fence, as `shows`.
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        questions = self.records("question")
        self.assertEqual(len(questions), 1, questions)
        self.assertEqual(str(questions[0]["body"].get("shows")).strip(), SHOWN_MERMAID)

    def test_the_record_holds_no_path_of_the_file(self):
        # Scenario: An item names its shows file
        # Fails when: the new question record keeps the path of the shows file, as `shows_file` or in any other
        # field, so that the log holds a path of the caller's file.
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        questions = self.records("question")
        self.assertEqual(len(questions), 1, questions)
        self.assertNotIn("shows_file", questions[0]["body"])
        self.assertNotIn("shown-clock.md", self.log_bytes().decode("utf-8"))


class ItemWhoseShowsFileDoesNotExistTest(ShowsFileBase):
    def test_a_shows_file_that_names_no_file_exits_2_and_sends_nothing(self):
        # Scenario: An item whose shows file does not exist
        # Fails when: an item whose `shows_file` names no file exits other than 2, writes a question, or calls
        # Plannotator.
        self.ready([ASK])
        before = self.log_bytes()
        missing = os.path.join(self.base, "no-such-shows.md")
        done = self.ask([dict(ITEM, tests=TESTS_SHAPE, shows_file=missing)])
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(self.records("question"), [])
        self.assertEqual(self.log_bytes(), before)
        self.assert_not_called()


class EachYesAddsItsPartTest(ShowsFileBase):
    def test_the_four_parts_stand_above_the_card_in_the_order_of_the_tests(self):
        # Scenario: Each yes adds its part to the section
        # Fails when: the message of an item with four answers of yes and every part lacks, above its card, the
        # paragraph on what the question is about, the fenced block, the paragraph on what a wrong pick costs or
        # the line of each choice on what it leads to, or holds them in another order.
        self.ready([ASK_TWO])
        body = self.one_body(self.ask([self.explained_item()]))
        self.assertRegex(body, self.section_pattern())


class SectionsFirstAndQuickQuestionsTogetherTest(ShowsFileBase):
    def intro_file(self):
        path = os.path.join(self.base, "intro.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(INTRO)
        return path

    def test_the_intro_then_the_section_then_the_quick_questions(self):
        # Scenario: The sections come first and the quick questions together
        # Fails when: a round of three items, the second with a yes, goes out as more than one message, or its
        # body does not hold the text of `intro.md`, then the section of the second question, then the heading
        # `### Quick questions`, then the cards of the first and the third question, in that order.
        self.ready([ASK_TWO, ASK, TEXT_ASK])
        items = [ITEM, dict(ITEM_TWO, tests=TESTS_NEW, topic=TOPIC), TEXT]
        done = self.send("ask", "--run", self.run_dir, "--file", self.round_file(items),
                         "--intro-file", self.intro_file())
        body = self.one_body(done)
        order = (r"(?ms)\A%s\n+### %s\n\n+\*\*What this is about\.\*\* %s\n\n+:::question\n%s\n.*?^:::\n+"
                 r"### Quick questions\n\n*:::question\n%s\n.*?^:::question\n%s\n") % (
            re.escape(INTRO.strip()), re.escape(ASK_TWO), re.escape(TOPIC), re.escape(ASK_TWO), re.escape(ASK),
            re.escape(TEXT_ASK))
        self.assertRegex(body, order)

    def test_the_status_of_each_question_names_the_card_that_stands_for_it(self):
        # Scenario: The sections come first and the quick questions together
        # The requirement ask writes a round, sends it as one message and records the send: one `status` `sent`
        # with `<message id>/<key>` of the card of each question, in a round whose body puts the section first.
        # The stand-in answers with one key for each card in the order of the body (section first), as
        # Plannotator gives the cards of a message; a card stands for the question whose ask is its prompt.
        # Fails when: the status of a question names the key of another question's card, as when the keys are
        # taken in the order of the log and not in the order of the cards of the body.
        self.ready([ASK_TWO, ASK, TEXT_ASK])
        items = [ITEM, dict(ITEM_TWO, tests=TESTS_NEW, topic=TOPIC), TEXT]
        done = self.send("ask", "--run", self.run_dir, "--file", self.round_file(items),
                         "--intro-file", self.intro_file())
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        card_of = {ASK_TWO: "%s/%s" % (MESSAGE, KEY), ASK: "%s/q-00000001" % MESSAGE,
                   TEXT_ASK: "%s/q-00000002" % MESSAGE}
        ask_of = {q["id"]: q["body"]["ask"] for q in self.records("question")}
        refs = {ask_of[s["about"][0]]: s["body"]["ref"] for s in self.sent_statuses()}
        self.assertEqual(refs, card_of)


class RoundOfAnExplainedAndTwoQuickQuestionsTest(ShowsFileBase):
    """Done when: a round of one question with four answers of yes and two quick questions goes out as one
    message, with the four parts of the section above its card and the two quick questions under one heading,
    and the cards print gives the same body."""

    def setUp(self):
        super().setUp()
        self.ready([ASK_TWO, ASK, TEXT_ASK])
        self.done = self.ask([ITEM, self.explained_item(), TEXT])

    def test_one_message_with_the_section_and_the_quick_questions_under_one_heading(self):
        # Scenario: Each yes adds its part to the section
        # Done when: one message, the four parts of the section above its card, the two quick questions under
        # one heading.
        # Fails when: the round goes out as more than one message, its body does not start with the section of
        # the explained question with its four parts in order above its card, or the two quick questions do not
        # stand after it under the one heading `### Quick questions`.
        body = self.one_body(self.done)
        self.assertTrue(body.startswith("### %s\n" % ASK_TWO), body)
        self.assertRegex(body, self.section_pattern())
        self.assertEqual(re.findall(r"(?m)^### .*$", body), ["### %s" % ASK_TWO, "### Quick questions"], body)
        self.assertRegex(body, r"(?ms)^### Quick questions\n\n*:::question\n%s\n.*?^:::question\n%s\n" % (
            re.escape(ASK), re.escape(TEXT_ASK)))

    def test_the_cards_print_gives_the_same_body(self):
        # Scenario: The sections come first and the quick questions together
        # Done when: the cards print gives the same body.
        # Fails when: `context-print cards` on the questions of the round, before the send, prints another text
        # than the body of the message: another order, another section or no heading of the quick questions.
        body = self.one_body(self.done)
        printed = self.cards_of_copy()
        self.assertEqual(printed.returncode, 0, printed.stderr)
        self.assertEqual(printed.stdout.strip(), body.strip())


# writing-for-owner S5 tests (appended): what the level before settled, in the opener of a design level. The seam
# is The send command of the seam map: the command line of `context-send stage` on a temporary run folder, with the
# stand-in program for Plannotator. Expected values come from the delta spec context-send of the change (The opener
# of a design level says what the level before settled) and from the block The send command of its interface
# sheet: after the diagram, the heading `### Settled at <level before>`, then one line for each decision and each
# answered question of the scope of that level (`product`, `architecture`, `program-design`) since the newest
# `stage` record `Intake`, in the order of the log, in the form `- <first line of the question>: <the pick or the
# answer, cut at 160 characters> (you)` for an answer of the owner and `(the agent)` for a decision of the agent; a
# record that a later record replaced is left out; the picks of a card are joined with `; `; with no such record
# the sentence `Nothing new was settled at <level before>.`; past twelve lines the sentence `<n> decisions were
# settled at <level before>; the list is attached.` and one attachment, `openers/<stage name in kebab form>.md`
# under the run folder, which holds the heading and every line; then one fixed sentence for the level; then the
# text of `--file`. The records of the log are made up, and are written with `context-record add` and
# `context-record answer`.
#
# Assumptions:
# - `<n>` of the sentence past twelve lines is written in digits (`14 decisions were settled ...`), as the
#   placeholder of the interface sheet reads.
# - The lines of the list stand one under the other with no blank line between them; one blank line or more may
#   stand between the diagram, the heading, the list, the fixed sentence and the text of `--file`.
# - A line cut at 160 characters holds the first 160 characters of the pick or the answer and not the 161st; the
#   test does not say what, if anything, marks the cut.
# - The attachment is a path in the list `attachments` of the JSON on standard input of the stand-in, as `--attach`
#   gives it, and a relative path is read from the working folder of the command.
# - The `stage` record `Intake`, the decisions, the questions and the answers are written with `context-record`
#   in the phase `idea` of the run, in the order of the test, so that the order of the log is the order of the
#   test; each question is answered right after it is written.
SETTLED_ARCH = "Architecture design settles the parts of the change and the seam that the tests of each part go through."
SETTLED_PROGRAM = ("Program design settles what a caller of each part types and gets: the interfaces, the errors, "
                   "the libraries and the names.")
SETTLED_SLICES = ("Slices and tests settles the cut of the change into slices, the tests of each slice and what the "
                  "docs must learn.")
OWNER_ASK = "Who reads the night report first?"
OWNER_PICK = "The ranger"
AGENT_ASK = "Which nights does the report cover?"
AGENT_PICK = "Every night since the last report"
OWNER_LINE = "- Who reads the night report first?: The ranger (you)"
AGENT_LINE = "- Which nights does the report cover?: Every night since the last report (the agent)"
CARD_ASK = "Which sensors does the first camera trap carry?"
CARD_LINE = "- Which sensors does the first camera trap carry?: A heat sensor; A rain gauge (you)"
PICK_160 = ("A file per night under the folder of the trap, named by the date of the night, which the report reads "
            "in the order of the dates, never writes again: kept a year")
PICK_161 = ("A file per night under the folder of the trap, named by the date of the night, which the report reads "
            "in the order of the dates, never writes again: kept 9 years")
PICK_161_CUT = ("A file per night under the folder of the trap, named by the date of the night, which the report reads "
                "in the order of the dates, never writes again: kept 9 year")
LONG_ASK = "Where does the trap keep its nights?"


def settled_lines(text, before):
    """The lines of the list under the heading `### Settled at <before>` of a text: the lines that start with `- `
    right after the heading and its blank lines. None when the text holds no such heading."""
    lines = text.splitlines()
    heading = "### Settled at %s" % before
    if heading not in lines:
        return None
    rest = lines[lines.index(heading) + 1:]
    while rest and not rest[0].strip():
        rest = rest[1:]
    found = []
    for line in rest:
        if not line.startswith("- "):
            break
        found.append(line)
    return found


def after_the_diagram(body):
    """The text of a body after the closing fence of its first Mermaid block, or None."""
    fence = re.search(r"(?ms)^```mermaid[ \t]*\n.*?^```[ \t]*$", body)
    return body[fence.end():] if fence else None


class SettledBase(StageBase):
    def intake(self):
        self.record("add", "stage", "--name", "Intake")

    def decision(self, ask, pick, scope, replaces=None):
        """One decision of the agent with the pick `pick` in the scope `scope`; its id."""
        return self.record("add", "decision", "--ask", ask, "--choice", pick, "--choice", "Some other way",
                           "--pick", pick, "--reason", "It is the plain way.", "--scope", scope,
                           *(["--replaces", replaces] if replaces else []))

    def question(self, ask, pick, scope):
        """One question of one pick in the scope `scope`, with `pick` as its recommended choice; its id."""
        return self.record("add", "question", "--ask", ask, "--background", "The report reads the nights.",
                           "--choice", pick, "--pro", "p1", "--con", "c1",
                           "--choice", "Some other way", "--pro", "p2", "--con", "c2",
                           "--recommended", pick, *FOUR_NO, "--scope", scope)

    def owner_answered(self, ask, pick, scope):
        question = self.question(ask, pick, scope)
        self.record("answer", question, "--by", "owner", "--choice", pick, "--quote", pick)
        return question

    def card_answered(self, scope):
        """A card of three boxes in the scope `scope` that the owner answered with the first and the third box."""
        card = self.record("add", "question", "--ask", CARD_ASK, "--background", "Each sensor costs battery.",
                           "--kind", "multi", "--choice", "A heat sensor", "--detail", "Wakes the camera",
                           "--choice", "A light sensor", "--detail", "Stops the flash",
                           "--choice", "A rain gauge", "--detail", "Marks the wet nights",
                           "--recommended-picks", "A heat sensor", *FOUR_NO, "--scope", scope)
        self.record("answer", card, "--by", "owner", "--pick", "A heat sensor", "--pick", "A rain gauge",
                    "--quote", "the heat sensor and the rain gauge")
        return card

    def product_settled(self):
        """Since an Intake record: one question of the scope `product` that the owner answered, then one decision
        of the agent of that scope."""
        self.intake()
        self.owner_answered(OWNER_ASK, OWNER_PICK, "product")
        self.decision(AGENT_ASK, AGENT_PICK, "product")

    def many_decisions(self, count, scope="program-design"):
        lines = []
        for number in range(1, count + 1):
            ask = "Which name does part %d of the trap take?" % number
            self.decision(ask, "Part %d" % number, scope)
            lines.append("- %s: Part %d (the agent)" % (ask, number))
        return lines

    def opened(self, name, *extra):
        done = self.stage(name, *extra)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return self.opener_body(done)

    def one_message(self, done):
        calls = self.message_calls()
        self.assertEqual(len(calls), 1, done.stdout + done.stderr)
        return self.sent_json(calls[0])


class ArchitectureDesignListsProductDesignTest(SettledBase):
    def test_the_heading_and_the_two_lines_stand_right_after_the_diagram(self):
        # Scenario: The opener of Architecture design lists what Product design settled
        # Fails when: the opener of Architecture design holds no heading `### Settled at Product design` right
        # after the diagram, or under it not the line of the owner's answer then the line of the agent's
        # decision, each with the first line of its question, its answer or pick, and who decided.
        self.stage_ready()
        self.product_settled()
        rest = after_the_diagram(self.opened("Architecture design"))
        self.assertRegex(rest, r"^\n+### Settled at Product design\n+%s\n%s\n" % (
            re.escape(OWNER_LINE), re.escape(AGENT_LINE)))

    def test_the_sentence_on_what_architecture_design_settles_follows_the_list(self):
        # Scenario: The opener of Architecture design lists what Product design settled
        # Fails when: the opener holds no sentence on what Architecture design settles, or holds it before the
        # last line of the list.
        self.stage_ready()
        self.product_settled()
        body = self.opened("Architecture design")
        self.assertIn(SETTLED_ARCH, body)
        self.assertIn(AGENT_LINE, body)
        self.assertLess(body.index(AGENT_LINE), body.index(SETTLED_ARCH), body)

    def test_a_record_before_the_newest_intake_is_left_out(self):
        # Scenario: The opener of Architecture design lists what Product design settled
        # Fails when: a decision of the scope `product` written before the newest `stage` record `Intake` (a
        # refine starts the Idea phase again) stands in the list, or one written after it is left out.
        self.stage_ready()
        self.intake()
        self.decision("Which camera counts first?", "The creek camera", "product")
        self.intake()
        self.decision(AGENT_ASK, AGENT_PICK, "product")
        body = self.opened("Architecture design")
        self.assertEqual(settled_lines(body, "Product design"), [AGENT_LINE], body)

    def test_an_intake_of_the_build_after_the_idea_intake_keeps_what_product_design_settled(self):
        # Scenario: The opener of Architecture design lists what Product design settled
        # Fix round 1 after verify, finding F36: the start of the list is the newest Intake of the Idea phase.
        # Fails when: the list starts at the newest `stage` record `Intake` of any phase, so that an `Intake` of
        # the build written after the Idea `Intake` (a resume of a design level with no new Idea `Intake`) moves
        # the start past the answer and the decision of Product design, and the opener says that nothing new was
        # settled at Product design, or lists one of the two no more.
        self.stage_ready()
        self.product_settled()
        self.record("add", "event", "--kind", "started", "--step", "build")
        self.record("add", "stage", "--name", "Intake")
        self.record("add", "event", "--kind", "started", "--step", "idea")
        self.assertEqual([(r["body"].get("name"), r["phase"]) for r in self.records("stage")],
                         [("Intake", "idea"), ("Intake", "build")])
        body = self.opened("Architecture design")
        self.assertEqual(settled_lines(body, "Product design"), [OWNER_LINE, AGENT_LINE], body)

    def test_an_intake_of_verify_after_the_idea_intake_keeps_what_product_design_settled(self):
        # Scenario: The opener of Architecture design lists what Product design settled
        # Edge: the other later phase with a stage `Intake`; fix round 1 after verify, finding F36.
        # Fails when: an `Intake` of verify written after the Idea `Intake` moves the start of the list, so that
        # the opener of Architecture design, in an Idea phase started again with no new Idea `Intake`, no longer
        # lists the answer and the decision of Product design.
        self.stage_ready()
        self.product_settled()
        self.record("add", "event", "--kind", "started", "--step", "verify")
        self.record("add", "stage", "--name", "Intake")
        self.record("add", "event", "--kind", "started", "--step", "idea")
        self.assertEqual([(r["body"].get("name"), r["phase"]) for r in self.records("stage")],
                         [("Intake", "idea"), ("Intake", "verify")])
        body = self.opened("Architecture design")
        self.assertEqual(settled_lines(body, "Product design"), [OWNER_LINE, AGENT_LINE], body)

    def test_a_record_of_another_scope_is_left_out(self):
        # Scenario: The opener of Architecture design lists what Product design settled
        # Fails when: the opener of Architecture design lists a decision of the scope `architecture` (the level
        # that opens) or `flow`, and not only those of the scope `product`.
        self.stage_ready()
        self.intake()
        self.decision("Which part writes the sightings?", "The trap part", "architecture")
        self.decision(AGENT_ASK, AGENT_PICK, "product")
        self.decision("Which step reads the report?", "The build", "flow")
        body = self.opened("Architecture design")
        self.assertEqual(settled_lines(body, "Product design"), [AGENT_LINE], body)


class WhatALineOfTheListHoldsTest(SettledBase):
    def setUp(self):
        super().setUp()
        self.stage_ready()
        self.intake()
        old = self.decision("Which nights does the report count?", "The nights with a sighting", "product")
        self.decision(AGENT_ASK, AGENT_PICK, "product", replaces=old)
        self.question("Which colour marks a wet night?", "Blue", "product")
        self.card_answered("product")
        self.body = self.opened("Architecture design")

    def test_the_list_holds_the_later_decision_and_not_the_replaced_one_or_the_open_question(self):
        # Scenario: What a line of the list holds
        # Fails when: the list holds a line for the decision that a later decision replaced or for the question
        # that is still open, or holds no line, or more than one, for the later decision.
        lines = settled_lines(self.body, "Product design")
        self.assertIsNotNone(lines, self.body)
        self.assertEqual([ln for ln in lines if "report c" in ln or "wet night" in ln], [AGENT_LINE], self.body)
        self.assertNotIn("Which nights does the report count?", self.body)
        self.assertNotIn("Which colour marks a wet night?", self.body)

    def test_the_line_of_the_card_holds_both_picks_joined_with_a_semicolon(self):
        # Scenario: What a line of the list holds
        # Fails when: the line of the card that the owner answered with two picks does not hold both picks, in
        # the order of the boxes, with `; ` between them, or does not name the owner.
        self.assertEqual(settled_lines(self.body, "Product design"), [AGENT_LINE, CARD_LINE], self.body)


class LineOfTheListEdgesTest(SettledBase):
    def test_a_pick_of_160_characters_stands_whole(self):
        # Scenario: What a line of the list holds
        # Fails when: a pick of exactly 160 characters, the last length that is not cut, is cut or changed in
        # its line.
        self.assertEqual(len(PICK_160), 160)
        self.stage_ready()
        self.intake()
        self.decision(LONG_ASK, PICK_160, "product")
        body = self.opened("Architecture design")
        self.assertEqual(settled_lines(body, "Product design"), ["- %s: %s (the agent)" % (LONG_ASK, PICK_160)],
                         body)

    def test_a_pick_of_161_characters_is_cut_at_160(self):
        # Scenario: What a line of the list holds
        # Fails when: a pick of 161 characters, the first length past the limit, stands whole in its line, or its
        # line does not hold its first 160 characters and who decided.
        self.assertEqual(len(PICK_161), 161)
        self.stage_ready()
        self.intake()
        self.decision(LONG_ASK, PICK_161, "product")
        body = self.opened("Architecture design")
        lines = settled_lines(body, "Product design")
        self.assertEqual(len(lines or []), 1, body)
        self.assertTrue(lines[0].startswith("- %s: %s" % (LONG_ASK, PICK_161_CUT)), lines[0])
        self.assertNotIn(PICK_161, lines[0])
        self.assertTrue(lines[0].endswith("(the agent)"), lines[0])

    def test_a_line_holds_the_first_line_of_its_question_alone(self):
        # Scenario: What a line of the list holds
        # Fails when: the line of a decision whose question has two lines holds the second line, or not the
        # first line of the question.
        self.stage_ready()
        self.intake()
        self.decision(AGENT_ASK + "\nThe trap writes one sighting a night.", AGENT_PICK, "product")
        body = self.opened("Architecture design")
        self.assertEqual(settled_lines(body, "Product design"), [AGENT_LINE], body)
        self.assertNotIn("The trap writes one sighting a night.", body)


class LevelBeforeSettledNothingNewTest(SettledBase):
    def setUp(self):
        super().setUp()
        self.stage_ready()
        # A decision of the scope `architecture` before the newest Intake, and one of the scope `product` after
        # it: neither is new at Architecture design.
        self.decision("Which part writes the sightings?", "The trap part", "architecture")
        self.intake()
        self.decision(AGENT_ASK, AGENT_PICK, "product")
        self.body = self.opened("Program design")

    def test_one_sentence_says_that_nothing_new_was_settled_and_no_list_stands(self):
        # Scenario: A level before that settled nothing new
        # Fails when: the opener of Program design holds, after the diagram, no sentence `Nothing new was settled
        # at Architecture design.`, or holds a heading `### Settled at` or a line of a list.
        rest = after_the_diagram(self.body)
        self.assertRegex(rest, r"^\n+Nothing new was settled at Architecture design\.\n", self.body)
        self.assertNotIn("### Settled at", self.body)
        self.assertEqual([ln for ln in self.body.splitlines() if ln.startswith("- ")], [], self.body)

    def test_the_sentence_on_what_program_design_settles_follows(self):
        # Scenario: A level before that settled nothing new
        # Fails when: the opener of Program design holds no sentence on what Program design settles after the
        # sentence that nothing new was settled.
        sentence = "Nothing new was settled at Architecture design."
        self.assertIn(sentence, self.body)
        self.assertIn(SETTLED_PROGRAM, self.body)
        self.assertLess(self.body.index(sentence), self.body.index(SETTLED_PROGRAM), self.body)


class ListPastTwelveLinesTest(SettledBase):
    def setUp(self):
        super().setUp()
        self.stage_ready()
        self.intake()
        self.lines = self.many_decisions(14)
        self.done = self.stage("Slices and tests")
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        self.sent = self.one_message(self.done)

    def attachment(self):
        attachments = self.sent.get("attachments") or []
        self.assertEqual(len(attachments), 1, self.sent)
        return os.path.realpath(os.path.join(self.repo, attachments[0]))

    def test_the_body_holds_the_count_and_no_line_of_the_list(self):
        # Scenario: A list past twelve lines goes into an attached file
        # Fails when: the opener of Slices and tests with fourteen decisions does not say, after the diagram, that
        # 14 decisions were settled at Program design and that the list is attached, or holds the heading or a
        # line of the list.
        body = self.sent["body"]
        rest = after_the_diagram(body)
        self.assertRegex(rest, r"^\n+14 decisions were settled at Program design; the list is attached\.\n", body)
        self.assertNotIn("### Settled at", body)
        self.assertEqual([ln for ln in self.lines if ln in body], [], body)

    def test_the_message_carries_one_attachment_under_the_run_folder(self):
        # Scenario: A list past twelve lines goes into an attached file
        # Fails when: the message carries no attachment or more than one, or its attachment is not the file
        # `openers/slices-and-tests.md` of the run folder, or no such file exists.
        path = self.attachment()
        self.assertEqual(path, os.path.join(self.run_dir, "openers", "slices-and-tests.md"))
        self.assertTrue(os.path.isfile(path), path)

    def test_the_attached_file_holds_the_heading_and_the_fourteen_lines(self):
        # Scenario: A list past twelve lines goes into an attached file
        # Fails when: the attached file does not hold the heading `### Settled at Program design` and under it the
        # fourteen lines, in the order of the log.
        with open(self.attachment(), encoding="utf-8") as f:
            text = f.read()
        self.assertEqual(settled_lines(text, "Program design"), self.lines, text)

    def test_the_sentence_on_what_slices_and_tests_settles_follows_the_count(self):
        # Scenario: A list past twelve lines goes into an attached file
        # Fails when: the opener of Slices and tests holds no sentence on what Slices and tests settles after the
        # sentence of the count.
        body = self.sent["body"]
        count = "14 decisions were settled at Program design; the list is attached."
        self.assertIn(count, body)
        self.assertIn(SETTLED_SLICES, body)
        self.assertLess(body.index(count), body.index(SETTLED_SLICES), body)


class ListOfTwelveAndThirteenLinesTest(SettledBase):
    def test_twelve_lines_stand_in_the_body_with_no_attachment(self):
        # Scenario: A list past twelve lines goes into an attached file
        # Fails when: a list of twelve lines, the last count that stays in the body, is not in the body under its
        # heading, or the message carries an attachment.
        self.stage_ready()
        self.intake()
        lines = self.many_decisions(12)
        done = self.stage("Slices and tests")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        sent = self.one_message(done)
        self.assertEqual(settled_lines(sent["body"], "Program design"), lines, sent["body"])
        self.assertFalse(sent.get("attachments"), sent)

    def test_thirteen_lines_go_into_the_attached_file(self):
        # Scenario: A list past twelve lines goes into an attached file
        # Fails when: a list of thirteen lines, the first count past twelve, stands in the body, the body does not
        # say that 13 decisions were settled, or the message does not carry the one file of the list.
        self.stage_ready()
        self.intake()
        lines = self.many_decisions(13)
        done = self.stage("Slices and tests")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        sent = self.one_message(done)
        self.assertIn("13 decisions were settled at Program design; the list is attached.", sent["body"])
        self.assertIsNone(settled_lines(sent["body"], "Program design"), sent["body"])
        attachments = sent.get("attachments") or []
        self.assertEqual([os.path.realpath(os.path.join(self.repo, a)) for a in attachments],
                         [os.path.join(self.run_dir, "openers", "slices-and-tests.md")], sent)
        with open(os.path.join(self.run_dir, "openers", "slices-and-tests.md"), encoding="utf-8") as f:
            self.assertEqual(settled_lines(f.read(), "Program design"), lines)


class ListPastTwelveLinesWithNoMessageTest(SettledBase):
    """Finding F102 of verify: the file of a list past twelve lines is the attachment of a message that goes out,
    so a stage whose message does not go out (a run with no thread, a send that Plannotator refuses) leaves no
    file under `openers/` of the run folder."""

    def opener_files(self):
        """The files under `openers/` of the run folder, from the folder down; none when it does not exist."""
        folder = os.path.join(self.run_dir, "openers")
        return sorted(os.path.relpath(os.path.join(top, name), folder)
                      for top, _, names in os.walk(folder) for name in names)

    def test_a_run_with_no_thread_leaves_no_file_of_the_list(self):
        # Scenario: A list past twelve lines goes into an attached file (requirement "The opener of a design level
        # says what the level before settled": the file is the attachment of a message that goes out; here a run
        # with no thread, so no message)
        # Fails when: with Plannotator on and a session in the shell, `stage "Slices and tests"` with fourteen
        # decisions of the scope `program-design` in a run that has no `thread` event exits other than 1, calls
        # Plannotator, or leaves a file under `openers/` of the run folder.
        self.start()
        self.answer({"result": result([], message=STAGE_MESSAGE)})
        self.intake()
        self.many_decisions(14)
        done = self.stage("Slices and tests")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(self.message_calls(), [], "a message was sent from a run with no thread")
        self.assertEqual(self.opener_files(), [],
                         "a stage with no thread, which sends no message, left the file of the list")

    def test_a_send_that_plannotator_refuses_leaves_no_file_of_the_list(self):
        # Scenario: A list past twelve lines goes into an attached file (requirement "The opener of a design level
        # says what the level before settled": the file is the attachment of a message that goes out; here a send
        # that Plannotator refuses, so no message)
        # Fails when: with Plannotator on, a session in the shell and a thread, `stage "Slices and tests"` with
        # fourteen decisions of the scope `program-design`, whose send Plannotator refuses, exits other than 1, or
        # leaves a file under `openers/` of the run folder.
        self.stage_ready()
        self.answer(REFUSED)
        self.intake()
        self.many_decisions(14)
        done = self.stage("Slices and tests")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(REFUSED["message"], done.stderr)
        self.assertEqual(self.opener_files(), [],
                         "a stage whose send Plannotator refused left the file of the list")


class OpenerWithPlannotatorOffPrintsTheListTest(SettledBase):
    def setUp(self):
        super().setUp()
        self.stage_ready()
        self.product_settled()
        self.switch_off()
        self.done = self.stage("Architecture design", "--file", self.note_file(WORDS, name="words.md"))
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)

    def test_the_stage_names_then_the_list_then_the_words(self):
        # Scenario: An opener with Plannotator off prints the list and the words
        # Fails when: standard output does not hold the line of the stage names with Architecture design in square
        # brackets, then the heading `### Settled at Product design` with the two lines, then the text of
        # words.md, in that order.
        out = self.done.stdout
        names = [ln for ln in out.splitlines() if all(s in ln for s in IDEA_STAGES)]
        self.assertEqual(len(names), 1, out)
        self.assertEqual(re.findall(r"\[([^\]]*)\]", names[0]), ["Architecture design"], names[0])
        self.assertEqual(settled_lines(out, "Product design"), [OWNER_LINE, AGENT_LINE], out)
        words = WORDS.strip()
        self.assertIn(words, out)
        places = [out.index(names[0]), out.index("### Settled at Product design"), out.index(AGENT_LINE),
                  out.index(words)]
        self.assertEqual(places, sorted(places), out)

    def test_the_sentence_on_what_architecture_design_settles_stands_before_the_words(self):
        # Scenario: An opener with Plannotator off prints the list and the words
        # Fails when: standard output holds no sentence on what Architecture design settles between the list and
        # the text of words.md.
        out = self.done.stdout
        self.assertIn(SETTLED_ARCH, out)
        self.assertIn(AGENT_LINE, out)
        places = [out.index(AGENT_LINE), out.index(SETTLED_ARCH), out.index(WORDS.strip())]
        self.assertEqual(places, sorted(places), out)


class OpenersWithNoListTest(SettledBase):
    def test_the_opener_of_product_design_holds_the_diagram_alone(self):
        # Scenario: The opener of Architecture design lists what Product design settled
        # Guard: the opener of Product design, the design level before the first one that lists, stays the
        # diagram alone (the interface sheet: as before the change), with records of the scope `product` in the
        # log.
        # Fails when: the opener of Product design holds anything after its diagram: a list, a sentence that
        # nothing new was settled, or a sentence on what a level settles.
        self.stage_ready()
        self.product_settled()
        rest = after_the_diagram(self.opened("Product design"))
        self.assertEqual(rest.strip(), "")

    def test_the_opener_of_the_build_holds_the_diagram_alone(self):
        # Scenario: The opener of Architecture design lists what Product design settled
        # Guard: the opener of the build stays the diagram alone (the interface sheet: as before the change), with
        # records of the three scopes of the design levels in the log.
        # Fails when: the opener of Intake of the build holds anything after its diagram.
        self.stage_ready()
        self.product_settled()
        self.decision("Which part writes the sightings?", "The trap part", "architecture")
        self.decision("Which name does the trap part take?", "trap", "program-design")
        self.record("add", "event", "--kind", "ended", "--step", "idea")
        self.record("add", "event", "--kind", "started", "--step", "build")
        rest = after_the_diagram(self.opened("Intake"))
        self.assertEqual(rest.strip(), "")


class DoneWhenSettledTest(SettledBase):
    LEVELS = (("Architecture design", "Product design", SETTLED_ARCH, AGENT_LINE),
              ("Program design", "Architecture design", SETTLED_PROGRAM,
               "- Which part writes the sightings?: The trap part (the agent)"),
              ("Slices and tests", "Program design", SETTLED_SLICES,
               "- Which name does the trap part take?: trap (the agent)"))

    def settled_at_each_level(self):
        self.stage_ready()
        self.intake()
        self.decision(AGENT_ASK, AGENT_PICK, "product")
        self.decision("Which part writes the sightings?", "The trap part", "architecture")
        self.decision("Which name does the trap part take?", "trap", "program-design")

    def assert_level(self, text, before, sentence, line):
        self.assertEqual(settled_lines(text, before), [line], text)
        self.assertIn(sentence, text)
        self.assertLess(text.index(line), text.index(sentence), text)

    def test_done_when_each_design_level_after_product_design_lists_the_level_before_with_plannotator_on(self):
        # Scenario: Done when (the opener of each design level after Product design holds the list of what the
        # level before settled since Intake and the sentence on what the level settles, with Plannotator on)
        # Fails when: the opener of Architecture design, Program design or Slices and tests does not list the one
        # decision of the scope of the level before, lists one of another scope, or lacks the fixed sentence of
        # its level after the list.
        self.settled_at_each_level()
        for name, before, sentence, line in self.LEVELS:
            done = self.stage(name)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            with self.subTest(level=name):
                self.assert_level(self.sent_json(self.message_calls()[-1])["body"], before, sentence, line)

    def test_done_when_each_design_level_after_product_design_lists_the_level_before_with_plannotator_off(self):
        # Scenario: Done when (the opener of each design level after Product design holds the list of what the
        # level before settled since Intake and the sentence on what the level settles, with Plannotator off)
        # Fails when: with `global.plannotator: off`, standard output of `stage` at Architecture design, Program
        # design or Slices and tests does not list the one decision of the scope of the level before, or lacks
        # the fixed sentence of its level after the list.
        self.settled_at_each_level()
        self.switch_off()
        for name, before, sentence, line in self.LEVELS:
            done = self.stage(name)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            with self.subTest(level=name):
                self.assert_level(done.stdout, before, sentence, line)

    def test_done_when_a_level_that_settled_nothing_new_says_so_with_plannotator_off(self):
        # Scenario: Done when (the sentence that nothing new was settled, and the sentence on what the level
        # settles, with Plannotator off)
        # Fails when: with `global.plannotator: off` and no record of the scope `architecture` since Intake,
        # standard output of `stage "Program design"` does not say that nothing new was settled at Architecture
        # design, holds a list, or lacks the sentence on what Program design settles after it.
        self.stage_ready()
        self.intake()
        self.decision(AGENT_ASK, AGENT_PICK, "product")
        self.switch_off()
        done = self.stage("Program design")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        sentence = "Nothing new was settled at Architecture design."
        self.assertIn(sentence, done.stdout)
        self.assertIsNone(settled_lines(done.stdout, "Architecture design"), done.stdout)
        self.assertIn(SETTLED_PROGRAM, done.stdout)
        self.assertLess(done.stdout.index(sentence), done.stdout.index(SETTLED_PROGRAM), done.stdout)


# writing-for-owner S6 tests (appended): the checklist of a run cut into parts. The seam is The send command of
# the seam map: the command line of `context-send say` on a temporary run folder, with the stand-in program for
# Plannotator, whose list `steps` of the JSON on standard input is the checklist. Expected values come from the
# delta spec context-send of the change (The checklist of a cut run names its parts; The parts of a cut run
# fold before the slices; The command builds the checklist of the thread), from the block The send command of
# its interface sheet (what a caller must know, of the checklist), and, for the folds of the slices that still
# follow, from the requirement A checklist past twelve steps folds around the open slices of the main spec.
#
# Assumptions:
# - The log of a cut run is written in the order of The rename at the write stage of
#   skills/grilling/RUN.md: the `started` event of `idea`, then the move of the run folder to the change name,
#   the `rename` event and the `part` event, then the other events of the part. So the name of the change of
#   an ended part stands alike in its `rename` event, in the `run` of its `part` event and in the `after` of
#   the next `part` event; the tests do not pin which one the command reads, only that the newer name of the
#   run folder does not replace it.
# - The part in work is one more than the count of the parts that ended (decisions.md, How does the command
#   build the checklist of a run that is cut into parts?), and the parts to come run from the next number to
#   the `of` of the newest `part` event.
# - The log of a class is written once with `context-record add` and copied into the run folder of each test
#   of the class, to keep the file quick; the copy goes into a run folder of the name of the part in work.
# - With nine slices and five parts, the folds of the slices that follow the fold of the parts are those of
#   the main spec, in its order, with the steps of the parts counted toward twelve: `Verify and ship`, then
#   the open slices furthest ahead into one step.
START_IDEA = ("add", "event", "--kind", "started", "--step", "idea")
THREAD_EVENT = ("add", "event", "--kind", "thread", "--thread", THREAD, "--name", "Wombat count")


def phase_event(kind, step):
    return ("add", "event", "--kind", kind, "--step", step)


def part_written(number, of, change, after=None):
    """The rename at the write stage of a part: the move of the run folder, its `rename` and `part` events."""
    return [("rename", change),
            ("add", "event", "--kind", "part", "--number", str(number), "--of", str(of))
            + (("--after", after) if after else ())]


def part_ends(build=()):
    """The rest of a part after its write stage, through the `ended` event of `ship`."""
    return ([phase_event("ended", "idea"), phase_event("started", "build"), *build, phase_event("ended", "build")]
            + [phase_event(kind, step) for step in ("verify", "ship") for kind in ("started", "ended")])


def part_steps_named(steps):
    """The steps of a single part: `Part <n>` with or without the name of its change."""
    return [s for s in steps if re.match(r"Part \d", s[0] or "")]


class CutRunBase(ChecklistBase):
    """A run cut into parts, whose log `WRITES` gives in order: `("rename", <change>)` moves the run folder and
    writes its `rename` event, every other entry holds the words of `context-record` before `--run`."""
    WRITES = ()

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        base = os.path.realpath(tmp.name)
        env = {k: v for k, v in os.environ.items() if k not in UNSET}
        env.update(HOME=os.path.join(base, "home"), CLAUDE_CODE_SESSION_ID=SESSION)
        runs = os.path.join(base, "home", ".i2c", "runs", "-cut-run")
        run = os.path.join(runs, "my-run")
        os.makedirs(run)
        for write in cls.WRITES:
            if write[0] == "rename":
                os.rename(run, os.path.join(runs, write[1]))
                run = os.path.join(runs, write[1])
                write = ("add", "event", "--kind", "rename", "--name", write[1])
            done = subprocess.run([sys.executable, RECORD, *write, "--run", run], capture_output=True,
                                  text=True, env=env, cwd=base)
            if done.returncode != 0:
                raise AssertionError("%s: %s" % (write, done.stderr))
        with open(os.path.join(run, "log.jsonl"), "rb") as f:
            cls.cut_log = f.read()
        cls.run_name = os.path.basename(run)

    def setUp(self):
        super().setUp()
        os.rmdir(self.run_dir)
        self.run_dir = os.path.join(os.path.dirname(self.run_dir), self.run_name)
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")
        with open(self.log, "wb") as f:
            f.write(self.cut_log)
        self.take_message()


class LaterPartOfACutRunTest(CutRunBase):
    WRITES = ([START_IDEA, THREAD_EVENT] + part_written(1, 3, "first-change") + part_ends() + [START_IDEA])

    def test_the_idea_of_part_two_of_three_holds_six_steps(self):
        # Scenario: A later part of a cut run
        # Fails when: in the Idea phase of part 2 of 3, after part 1 `first-change` ended, the send does not
        # hold exactly `Part 1: first-change` done, `Idea` doing, `Build`, `Verify` and `Ship` to do and
        # `Part 3` to do, in that order (the phases of part 1 still count, or a part step is missing).
        self.assert_steps(self.say(), [("Part 1: first-change", "done"), ("Idea", "doing"), ("Build", "todo"),
                                       ("Verify", "todo"), ("Ship", "todo"), ("Part 3", "todo")])


class StagesOfAnEndedPartTest(CutRunBase):
    WRITES = ([START_IDEA, THREAD_EVENT] + part_written(1, 3, "first-change")
              + part_ends(build=[("add", "stage", "--name", "Intake"),
                                 ("add", "stage", "--name", "Tests first", "--slice", "S2")])
              + [START_IDEA])

    def test_the_stage_records_of_the_build_of_part_one_add_no_slice_to_part_two(self):
        # Scenario: A later part of a cut run
        # Fails when: the `stage` records of the build of part 1, before the newest `ended` event of `ship`,
        # still count in the Idea phase of part 2, so that the send holds a step `Build: S<n>` of the change
        # folder in place of the step `Build` of the part in work.
        self.change_folder([(0, 2)] * 4, name="first-change")
        self.assert_steps(self.say(), [("Part 1: first-change", "done"), ("Idea", "doing"), ("Build", "todo"),
                                       ("Verify", "todo"), ("Ship", "todo"), ("Part 3", "todo")])


class BuildOfALaterPartTest(CutRunBase):
    WRITES = ([START_IDEA, THREAD_EVENT] + part_written(1, 3, "first-change") + part_ends() + [START_IDEA]
              + part_written(2, 3, "second-change", after="first-change")
              + [phase_event("ended", "idea"), phase_event("started", "build"), ("add", "stage", "--name", "Intake")])

    def test_the_build_of_part_two_holds_its_slices_between_the_two_other_parts(self):
        # Scenario: A later part of a cut run
        # Fails when: in the build of part 2 of 3, whose run folder is now `second-change`, the send does not
        # hold `Part 1: first-change` done, the steps of the build of `second-change` (`Idea` done, one step
        # per slice to do, `Verify`, `Ship`) and `Part 3` to do, or names part 1 by the newer folder name.
        self.change_folder([(0, 2)] * 3, name="second-change")
        self.assert_steps(self.say(), [("Part 1: first-change", "done"), ("Idea", "done"), ("Build: S1", "todo"),
                                       ("Build: S2", "todo"), ("Build: S3", "todo"), ("Verify", "todo"),
                                       ("Ship", "todo"), ("Part 3", "todo")])


class RunWithNoPartEventTest(ChecklistBase):
    def test_a_run_with_no_part_event_holds_the_four_steps_of_before(self):
        # Scenario: A run with no part event keeps its list
        # Fails when: a run whose log holds no `part` event and one `started` event of `idea` gets a step of
        # a part, or a list other than `Idea` doing and `Build`, `Verify` and `Ship` to do.
        self.say_ready()
        done = self.say()
        self.assert_steps(done, FOUR_PHASES_IDEA_DOING)
        self.assertEqual(part_steps_named(self.steps_of(done)), [])

    def test_an_ended_ship_with_no_part_event_starts_no_part(self):
        # Scenario: A run with no part event keeps its list
        # Fails when: a run with no `part` event whose `ship` ended and whose `idea` started again is read as
        # a cut run: it gets a step of a part, or `Build`, `Verify` and `Ship` lose the state `done` that
        # their `ended` events gave them before the change.
        self.start()
        self.link()
        self.take_message()
        for step in ("idea", "build", "verify", "ship"):
            if step != "idea":
                self.event("started", step)
            self.event("ended", step)
        self.start()
        done = self.say()
        self.assert_steps(done, [("Idea", "doing"), ("Build", "done"), ("Verify", "done"), ("Ship", "done")])


class PartsFoldTest(CutRunBase):
    WRITES = ([START_IDEA, THREAD_EVENT] + part_written(1, 5, "first-change") + part_ends() + [START_IDEA]
              + part_written(2, 5, "second-change", after="first-change") + part_ends() + [START_IDEA]
              + part_written(3, 5, "third-change", after="second-change")
              + [phase_event("ended", "idea"), phase_event("started", "build"), ("add", "stage", "--name", "Intake")])

    def build_of(self, count):
        self.change_folder([(0, 2)] * count, name="third-change")
        done = self.say()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return self.steps_of(done)

    def test_part_three_of_five_with_nine_open_slices_folds_the_parts_before_and_after(self):
        # Scenario: A cut run past twelve steps folds its parts
        # Fails when: in the build of part 3 of 5 with nine slices none done, the send does not hold the step
        # `Parts 1 to 2` done and the step `Parts 4 to 5` to do, or still holds a step of a single other part.
        steps = self.build_of(9)
        self.assertIn(("Parts 1 to 2", "done"), steps)
        self.assertIn(("Parts 4 to 5", "todo"), steps)
        self.assertEqual(part_steps_named(steps), [])

    def test_the_folds_of_the_slices_follow_the_fold_of_the_parts_while_the_list_passes_twelve(self):
        # Scenario: A cut run past twelve steps folds its parts
        # Fails when: after the fold of the parts the list of fourteen steps is not brought to twelve by the
        # folds of the slices in their order (`Verify and ship`, then the open slices furthest ahead), or the
        # parts are folded after the slices, or the steps of the parts are left out of the count of twelve.
        steps = self.build_of(9)
        self.assertEqual(steps, [("Parts 1 to 2", "done"), ("Idea", "done")] + slice_steps(1, 7)
                         + [("Build: S8 to S9", "todo"), ("Verify and ship", "todo"), ("Parts 4 to 5", "todo")])

    def test_a_cut_run_of_twelve_steps_folds_nothing(self):
        # Scenario: A cut run past twelve steps folds its parts
        # Fails when: the build of part 3 of 5 with five slices, whose list holds twelve steps and so does not
        # pass twelve, folds its parts or any other step.
        steps = self.build_of(5)
        self.assertEqual(steps, [("Part 1: first-change", "done"), ("Part 2: second-change", "done"),
                                 ("Idea", "done")] + slice_steps(1, 5)
                         + [("Verify", "todo"), ("Ship", "todo"), ("Part 4", "todo"), ("Part 5", "todo")])

    def test_a_cut_run_of_thirteen_steps_folds_its_parts_before_verify_and_ship(self):
        # Scenario: A cut run past twelve steps folds its parts
        # Fails when: the build of part 3 of 5 with six slices, whose list would hold thirteen steps, does not
        # fold the parts that ended into `Parts 1 to 2` done, keeps a step of part 1 or part 2, or folds
        # `Verify` and `Ship` or a slice in place of the parts.
        steps = self.build_of(6)
        self.assertLessEqual(len(steps), 12, steps)
        self.assertIn(("Parts 1 to 2", "done"), steps)
        self.assertEqual([s for s in part_steps_named(steps) if re.match(r"Part [12]\b", s[0])], [], steps)
        for step in slice_steps(1, 6) + [("Idea", "done"), ("Verify", "todo"), ("Ship", "todo")]:
            self.assertIn(step, steps)


# writing-for-owner S7 tests (appended): the cards that the command withdraws. The seam is The send command of
# the seam map: the command line of `context-send`, run on a temporary run folder, with the stand-in program for
# Plannotator. Expected values come from the delta spec context-send of the change (The command withdraws the card
# of a question that was settled outside the Inbox; A refused withdrawal never stops a message; A question that
# replaces an open question names its card) and from the block The send command of its interface sheet, the part
# of the withdrawn cards. The form of a refusal (`<code>: <message>` on standard error, exit 1) comes from
# evidence/01-plannotator-supersedes/help.md; the words of each refusal are made up.
#
# Assumptions:
# - The card of a question is the `ref` of its `status` `sent`, `<message id>/<key>`; the tests write that status
#   with `context-record add status`, as the send command writes it (by `tool`, source `tool:context-send`), and
#   use the card ids of the spec, `msg_1/q-1` and `msg_1/q-2`, as made-up ids.
# - An answer that the session recorded from the chat is one of `context-record answer` in a shell that names a
#   session (source `chat:<session>`). An answer that `context-inbox read` wrote from the card is written with
#   `context-record answer --source inbox:<message id>/<key>#<seq>`, the source that the reader writes
#   (skills/context/context-inbox.py), so that the test needs no Inbox data folder.
# - A dropped question is one with a `status` `dropped` written by `context-record add status`.
# - The `status` `withdrawn` of a question is a `status` record whose `state` is `withdrawn` and whose `about`
#   names the question; "one new status" is counted over the whole log, which held none before the send.
# - A message that withdraws nothing holds no key `supersedes`, as a `say` with no option holds none today
#   (test_say_with_neither_option_sends_neither_list).
# - The one line on standard error after a refused withdrawal holds a word that starts with `withdr` and one that
#   starts with `refus`, as the line of a refused checklist holds `checklist` and `refus`.
# - The stand-in refuses the first call and takes the second with the `run` list of its answer, which it already
#   runs before it answers: the list writes the answer of the second call into its answer file, while the first
#   call answers with the refusal that it read before. The stand-in itself is not changed.
# - The log of each class is written once, in a run folder of the class, and copied into the run folder of each
#   test, to keep the file quick.
CARD_ONE = "msg_1/q-1"
CARD_TWO = "msg_1/q-2"
CARD_THREE = "msg_1/q-3"
CALLER_CARD = "msg_2/q-9"
ASK_THREE = "Which night does the count start?"
ASK_FOUR = "Which ranger reads the weekly sum?"
INVALID_SUPERSEDES = {"exit": 1, "code": "invalid_supersedes",
                      "message": "msg_1/q-1 names no open question of this thread; its open questions: msg_3/q-4"}
# The program that the `run` list of the stand-in runs: it writes its second word into the file of its first.
WRITE_ANSWER = "import sys\nwith open(sys.argv[1], 'w', encoding='utf-8') as f:\n    f.write(sys.argv[2])\n"


class WithdrawBase(SayBase):
    """A run whose log the classmethod `build` writes once for the class, with the helpers below; each test gets
    a copy of that log in its own run folder, and the stand-in set to take one free message."""

    @classmethod
    def build(cls):
        pass

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        base = os.path.realpath(tmp.name)
        cls.seed_env = {k: v for k, v in os.environ.items() if k not in UNSET}
        cls.seed_env.update(HOME=os.path.join(base, "home"), CLAUDE_CODE_SESSION_ID=SESSION)
        cls.seed_run = os.path.join(base, "home", ".i2c", "runs", "-withdraw", "my-run")
        os.makedirs(cls.seed_run)
        cls.seed_cwd = base
        cls.ids = {}
        cls.seed(*START_IDEA)
        cls.seed(*THREAD_EVENT)
        cls.build()
        with open(os.path.join(cls.seed_run, "log.jsonl"), "rb") as f:
            cls.seed_log = f.read()

    @classmethod
    def seed(cls, *args):
        done = subprocess.run([sys.executable, RECORD, *args, "--run", cls.seed_run], capture_output=True,
                              text=True, env=cls.seed_env, cwd=cls.seed_cwd)
        if done.returncode != 0:
            raise AssertionError("%s: %s" % (args, done.stderr))
        return done.stdout.strip()

    @classmethod
    def seed_question(cls, name, ask):
        cls.ids[name] = cls.seed("add", "question", "--ask", ask, "--background", ITEM["background"],
                                 "--choice", "A file", "--choice", "A table", "--recommended", "A file", *FOUR_NO)
        return cls.ids[name]

    @classmethod
    def seed_sent(cls, name, card, source="tool:context-send"):
        cls.seed("add", "status", "--state", "sent", "--ref", card, "--about", cls.ids[name], "--by", "tool",
                 "--source", source)

    @classmethod
    def seed_chat_answer(cls, name):
        cls.seed("answer", cls.ids[name], "--by", "owner", "--choice", "A file", "--quote", "A file, one writer")

    @classmethod
    def seed_inbox_answer(cls, name, card):
        cls.seed("answer", cls.ids[name], "--by", "owner", "--choice", "A file", "--quote", "A file, one writer",
                 "--source", "inbox:%s#4" % card)

    @classmethod
    def seed_dropped(cls, name):
        cls.seed("add", "status", "--state", "dropped", "--about", cls.ids[name])

    def setUp(self):
        super().setUp()
        with open(self.log, "wb") as f:
            f.write(self.seed_log)
        self.take_message()

    def switch_on(self):
        with open(os.path.join(self.repo, "i2c.yaml"), "w", encoding="utf-8") as f:
            f.write("global:\n  plannotator: on\n")

    def withdrawn(self, name=None):
        """The `status` records `withdrawn` of the log, of the question `name` when given."""
        return [r for r in self.records("status") if r["body"].get("state") == "withdrawn"
                and (name is None or r.get("about") == [self.ids[name]])]

    def sent_messages(self):
        return [self.sent_json(c) for c in self.message_calls()]

    def said(self, *extra, env=None):
        """`say` that Plannotator takes: the JSON of the one message that it sent."""
        before = len(self.message_calls())
        done = self.say(*extra, env=env)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        sent = self.sent_messages()
        self.assertEqual(len(sent), before + 1, done.stdout + done.stderr)
        return sent[-1]


class AnsweredInTheChatTest(WithdrawBase):
    """A question of the run sent as the card `msg_1/q-1`, and an answer that the session recorded from the chat."""

    @classmethod
    def build(cls):
        cls.seed_question("one", ASK)
        cls.seed_sent("one", CARD_ONE)
        cls.seed_chat_answer("one")

    def test_the_message_names_the_card_in_supersedes(self):
        # Scenario: A question answered in the chat
        # Fails when: the message of `say --file note.md`, after the answer from the chat of a question sent as
        # the card `msg_1/q-1`, does not hold `msg_1/q-1` in its list `supersedes`, so that the card stays open
        # in the Inbox.
        self.assertEqual(self.said().get("supersedes"), [CARD_ONE])

    def test_the_log_holds_one_new_withdrawn_status_for_the_question(self):
        # Scenario: A question answered in the chat
        # Fails when: after the send that Plannotator took, the log holds no `status` `withdrawn` for the
        # question, or more than one.
        self.said()
        self.assertEqual(len(self.withdrawn("one")), 1, self.records("status"))

    def test_the_withdrawn_status_holds_the_card_in_ref(self):
        # Scenario: A question answered in the chat
        # Fails when: the `status` `withdrawn` of the question does not hold the card `msg_1/q-1` in `ref` (the
        # interface sheet: with the card in `ref`).
        self.said()
        self.assertEqual([s["body"].get("ref") for s in self.withdrawn("one")], [CARD_ONE])

    def test_a_round_of_ask_names_the_card(self):
        # Scenario: A question answered in the chat
        # Edge: Every message of each of the three words.
        # Fails when: a round of `ask` sent after the answer from the chat does not name `msg_1/q-1` in its list
        # `supersedes`, or writes no `status` `withdrawn` for the question.
        self.answer({"result": result([ASK_TWO])})
        done = self.ask([ITEM_TWO])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        sent = self.sent_messages()
        self.assertEqual(len(sent), 1, self.calls())
        self.assertEqual(sent[0].get("supersedes"), [CARD_ONE])
        self.assertEqual(len(self.withdrawn("one")), 1, self.records("status"))

    def test_an_opener_names_the_card(self):
        # Scenario: A question answered in the chat
        # Edge: Every message of each of the three words.
        # Fails when: the opener that `stage "Product design"` sends after the answer from the chat does not
        # name `msg_1/q-1` in its list `supersedes`.
        done = self.send("stage", "Product design", "--run", self.run_dir)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        sent = self.sent_messages()
        self.assertEqual(len(sent), 1, self.calls())
        self.assertEqual(sent[0].get("supersedes"), [CARD_ONE])

    def test_a_failed_send_withdraws_nothing_and_the_next_send_names_the_card(self):
        # Scenario: A question answered in the chat
        # Edge: Only a send that Plannotator took writes the status.
        # Fails when: a send that Plannotator refused with another code than `invalid_supersedes` writes a
        # `status` `withdrawn`, so that the next message that Plannotator takes no longer names `msg_1/q-1`.
        self.answer(SESSION_MISMATCH)
        failed = self.say()
        self.assertEqual(failed.returncode, 1, failed.stdout + failed.stderr)
        self.assertEqual(self.withdrawn(), [], self.records("status"))
        self.take_message()
        self.assertEqual(self.said().get("supersedes"), [CARD_ONE])

    def test_an_update_of_the_checklist_withdraws_nothing(self):
        # Scenario: A question answered in the chat
        # Edge: An update of the checklist is no message.
        # Fails when: `stage Facts`, which updates the checklist of the thread with no message, names the card
        # in its call or writes a `status` `withdrawn`, so that the next message no longer names `msg_1/q-1`.
        done = self.send("stage", "Facts", "--run", self.run_dir)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.actions(), ["steps"], self.calls())
        self.assertNotIn("supersedes", self.sent_json(self.calls()[0]))
        self.assertEqual(self.withdrawn(), [], self.records("status"))
        self.assertEqual(self.said().get("supersedes"), [CARD_ONE])


class SettledAndOpenQuestionsTest(WithdrawBase):
    """Beside the question answered in the chat (`msg_1/q-1`): an open question sent as `msg_1/q-2`, a question sent
    as `msg_1/q-3` whose answer came from the Inbox, and a question answered in the chat that was never sent."""

    @classmethod
    def build(cls):
        cls.seed_question("one", ASK)
        cls.seed_sent("one", CARD_ONE)
        cls.seed_chat_answer("one")
        cls.seed_question("open", ASK_TWO)
        cls.seed_sent("open", CARD_TWO)
        cls.seed_question("inbox", ASK_THREE)
        cls.seed_sent("inbox", CARD_THREE)
        cls.seed_inbox_answer("inbox", CARD_THREE)
        cls.seed_question("unsent", ASK_FOUR)
        cls.seed_chat_answer("unsent")

    def test_an_open_question_keeps_its_card(self):
        # Scenario: A question answered in the chat
        # Edge: A question with a card and no answer is still open.
        # Fails when: the message names the card `msg_1/q-2` of a question that is still open in `supersedes`,
        # or writes a `status` `withdrawn` for it, so that the owner can no longer answer it; or it does not
        # name `msg_1/q-1`.
        sent = self.said()
        self.assertIn(CARD_ONE, sent.get("supersedes") or [], sent)
        self.assertNotIn(CARD_TWO, sent.get("supersedes") or [], sent)
        self.assertEqual(self.withdrawn("open"), [], self.records("status"))

    def test_an_answer_from_the_inbox_beside_a_chat_answer_is_left_out(self):
        # Scenario: An answer that came from the Inbox withdraws nothing
        # Fails when: the message names `msg_1/q-3`, the card of a question whose answer `context-inbox read`
        # wrote from that card, in `supersedes`, or writes a `status` `withdrawn` for it; or it does not name
        # `msg_1/q-1`.
        sent = self.said()
        self.assertIn(CARD_ONE, sent.get("supersedes") or [], sent)
        self.assertNotIn(CARD_THREE, sent.get("supersedes") or [], sent)
        self.assertEqual(self.withdrawn("inbox"), [], self.records("status"))

    def test_the_list_holds_the_one_card_of_the_chat_answer(self):
        # Scenario: A question answered in the chat
        # Fails when: the list `supersedes` holds other than `msg_1/q-1` alone, a question with no `status`
        # `sent` gets an entry or a `status` `withdrawn`, or the log holds other than one `status` `withdrawn`.
        sent = self.said()
        self.assertEqual(sent.get("supersedes"), [CARD_ONE])
        self.assertEqual([s["about"] for s in self.withdrawn()], [[self.ids["one"]]])


class DroppedQuestionTest(WithdrawBase):
    """A question of the run sent as the card `msg_1/q-2` and then dropped."""

    @classmethod
    def build(cls):
        cls.seed_question("dropped", ASK_TWO)
        cls.seed_sent("dropped", CARD_TWO)
        cls.seed_dropped("dropped")

    def opener(self):
        self.answer({"result": result([], message=STAGE_MESSAGE)})
        done = self.send("stage", "Product design", "--run", self.run_dir)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        sent = self.sent_messages()
        self.assertEqual(len(sent), 1, self.calls())
        return sent[0]

    def test_the_opener_names_the_card_in_supersedes(self):
        # Scenario: A dropped question
        # Fails when: the opener of the stage, sent after the question sent as `msg_1/q-2` was dropped, does not
        # hold `msg_1/q-2` in its list `supersedes`.
        self.assertEqual(self.opener().get("supersedes"), [CARD_TWO])

    def test_the_log_holds_one_new_withdrawn_status_for_the_question(self):
        # Scenario: A dropped question
        # Fails when: after the opener that Plannotator took, the log holds no `status` `withdrawn` for the
        # dropped question, or more than one.
        self.opener()
        self.assertEqual(len(self.withdrawn("dropped")), 1, self.records("status"))


class CallerIdsGoWithTheListTest(WithdrawBase):
    @classmethod
    def build(cls):
        cls.seed_question("one", ASK)
        cls.seed_sent("one", CARD_ONE)
        cls.seed_chat_answer("one")

    def test_the_message_holds_the_card_and_the_id_of_the_caller(self):
        # Scenario: The ids of the caller go with the list
        # Fails when: `say --supersedes msg_2/q-9` after the answer from the chat of the card `msg_1/q-1` sends
        # a list `supersedes` that lacks either id, holds one twice, or holds another, so that the ids of the
        # caller replace the list of the command or the other way round.
        sent = self.said("--supersedes", CALLER_CARD)
        self.assertEqual(sorted(sent.get("supersedes") or []), [CARD_ONE, CALLER_CARD], sent)


class PrintedMessageWithdrawsNothingTest(WithdrawBase):
    @classmethod
    def build(cls):
        cls.seed_question("one", ASK)
        cls.seed_sent("one", CARD_ONE)
        cls.seed_chat_answer("one")

    def test_a_printed_message_withdraws_nothing_and_the_next_message_names_the_card(self):
        # Scenario: A printed message withdraws nothing
        # Fails when: `say --file note.md --print` calls Plannotator or writes a `status` `withdrawn`, or the
        # next message that is sent does not name the card `msg_1/q-1` in its list `supersedes`.
        printed = self.say("--print")
        self.assertEqual(printed.returncode, 0, printed.stdout + printed.stderr)
        self.assert_not_called()
        self.assertEqual(self.withdrawn(), [], self.records("status"))
        self.assertEqual(self.said().get("supersedes"), [CARD_ONE])

    def test_a_message_printed_with_the_switch_off_withdraws_nothing(self):
        # Scenario: A printed message withdraws nothing
        # Edge: The switch off prints too.
        # Fails when: `say` with `global.plannotator: off` writes a `status` `withdrawn`, so that the next
        # message sent with the switch on no longer names `msg_1/q-1`.
        self.switch_off()
        printed = self.say()
        self.assertEqual(printed.returncode, 0, printed.stdout + printed.stderr)
        self.assertEqual(self.withdrawn(), [], self.records("status"))
        self.switch_on()
        self.assertEqual(self.said().get("supersedes"), [CARD_ONE])

    def test_a_message_printed_in_a_shell_with_no_session_withdraws_nothing(self):
        # Scenario: A printed message withdraws nothing
        # Edge: A shell that names no session prints too.
        # Fails when: `say` in a shell with no CLAUDE_CODE_SESSION_ID writes a `status` `withdrawn`, so that the
        # next message sent from a session no longer names `msg_1/q-1`.
        printed = self.say(env=self.no_session_env())
        self.assertEqual(printed.returncode, 0, printed.stdout + printed.stderr)
        self.assertEqual(self.withdrawn(), [], self.records("status"))
        self.assertEqual(self.said().get("supersedes"), [CARD_ONE])


class CardWithdrawnOnlyOnceTest(WithdrawBase):
    @classmethod
    def build(cls):
        cls.seed_question("one", ASK)
        cls.seed_sent("one", CARD_ONE)
        cls.seed_chat_answer("one")

    def test_a_second_message_holds_no_list(self):
        # Scenario: A card is withdrawn only once
        # Fails when: the second message of `say`, after a first message that named `msg_1/q-1` in
        # `supersedes`, holds the key `supersedes` again, so that the command names a withdrawn card twice.
        first = self.said()
        self.assertEqual(first.get("supersedes"), [CARD_ONE])
        second = self.said()
        self.assertNotIn("supersedes", second)

    def test_the_log_holds_no_second_withdrawn_status(self):
        # Scenario: A card is withdrawn only once
        # Fails when: after two messages the log holds other than one `status` `withdrawn` for the question.
        self.said()
        self.said()
        self.assertEqual(len(self.withdrawn("one")), 1, self.records("status"))


class AnswerFromTheInboxTest(WithdrawBase):
    """A question sent as the card `msg_1/q-1` by the send command, and an answer that `context-inbox read` wrote
    from that card."""

    @classmethod
    def build(cls):
        cls.seed_question("inbox", ASK)
        cls.seed_sent("inbox", CARD_ONE)
        cls.seed_inbox_answer("inbox", CARD_ONE)

    def test_the_message_holds_no_list_and_the_log_no_withdrawn_status(self):
        # Scenario: An answer that came from the Inbox withdraws nothing
        # Guard: the command names no card in `supersedes` today; the test holds it while the list of the command
        # is added, against a list that takes every answered question with a card.
        # Fails when: the message sent after an answer that came from the Inbox holds the key `supersedes`, or the
        # log holds a `status` `withdrawn`.
        sent = self.said()
        self.assertNotIn("supersedes", sent)
        self.assertEqual(self.withdrawn(), [], self.records("status"))


class RefusedWithdrawalTest(WithdrawBase):
    """Scenario Plannotator refuses the list of withdrawn cards: the stand-in refuses the first message with
    `invalid_supersedes` and takes the second."""

    @classmethod
    def build(cls):
        cls.seed_question("one", ASK)
        cls.seed_sent("one", CARD_ONE)
        cls.seed_chat_answer("one")

    def setUp(self):
        super().setUp()
        taken = json.dumps({"result": result([], message=SAY_MESSAGE)})
        self.answer(dict(INVALID_SUPERSEDES, run=[[sys.executable, "-c", WRITE_ANSWER,
                                                   os.path.join(self.state, "answer.json"), taken]]))
        self.done = self.say()

    def test_the_message_goes_again_with_no_list_and_the_exit_code_is_0(self):
        # Scenario: Plannotator refuses the list of withdrawn cards
        # Fails when: after the refusal with `invalid_supersedes` the command sends no second message, a second
        # one that still holds `supersedes` or holds another body or thread, or exits other than 0.
        sent = self.sent_messages()
        self.assertEqual(len(sent), 2, self.done.stdout + self.done.stderr)
        self.assertEqual(sent[0].get("supersedes"), [CARD_ONE])
        self.assertNotIn("supersedes", sent[1])
        self.assertEqual((sent[1]["body"], sent[1]["reply_to"]), (NOTE, THREAD))
        self.assertEqual(self.done.returncode, 0, self.done.stderr)

    def test_one_line_on_standard_error_says_that_the_withdrawal_was_refused(self):
        # Scenario: Plannotator refuses the list of withdrawn cards
        # Fails when: the command says nothing on standard error after the refused list, writes other than one
        # line there, or that line does not say that the withdrawal was refused.
        lines = stderr_lines(self.done)
        self.assertEqual(len(lines), 1, self.done.stderr)
        self.assertRegex(lines[0].lower(), r"withdr", self.done.stderr)
        self.assertRegex(lines[0].lower(), r"refus", self.done.stderr)

    def test_the_log_holds_one_withdrawn_status_whose_ref_says_refused(self):
        # Scenario: Plannotator refuses the list of withdrawn cards
        # Fails when: after the refused list the log holds no `status` `withdrawn` for the question, more than
        # one, or one whose `ref` does not start with `refused:`.
        refs = [s["body"].get("ref") or "" for s in self.withdrawn("one")]
        self.assertEqual(len(refs), 1, self.records("status"))
        self.assertTrue(refs[0].startswith("refused:"), refs)

    def test_a_later_send_names_the_card_no_more(self):
        # Scenario: Plannotator refuses the list of withdrawn cards
        # Fails when: a message sent after the refused list names `msg_1/q-1` in `supersedes` again, so that each
        # later send is refused and sent twice.
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        self.take_message()
        self.assertNotIn("supersedes", self.said())


class ReplacingQuestionTest(WithdrawBase):
    """An open question sent as the card `msg_1/q-1`, and `ask` with one item whose `replaces` names it, with the
    same first line."""

    @classmethod
    def build(cls):
        cls.seed_question("old", ASK)
        cls.seed_sent("old", CARD_ONE)

    def replace(self):
        self.answer({"result": result([ASK])})
        done = self.ask([dict(ITEM, replaces=self.ids["old"])])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        sent = self.sent_messages()
        self.assertEqual(len(sent), 1, self.calls())
        return sent[0]

    def test_the_exit_code_is_0_and_the_block_holds_the_replaces_line(self):
        # Scenario: The block of a replacing question
        # Fails when: `ask` with an item whose `replaces` names the open question of the card `msg_1/q-1`, with its
        # first line, exits other than 0 (the first-line check refuses it), or the block of the new question
        # holds no line `Replaces: msg_1/q-1`.
        blocks = blocks_of(self.replace()["body"])
        self.assertEqual(len(blocks), 1, blocks)
        self.assertIn("Replaces: %s" % CARD_ONE, blocks[0].splitlines(), blocks[0])

    def test_the_log_holds_one_withdrawn_status_for_the_replaced_question(self):
        # Scenario: The block of a replacing question
        # Fails when: after the round that Plannotator took, the log holds no `status` `withdrawn` for the replaced
        # question, or more than one.
        self.replace()
        self.assertEqual(len(self.withdrawn("old")), 1, self.records("status"))


class ReplacingQuestionWithNoCardTest(WithdrawBase):
    """An open question that was never sent, and `ask` with one item whose `replaces` names it, with the same first
    line."""

    @classmethod
    def build(cls):
        cls.seed_question("old", ASK)

    def test_the_block_holds_no_replaces_line(self):
        # Scenario: The block of a replacing question
        # Edge: A replaced question with no card.
        # Fails when: `ask` with an item that replaces an open question with no `status` `sent`, with its first
        # line, exits other than 0, or the block of the new question holds a line `Replaces:`, which names no
        # card of the thread.
        self.answer({"result": result([ASK])})
        done = self.ask([dict(ITEM, replaces=self.ids["old"])])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        blocks = blocks_of(self.sent_messages()[0]["body"])
        self.assertEqual(len(blocks), 1, blocks)
        self.assertEqual([ln for ln in blocks[0].splitlines() if ln.startswith("Replaces:")], [], blocks[0])


class DoneWhenWithdrawTest(WithdrawBase):
    """A question answered in the chat (`msg_1/q-1`) and an open question (`msg_1/q-2`)."""

    @classmethod
    def build(cls):
        cls.seed_question("one", ASK)
        cls.seed_sent("one", CARD_ONE)
        cls.seed_chat_answer("one")
        cls.seed_question("open", ASK_TWO)
        cls.seed_sent("open", CARD_TWO)

    def test_done_when_the_card_is_withdrawn_once_and_a_replacing_question_names_its_card(self):
        # Scenario: Done when
        # Done when: the next message after a question was answered in the chat names its card in `supersedes`
        # and the log holds one `withdrawn` status for it, a second message names it no more, and a replacing
        # question with the same first line goes out with a `Replaces:` line.
        # Fails when: the first `say` does not name `msg_1/q-1`, the log then holds other than one `status`
        # `withdrawn` for it, the second `say` holds `supersedes`, or the round that replaces the open question of
        # `msg_1/q-2` with its first line is refused or its block holds no line `Replaces: msg_1/q-2`.
        self.assertEqual(self.said().get("supersedes"), [CARD_ONE])
        self.assertEqual(len(self.withdrawn("one")), 1, self.records("status"))
        self.assertNotIn("supersedes", self.said())
        self.answer({"result": result([ASK_TWO])})
        done = self.ask([dict(ITEM_TWO, replaces=self.ids["open"])])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        blocks = blocks_of(self.sent_messages()[-1]["body"])
        self.assertEqual(len(blocks), 1, blocks)
        self.assertIn("Replaces: %s" % CARD_TWO, blocks[0].splitlines(), blocks[0])


# Fix round 1 after verify, finding F35: the send command withdraws only the cards of the thread of the run.
#
# Assumptions:
# - A card belongs to the thread of the run when its `status` `sent` was written for a message of that thread; the
#   thread of the run is the one of the newest `event` of the kind `thread`. The log is written by the command
#   itself: a round of `ask` while an older thread was the thread of the run, then a new `thread` event, then a
#   round of `ask` to the new thread, so that each `status` `sent` is the one that the send command writes.
# - Both questions are answered from the chat after the second round, so that neither round names a card.
OLD_MESSAGE = "msg_01HXSENDOLDROUND0000000"
OLD_KEY = "q-00000a01"
NEW_KEY = "q-00000b02"
OLD_CARD = "%s/%s" % (OLD_MESSAGE, OLD_KEY)
NEW_CARD = "%s/%s" % (MESSAGE, NEW_KEY)


class CardOfAnOlderThreadTest(SayBase):
    """A question sent as a card of an older thread that the run linked, then a question sent as a card of the
    thread of the run, both answered in the chat."""

    def setUp(self):
        super().setUp()
        self.start()
        self.link(OLD_THREAD, "Wombat count, the first thread")
        self.answer({"result": dict(result([ASK], message=OLD_MESSAGE, keys=[OLD_KEY]), thread_id=OLD_THREAD)})
        first = self.ask([ITEM])
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        self.link()
        self.answer({"result": result([ASK_TWO], message=MESSAGE, keys=[NEW_KEY])})
        second = self.ask([ITEM_TWO])
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        self.assertEqual([self.sent_json(c)["reply_to"] for c in self.message_calls()], [OLD_THREAD, THREAD])
        self.ids = {r["body"]["ask"]: r["id"] for r in self.records("question")}
        self.assertEqual({s["body"]["ref"]: s["about"] for s in self.sent_statuses()},
                         {OLD_CARD: [self.ids[ASK]], NEW_CARD: [self.ids[ASK_TWO]]})
        self.record("answer", self.ids[ASK], "--by", "owner", "--choice", "A file", "--quote", "A file")
        self.record("answer", self.ids[ASK_TWO], "--by", "owner", "--choice", "The camera clock",
                    "--quote", "the camera clock")
        self.take_message()

    def said(self):
        before = len(self.message_calls())
        done = self.say()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        sent = [self.sent_json(c) for c in self.message_calls()]
        self.assertEqual(len(sent), before + 1, done.stdout + done.stderr)
        return sent[-1]

    def withdrawn(self, ask):
        return [r for r in self.records("status") if r["body"].get("state") == "withdrawn"
                and r.get("about") == [self.ids[ask]]]

    def test_the_message_names_only_the_card_of_the_thread_of_the_run(self):
        # Scenario: A question answered in the chat
        # Fails when: the message names in its list `supersedes` the card of a question that was sent in an older
        # thread that the run linked, so that Plannotator refuses the list with `invalid_supersedes` and the due
        # card of the thread of the run is marked refused and never named again; or it does not name the card of
        # the thread of the run, answered in the chat, alone.
        self.assertEqual(self.said().get("supersedes"), [NEW_CARD])

    def test_the_card_of_the_older_thread_gets_no_withdrawn_status(self):
        # Scenario: A question answered in the chat
        # Fails when: after the send that Plannotator took, the log holds a `status` `withdrawn` for the question
        # of the older thread (a card that no message of the thread of the run can withdraw), or other than one
        # `status` `withdrawn`, with the card in `ref`, for the question of the thread of the run.
        self.said()
        self.assertEqual(self.withdrawn(ASK), [], self.records("status"))
        self.assertEqual([s["body"].get("ref") for s in self.withdrawn(ASK_TWO)], [NEW_CARD])


if __name__ == "__main__":
    unittest.main()
