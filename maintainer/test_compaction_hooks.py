"""Tests for hooks/compaction.py and the hook config of the plugin, slices S3 and S4 of
compaction-hooks, slice S5 of config-form, and slice S1 of context-reconcile.

Each test of a mode runs `hooks/compaction.py pre`, `start` or `post` as a command, with the
input that Claude Code gives a hook as JSON on standard input, in a temporary git checkout.
The expected texts are the two texts of the design of compaction-hooks, word for word ("The two
texts are fixed"), with step 2 of the text after a compaction as context-reconcile changes it:
the agent runs `context-print resume` in place of reading run.yaml and the ledger. The
checkouts copy an i2c.yaml of maintainer/fixtures/check_config/, or hold a text of this file.
Every command runs with HOME set to a temporary folder.

The switch is `global.compaction_hooks`, first in the workspace file and then in the repo
file (config-form, design.md, "The compaction hook reads the old place in a file from before
the version"). The workspace file is the i2c.yaml in the folder above the main checkout, when
it holds the block `workspace`. Only the tests of the scenario "A file from before the
version" hold a file of the old form.
A test of the mode `post` gives the command a temporary home folder of its own through HOME,
and writes the logs of the run folders there with `context-record add event` (context-reconcile,
"The compaction hook": the run of a session is the one whose log holds the newest `event` that
names it).

A test of a silence also runs the same input where the hooks act, and expects the text or
the saved file there: a script that always prints or writes nothing cannot pass it.

The tests of the config read .claude-plugin/plugin.json, .antigravity-plugin/plugin.json
and .claude-plugin/hooks.json.
"""

import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
HOOK = REPO_ROOT / "hooks" / "compaction.py"
FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "check_config"
CLAUDE_MANIFEST = REPO_ROOT / ".claude-plugin" / "plugin.json"
ANTIGRAVITY_MANIFEST = REPO_ROOT / ".antigravity-plugin" / "plugin.json"
HOOK_CONFIG = REPO_ROOT / ".claude-plugin" / "hooks.json"

# A repo file of the new form with no `global.compaction_hooks`, one with `on` and one with `off`.
KEY_ABSENT = FIXTURES / "valid" / "i2c.yaml"
SWITCH_ON = FIXTURES / "compaction_hooks_stated_on" / "i2c.yaml"
SWITCH_OFF = FIXTURES / "compaction_hooks_stated_off" / "i2c.yaml"

# A file from before the version, with `parts.compaction_hooks: on` and with `off`.
OLD_SWITCH_ON = FIXTURES / "compaction_hooks_on" / "i2c.yaml"
OLD_SWITCH_OFF = FIXTURES / "compaction_hooks_off" / "i2c.yaml"


def repo_file_text(global_extra="", repo_extra="", repo_first=False):
    """A repo file of the new form (examples/i2c.yaml), with its required switches.

    `global_extra` holds lines that go at the end of the block `global`, `repo_extra` lines
    that go at the end of the block `repo`. With `repo_first`, the block `repo` stands
    above the block `global`.
    """
    global_block = "global:\n  plannotator: on\n" + global_extra
    repo_block = ("repo:\n  specs: on\n  side_steps: on\n  gates:\n    plan: on\n"
                  "    result: on\n" + repo_extra)
    blocks = (repo_block, global_block) if repo_first else (global_block, repo_block)
    return "version: 1\n\n" + "\n".join(blocks)


def workspace_file_text(global_extra=""):
    """A workspace file of the new form (design.md, "Each key stands with its subject")."""
    return "version: 1\nglobal:\n  plannotator: on\n" + global_extra + "workspace: {}\n"


SWITCH_OFF_LINE = "  compaction_hooks: off\n"
SWITCH_ON_LINE = "  compaction_hooks: on\n"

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

# The text of the mode `start`, from design.md of compaction-hooks, "The two texts are fixed",
# with step 2 as the delta spec compaction-hooks of context-reconcile has it: read the resume
# print of the run that Session state names (`context-print resume`).
START_TEXT = """\
This session was just compacted. The summary is a lossy copy; the files are the record.
1. Read "Session state" in the summary.
2. In a run of the Idea to Code flow, run context-print resume with the run folder that Session state names, and read what it prints.
3. Load again each skill whose rules the next action needs. A worker loads idea-to-code:worker and idea-to-code:inbox first.
4. Read your Inbox thread with read_thread, so that each question reaches the owner once.
Then continue with the next action that Session state names."""

SESSION_ID = "0b5e7c1a-2f4d-4c8e-9a6b-3d2e1f0a9b8c"
TITLE = "build compaction-hooks S3"
AGENT_ID = "a1b2c3d4e5f6"


# The home folder of every command of this file, made by setUpModule; a test of the mode
# `post` gives the command a home folder of its own.
SCRATCH = {}


def setUpModule():
    SCRATCH["home"] = tempfile.mkdtemp(prefix="compaction-hooks-home-")


