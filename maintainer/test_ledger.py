"""Tests for skills/ledger/ledger.py (slice S1), run as a command on temp run folders.

Each test runs `python3 skills/ledger/ledger.py <command> --run <folder> ...` and reads the
exit code, the output and the files. The expected values come from the specs of the change
decision-log-tool (ledger-tool) and its design. Fixture ledgers are in
maintainer/fixtures/ledger/. The old form fixture is written by hand.

Assumptions of this file (the design leaves them open; the code writer follows them):

- The clock override is the environment variable LEDGER_NOW (an ISO time such as
  2026-12-06T12:00:00Z). These tests do not need it.
- `init` takes `--run <folder> --idea <text>`.
- `claim add` takes `--run <folder> --claim <text> --mark true|false|open --source <text>`.
  It takes the commit for `read_at` from the git checkout of the current directory of the
  process, as `git rev-parse --short HEAD`. The mark `true` and `false` are written as YAML
  booleans, `open` as a string.
- The hash file holds the lowercase hex SHA-256 of the bytes of questions.yaml, optionally
  followed by white space and a name, and a newline. The tests that build a hash file write
  the digest and a newline.
- Output of a failure goes to stdout or stderr; the tests read both.
- Each test runs with a temp HOME, so no run touches the real home or the real Inbox.
"""

import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
LEDGER = REPO_ROOT / "skills" / "ledger" / "ledger.py"
FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "ledger"

TRICKY = 'Why: "retry" # twice?'


def norm(value):
    """Make a parsed YAML value comparable: a time becomes its ISO text."""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%dT%H:%M:%SZ")
    if isinstance(value, dict):
        return {k: norm(v) for k, v in value.items()}
    if isinstance(value, list):
        return [norm(v) for v in value]
    return value


class LedgerCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ledger-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.run_dir = self.tmp / "run"
        self.run_dir.mkdir()

    def env(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("PLANNOTATOR", "LEDGER"))}
        env["HOME"] = str(self.home)
        env["GIT_CONFIG_GLOBAL"] = os.devnull
        env["GIT_CONFIG_SYSTEM"] = os.devnull
        return env

    def tool(self, *args, cwd=None):
        """Run the tool; return (exit code, stdout + stderr)."""
        result = subprocess.run(
            [sys.executable, str(LEDGER), *args],
            capture_output=True,
            text=True,
            cwd=cwd or self.tmp,
            env=self.env(),
        )
        return result.returncode, result.stdout + result.stderr

    @property
    def ledger(self):
        return self.run_dir / "questions.yaml"

    @property
    def hash_file(self):
        return self.run_dir / "questions.yaml.sha256"

    def init(self, idea="Upload retries are configurable"):
        return self.tool("init", "--run", str(self.run_dir), "--idea", idea)

    def check(self):
        return self.tool("check", "--run", str(self.run_dir))

    def load(self):
        return norm(yaml.safe_load(self.ledger.read_text()))

    def place(self, fixture, with_hash=True):
        """Copy a fixture ledger into the run folder, with a hash file made by the test."""
        shutil.copy(FIXTURES / fixture, self.ledger)
        if with_hash:
            digest = hashlib.sha256(self.ledger.read_bytes()).hexdigest()
            self.hash_file.write_text(digest + "\n")

    def snapshot(self, folder):
        return {p.name: p.read_bytes() for p in folder.iterdir() if p.is_file()}

    def git_repo(self):
        repo = self.tmp / "repo"
        repo.mkdir()
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run(git + ["init", "-q"], cwd=repo, env=self.env(), check=True)
        (repo / "a.txt").write_text("one\n")
        subprocess.run(git + ["add", "a.txt"], cwd=repo, env=self.env(), check=True)
        subprocess.run(git + ["commit", "-q", "-m", "first"], cwd=repo, env=self.env(), check=True)
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, env=self.env(), capture_output=True, text=True, check=True
        ).stdout.strip()
        return repo, head


class TestCommandLine(LedgerCase):
    def test_check_passes_on_a_ledger_made_by_the_tool(self):
        # Scenario: The tool runs by its path
        code, out = self.init()
        self.assertEqual(code, 0, out)
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("sound", out.lower())

    def test_unknown_option_exits_2_names_it_and_changes_no_file(self):
        # Scenario: A wrong call
        code, out = self.tool("init", "--run", str(self.run_dir), "--idea", "x", "--bogus-option")
        self.assertEqual(code, 2, out)
        self.assertIn("--bogus-option", out)
        self.assertEqual(list(self.run_dir.iterdir()), [])

    def test_check_without_a_ledger_exits_2_and_names_the_file(self):
        # Scenario: No run folder
        code, out = self.check()
        self.assertEqual(code, 2, out)
        self.assertIn("questions.yaml", out)


