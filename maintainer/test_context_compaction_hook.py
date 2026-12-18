"""Tests of hooks/compaction.py on run folders that hold a log (slice S1 of context-reconcile).

Expected values come from the delta spec compaction-hooks of the change: the text after a
compaction names `context-print resume`, and the hook after a compaction saves the summary in the
run folder whose log holds the newest `event` that names the session.

Each test runs `hooks/compaction.py start` or `post` as a command, with the hook JSON of
maintainer/fixtures/context/compaction/ on standard input (its `cwd` filled in with a scratch git
checkout), and HOME set to a temporary folder that holds the run folders. The events of a log are
written with `context-record add event`, its clock held still by CONTEXT_NOW. No variable of the
caller's session or of git reaches a command.

A test of a silence also runs the input where the hook acts, and expects the saved file there: a
hook that never writes cannot pass it.

Assumption: the text after a compaction names no `run.yaml`, since `context-print resume` takes its
place (task 1.5: "in place of reading run.yaml and the ledger").
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOOK = ROOT / "hooks" / "compaction.py"
RECORD = ROOT / "skills" / "context" / "context-record.py"
FIXTURES = ROOT / "maintainer" / "fixtures" / "context" / "compaction"
SWITCH_ON = ROOT / "maintainer" / "fixtures" / "check_config" / "compaction_hooks_stated_on" / "i2c.yaml"

TITLE = "build heron-count S1"
OTHER_SESSION = "8a7b6c5d-4e3f-4a2b-9c1d-0e9f8a7b6c5d"
SECOND_SUMMARY = "## Session state\n- Next action: run the tests of the frog count"
# The name of a saved file: the time in UTC, then the trigger; a counter may follow.
TIME_FORM = "%Y%m%dT%H%M%SZ"
SAVED_NAME = re.compile(r"^(\d{8}T\d{6}Z)-(manual|auto)(-\d+)?\.md$")


def fixture(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


SESSION = fixture("post.json")["session_id"]
SUMMARY = fixture("post.json")["compact_summary"]


def git_env():
    """No `GIT_*` or `CLAUDE_*` variable of the caller, and no git config of the user."""
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("GIT_", "CLAUDE_")) and key != "CONTEXT_NOW"}
    env.update({"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})
    return env


def message(done):
    return "exit %d\nstdout: %s\nstderr: %s" % (done.returncode, done.stdout, done.stderr)


def utc_now():
    return datetime.now(timezone.utc).replace(microsecond=0)


class HookCase(unittest.TestCase):
    """A scratch home and scratch git checkouts."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="context-compaction-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.tmp / "home"
        self.home.mkdir()

    def env(self):
        env = git_env()
        env["HOME"] = str(self.home)
        env["PLANNOTATOR_DATA_DIR"] = str(self.tmp / "no-plannotator")
        return env

    def checkout(self, name):
        root = self.tmp / name
        root.mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(root)], env=git_env(), check=True,
                       capture_output=True)
        shutil.copyfile(SWITCH_ON, root / "i2c.yaml")
        return root

    def runs_of(self, root):
        """`<home>/.i2c/runs/<project>/`: the path of the checkout with each `/` turned into `-`."""
        return self.home / ".i2c" / "runs" / str(Path(root).resolve()).replace("/", "-")

    def event(self, run_dir, at, session):
        """Append an `event` started of the step build to the log of `run_dir`."""
        env = self.env()
        env["CONTEXT_NOW"] = at
        args = ["add", "event", "--run", str(run_dir), "--kind", "started", "--step", "build"]
        if session is not None:
            args += ["--session", session]
        done = subprocess.run([sys.executable, str(RECORD), *args], capture_output=True,
                              text=True, env=env, cwd=str(self.tmp), timeout=60)
        self.assertEqual(done.returncode, 0, message(done))

    def run_folder(self, root, name, at="2026-12-07T10:00:00Z", session=SESSION):
        """A run of the project of `root` whose log holds one event of `session`."""
        run_dir = self.runs_of(root) / name
        run_dir.mkdir(parents=True)
        self.event(run_dir, at, session)
        return run_dir

    def hook(self, mode, payload, cwd):
        return subprocess.run([sys.executable, str(HOOK), mode], input=json.dumps(payload),
                              capture_output=True, text=True, cwd=str(cwd), env=self.env(),
                              timeout=60)

    def start(self, root, **extra):
        payload = fixture("start.json")
        payload.update({"cwd": str(root), **extra})
        return self.hook("start", payload, root)

    def post(self, root, **extra):
        payload = fixture("post.json")
        payload.update({"cwd": str(root), **extra})
        return self.hook("post", payload, root)

    def saved(self, run_dir):
        folder = run_dir / "compactions"
        if not folder.is_dir():
            return {}
        return {path.name: path.read_text(encoding="utf-8").rstrip("\n")
                for path in sorted(folder.iterdir())}

    def files(self):
        return {str(path.relative_to(self.tmp)): path.read_bytes()
                for path in sorted(self.tmp.rglob("*"))
                if path.is_file() and ".git" not in path.relative_to(self.tmp).parts}

    def assert_saves(self, done, run_dir, summary=SUMMARY):
        self.assertEqual(done.returncode, 0, message(done))
        self.assertEqual(list(self.saved(run_dir).values()), [summary],
                         "the compactions folder of %s" % run_dir.name)

    def assert_writes_nothing(self, before, done):
        self.assertEqual(done.returncode, 0, message(done))
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.files(), before)