def tearDownModule():
    shutil.rmtree(SCRATCH.pop("home"), ignore_errors=True)


def git_env():
    """The environment of the hook and of git on a scratch repo.

    No `GIT_*` variable of the caller reaches it (a hook sets `GIT_DIR`), no config file
    of the user or of the machine, no `CLAUDE_*` variable of the session that runs the
    tests (the hook takes its working directory from its input alone) and no CONTEXT_NOW.
    HOME is a temporary folder, and PLANNOTATOR_DATA_DIR a folder in it that does not exist.
    """
    env = {key: value for key, value in os.environ.items()
           if not key.startswith("GIT_") and not key.startswith("CLAUDE_")
           and key != "CONTEXT_NOW"}
    home = SCRATCH["home"]
    env.update({
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "HOME": home,
        "PLANNOTATOR_DATA_DIR": os.path.join(home, "no-plannotator"),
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

    def checkout(self, name, config=None, text=None):
        """A git checkout under the temporary folder, with a copy of `config` as i2c.yaml,
        or with `text` as i2c.yaml. `name` may name a path of folders."""
        root = self.tmp / name
        root.mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(root)], env=git_env(), check=True,
                       capture_output=True, text=True)
        if config is not None:
            shutil.copyfile(config, root / "i2c.yaml")
        if text is not None:
            (root / "i2c.yaml").write_text(text, encoding="utf-8")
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
        # Scenario: The text after a compaction
        # Fails when: the text names no `Session state`, no `context-print resume` or no Inbox
        # thread, or its last line does not tell the agent to continue with the next action.
        """Scenario The text after a compaction: what to read, then the next action."""
        root = self.checkout("repo", SWITCH_ON)
        result = run_hook("start", start_input(root), root)
        self.assertEqual(result.returncode, 0, code_message(result))
        for name in ('"Session state"', "context-print resume", "Inbox thread"):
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
        # Scenario: The session has a name
        # Fails when: the lines above the last are not the fixed text with step 2 on
        # `context-print resume`, or the last line does not name the title.
        """Scenario The session has a name: one more line, the last, names the title."""
        root = self.checkout("repo", SWITCH_ON)
        result = run_hook("start", start_input(root, session_title=TITLE), root)
        self.assertEqual(result.returncode, 0, code_message(result))
        lines = result.stdout.strip().splitlines()
        self.assertEqual(lines[:-1], START_TEXT.splitlines())
        self.assertIn(TITLE, lines[-1])

    def test_the_session_has_no_name(self):
        # Scenario: The session has no name
        # Fails when: the output is not the fixed text alone, with step 2 on
        # `context-print resume`, or a line names a session.
        """Scenario The session has no name: the fixed text alone, no line names a session."""
        root = self.checkout("repo", SWITCH_ON)
        result = run_hook("start", start_input(root), root)
        self.assert_prints(result, START_TEXT)


class SwitchTest(CheckoutCase):
    """The switch `global.compaction_hooks` and the repo file that holds it."""

    def test_the_switch_is_off(self):
        # Scenario: The switch is off
        # Fails when: a hook prints a text with `off`, or with `on` a hook does not print its fixed
        # text (the text after a compaction with step 2 on `context-print resume`).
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
        # Scenario: A checkout that is not set up
        # Fails when: a hook prints a text with no i2c.yaml, or with one does not print its fixed
        # text (the text after a compaction with step 2 on `context-print resume`).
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


# The layouts of the switch `off` in the block `global` of a repo file, each with its name.
# The migration program writes the first; a person writes the others.
LAYOUTS_OFF = (
    ("the key on its own line", repo_file_text(SWITCH_OFF_LINE)),
    ("a comment behind the value",
     repo_file_text("  compaction_hooks: off    # off while the hooks are tried\n")),
    ("the value in double quotes", repo_file_text('  compaction_hooks: "off"\n')),
    ("the value in single quotes", repo_file_text("  compaction_hooks: 'off'\n")),
    ("the key below the models of the block",
     repo_file_text("  models:\n    small: haiku\n    large: opus\n" + SWITCH_OFF_LINE)),
    ("the block global below the block repo",
     repo_file_text(SWITCH_OFF_LINE, repo_first=True)),
)

# The layouts where no key `global.compaction_hooks` is `off`: the hooks run.
LAYOUTS_NOT_OFF = (
    ("the value on with a comment behind it",
     repo_file_text("  compaction_hooks: on    # on since the update\n")),
    ("the value on in double quotes", repo_file_text('  compaction_hooks: "on"\n')),
    ("the key off as a comment line", repo_file_text("  # compaction_hooks: off\n")),
    ("a key of the same name in the rules of the project's own",
     repo_file_text(repo_extra="  rules:\n    own:\n      compaction_hooks: off\n")),
    ("a key of the same name in the block repo",
     repo_file_text(repo_extra=SWITCH_OFF_LINE)),
    ("a key of the same name in the block repo, above the block global",
     repo_file_text(SWITCH_ON_LINE, repo_extra=SWITCH_OFF_LINE, repo_first=True)),
)