class TestNewLedger(LedgerCase):
    def test_init_writes_ledger_and_hash_and_check_passes(self):
        # Scenario: A new ledger
        code, out = self.init("Retries")
        self.assertEqual(code, 0, out)
        self.assertTrue(self.ledger.is_file())
        self.assertTrue(self.hash_file.is_file())
        data = self.load()
        self.assertEqual(data["idea"], "Retries")
        self.assertEqual(data["idea_history"], [])
        self.assertEqual(data["claims"], [])
        self.assertEqual(data["entries"], [])
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_init_on_an_existing_ledger_exits_1_and_changes_nothing(self):
        # Scenario: A ledger exists; also Scenario: A write that fails
        self.assertEqual(self.init("first")[0], 0)
        before = self.snapshot(self.run_dir)
        code, out = self.init("second")
        self.assertEqual(code, 1, out)
        self.assertIn("questions.yaml", out)
        self.assertEqual(self.snapshot(self.run_dir), before)

    def test_value_with_colon_hash_and_quote_is_kept_word_for_word(self):
        # Scenario: A value with a colon and a quote (through init and claim add; ask is slice S2)
        code, out = self.init(TRICKY)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.load()["idea"], TRICKY)
        repo, _ = self.git_repo()
        code, out = self.tool(
            "claim", "add", "--run", str(self.run_dir), "--claim", TRICKY,
            "--mark", "true", "--source", 'a.txt:1 # "x": y', cwd=repo,
        )
        self.assertEqual(code, 0, out)
        claim = self.load()["claims"][0]
        self.assertEqual(claim["claim"], TRICKY)
        self.assertEqual(claim["source"], 'a.txt:1 # "x": y')
        self.assertEqual(self.check()[0], 0)


class TestClaimAdd(LedgerCase):
    def test_claim_add_writes_text_mark_source_and_commit(self):
        # Requirement: claim add (the claim write)
        self.assertEqual(self.init()[0], 0)
        repo, head = self.git_repo()
        code, out = self.tool(
            "claim", "add", "--run", str(self.run_dir), "--claim", "The count is a constant",
            "--mark", "true", "--source", "a.txt:1", cwd=repo,
        )
        self.assertEqual(code, 0, out)
        claim = self.load()["claims"][0]
        self.assertEqual(claim["claim"], "The count is a constant")
        self.assertIs(claim["mark"], True)
        self.assertEqual(claim["source"], "a.txt:1")
        self.assertGreaterEqual(len(claim["read_at"]), 7)
        self.assertTrue(head.startswith(str(claim["read_at"])), (claim["read_at"], head))
        self.assertEqual(self.check()[0], 0)

    def test_claim_add_keeps_the_open_mark_as_text(self):
        self.assertEqual(self.init()[0], 0)
        repo, _ = self.git_repo()
        code, out = self.tool(
            "claim", "add", "--run", str(self.run_dir), "--claim", "c",
            "--mark", "open", "--source", "a.txt:1", cwd=repo,
        )
        self.assertEqual(code, 0, out)
        self.assertEqual(self.load()["claims"][0]["mark"], "open")


class TestHashAndCheck(LedgerCase):
    def test_check_passes_on_a_strict_ledger_with_its_hash(self):
        # Scenario: The ledger is as the tool left it
        self.place("strict.yaml")
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_check_after_a_write_passes(self):
        # Scenario: The ledger is as the tool left it (after claim add)
        self.assertEqual(self.init()[0], 0)
        repo, _ = self.git_repo()
        self.assertEqual(
            self.tool("claim", "add", "--run", str(self.run_dir), "--claim", "c",
                      "--mark", "false", "--source", "a.txt:1", cwd=repo)[0], 0)
        self.assertEqual(self.check()[0], 0)

    def test_hand_edit_is_found(self):
        # Scenario: The ledger was edited by hand
        self.assertEqual(self.init("Retries are fine")[0], 0)
        text = self.ledger.read_text()
        self.assertIn("fine", text)
        self.ledger.write_text(text.replace("fine", "bad"))
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("changed outside the tool", out.lower())

    def test_missing_hash_file_is_named(self):
        # Scenario: The hash file is missing
        self.place("strict.yaml", with_hash=False)
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("questions.yaml.sha256", out)

    def test_duplicate_id_is_named(self):
        # Scenario: A duplicate id
        self.place("duplicate_id.yaml")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("dup", out)

    def test_replaced_entry_with_no_successor_is_named(self):
        # Scenario: A replaced entry with no successor
        self.place("replaced_no_successor.yaml")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("orphan", out)

    def test_another_type_names_the_entry_and_the_accepted_type(self):
        # Scenario: Another type
        self.place("other_type.yaml")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("w1", out)
        self.assertIn("decision", out)


