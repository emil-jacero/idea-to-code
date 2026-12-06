"""Tests for skills/chief-of-staff/start_worker.py, run as a command with the print flag.

They guard slice S3 of the change chief-of-staff. Done when: the script prints one
start line with the name twice, the model, the effort and the path of the brief,
refuses a name of the wrong form, and starts no session under the print flag.

A fake `claude` first on PATH records each call, so a test can show that no session
starts. The tests use a temporary HOME and never touch the real home folder.
"""

import os
import shlex
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
START_WORKER = REPO_ROOT / "skills" / "chief-of-staff" / "start_worker.py"

NAME = "idea-to-code/feat-example"
MODEL = "opus"
EFFORT = "high"
BRIEF = "/tmp/run/briefs/s3.md"


class StartWorkerCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.folder = self.tmp / "idea-to-code"
        self.folder.mkdir()
        self.calls = self.tmp / "claude-calls.txt"
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        fake = bin_dir / "claude"
        fake.write_text(f'#!/bin/sh\nsleep 0.3\necho "$@" >> "{self.calls}"\n')
        fake.chmod(0o755)
        self.env = {
            "PATH": f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}",
            "HOME": str(self.home),
        }

    def run_script(self, name, print_flag=True):
        args = [sys.executable, "-I", "-B", str(START_WORKER)]
        if print_flag:
            args.append("--print")
        args += [
            "--name", name,
            "--model", MODEL,
            "--effort", EFFORT,
            "--brief", BRIEF,
            "--folder", str(self.folder),
        ]
        return subprocess.run(
            args, capture_output=True, text=True, cwd=self.tmp, env=self.env
        )

    def printed_tokens(self):
        res = self.run_script(NAME)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        lines = [ln for ln in res.stdout.splitlines() if ln.strip()]
        self.assertEqual(len(lines), 1, res.stdout)
        return shlex.split(lines[0])

    @staticmethod
    def word_after(tokens, spellings):
        """Return the word after the one flag of these spellings; fail if not exactly one."""
        idx = [i for i, t in enumerate(tokens) if t in spellings]
        assert len(idx) == 1, f"want one of {spellings} once, got {tokens}"
        assert idx[0] + 1 < len(tokens), tokens
        return tokens[idx[0] + 1]

    def session_name(self, tokens):
        return self.word_after(tokens, ("--name", "-n"))

    def rc_name(self, tokens):
        return self.word_after(tokens, ("--remote-control", "--rc"))

    def assert_no_session(self):
        # The fake claude writes after a short delay; wait longer, so a detached start shows up.
        time.sleep(1.0)
        if self.calls.exists():
            self.fail(f"claude was called: {self.calls.read_text()}")


class TestPrintFlag(StartWorkerCase):
    """Scenario: The print flag."""

    def test_prints_one_line_with_the_parts(self):
        tokens = self.printed_tokens()
        self.assertEqual(tokens.count(NAME), 2, tokens)
        self.assertIn(MODEL, tokens)
        self.assertIn(EFFORT, tokens)
        self.assertTrue(any(BRIEF in t for t in tokens), tokens)

    def test_name_is_session_name_and_remote_control_name(self):
        tokens = self.printed_tokens()
        # The spec names no flag spelling: accept the long form and the documented alias.
        self.assertEqual(self.session_name(tokens), NAME)
        self.assertEqual(self.rc_name(tokens), NAME)

    def test_starts_no_session(self):
        res = self.run_script(NAME)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assert_no_session()


class TestRemoteControlFlag(StartWorkerCase):
    """Scenario: The flag of Remote Control does not take the prompt."""

    def test_word_after_the_flag_is_the_name(self):
        tokens = self.printed_tokens()
        self.assertEqual(self.rc_name(tokens), self.session_name(tokens))

    def test_prompt_is_the_last_word(self):
        tokens = self.printed_tokens()
        prompt = tokens[-1]
        self.assertFalse(prompt.startswith("-"), f"last word is a flag: {tokens}")
        for other in (NAME, MODEL, EFFORT):
            self.assertNotEqual(prompt, other, tokens)
        self.assertEqual(tokens.count(prompt), 1, tokens)
        self.assertNotEqual(prompt, self.rc_name(tokens))


class TestNameForm(StartWorkerCase):
    """Scenario: The name has the wrong form."""

    def test_space_in_name_is_refused(self):
        res = self.run_script("feat example")
        self.assertNotEqual(res.returncode, 0, res.stdout)
        self.assertIn("<project>/<run or session>", res.stdout + res.stderr)
        self.assert_no_session()

    def test_other_wrong_forms_are_refused(self):
        for bad in ["feat-example", "/feat", "idea-to-code/", "a/b/c", "a/b c"]:
            with self.subTest(name=bad):
                res = self.run_script(bad)
                self.assertNotEqual(res.returncode, 0, res.stdout)
                self.assertIn("<project>/<run or session>", res.stdout + res.stderr)
                self.assert_no_session()

    def test_refused_without_print_flag_starts_no_session(self):
        res = self.run_script("feat example", print_flag=False)
        self.assertNotEqual(res.returncode, 0, res.stdout)
        self.assertIn("<project>/<run or session>", res.stdout + res.stderr)
        self.assert_no_session()


if __name__ == "__main__":
    unittest.main()