class SwitchLayoutTest(CheckoutCase):
    """The hook finds its switch by a line pattern: the layouts that a person and the
    migration program write (design.md, Risks, "The hook finds its switch by a line pattern")."""

    def test_each_layout_of_the_switch_off_silences_the_hooks(self):
        """Scenario The switch is off: in each layout, neither hook prints a text."""
        for index, (name, text) in enumerate(LAYOUTS_OFF):
            root = self.checkout("repo-%d" % index, text=text)
            for mode, make in (("pre", pre_input), ("start", start_input)):
                with self.subTest(layout=name, mode=mode):
                    self.assert_silent(run_hook(mode, make(root), root))

    def test_a_layout_with_no_switch_off_in_the_global_block_runs_the_hooks(self):
        """Scenario The key is absent: a key of the same name outside the block `global`,
        a comment line, and the value `on` leave the hooks on."""
        for index, (name, text) in enumerate(LAYOUTS_NOT_OFF):
            root = self.checkout("repo-%d" % index, text=text)
            with self.subTest(layout=name):
                self.assert_prints(run_hook("pre", pre_input(root), root), PRE_TEXT)


class FileBeforeTheVersionTest(CheckoutCase):
    """Scenario A file from before the version: the hook reads `parts.compaction_hooks`."""

    def test_a_file_from_before_the_version(self):
        # Scenario: A file from before the version
        # Fails when: `parts.compaction_hooks: off` leaves a text, or `on` does not give the fixed
        # text (the text after a compaction with step 2 on `context-print resume`).
        """Scenario A file from before the version: `parts.compaction_hooks: off` gives no
        text; the same file with `on` gives the text."""
        off = self.checkout("off", OLD_SWITCH_OFF)
        on = self.checkout("on", OLD_SWITCH_ON)
        for mode, make, text in (("pre", pre_input, PRE_TEXT),
                                 ("start", start_input, START_TEXT)):
            with self.subTest(mode=mode):
                self.assert_silent(run_hook(mode, make(off), off))
                self.assert_prints(run_hook(mode, make(on), on), text)

    def test_the_workspace_file_turns_off_the_hooks_of_a_file_from_before_the_version(self):
        """Scenario The workspace file turns the hooks off: the repo file below is of the old
        form, with `parts.compaction_hooks: on`. The workspace file is read first."""
        root = self.checkout("ws/repo", OLD_SWITCH_ON)
        self.assert_prints(run_hook("pre", pre_input(root), root), PRE_TEXT)
        (self.tmp / "ws" / "i2c.yaml").write_text(workspace_file_text(SWITCH_OFF_LINE),
                                                  encoding="utf-8")
        self.assert_silent(run_hook("pre", pre_input(root), root))


