"""Tests for hooks/compaction.py and the hook config of the plugin, slice S3 of compaction-hooks.

Each test of a mode runs `hooks/compaction.py pre` or `start` as a command, with the input
that Claude Code gives a hook as JSON on standard input, in a temporary git checkout. The
expected texts are the two texts of the design of the change, word for word ("The two
texts are fixed"); the checkouts copy an i2c.yaml of maintainer/fixtures/check_config/.

A test of a silence also runs the same input in a checkout where the hooks are on, and
expects the text there: a script that always prints nothing cannot pass it.

The tests of the config read .claude-plugin/plugin.json, .antigravity-plugin/plugin.json
and .claude-plugin/hooks.json.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HOOK = REPO_ROOT / "hooks" / "compaction.py"
FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "check_config"
CLAUDE_MANIFEST = REPO_ROOT / ".claude-plugin" / "plugin.json"
ANTIGRAVITY_MANIFEST = REPO_ROOT / ".antigravity-plugin" / "plugin.json"
HOOK_CONFIG = REPO_ROOT / ".claude-plugin" / "hooks.json"

# An i2c.yaml with no `parts.compaction_hooks`, one with `on` and one with `off`.
KEY_ABSENT = FIXTURES / "valid" / "i2c.yaml"
SWITCH_ON = FIXTURES / "compaction_hooks_on" / "i2c.yaml"
SWITCH_OFF = FIXTURES / "compaction_hooks_off" / "i2c.yaml"

# The text of the mode `pre`, from design.md, "The two texts are fixed".
PRE_TEXT = """\
Start the summary with a section headed "Session state". Copy each item below into it exactly as the conversation gives it. Write "none" for an item that the conversation does not hold.
- The name of this session, its role (worker, chief of staff, or none) and the name of the session that started it.
- The Inbox thread id and name, and the Board card id.
- The working directory, the worktree path and the branch.
- The run folder path and the name of the OpenSpec change.
- The step command in progress, the slice or task in progress, and what is finished.
- Each question that waits for the owner, with its message id.
- Each instruction that the owner typed in this conversation and that still applies.
- The next action."""

# The text of the mode `start`, from design.md, "The two texts are fixed".
START_TEXT = """\
This session was just compacted. The summary is a lossy copy; the files are the record.
1. Read "Session state" in the summary.
2. In a run of the Idea to Code flow, read run.yaml and the ledger in the run folder that Session state names.
3. Load again each skill whose rules the next action needs. A worker loads idea-to-code:worker and idea-to-code:inbox first.
4. Read your Inbox thread with read_thread, so that each question reaches the owner once.
Then continue with the next action that Session state names."""

SESSION_ID = "0b5e7c1a-2f4d-4c8e-9a6b-3d2e1f0a9b8c"
TITLE = "build compaction-hooks S3"
AGENT_ID = "a1b2c3d4e5f6"


def git_env():
    """The environment of the hook and of git on a scratch repo.

    No `GIT_*` variable of the caller reaches it (a hook sets `GIT_DIR`), no config file
    of the user or of the machine, and no `CLAUDE_*` variable of the session that runs the
    tests: the hook takes its working directory from its input alone.
    """
    env = {key: value for key, value in os.environ.items()
           if not key.startswith("GIT_") and not key.startswith("CLAUDE_")}
    env.update({
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
    })
    return env


def pre_input(cwd, trigger="manual", **extra):
    """The input of the hook before a compaction."""
    payload = {
        "session_id": SESSION_ID,
        "transcript_path": str(Path(cwd) / "transcript.jsonl"),
        "cwd": str(cwd),
        "hook_event_name": "PreCompact",
        "trigger": trigger,
        "custom_instructions": None,
    }
    payload.update(extra)
    return payload


def start_input(cwd, **extra):
    """The input of the hook at the start of a session after a compaction."""
    payload = {
        "session_id": SESSION_ID,
        "transcript_path": str(Path(cwd) / "transcript.jsonl"),
        "cwd": str(cwd),
        "hook_event_name": "SessionStart",
        "source": "compact",
    }
    payload.update(extra)
    return payload


def code_message(result):
    """The message of an exit code assertion: the last line of the standard error."""
    lines = result.stderr.strip().splitlines()
    return "exit code %d, stderr: %s" % (result.returncode, lines[-1] if lines else "(empty)")


def run_hook(mode, payload, cwd):
    """Run the hook script in a mode; `payload` is a dict sent as JSON, or a raw text."""
    text = payload if isinstance(payload, str) else json.dumps(payload)
    return subprocess.run(
        [sys.executable, str(HOOK), mode],
        input=text,
        capture_output=True,
        text=True,
        cwd=cwd,
        env=git_env(),
        timeout=60,
    )


class CheckoutCase(unittest.TestCase):
    """A test with temporary git checkouts."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="compaction-hooks-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def checkout(self, name, config=None):
        """A git checkout under the temporary folder, with a copy of `config` as i2c.yaml."""
        root = self.tmp / name
        root.mkdir()
        subprocess.run(["git", "init", "-q", str(root)], env=git_env(), check=True,
                       capture_output=True, text=True)
        if config is not None:
            shutil.copyfile(config, root / "i2c.yaml")
        return root

    def assert_prints(self, result, text):
        self.assertEqual(result.returncode, 0, code_message(result))
        self.assertEqual(result.stdout.strip(), text)

    def assert_silent(self, result):
        self.assertEqual(result.returncode, 0, code_message(result))
        self.assertEqual(result.stdout, "")


