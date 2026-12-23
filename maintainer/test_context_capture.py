"""Tests of skills/context/context-capture.py and of the hook config of the plugin (change context-capture).

Expected values come from the spec context-capture of the change and its interface sheet (### The capture
hooks in openspec/changes/context-capture/design.md). The hook config is .claude-plugin/hooks.json, read as a
file under test; nothing installs it.

A test of an event runs `python3 skills/context/context-capture.py <event>` with the hook's JSON on standard
input, built from the fixtures of maintainer/fixtures/context/capture/ (the fields that the hooks prototype names
for `UserPromptSubmit`: `session_id`, `transcript_path`, `cwd`, `prompt_id`, `prompt`, with made-up text and a
made-up session id), with `cwd` set to a scratch git repo in a temporary folder. HOME is a scratch home, so the
run folders of the project are `<scratch home>/.i2c/runs/<project>/`, where `<project>` is the path of the
scratch repo with each `/` written as `-` (skills/grilling/RUN.md); the run `my-run` there holds a `started`
event of the step `build` that names the session. The GIT_* and CLAUDE_* variables are removed,
PLANNOTATOR_DATA_DIR is an empty scratch folder, CONTEXT_GH names the stub gh of
maintainer/fixtures/context/artifacts/gh in its mode `fail`, and CONTEXT_MODEL names the stub model command of
maintainer/fixtures/context/propose/model, which records its argument list and standard input in a calls file
and prints maintainer/fixtures/context/propose/one-like.json. The scratch repo holds a copy of
maintainer/fixtures/check_config/valid/i2c.yaml, a file with no `global.capture`.

Slice S1 (A message becomes a proposal and a card): the five events in the hook config beside the compaction
hooks; the `propose` event on a typed prompt and on a prompt with shell characters; and the Done when line, the
batch card of the proposal that the event wrote. A test of the shell characters first asserts that the text
reached the stub model, so a hook that runs nothing cannot pass it.

Slice S2 (The key sets what a proposal does): the i2c.yaml of the scratch repo holds
`global.capture.proposals: off`, written with no quotes, as the owner writes it.

Slice S5 (The hook events): the events `prompt`, `stop`, `compact`, `end` and the rest of `propose`. The stdin
fixtures of maintainer/fixtures/context/capture/ hold the fields that the hooks prototype names for each event
(`Stop`: `stop_hook_active`, `last_assistant_message`; `PreCompact`: `trigger`, `custom_instructions`;
`SessionEnd`: `reason`), with made-up text. PLANNOTATOR_DATA_DIR is a scratch copy of the reader fixture of change
2, maintainer/fixtures/context/inbox/data, whose project names the root of the scratch repo; the run links its
thread LINKED by an `event` of kind `thread` that names the session, so the run stays the run of the session.
That Inbox holds one settled reaction of LINKED that no read has recorded, so a reader run writes one
`interaction` `reaction`. The cards, answers, format breaks and comments are the overlays of change 2, appended to
the files of the project as the tests of context-inbox append them. maintainer/fixtures/context/capture/many holds
30 new agent messages of LINKED (seq 21 to 50), each naming its own path, so a read hands 30 messages to the
extractor, one subprocess each, which is far past the budget of `end`. A test of a scenario that the code before
the slice already meets (a skipped prompt, a session with no run, unreadable input) also runs the same event on a
good input afterwards and asserts that it wrote something, so a hook that does nothing cannot pass it.
Fix round 1 (after verify pass 1): the scenario "A slow gh at the stop event". The run holds three pending mentions
acme/tools#41 to #43, written by `context-artifacts scan --no-stamp`, and CONTEXT_GH names the slow stub
maintainer/fixtures/context/artifacts/gh-sleep at 4.5 seconds per call, run as `<python> -I -S <stub> <calls file>
4.5`; it prints the state `MERGED` for `pr view`, so each mention takes one call. Three calls take 13.5 seconds, past
the timeout 10 of `stop`.

Slice S18 of change context-reconcile (The capture tests do not depend on a busy machine): a test that is not about
the budget runs with CONTEXT_BUDGET_FACTOR set to 10, which widens each budget of the hook, so a read is not cut
short when another session loads the machine. No test of this file counts seconds (the owner's answer of
2026-12-17, task 18.5): a check of seconds cannot be reliable on a shared machine. The budget tests, BudgetTest,
SlowGhStopTest and RealBudgetTest (REAL_BUDGET_TESTS), run their first event with the variable unset, on a fixture
that holds more than the real budget reads (the 30 messages of `many`; three gh calls of 4.5 s against the 8 s of
`stop`), and check that the read was cut short and whole: fewer records than the fixture holds, or a mention left
pending. Each then runs the next `stop` event with the factor 10 (`hook_with_factor`), because that event only has
to go on with the read, and checks that it writes the records that were left, once each. A busy machine can only
cut the first read shorter, so none of these checks depends on the load. The variable is in UNSET, so the
environment of the person who runs the suite never reaches a test. WidenedBudgetTest and WidenedEveryBudgetTest set
the factor themselves.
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
import unittest.mock

# The test runner runs this file alone, after every other file has ended (change context-reconcile, slice S13).
# Since task 18.5 no test here counts seconds; the line stays, as the task asks, so that the budget tests, whose
# hooks each start up to 30 extractor processes, do not add their load to the other files.
RUN_ALONE = True

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTEXT = os.path.join(ROOT, "skills", "context")
CAPTURE = os.path.join(CONTEXT, "context-capture.py")
RECORD = os.path.join(CONTEXT, "context-record.py")
# The four answers of a question, each no (writing-for-owner, task 1.6): a question written through
# `context-record add question` must answer the four tests.
FOUR_NO = ["--test", "new=no", "--test", "shape=no", "--test", "weight=no", "--test", "fork=no"]
PRINT = os.path.join(CONTEXT, "context-print.py")
FIXTURES = os.path.join(ROOT, "maintainer", "fixtures", "context")
TYPED = os.path.join(FIXTURES, "capture", "prompt-typed.json")
SHELL = os.path.join(FIXTURES, "capture", "prompt-shell.json")
MODEL_STUB = os.path.join(FIXTURES, "propose", "model")
ONE_LIKE = os.path.join(FIXTURES, "propose", "one-like.json")
GH_STUB = os.path.join(FIXTURES, "artifacts", "gh")
CONFIG_NO_KEY = os.path.join(ROOT, "maintainer", "fixtures", "check_config", "valid", "i2c.yaml")
HOOK_CONFIG = os.path.join(ROOT, ".claude-plugin", "hooks.json")
SESSION = "5d1c9e2a-0b7f-4a3e-8c6d-2f4e1a9b7c30"
# The test setting that widens the budgets of the hooks (change context-reconcile, slice S18).
FACTOR = "CONTEXT_BUDGET_FACTOR"
UNSET = ("CONTEXT_NOW", "CONTEXT_GH", "CONTEXT_MODEL", "PLANNOTATOR_DATA_DIR", "XDG_CONFIG_HOME", FACTOR)

# The summary that the stub model reports in one-like.json.
SUMMARY = "The owner likes short commit titles with a scope"

# The command of the capture hooks: python3, then the script under the root of the plugin.
CAPTURE_SCRIPT = re.compile(r"^\$\{?CLAUDE_PLUGIN_ROOT\}?/skills/context/context-capture\.py$")


def factor_env(env, factor):
    """The environment of a hook with CONTEXT_BUDGET_FACTOR set to `factor`, or unset when `factor` is None."""
    env.pop(FACTOR, None)
    if factor is not None:
        env[FACTOR] = factor
    return env


def read_config():
    with open(HOOK_CONFIG, encoding="utf-8") as f:
        return json.load(f)


def capture_hooks(config, event):
    """Each `(group, hook)` of the event whose command runs context-capture."""
    return [(group, hook) for group in config.get("hooks", {}).get(event, [])
            for hook in group.get("hooks", []) if "context-capture" in hook.get("command", "")]


def event_word(hook):
    """The last word of the command of a hook: the event that it passes to context-capture."""
    return shlex.split(hook["command"])[-1]


class HookConfigTest(unittest.TestCase):
    """Requirement: The hook config registers the capture events."""

    def test_user_prompt_submit_holds_a_waiting_prompt_and_an_async_propose(self):
        # Scenario "The five events are registered": one hook for `prompt` that waits and one hook for
        # `propose` with `async` set to true.
        hooks = capture_hooks(read_config(), "UserPromptSubmit")
        by_event = {}
        for _group, hook in hooks:
            by_event.setdefault(event_word(hook), []).append(hook)
        self.assertEqual(sorted(by_event), ["prompt", "propose"], hooks)
        self.assertEqual(len(by_event["prompt"]), 1, by_event["prompt"])
        self.assertEqual(len(by_event["propose"]), 1, by_event["propose"])
        self.assertNotEqual(by_event["prompt"][0].get("async"), True, by_event["prompt"][0])
        self.assertIs(by_event["propose"][0].get("async"), True, by_event["propose"][0])

    def test_stop_precompact_and_session_end_hold_stop_compact_and_end(self):
        # Scenario "The five events are registered": `Stop`, `PreCompact` and `SessionEnd` each hold a hook for
        # `stop`, `compact` and `end`.
        config = read_config()
        for event, word in (("Stop", "stop"), ("PreCompact", "compact"), ("SessionEnd", "end")):
            with self.subTest(event=event):
                words = [event_word(hook) for _group, hook in capture_hooks(config, event)]
                self.assertEqual(words, [word])

    def test_each_capture_command_runs_context_capture_through_python3_and_the_plugin_root(self):
        # Scenario "The five events are registered": each command runs `context-capture` through `python3` and
        # `CLAUDE_PLUGIN_ROOT`.
        config = read_config()
        hooks = [hook for event in ("UserPromptSubmit", "Stop", "PreCompact", "SessionEnd")
                 for _group, hook in capture_hooks(config, event)]
        self.assertEqual(len(hooks), 5, hooks)
        for hook in hooks:
            with self.subTest(command=hook["command"]):
                self.assertEqual(hook.get("type"), "command")
                words = shlex.split(hook["command"])
                self.assertEqual(len(words), 3, words)
                self.assertEqual(words[0], "python3")
                self.assertRegex(words[1], CAPTURE_SCRIPT)
        self.assertTrue(os.path.isfile(CAPTURE), "skills/context/context-capture.py is missing")

    def test_the_compaction_hooks_stay_registered_guard(self):
        # Scenario "The compaction hooks stay registered" (guard: it passes before the code of the slice): the
        # `PreCompact`, `PostCompact` and `SessionStart` entries of hooks/compaction.py are there with their
        # commands unchanged; the one of `SessionStart` keeps its matcher `compact`.
        config = read_config()
        for event, mode in (("PreCompact", "pre"), ("PostCompact", "post"), ("SessionStart", "start")):
            with self.subTest(event=event):
                found = [(group, hook) for group in config.get("hooks", {}).get(event, [])
                         for hook in group.get("hooks", []) if "hooks/compaction.py" in hook.get("command", "")]
                self.assertEqual(len(found), 1, found)
                group, hook = found[0]
                self.assertEqual(hook["command"], 'python3 "${CLAUDE_PLUGIN_ROOT}/hooks/compaction.py" %s' % mode)
                if event == "SessionStart":
                    self.assertEqual(group.get("matcher"), "compact")
                else:
                    self.assertNotIn("matcher", group)


class ProposeEventCase(unittest.TestCase):
    """A scratch home, a scratch git repo and the run `my-run` of the project, whose event names SESSION."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = os.path.realpath(tmp.name)
        self.home = os.path.join(self.tmp, "home")
        self.repo = os.path.join(self.tmp, "repo")
        self.data = os.path.join(self.tmp, "plannotator")
        self.calls = os.path.join(self.tmp, "model-calls.jsonl")
        self.gh_calls = os.path.join(self.tmp, "gh-calls.jsonl")
        project = self.repo.replace("/", "-")
        self.run_dir = os.path.join(self.home, ".i2c", "runs", project, "my-run")
        for folder in (self.home, self.repo, self.data, self.run_dir):
            os.makedirs(folder)
        self.git("init", "-q")
        shutil.copy(CONFIG_NO_KEY, os.path.join(self.repo, "i2c.yaml"))
        self.record("add", "event", "--kind", "started", "--step", "build", "--session", SESSION)

    def env(self):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("GIT_") and not k.startswith("CLAUDE_") and k not in UNSET}
        env["HOME"] = self.home
        env["PLANNOTATOR_DATA_DIR"] = self.data
        self.model_command = shlex.join([sys.executable, MODEL_STUB, self.calls, ONE_LIKE])
        env["CONTEXT_MODEL"] = self.model_command
        env["CONTEXT_GH"] = shlex.join([sys.executable, GH_STUB, self.gh_calls, "fail", "acme/tools#42"])
        # A test that is not about the budget widens the budgets, so a busy machine does not cut a read short.
        env[FACTOR] = "10"
        return env

    def git(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env["HOME"] = self.home
        subprocess.run(["git", *args], cwd=self.repo, env=env, check=True, capture_output=True)

    def record(self, *args):
        done = subprocess.run([sys.executable, RECORD, *args, "--run", self.run_dir], capture_output=True,
                              text=True, env=self.env(), cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def payload(self, fixture):
        with open(fixture, encoding="utf-8") as f:
            data = json.load(f)
        data["cwd"] = self.repo
        data["transcript_path"] = os.path.join(self.home, ".claude", "projects", self.repo.replace("/", "-"),
                                               "%s.jsonl" % data["session_id"])
        return data

    def hook(self, event, fixture):
        return subprocess.run([sys.executable, CAPTURE, event], input=json.dumps(self.payload(fixture)),
                              capture_output=True, text=True, env=self.env(), cwd=self.repo, timeout=60)

    def model_calls(self):
        if not os.path.exists(self.calls):
            return []
        with open(self.calls, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def proposals(self):
        log = os.path.join(self.run_dir, "log.jsonl")
        with open(log, encoding="utf-8") as f:
            return [r for r in (json.loads(line) for line in f if line.strip()) if r.get("type") == "proposal"]


class ShellCharactersTest(ProposeEventCase):
    """Scenario "Shell characters in a message reach the model on standard input"."""

    def prompt(self):
        with open(SHELL, encoding="utf-8") as f:
            return json.load(f)["prompt"]

    def test_the_standard_input_of_the_model_holds_the_text_unchanged(self):
        done = self.hook("propose", SHELL)
        calls = self.model_calls()
        self.assertTrue(calls, "the stub model was not called; the hook said:\n%s" % done.stderr)
        self.assertTrue(any(self.prompt() in call["stdin"] for call in calls),
                        [call["stdin"] for call in calls])

    def test_the_argument_list_of_the_model_is_the_one_that_context_model_names(self):
        done = self.hook("propose", SHELL)
        calls = self.model_calls()
        self.assertTrue(calls, "the stub model was not called; the hook said:\n%s" % done.stderr)
        named = shlex.split(self.model_command)[1:]
        for call in calls:
            self.assertEqual(call["argv"], named)
            self.assertFalse([word for word in call["argv"] if "marker" in word or "wombat" in word], call["argv"])

    def test_no_file_named_marker_exists(self):
        done = self.hook("propose", SHELL)
        self.assertTrue(self.model_calls(), "the stub model was not called; the hook said:\n%s" % done.stderr)
        made = [os.path.join(folder, "marker") for folder, _dirs, files in os.walk(self.tmp) if "marker" in files]
        self.assertEqual(made, [])
        self.assertFalse(os.path.exists(os.path.join(ROOT, "marker")))


class TypedPromptTest(ProposeEventCase):
    """Scenario "A typed prompt goes to the proposer"."""

    def test_a_typed_prompt_writes_one_proposal_to_the_log_of_the_run(self):
        done = self.hook("propose", TYPED)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.proposals()), 1, done.stderr)

    def test_the_source_is_the_kind_hook_with_the_event_and_the_session_id(self):
        done = self.hook("propose", TYPED)
        proposals = self.proposals()
        self.assertEqual(len(proposals), 1, done.stderr)
        kind, _, ref = proposals[0]["source"].partition(":")
        self.assertEqual(kind, "hook")
        self.assertIn(SESSION, ref)
        self.assertTrue("propose" in ref or "UserPromptSubmit" in ref, ref)


class DoneWhenTest(ProposeEventCase):
    """Done when: a typed prompt fed to `context-capture propose` with a stub model command writes one `proposal`
    record to the log of a scratch run, and `context-print batch` prints one card for it."""

    def test_the_proposal_of_a_typed_prompt_gets_one_batch_card(self):
        done = self.hook("propose", TYPED)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.proposals()), 1, done.stderr)
        printed = subprocess.run([sys.executable, PRINT, "batch", "--run", self.run_dir], capture_output=True,
                                 text=True, env=self.env(), cwd=self.repo, timeout=60)
        self.assertEqual(printed.returncode, 0, printed.stderr)
        lines = printed.stdout.splitlines()
        starts = [n for n, line in enumerate(lines) if line == ":::question"]
        self.assertEqual(len(starts), 1, printed.stdout)
        self.assertEqual(lines[starts[0] + 1], "Keep this as a like: %s?" % SUMMARY)