class WorkspaceFileTest(CheckoutCase):
    """The workspace file, the i2c.yaml in the folder above the main checkout with the block
    `workspace`: its `global.compaction_hooks` wins over the one of the repo file."""

    def write_above(self, root, text):
        (root.parent / "i2c.yaml").write_text(text, encoding="utf-8")

    def test_the_workspace_file_turns_the_hooks_off(self):
        """Scenario The workspace file turns the hooks off, and the Done when line of S5: the
        repo file holds no such key; the hook before a compaction prints no text.

        The control: with no workspace file, the same repo gives the text.
        """
        root = self.checkout("ws/repo", KEY_ABSENT)
        self.assert_prints(run_hook("pre", pre_input(root), root), PRE_TEXT)
        self.write_above(root, workspace_file_text(SWITCH_OFF_LINE))
        self.assert_silent(run_hook("pre", pre_input(root), root))

    def test_the_workspace_file_turns_the_hook_at_the_start_of_a_session_off(self):
        # Scenario: The workspace file turns the hooks off
        # Fails when: `off` in the workspace file leaves the text at the start of a session, or with
        # no key there the hook does not print the text with step 2 on `context-print resume`.
        """Scenario The workspace file turns the hooks off: the hook at the start of a session
        prints no text either."""
        root = self.checkout("ws/repo", KEY_ABSENT)
        self.write_above(root, workspace_file_text(SWITCH_OFF_LINE))
        self.assert_silent(run_hook("start", start_input(root), root))
        self.write_above(root, workspace_file_text())
        self.assert_prints(run_hook("start", start_input(root), root), START_TEXT)

    def test_the_workspace_file_turns_the_hooks_off_in_a_subfolder(self):
        """Scenario The workspace file turns the hooks off, with the session in a subfolder of
        the repo: the folder above the root of the checkout counts."""
        root = self.checkout("ws/repo", SWITCH_ON)
        sub = root / "docs" / "notes"
        sub.mkdir(parents=True)
        self.write_above(root, workspace_file_text(SWITCH_OFF_LINE))
        self.assert_silent(run_hook("pre", pre_input(sub), sub))

    def test_the_value_of_the_workspace_file_wins(self):
        """Requirement A switch turns the hooks off: the value of the workspace file wins.

        The repo file holds `off`, and the hooks are silent; a workspace file with `on` turns
        them on.
        """
        root = self.checkout("ws/repo", SWITCH_OFF)
        self.assert_silent(run_hook("pre", pre_input(root), root))
        self.write_above(root, workspace_file_text(SWITCH_ON_LINE))
        self.assert_prints(run_hook("pre", pre_input(root), root), PRE_TEXT)

    def test_a_workspace_file_with_no_key_leaves_the_value_of_the_repo(self):
        """Scenario The key is absent, in the workspace file: the value of the repo file holds.

        With `off` in the repo file the hooks are silent; with no key in either file they run.
        """
        root = self.checkout("ws/repo", SWITCH_OFF)
        self.write_above(root, workspace_file_text())
        self.assert_silent(run_hook("pre", pre_input(root), root))
        shutil.copyfile(KEY_ABSENT, root / "i2c.yaml")
        self.assert_prints(run_hook("pre", pre_input(root), root), PRE_TEXT)

    def test_a_file_above_with_the_block_repo_is_another_repo(self):
        """A file above that holds the block `repo` is another repo: its switch does not count
        (design.md, "The workspace file wins for each key of global").

        The control: the same switch in a workspace file silences the hook.
        """
        root = self.checkout("ws/repo", KEY_ABSENT)
        self.write_above(root, repo_file_text(SWITCH_OFF_LINE))
        self.assert_prints(run_hook("pre", pre_input(root), root), PRE_TEXT)
        self.write_above(root, workspace_file_text(SWITCH_OFF_LINE))
        self.assert_silent(run_hook("pre", pre_input(root), root))

    def test_the_layouts_of_the_switch_off_in_the_workspace_file(self):
        """Scenario The workspace file turns the hooks off: a comment behind the value and a
        value in quotes count there too."""
        lines = ("  compaction_hooks: off    # off for every repo of the workspace\n",
                 '  compaction_hooks: "off"\n')
        root = self.checkout("ws/repo", KEY_ABSENT)
        for line in lines:
            with self.subTest(line=line):
                self.write_above(root, workspace_file_text(line))
                self.assert_silent(run_hook("pre", pre_input(root), root))

    def test_from_a_linked_worktree_the_file_above_the_main_checkout_counts(self):
        """Scenario The workspace file turns the hooks off, in a linked worktree: the folder
        above the main checkout holds the workspace file, not the folder above the worktree.

        First the workspace file stands above the main checkout: no text. Then it stands
        above the linked worktree alone: the text.
        """
        main = self.checkout("ws/main", KEY_ABSENT)
        for args in (["add", "-A"],
                     ["-c", "user.name=Test", "-c", "user.email=test.invalid",
                      "commit", "-q", "-m", "set up"]):
            subprocess.run(["git", "-C", str(main), *args], env=git_env(), check=True,
                           capture_output=True)
        linked = self.tmp / "elsewhere" / "linked"
        linked.parent.mkdir()
        subprocess.run(["git", "-C", str(main), "worktree", "add", "-q", "--detach",
                        str(linked)], env=git_env(), check=True, capture_output=True)
        self.write_above(main, workspace_file_text(SWITCH_OFF_LINE))
        self.assert_silent(run_hook("pre", pre_input(linked), linked))
        (main.parent / "i2c.yaml").unlink()
        self.write_above(linked, workspace_file_text(SWITCH_OFF_LINE))
        self.assert_prints(run_hook("pre", pre_input(linked), linked), PRE_TEXT)


class SilenceTest(CheckoutCase):
    """A subagent, and an input that is no JSON."""

    def test_a_subagent_is_compacted(self):
        # Scenario: A subagent is compacted
        # Fails when: an input with `agent_id` gives a text, or the same input without it does not
        # give the fixed text (the text after a compaction with step 2 on `context-print resume`).
        """Scenario A subagent is compacted: an input with `agent_id` gives no text."""
        root = self.checkout("repo", SWITCH_ON)
        for mode, make, text in (("pre", pre_input, PRE_TEXT),
                                 ("start", start_input, START_TEXT)):
            with self.subTest(mode=mode):
                self.assert_silent(run_hook(mode, make(root, agent_id=AGENT_ID), root))
                self.assert_prints(run_hook(mode, make(root), root), text)

    def test_the_input_is_no_json(self):
        # Scenario: The input is no JSON
        # Fails when: an input that is no JSON gives an exit code other than 0 or an output, or the
        # JSON does not give the fixed text (step 2 on `context-print resume`).
        """Scenario The input is no JSON: exit code 0 and no output; the JSON gives the text."""
        root = self.checkout("repo", SWITCH_ON)
        for mode, make, text in (("pre", pre_input, PRE_TEXT),
                                 ("start", start_input, START_TEXT)):
            with self.subTest(mode=mode):
                self.assert_silent(run_hook(mode, "this is no JSON {", root))
                self.assert_prints(run_hook(mode, make(root), root), text)


