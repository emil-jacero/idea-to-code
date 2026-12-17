"""Tests for skills/chief-of-staff/start_worker.py, run as a command.

They guard slice S3 of the change chief-of-staff, with the print flag: the script prints one
start line with the name twice, the model, the effort and the path of the brief, refuses a
name of the wrong form, and starts no session under the print flag.

They guard slice S6 too, without the print flag (class StartedCase): the script prints the id
and `claude attach <id>`, writes the session file beside the brief, and exits other than 0
and names `claude agents` when the output of `claude` holds no id.

A fake `claude` first on PATH records each call or prints an attach line. The tests use a
temporary HOME and never touch the real home folder.

Slice S15 of context-reconcile moves the name check of the script to `context-print name`, without
`--new` (chief-of-staff, "The name of a worker session has one form"). The tests of the scenarios
"The name has the wrong form" and "A short title" run the script from a scratch copy of the kit that
holds no `skills/ledger/` (class ScratchKitCase), so they fail while the script still calls the old
tool. Assumption: the copy holds the folder `skills/` of the kit less `skills/ledger/` and the
`__pycache__` folders; the script finds its commands beside it, under `skills/`.
"""

import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
START_WORKER = REPO_ROOT / "skills" / "chief-of-staff" / "start_worker.py"

NAME = "Feat example"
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

    script = START_WORKER

    def run_script(self, name, print_flag=True):
        args = [sys.executable, "-I", "-B", str(self.script)]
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


class TestPromptGivesTheSessionName(StartWorkerCase):
    """Scenario: A worker starts (fix round after verify).

    A session cannot see its own name flag, so the prompt, the last word of the line, must give
    the name word for word. The worker can then name its thread before it reads any file.
    """

    def test_prompt_holds_the_name_and_still_the_brief(self):
        tokens = self.printed_tokens()
        prompt = tokens[-1]
        self.assertIn(NAME, prompt, f"the prompt does not give the session name: {prompt!r}")
        self.assertIn(BRIEF, prompt, prompt)

    def test_prompt_gives_the_name_as_a_whole_word_of_its_text(self):
        tokens = self.printed_tokens()
        prompt = tokens[-1]
        # Not a longer name that merely starts with it, such as Feat example-2.
        self.assertRegex(prompt, r"(?<![\w/-])" + re.escape(NAME) + r"(?![\w/-])")


STARTER = "Chief Of Staff"


class TestStarterOption(StartWorkerCase):
    """Scenario: A worker reaches the plan gate (fix round after verify).

    A worker cannot know which session started it, so the start script takes the option
    --starter, and the prompt, the last word of the line, names that session and tells the
    worker to send its session message there. The option is optional; the start line gets no
    new flag of `claude`. The run_script helper above passes no --starter, so these tests use
    their own helper. Before the fix the script refuses the unknown option --starter (exit 2
    of argparse): every test here that needs it fails on that refusal.
    """

    def printed_with_starter(self, starter=STARTER):
        args = [
            sys.executable, "-I", "-B", str(START_WORKER), "--print",
            "--name", NAME, "--model", MODEL, "--effort", EFFORT,
            "--brief", BRIEF, "--folder", str(self.folder),
            "--starter", starter,
        ]
        res = subprocess.run(args, capture_output=True, text=True, cwd=self.tmp, env=self.env)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        lines = [ln for ln in res.stdout.splitlines() if ln.strip()]
        self.assertEqual(len(lines), 1, res.stdout)
        return shlex.split(lines[0])

    def test_prompt_names_the_starter_word_for_word(self):
        tokens = self.printed_with_starter()
        prompt = tokens[-1]
        # The starter holds a space, as the name of a session that the Inbox starts does: it is
        # still part of the one word that is the prompt.
        self.assertRegex(prompt, r"(?<![\w/-])" + re.escape(STARTER) + r"(?![\w/-])")

    def test_prompt_tells_the_worker_to_send_its_session_message_to_the_starter(self):
        prompt = self.printed_with_starter()[-1]
        self.assertRegex(prompt, r"(?i)session message")

    def test_prompt_still_holds_the_worker_name_and_the_brief(self):
        prompt = self.printed_with_starter()[-1]
        self.assertIn(NAME, prompt, prompt)
        self.assertIn(BRIEF, prompt, prompt)

    def test_name_still_stands_exactly_twice_as_a_word_of_the_line(self):
        tokens = self.printed_with_starter()
        self.assertEqual(tokens.count(NAME), 2, tokens)
        self.assertEqual(self.session_name(tokens), NAME)
        self.assertEqual(self.rc_name(tokens), NAME)

    def test_prompt_is_still_the_last_word(self):
        tokens = self.printed_with_starter()
        prompt = tokens[-1]
        self.assertFalse(prompt.startswith("-"), f"last word is a flag: {tokens}")
        for other in (NAME, MODEL, EFFORT, STARTER):
            self.assertNotEqual(prompt, other, tokens)
        self.assertEqual(tokens.count(prompt), 1, tokens)
        self.assertNotEqual(prompt, self.rc_name(tokens))

    def test_starter_stands_only_in_the_prompt_and_adds_no_flag(self):
        with_starter = self.printed_with_starter()
        without = self.printed_tokens()
        self.assertEqual(with_starter[:-1], without[:-1], "the starter changed the words before the prompt")
        self.assertNotIn(STARTER, with_starter[:-1])

    def test_without_starter_the_script_works_as_before(self):
        # Guard test: passes before the fix, and must stay green after it.
        res = self.run_script(NAME)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        lines = [ln for ln in res.stdout.splitlines() if ln.strip()]
        self.assertEqual(len(lines), 1, res.stdout)


