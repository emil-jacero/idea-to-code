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
- The stand-in is run as `<program> inbox call send_message -`, the words of the interface sheet.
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
STAND_IN = os.path.join(ROOT, "maintainer", "fixtures", "context", "send", "plannotator")

SESSION = "s1-send-test-session"
THREAD = "msg_01HXSENDTHREAD00000000000"
OLD_THREAD = "msg_01HXSENDOLDTHREAD0000000"
MESSAGE = "msg_01HXSENDROUND000000000000"
KEY = "q-7a709f04"
ASK = "Which store holds the sightings?"
ITEM = {"ask": ASK,
        "background": "The camera trap writes one sighting each night, and the report reads them.",
        "choice": [{"label": "A file", "pro": "A file needs no server", "con": "Two writers clash"},
                   {"label": "A table", "pro": "A table takes two writers", "con": "A table needs a server"}],
        "recommended": "A file",
        "why": "One writer runs at a time."}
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
                               "--choice", "A file", "--choice", "A table")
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
                               "--choice", "A file", "--choice", "A table")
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
        # `plannotator` of the search path, or calls it with other words than `inbox call send_message -`.
        self.ready()
        done = self.ask()
        self.assertEqual(done.returncode, 0, done.stderr)
        calls = self.calls()
        self.assertEqual(len(calls), 1, calls)
        self.assertEqual(calls[0]["argv"], ["inbox", "call", "send_message", "-"])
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
        self.assertEqual(calls[0]["argv"], ["inbox", "call", "send_message", "-"])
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
                              timeout=300)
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


if __name__ == "__main__":
    unittest.main()