class ProposeOffTest(ProposeEventCase):
    """Scenario "Propose does nothing when proposals are off": `global.capture.proposals` is `off` and the
    `propose` event gets a prompt."""

    def setUp(self):
        super().setUp()
        config = os.path.join(self.repo, "i2c.yaml")
        with open(config, encoding="utf-8") as f:
            text = f.read()
        old = "  plannotator: on\n"
        assert old in text, "fixture valid no longer sets global.plannotator: on"
        with open(config, "w", encoding="utf-8") as f:
            f.write(text.replace(old, old + "  capture:\n    proposals: off\n"))
        with open(os.path.join(self.run_dir, "log.jsonl"), "rb") as f:
            self.before = f.read()

    def test_the_proposer_is_not_called(self):
        # The proposer is a subprocess of the hook; the stub model, the one that it would call, sees no call.
        done = self.hook("propose", TYPED)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.model_calls(), [])

    def test_the_log_holds_no_new_record(self):
        done = self.hook("propose", TYPED)
        self.assertEqual(done.returncode, 0, done.stderr)
        with open(os.path.join(self.run_dir, "log.jsonl"), "rb") as f:
            self.assertEqual(f.read(), self.before)


# Slice S5: the hook events. Expected values come from the spec context-capture of the change (the requirements
# "The hook config registers the capture events" to "A hook exits 0 on every fault") and the interface sheet
# (### The capture hooks).

