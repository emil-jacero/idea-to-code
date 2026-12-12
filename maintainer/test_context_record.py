"""Tests of skills/context/context-record.py (slice S1 of context-core), run as a subprocess.

Expected values come from the spec context-record and context-log.
Assumptions: `--idea` is a bare flag that sets the boolean field `idea` to true; with no
CLAUDE_CODE_SESSION_ID the source is `tool:context-record`; the script is named
`context-record.py` (hyphen), as task 1.3 gives it.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "context", "context-record.py")
ENVELOPE = {"v", "id", "at", "run", "phase", "type", "type_v", "by", "source", "about", "body"}


class AddWantTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "my-run")
        os.makedirs(self.run_dir)

    def command(self, *args):
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_SESSION_ID"}
        env["HOME"] = self.tmp.name
        return subprocess.run([sys.executable, SCRIPT, *args, "--run", self.run_dir],
                              capture_output=True, text=True, env=env, cwd=self.tmp.name)

    def log_lines(self):
        with open(os.path.join(self.run_dir, "log.jsonl"), encoding="utf-8") as f:
            return [json.loads(x) for x in f.read().splitlines()]

    def test_want_is_added_and_its_id_is_printed(self):
        done = self.command("add", "want", "--text", "Keep wombats", "--idea")
        self.assertEqual(done.returncode, 0, done.stderr)
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1)
        self.assertRegex(printed[0], r"^r-[a-z2-7]{12}$")
        lines = self.log_lines()
        self.assertEqual(len(lines), 1)
        self.assertEqual(lines[0]["id"], printed[0])

    def test_done_when_add_want_idea_writes_one_line_with_the_whole_envelope(self):
        done = self.command("add", "want", "--text", "Keep wombats", "--idea")
        self.assertEqual(done.returncode, 0, done.stderr)
        with open(os.path.join(self.run_dir, "log.jsonl"), encoding="utf-8") as f:
            raw = f.read().splitlines()
        self.assertEqual(len(raw), 1)
        line = json.loads(raw[0])
        self.assertEqual(set(line), ENVELOPE)
        self.assertEqual(line["v"], 1)
        self.assertEqual(line["type"], "want")
        self.assertEqual(line["by"], "agent")
        self.assertEqual(line["source"], "tool:context-record")
        self.assertEqual(line["about"], [])
        self.assertEqual(line["run"], "my-run")
        self.assertEqual(line["body"], {"text": "Keep wombats", "idea": True})


if __name__ == "__main__":
    unittest.main()