RECORD = REPO_ROOT / "skills" / "context" / "context-record.py"

# The summary of a compaction, as Claude Code gives it in `compact_summary`.
SUMMARY = """\
## Session state
- Run folder: the run of the build of compaction-hooks
- Next action: write the tests of S4 (déjà vu)"""
SECOND_SUMMARY = """\
## Session state
- Next action: run the tests of S4"""
OTHER_SESSION = "9c8b7a6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d"

# The name of a saved file: the time in UTC as 20261207T210728Z, then the trigger
# (design.md, "The saved file"). A counter, in a form the design leaves open, may follow.
TIME_FORM = "%Y%m%dT%H%M%SZ"
SAVED_NAME = re.compile(r"^(\d{8}T\d{6}Z)-(manual|auto)\.md$")


def post_input(cwd, trigger="auto", summary=SUMMARY, **extra):
    """The input of the hook after a compaction."""
    payload = {
        "session_id": SESSION_ID,
        "transcript_path": str(Path(cwd) / "transcript.jsonl"),
        "cwd": str(cwd),
        "hook_event_name": "PostCompact",
        "trigger": trigger,
        "compact_summary": summary,
    }
    payload.update(extra)
    return payload


def utc_now():
    return datetime.now(timezone.utc).replace(microsecond=0)