CAPTURE_FIXTURES = os.path.join(FIXTURES, "capture")
PROMPT_PATH = os.path.join(CAPTURE_FIXTURES, "prompt-path.json")
PROMPT_GH = os.path.join(CAPTURE_FIXTURES, "prompt-gh.json")
PROMPT_SHELL_PATH = os.path.join(CAPTURE_FIXTURES, "prompt-shell-path.json")
PROMPT_TASK = os.path.join(CAPTURE_FIXTURES, "prompt-task.json")
PROMPT_WAKE = os.path.join(CAPTURE_FIXTURES, "prompt-wake.json")
STOP = os.path.join(CAPTURE_FIXTURES, "stop.json")
COMPACT = os.path.join(CAPTURE_FIXTURES, "compact.json")
END = os.path.join(CAPTURE_FIXTURES, "end.json")
MANY = os.path.join(CAPTURE_FIXTURES, "many")
MODEL_FAIL = os.path.join(FIXTURES, "propose", "model-fail")
INBOX_DATA = os.path.join(FIXTURES, "inbox", "data")
INBOX_OVERLAYS = os.path.join(FIXTURES, "inbox")
ARTIFACTS = os.path.join(CONTEXT, "context-artifacts.py")
MAIN_KEY = "wombat-repo-3f9a1c2b7d4e"

# The reader fixture of change 2 (maintainer/test_context_inbox.py names the same values).
LINKED = "msg_01HXTESTLINKED00000000000"
SETTLED_SOURCE = "inbox:%s#13" % LINKED
TALLY = "Which file holds the tally?"
UNMATCHED_CARD = "msg_01HXTESTUNMATCHED00000000/which-branch-holds-the-draft"
UNMATCHED_LINE = "Which branch holds the draft?"
COMMENT_ID = "ann_01HXTESTCOMMENT00000000000"

# The values of the capture fixtures.
TALLY_PATH = "docs/wombat-tally.md"
HERD_PATH = "notes/herd.md"
GH_PLACE = "acme/tools#42"
WAKE_LINE = "Plannotator Inbox: Wombat plan (msg_01HXTESTWAKEREPLY000000000)"
WAKE_REPLY = "msg_01HXTESTWAKEREPLY000000000"
WAKE_WORDS = "From now on I like the herd notes kept in one file."
OTHER_SESSION = "7e2a4c6d-1b3f-4d5e-9a8b-0c1d2e3f4a5b"
THIRD_SESSION = "8f3b5d7e-2c4a-4e6f-8b9c-1d2e3f4a5b6c"
MANY_COUNT = 30
MANY_NEWEST_SEQ = 50

# The timeouts of the spec (requirement "Each capture hook has a timeout and appends whole records").
TIMEOUTS = {"prompt": 5, "stop": 10, "compact": 10, "end": 2}
EVENT_OF = {"prompt": "UserPromptSubmit", "propose": "UserPromptSubmit", "stop": "Stop", "compact": "PreCompact",
            "end": "SessionEnd"}
FIXTURE_OF = {"prompt": PROMPT_PATH, "propose": TYPED, "stop": STOP, "compact": COMPACT, "end": END}
RESUME_PRINT = re.compile(r"context-print(\.py)? resume")