class ScratchKitCase(StartWorkerCase):
    """Runs the start script from a scratch copy of the kit that holds no `skills/ledger/`."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        kit = tempfile.TemporaryDirectory()
        cls.addClassCleanup(kit.cleanup)
        skills = Path(kit.name) / "skills"
        shutil.copytree(REPO_ROOT / "skills", skills,
                        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        if (skills / "ledger").exists():  # S9 of context-reconcile removes the folder from the kit
            shutil.rmtree(skills / "ledger")
        cls.script = skills / "chief-of-staff" / "start_worker.py"


class TestNameForm(ScratchKitCase):
    """Scenario: The name has the wrong form.

    The name is a run name: at most 3 words and 24 characters, checked by `context-print name`
    without `--new`. The script exits with a status other than 0, repeats the limit of that check,
    and starts no session.
    """

    def assert_refused(self, name, limit, print_flag=True):
        res = self.run_script(name, print_flag=print_flag)
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertRegex(res.stdout + res.stderr, limit)
        self.assert_no_session()

    def test_four_words_are_refused_with_the_limit_of_3_words(self):
        """Scenario: The name has the wrong form
        Fails when: from a kit with no `skills/ledger/`, the name `Upload retries with backoff`
        exits 0, its output does not name the limit of 3 words, or `claude` is called.
        """
        self.assert_refused("Upload retries with backoff", r"3 words")

    def test_over_24_characters_is_refused_with_the_limit_of_24_characters(self):
        """Scenario: The name has the wrong form (the limit of 24 characters)
        Fails when: from a kit with no `skills/ledger/`, a name of three words and 30 characters
        exits 0, or its output does not name the limit of 24 characters.
        """
        self.assert_refused("Verification passes everywhere", r"24 characters")

    def test_empty_name_is_refused_as_giving_no_name(self):
        """Scenario: The name has the wrong form (an empty name)
        Fails when: from a kit with no `skills/ledger/`, an empty name exits 0, or its output does
        not say that it gives no name.
        """
        self.assert_refused("", r"no name")

    def test_name_with_no_letter_or_digit_is_refused_as_giving_no_name(self):
        """Scenario: The name has the wrong form (no letter or digit)
        Fails when: from a kit with no `skills/ledger/`, the name `!!!` exits 0, or its output does
        not say that it gives no name.
        """
        self.assert_refused("!!!", r"no name")

    def test_refused_without_print_flag_starts_no_session(self):
        """Scenario: The name has the wrong form (without the print flag)
        Fails when: from a kit with no `skills/ledger/` and without `--print`, a name of four words
        exits 0, does not name the limit of 3 words, or calls `claude`.
        """
        self.assert_refused("Upload retries with backoff", r"3 words", print_flag=False)


class TestShortTitle(ScratchKitCase):
    """Scenario: A short title."""

    def test_short_title_prints_the_start_line_and_exits_0(self):
        """Scenario: A short title
        Fails when: from a kit with no `skills/ledger/`, the print flag and the name `Feat example`
        do not print one start line with that name as the session name and the name of Remote
        Control, or exit other than 0, or call `claude`.
        """
        res = self.run_script("Feat example")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        lines = [ln for ln in res.stdout.splitlines() if ln.strip()]
        self.assertEqual(len(lines), 1, res.stdout)
        tokens = shlex.split(lines[0])
        self.assertEqual(self.session_name(tokens), "Feat example")
        self.assertEqual(self.rc_name(tokens), "Feat example")
        self.assert_no_session()

    def test_a_name_of_three_words_and_24_characters_passes(self):
        """Scenario: A short title (the edge of both limits, the side that passes)
        Fails when: from a kit with no `skills/ledger/`, a name of exactly 3 words and 24
        characters is refused.
        """
        name = "Sighting counter rebuild"
        self.assertEqual(len(name), 24)
        res = self.run_script(name)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        tokens = shlex.split([ln for ln in res.stdout.splitlines() if ln.strip()][0])
        self.assertEqual(self.session_name(tokens), name)


ID = "0a1c3855"


class StartedCase(StartWorkerCase):
    """Runs the script without the print flag, against a fake `claude` that prints output."""

    FAKE_OUTPUT = (
        f"backgrounded \u00b7 {ID} \u00b7 {NAME}\n"
        "  claude agents             list sessions\n"
        f"  claude attach {ID}    open in this terminal\n"
        f"  claude logs {ID}      show recent output\n"
    )

    def setUp(self):
        super().setUp()
        self.brief_dir = self.tmp / "run" / "briefs"
        self.brief_dir.mkdir(parents=True)
        self.brief = self.brief_dir / "s6.md"
        self.brief.write_text("brief\n")
        self.set_fake_output(self.FAKE_OUTPUT)

    def set_fake_output(self, text):
        out = self.tmp / "claude-output.txt"
        out.write_text(text)
        fake = self.tmp / "bin" / "claude"
        fake.write_text(f'#!/bin/sh\ncat "{out}"\n')
        fake.chmod(0o755)

    def start(self):
        args = [
            sys.executable, "-I", "-B", str(START_WORKER),
            "--name", NAME, "--model", MODEL, "--effort", EFFORT,
            "--brief", str(self.brief), "--folder", str(self.folder),
        ]
        return subprocess.run(
            args, capture_output=True, text=True, cwd=self.tmp, env=self.env
        )

    def session_files(self):
        return [p for p in self.brief_dir.iterdir() if p != self.brief]


class TestSessionId(StartedCase):
    """Scenario: The start records the session id."""

    def test_prints_the_id_and_the_attach_command(self):
        res = self.start()
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        # Drop the lines of the fake, one each: only the own print of the script is left.
        left = [ln.strip() for ln in res.stdout.splitlines()]
        for fake_line in self.FAKE_OUTPUT.splitlines():
            if fake_line.strip() in left:
                left.remove(fake_line.strip())
        own = "\n".join(left)
        self.assertIn(ID, own, res.stdout)
        self.assertIn(f"claude attach {ID}", own, res.stdout)

    def test_writes_a_session_file_beside_the_brief(self):
        res = self.start()
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        files = self.session_files()
        self.assertEqual(len(files), 1, files)
        text = files[0].read_text()
        self.assertIn(ID, text)
        self.assertIn(NAME, text)
        self.assertIn(str(self.folder), text)


class TestNoId(StartedCase):
    """Scenario: The output holds no id."""

    def setUp(self):
        super().setUp()
        self.set_fake_output("backgrounded\n")

    def test_exits_other_than_zero_and_names_claude_agents(self):
        res = self.start()
        self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("claude agents", res.stdout + res.stderr)


if __name__ == "__main__":
    unittest.main()