class SavedSummaryCase(CheckoutCase):
    """A test of the mode `post`, with a temporary home folder that holds the run folders.

    The log of a run folder is written by `context-record add event`, with the id of the
    session in `--session` and its clock held still by CONTEXT_NOW.
    """

    def setUp(self):
        super().setUp()
        self.home = self.tmp / "home"
        self.home.mkdir()

    def env(self):
        env = git_env()
        env["HOME"] = str(self.home)
        return env

    def runs_of(self, root):
        """`<home>/.i2c/runs/<project>/` of skills/grilling/RUN.md, Find the run folder.

        `<project>` is the full path of the primary checkout, as git prints it (resolved,
        since a temporary folder can stand behind a link), with each `/` turned into `-`.
        """
        project = str(Path(root).resolve()).replace("/", "-")
        return self.home / ".i2c" / "runs" / project

    def event(self, run_dir, at, session):
        """Append an `event` started of the step build to the log of `run_dir`, at `at`, with
        `session` in its field `session` (none with `session` None)."""
        env = self.env()
        env["CONTEXT_NOW"] = at
        args = ["add", "event", "--run", str(run_dir), "--kind", "started", "--step", "build"]
        if session is not None:
            args += ["--session", session]
        done = subprocess.run(
            [sys.executable, str(RECORD), *args],
            capture_output=True, text=True, env=env, cwd=str(self.tmp), timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def run_folder(self, root, name, at="2026-12-07T10:00:00Z", session=SESSION_ID):
        """A run of the project of `root` whose log holds one event of `session`."""
        run_dir = self.runs_of(root) / name
        run_dir.mkdir(parents=True)
        self.event(run_dir, at, session)
        return run_dir

    def commit_all(self, root):
        """Commit every file of a checkout, so that `git status` shows a clean tree."""
        for args in (["add", "-A"],
                     ["-c", "user.name=Test", "-c", "user.email=test.invalid",
                      "commit", "-q", "-m", "set up"]):
            subprocess.run(["git", "-C", str(root), *args], env=git_env(), check=True,
                           capture_output=True)

    def post(self, payload, cwd):
        """Run the hook after a compaction, with the temporary home folder and umask 0.

        With umask 0 a file made with the default rights is open to every user, so a
        test of the rights sees whether the hook sets them.
        """
        text = payload if isinstance(payload, str) else json.dumps(payload)
        return subprocess.run(
            [sys.executable, str(HOOK), "post"],
            input=text, capture_output=True, text=True, cwd=cwd, env=self.env(),
            timeout=60, umask=0)

    def saved(self, run_dir):
        """The saved files of a run folder, by name."""
        folder = run_dir / "compactions"
        if not folder.is_dir():
            return {}
        return {path.name: path.read_text(encoding="utf-8").rstrip("\n")
                for path in sorted(folder.iterdir())}

    def files(self):
        """Every file under the temporary folder, home and checkouts, with its bytes."""
        return {str(path.relative_to(self.tmp)): path.read_bytes()
                for path in sorted(self.tmp.rglob("*")) if path.is_file()
                and ".git" not in path.relative_to(self.tmp).parts}

    def assert_saves(self, result, run_dir, summary=SUMMARY):
        """The hook ended with 0 and `run_dir` holds one saved file, with `summary`."""
        self.assertEqual(result.returncode, 0, code_message(result))
        self.assertEqual(list(self.saved(run_dir).values()), [summary.rstrip("\n")],
                         "the compactions folder of %s" % run_dir.name)

    def assert_writes_nothing(self, before, result):
        """The hook ended with 0, printed nothing, and no file is new or changed."""
        self.assertEqual(result.returncode, 0, code_message(result))
        self.assertEqual(result.stdout, "")
        self.assertEqual(self.files(), before)


class SavedSummaryTest(SavedSummaryCase):
    """Requirement Each summary of a run is saved in its run folder."""

    def test_the_trigger_manual_is_in_the_name(self):
        # Scenario: A session of a run is compacted
        # Fails when: the run whose log holds an event of the session gets no file, or its name does
        # not hold the time in UTC and the trigger `manual`.
        """Scenario A session of a run is compacted: the trigger `manual` names the file."""
        root = self.checkout("repo", SWITCH_ON)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        self.assert_saves(self.post(post_input(root, trigger="manual"), root), run_dir)
        (name,) = self.saved(run_dir)
        match = SAVED_NAME.match(name)
        self.assertIsNotNone(match, "the name %r is not <time in UTC>-manual.md" % name)
        self.assertEqual(match.group(2), "manual")

    def test_a_session_in_a_linked_worktree(self):
        # Scenario: A session of a run is compacted
        # Fails when: from a linked worktree, the run whose log, in the run folders of the primary
        # checkout, holds an event of the session gets no file with the summary.
        """Scenario A session of a run is compacted: in a linked worktree, the run folder of
        the project is the one of the primary checkout (RUN.md, Find the run folder)."""
        root = self.checkout("repo", SWITCH_ON)
        self.commit_all(root)
        worktree = self.tmp / "worktree"
        subprocess.run(["git", "-C", str(root), "worktree", "add", "-q", "-b", "work",
                        str(worktree)], env=git_env(), check=True, capture_output=True)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        sub = worktree / "docs"
        sub.mkdir()
        self.assert_saves(self.post(post_input(sub), sub), run_dir)

    def test_a_saved_file_is_never_written_over(self):
        # Scenario: Two compactions of one session
        # Fails when: a saved file of the same name is written over or removed, or the run found by
        # its log does not get one new file with the summary.
        """Scenario Two compactions of one session: a file of the same name stays as it is.

        The compactions folder holds a file for each second of the next minute, so the
        name of the new file is taken; the hook adds a counter and writes over none.
        """
        root = self.checkout("repo", SWITCH_ON)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        folder = run_dir / "compactions"
        folder.mkdir(mode=0o700)
        start = utc_now()
        taken = {}
        for second in range(60):
            name = "%s-auto.md" % (start + timedelta(seconds=second)).strftime(TIME_FORM)
            (folder / name).write_text("an earlier summary %d" % second, encoding="utf-8")
            taken[name] = "an earlier summary %d" % second
        result = self.post(post_input(root), root)
        self.assertEqual(result.returncode, 0, code_message(result))
        saved = self.saved(run_dir)
        self.assertEqual({name: saved.get(name) for name in taken}, taken)
        new = {name: text for name, text in saved.items() if name not in taken}
        self.assertEqual(list(new.values()), [SUMMARY], "the new files: %s" % sorted(new))

    def test_the_later_event_of_the_session_counts(self):
        # Scenario: Several runs name the session
        # Fails when: a later event of another session in a log picks its run, so the file does not
        # go to the run whose event of the session is the later one.
        """Scenario Several runs name the session: an event of another session does not count.

        The first run holds the event of the session at 10:00 and a later event of another
        session; the second run holds the event of the session at 11:00.
        """
        root = self.checkout("repo", SWITCH_ON)
        first = self.run_folder(root, "a-first", at="2026-12-07T10:00:00Z")
        self.event(first, "2026-12-07T12:00:00Z", OTHER_SESSION)
        second = self.run_folder(root, "b-second", at="2026-12-07T11:00:00Z")
        self.assert_saves(self.post(post_input(root), root), second)
        self.assertEqual(self.saved(first), {})


class PrivateSummaryTest(SavedSummaryCase):
    """Requirement A saved summary is private."""

    def test_the_rights_of_a_saved_file(self):
        # Scenario: The rights of a saved file
        # Fails when: the saved file or the compactions folder of the run found by its log gives the
        # group or others a right, or the person cannot read it.
        """Scenario The rights of a saved file: neither the group nor others have a right.

        The hook runs with umask 0; the compactions folder gets the same rights (design.md,
        "The saved file").
        """
        root = self.checkout("repo", SWITCH_ON)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        self.assert_saves(self.post(post_input(root), root), run_dir)
        (name,) = self.saved(run_dir)
        for path in (run_dir / "compactions" / name, run_dir / "compactions"):
            with self.subTest(path=path.name):
                mode = stat.S_IMODE(path.stat().st_mode)
                self.assertEqual(mode & 0o077, 0, "%s has the rights %o" % (path.name, mode))
                self.assertTrue(mode & stat.S_IRUSR, "the person cannot read %s" % path.name)

    def test_the_checkout_stays_clean(self):
        # Scenario: The checkout stays clean
        # Fails when: a file of the checkout is new or changed after the summary is saved in the run
        # found by its log, or the run gets no file.
        """Scenario The checkout stays clean: no file of the checkout is new or changed."""
        root = self.checkout("repo", SWITCH_ON)
        self.commit_all(root)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        before = {str(path.relative_to(root)): path.read_bytes()
                  for path in sorted(root.rglob("*"))
                  if path.is_file() and ".git" not in path.relative_to(root).parts}
        self.assert_saves(self.post(post_input(root), root), run_dir)
        after = {str(path.relative_to(root)): path.read_bytes()
                 for path in sorted(root.rglob("*"))
                 if path.is_file() and ".git" not in path.relative_to(root).parts}
        self.assertEqual(after, before)
        status = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--ignored",
                                 "--untracked-files=all"], env=git_env(), capture_output=True,
                                text=True, check=True)
        self.assertEqual(status.stdout, "")