class HookEventCase(ProposeEventCase):
    """The scratch of ProposeEventCase, with PLANNOTATOR_DATA_DIR a scratch copy of the reader fixture of change 2.

    The run links nothing until a test calls `link`. `fresh` makes a new scratch, for a test that runs each event
    on a scratch of its own.
    """

    model_reply = ONE_LIKE
    model_script = MODEL_STUB
    gh_mode = "fail"

    def setUp(self):
        super().setUp()
        os.rmdir(self.data)
        shutil.copytree(INBOX_DATA, self.data)
        project = os.path.join(self.data, "inbox", "projects", MAIN_KEY, "project.json")
        with open(project, encoding="utf-8") as f:
            text = f.read()
        with open(project, "w", encoding="utf-8") as f:
            f.write(text.replace("__ROOT__", json.dumps(self.repo)[1:-1]))
        self.log = os.path.join(self.run_dir, "log.jsonl")

    def fresh(self):
        self.setUp()

    def env(self):
        env = super().env()
        self.model_command = shlex.join([sys.executable, self.model_script, self.calls, self.model_reply])
        env["CONTEXT_MODEL"] = self.model_command
        env["CONTEXT_GH"] = shlex.join([sys.executable, GH_STUB, self.gh_calls, self.gh_mode, GH_PLACE])
        return env

    def link(self, thread=LINKED):
        self.record("add", "event", "--kind", "thread", "--thread", thread, "--session", SESSION)

    def ask(self, text):
        return self.record("add", "question", "--ask", text, "--background", "A made-up background.",
                           "--choice", "In the core", "--choice", "In the reader", *FOUR_NO)

    def append_overlay(self, *parts):
        """Append the lines of an overlay folder of change 2 (or of the capture fixtures) to the files of the same
        name in the project, and raise `seq.json` to the newest seq of the Inbox."""
        folder = os.path.join(*parts)
        project = os.path.join(self.data, "inbox", "projects", MAIN_KEY)
        newest = 20
        for name in sorted(os.listdir(folder)):
            with open(os.path.join(folder, name), "rb") as f:
                lines = f.read()
            newest = max([newest] + [json.loads(x)["seq"] for x in lines.split(b"\n") if x.strip()])
            with open(os.path.join(project, name), "ab") as f:
                f.write(lines)
        seq_file = os.path.join(self.data, "inbox", "seq.json")
        with open(seq_file, encoding="utf-8") as f:
            newest = max(newest, json.load(f)["seq"])
        with open(seq_file, "w", encoding="utf-8") as f:
            f.write('{"seq":%d}\n' % newest)

    def hook_data(self, event, data):
        return subprocess.run([sys.executable, CAPTURE, event], input=json.dumps(data), capture_output=True,
                              text=True, env=self.env(), cwd=self.repo, timeout=60)

    def hook_text(self, event, text):
        return subprocess.run([sys.executable, CAPTURE, event], input=text, capture_output=True, text=True,
                              env=self.env(), cwd=self.repo, timeout=60)

    def hook_with_factor(self, event, fixture, factor):
        """`hook`, with CONTEXT_BUDGET_FACTOR set to `factor` for this one event (None: unset)."""
        return subprocess.run([sys.executable, CAPTURE, event], input=json.dumps(self.payload(fixture)),
                              capture_output=True, text=True, env=factor_env(self.env(), factor), cwd=self.repo,
                              timeout=120)

    def log_bytes(self, run=None):
        with open(os.path.join(run or self.run_dir, "log.jsonl"), "rb") as f:
            return f.read()

    def records(self):
        return [json.loads(line) for line in self.log_bytes().decode("utf-8").splitlines() if line.strip()]

    def of_type(self, kind):
        return [r for r in self.records() if r["type"] == kind]

    def artifacts(self, normalized):
        return [r for r in self.of_type("artifact") if r["body"].get("normalized") == normalized]

    def reactions(self):
        return [r for r in self.of_type("interaction")
                if r["body"].get("kind") == "reaction" and r["source"] == SETTLED_SOURCE]

    def context_line(self, done):
        """The `additionalContext` of the `hookSpecificOutput` of a prompt hook."""
        self.assertTrue(done.stdout.strip(), "the prompt hook printed nothing; it said:\n%s" % done.stderr)
        output = json.loads(done.stdout)
        specific = output["hookSpecificOutput"]
        self.assertEqual(specific.get("hookEventName"), "UserPromptSubmit", output)
        line = specific["additionalContext"]
        self.assertIsInstance(line, str)
        self.assertTrue(line.strip(), output)
        self.assertNotIn("\n", line.strip(), "more than one line: %r" % line)
        return line

    def assert_whole_records(self, run=None):
        for number, line in enumerate(self.log_bytes(run).decode("utf-8").split("\n")[:-1], 1):
            with self.subTest(line=number):
                record = json.loads(line)
                self.assertIsInstance(record, dict)
                self.assertTrue(record.get("id") and record.get("type"), record)
        self.assertTrue(self.log_bytes(run).endswith(b"\n"), "the log ends in a part of a line")


class PromptReportTest(HookEventCase):
    """Scenario "The prompt event reports what it recorded": the owner's prompt names a path and the linked thread
    holds a new answer (the question TALLY, its card and its sent pick, the overlays `card/same-line` and
    `answer/sent-pick` of change 2)."""

    def setUp(self):
        super().setUp()
        self.link()
        self.question = self.ask(TALLY)
        self.append_overlay(INBOX_OVERLAYS, "card", "same-line")
        self.append_overlay(INBOX_OVERLAYS, "answer", "sent-pick")

    def test_the_log_holds_the_artifact_record_and_the_answer_record(self):
        """Fails when the prompt event runs no reader or no extractor on the owner's text."""
        done = self.hook("prompt", PROMPT_PATH)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.artifacts(TALLY_PATH)), 1, self.of_type("artifact"))
        self.assertEqual(self.artifacts(TALLY_PATH)[0]["body"]["kind"], "path")
        answers = [r for r in self.of_type("answer") if self.question in r["about"]]
        self.assertEqual(len(answers), 1, self.of_type("answer"))

    def test_the_output_holds_one_additional_context_line_that_names_what_was_recorded(self):
        """Fails when the prompt event prints no `hookSpecificOutput`, prints more than one line of context, or
        leaves the artifact or the answer out of it."""
        done = self.hook("prompt", PROMPT_PATH)
        self.assertEqual(done.returncode, 0, done.stderr)
        line = self.context_line(done)
        artifact = self.artifacts(TALLY_PATH)
        answers = [r for r in self.of_type("answer") if self.question in r["about"]]
        self.assertEqual((len(artifact), len(answers)), (1, 1), self.records())
        # The line names each record: by its id, or by its type.
        for record in (artifact[0], answers[0]):
            with self.subTest(type=record["type"]):
                self.assertTrue(record["id"] in line or record["type"] in line, line)


class PromptFormatBreakTest(HookEventCase):
    """Scenario "A format break shows as one line": the Inbox holds the overlay `format/version-2` of change 2, a
    message line of `v` 2 in the linked thread."""

    def test_the_output_names_the_format_break_and_the_hook_exits_0(self):
        """Fails when the prompt event runs no reader, or says nothing of the reader's stop on a format break."""
        self.link()
        self.append_overlay(INBOX_OVERLAYS, "format", "version-2")
        done = self.hook("prompt", TYPED)
        self.assertEqual(done.returncode, 0, done.stderr)
        line = self.context_line(done)
        self.assertIn("format break", line.lower())


