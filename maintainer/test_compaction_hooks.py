"""Tests for hooks/compaction.py and the hook config of the plugin, slices S3 and S4 of
compaction-hooks.

Each test of a mode runs `hooks/compaction.py pre`, `start` or `post` as a command, with the
input that Claude Code gives a hook as JSON on standard input, in a temporary git checkout.
The expected texts are the two texts of the design of the change, word for word ("The two
texts are fixed"); the checkouts copy an i2c.yaml of maintainer/fixtures/check_config/.
A test of the mode `post` gives the command a temporary home folder through HOME, and
writes the run files there with the ledger tool.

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


LEDGER = REPO_ROOT / "skills" / "ledger" / "ledger.py"

# The summary of a compaction, as Claude Code gives it in `compact_summary`.
SUMMARY = """\
## Session state
- Run folder: the run of the build of compaction-hooks
- Next action: write the tests of S4 (déjà vu)"""
SECOND_SUMMARY = """\
## Session state
- Next action: run the tests of S4"""
OTHER_SESSION = "9c8b7a6d-5e4f-4a3b-8c2d-1e0f9a8b7c6d"

# A run file in the form the ledger tool wrote before the session field.
OLD_RUN = (
    'name: "upload-retries"\n'
    "created: 2026-12-06T12:00:00Z\n"
    "events:\n"
    "  - at: 2026-12-06T12:00:00Z\n"
    "    step: build\n"
    "    event: started\n"
    "    note: null\n"
)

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

    The run files are written by the ledger tool (`ledger.py event`), with the id of the
    session in CLAUDE_CODE_SESSION_ID and its clock held still by LEDGER_NOW.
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
        """Append an event to the run file of `run_dir` with the ledger tool."""
        env = self.env()
        env["LEDGER_NOW"] = at
        if session is not None:
            env["CLAUDE_CODE_SESSION_ID"] = session
        done = subprocess.run(
            [sys.executable, str(LEDGER), "event", "--run", str(run_dir),
             "--step", "build", "--event", "started"],
            capture_output=True, text=True, env=env, timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def run_folder(self, root, name, at="2026-12-07T10:00:00Z", session=SESSION_ID):
        """A run of the project of `root` whose run file holds one event of `session`."""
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

    def test_a_session_of_a_run_is_compacted(self):
        """Scenario A session of a run is compacted: one file, the summary, the time and `auto`."""
        root = self.checkout("repo", SWITCH_ON)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        start = utc_now()
        result = self.post(post_input(root, trigger="auto"), root)
        end = utc_now()
        self.assert_saves(result, run_dir)
        (name,) = self.saved(run_dir)
        match = SAVED_NAME.match(name)
        self.assertIsNotNone(match, "the name %r is not <time in UTC>-auto.md" % name)
        self.assertEqual(match.group(2), "auto")
        at = datetime.strptime(match.group(1), TIME_FORM).replace(tzinfo=timezone.utc)
        self.assertTrue(start <= at <= end, "%s is not the time of the run in UTC" % name)

    def test_the_trigger_manual_is_in_the_name(self):
        """Scenario A session of a run is compacted: the trigger `manual` names the file."""
        root = self.checkout("repo", SWITCH_ON)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        self.assert_saves(self.post(post_input(root, trigger="manual"), root), run_dir)
        (name,) = self.saved(run_dir)
        match = SAVED_NAME.match(name)
        self.assertIsNotNone(match, "the name %r is not <time in UTC>-manual.md" % name)
        self.assertEqual(match.group(2), "manual")

    def test_a_session_in_a_linked_worktree(self):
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

    def test_two_compactions_of_one_session(self):
        """Scenario Two compactions of one session: two files, each with its summary."""
        root = self.checkout("repo", SWITCH_ON)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        first = self.post(post_input(root, summary=SUMMARY), root)
        second = self.post(post_input(root, summary=SECOND_SUMMARY), root)
        self.assertEqual(first.returncode, 0, code_message(first))
        self.assertEqual(second.returncode, 0, code_message(second))
        saved = self.saved(run_dir)
        self.assertEqual(sorted(saved.values()), sorted([SUMMARY, SECOND_SUMMARY]))
        for name in saved:
            with self.subTest(name=name):
                self.assertRegex(name, r"^\d{8}T\d{6}Z")
                self.assertIn("auto", name)

    def test_a_saved_file_is_never_written_over(self):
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

    def test_several_runs_name_the_session(self):
        """Scenario Several runs name the session: the run with the later event gets the file.

        Each round makes three runs in the same order, and gives the later event to another
        of them, so neither the order of the names or folders nor the time of the files
        picks it.
        """
        names = ("run-a", "run-b", "run-c")
        for index, later_name in enumerate(names):
            with self.subTest(later=later_name):
                root = self.checkout("repo-%d" % index, SWITCH_ON)
                runs = {name: self.run_folder(root, name, at="2026-12-07T11:00:00Z"
                                              if name == later_name else "2026-12-07T10:00:00Z")
                        for name in names}
                self.assert_saves(self.post(post_input(root), root), runs[later_name])
                for name in names:
                    if name != later_name:
                        self.assertEqual(self.saved(runs[name]), {}, name)

    def test_the_later_event_of_the_session_counts(self):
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

    def test_a_session_with_no_run(self):
        """Scenario A session with no run: no file is written.

        A run of the project names another session, and a run of another project names the
        session. The control: a run of the project that names the session gets the file.
        """
        root = self.checkout("repo", SWITCH_ON)
        other = self.checkout("other", SWITCH_ON)
        self.run_folder(root, "build-other-session", session=OTHER_SESSION)
        self.run_folder(other, "build-of-another-project")
        before = self.files()
        self.assert_writes_nothing(before, self.post(post_input(root), root))
        run_dir = self.run_folder(root, "build-compaction-hooks")
        self.assert_saves(self.post(post_input(root), root), run_dir)

    def test_a_run_from_before_the_session_field(self):
        """Scenario A run from before the session field: no file in that run folder.

        The tool now writes `session` in each event, so the run file of the form from before
        the field is written by hand. The control: once the tool appends an event of the
        session to it, the hook saves the summary there.
        """
        root = self.checkout("repo", SWITCH_ON)
        run_dir = self.runs_of(root) / "upload-retries"
        run_dir.mkdir(parents=True)
        (run_dir / "run.yaml").write_text(OLD_RUN, encoding="utf-8")
        before = self.files()
        self.assert_writes_nothing(before, self.post(post_input(root), root))
        self.event(run_dir, "2026-12-07T10:00:00Z", SESSION_ID)
        self.assert_saves(self.post(post_input(root), root), run_dir)


class PrivateSummaryTest(SavedSummaryCase):
    """Requirement A saved summary is private."""

    def test_the_rights_of_a_saved_file(self):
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
        """Scenario No summary is saved with the switch off; with `on` the file is written."""
        root = self.checkout("repo", SWITCH_OFF)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        before = self.files()
        self.assert_writes_nothing(before, self.post(post_input(root), root))
        shutil.copyfile(SWITCH_ON, root / "i2c.yaml")
        self.assert_saves(self.post(post_input(root), root), run_dir)

    def test_no_summary_is_saved_in_a_checkout_that_is_not_set_up(self):
        """Scenario No summary is saved in a checkout that is not set up; with i2c.yaml it is."""
        root = self.checkout("repo")
        run_dir = self.run_folder(root, "build-compaction-hooks")
        before = self.files()
        self.assert_writes_nothing(before, self.post(post_input(root), root))
        shutil.copyfile(KEY_ABSENT, root / "i2c.yaml")
        self.assert_saves(self.post(post_input(root), root), run_dir)

    def test_no_summary_is_saved_for_a_subagent(self):
        """Scenario No summary is saved for a subagent: an input with `agent_id` writes nothing."""
        root = self.checkout("repo", SWITCH_ON)
        run_dir = self.run_folder(root, "build-compaction-hooks")
        before = self.files()
        self.assert_writes_nothing(before, self.post(post_input(root, agent_id=AGENT_ID), root))
        self.assert_saves(self.post(post_input(root), root), run_dir)

    def test_the_summary_cannot_be_written(self):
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