class SavedSummarySilenceTest(SavedSummaryCase):
    """The switch, a checkout that is not set up, a subagent, and a folder that cannot be written.

    Each test runs the same input again where the hook saves, and expects the file there:
    a script that never writes cannot pass it.
    """

    def test_no_summary_is_saved_with_the_switch_off(self):
        # Scenario: No summary is saved with the switch off
        # Fails when: with `off` a file is written or printed, or with `on` the run found by its log
        # gets no file with the summary.
        """Scenario No summary is saved with the switch off; with `on` the file is written."""
        root = self.checkout("repo", SWITCH_OFF)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        before = self.files()
        self.assert_writes_nothing(before, self.post(post_input(root), root))
        shutil.copyfile(SWITCH_ON, root / "i2c.yaml")
        self.assert_saves(self.post(post_input(root), root), run_dir)

    def test_no_summary_is_saved_with_the_switch_off_in_the_workspace_file(self):
        # Scenario: No summary is saved with the switch off
        # Fails when: with `off` in the workspace file a file is written, or with no workspace file
        # the run found by its log gets no file with the summary.
        """Scenario No summary is saved with the switch off, with `off` in the workspace file
        and no key in the repo file; with no workspace file the file is written."""
        root = self.checkout("ws/repo", KEY_ABSENT)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        workspace = self.tmp / "ws" / "i2c.yaml"
        workspace.write_text(workspace_file_text(SWITCH_OFF_LINE), encoding="utf-8")
        before = self.files()
        self.assert_writes_nothing(before, self.post(post_input(root), root))
        workspace.unlink()
        self.assert_saves(self.post(post_input(root), root), run_dir)

    def test_no_summary_is_saved_in_a_checkout_that_is_not_set_up(self):
        # Scenario: No summary is saved in a checkout that is not set up
        # Fails when: with no i2c.yaml a file is written, or with one the run found by its log gets
        # no file with the summary.
        """Scenario No summary is saved in a checkout that is not set up; with i2c.yaml it is."""
        root = self.checkout("repo")
        run_dir = self.run_folder(root, "build-compaction-hooks")
        before = self.files()
        self.assert_writes_nothing(before, self.post(post_input(root), root))
        shutil.copyfile(KEY_ABSENT, root / "i2c.yaml")
        self.assert_saves(self.post(post_input(root), root), run_dir)

    def test_no_summary_is_saved_for_a_subagent(self):
        # Scenario: No summary is saved for a subagent
        # Fails when: an input with `agent_id` writes a file, or the same input without it does not
        # save the summary in the run found by its log.
        """Scenario No summary is saved for a subagent: an input with `agent_id` writes nothing."""
        root = self.checkout("repo", SWITCH_ON)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        before = self.files()
        self.assert_writes_nothing(before, self.post(post_input(root, agent_id=AGENT_ID), root))
        self.assert_saves(self.post(post_input(root), root), run_dir)

    def test_the_summary_cannot_be_written(self):
        # Scenario: The summary cannot be written
        # Fails when: with no write right the hook ends with a code other than 0, prints, writes to
        # standard error or writes a file, or with the right back the run found by its log gets no
        # file.
        """Scenario The summary cannot be written: exit code 0, no output, nothing written.

        The run folder holds no write right for the person. The control: with the right
        back, the same input saves the file.
        """
        if os.geteuid() == 0:
            self.skipTest("root writes into a folder with no write right")
        root = self.checkout("repo", SWITCH_ON)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        run_dir.chmod(0o500)
        self.addCleanup(run_dir.chmod, 0o700)
        before = self.files()
        result = self.post(post_input(root), root)
        self.assert_writes_nothing(before, result)
        self.assertEqual(result.stderr, "")
        run_dir.chmod(0o700)
        self.assert_saves(self.post(post_input(root), root), run_dir)

    def test_the_input_is_no_json(self):
        # Scenario: The input is no JSON
        # Fails when: an input that is no JSON in the mode `post` ends with a code other than 0,
        # prints or writes a file, or a valid input does not save the summary in the run found by
        # its log.
        """Scenario The input is no JSON: the mode `post` ends with 0, prints nothing, saves nothing.

        The control: the same run with a valid input saves the file.
        """
        root = self.checkout("repo", SWITCH_ON)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        before = self.files()
        self.assert_writes_nothing(before, self.post("this is no JSON {", root))
        self.assert_saves(self.post(post_input(root), root), run_dir)


