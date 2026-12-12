"""Tests of skills/context/context-print.py (slice S1 of context-core), run as a subprocess.

Expected values come from the spec context-print: `resume` exits 0 and its output holds the
words of the idea. The fixture log is maintainer/fixtures/context/resume-one-idea.jsonl.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRINT = os.path.join(ROOT, "skills", "context", "context-print.py")
RECORD = os.path.join(ROOT, "skills", "context", "context-record.py")
FIXTURE = os.path.join(ROOT, "maintainer", "fixtures", "context", "resume-one-idea.jsonl")
IDEA = "Let the log remember every owner wish about wombats"


class ResumeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "my-run")
        os.makedirs(self.run_dir)

    def env(self):
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_SESSION_ID"}
        env["HOME"] = self.tmp.name
        return env

    def script(self, path, *args):
        return subprocess.run([sys.executable, path, *args, "--run", self.run_dir],
                              capture_output=True, text=True, env=self.env(), cwd=self.tmp.name)

    def test_resume_print_shows_the_idea(self):
        shutil.copy(FIXTURE, os.path.join(self.run_dir, "log.jsonl"))
        done = self.script(PRINT, "resume")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(IDEA, done.stdout)

    def test_done_when_resume_prints_the_idea_added_by_the_command(self):
        added = self.script(RECORD, "add", "want", "--text", IDEA, "--idea")
        self.assertEqual(added.returncode, 0, added.stderr)
        done = self.script(PRINT, "resume")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(IDEA, done.stdout)


if __name__ == "__main__":
    unittest.main()
