"""Tests of skills/context/context-artifacts.py (change context-artifacts), run as a subprocess.

Expected values come from the spec context-artifacts and the interface sheet of the change
(### The artifact extractor in its design.md). Every test builds a scratch git repo in a
temporary folder, with the GIT_* variables removed from the environment of each git call, sets
HOME to a scratch home, points PLANNOTATOR_DATA_DIR at an empty scratch folder and names by
CONTEXT_GH a stub `gh` that only exits 1, so no test reaches the owner's files, GitHub or the
network.

Slice S1 (A path in a message): `scan` on a text that names a tracked file of the scratch repo,
on a text with no mention, with a missing run folder and with a `--repo` that is no git repo.
"""
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "skills", "context", "context-artifacts.py")
ID = r"r-[a-z2-7]{12}"
UNSET = ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW", "CONTEXT_GH", "PLANNOTATOR_DATA_DIR", "XDG_CONFIG_HOME")
SCRATCH_FILES = {
    "docs/guide.md": "# Guide\n\nMade-up text.\n",
    "README.md": "# Scratch\n",
}


def clean_env(home):
    """The environment of a call: no GIT_* variable, none the command reads from the owner, HOME scratch."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k not in UNSET}
    env["HOME"] = home
    return env


def make_repo(path, home, files=SCRATCH_FILES, origin=None):
    """Build a scratch git repo at `path` with `files` (path -> text) in one commit, and `origin` if given."""
    os.makedirs(path)
    env = clean_env(home)

    def git(*args):
        subprocess.run(["git", *args], cwd=path, env=env, check=True, capture_output=True)

    git("init", "-q")
    for rel, text in files.items():
        full = os.path.join(path, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(text)
    git("add", "-A")
    git("-c", "user.name=Scratch", "-c", "user.email=scratch.test", "-c", "commit.gpgsign=false",
        "commit", "-q", "-m", "scratch")
    if origin:
        git("remote", "add", "origin", origin)


class ScanBase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = os.path.realpath(tmp.name)
        self.home = os.path.join(self.base, "home")
        os.makedirs(self.home)
        self.repo = os.path.join(self.base, "repo")
        make_repo(self.repo, self.home)
        self.run_dir = os.path.join(self.base, "runs", "s1-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")
        self.pdata = os.path.join(self.base, "pdata")
        os.makedirs(self.pdata)
        self.gh = os.path.join(self.base, "bin", "gh")
        os.makedirs(os.path.dirname(self.gh))
        with open(self.gh, "w", encoding="utf-8") as f:
            f.write("#!/bin/sh\nexit 1\n")
        os.chmod(self.gh, stat.S_IRWXU)

    def env(self):
        env = clean_env(self.home)
        env["PLANNOTATOR_DATA_DIR"] = self.pdata
        env["CONTEXT_GH"] = self.gh
        return env

    def scan(self, text, run=None, repo=None, source="inbox:msg-1", author="owner"):
        argv = [sys.executable, SCRIPT, "scan", "--run", run or self.run_dir, "--source", source,
                "--author", author, "--repo", repo or self.repo]
        return subprocess.run(argv, input=text, capture_output=True, text=True, env=self.env(), cwd=self.repo)

    def scan_ok(self, text, **kw):
        done = self.scan(text, **kw)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done

    def records(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log, encoding="utf-8") as f:
            return [json.loads(x) for x in f.read().splitlines()]

    def artifacts(self):
        return [r for r in self.records() if r["type"] == "artifact"]


class TrackedPathTest(ScanBase):
    TEXT = "Please read docs/guide.md before you go on.\n"

    def test_tracked_path_in_a_message_writes_one_path_record_with_its_stamps(self):
        # Scenario: A tracked path in a message.
        self.scan_ok(self.TEXT)
        found = self.artifacts()
        self.assertEqual(len(found), 1, found)
        record = found[0]
        self.assertEqual(record["source"], "inbox:msg-1")
        body = record["body"]
        self.assertEqual(body["kind"], "path")
        self.assertEqual(body["location"], "docs/guide.md")
        self.assertEqual(body["normalized"], "docs/guide.md")
        self.assertEqual(body["author"], "owner")
        self.assertIs(body["exists"], True)
        self.assertIs(body["is_dir"], False)
        self.assertIsInstance(body.get("mtime"), str)
        self.assertTrue(body["mtime"])

    def test_tracked_path_in_a_message_prints_one_line_with_the_record_id(self):
        # Scenario: A tracked path in a message (the printed line).
        done = self.scan_ok(self.TEXT)
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1, done.stdout)
        self.assertRegex(printed[0], r"^%s artifact path docs/guide\.md$" % ID)
        found = self.artifacts()
        self.assertEqual(len(found), 1, found)
        self.assertEqual(printed[0].split(" ")[0], found[0]["id"])


class NoMentionTest(ScanBase):
    def test_text_with_no_mention_writes_nothing_prints_nothing_and_exits_0(self):
        # Scenario: A text with no mention.
        done = self.scan("Thanks, that reads well. Go on with the next part.\n")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.records(), [])


class WrongPlaceTest(ScanBase):
    TEXT = "Please read docs/guide.md before you go on.\n"

    def test_no_run_folder_exits_2_and_writes_no_record(self):
        # Scenario: No run folder.
        gone = os.path.join(self.base, "runs", "no-such-run")
        done = self.scan(self.TEXT, run=gone)
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertFalse(os.path.exists(gone))
        self.assertEqual(self.records(), [])

    def test_no_repo_exits_2_and_writes_no_record(self):
        # Scenario: No repo. The working folder is the scratch repo, so only --repo can be at fault.
        plain = os.path.join(self.base, "plain")
        os.makedirs(os.path.join(plain, "docs"))
        with open(os.path.join(plain, "docs", "guide.md"), "w", encoding="utf-8") as f:
            f.write("# Not tracked\n")
        inside = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=plain,
                                env=clean_env(self.home), capture_output=True, text=True)
        if inside.returncode == 0:
            self.skipTest("the temporary folder lies inside a git work tree")
        done = self.scan(self.TEXT, repo=plain)
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(self.records(), [])


if __name__ == "__main__":
    unittest.main()