class StartTextTest(HookCase):
    """Requirement The agent is told what to read again after a compaction."""

    def test_the_text_after_a_compaction(self):
        """Scenario: The text after a compaction
        Fails when: the text names no `Session state`, no `context-print resume` or no Inbox
        thread, still names `run.yaml`, or does not end by telling the agent to continue with the
        next action that `Session state` names.
        """
        root = self.checkout("repo")
        done = self.start(root)
        self.assertEqual(done.returncode, 0, message(done))
        for name in ("Session state", "context-print resume", "Inbox thread"):
            with self.subTest(name=name):
                self.assertIn(name, done.stdout)
        self.assertNotIn("run.yaml", done.stdout)
        last = done.stdout.strip().splitlines()[-1] if done.stdout.strip() else ""
        self.assertIn("continue with the next action", last)
        self.assertIn("Session state", last)

    def test_a_worker_loads_its_rules_first(self):
        """Scenario: A worker loads its rules first (guard, delivered early)
        Fails when: no line of the text names `idea-to-code:worker` and `idea-to-code:inbox` as
        the skills that a worker loads first.
        """
        root = self.checkout("repo")
        done = self.start(root)
        self.assertEqual(done.returncode, 0, message(done))
        self.assertTrue(
            any(re.search(r"\b[Ww]orker\b(?!:)", line.replace("idea-to-code:worker", ""))
                and "idea-to-code:worker" in line and "idea-to-code:inbox" in line
                and "first" in line for line in done.stdout.splitlines()),
            done.stdout)

    def test_the_session_has_a_name(self):
        """Scenario: The session has a name (guard, delivered early)
        Fails when: the last line of the text does not name the title of the session.
        """
        root = self.checkout("repo")
        done = self.start(root, session_title=TITLE)
        self.assertEqual(done.returncode, 0, message(done))
        self.assertIn(TITLE, done.stdout.strip().splitlines()[-1])

    def test_the_session_has_no_name(self):
        """Scenario: The session has no name (guard, delivered early)
        Fails when: with no title in the input, the text holds a line that names a session: a
        line that the text with a title holds in place of its last line.
        """
        root = self.checkout("repo")
        named = self.start(root, session_title=TITLE)
        unnamed = self.start(root)
        self.assertEqual(unnamed.returncode, 0, message(unnamed))
        self.assertTrue(named.stdout.strip(), message(named))
        self.assertEqual(unnamed.stdout.strip().splitlines(),
                         named.stdout.strip().splitlines()[:-1])