class PreTextTest(CheckoutCase):
    """The text before a compaction."""

    def test_a_session_is_compacted(self):
        """Scenario A session is compacted: the heading `Session state` and `none`."""
        root = self.checkout("repo", SWITCH_ON)
        result = run_hook("pre", pre_input(root), root)
        self.assertEqual(result.returncode, 0, code_message(result))
        self.assertIn('a section headed "Session state"', result.stdout)
        self.assertIn('Write "none" for an item that the conversation does not hold.',
                      result.stdout)

    def test_the_facts_of_the_section(self):
        """Scenario The facts of the section: the output lists each fact."""
        root = self.checkout("repo", SWITCH_ON)
        result = run_hook("pre", pre_input(root), root)
        self.assertEqual(result.returncode, 0, code_message(result))
        lines = result.stdout.splitlines()
        for fact in PRE_TEXT.splitlines()[1:]:
            with self.subTest(fact=fact):
                self.assertIn(fact, lines)

    def test_an_automatic_compaction(self):
        """Scenario An automatic compaction: the trigger `auto` gives the text of `manual`."""
        root = self.checkout("repo", SWITCH_ON)
        manual = run_hook("pre", pre_input(root, trigger="manual"), root)
        auto = run_hook("pre", pre_input(root, trigger="auto"), root)
        self.assert_prints(manual, PRE_TEXT)
        self.assert_prints(auto, PRE_TEXT)
        self.assertEqual(auto.stdout, manual.stdout)


class StartTextTest(CheckoutCase):
    """The text at the start of a session after a compaction."""

    def test_the_text_after_a_compaction(self):
        """Scenario The text after a compaction: what to read, then the next action."""
        root = self.checkout("repo", SWITCH_ON)
        result = run_hook("start", start_input(root), root)
        self.assertEqual(result.returncode, 0, code_message(result))
        for name in ('"Session state"', "run.yaml", "the ledger", "Inbox thread"):
            with self.subTest(name=name):
                self.assertIn(name, result.stdout)
        self.assertIn("Then continue with the next action that Session state names.",
                      result.stdout.splitlines())

    def test_a_worker_loads_its_rules_first(self):
        """Scenario A worker loads its rules first: idea-to-code:worker and idea-to-code:inbox."""
        root = self.checkout("repo", SWITCH_ON)
        result = run_hook("start", start_input(root), root)
        self.assertEqual(result.returncode, 0, code_message(result))
        self.assertIn("A worker loads idea-to-code:worker and idea-to-code:inbox first.",
                      result.stdout)

    def test_the_session_has_a_name(self):
        """Scenario The session has a name: one more line, the last, names the title."""
        root = self.checkout("repo", SWITCH_ON)
        result = run_hook("start", start_input(root, session_title=TITLE), root)
        self.assertEqual(result.returncode, 0, code_message(result))
        lines = result.stdout.strip().splitlines()
        self.assertEqual(lines[:-1], START_TEXT.splitlines())
        self.assertIn(TITLE, lines[-1])

    def test_the_session_has_no_name(self):
        """Scenario The session has no name: the fixed text alone, no line names a session."""
        root = self.checkout("repo", SWITCH_ON)
        result = run_hook("start", start_input(root), root)
        self.assert_prints(result, START_TEXT)