class PromptCardFaultTest(HookEventCase):
    """Scenario "A card fault shows as one line": the run asks TALLY and the Inbox holds the overlay `unmatched` of
    change 2, an answered card whose first line UNMATCHED_LINE no question of the run has."""

    def test_the_output_holds_one_additional_context_line_that_names_the_card(self):
        """Fails when the prompt event runs no reader, or says nothing of the card fault that the reader wrote."""
        self.link()
        self.ask(TALLY)
        self.append_overlay(INBOX_OVERLAYS, "unmatched")
        done = self.hook("prompt", TYPED)
        self.assertEqual(done.returncode, 0, done.stderr)
        faults = [r for r in self.of_type("status") if r["body"].get("state") == "fault"]
        self.assertEqual(len(faults), 1, self.records())
        line = self.context_line(done)
        self.assertTrue(UNMATCHED_CARD in line or UNMATCHED_LINE in line, line)


class PromptNoGhTest(HookEventCase):
    """Scenario "The prompt event runs no gh": the owner's prompt names acme/tools#42 and CONTEXT_GH names the stub
    gh, which records its calls and would answer `merged` for that place."""

    gh_mode = "merged"

    def test_the_artifact_record_holds_the_state_pending_and_the_stub_was_not_called(self):
        """Fails when the prompt event writes no record of the mention, or asks gh for its state."""
        done = self.hook("prompt", PROMPT_GH)
        self.assertEqual(done.returncode, 0, done.stderr)
        found = self.artifacts(GH_PLACE)
        self.assertEqual(len(found), 1, self.of_type("artifact"))
        self.assertEqual(found[0]["body"].get("state"), "pending")
        self.assertFalse(os.path.exists(self.gh_calls), "the stub gh was called")


class PromptExtractorStdinTest(HookEventCase):
    """Scenario "The extractor gets the owner's text on standard input": the prompt holds `$(touch marker)`,
    backticks, quotes and the path notes/herd.md."""

    def test_the_extractor_records_the_path_and_no_file_named_marker_exists(self):
        """Fails when the extractor does not get the owner's text, or when any part of the hook runs it."""
        done = self.hook("prompt", PROMPT_SHELL_PATH)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.artifacts(HERD_PATH)), 1, self.of_type("artifact"))
        made = [os.path.join(folder, "marker") for folder, _dirs, files in os.walk(self.tmp) if "marker" in files]
        self.assertEqual(made, [])
        self.assertFalse(os.path.exists(os.path.join(ROOT, "marker")))


class TaskNotificationTest(HookEventCase):
    """Scenario "A task notification is skipped": the prompt starts with `<task-notification>` and names a path;
    the run links LINKED, whose settled reaction a reader run would record."""

    def test_the_prompt_and_propose_events_write_no_record_and_print_nothing(self):
        """Fails when the prompt or the propose event reads the Inbox, scans the text or calls the model for a
        prompt that the harness made; or when the prompt event on an owner's prompt records nothing."""
        self.link()
        before = self.log_bytes()
        for event in ("prompt", "propose"):
            with self.subTest(event=event):
                done = self.hook(event, PROMPT_TASK)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout, "")
                self.assertEqual(self.log_bytes(), before)
        self.assertEqual(self.model_calls(), [])
        # The same event on an owner's prompt runs the reader: so the hook above was live and chose to skip.
        done = self.hook("prompt", TYPED)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.reactions()), 1, self.records())


class InboxWakeTest(HookEventCase):
    """Scenario "An Inbox reply goes to the proposer with its message id": the prompt is a wake, its first line
    `Plannotator Inbox: <subject> (<reply id>)`, then the owner's words, then a line that names the thread."""

    def test_the_proposer_gets_the_owners_words_and_not_the_first_line_of_the_wake(self):
        """Fails when the propose event hands the whole wake to the proposer, its first line with it."""
        done = self.hook("propose", PROMPT_WAKE)
        calls = self.model_calls()
        self.assertTrue(calls, "the stub model was not called; the hook said:\n%s" % done.stderr)
        for call in calls:
            self.assertIn(WAKE_WORDS, call["stdin"])
            self.assertNotIn(WAKE_LINE, call["stdin"])
            self.assertNotIn("Plannotator Inbox:", call["stdin"])

    def test_the_source_of_the_proposal_names_the_message_id(self):
        """Fails when the proposal of an Inbox reply has the session as its source and not the message id."""
        done = self.hook("propose", PROMPT_WAKE)
        self.assertEqual(done.returncode, 0, done.stderr)
        proposals = self.proposals()
        self.assertEqual(len(proposals), 1, done.stderr)
        self.assertIn(WAKE_REPLY, proposals[0]["source"].partition(":")[2])


class StopReaderTest(HookEventCase):
    """Scenario "The stop event runs the reader": the settled reaction of LINKED started no turn."""

    def test_the_log_holds_an_interaction_record_for_the_reaction(self):
        """Fails when the stop event runs no Inbox reader."""
        self.link()
        done = self.hook("stop", STOP)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.reactions()), 1, self.records())


class StopStampTest(HookEventCase):
    """Scenario "The stop event stamps the pending mentions": the log holds a pending `pr_or_issue` record of
    acme/tools#42, written by `context-artifacts scan --no-stamp`, and the stub gh prints the state `MERGED`."""

    gh_mode = "merged"

    def test_the_log_holds_one_later_artifact_record_of_that_place_with_the_state(self):
        """Fails when the stop event runs no stamp of the pull requests and issues that wait."""
        scan = subprocess.run([sys.executable, ARTIFACTS, "scan", "--run", self.run_dir, "--source",
                               "tool:context-record", "--author", "owner", "--no-stamp"],
                              input="Look at %s later." % GH_PLACE, capture_output=True, text=True,
                              env=self.env(), cwd=self.repo, timeout=60)
        self.assertEqual(scan.returncode, 0, scan.stderr)
        pending = self.artifacts(GH_PLACE)
        self.assertEqual([r["body"].get("state") for r in pending], ["pending"])
        done = self.hook("stop", STOP)
        self.assertEqual(done.returncode, 0, done.stderr)
        found = self.artifacts(GH_PLACE)
        self.assertEqual(len(found), 2, found)
        later = found[1]
        self.assertEqual(later["body"].get("state"), "merged")
        self.assertEqual(later["about"], [pending[0]["id"]])


class EndReaderTest(HookEventCase):
    """Scenario "The end event runs the reader": the Inbox holds the overlays `interaction/plan` and
    `interaction/comment` of change 2, a new sent comment on message text of LINKED."""

    def test_the_log_holds_an_interaction_record_for_the_comment(self):
        """Fails when the end event runs no Inbox reader."""
        self.link()
        self.append_overlay(INBOX_OVERLAYS, "interaction", "plan")
        self.append_overlay(INBOX_OVERLAYS, "interaction", "comment")
        done = self.hook("end", END)
        self.assertEqual(done.returncode, 0, done.stderr)
        comments = [r for r in self.of_type("interaction")
                    if r["body"].get("kind") == "comment" and COMMENT_ID in r["source"]]
        self.assertEqual(len(comments), 1, self.records())


class CompactTest(HookEventCase):
    """Scenario "The compact event runs the reader and names the resume print": the session is the one the run
    names, and the run links LINKED."""

    def test_the_reader_has_run(self):
        """Fails when the compact event runs no Inbox reader."""
        self.link()
        done = self.hook("compact", COMPACT)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.reactions()), 1, self.records())

    def test_standard_output_holds_one_line_that_names_context_print_resume(self):
        """Fails when the compact event prints nothing, more than one line, or a line that names no resume print."""
        self.link()
        done = self.hook("compact", COMPACT)
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = [line for line in done.stdout.splitlines() if line.strip()]
        self.assertEqual(len(lines), 1, done.stdout)
        self.assertRegex(lines[0], RESUME_PRINT)


