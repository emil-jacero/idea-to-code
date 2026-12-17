"""Tests of skills/context/context-convert.py (slice S1 of context-reconcile), run as a subprocess.

Expected values come from the delta spec context-convert of the change and from the map of the
converter in docs/design/context-system.md ("The converter: context-convert"). The converter runs
on a scratch copy of a fixture run folder, maintainer/fixtures/context/convert/small/: a
`questions.yaml` with an idea, one settled question (q1) and one open question (q2), its hash file,
and a `run.yaml` with a `started` and an `ended` event of the step `idea`. The text is made up.

Every command runs with HOME set to a temporary folder, with no `CLAUDE_*`, `GIT_*` or
`CONTEXT_NOW` variable of the caller, and with `PLANNOTATOR_DATA_DIR` set to a folder that does
not exist, so no test reads the Inbox or the transcripts of the person.

Assumptions:
- The command is `skills/context/context-convert.py`, named as the other commands of the folder
  are (task 1.4).
- The count line of a type is a line that holds the type name and its count as words; the
  interface sheet gives no other form ("Output: one line for each record type with its count").
- A question record holds the old `question` as `ask` (the map: "the old question as `ask`").
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTEXT = ROOT / "skills" / "context"
CONVERT = CONTEXT / "context-convert.py"
RECORD = CONTEXT / "context-record.py"
PRINT = CONTEXT / "context-print.py"
HOOK = ROOT / "hooks" / "compaction.py"
SMALL = ROOT / "maintainer" / "fixtures" / "context" / "convert" / "small"
COMPACTION = ROOT / "maintainer" / "fixtures" / "context" / "compaction"
SWITCH_ON = ROOT / "maintainer" / "fixtures" / "check_config" / "compaction_hooks_stated_on" / "i2c.yaml"

# The values of the fixture run folder.
IDEA = "A heron counts the fish of the pond once a day"
SETTLED_ASK = "When does the heron count the fish?"
OPEN_ASK = "Does the heron count the frogs too?"
ENDED_NOTE = "the frog question waits for the owner"
STARTED_AT = "2026-11-02T09:00:00Z"
ENDED_AT = "2026-11-02T09:40:00Z"
SESSION = "6f1d2c3b-4a5e-4f60-8a71-9b2c3d4e5f60"
# The records of the map for the fixture: the idea is a want, each question a question, the
# settled one also an answer, each event an event.
COUNTS = {"want": 1, "question": 2, "answer": 1, "event": 2}


def clean_env(home):
    """The environment of a command: HOME in the temporary folder, nothing of the caller's session."""
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("GIT_", "CLAUDE_")) and key != "CONTEXT_NOW"}
    env["HOME"] = str(home)
    env["PLANNOTATOR_DATA_DIR"] = str(Path(home) / "no-plannotator")
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    return env


def message(done):
    return "exit %d\nstdout: %s\nstderr: %s" % (done.returncode, done.stdout, done.stderr)