class SwitchTest(CheckoutCase):
    """The switch `parts.compaction_hooks` and the i2c.yaml that holds it."""

    def test_the_switch_is_off(self):
        """Scenario The switch is off: neither hook prints a text; with `on` both do."""
        off = self.checkout("off", SWITCH_OFF)
        on = self.checkout("on", SWITCH_ON)
        for mode, make, text in (("pre", pre_input, PRE_TEXT),
                                 ("start", start_input, START_TEXT)):
            with self.subTest(mode=mode):
                self.assert_silent(run_hook(mode, make(off), off))
                self.assert_prints(run_hook(mode, make(on), on), text)

    def test_the_key_is_absent(self):
        """Scenario The key is absent: the hook before a compaction prints its text."""
        root = self.checkout("repo", KEY_ABSENT)
        self.assert_prints(run_hook("pre", pre_input(root), root), PRE_TEXT)

    def test_a_checkout_that_is_not_set_up(self):
        """Scenario A checkout that is not set up: no text with no i2c.yaml, the text with one."""
        root = self.checkout("repo")
        for mode, make in (("pre", pre_input), ("start", start_input)):
            with self.subTest(mode=mode):
                self.assert_silent(run_hook(mode, make(root), root))
        shutil.copyfile(SWITCH_ON, root / "i2c.yaml")
        for mode, make, text in (("pre", pre_input, PRE_TEXT),
                                 ("start", start_input, START_TEXT)):
            with self.subTest(mode=mode, control="set up"):
                self.assert_prints(run_hook(mode, make(root), root), text)

    def test_a_session_in_a_subfolder(self):
        """Scenario A session in a subfolder: the hook reads the i2c.yaml at the root."""
        root = self.checkout("repo", KEY_ABSENT)
        sub = root / "docs" / "notes"
        sub.mkdir(parents=True)
        self.assert_prints(run_hook("pre", pre_input(sub), sub), PRE_TEXT)

    def test_a_session_in_a_subfolder_reads_the_switch_of_the_root(self):
        """Scenario A session in a subfolder: the switch `off` at the root holds there too.

        The subfolder holds an i2c.yaml with `on`; the root's file, with `off`, is the one read.
        """
        root = self.checkout("repo", SWITCH_OFF)
        sub = root / "docs"
        sub.mkdir()
        shutil.copyfile(SWITCH_ON, sub / "i2c.yaml")
        self.assert_silent(run_hook("pre", pre_input(sub), sub))
        shutil.copyfile(SWITCH_ON, root / "i2c.yaml")
        self.assert_prints(run_hook("pre", pre_input(sub), sub), PRE_TEXT)


class SilenceTest(CheckoutCase):
    """A subagent, and an input that is no JSON."""

    def test_a_subagent_is_compacted(self):
        """Scenario A subagent is compacted: an input with `agent_id` gives no text."""
        root = self.checkout("repo", SWITCH_ON)
        for mode, make, text in (("pre", pre_input, PRE_TEXT),
                                 ("start", start_input, START_TEXT)):
            with self.subTest(mode=mode):
                self.assert_silent(run_hook(mode, make(root, agent_id=AGENT_ID), root))
                self.assert_prints(run_hook(mode, make(root), root), text)

    def test_the_input_is_no_json(self):
        """Scenario The input is no JSON: exit code 0 and no output; the JSON gives the text."""
        root = self.checkout("repo", SWITCH_ON)
        for mode, make, text in (("pre", pre_input, PRE_TEXT),
                                 ("start", start_input, START_TEXT)):
            with self.subTest(mode=mode):
                self.assert_silent(run_hook(mode, "this is no JSON {", root))
                self.assert_prints(run_hook(mode, make(root), root), text)