class HookTimeoutTest(unittest.TestCase):
    """Scenario "Each hook entry has its timeout". The entry of `propose` is async, so it keeps the default timeout
    (interface sheet: "with `async: true`, `propose` (the default timeout)")."""

    def test_the_entries_of_prompt_stop_compact_and_end_hold_the_timeouts_5_10_10_and_2(self):
        """Fails when an entry of a waiting capture hook has no timeout or another one, or when the async entry
        of `propose` sets one."""
        config = read_config()
        found = {}
        for event in ("UserPromptSubmit", "Stop", "PreCompact", "SessionEnd"):
            for _group, hook in capture_hooks(config, event):
                found[event_word(hook)] = hook
        for word, seconds in TIMEOUTS.items():
            with self.subTest(event=word):
                self.assertEqual(found[word].get("timeout"), seconds, found[word])
        self.assertNotIn("timeout", found["propose"])


class BudgetTest(HookEventCase):
    """Scenario "A hook stops at its budget and writes nothing partial": the Inbox holds the 30 new messages of
    maintainer/fixtures/context/capture/many, each of which the reader hands to the extractor."""

    def env(self):
        # A budget test: the real budgets.
        return factor_env(super().env(), None)

    def herd_artifacts(self):
        return [r for r in self.of_type("artifact") if r["body"].get("normalized", "").startswith("notes/herd-")]

    def test_the_end_event_exits_0_cuts_the_read_short_and_writes_whole_records(self):
        """Scenario: A hook stops at its budget and writes nothing partial
        Fails when: the end event under its real budget reads every one of the 30 messages (it keeps to no
        budget), runs no reader, exits other than 0, or leaves a part of a record in the log."""
        self.link()
        self.append_overlay(MANY)
        done = self.hook("end", END)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_whole_records()
        # The reader ran (the settled reaction of seq 13 comes before the 30 messages), and the fixture holds more
        # than the budget of `end` allows: the read was cut short.
        self.assertEqual(len(self.reactions()), 1, "the end event ran no reader")
        self.assertLess(len(self.herd_artifacts()), MANY_COUNT, "the end event read every message")

    def test_the_next_stop_event_writes_the_records_that_were_left(self):
        """The end event runs with the real budget, which cuts the read short; the stop event after it runs with
        CONTEXT_BUDGET_FACTOR set to 10, so that it can read the rest of the 30 messages on a busy machine.
        Fails when the end event reads every message, or when a read cut short at the budget of `end` does not go
        on at the next event, or writes a record twice."""
        self.link()
        self.append_overlay(MANY)
        cut = self.hook("end", END)
        self.assertEqual(cut.returncode, 0, cut.stderr)
        self.assertLess(len(self.herd_artifacts()), MANY_COUNT, "the end event read every message")
        done = self.hook_with_factor("stop", STOP, "10")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_whole_records()
        found = sorted(r["body"]["normalized"] for r in self.herd_artifacts())
        self.assertEqual(found, ["notes/herd-%02d.md" % n for n in range(1, MANY_COUNT + 1)])
        self.assertEqual(len(self.reactions()), 1, self.records())


class ProposerFaultTest(HookEventCase):
    """Scenario "A failing proposer becomes a fault record": the stub model command
    maintainer/fixtures/context/propose/model-fail exits 3."""

    model_script = MODEL_FAIL

    def test_the_hook_exits_0_and_the_log_holds_one_capture_fault(self):
        """Fails when the propose event lets the proposer's failure pass with no record, or exits other than 0."""
        done = self.hook("propose", TYPED)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(self.model_calls(), "the stub model was not called; the hook said:\n%s" % done.stderr)
        faults = [r for r in self.of_type("status")
                  if r["body"].get("part") == "capture" and r["body"].get("state") == "fault"]
        self.assertEqual(len(faults), 1, self.records())