# The time that each call of the slow `git` takes, in seconds. The mode `post` in a primary
# checkout makes three calls of `git` today: 4 seconds each stays under the limit of
# 5 seconds that the script gives a call alone, and the three together pass the 10 seconds
# that the hook config gives the hook.
GIT_DELAY = 4

# A `git` that waits GIT_DELAY seconds and then runs the real `git` with the same arguments.
SLOW_GIT = """\
#!%(python)s
import os, sys, time
time.sleep(%(delay)d)
os.execv(%(git)r, [%(git)r] + sys.argv[1:])
"""


class TimeLimitTest(SavedSummaryCase):
    """Requirement A hook never stops a compaction: the time limit of the hook config."""

    def test_git_is_slow(self):
        # Scenario: git is slow
        # Fails when: with a slow `git` the hook after a compaction, on a run whose log names the
        # session, runs past the time limit of the hook config, ends with a code other than 0 or
        # prints.
        """Scenario git is slow: the hook after a compaction ends before its time limit.

        A `git` that takes GIT_DELAY seconds a call stands first in the PATH of the hook.
        The test asserts neither that the summary is saved nor that it is not.
        """
        config = json.loads(HOOK_CONFIG.read_text(encoding="utf-8"))
        (entry,) = [entry for group in hook_entries(config, "PostCompact")
                    for entry in group.get("hooks", [])]
        limit = entry["timeout"]
        root = self.checkout("repo", SWITCH_ON)
        self.run_folder(root, "build-compaction-hooks")
        real_git = shutil.which("git")
        self.assertIsNotNone(real_git, "git is not on the PATH")
        slow = self.tmp / "slow-bin"
        slow.mkdir()
        (slow / "git").write_text(SLOW_GIT % {"python": sys.executable, "delay": GIT_DELAY,
                                              "git": real_git}, encoding="utf-8")
        (slow / "git").chmod(0o755)
        env = self.env()
        env["PATH"] = str(slow) + os.pathsep + env.get("PATH", "")
        start = time.monotonic()
        result = subprocess.run(
            [sys.executable, str(HOOK), "post"], input=json.dumps(post_input(root)),
            capture_output=True, text=True, cwd=root, env=env, timeout=60)
        elapsed = time.monotonic() - start
        self.assertEqual(result.returncode, 0, code_message(result))
        self.assertEqual(result.stdout, "")
        self.assertLess(elapsed, limit, "the hook ran %.1f s, the hook config gives it %s s"
                        % (elapsed, limit))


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
        """Scenario The hooks of the two texts are in the config: one PreCompact hook of the texts.

        PreCompact also holds the `compact` hook of context-capture (change context-capture, "The five
        events are registered"), so the test counts the hooks that run hooks/compaction.py.
        """
        groups = hook_entries(self.read_config(), "PreCompact")
        found = [(group, entry) for group in groups for entry in group.get("hooks", [])
                 if "hooks/compaction.py" in entry.get("command", "")]
        self.assertEqual(len(found), 1, "PreCompact holds %d hooks of the texts" % len(found))
        group, entry = found[0]
        self.assertNotIn("matcher", group)
        self.assertEqual(entry, {"type": "command", "command": command_of("pre"),
                                 "timeout": 10})

    def test_the_hook_at_the_start_of_a_session_is_in_the_config(self):
        """Scenario The hooks of the two texts are in the config: one SessionStart hook, `compact`."""
        groups = hook_entries(self.read_config(), "SessionStart")
        entries = [entry for group in groups for entry in group.get("hooks", [])]
        self.assertEqual(len(entries), 1, "SessionStart holds %d hooks" % len(entries))
        self.assertEqual(groups[0].get("matcher"), "compact")
        self.assertEqual(entries[0], {"type": "command", "command": command_of("start"),
                                      "timeout": 10})

    def test_the_hook_after_a_compaction_is_in_the_config(self):
        """Scenario The hook of the saved summary is in the config: one PostCompact hook."""
        groups = hook_entries(self.read_config(), "PostCompact")
        entries = [entry for group in groups for entry in group.get("hooks", [])]
        self.assertEqual(len(entries), 1, "PostCompact holds %d hooks" % len(entries))
        self.assertNotIn("matcher", groups[0])
        self.assertEqual(entries[0], {"type": "command", "command": command_of("post"),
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