class TestOldForm(LedgerCase):
    def write_old(self, folder=None):
        folder = folder or self.run_dir
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copy(FIXTURES / "old_form.yaml", folder / "questions.yaml")

    def add_claim(self, folder=None):
        repo, _ = self.git_repo()
        return self.tool(
            "claim", "add", "--run", str(folder or self.run_dir), "--claim", "New fact",
            "--mark", "open", "--source", "a.txt:1", cwd=repo,
        )

    def test_rewrite_keeps_every_value_and_adds_type(self):
        # Scenario: An open ledger in the old form; also the type of Scenario: A new entry
        # (ask and choice come in slice S2; the rewrite adds type: decision to each entry)
        text = (FIXTURES / "old_form.yaml").read_text()
        original = norm(yaml.safe_load(text))
        # An option is a text value (skills/grilling/LEDGER.md, The form): the hand
        # writer meant `b: No` as the text "No", not as the YAML 1.1 boolean.
        raw = yaml.load(text, Loader=yaml.BaseLoader)
        for entry, raw_entry in zip(original["entries"], raw["entries"]):
            entry["options"] = raw_entry["options"]
        self.write_old()
        code, out = self.add_claim()
        self.assertEqual(code, 0, out)
        self.assertTrue(self.hash_file.is_file())
        after = self.load()
        self.assertEqual(after["idea"], original["idea"])
        self.assertEqual(after["idea_history"], original["idea_history"])
        self.assertEqual(after["claims"][: len(original["claims"])], original["claims"])
        self.assertEqual(after["claims"][-1]["claim"], "New fact")
        self.assertEqual(len(after["entries"]), len(original["entries"]))
        for new, old in zip(after["entries"], original["entries"]):
            self.assertEqual(new.pop("type"), "decision")
            if isinstance(new.get("answer"), dict):
                self.assertIn("why", new["answer"])
                new["answer"].pop("why")
            self.assertEqual(new, old)

    def test_rewrite_puts_every_text_value_in_double_quotes(self):
        # Scenario: An open ledger in the old form
        self.write_old()
        self.assertEqual(self.add_claim()[0], 0)
        text = self.ledger.read_text()
        keys = "idea|claim|source|read_at|question|reason|predicted_outcome|thoughts|text|evidence"
        pattern = re.compile(r"^\s*(?:-\s+)?(?:%s):\s+(.*?)\s*$" % keys, re.M)
        values = pattern.findall(text)
        self.assertTrue(values)
        for value in values:
            self.assertTrue(value == "null" or value.startswith('"'), value)
        for option in re.findall(r"^\s+[a-e]:\s+(.*?)\s*$", text, re.M):
            self.assertTrue(option.startswith('"'), option)
        self.assertNotIn(": '", text)
        self.assertEqual(self.load()["entries"][1]["question"], TRICKY)

    def test_rewritten_ledger_passes_check_with_a_warning_for_the_old_entry(self):
        # Scenario: An old entry with no prediction
        self.write_old()
        self.assertEqual(self.add_claim()[0], 0)
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("warning", out.lower())
        self.assertIn("q2", out)

    def test_archived_ledger_is_refused_and_unchanged(self):
        # Scenario: An archived ledger; also Scenario: A write that fails
        folder = self.tmp / "openspec" / "changes" / "archive" / "2026-01-01-old-change"
        self.write_old(folder)
        before = self.snapshot(folder)
        code, out = self.add_claim(folder)
        self.assertEqual(code, 1, out)
        self.assertIn("archive", out.lower())
        self.assertEqual(self.snapshot(folder), before)
        self.assertFalse((folder / "questions.yaml.sha256").exists())

    def test_init_in_an_archived_folder_is_refused(self):
        # Scenario: An archived ledger (the write command is init)
        folder = self.tmp / "openspec" / "changes" / "archive" / "2026-01-01-other"
        folder.mkdir(parents=True)
        code, out = self.tool("init", "--run", str(folder), "--idea", "x")
        self.assertEqual(code, 1, out)
        self.assertEqual(list(folder.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