class ConvertCase(unittest.TestCase):
    """A scratch home that holds a copy of the fixture run folder."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="context-convert-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.run_dir = self.copy_run(self.home / ".i2c" / "runs" / "-scratch-project" / "heron-count")

    def copy_run(self, run_dir):
        run_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(SMALL, run_dir)
        return run_dir

    def command(self, script, *args, run_dir=None, cwd=None):
        return subprocess.run(
            [sys.executable, str(script), *args, "--run", str(run_dir or self.run_dir)],
            capture_output=True, text=True, env=clean_env(self.home), cwd=str(cwd or self.tmp),
            timeout=120)

    def convert(self, run_dir=None):
        done = self.command(CONVERT, run_dir=run_dir)
        return done

    def records(self, run_dir=None):
        log = Path(run_dir or self.run_dir) / "log.jsonl"
        self.assertTrue(log.is_file(), "no log.jsonl in the run folder")
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]

    def converted(self, run_dir=None):
        """Convert the run folder and return its records; the conversion must exit 0."""
        done = self.convert(run_dir)
        self.assertEqual(done.returncode, 0, message(done))
        return self.records(run_dir)


class ConvertSmallRunTest(ConvertCase):
    """Requirement A run at work is converted into a log, and the records of the first slice."""

    def test_a_run_with_a_ledger_and_a_run_file(self):
        """Scenario: A run with a ledger and a run file
        Fails when: the converter exits other than 0, writes no log.jsonl, writes a record count
        per type other than one record for each old record of the map, or prints no line with the
        count of a type it wrote.
        """
        self.assertFalse((self.run_dir / "log.jsonl").exists())
        done = self.convert()
        self.assertEqual(done.returncode, 0, message(done))
        records = self.records()
        counts = {}
        for record in records:
            counts[record.get("type")] = counts.get(record.get("type"), 0) + 1
        self.assertEqual(counts, COUNTS)
        lines = done.stdout.splitlines()
        for kind, count in COUNTS.items():
            with self.subTest(type=kind):
                self.assertTrue(
                    any(re.search(r"\b%s\b" % kind, line) and re.search(r"\b%d\b" % count, line)
                        for line in lines),
                    "no line of the output gives the count %d of %s:\n%s" % (count, kind, done.stdout))

    def test_a_converted_log_passes_the_check(self):
        """Scenario: A converted log passes the check
        Fails when: `context-record check` finds a line of the converted log that does not fit its
        type, an `about` that names no record, or a home path, so it exits other than 0 or prints.
        """
        self.converted()
        done = self.command(RECORD, "check")
        self.assertEqual(done.returncode, 0, message(done))
        self.assertEqual(done.stdout, "")
        self.assertEqual(done.stderr, "")

    def test_a_converted_run_resumes(self):
        """Scenario: A converted run resumes
        Fails when: `context-print resume` on the converted run does not print the idea, the newest
        event with its note, or the open question, or prints the settled question as open.
        """
        self.converted()
        done = self.command(PRINT, "resume")
        self.assertEqual(done.returncode, 0, message(done))
        lines = done.stdout.splitlines()
        self.assertIn("Idea: %s" % IDEA, lines)
        self.assertIn("Last event: ended, step idea: %s" % ENDED_NOTE, lines)
        self.assertIn("Open questions:", lines)
        self.assertIn("- %s (not sent)" % OPEN_ASK, lines)
        self.assertNotIn("- %s (not sent)" % SETTLED_ASK, lines)

    def test_the_idea_of_a_ledger(self):
        """Scenario: The idea of a ledger
        Fails when: the idea of a ledger with an empty `idea_history` becomes no `want`, a `want`
        with no `idea` true, a `want` with other words, or more than one `want`.
        """
        wants = [r for r in self.converted() if r.get("type") == "want"]
        self.assertEqual([(r["body"].get("text"), r["body"].get("idea")) for r in wants],
                         [(IDEA, True)])

    def test_an_open_question(self):
        """Scenario: An open question
        Fails when: the open entry becomes no `question` record, more than one, or a `question`
        with an `answer` that names it.
        """
        records = self.converted()
        asked = [r for r in records if r.get("type") == "question" and r["body"].get("ask") == OPEN_ASK]
        self.assertEqual(len(asked), 1, "the question records of the open entry: %r" % asked)
        answers = [r for r in records if r.get("type") == "answer" and asked[0]["id"] in r.get("about", [])]
        self.assertEqual(answers, [])

    def test_a_started_and_an_ended_event(self):
        """Scenario: A started and an ended event
        Fails when: the two events of run.yaml do not become two `event` records of the kinds
        `started` and `ended` with the step `idea`, in the order of the old times, each with its
        old time in `at`.
        """
        events = [(r["body"].get("kind"), r["body"].get("step"), r.get("at"))
                  for r in self.converted() if r.get("type") == "event"]
        self.assertEqual(events, [("started", "idea", STARTED_AT), ("ended", "idea", ENDED_AT)])


class DoneWhenTest(ConvertCase):
    """Done when of slice S1: the fixture run converts into a log that the check accepts and the
    resume prints, and the compaction hook finds that run by its log."""

    def git(self, *args):
        subprocess.run(["git", *args], env=clean_env(self.home), check=True, capture_output=True)

    def test_done_when_the_converted_run_is_found_by_its_log(self):
        """Scenario: Done when
        Fails when: the converted log is refused by `context-record check`, has no resume print,
        or the hook after a compaction does not save the summary in the converted run folder,
        whose log holds the newest event of the session.

        The project holds a second run folder with only a run file whose event of the session is
        later: a hook that still finds its run by `run.yaml` saves the summary there.
        """
        repo = self.tmp / "repo"
        repo.mkdir()
        self.git("init", "-q", str(repo))
        shutil.copyfile(SWITCH_ON, repo / "i2c.yaml")
        project = str(repo.resolve()).replace("/", "-")
        runs = self.home / ".i2c" / "runs" / project
        run_dir = self.copy_run(runs / "heron-count")
        unconverted = runs / "older-tool"
        unconverted.mkdir()
        (unconverted / "run.yaml").write_text(
            'name: "older-tool"\ncreated: 2026-11-03T08:00:00Z\nevents:\n'
            "  - at: 2026-11-03T08:00:00Z\n    step: idea\n    event: started\n"
            '    note: null\n    session: "%s"\n' % SESSION, encoding="utf-8")

        self.converted(run_dir)
        check = self.command(RECORD, "check", run_dir=run_dir)
        self.assertEqual((check.returncode, check.stdout), (0, ""), message(check))
        resume = self.command(PRINT, "resume", run_dir=run_dir)
        self.assertEqual(resume.returncode, 0, message(resume))
        self.assertIn("Idea: %s" % IDEA, resume.stdout.splitlines())

        payload = json.loads((COMPACTION / "post.json").read_text(encoding="utf-8"))
        payload.update({"cwd": str(repo), "session_id": SESSION})
        hook = subprocess.run([sys.executable, str(HOOK), "post"], input=json.dumps(payload),
                              capture_output=True, text=True, cwd=str(repo),
                              env=clean_env(self.home), timeout=60)
        self.assertEqual(hook.returncode, 0, message(hook))
        saved = sorted((run_dir / "compactions").glob("*.md")) if (run_dir / "compactions").is_dir() else []
        self.assertEqual([p.read_text(encoding="utf-8").rstrip("\n") for p in saved],
                         [payload["compact_summary"]])
        self.assertFalse((unconverted / "compactions").exists())


if __name__ == "__main__":
    unittest.main()
