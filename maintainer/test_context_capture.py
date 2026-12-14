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
CAPTURE = os.path.join(CONTEXT, "context-capture.py")
RECORD = os.path.join(CONTEXT, "context-record.py")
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
UNSET = ("CONTEXT_NOW", "CONTEXT_GH", "CONTEXT_MODEL", "PLANNOTATOR_DATA_DIR", "XDG_CONFIG_HOME")

# The summary that the stub model reports in one-like.json.
SUMMARY = "The owner likes short commit titles with a scope"

# The command of the capture hooks: python3, then the script under the root of the plugin.
CAPTURE_SCRIPT = re.compile(r"^\$\{?CLAUDE_PLUGIN_ROOT\}?/skills/context/context-capture\.py$")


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


if __name__ == "__main__":
    unittest.main()