def hook_entries(config, event):
    """The groups of an event in the hook config, each with its entries."""
    return config.get("hooks", {}).get(event, [])


def command_of(mode):
    """The command of a hook, from design.md, "One script with three modes"."""
    return 'python3 "${CLAUDE_PLUGIN_ROOT}/hooks/compaction.py" %s' % mode


class HookConfigTest(unittest.TestCase):
    """The hook config of Claude Code and the two manifests."""

    def read_config(self):
        self.assertTrue(HOOK_CONFIG.is_file(), "%s is missing" % HOOK_CONFIG.relative_to(REPO_ROOT))
        return json.loads(HOOK_CONFIG.read_text(encoding="utf-8"))

    def test_the_manifest_names_the_hook_config(self):
        """Scenario The manifest names the hook config: Claude Code's manifest names it."""
        manifest = json.loads(CLAUDE_MANIFEST.read_text(encoding="utf-8"))
        self.assertIn("hooks", manifest, ".claude-plugin/plugin.json holds no `hooks` field")
        self.assertIsInstance(manifest["hooks"], str)
        named = (REPO_ROOT / manifest["hooks"]).resolve()
        self.assertEqual(named, HOOK_CONFIG.resolve())
        self.assertTrue(named.is_file(), "the `hooks` field names no file of the tree")

    def test_the_antigravity_manifest_holds_no_hooks_field(self):
        """Scenario The manifest names the hook config: the Antigravity manifest names none."""
        manifest = json.loads(ANTIGRAVITY_MANIFEST.read_text(encoding="utf-8"))
        self.assertNotIn("hooks", manifest)

    def test_the_hook_before_a_compaction_is_in_the_config(self):
        """Scenario The hooks of the two texts are in the config: one PreCompact hook."""
        groups = hook_entries(self.read_config(), "PreCompact")
        entries = [entry for group in groups for entry in group.get("hooks", [])]
        self.assertEqual(len(entries), 1, "PreCompact holds %d hooks" % len(entries))
        self.assertNotIn("matcher", groups[0])
        self.assertEqual(entries[0], {"type": "command", "command": command_of("pre"),
                                      "timeout": 10})

    def test_the_hook_at_the_start_of_a_session_is_in_the_config(self):
        """Scenario The hooks of the two texts are in the config: one SessionStart hook, `compact`."""
        groups = hook_entries(self.read_config(), "SessionStart")
        entries = [entry for group in groups for entry in group.get("hooks", [])]
        self.assertEqual(len(entries), 1, "SessionStart holds %d hooks" % len(entries))
        self.assertEqual(groups[0].get("matcher"), "compact")
        self.assertEqual(entries[0], {"type": "command", "command": command_of("start"),
                                      "timeout": 10})


class AgyTest(unittest.TestCase):
    """Scenario agy finds no hook file."""

    def test_the_tree_holds_no_hook_file_of_agy(self):
        """Guard: no hooks.json at the root and none in hooks/."""
        self.assertFalse((REPO_ROOT / "hooks.json").exists())
        self.assertFalse((REPO_ROOT / "hooks" / "hooks.json").exists())

    def test_agy_names_no_hook_file(self):
        """Guard: no finding of `agy plugin validate --strict` names a hook file."""
        agy = shutil.which("agy")
        if agy is None:
            if "CI" in os.environ:
                self.fail("agy is not on the PATH")
            self.skipTest("agy is not on the PATH")
        done = subprocess.run([agy, "plugin", "validate", str(REPO_ROOT), "--strict", "--json"],
                              capture_output=True, text=True, timeout=120)
        report = json.loads(done.stdout)
        named = [item for item in report.get("findings") or []
                 if "hook" in (item.get("file") or "").lower()
                 or "hook" in (item.get("message") or "").lower()]
        self.assertEqual(named, [])


if __name__ == "__main__":
    unittest.main()