class SavedSummaryTest(HookCase):
    """Requirement Each summary of a run is saved in its run folder."""

    def test_a_session_of_a_run_is_compacted(self):
        """Scenario: A session of a run is compacted
        Fails when: the run whose log holds an event of the session gets no new file in
        `compactions`, a file with another text, or a name without the time in UTC and `auto`.
        """
        root = self.checkout("repo")
        run_dir = self.run_folder(root, "heron-count")
        begin = utc_now()
        done = self.post(root, trigger="auto")
        end = utc_now()
        self.assert_saves(done, run_dir)
        (name,) = self.saved(run_dir)
        match = SAVED_NAME.match(name)
        self.assertIsNotNone(match, "the name %r is not <time in UTC>-auto.md" % name)
        self.assertEqual(match.group(2), "auto")
        at = datetime.strptime(match.group(1), TIME_FORM).replace(tzinfo=timezone.utc)
        self.assertTrue(begin <= at <= end, "%s is not the time of the run in UTC" % name)

    def test_two_compactions_of_one_session(self):
        """Scenario: Two compactions of one session
        Fails when: two runs of the hook for one session leave other than two files in the
        `compactions` folder of the run found by its log.
        """
        root = self.checkout("repo")
        run_dir = self.run_folder(root, "heron-count")
        first = self.post(root)
        second = self.post(root, compact_summary=SECOND_SUMMARY)
        self.assertEqual(first.returncode, 0, message(first))
        self.assertEqual(second.returncode, 0, message(second))
        self.assertEqual(sorted(self.saved(run_dir).values()), sorted([SUMMARY, SECOND_SUMMARY]))

    def test_several_runs_name_the_session(self):
        """Scenario: Several runs name the session
        Fails when: of several runs whose logs hold an event of the session, the file goes to
        another run than the one whose event of the session is the later one. Each round gives
        the later event to another run, so the order of the names does not pick it.
        """
        names = ("run-a", "run-b", "run-c")
        for index, later in enumerate(names):
            with self.subTest(later=later):
                root = self.checkout("repo-%d" % index)
                runs = {name: self.run_folder(root, name, at="2026-12-07T11:00:00Z"
                                              if name == later else "2026-12-07T10:00:00Z")
                        for name in names}
                self.assert_saves(self.post(root), runs[later])
                for name in names:
                    if name != later:
                        self.assertEqual(self.saved(runs[name]), {}, name)

    def test_a_session_with_no_run(self):
        """Scenario: A session with no run
        Fails when: a file is written while no log of the project holds an event of the session:
        a log of the project names another session, a log of another project names the session,
        and a run folder of the project holds only an old run file that names the session.
        The control: once a log of the project names the session, the file is saved there.
        """
        root = self.checkout("repo")
        other = self.checkout("other")
        self.run_folder(root, "of-another-session", session=OTHER_SESSION)
        self.run_folder(other, "of-another-project")
        old = self.runs_of(root) / "old-run-file"
        old.mkdir(parents=True)
        (old / "run.yaml").write_text(
            'name: "old-run-file"\ncreated: 2026-12-07T09:00:00Z\nevents:\n'
            "  - at: 2026-12-07T09:00:00Z\n    step: build\n    event: started\n"
            '    note: null\n    session: "%s"\n' % SESSION, encoding="utf-8")
        before = self.files()
        self.assert_writes_nothing(before, self.post(root))
        run_dir = self.run_folder(root, "heron-count")
        self.assert_saves(self.post(root), run_dir)

    def test_a_run_from_before_the_session_field(self):
        """Scenario: A run from before the session field
        Fails when: a file is written into a run folder whose `event` records hold no session.
        The control: once an event of the session is appended to its log, the file is saved there.
        """
        root = self.checkout("repo")
        run_dir = self.run_folder(root, "before-the-field", session=None)
        before = self.files()
        self.assert_writes_nothing(before, self.post(root))
        self.event(run_dir, "2026-12-07T11:00:00Z", SESSION)
        self.assert_saves(self.post(root), run_dir)


if __name__ == "__main__":
    unittest.main()