class NoRunTest(HookEventCase):
    """Scenario "A session with no run writes nothing": the project holds the run `my-run` of SESSION, which links
    LINKED, and the run `other-run` of THIRD_SESSION; the event comes from OTHER_SESSION, which no run names."""

    def scratch_with_two_runs(self):
        self.fresh()
        self.link()
        self.other_run = os.path.join(os.path.dirname(self.run_dir), "other-run")
        os.makedirs(self.other_run)
        done = subprocess.run([sys.executable, RECORD, "add", "event", "--kind", "started", "--step", "build",
                               "--session", THIRD_SESSION, "--run", self.other_run], capture_output=True, text=True,
                              env=self.env(), cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_any_event_for_a_session_that_no_run_names_leaves_every_log_unchanged(self):
        """Fails when an event writes to a run that does not name its session; or when the same event for the
        session of the run writes nothing."""
        for event in ("prompt", "propose", "stop", "compact", "end"):
            with self.subTest(event=event):
                self.scratch_with_two_runs()
                before = (self.log_bytes(), self.log_bytes(self.other_run))
                data = self.payload(FIXTURE_OF[event])
                data["session_id"] = OTHER_SESSION
                done = self.hook_data(event, data)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual((self.log_bytes(), self.log_bytes(self.other_run)), before)
                # The same event for the session of the run writes to its log.
                live = self.hook(event, FIXTURE_OF[event])
                self.assertEqual(live.returncode, 0, live.stderr)
                self.assertNotEqual(self.log_bytes(), before[0], "the %s event wrote nothing" % event)


class UnreadableInputTest(HookEventCase):
    """Scenario "Unreadable input exits 0": standard input is text that is not JSON."""

    def test_each_event_exits_0_and_writes_nothing(self):
        """Fails when an event exits other than 0 or writes on input that is no JSON; or when the same event on
        its JSON fixture writes nothing."""
        for event in ("prompt", "propose", "stop", "compact", "end"):
            with self.subTest(event=event):
                self.fresh()
                self.link()
                before = self.log_bytes()
                done = self.hook_text(event, "this is no JSON { $(touch marker)")
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(done.stdout, "")
                self.assertEqual(self.log_bytes(), before)
                live = self.hook(event, FIXTURE_OF[event])
                self.assertEqual(live.returncode, 0, live.stderr)
                self.assertNotEqual(self.log_bytes(), before, "the %s event wrote nothing" % event)


class HookEventsDoneWhenTest(HookEventCase):
    """Done when: each event fed its stdin JSON fixture exits 0, writes the records the specs name, whole, and prints
    the one line they name. Each event runs on a scratch of its own whose run links
    LINKED: `prompt` (the prompt names TALLY_PATH) writes the artifact and the reaction and prints one line of
    context; `stop`, `compact` and `end` write the reaction, and `compact` prints one line that names the resume
    print; `propose` writes one proposal. `stop`, `end` and `propose` print nothing (interface sheet: "otherwise
    nothing"). It checks no budget and counts no seconds (task 18.5), so it runs with CONTEXT_BUDGET_FACTOR set to
    10, as the shared test case sets it."""

    def test_each_event_on_its_fixture(self):
        """Fails when an event exits other than 0, leaves a part of a record, misses the records its scenarios name,
        or prints other than its one line."""
        for event in ("prompt", "propose", "stop", "compact", "end"):
            with self.subTest(event=event):
                self.fresh()
                self.link()
                done = self.hook(event, FIXTURE_OF[event])
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assert_whole_records()
                if event == "propose":
                    self.assertEqual(len(self.proposals()), 1, self.records())
                else:
                    self.assertEqual(len(self.reactions()), 1, self.records())
                if event == "prompt":
                    self.assertEqual(len(self.artifacts(TALLY_PATH)), 1, self.records())
                    self.context_line(done)
                elif event == "compact":
                    lines = [line for line in done.stdout.splitlines() if line.strip()]
                    self.assertEqual(len(lines), 1, done.stdout)
                    self.assertRegex(lines[0], RESUME_PRINT)
                else:
                    self.assertEqual(done.stdout, "")


# Fix round 1 (after verify pass 1).

GH_SLEEP = os.path.join(FIXTURES, "artifacts", "gh-sleep")
SLOW_PLACES = ["acme/tools#41", "acme/tools#42", "acme/tools#43"]


class SlowGhStopTest(HookEventCase):
    """Scenario "A slow gh at the stop event": three pending pull request mentions and a stub gh that takes 4.5
    seconds per call."""

    def env(self):
        env = super().env()
        env["CONTEXT_GH"] = shlex.join([sys.executable, "-I", "-S", GH_SLEEP,
                                        os.path.join(self.tmp, "gh-sleep-calls.jsonl"), "4.5"])
        # A budget test: the real budgets.
        return factor_env(env, None)

    def test_the_stop_event_leaves_a_mention_pending_and_the_next_stop_stamps_the_rest(self):
        """Scenario: A slow gh at the stop event
        The first stop event runs with the real budget of 8 s, which three gh calls of 4.5 s outlast; the next
        stop event runs with CONTEXT_BUDGET_FACTOR set to 10, because it only has to go on with the stamp.
        Fails when: the stop event hands no budget to the stamp, so it asks gh for every pending mention and stamps
        them all; or exits other than 0; or leaves a part of a record; or stamps a mention it did not reach; or
        when the next stop event does not stamp the mentions left, or stamps a mention twice."""
        scan = subprocess.run([sys.executable, ARTIFACTS, "scan", "--run", self.run_dir, "--source",
                               "tool:context-record", "--author", "owner", "--no-stamp"],
                              input="Look at %s later." % ", ".join(SLOW_PLACES), capture_output=True, text=True,
                              env=self.env(), cwd=self.repo, timeout=60)
        self.assertEqual(scan.returncode, 0, scan.stderr)
        for place in SLOW_PLACES:
            self.assertEqual([r["body"].get("state") for r in self.artifacts(place)], ["pending"], place)
        done = self.hook("stop", STOP)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_whole_records()
        newest = {place: self.artifacts(place)[-1]["body"].get("state") for place in SLOW_PLACES}
        self.assertIn("pending", newest.values(), newest)
        for place, state in newest.items():
            with self.subTest(place=place):
                self.assertIn(state, ("pending", "merged"), newest)
        # The next stop event goes on with the stamp: each mention left gets its state, and none gets it twice.
        later = self.hook_with_factor("stop", STOP, "10")
        self.assertEqual(later.returncode, 0, later.stderr)
        self.assert_whole_records()
        for place in SLOW_PLACES:
            with self.subTest(place=place):
                states = [r["body"].get("state") for r in self.artifacts(place)]
                self.assertEqual(states, ["pending", "merged"], place)


# Slice S18 of change context-reconcile (The capture tests do not depend on a busy machine).

class BudgetFactorCase(HookEventCase):
    """The scratch of HookEventCase, with CONTEXT_BUDGET_FACTOR set to `factor` (None: unset)."""

    factor = None

    def env(self):
        return factor_env(super().env(), self.factor)

    def herd_artifacts(self):
        return [r for r in self.of_type("artifact") if r["body"].get("normalized", "").startswith("notes/herd-")]

    def herd_paths(self):
        return sorted(r["body"]["normalized"] for r in self.herd_artifacts())

    def pending_mentions(self):
        """Three pending mentions acme/tools#41 to #43, written by `context-artifacts scan --no-stamp`."""
        scan = subprocess.run([sys.executable, ARTIFACTS, "scan", "--run", self.run_dir, "--source",
                               "tool:context-record", "--author", "owner", "--no-stamp"],
                              input="Look at %s later." % ", ".join(SLOW_PLACES), capture_output=True, text=True,
                              env=self.env(), cwd=self.repo, timeout=60)
        self.assertEqual(scan.returncode, 0, scan.stderr)
        for place in SLOW_PLACES:
            self.assertEqual([r["body"].get("state") for r in self.artifacts(place)], ["pending"], place)

    def newest_states(self):
        return {place: self.artifacts(place)[-1]["body"].get("state") for place in SLOW_PLACES}


EVERY_HERD_PATH = ["notes/herd-%02d.md" % n for n in range(1, MANY_COUNT + 1)]


class WidenedBudgetTest(BudgetFactorCase):
    """Scenario "A widened budget reads every message": the Inbox holds the 30 new messages of
    maintainer/fixtures/context/capture/many, and CONTEXT_BUDGET_FACTOR is 10."""

    factor = "10"

    def test_the_end_event_exits_0_and_the_log_holds_an_artifact_record_for_each_of_the_30_messages(self):
        """Scenario: A widened budget reads every message
        Fails when: the end event keeps its real budget of 1.5 s under a factor of 10, so the read stops before
        the 30th message."""
        self.link()
        self.append_overlay(MANY)
        done = self.hook("end", END)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_whole_records()
        self.assertEqual(self.herd_paths(), EVERY_HERD_PATH)


class WidenedEveryBudgetTest(BudgetFactorCase):
    """Done when: CONTEXT_BUDGET_FACTOR widens every budget of context-capture. With a factor of 10, the budget of
    `prompt` (1 s) reads the 30 messages of `many`, which its real budget cuts short as the one of `end` does; and
    the budget of `stop`, and the one of the stamp after the proposer of `propose`, outlast three calls of the slow
    stub gh of 4.5 s each (13.5 s, past the real budget of 8 s that SlowGhStopTest measures). The budget of
    `compact` (8 s) reads the 30 messages in its real budget on a machine with no load, so no test here tells it
    widened. The prompt test sets the factor 100 (see there)."""

    factor = "10"

    def env(self):
        env = super().env()
        if getattr(self, "slow_gh", False):
            env["CONTEXT_GH"] = shlex.join([sys.executable, "-I", "-S", GH_SLEEP,
                                            os.path.join(self.tmp, "gh-sleep-calls.jsonl"), "4.5"])
        return env

    def test_the_prompt_event_reads_every_message(self):
        """Scenario: A widened budget reads every message (the budget of `prompt`)
        Done when: CONTEXT_BUDGET_FACTOR widens every budget of context-capture (the budget of `prompt`).
        Fails when: the prompt event keeps its real budget of 1 s under a factor of 10, so the read stops before
        the 30th message."""
        # A factor of 100: on a loaded machine the 30 extractor calls took up to 12 s, past 10 times 1 s.
        self.factor = "100"
        self.link()
        self.append_overlay(MANY)
        done = self.hook("prompt", PROMPT_PATH)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_whole_records()
        self.assertEqual(self.herd_paths(), EVERY_HERD_PATH)

    def test_the_stop_event_stamps_every_pending_mention(self):
        """Scenario: A slow gh at the stop event (with the budget of `stop` widened, every mention is stamped)
        Done when: CONTEXT_BUDGET_FACTOR widens every budget of context-capture (the budget of `stop`).
        Fails when: the stop event keeps its real budget of 8 s under a factor of 10, so the stamp leaves a mention
        pending after three gh calls of 4.5 s."""
        self.slow_gh = True
        self.pending_mentions()
        done = self.hook("stop", STOP)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_whole_records()
        self.assertEqual(self.newest_states(), {place: "merged" for place in SLOW_PLACES})

    def test_the_stamp_after_the_proposer_stamps_every_pending_mention(self):
        """Scenario: A slow gh at the stop event (the stamp after the proposer, with its budget widened)
        Done when: CONTEXT_BUDGET_FACTOR widens every budget of context-capture (the budget of `stop` that the
        stamp after the proposer of `propose` gets).
        Fails when: the stamp after the proposer keeps the real budget of 8 s under a factor of 10, so it leaves a
        mention pending after three gh calls of 4.5 s."""
        self.slow_gh = True
        self.pending_mentions()
        done = self.hook("propose", TYPED)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(self.model_calls(), "the stub model was not called; the hook said:\n%s" % done.stderr)
        self.assert_whole_records()
        self.assertEqual(self.newest_states(), {place: "merged" for place in SLOW_PLACES})


class RealBudgetTest(BudgetFactorCase):
    """Scenarios "With no factor the budget is the real one" and "A factor that is not a number": the Inbox of
    WidenedBudgetTest, with CONTEXT_BUDGET_FACTOR unset or set to a value that is no number above 1. They count no
    seconds: the end event cuts the read short, and the next stop event, with the factor 10, goes on with it."""

    def end_under_the_real_budget(self):
        self.fresh()
        self.link()
        self.append_overlay(MANY)
        done = self.hook("end", END)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assert_whole_records()
        self.assertEqual(len(self.reactions()), 1, "the end event ran no reader")
        self.assertLess(len(self.herd_artifacts()), MANY_COUNT, "the end event read every message")
        # The next stop event, with the factor 10, writes the records that were left, once each.
        later = self.hook_with_factor("stop", STOP, "10")
        self.assertEqual(later.returncode, 0, later.stderr)
        self.assert_whole_records()
        self.assertEqual(self.herd_paths(), EVERY_HERD_PATH)
        self.assertEqual(len(self.reactions()), 1, self.records())

    def test_with_the_factor_unset_the_end_event_keeps_its_real_budget(self):
        """Scenario: With no factor the budget is the real one
        Fails when: the end event with CONTEXT_BUDGET_FACTOR unset exits other than 0, runs no reader, leaves a part
        of a record, or reads every one of the 30 messages (a budget widened by a default factor); or when the next
        stop event does not write the records that were left, once each."""
        self.factor = None
        self.end_under_the_real_budget()

    def test_with_the_factor_fast_the_end_event_keeps_its_real_budget(self):
        """Scenario: A factor that is not a number
        Fails when: the end event with CONTEXT_BUDGET_FACTOR set to `fast` exits other than 0 (a factor read as a
        number that fails), runs no reader, leaves a part of a record, or reads every one of the 30 messages; or when
        the next stop event does not write the records that were left, once each."""
        self.factor = "fast"
        self.end_under_the_real_budget()

    def test_an_empty_factor_or_one_not_above_1_keeps_the_real_budget(self):
        """Scenario: A factor that is not a number (the rule of the requirement: unset, empty, not a number, or
        not above 1 changes no budget; its other side, 10, is WidenedBudgetTest).
        Fails when: an empty factor, or the factor 1, 0.5 or -2, widens the budget of `end` so that it reads every
        message, makes the hook fail, or shrinks the budget so that the reader does not run; or when the next stop
        event does not write the records that were left, once each."""
        for factor in ("", "1", "0.5", "-2"):
            with self.subTest(factor=factor):
                self.factor = factor
                self.end_under_the_real_budget()


class TimeoutsStayTest(unittest.TestCase):
    """Scenario "The timeouts stay": the hook config of the plugin, read as a file."""

    def test_the_timeouts_are_5_10_10_and_2_and_no_entry_names_the_factor(self):
        """Scenario: The timeouts stay
        Fails when: an entry of `prompt`, `stop`, `compact` or `end` holds another timeout, or any entry of the
        hook config names CONTEXT_BUDGET_FACTOR."""
        config = read_config()
        found = {}
        for event in ("UserPromptSubmit", "Stop", "PreCompact", "SessionEnd"):
            for _group, hook in capture_hooks(config, event):
                found[event_word(hook)] = hook
        self.assertEqual({word: found[word].get("timeout") for word in ("prompt", "stop", "compact", "end")},
                         {"prompt": 5, "stop": 10, "compact": 10, "end": 2})
        for event, groups in config.get("hooks", {}).items():
            for group in groups:
                with self.subTest(event=event):
                    self.assertNotIn(FACTOR, json.dumps(group))
        with open(HOOK_CONFIG, encoding="utf-8") as f:
            self.assertNotIn(FACTOR, f.read())


# The tests of this file that check a budget, and so run their first event with CONTEXT_BUDGET_FACTOR unset (tasks
# 18.3 and 18.5).
REAL_BUDGET_TESTS = ("BudgetTest", "SlowGhStopTest", "RealBudgetTest")


class FactorOfEachTestDoneWhenTest(unittest.TestCase):
    """Done when: every test of this file but the budget tests runs with the budgets widened (CONTEXT_BUDGET_FACTOR
    10), and the budget tests run with the variable unset, whatever the environment of the person who runs the
    suite holds. It builds the environment of each test case of this file that runs a hook, with no scratch."""

    def env_of(self, case):
        method = next(name for name in dir(case) if name.startswith("test"))
        test = case(method)
        for name in ("home", "data", "calls", "gh_calls", "tmp", "run_dir", "repo"):
            setattr(test, name, os.path.join(os.sep, "scratch", name))
        return test.env()

    def test_each_test_but_the_budget_tests_widens_the_budgets(self):
        """Scenario: With no factor the budget is the real one (the budget tests run with the factor unset, every
        other test with it widened)
        Done when: every test of maintainer/test_context_capture.py but the budget tests runs with the budgets
        widened, and the budget tests run with the variable unset.
        Fails when: a test that is not about the budget runs with no factor of 10, or a budget test runs with the
        factor set, as when the factor of the person who runs the suite reaches it."""
        cases = [case for case in globals().values()
                 if isinstance(case, type) and issubclass(case, ProposeEventCase)
                 and any(name.startswith("test") for name in dir(case))]
        names = {case.__name__ for case in cases}
        for name in REAL_BUDGET_TESTS:
            self.assertIn(name, names)
        with unittest.mock.patch.dict(os.environ, {FACTOR: "3"}):
            for case in cases:
                with self.subTest(case=case.__name__):
                    env = self.env_of(case)
                    if case.__name__ in REAL_BUDGET_TESTS:
                        # Only the value of the factor in a failure: the environment holds the runner's secrets.
                        self.assertEqual(env.get(FACTOR), None)
                    elif case.__name__ not in ("WidenedBudgetTest", "WidenedEveryBudgetTest"):
                        self.assertEqual(env.get(FACTOR), "10")


if __name__ == "__main__":
    unittest.main()
