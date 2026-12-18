"""Tests of skills/context/context-artifacts.py (change context-artifacts), run as a subprocess.

Expected values come from the spec context-artifacts and the interface sheet of the change
(### The artifact extractor in its design.md). Every test builds a scratch git repo in a
temporary folder, with the GIT_* variables removed from the environment of each git call, sets
HOME to a scratch home, points PLANNOTATOR_DATA_DIR at an empty scratch folder and names by
CONTEXT_GH a stub `gh` that only exits 1, so no test reaches the owner's files, GitHub or the
network.

Slice S1 (A path in a message): `scan` on a text that names a tracked file of the scratch repo,
on a text with no mention, with a missing run folder and with a `--repo` that is no git repo.

Slice S2 (Commits): a short hash of a commit of the scratch repo, hex words that no commit has, and
a GitHub commit link of another repo. The scratch repo of these tests has two commits and the
`origin` https://github.com/acme/scratch.git, so its slug is `acme/scratch`. The same short hash in a
scratch repo with no remote, and with an `origin` that is not on GitHub, is recorded as the full hash
with `repo` null.

Slice S3 (URLs and claude.ai links): a plain URL with a trailing slash, a URL whose path is a tracked
file of the scratch repo, a claude.ai artifact link with a query, and URLs of `localhost`, `127.0.0.1`
and `example.`. The scratch repo of these tests also tracks `skills/build/SKILL.md`, so a path matcher
that reads inside a URL would find a real file.

Slice S4 (Pull requests and issues): `acme/tools#42`, `PR #7` and the other words before `#N`, a bare
`#45` and a count, GitHub pull request and issue links, the example `owner/repo#123`, and `PR #7` in a
scratch repo with no remote and with an `origin` that is not on GitHub. The scratch repo of these tests
has the `origin` https://github.com/acme/scratch.git. These scans stamp (no `--no-stamp`), so the stub
`gh` that exits 1 is the one they may call; the state itself is slice S5 and is asserted only where the
spec says a record has no `state`.

Slice S5 (The state of a pull request or issue): CONTEXT_GH names the stub `gh` of
maintainer/fixtures/context/artifacts/gh, copied into the scratch folder, as several words (the stub, its
calls file, its mode and the one `owner/repo#N` it answers for), so a test reads from the calls file whether
and how long `gh` ran. The stub answers as `gh ... --json state` does, with the state in upper case; the record
holds it in lower case, the words the type file `artifact` allows. A stamp is read through the replay of the
core, the public reading of a log, as the tests of the Inbox reader do.
Slice S6 (Path rules and normalization): the false-hit rules for paths and the normal forms of a path. The
scratch repo of these tests tracks `docs/guide.md`, `skills/build/SKILL.md`, `maintainer/test_record.py` and
`2026/notes.md`, so `docs`, `skills`, `maintainer` and `2026` are top folders of the repo and a text that
the rules must drop would pass the top-folder rule of S1. A placeholder sign is tested inside a word whose part
before the sign is a real path of the repo (`docs/guide*.md`), so a matcher that splits a word at the sign finds
`docs/guide`. The home folder of a test is its scratch HOME, which holds `notes/plan.md`; the repo lies outside it.
An absolute path is tested only when the temporary folder lies under a root that the spec allows.

Slice S7 (Bare file names): a name with a known extension and no folder. The scratch repo of these tests tracks one
`AGENTS.md`, in a sub folder (`kit/AGENTS.md`), so its normal form differs from the name as written; three files
named `design.md` and a `docs/redesign.md`, whose name only ends in `design.md` and is no candidate; and no
`gates.json`. An untracked `gates.json` lies in the work tree, so only `git ls-files` can tell that no file of that
name is tracked.

Slice S8 (Fences, repeats and ids): the `in_fence` mark, one record for each location and source, and the matchers
of Inbox message ids and session ids. The scratch repo of these tests tracks one `guide.md` (`docs/guide.md`) and
`skills/build/SKILL.md`, and has the `origin` https://github.com/acme/scratch.git. A location is its normal form, so
`docs/guide.md`, `docs/guide.md:12` and the bare `guide.md` are one location, and a pull request reference and its
link are one. A `msg_` id is `msg_` and 26 characters, the form of the Inbox ids; its normal form is `inbox:<id>`.
A session id is a UUID in lower case; its normal form is `session:<id>`. The ids and the UUIDs are made up.

Slice S9 (The transcript): `transcript` on the fixture transcripts of maintainer/fixtures/context/artifacts/transcript/,
copied into Claude Code's project folder under the scratch HOME: the session's file at
`.claude/projects/<project>/<session id>.jsonl` (the project folder is the repo path with each character that is
no letter or digit written as `-`), its sub-agent's file at `<project>/<session id>/subagents/agent-<agent id>.jsonl`
with the `.meta.json` file beside it, and the file of another session in another project folder, which no record
may come from. The fixtures hold the short hashes of the scratch repo's two commits as `{{FIRST}}` and `{{SECOND}}`,
filled in at the copy. The line of a source is its line number in its file, counted from 1, and the sub-agent id is
the agent id of its file name and lines. CLAUDE_CONFIG_DIR is removed from the environment, so the command can
reach no transcript of the owner. Each call names `--session` and `--since`, so no test rests on their defaults.

Slice S10 (The Inbox reader hands over each message): `context-inbox read`, run in a scratch repo with the `origin`
https://github.com/acme/scratch.git, on a copy of the fixture data of the Inbox reader
(maintainer/fixtures/context/inbox/data) in a scratch data folder passed by `--data-dir` and PLANNOTATOR_DATA_DIR,
with the message lines of maintainer/fixtures/context/artifacts/inbox/ appended: `owner`, a message of a person in the
linked thread that names `docs/guide.md`; `agent`, a message of an agent in that thread that names the short hash of
the scratch repo's commit (`{{FIRST}}`, filled in at the copy); `owner-again`, a later snapshot of the owner's
message; `unlinked`, a message of a person that names `docs/guide.md` in a thread the run never linked. The source
of a handed-over record is `inbox:<message id>`, as the interface sheet gives it (### The Inbox reader).

Slice S11 (No private content): `scan` on texts that hold the made-up phrase `private plan words` around a mention,
an absolute path under the scratch HOME, and shell characters (`$(touch marker)`, backticks around a command, and a
`;`, a `|` and a `&&` before one). The scratch repo of these tests tracks PATH_FILES and has the `origin`
https://github.com/acme/scratch.git, so a text can name a path, a commit and a pull request; the scratch HOME holds
`notes/plan.md`. A test reads the log as raw lines, since the spec speaks of what a line of the log holds, and asserts
that the mention itself is still recorded, so a command that writes nothing cannot pass. A file `marker` is looked for
in the whole scratch folder and in the root of this repo, the folders a shell started by the command could write in.
Fix round 1 (after verify pass 1): a wrong `--source`, a path with an anchor (`docs/guide#2`, `docs` a top folder of
the scratch repo), `PR #7` with no remote and no `repo_assumed`, JSON escapes at the end of a word and the root of the
repo, the harness lines of a transcript and a sub-agent's prompt, the folder of Claude Code from CLAUDE_CONFIG_DIR and a
`--since` that is no time, and the Inbox reader on a failed scan and on its budget. The harness lines live in the
fixtures of maintainer/fixtures/context/artifacts/transcript/harness/, a session of their own (HARNESS_SESSION_ID) with a
sub-agent whose first user line, its prompt, names `docs/guide.md`. The reader tests of this round run a copy of
`context-inbox.py` and the `context_core` folder in a temporary folder, beside a stub `context-artifacts.py` that the
test writes: it appends the `--source` of each call to a calls file, sleeps and exits as a mode file of its folder says
(the exit only for the sources the mode names, when it names any). The fixture data of the reader already holds messages
of the linked thread, so a test that counts the calls reads those first, with a stub that exits 0 and does not sleep.
The guard tests of this round end in `_guard` and pass before the code of the round by design.
Fix round 2 (after verify pass 2): a path and a file path with an anchor (`docs/guide#2`, `docs/guide.md#intro`), the
JSON escape of a line break or a tab inside a word, a scan that prints a record line and then fails (the stub prints the
line that its mode file names), and a kept message whose line is gone from the run folder. The budget tests of this
round and of round 1 share BudgetCutBase: its stub sleeps longer than the budget from its own start, so the budget is
spent in the first scan on any machine, and the budget is long enough for the read before that scan.
Fix round 3 (after verify pass 3): a path after a JSON escape of a line break or a tab inside a word, and a kept message
whose line is gone read again from the same `inbox-cursor.json`, as after a read that stopped before it wrote its
cursor: the test saves the cursor before the read that writes the fault and puts it back before the next read.
Fix round 1 of change context-capture (after its verify pass 1): the budget of the stamp (spec delta
openspec/changes/context-capture/specs/context-artifacts/spec.md, "The stamp keeps to a budget"). CONTEXT_GH names the
slow stub maintainer/fixtures/context/artifacts/gh-sleep, run as `<python> -I -S <stub> <calls file> <seconds>`: each
call logs its start time, sleeps, and prints the state `MERGED` for `pr view`, so each pending mention takes one call.
The pending mentions are written by `scan --no-stamp` on a text that names acme/tools#41, #42, #43 and on.
"""
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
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


SCRATCH_ORIGIN = "https://github.com/acme/scratch.git"
SCRATCH_SLUG = "acme/scratch"
OTHER_HASH = "0123456789abcdef0123456789abcdef01234567"  # made up; no commit of the scratch repo


class CommitBase(ScanBase):
    """A scratch repo with the `origin` ORIGIN and two commits; `self.first` is the full hash of the older."""

    ORIGIN = SCRATCH_ORIGIN

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.base, "repo-with-origin")
        make_repo(self.repo, self.home, origin=self.ORIGIN)
        with open(os.path.join(self.repo, "docs", "notes.md"), "w", encoding="utf-8") as f:
            f.write("# Notes\n")
        self.git("add", "-A")
        self.git("-c", "user.name=Scratch", "-c", "user.email=scratch.test", "-c", "commit.gpgsign=false",
                 "commit", "-q", "-m", "second")
        self.first = self.git("rev-parse", "HEAD~1").stdout.strip()
        self.assertRegex(self.first, r"^[0-9a-f]{40}$")

    def git(self, *args, check=True):
        return subprocess.run(["git", *args], cwd=self.repo, env=clean_env(self.home), check=check,
                              capture_output=True, text=True)

    def of_kind(self, kind):
        return [r for r in self.artifacts() if r["body"].get("kind") == kind]

    def assert_unknown(self, *words):
        for word in words:
            known = self.git("cat-file", "-e", word + "^{commit}", check=False)
            if known.returncode == 0:
                self.skipTest("the scratch repo happens to know a commit %s" % word)


class ShortHashTest(CommitBase):
    def test_short_hash_of_a_known_commit_is_recorded_as_slug_at_full_hash(self):
        # Scenario: A short hash of a known commit. Done when: the repo, an at sign and the full hash.
        short = self.first[:9]
        self.scan_ok("The fix landed in %s, so read it first.\n" % short)
        found = self.of_kind("commit")
        self.assertEqual(len(found), 1, self.artifacts())
        body = found[0]["body"]
        self.assertEqual(body["normalized"], "%s@%s" % (SCRATCH_SLUG, self.first))
        self.assertEqual(body["location"], short)
        self.assertIs(body["exists"], True)
        self.assertEqual(body["author"], "owner")
        self.assertEqual(found[0]["source"], "inbox:msg-1")

    def test_short_hash_of_a_known_commit_names_the_repo_of_the_checkout(self):
        # Scenario: A short hash of a known commit (the `repo` field of the interface sheet).
        self.scan_ok("The fix landed in %s, so read it first.\n" % self.first[:9])
        found = self.of_kind("commit")
        self.assertEqual(len(found), 1, self.artifacts())
        self.assertEqual(found[0]["body"].get("repo"), SCRATCH_SLUG)

    def test_short_hash_of_a_known_commit_prints_its_line(self):
        # Scenario: A short hash of a known commit (the output line of the interface sheet).
        done = self.scan_ok("The fix landed in %s, so read it first.\n" % self.first[:9])
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1, done.stdout)
        self.assertRegex(printed[0], r"^%s artifact commit %s@%s$" % (ID, SCRATCH_SLUG, self.first))


class HexWordTest(CommitBase):
    WORDS = ("deadbeef1", "facade12")

    def test_hex_words_that_are_no_commit_write_no_record(self):
        # Scenario: A hex word that is no commit. Done when: a hex word that no commit has writes no record.
        self.assert_unknown(*self.WORDS)
        done = self.scan("The words deadbeef1 and facade12 look like hashes.\n")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.records(), [])

    def test_hex_words_beside_a_known_commit_add_no_record(self):
        # Scenario: A hex word that is no commit, beside a known one: only the known one is recorded.
        self.assert_unknown(*self.WORDS)
        short = self.first[:9]
        self.scan_ok("The words deadbeef1 and facade12 look like hashes; %s is one.\n" % short)
        found = self.artifacts()
        self.assertEqual(len(found), 1, found)
        self.assertEqual(found[0]["body"]["kind"], "commit")
        self.assertEqual(found[0]["body"]["normalized"], "%s@%s" % (SCRATCH_SLUG, self.first))


class CommitLinkTest(CommitBase):
    LINK = "https://github.com/acme/other/commit/" + OTHER_HASH

    def test_commit_link_of_github_is_recorded_as_a_commit_of_the_linked_repo(self):
        # Scenario: A commit link of GitHub, for a repo other than the scratch repo.
        self.scan_ok("The same fix is upstream at %s now.\n" % self.LINK)
        found = self.of_kind("commit")
        self.assertEqual(len(found), 1, self.artifacts())
        body = found[0]["body"]
        self.assertEqual(body["normalized"], "acme/other@" + OTHER_HASH)
        self.assertEqual(body.get("repo"), "acme/other")

    def test_commit_link_of_github_writes_no_url_record(self):
        # Scenario: A commit link of GitHub: one commit record and no record of kind url.
        self.scan_ok("The same fix is upstream at %s now.\n" % self.LINK)
        self.assertEqual(len(self.of_kind("commit")), 1, self.artifacts())
        self.assertEqual(self.of_kind("url"), [])


class NoRemoteCommitTest(CommitBase):
    """The same two commits in a scratch repo with no remote at all."""

    ORIGIN = None
    TEXT = "The fix landed in %s, so read it first.\n"

    def setUp(self):
        super().setUp()
        self.assertEqual(self.git("remote").stdout.strip(), "")

    def test_commit_with_no_github_remote_is_recorded_as_its_full_hash(self):
        """Fails when: with no remote the commit is dropped, keeps the short hash, or gets a made-up slug."""
        # Scenario: A commit with no GitHub remote.
        short = self.first[:9]
        self.scan_ok(self.TEXT % short)
        found = self.of_kind("commit")
        self.assertEqual(len(found), 1, self.artifacts())
        body = found[0]["body"]
        self.assertEqual(body["normalized"], self.first)
        self.assertEqual(body["location"], short)

    def test_commit_with_no_github_remote_has_repo_null(self):
        """Fails when: with no remote the commit record names a repo instead of leaving `repo` null."""
        # Scenario: A commit with no GitHub remote (`repo` null; absent or JSON null both count as null).
        self.scan_ok(self.TEXT % self.first[:9])
        found = self.of_kind("commit")
        self.assertEqual(len(found), 1, self.artifacts())
        self.assertIsNone(found[0]["body"].get("repo"), found[0]["body"])

    def test_commit_with_no_github_remote_has_no_state(self):
        """Fails when: with no remote the commit record carries a `state` stamp such as pending or unknown."""
        # Scenario: A commit with no GitHub remote (no `state`; absent or JSON null both count as none).
        self.scan_ok(self.TEXT % self.first[:9])
        found = self.of_kind("commit")
        self.assertEqual(len(found), 1, self.artifacts())
        self.assertIsNone(found[0]["body"].get("state"), found[0]["body"])

    def test_commit_with_no_github_remote_prints_its_full_hash(self):
        """Fails when: with no remote the printed line is missing or does not end in the bare full hash."""
        # Scenario: A commit with no GitHub remote (the output line of the interface sheet).
        done = self.scan_ok(self.TEXT % self.first[:9])
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1, done.stdout)
        self.assertRegex(printed[0], r"^%s artifact commit %s$" % (ID, self.first))


class NonGitHubRemoteCommitTest(CommitBase):
    """The same two commits in a scratch repo whose `origin` is not on GitHub."""

    ORIGIN = "https://git.acme.test/acme/scratch.git"

    def test_commit_with_a_non_github_origin_is_recorded_as_its_full_hash_with_repo_null(self):
        """Fails when: the slug is read from an origin that is not on GitHub, so a non-GitHub host gets `owner/repo@`."""
        # Requirement: A commit or a reference with no GitHub remote is still recorded ("no GitHub remote").
        self.scan_ok("The fix landed in %s, so read it first.\n" % self.first[:9])
        found = self.of_kind("commit")
        self.assertEqual(len(found), 1, self.artifacts())
        body = found[0]["body"]
        self.assertEqual(body["normalized"], self.first)
        self.assertIsNone(body.get("repo"), body)



URL_FILES = dict(SCRATCH_FILES, **{"skills/build/SKILL.md": "# Build\n\nMade-up text.\n"})
PLAIN_URL = "https://docs.acme.test/guide/"
PATH_URL = "https://docs.acme.test/skills/build/SKILL.md"
CLAUDE_LINK = "https://claude.ai/artifact/abc123?tab=files"
LOCAL_URL = "http://localhost:8080/health"


class UrlBase(ScanBase):
    """A scratch repo that also tracks `skills/build/SKILL.md`, the path inside PATH_URL."""

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.base, "repo-urls")
        make_repo(self.repo, self.home, files=URL_FILES)

    def of_kind(self, kind):
        return [r for r in self.artifacts() if r["body"].get("kind") == kind]


class PlainUrlTest(UrlBase):
    TEXT = "The guide is at %s if you need it.\n" % PLAIN_URL

    def test_plain_url_is_recorded_as_kind_url_without_its_trailing_slash(self):
        """Fails when: a URL writes no record, or its normalized location keeps the trailing slash."""
        # Scenario: A plain URL.
        self.scan_ok(self.TEXT)
        found = self.of_kind("url")
        self.assertEqual(len(found), 1, self.artifacts())
        body = found[0]["body"]
        self.assertEqual(body["normalized"], "https://docs.acme.test/guide")
        self.assertEqual(body["location"], PLAIN_URL)
        self.assertEqual(body["author"], "owner")
        self.assertEqual(found[0]["source"], "inbox:msg-1")

    def test_plain_url_writes_only_its_url_record_and_is_not_marked_an_example(self):
        """Fails when: a plain URL also gives a path record, or is marked `maybe_example` with no example host."""
        # Scenario: A plain URL (one record; `maybe_example` only for localhost, 127.0.0.1 and example.).
        self.scan_ok(self.TEXT)
        found = self.artifacts()
        self.assertEqual([r["body"]["kind"] for r in found], ["url"], found)
        self.assertFalse(found[0]["body"].get("maybe_example"), found[0]["body"])

    def test_plain_url_prints_its_line(self):
        """Fails when: the printed line of a URL is missing or names it with its trailing slash."""
        # Scenario: A plain URL (the output line of the interface sheet).
        done = self.scan_ok(self.TEXT)
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1, done.stdout)
        self.assertRegex(printed[0], r"^%s artifact url https://docs\.acme\.test/guide$" % ID)


class PathInUrlTest(UrlBase):
    TEXT = "The rules are in %s for now.\n" % PATH_URL

    def test_path_inside_a_url_gives_one_url_record_and_no_path_record(self):
        """Fails when: the URL is not recorded, or the tracked path inside it is recorded as a path as well."""
        # Scenario: A path inside a URL is not a path.
        self.scan_ok(self.TEXT)
        found = self.of_kind("url")
        self.assertEqual(len(found), 1, self.artifacts())
        self.assertEqual(found[0]["body"]["normalized"], PATH_URL)
        self.assertEqual(self.of_kind("path"), [])

    def test_path_inside_a_url_beside_the_same_path_written_alone_gives_one_of_each(self):
        """Fails when: the masked URL hides the same path written outside it, or the URL adds a second path record."""
        # Scenario: A path inside a URL is not a path (the path written by itself still counts once).
        self.scan_ok("The rules are in %s and in skills/build/SKILL.md here.\n" % PATH_URL)
        self.assertEqual(len(self.of_kind("url")), 1, self.artifacts())
        paths = self.of_kind("path")
        self.assertEqual(len(paths), 1, self.artifacts())
        self.assertEqual(paths[0]["body"]["normalized"], "skills/build/SKILL.md")


class ClaudeLinkTest(UrlBase):
    TEXT = "The page is at %s for review.\n" % CLAUDE_LINK

    def test_claude_ai_artifact_link_is_recorded_without_its_query(self):
        """Fails when: a claude.ai link is not kind `claude_artifact`, or its normalized location keeps the query."""
        # Scenario: A claude.ai artifact link.
        self.scan_ok(self.TEXT)
        found = self.of_kind("claude_artifact")
        self.assertEqual(len(found), 1, self.artifacts())
        body = found[0]["body"]
        self.assertEqual(body["normalized"], "https://claude.ai/artifact/abc123")
        self.assertEqual(body["location"], CLAUDE_LINK)
        self.assertEqual(body["author"], "owner")

    def test_claude_ai_artifact_link_writes_no_url_record(self):
        """Fails when: a claude.ai link is recorded twice, once as `claude_artifact` and once as `url`."""
        # Scenario: A claude.ai artifact link (one record for the link).
        self.scan_ok(self.TEXT)
        found = self.artifacts()
        self.assertEqual([r["body"]["kind"] for r in found], ["claude_artifact"], found)

    def test_claude_ai_artifact_link_prints_its_line(self):
        """Fails when: the printed line of a claude.ai link is missing or keeps the query."""
        # Scenario: A claude.ai artifact link (the output line of the interface sheet).
        done = self.scan_ok(self.TEXT)
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1, done.stdout)
        self.assertRegex(printed[0], r"^%s artifact claude_artifact https://claude\.ai/artifact/abc123$" % ID)


class ExampleUrlTest(UrlBase):
    def test_localhost_url_is_recorded_as_url_marked_maybe_example(self):
        """Fails when: a localhost URL is dropped instead of kept, or is kept without the `maybe_example` mark."""
        # Scenario: An example URL.
        self.scan_ok("It answers on %s once it runs.\n" % LOCAL_URL)
        found = self.of_kind("url")
        self.assertEqual(len(found), 1, self.artifacts())
        body = found[0]["body"]
        self.assertIs(body.get("maybe_example"), True, body)
        self.assertEqual(body["normalized"], LOCAL_URL)

    def test_loopback_and_example_hosts_are_marked_maybe_example(self):
        """Fails when: only `localhost` is marked, and a URL with `127.0.0.1` or `example.` is not."""
        # Requirement: URLs are masked and kept apart from paths (`127.0.0.1` and `example.` are marked too).
        self.scan_ok("Try http://127.0.0.1:3000/status and https://www.example.org/start today.\n")
        found = self.of_kind("url")
        self.assertEqual(sorted(r["body"]["normalized"] for r in found),
                         ["http://127.0.0.1:3000/status", "https://www.example.org/start"], self.artifacts())
        for record in found:
            self.assertIs(record["body"].get("maybe_example"), True, record["body"])


class HashInUrlTest(CommitBase):
    def test_hash_inside_a_url_gives_a_url_record_and_no_commit_record(self):
        """Fails when: a URL that holds a known short hash is not recorded, or the hash inside it is recorded as a commit."""
        # Requirement: URLs are masked and kept apart from paths ("a path or a hash inside a URL").
        url = "https://ci.acme.test/builds/%s/log" % self.first[:9]
        self.scan_ok("The build log is at %s for that run.\n" % url)
        found = self.of_kind("url")
        self.assertEqual(len(found), 1, self.artifacts())
        self.assertEqual(found[0]["body"]["normalized"], url)
        self.assertEqual(self.of_kind("commit"), [])


class UrlDoneWhenTest(UrlBase):
    TEXT = "See %s and %s, and it runs on %s here.\n" % (PATH_URL, CLAUDE_LINK, LOCAL_URL)

    def test_url_claude_link_and_localhost_url_give_three_records_and_no_path(self):
        """Fails when: one of the three is missing or of the wrong kind, or the path inside a URL adds a path record."""
        # Done when: a URL, a claude.ai link with a query and a localhost URL give three records of the
        # right kinds, and no record of kind path for a path inside a URL.
        done = self.scan_ok(self.TEXT)
        found = self.artifacts()
        kinds = sorted((r["body"]["kind"], r["body"]["normalized"]) for r in found)
        self.assertEqual(kinds, [
            ("claude_artifact", "https://claude.ai/artifact/abc123"),
            ("url", LOCAL_URL),
            ("url", PATH_URL),
        ], found)
        self.assertEqual(self.of_kind("path"), [])
        self.assertEqual(len(done.stdout.splitlines()), 3, done.stdout)


PR_WORD_TEXT = "That is fixed in PR #7, so go on.\n"


class PrBase(ScanBase):
    """A scratch repo with the `origin` ORIGIN (None: no remote)."""

    ORIGIN = SCRATCH_ORIGIN

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.base, "repo-prs")
        make_repo(self.repo, self.home, origin=self.ORIGIN)

    def of_kind(self, kind):
        return [r for r in self.artifacts() if r["body"].get("kind") == kind]

    def one_pr(self):
        found = self.of_kind("pr_or_issue")
        self.assertEqual(len(found), 1, self.artifacts())
        return found[0]


class RepoReferenceTest(PrBase):
    TEXT = "The rest is tracked in acme/tools#42 for now.\n"

    def test_reference_with_a_repo_is_recorded_as_pr_or_issue_in_its_own_form(self):
        """Fails when: `owner/repo#N` writes no record, or not of kind `pr_or_issue` with the normal form `owner/repo#N`."""
        # Scenario: A reference with a repo.
        self.scan_ok(self.TEXT)
        record = self.one_pr()
        body = record["body"]
        self.assertEqual(body["normalized"], "acme/tools#42")
        self.assertEqual(body["location"], "acme/tools#42")
        self.assertEqual(body["author"], "owner")
        self.assertEqual(record["source"], "inbox:msg-1")

    def test_reference_with_a_repo_writes_only_its_pr_or_issue_record(self):
        """Fails when: `acme/tools#42` also gives a path or another record beside its `pr_or_issue` one."""
        # Scenario: A reference with a repo (one record).
        self.scan_ok(self.TEXT)
        found = self.artifacts()
        self.assertEqual([r["body"]["kind"] for r in found], ["pr_or_issue"], found)

    def test_reference_with_a_repo_names_that_repo_and_is_neither_assumed_nor_an_example(self):
        """Fails when: a reference that names its repo is marked `repo_assumed` or `maybe_example`, or `repo` is not that repo."""
        # Scenario: A reference with a repo (`repo_assumed` only with no repo; `maybe_example` only for owner/repo#123).
        self.scan_ok(self.TEXT)
        body = self.one_pr()["body"]
        self.assertEqual(body.get("repo"), "acme/tools", body)
        self.assertFalse(body.get("repo_assumed"), body)
        self.assertFalse(body.get("maybe_example"), body)

    def test_reference_with_a_repo_prints_its_line(self):
        """Fails when: the printed line of a reference is missing or not in the form `owner/repo#N`."""
        # Scenario: A reference with a repo (the output line of the interface sheet).
        done = self.scan_ok(self.TEXT)
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1, done.stdout)
        self.assertRegex(printed[0], r"^%s artifact pr_or_issue acme/tools#42$" % ID)


class PrWordTest(PrBase):
    def test_pr_word_takes_the_repo_of_the_checkout_and_is_marked_repo_assumed(self):
        """Fails when: `PR #7` writes no record, keeps no repo, or takes the checkout's repo without `repo_assumed`."""
        # Scenario: A PR word with no repo.
        self.scan_ok(PR_WORD_TEXT)
        body = self.one_pr()["body"]
        self.assertEqual(body["normalized"], "acme/scratch#7")
        self.assertIs(body.get("repo_assumed"), True, body)
        self.assertEqual(body["author"], "owner")

    def test_pr_word_names_the_repo_of_the_checkout(self):
        """Fails when: the record of `PR #7` does not hold the slug of the checkout's `origin` as `repo`."""
        # Scenario: A PR word with no repo (the `repo` field of the interface sheet).
        self.scan_ok(PR_WORD_TEXT)
        self.assertEqual(self.one_pr()["body"].get("repo"), SCRATCH_SLUG)

    def test_pr_word_prints_its_line(self):
        """Fails when: the printed line of `PR #7` is missing or does not name `acme/scratch#7`."""
        # Scenario: A PR word with no repo (the output line of the interface sheet).
        done = self.scan_ok(PR_WORD_TEXT)
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1, done.stdout)
        self.assertRegex(printed[0], r"^%s artifact pr_or_issue acme/scratch#7$" % ID)

    def test_pull_request_pull_and_issue_words_count_as_well(self):
        """Fails when: only the word `PR` is matched, and `pull request #N`, `pull #N` or `issue #N` is dropped."""
        # Requirement: Pull requests and issues share one kind (`#N` after `PR`, `pull request`, `pull` or `issue`).
        self.scan_ok("See pull request #12, then pull #13, and issue #14 is still open.\n")
        found = self.of_kind("pr_or_issue")
        self.assertEqual(sorted(r["body"]["normalized"] for r in found),
                         ["acme/scratch#12", "acme/scratch#13", "acme/scratch#14"], self.artifacts())
        for record in found:
            self.assertIs(record["body"].get("repo_assumed"), True, record["body"])


class BareNumberTest(PrBase):
    def test_bare_number_and_a_count_write_no_record(self):
        """Fails when: a `#45` with no PR word, or a count such as `3 of 10`, is recorded."""
        # Scenario: A bare number is skipped.
        done = self.scan("Please see #45 again; 3 of 10 done.\n")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.records(), [])

    def test_bare_number_beside_a_pr_word_adds_no_record(self):
        """Fails when: the matcher of `PR #N` also takes a bare `#45` in the same text, or misses the `PR #7`."""
        # Scenario: A bare number is skipped, beside a PR word: only the PR word is recorded.
        self.scan_ok("Please see #45 again; 3 of 10 done, and PR #7 holds the rest.\n")
        found = self.artifacts()
        self.assertEqual([r["body"]["normalized"] for r in found], ["acme/scratch#7"], found)


class PullLinkTest(PrBase):
    LINK = "https://github.com/acme/tools/pull/42"

    def test_pull_request_link_is_recorded_as_pr_or_issue_of_the_linked_repo(self):
        """Fails when: a GitHub pull request link is not kind `pr_or_issue` with the normal form `owner/repo#N`."""
        # Scenario: A GitHub pull request link.
        self.scan_ok("The change is at %s for review.\n" % self.LINK)
        body = self.one_pr()["body"]
        self.assertEqual(body["normalized"], "acme/tools#42")
        self.assertEqual(body["location"], self.LINK)
        self.assertEqual(body.get("repo"), "acme/tools")

    def test_pull_request_link_writes_no_url_record(self):
        """Fails when: a GitHub pull request link is recorded as a `url` as well, or instead."""
        # Scenario: A GitHub pull request link (no record of kind url).
        self.scan_ok("The change is at %s for review.\n" % self.LINK)
        found = self.artifacts()
        self.assertEqual([r["body"]["kind"] for r in found], ["pr_or_issue"], found)

    def test_issue_link_is_recorded_as_pr_or_issue_and_not_as_url(self):
        """Fails when: a GitHub issue link is kept as a `url`, or not in the normal form `owner/repo#N`."""
        # Requirement: Pull requests and issues share one kind ("a GitHub pull request or issue link").
        self.scan_ok("The report is https://github.com/acme/tools/issues/43 today.\n")
        found = self.artifacts()
        self.assertEqual([(r["body"]["kind"], r["body"]["normalized"]) for r in found],
                         [("pr_or_issue", "acme/tools#43")], found)


class ExampleReferenceTest(PrBase):
    def test_example_reference_is_recorded_marked_maybe_example(self):
        """Fails when: `owner/repo#123` is dropped instead of kept, or is kept without the `maybe_example` mark."""
        # Scenario: An example reference.
        self.scan_ok("Write it as owner/repo#123 in the text.\n")
        body = self.one_pr()["body"]
        self.assertEqual(body["normalized"], "owner/repo#123")
        self.assertIs(body.get("maybe_example"), True, body)


class NoRemotePrWordTest(PrBase):
    """`PR #7` in a scratch repo with no remote at all."""

    ORIGIN = None

    def setUp(self):
        super().setUp()
        done = subprocess.run(["git", "remote"], cwd=self.repo, env=clean_env(self.home),
                              capture_output=True, text=True, check=True)
        self.assertEqual(done.stdout.strip(), "")

    def test_pr_word_with_no_github_remote_is_recorded_as_hash_n(self):
        """Fails when: with no remote `PR #7` is dropped, or gets a made-up `owner/repo` in its normal form."""
        # Scenario: A PR word with no GitHub remote.
        self.scan_ok(PR_WORD_TEXT)
        self.assertEqual(self.one_pr()["body"]["normalized"], "#7")

    def test_pr_word_with_no_github_remote_has_repo_null(self):
        """Fails when: with no remote the record of `PR #7` names a repo instead of leaving `repo` null."""
        # Scenario: A PR word with no GitHub remote (`repo` null; absent or JSON null both count as null).
        self.scan_ok(PR_WORD_TEXT)
        body = self.one_pr()["body"]
        self.assertIsNone(body.get("repo"), body)

    def test_pr_word_with_no_github_remote_has_no_state(self):
        """Fails when: with no remote the record of `PR #7` carries a `state` such as unknown or pending."""
        # Scenario: A PR word with no GitHub remote (no `state`; absent or JSON null both count as none).
        self.scan_ok(PR_WORD_TEXT)
        body = self.one_pr()["body"]
        self.assertIsNone(body.get("state"), body)

    def test_pr_word_with_no_github_remote_calls_no_gh(self):
        """Fails when: with no remote the scan still runs the `gh` command to stamp `PR #7`."""
        # Scenario: A PR word with no GitHub remote ("no stamp": the command named by CONTEXT_GH is not run).
        calls = os.path.join(self.base, "gh-calls.txt")
        with open(self.gh, "w", encoding="utf-8") as f:
            f.write('#!/bin/sh\necho "$*" >> "%s"\nexit 1\n' % calls)
        self.scan_ok(PR_WORD_TEXT)
        self.one_pr()
        self.assertFalse(os.path.exists(calls), "the stub gh was called")

    def test_pr_word_with_no_github_remote_prints_hash_n(self):
        """Fails when: with no remote the printed line of `PR #7` is missing or does not end in `#7`."""
        # Scenario: A PR word with no GitHub remote (the output line of the interface sheet).
        done = self.scan_ok(PR_WORD_TEXT)
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1, done.stdout)
        self.assertRegex(printed[0], r"^%s artifact pr_or_issue #7$" % ID)


class NonGitHubRemotePrWordTest(PrBase):
    """`PR #7` in a scratch repo whose `origin` is not on GitHub."""

    ORIGIN = "https://git.acme.test/acme/scratch.git"

    def test_pr_word_with_a_non_github_origin_is_recorded_as_hash_n_with_repo_null(self):
        """Fails when: the repo of `PR #7` is read from an origin that is not on GitHub."""
        # Requirement: A commit or a reference with no GitHub remote is still recorded ("no GitHub remote").
        self.scan_ok(PR_WORD_TEXT)
        body = self.one_pr()["body"]
        self.assertEqual(body["normalized"], "#7")
        self.assertIsNone(body.get("repo"), body)
        self.assertIsNone(body.get("state"), body)


class PrDoneWhenTest(PrBase):
    TEXT = ("Track it in acme/tools#42; PR #7 holds the fix, the other half is "
            "https://github.com/acme/tools/pull/51, and see #45 for the old note.\n")

    def test_reference_pr_word_and_pull_link_give_one_record_each_and_bare_number_none(self):
        """Fails when: one of the three is missing, not `pr_or_issue` in the form `owner/repo#N`, or `#45` adds a record."""
        # Done when: `acme/tools#42`, `PR #7` and a pull request link each give one record of kind
        # pr_or_issue in the form owner/repo#N, and `see #45` gives none.
        done = self.scan_ok(self.TEXT)
        found = self.artifacts()
        kinds = sorted((r["body"]["kind"], r["body"]["normalized"]) for r in found)
        self.assertEqual(kinds, [
            ("pr_or_issue", "acme/scratch#7"),
            ("pr_or_issue", "acme/tools#42"),
            ("pr_or_issue", "acme/tools#51"),
        ], found)
        self.assertEqual(len(done.stdout.splitlines()), 3, done.stdout)


GH_STUB = os.path.join(ROOT, "maintainer", "fixtures", "context", "artifacts", "gh")
REF_TEXT = "The rest is tracked in acme/tools#42 for now.\n"
REF_CALL = ["pr", "view", "42", "--repo", "acme/tools", "--json", "state"]


class StateBase(PrBase):
    """CONTEXT_GH names a copy of the stub `gh` as words: the stub, its calls file, its mode and its target."""

    def setUp(self):
        super().setUp()
        self.stub = os.path.join(self.base, "bin", "gh-stub")
        shutil.copyfile(GH_STUB, self.stub)
        os.chmod(self.stub, stat.S_IRWXU)
        self.calls_file = os.path.join(self.base, "gh-calls.jsonl")
        self.use_gh("fail", "acme/tools#42")

    def use_gh(self, mode, target):
        self.gh_command = " ".join([self.stub, self.calls_file, mode, target])

    def env(self):
        env = super().env()
        env["CONTEXT_GH"] = self.gh_command
        return env

    def scan_no_stamp(self, text):
        argv = [sys.executable, SCRIPT, "scan", "--run", self.run_dir, "--source", "inbox:msg-1",
                "--author", "owner", "--repo", self.repo, "--no-stamp"]
        return subprocess.run(argv, input=text, capture_output=True, text=True, env=self.env(), cwd=self.repo)

    def stamp(self):
        argv = [sys.executable, SCRIPT, "stamp", "--run", self.run_dir]
        return subprocess.run(argv, capture_output=True, text=True, env=self.env(), cwd=self.repo)

    def calls(self):
        """The calls the stub saw, as the argv of each start line."""
        if not os.path.exists(self.calls_file):
            return []
        with open(self.calls_file, encoding="utf-8") as f:
            lines = [json.loads(x) for x in f.read().splitlines()]
        return [x["argv"] for x in lines if x["event"] == "start"]

    def replayed(self):
        sys.path.insert(0, os.path.join(ROOT, "skills", "context"))
        import context_core
        return context_core.replay(context_core.read(self.run_dir)[0])


class StubReportsStateTest(StateBase):
    def test_stub_that_prints_a_merged_state_stamps_the_record_merged(self):
        """Fails when: a scan writes the reference without a `state`, or not the lower-case state that gh printed."""
        # Scenario: The stub reports a state.
        self.use_gh("merged", "acme/tools#42")
        self.scan_ok(REF_TEXT)
        body = self.one_pr()["body"]
        self.assertEqual(body["normalized"], "acme/tools#42")
        self.assertEqual(body.get("state"), "merged", body)

    def test_stub_that_prints_an_open_state_stamps_the_record_open(self):
        """Fails when: the state is fixed to one word instead of read from the JSON that gh printed."""
        # Scenario: The stub reports a state (another state word).
        self.use_gh("open", "acme/tools#42")
        self.scan_ok(REF_TEXT)
        self.assertEqual(self.one_pr()["body"].get("state"), "open", self.one_pr()["body"])

    def test_state_is_read_through_pr_view_of_the_number_and_repo(self):
        """Fails when: the gh call is not `pr view <N> --repo <owner/repo> --json state` for the mention."""
        # Scenario: The stub reports a state (the call of the interface sheet, the stub as the outside tool).
        self.use_gh("merged", "acme/tools#42")
        self.scan_ok(REF_TEXT)
        self.assertEqual(self.calls()[:1], [REF_CALL])

    def test_issue_view_gives_the_state_when_pr_view_fails(self):
        """Fails when: a number that is an issue gets `unknown`, because `issue view` is not tried after `pr view` fails."""
        # Scenario: The stub reports a state (interface sheet: `issue view` with the same arguments when `pr view` fails).
        self.use_gh("issue-closed", "acme/tools#43")
        self.scan_ok("The report is acme/tools#43 today.\n")
        self.assertEqual(self.one_pr()["body"].get("state"), "closed", self.one_pr()["body"])

    def test_pr_word_is_stamped_through_the_repo_of_the_checkout(self):
        """Fails when: a `PR #N` with the repo of the checkout is not stamped, or is asked of gh without that repo."""
        # Scenario: The stub reports a state (a reference whose repo is assumed from the checkout).
        self.use_gh("merged", "acme/scratch#7")
        self.scan_ok(PR_WORD_TEXT)
        self.assertEqual(self.one_pr()["body"].get("state"), "merged", self.one_pr()["body"])


class StubFailsTest(StateBase):
    def test_stub_that_exits_1_gives_state_unknown_and_exit_0(self):
        """Fails when: a failing gh drops the record, leaves it with no `state`, or makes the scan exit non-zero."""
        # Scenario: The stub fails.
        self.use_gh("fail", "acme/tools#42")
        done = self.scan(REF_TEXT)
        self.assertEqual(done.returncode, 0, done.stderr)
        body = self.one_pr()["body"]
        self.assertEqual(body["normalized"], "acme/tools#42")
        self.assertEqual(body.get("state"), "unknown", body)

    def test_stub_that_prints_no_state_gives_state_unknown(self):
        """Fails when: a gh that exits 0 with no `state` in its JSON leaves the record with no state or an empty one."""
        # Requirement: The state of a pull request or issue is stamped through gh ("prints no state").
        self.use_gh("no-state", "acme/tools#42")
        done = self.scan(REF_TEXT)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.one_pr()["body"].get("state"), "unknown", self.one_pr()["body"])

    def test_stub_that_prints_no_json_gives_state_unknown(self):
        """Fails when: output that is no JSON makes the scan fail or writes a state that is not `unknown`."""
        # Requirement: The state of a pull request or issue is stamped through gh ("prints no state").
        self.use_gh("not-json", "acme/tools#42")
        done = self.scan(REF_TEXT)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.one_pr()["body"].get("state"), "unknown", self.one_pr()["body"])


class NoGhCommandTest(StateBase):
    def test_missing_command_gives_state_unknown_and_exit_0(self):
        """Fails when: a CONTEXT_GH that names no command crashes the scan, drops the record or leaves no state."""
        # Scenario: No gh command.
        self.gh_command = os.path.join(self.base, "bin", "no-such-gh")
        self.assertFalse(os.path.exists(self.gh_command))
        done = self.scan(REF_TEXT)
        self.assertEqual(done.returncode, 0, done.stderr)
        body = self.one_pr()["body"]
        self.assertEqual(body["normalized"], "acme/tools#42")
        self.assertEqual(body.get("state"), "unknown", body)


class SlowGhTest(StateBase):
    def test_gh_call_past_its_time_limit_is_stopped_and_gives_state_unknown(self):
        """Fails when: a gh call is waited for past 5 seconds, cut sooner than 5 seconds, or leaves a state not `unknown`."""
        # Scenario: A gh call past its time limit. The stub sleeps 10 seconds on each call; a call that is
        # stopped leaves no `end` line. A second call (`issue view`) after the first may add one more limit.
        self.use_gh("slow", "acme/tools#42")
        began = time.monotonic()
        done = self.scan(REF_TEXT)
        took = time.monotonic() - began
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.one_pr()["body"].get("state"), "unknown", self.one_pr()["body"])
        self.assertTrue(self.calls(), "the stub gh was not called")
        with open(self.calls_file, encoding="utf-8") as f:
            events = [json.loads(x)["event"] for x in f.read().splitlines()]
        self.assertNotIn("end", events, "a gh call ran to its end past the limit")
        self.assertGreaterEqual(took, 4.5, "the call was stopped before 5 seconds")
        self.assertLess(took, 12, "the scan waited past the limit")


class NoStampScanTest(StateBase):
    def test_scan_with_no_stamp_records_pending_and_calls_no_gh(self):
        """Fails when: `scan --no-stamp` runs gh, or records the reference with a state other than `pending`."""
        # Scenario: A scan with no stamp.
        self.use_gh("merged", "acme/tools#42")
        done = self.scan_no_stamp(REF_TEXT)
        self.assertEqual(done.returncode, 0, done.stderr)
        body = self.one_pr()["body"]
        self.assertEqual(body["normalized"], "acme/tools#42")
        self.assertEqual(body.get("state"), "pending", body)
        self.assertEqual(self.calls(), [], "the stub gh was called")


class PendingStampTest(StateBase):
    def setUp(self):
        super().setUp()
        self.use_gh("merged", "acme/tools#42")
        done = self.scan_no_stamp(REF_TEXT)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.pending = self.one_pr()
        self.assertEqual(self.pending["body"].get("state"), "pending", self.pending["body"])

    def later(self):
        found = [r for r in self.of_kind("pr_or_issue") if r["id"] != self.pending["id"]]
        self.assertEqual(len(found), 1, self.artifacts())
        return found[0]

    def test_stamp_appends_one_later_record_with_the_state_that_names_the_pending_one(self):
        """Fails when: `stamp` writes no record, more than one, or one of another place, state or with no link to the pending one."""
        # Scenario: The stamp of a pending mention.
        done = self.stamp()
        self.assertEqual(done.returncode, 0, done.stderr)
        later = self.later()
        self.assertEqual(later["type"], "artifact")
        self.assertEqual(later["body"]["kind"], "pr_or_issue")
        self.assertEqual(later["body"]["normalized"], "acme/tools#42")
        self.assertEqual(later["body"].get("state"), "merged", later["body"])
        self.assertIn(self.pending["id"], later["about"])
        records = self.records()
        self.assertLess(records.index(self.pending), [r["id"] for r in records].index(later["id"]))

    def test_stamp_leaves_the_replayed_state_of_the_place_merged(self):
        """Fails when: the later record does not chain to the pending one, so the replay keeps the place `pending`."""
        # Scenario: The stamp of a pending mention ("the replayed state of the place is merged").
        done = self.stamp()
        self.assertEqual(done.returncode, 0, done.stderr)
        state = self.replayed()
        self.assertEqual(getattr(state, "artifact_states", {}).get(self.pending["id"]), "merged")

    def test_stamp_calls_gh_once_for_the_pending_place(self):
        """Fails when: `stamp` asks gh of another place, or asks more than once for one place that `pr view` answers."""
        # Scenario: The stamp of a pending mention (one gh call under the time limit).
        done = self.stamp()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.calls(), [REF_CALL])

    def test_stamp_prints_the_line_of_the_record_it_writes(self):
        """Fails when: `stamp` prints nothing, or a line that does not name the later record."""
        # Scenario: The stamp of a pending mention (the output line of the interface sheet).
        done = self.stamp()
        self.assertEqual(done.returncode, 0, done.stderr)
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1, done.stdout)
        self.assertRegex(printed[0], r"^%s artifact pr_or_issue acme/tools#42$" % ID)
        self.assertEqual(printed[0].split(" ")[0], self.later()["id"])

    def test_stamp_with_a_failing_gh_settles_the_pending_place_as_unknown(self):
        """Fails when: a failing gh at `stamp` writes no later record, so the place stays pending, or exits non-zero."""
        # Requirement: A scan in a waiting hook never runs gh ("holds the state, or `unknown`").
        self.use_gh("fail", "acme/tools#42")
        done = self.stamp()
        self.assertEqual(done.returncode, 0, done.stderr)
        later = self.later()
        self.assertEqual(later["body"].get("state"), "unknown", later["body"])
        self.assertIn(self.pending["id"], later["about"])


class TwoPendingStampTest(StateBase):
    def test_stamp_settles_each_pending_place_with_its_own_record(self):
        """Fails when: `stamp` settles only the first pending place, or links a later record to the wrong pending one."""
        # Requirement: A scan in a waiting hook never runs gh ("for each place of the run whose newest record holds pending").
        self.use_gh("fail", "acme/tools#42")
        done = self.scan_no_stamp("Track acme/tools#42 and acme/tools#43 for now.\n")
        self.assertEqual(done.returncode, 0, done.stderr)
        pending = {r["body"]["normalized"]: r["id"] for r in self.of_kind("pr_or_issue")}
        self.assertEqual(sorted(pending), ["acme/tools#42", "acme/tools#43"], self.artifacts())
        done = self.stamp()
        self.assertEqual(done.returncode, 0, done.stderr)
        later = [r for r in self.of_kind("pr_or_issue") if r["id"] not in pending.values()]
        self.assertEqual(sorted((r["body"]["normalized"], r["body"].get("state")) for r in later),
                         [("acme/tools#42", "unknown"), ("acme/tools#43", "unknown")], self.artifacts())
        for record in later:
            self.assertIn(pending[record["body"]["normalized"]], record["about"])


class SecondStampTest(StateBase):
    def test_second_stamp_calls_no_gh_writes_nothing_and_exits_0(self):
        """Fails when: a settled place is stamped again, so a second `stamp` runs gh or appends a record."""
        # Scenario: A second stamp writes nothing.
        self.use_gh("merged", "acme/tools#42")
        done = self.scan_no_stamp(REF_TEXT)
        self.assertEqual(done.returncode, 0, done.stderr)
        first = self.stamp()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(len(self.of_kind("pr_or_issue")), 2, self.artifacts())
        before = self.records()
        os.remove(self.calls_file)
        again = self.stamp()
        self.assertEqual(again.returncode, 0, again.stderr)
        self.assertEqual(again.stdout, "")
        self.assertEqual(self.records(), before)
        self.assertEqual(self.calls(), [], "the stub gh was called")

    def test_stamp_with_no_pending_record_writes_nothing(self):
        """Fails when: `stamp` re-stamps a reference whose own scan already holds its state."""
        # Scenario: A second stamp writes nothing (a log whose references were stamped at the scan).
        self.use_gh("merged", "acme/tools#42")
        self.scan_ok(REF_TEXT)
        before = self.records()
        if os.path.exists(self.calls_file):
            os.remove(self.calls_file)
        done = self.stamp()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.records(), before)
        self.assertEqual(self.calls(), [], "the stub gh was called")


PATH_FILES = {
    "docs/guide.md": "# Guide\n\nMade-up text.\n",
    "README.md": "# Scratch\n",
    "skills/build/SKILL.md": "# Build\n",
    "maintainer/test_record.py": "# made up\n",
    "2026/notes.md": "# Notes of a year\n",
}
ALLOWED_ROOTS = ("home", "var", "tmp", "etc", "usr", "opt")


class PathRuleBase(ScanBase):
    """A scratch repo with PATH_FILES and a scratch HOME that holds `notes/plan.md`."""

    FILES = PATH_FILES

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.base, "repo-paths")
        make_repo(self.repo, self.home, files=self.FILES)
        os.makedirs(os.path.join(self.home, "notes"))
        with open(os.path.join(self.home, "notes", "plan.md"), "w", encoding="utf-8") as f:
            f.write("# Plan\n")

    def paths(self):
        return [r for r in self.artifacts() if r["body"].get("kind") == "path"]

    def need_allowed_root(self):
        top = self.repo.lstrip(os.sep).split(os.sep)[0]
        if top not in ALLOWED_ROOTS:
            self.skipTest("the temporary folder lies under /%s, a root the spec does not allow" % top)

    def assert_no_record(self, text):
        before = len(self.records())
        done = self.scan_ok(text)
        self.assertEqual(done.stdout, "", text)
        self.assertEqual(len(self.records()), before, self.artifacts())

    def assert_stamped_file(self, body):
        self.assertIs(body["exists"], True)
        self.assertIs(body["is_dir"], False)
        self.assertIsInstance(body.get("mtime"), str)
        self.assertTrue(body["mtime"])


class PlaceholderGlobDateTest(PathRuleBase):
    def test_placeholder_glob_date_and_dots_write_no_record(self):
        """Fails when: any of the four false hits of the spec, or a folder or stem cut out of one, is recorded."""
        # Scenario: A placeholder, a glob and a date.
        done = self.scan_ok("Look at skills/<name>/SKILL.md, maintainer/test_*.py, 2026/12/12 and a/b...c.md now.\n")
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.records(), [])

    def test_each_placeholder_sign_writes_no_record_of_the_word_or_its_part_before_the_sign(self):
        """Fails when: a word with a placeholder sign is recorded, or cut at the sign into the path `docs/guide`."""
        # Scenario: A placeholder, a glob and a date (each sign of the rule: < > * { } $ | ...).
        for word in ("docs/guide<n>.md", "docs/guide*.md", "docs/guide{1,2}.md", "docs/guide$N.md",
                     "docs/guide|notes.md", "docs/guide...md"):
            with self.subTest(word=word):
                self.assert_no_record("Please read %s before you go on.\n" % word)

    def test_date_shape_writes_no_record_though_its_top_folder_is_in_the_repo(self):
        """Fails when: a date passes because the repo has a top folder `2026`."""
        # Scenario: A placeholder, a glob and a date (the date rule apart from the top-folder rule).
        self.assert_no_record("The plan was made on 2026/12/12 and kept.\n")


class GlobStemTest(PathRuleBase):
    def test_glob_stem_writes_no_record(self):
        """Fails when: a stem that ends in `_` is recorded because its top folder is in the repo."""
        # Scenario: A glob stem.
        self.assert_no_record("Every file named maintainer/test_ is a test.\n")

    def test_stem_that_ends_in_a_dash_writes_no_record(self):
        """Fails when: a trailing `-` is cut off as punctuation and `docs/guide` is recorded."""
        # Scenario: A glob stem (a last stem that ends in `-`).
        self.assert_no_record("Each page docs/guide- belongs to the set.\n")


class SlicePrefixTest(PathRuleBase):
    TEXT = "The diff of S2/skills/build/SKILL.md reads well.\n"

    def test_slice_prefix_is_removed_from_the_normalized_location(self):
        """Fails when: the `S2/` prefix stays in the normal form, or the path is dropped."""
        # Scenario: A slice prefix.
        self.scan_ok(self.TEXT)
        found = self.paths()
        self.assertEqual(len(found), 1, self.artifacts())
        body = found[0]["body"]
        self.assertEqual(body["normalized"], "skills/build/SKILL.md")
        self.assertEqual(body["author"], "owner")
        self.assert_stamped_file(body)

    def test_slice_prefix_line_names_the_path_without_it(self):
        """Fails when: the printed line keeps the `S2/` prefix."""
        # Scenario: A slice prefix (the printed line).
        done = self.scan_ok(self.TEXT)
        self.assertRegex(done.stdout, r"^%s artifact path skills/build/SKILL\.md\n$" % ID)

    def test_slice_prefix_of_two_digits_is_removed(self):
        """Fails when: only a one-digit slice number is taken as a prefix."""
        # Scenario: A slice prefix (S<n> with n of two digits).
        self.scan_ok("The diff of S12/docs/guide.md reads well.\n")
        self.assertEqual([r["body"]["normalized"] for r in self.paths()], ["docs/guide.md"])


class AbsoluteFragmentTest(PathRuleBase):
    FILES = dict(PATH_FILES, **{"foo/bar/baz.md": "# made up\n"})

    def test_absolute_fragment_writes_no_record_beside_a_path_under_an_allowed_root(self):
        """Fails when: `/foo/bar/baz.md` is recorded (also as the repo file foo/bar/baz.md), or every absolute
        path is dropped."""
        # Scenario: An absolute fragment. The absolute path of a repo file beside it shows that only the
        # fragment is dropped.
        self.need_allowed_root()
        self.scan_ok("The route /foo/bar/baz.md is not %s at all.\n" % os.path.join(self.repo, "docs", "guide.md"))
        found = self.paths()
        self.assertEqual([r["body"]["normalized"] for r in found], ["docs/guide.md"], self.artifacts())
        self.assertNotIn("/foo/bar/baz.md", [r["body"]["location"] for r in self.artifacts()])
        self.assertNotIn("foo/bar/baz.md", [r["body"]["normalized"] for r in self.artifacts()])


class AbsoluteInRepoTest(PathRuleBase):
    def test_absolute_path_inside_the_repo_is_normalized_to_its_repo_path(self):
        """Fails when: an absolute path inside the repo is dropped or kept absolute in the normal form."""
        # Scenario: An absolute path inside the repo.
        self.need_allowed_root()
        absolute = os.path.join(self.repo, "docs", "guide.md")
        self.scan_ok("Please read %s before you go on.\n" % absolute)
        found = self.paths()
        self.assertEqual(len(found), 1, self.artifacts())
        body = found[0]["body"]
        self.assertEqual(body["normalized"], "docs/guide.md")
        self.assertEqual(body["location"], absolute)
        self.assert_stamped_file(body)

    def test_absolute_path_inside_the_repo_prints_its_repo_path(self):
        """Fails when: the printed line names the absolute path instead of the repo path."""
        # Scenario: An absolute path inside the repo (the printed line).
        self.need_allowed_root()
        done = self.scan_ok("Please read %s before you go on.\n" % os.path.join(self.repo, "docs", "guide.md"))
        self.assertRegex(done.stdout, r"^%s artifact path docs/guide\.md\n$" % ID)


class HomePathTest(PathRuleBase):
    TEXT = "My own plan is in ~/notes/plan.md for now.\n"

    def test_tilde_path_is_normalized_under_home_with_its_stamps(self):
        """Fails when: a tilde path is dropped, or its normal form is not `<home>/notes/plan.md`."""
        # Scenario: A path under the home folder.
        self.scan_ok(self.TEXT)
        found = self.paths()
        self.assertEqual(len(found), 1, self.artifacts())
        body = found[0]["body"]
        self.assertEqual(body["normalized"], "<home>/notes/plan.md")
        self.assertEqual(body["location"], "~/notes/plan.md")
        self.assert_stamped_file(body)

    def test_tilde_path_prints_its_home_form(self):
        """Fails when: the printed line names the tilde form or the scratch home folder."""
        # Scenario: A path under the home folder (the printed line).
        done = self.scan_ok(self.TEXT)
        self.assertRegex(done.stdout, r"^%s artifact path <home>/notes/plan\.md\n$" % ID)
        self.assertNotIn(self.home, done.stdout)


class GonePathTest(PathRuleBase):
    def test_path_that_is_gone_is_recorded_with_exists_false_and_no_mtime(self):
        """Fails when: an absent path is dropped, stamped as present, or given a `mtime`."""
        # Scenario: A path that is gone.
        self.scan_ok("It used to live in docs/moved.md last week.\n")
        found = self.paths()
        self.assertEqual(len(found), 1, self.artifacts())
        body = found[0]["body"]
        self.assertEqual(body["normalized"], "docs/moved.md")
        self.assertIs(body["exists"], False)
        self.assertNotIn("mtime", body)

    def test_gone_path_in_absolute_and_tilde_forms_is_still_recorded(self):
        """Fails when: an absent absolute or tilde path is dropped because it cannot be resolved."""
        # Scenario: A path that is gone (in the normal forms of this slice).
        self.need_allowed_root()
        absolute = os.path.join(self.repo, "docs", "moved.md")
        self.scan_ok("It used to live in %s and in ~/notes/gone.md last week.\n" % absolute)
        found = {r["body"]["normalized"]: r["body"] for r in self.paths()}
        self.assertEqual(sorted(found), ["<home>/notes/gone.md", "docs/moved.md"], self.artifacts())
        for body in found.values():
            self.assertIs(body["exists"], False)
            self.assertNotIn("mtime", body)


class FolderTest(PathRuleBase):
    TEXT = "Every page in docs/ is made up.\n"

    def test_folder_is_recorded_with_is_dir_true(self):
        """Fails when: a word that ends in `/` is dropped, or a folder is stamped `is_dir` false."""
        # Scenario: A folder.
        self.scan_ok(self.TEXT)
        found = self.paths()
        self.assertEqual(len(found), 1, self.artifacts())
        body = found[0]["body"]
        self.assertIn(body["normalized"], ("docs", "docs/"))
        self.assertIs(body["is_dir"], True)
        self.assertIs(body["exists"], True)
        self.assertIsInstance(body.get("mtime"), str)

    def test_folder_prints_its_line(self):
        """Fails when: a folder is recorded but no line is printed for it."""
        # Scenario: A folder (the printed line).
        done = self.scan_ok(self.TEXT)
        self.assertRegex(done.stdout, r"^%s artifact path docs/?\n$" % ID)


class PathRulesDoneWhenTest(PathRuleBase):
    def test_false_hits_write_nothing_and_the_four_forms_are_recorded_with_their_stamps(self):
        """Fails when: a false hit adds a record, or one of the four normal forms or its stamps is wrong."""
        # Done when: the placeholder, glob, date, stem and fragment texts write no record, and an absolute
        # path inside the repo, a path under the home folder, an absent path and a folder are recorded in
        # their normal forms with their stamps.
        self.need_allowed_root()
        text = ("Skip skills/<name>/SKILL.md, maintainer/test_*.py, 2026/12/12, a/b...c.md, maintainer/test_ "
                "and /foo/bar/baz.md.\nKeep %s, ~/notes/plan.md, docs/moved.md and docs/ in mind.\n"
                % os.path.join(self.repo, "docs", "guide.md"))
        done = self.scan_ok(text)
        self.assertEqual(len(done.stdout.splitlines()), 4, done.stdout)
        found = {r["body"]["normalized"].rstrip("/"): r["body"] for r in self.artifacts()}
        self.assertEqual(sorted(found), ["<home>/notes/plan.md", "docs", "docs/guide.md", "docs/moved.md"],
                         self.artifacts())
        self.assertTrue(all(b["kind"] == "path" for b in found.values()))
        self.assert_stamped_file(found["docs/guide.md"])
        self.assert_stamped_file(found["<home>/notes/plan.md"])
        self.assertIs(found["docs/moved.md"]["exists"], False)
        self.assertNotIn("mtime", found["docs/moved.md"])
        self.assertIs(found["docs"]["is_dir"], True)
        self.assertIs(found["docs"]["exists"], True)


BARE_FILES = {
    "README.md": "# Scratch\n",
    "docs/guide.md": "# Guide\n\nMade-up text.\n",
    "kit/AGENTS.md": "# Made-up rules\n",
    "docs/design.md": "# Made-up design\n",
    "openspec/changes/alpha/design.md": "# Alpha\n",
    "openspec/changes/beta/design.md": "# Beta\n",
    "docs/redesign.md": "# Not a candidate\n",
}
DESIGN_CANDIDATES = ["docs/design.md", "openspec/changes/alpha/design.md", "openspec/changes/beta/design.md"]


class BareNameBase(ScanBase):
    """A scratch repo with BARE_FILES, and an untracked `gates.json` in its work tree."""

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.base, "repo-bare")
        make_repo(self.repo, self.home, files=BARE_FILES)
        with open(os.path.join(self.repo, "gates.json"), "w", encoding="utf-8") as f:
            f.write("{}\n")
        tracked = subprocess.run(["git", "ls-files"], cwd=self.repo, env=clean_env(self.home),
                                 capture_output=True, text=True, check=True).stdout.split()
        self.assertEqual(sorted(tracked), sorted(BARE_FILES))

    def paths(self):
        return [r for r in self.artifacts() if r["body"].get("kind") == "path"]


class OneTrackedFileTest(BareNameBase):
    TEXT = "Please read AGENTS.md before you go on.\n"

    def test_bare_name_of_one_tracked_file_is_recorded_with_the_path_of_that_file(self):
        """Fails when: a bare name is dropped, kept as written instead of the tracked path, or not kind `path`."""
        # Scenario: One tracked file. Done when: a bare name of one tracked file is recorded with its path.
        self.scan_ok(self.TEXT)
        found = self.artifacts()
        self.assertEqual(len(found), 1, found)
        record = found[0]
        body = record["body"]
        self.assertEqual(body["kind"], "path")
        self.assertEqual(body["location"], "AGENTS.md")
        self.assertEqual(body["normalized"], "kit/AGENTS.md")
        self.assertEqual(body["author"], "owner")
        self.assertEqual(record["source"], "inbox:msg-1")

    def test_bare_name_of_one_tracked_file_has_the_stamps_of_that_file_and_is_not_ambiguous(self):
        """Fails when: the stamps are taken of the name at the repo root, where no file lies, or one file is `ambiguous`."""
        # Scenario: One tracked file (a path record holds `exists`, `mtime` and `is_dir`; `ambiguous` only for several).
        self.scan_ok(self.TEXT)
        found = self.paths()
        self.assertEqual(len(found), 1, self.artifacts())
        body = found[0]["body"]
        self.assertIs(body["exists"], True)
        self.assertIs(body["is_dir"], False)
        self.assertIsInstance(body.get("mtime"), str)
        self.assertTrue(body["mtime"])
        self.assertFalse(body.get("ambiguous"), body)

    def test_bare_name_of_one_tracked_file_prints_the_line_of_its_path(self):
        """Fails when: no line is printed for a bare name, or the line names it as written instead of by its path."""
        # Scenario: One tracked file (the output line of the interface sheet).
        done = self.scan_ok(self.TEXT)
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1, done.stdout)
        self.assertRegex(printed[0], r"^%s artifact path kit/AGENTS\.md$" % ID)


class SeveralTrackedFilesTest(BareNameBase):
    TEXT = "The plan is in `design.md`, as before.\n"

    def test_bare_name_of_three_tracked_files_gives_one_record_marked_ambiguous_with_three_candidates(self):
        """Fails when: a name of several files is dropped, split into one record per file, not marked `ambiguous`,
        or lists other than the three tracked paths of that name (such as `docs/redesign.md`)."""
        # Scenario: Several tracked files. Done when: a name of three tracked files is recorded `ambiguous`
        # with three candidates.
        self.scan_ok(self.TEXT)
        found = self.artifacts()
        self.assertEqual(len(found), 1, found)
        body = found[0]["body"]
        self.assertIs(body.get("ambiguous"), True, body)
        self.assertIsInstance(body.get("candidates"), list, body)
        self.assertEqual(sorted(body["candidates"]), DESIGN_CANDIDATES)

    def test_bare_name_of_three_tracked_files_is_a_path_record_as_written(self):
        """Fails when: the ambiguous record is not kind `path`, or does not keep the name as written."""
        # Scenario: Several tracked files (the record of a bare file name, as the requirement names it).
        self.scan_ok(self.TEXT)
        found = self.artifacts()
        self.assertEqual(len(found), 1, found)
        body = found[0]["body"]
        self.assertEqual(body["kind"], "path")
        self.assertEqual(body["location"], "design.md")
        self.assertEqual(body["author"], "owner")
        self.assertEqual(found[0]["source"], "inbox:msg-1")

    def test_bare_name_of_three_tracked_files_prints_one_line(self):
        """Fails when: the ambiguous record prints no line, or one line for each candidate."""
        # Scenario: Several tracked files (the output line of the interface sheet: one line per record written).
        done = self.scan_ok(self.TEXT)
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1, done.stdout)
        self.assertRegex(printed[0], r"^%s artifact path \S+$" % ID)
        self.assertEqual(printed[0].split(" ")[0], self.artifacts()[0]["id"])


class NoTrackedFileTest(BareNameBase):
    def test_bare_name_that_no_tracked_file_has_writes_no_record(self):
        """Fails when: a bare name is recorded though `git ls-files` lists no file of that name."""
        # Scenario: No tracked file. Guard: no bare name is recorded before this slice, and the rule keeps it so.
        done = self.scan("The gates live in gates.json for now.\n")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.records(), [])

    def test_untracked_bare_name_beside_a_tracked_one_adds_no_record(self):
        """Fails when: the untracked `gates.json` in the work tree is recorded, or the tracked `AGENTS.md` is not."""
        # Scenario: No tracked file, beside one tracked file: only the tracked name is recorded.
        self.scan_ok("The gates live in gates.json; AGENTS.md holds the rules.\n")
        found = self.artifacts()
        self.assertEqual([(r["body"]["kind"], r["body"]["normalized"]) for r in found],
                         [("path", "kit/AGENTS.md")], found)


class BareNameDoneWhenTest(BareNameBase):
    def test_one_tracked_three_tracked_and_untracked_names_give_two_records(self):
        """Fails when: one of the two names that the repo tracks is missing or wrong, or `gates.json` adds a record."""
        # Done when: a bare name of one tracked file is recorded with its path, a name of three tracked files is
        # recorded `ambiguous` with three candidates, and a name no file has writes no record.
        done = self.scan_ok("Read AGENTS.md, then design.md, and leave gates.json alone.\n")
        self.assertEqual(len(done.stdout.splitlines()), 2, done.stdout)
        found = {r["body"]["location"]: r["body"] for r in self.artifacts()}
        self.assertEqual(sorted(found), ["AGENTS.md", "design.md"], self.artifacts())
        self.assertEqual(found["AGENTS.md"]["normalized"], "kit/AGENTS.md")
        self.assertFalse(found["AGENTS.md"].get("ambiguous"), found["AGENTS.md"])
        self.assertIs(found["design.md"].get("ambiguous"), True, found["design.md"])
        self.assertEqual(sorted(found["design.md"].get("candidates") or []), DESIGN_CANDIDATES)
        self.assertTrue(all(b["kind"] == "path" for b in found.values()))



MSG_ID = "msg_01HXTESTSCANREF00000000000"
SESSION_UUID = "3f2a9c1e-7b4d-4e8a-9c2f-1a2b3c4d5e6f"
LINK_UUID = "9d8c7b6a-5f4e-4d3c-8b2a-0f1e2d3c4b5a"
FENCE = "`" * 3


class FenceBase(ScanBase):
    """A scratch repo with URL_FILES (one `guide.md`, `skills/build/SKILL.md`) and the `origin` SCRATCH_ORIGIN."""

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.base, "repo-fences")
        make_repo(self.repo, self.home, files=URL_FILES, origin=SCRATCH_ORIGIN)

    def of_kind(self, kind):
        return [r for r in self.artifacts() if r["body"].get("kind") == kind]

    def by_normalized(self):
        found = {}
        for record in self.artifacts():
            found.setdefault(record["body"]["normalized"], []).append(record["body"])
        return found

    def one_body(self, normalized):
        found = self.by_normalized().get(normalized, [])
        self.assertEqual(len(found), 1, self.artifacts())
        return found[0]


class FenceTest(FenceBase):
    TEXT = ("Run this:\n\n%s\ncat docs/guide.md\n%s\n\nThen read `skills/build/SKILL.md` in full.\n"
            % (FENCE, FENCE))

    def test_mention_in_a_fence_is_marked_in_fence_and_one_in_inline_code_is_not(self):
        """Fails when: the path in the fenced block has no `in_fence` true, or the path in inline code is marked."""
        # Scenario: A mention in a fence.
        self.scan_ok(self.TEXT)
        self.assertIs(self.one_body("docs/guide.md").get("in_fence"), True, self.artifacts())
        self.assertFalse(self.one_body("skills/build/SKILL.md").get("in_fence"), self.artifacts())

    def test_fence_with_a_language_word_marks_its_mention_in_fence(self):
        """Fails when: a fence that opens with a language word (as agents write it) is not read as a fence."""
        # Scenario: A mention in a fence (a fence line with a language word).
        self.scan_ok("Run this:\n\n%sbash\ncat docs/guide.md\n%s\n" % (FENCE, FENCE))
        self.assertIs(self.one_body("docs/guide.md").get("in_fence"), True, self.artifacts())

    def test_mention_after_the_fence_closes_is_not_marked_in_fence(self):
        """Fails when: the closing fence line does not end the block, so a mention in prose after it is marked."""
        # Scenario: A mention in a fence (the mark ends with the block).
        self.scan_ok("%s\ncat docs/guide.md\n%s\n\nNow skills/build/SKILL.md is next.\n" % (FENCE, FENCE))
        self.assertIs(self.one_body("docs/guide.md").get("in_fence"), True, self.artifacts())
        self.assertFalse(self.one_body("skills/build/SKILL.md").get("in_fence"), self.artifacts())

    def test_url_and_reference_in_a_fence_are_marked_in_fence(self):
        """Fails when: only paths get the mark, so a URL or a pull request reference in a fenced block is unmarked."""
        # Requirement: Fences, repeats and ids ("a mention inside a fenced code block").
        self.scan_ok("%s\ncurl https://docs.acme.test/guide\ngh pr view acme/tools#42\n%s\n" % (FENCE, FENCE))
        self.assertIs(self.one_body("https://docs.acme.test/guide").get("in_fence"), True, self.artifacts())
        self.assertIs(self.one_body("acme/tools#42").get("in_fence"), True, self.artifacts())


class NamedTwiceTest(FenceBase):
    def test_location_named_three_times_in_three_forms_gives_one_record(self):
        """Fails when: a repeat of the path, the path with a line number or its bare name writes a record of its own,
        though each names the one location `docs/guide.md`."""
        # Scenario: A location named twice (named three times: the same words twice, then with a line number and
        # as a bare name).
        done = self.scan_ok("Read docs/guide.md, then `docs/guide.md` again; see docs/guide.md:12 and keep guide.md open.\n")
        self.assertEqual(len(done.stdout.splitlines()), 1, done.stdout)
        found = self.of_kind("path")
        self.assertEqual([r["body"]["normalized"] for r in found], ["docs/guide.md"], self.artifacts())

    def test_pull_request_named_by_reference_and_by_link_gives_one_record(self):
        """Fails when: `acme/tools#42` and its pull request link give two records of the one place `acme/tools#42`."""
        # Scenario: A location named twice (a pull request by reference and by link).
        done = self.scan_ok("See acme/tools#42, that is https://github.com/acme/tools/pull/42 on GitHub.\n")
        self.assertEqual(len(done.stdout.splitlines()), 1, done.stdout)
        self.assertEqual([r["body"]["normalized"] for r in self.of_kind("pr_or_issue")], ["acme/tools#42"],
                         self.artifacts())


class SecondScanTest(FenceBase):
    TEXT = ("Read docs/guide.md and https://docs.acme.test/guide/ first, then acme/tools#42.\n")

    def test_second_scan_of_the_same_text_and_source_writes_nothing_and_prints_nothing(self):
        """Fails when: the one record per location and source is kept only inside one run of `scan`, not against
        the records already in the log."""
        # Scenario: A second scan of the same text.
        first = self.scan_ok(self.TEXT)
        self.assertEqual(len(first.stdout.splitlines()), 3, first.stdout)
        before = self.records()
        again = self.scan_ok(self.TEXT)
        self.assertEqual(again.stdout, "")
        self.assertEqual(self.records(), before)

    def test_second_scan_with_another_source_writes_the_records_of_that_source(self):
        """Fails when: the check against the log ignores the source, so a second message that names the same places
        writes nothing, or a repeat of the first source writes again."""
        # Requirement: Fences, repeats and ids ("one record for each location and source").
        self.scan_ok(self.TEXT)
        self.scan_ok(self.TEXT)
        other = self.scan_ok(self.TEXT, source="inbox:msg-2")
        self.assertEqual(len(other.stdout.splitlines()), 3, other.stdout)
        sources = sorted((r["source"], r["body"]["normalized"]) for r in self.artifacts())
        places = ["acme/tools#42", "docs/guide.md", "https://docs.acme.test/guide"]
        self.assertEqual(sources, sorted([("inbox:msg-1", p) for p in places] + [("inbox:msg-2", p) for p in places]))


class InboxMessageIdTest(FenceBase):
    TEXT = "The plan is in %s of the thread.\n" % MSG_ID

    def test_msg_id_of_26_characters_is_recorded_as_other_inbox_message_ref(self):
        """Fails when: a `msg_` id writes no record, or one of another kind, subkind or normal form."""
        # Scenario: An Inbox message id.
        self.scan_ok(self.TEXT)
        found = self.artifacts()
        self.assertEqual(len(found), 1, found)
        body = found[0]["body"]
        self.assertEqual(body["kind"], "other")
        self.assertEqual(body.get("subkind"), "inbox_message_ref")
        self.assertEqual(body["location"], MSG_ID)
        self.assertEqual(body["normalized"], "inbox:" + MSG_ID)
        self.assertEqual(body["author"], "owner")
        self.assertEqual(found[0]["source"], "inbox:msg-1")

    def test_msg_id_prints_its_line(self):
        """Fails when: the record of a `msg_` id is written but its output line is missing or names another form."""
        # Scenario: An Inbox message id (the output line of the interface sheet).
        done = self.scan_ok(self.TEXT)
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1, done.stdout)
        self.assertRegex(printed[0], r"^%s artifact other inbox:%s$" % (ID, MSG_ID))

    def test_msg_word_of_another_length_writes_no_record(self):
        """Fails when: the matcher takes any `msg_` word, or a part of a longer one, beside the 26-character id."""
        # Scenario: An Inbox message id ("a `msg_` id of 26 characters").
        self.scan_ok("Compare %s with msg_01HXSHORT and %sX here.\n" % (MSG_ID, MSG_ID))
        found = self.of_kind("other")
        self.assertEqual([r["body"]["normalized"] for r in found], ["inbox:" + MSG_ID], self.artifacts())


class SessionIdTest(FenceBase):
    TEXT = "That came up in session %s yesterday.\n" % SESSION_UUID

    def test_uuid_is_recorded_as_other_session_id(self):
        """Fails when: a UUID writes no record, or one of another kind, subkind or normal form."""
        # Scenario: A session id.
        self.scan_ok(self.TEXT)
        found = self.artifacts()
        self.assertEqual(len(found), 1, found)
        body = found[0]["body"]
        self.assertEqual(body["kind"], "other")
        self.assertEqual(body.get("subkind"), "session_id")
        self.assertEqual(body["location"], SESSION_UUID)
        self.assertEqual(body["normalized"], "session:" + SESSION_UUID)
        self.assertEqual(body["author"], "owner")

    def test_uuid_prints_its_line(self):
        """Fails when: the record of a UUID is written but its output line is missing or names another form."""
        # Scenario: A session id (the output line of the interface sheet).
        done = self.scan_ok(self.TEXT)
        printed = done.stdout.splitlines()
        self.assertEqual(len(printed), 1, done.stdout)
        self.assertRegex(printed[0], r"^%s artifact other session:%s$" % (ID, SESSION_UUID))

    def test_uuid_inside_a_url_is_not_a_session_id(self):
        """Fails when: the UUID matcher reads the text before URLs are masked, so the id inside a claude.ai link
        gives a second `session_id` record."""
        # Requirement: URLs are masked and kept apart from paths ("before any other matcher runs").
        self.scan_ok("Session %s made https://claude.ai/artifact/%s for us.\n" % (SESSION_UUID, LINK_UUID))
        found = [r["body"] for r in self.of_kind("other")]
        self.assertEqual([(b.get("subkind"), b["normalized"]) for b in found],
                         [("session_id", "session:" + SESSION_UUID)], self.artifacts())
        self.assertEqual(len(self.of_kind("claude_artifact")), 1, self.artifacts())


class FencesRepeatsIdsDoneWhenTest(FenceBase):
    TEXT = ("Run this:\n\n%s\ncat docs/guide.md\n%s\n\nThen `skills/build/SKILL.md` and skills/build/SKILL.md again,\n"
            "from %s in session %s.\n" % (FENCE, FENCE, MSG_ID, SESSION_UUID))

    def test_fence_mark_one_record_per_location_and_both_ids_and_a_second_scan_writes_nothing(self):
        """Fails when: one of the four records is missing, doubled or wrongly marked, or a second scan adds one."""
        # Done when: a fenced mention is marked `in_fence` and an inline one is not, a location named twice or
        # scanned twice gives one record, and a `msg_` id and a UUID are recorded as kind `other`.
        first = self.scan_ok(self.TEXT)
        self.assertEqual(len(first.stdout.splitlines()), 4, first.stdout)
        self.assertIs(self.one_body("docs/guide.md").get("in_fence"), True)
        self.assertFalse(self.one_body("skills/build/SKILL.md").get("in_fence"))
        self.assertEqual(self.one_body("inbox:" + MSG_ID)["kind"], "other")
        self.assertEqual(self.one_body("session:" + SESSION_UUID)["kind"], "other")
        before = self.records()
        again = self.scan_ok(self.TEXT)
        self.assertEqual(again.stdout, "")
        self.assertEqual(self.records(), before)


TRANSCRIPT_FIXTURES = os.path.join(ROOT, "maintainer", "fixtures", "context", "artifacts", "transcript")
SESSION_ID = "5b1e7c2a-3d4f-4a6b-8c9d-0e1f2a3b4c5d"  # made up, as in the fixtures
OTHER_SESSION_ID = "c4d5e6f7-a8b9-4c0d-9e1f-2a3b4c5d6e7f"
AGENT_ID = "a5d2e8f1c3b7a9e4"
MISSING_SESSION_ID = "0d0d0d0d-1e1e-4f2f-8a3a-4b4b4b4b4b4b"
EARLY = "2026-12-14T09:00:00Z"  # before every line of the fixtures
SECOND_LINE_TIME = "2026-12-14T10:01:00Z"  # the time of line 2 of the session's fixture, in the clock form
TRANSCRIPT_FILES = dict(URL_FILES, **{"docs/plan.md": "# Plan\n\nMade-up text.\n"})


def transcript_source(line, agent=None):
    """The source of a record of a line of the session's file, or of the sub-agent's file."""
    return "transcript:%s%s#%d" % (SESSION_ID, "/" + agent if agent else "", line)


class TranscriptBase(ScanBase):
    """A scratch repo with TRANSCRIPT_FILES in one commit, `docs/notes.md` in a second, and the `origin`
    SCRATCH_ORIGIN; the fixture transcripts copied into Claude Code's project folder under the scratch HOME."""

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.base, "repo-transcript")
        make_repo(self.repo, self.home, files=TRANSCRIPT_FILES, origin=SCRATCH_ORIGIN)
        with open(os.path.join(self.repo, "docs", "notes.md"), "w", encoding="utf-8") as f:
            f.write("# Notes\n")
        self.git("add", "-A")
        self.git("-c", "user.name=Scratch", "-c", "user.email=scratch.test", "-c", "commit.gpgsign=false",
                 "commit", "-q", "-m", "second")
        self.first = self.git("rev-parse", "HEAD~1").stdout.strip()
        self.second = self.git("rev-parse", "HEAD").stdout.strip()
        self.assertRegex(self.first, r"^[0-9a-f]{40}$")
        self.assertRegex(self.second, r"^[0-9a-f]{40}$")
        projects = os.path.join(self.home, ".claude", "projects")
        project = os.path.join(projects, "".join(c if c.isascii() and c.isalnum() else "-" for c in self.repo))
        self.place("session.jsonl", os.path.join(project, SESSION_ID + ".jsonl"))
        subagents = os.path.join(project, SESSION_ID, "subagents")
        self.place("subagent.jsonl", os.path.join(subagents, "agent-%s.jsonl" % AGENT_ID))
        self.place("subagent.meta.json", os.path.join(subagents, "agent-%s.meta.json" % AGENT_ID))
        self.place("other-session.jsonl", os.path.join(projects, "-scratch-other-project", OTHER_SESSION_ID + ".jsonl"))

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, env=clean_env(self.home), check=True,
                              capture_output=True, text=True)

    def place(self, name, target):
        """Copy a fixture to `target`, with the short hashes of the scratch repo's commits filled in."""
        with open(os.path.join(TRANSCRIPT_FIXTURES, name), encoding="utf-8") as f:
            text = f.read()
        text = text.replace("{{FIRST}}", self.first[:9]).replace("{{SECOND}}", self.second[:9])
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            f.write(text)

    def env(self):
        env = super().env()
        env.pop("CLAUDE_CONFIG_DIR", None)
        return env

    def transcript(self, session=SESSION_ID, since=EARLY):
        argv = [sys.executable, SCRIPT, "transcript", "--run", self.run_dir, "--session", session,
                "--since", since, "--repo", self.repo]
        return subprocess.run(argv, capture_output=True, text=True, env=self.env(), cwd=self.repo)

    def transcript_ok(self, **kw):
        done = self.transcript(**kw)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done

    def triples(self):
        """(kind, normalized, author, source) of each artifact record, in the order of the log."""
        return [(r["body"].get("kind"), r["body"].get("normalized"), r["body"].get("author"), r.get("source"))
                for r in self.artifacts()]

    def from_line(self, source):
        return [t for t in self.triples() if t[3] == source]


class TranscriptLinesTest(TranscriptBase):
    def test_user_assistant_and_tool_lines_give_records_with_the_author_of_each_line(self):
        """Fails when: a record takes another author than the kind of its line (owner for a user line, agent for an
        assistant line, tool for a tool result), or another source than the session and its line."""
        # Scenario: User, assistant and tool lines.
        self.transcript_ok()
        found = self.triples()
        self.assertIn(("path", "skills/build/SKILL.md", "owner", transcript_source(1)), found)
        self.assertIn(("path", "docs/plan.md", "agent", transcript_source(2)), found)
        self.assertIn(("commit", "%s@%s" % (SCRATCH_SLUG, self.first), "tool", transcript_source(3)), found)

    def test_each_record_of_a_line_prints_its_line(self):
        """Fails when: a record of a transcript is written but its output line is missing or names another form."""
        # Scenario: User, assistant and tool lines (the output line of the interface sheet).
        done = self.transcript_ok()
        printed = done.stdout.splitlines()
        ids = {r["id"]: r for r in self.artifacts()}
        self.assertEqual(len(printed), len(ids), done.stdout)
        for line in printed:
            self.assertRegex(line, r"^%s artifact \S+ \S+$" % ID)
            record_id, _, kind, normalized = line.split(" ")
            self.assertIn(record_id, ids, line)
            self.assertEqual((kind, normalized), (ids[record_id]["body"]["kind"], ids[record_id]["body"]["normalized"]))
        self.assertTrue(any(line.endswith(" artifact path skills/build/SKILL.md") for line in printed), done.stdout)


class TranscriptToolOutputTest(TranscriptBase):
    def test_paths_listed_in_a_tool_result_write_no_path_record_for_that_line(self):
        """Fails when: the path matcher runs on a tool result, so a file listing writes `path` records."""
        # Scenario: Paths in tool output. Line 5 is a tool result that lists docs/guide.md and docs/notes.md, two
        # paths no other line names.
        self.transcript_ok()
        self.assertEqual([t for t in self.from_line(transcript_source(5)) if t[0] == "path"], [], self.triples())
        self.assertNotIn("docs/guide.md", [t[1] for t in self.triples()], self.triples())
        self.assertNotIn("docs/notes.md", [t[1] for t in self.triples()], self.triples())

    def test_tool_result_keeps_only_commits_prs_issues_and_artifact_links(self):
        """Fails when: a tool result writes a record of a kind other than commit, pull request or issue and claude.ai
        artifact link (here a plain URL, a path and an Inbox message id), or drops one of those kinds."""
        # Requirement: A transcript is read by the kind of its line ("From a tool result it SHALL record only
        # commits, pull requests, issues and claude.ai artifact links"). Line 6 is a tool result whose content is a
        # list of text blocks.
        self.transcript_ok()
        self.assertEqual(sorted(self.from_line(transcript_source(6))),
                         [("claude_artifact", "https://claude.ai/artifact/abc123", "tool", transcript_source(6)),
                          ("pr_or_issue", "acme/tools#42", "tool", transcript_source(6))], self.triples())


class TranscriptPrLinkTest(TranscriptBase):
    def test_pr_link_line_is_one_pr_or_issue_record_by_the_session(self):
        """Fails when: a `pr-link` line writes no record, more than one, or one with another place or author."""
        # Scenario: A pr-link line. Line 7 is the `pr-link` line for acme/scratch and number 9.
        self.transcript_ok()
        self.assertEqual(self.from_line(transcript_source(7)),
                         [("pr_or_issue", "acme/scratch#9", "session", transcript_source(7))], self.triples())
        self.assertEqual([t for t in self.triples() if t[1] == "acme/scratch#9"],
                         [("pr_or_issue", "acme/scratch#9", "session", transcript_source(7))])


class TranscriptSinceTest(TranscriptBase):
    def test_line_before_since_writes_no_record_and_the_line_at_since_does(self):
        """Fails when: `--since` is ignored, so line 1 (before it) writes its path, or a line at the time of
        `--since` itself is dropped."""
        # Scenario: Lines before the start time. Line 1 names skills/build/SKILL.md; `--since` is the time of line 2.
        self.transcript_ok(since=SECOND_LINE_TIME)
        self.assertEqual(self.from_line(transcript_source(1)), [], self.triples())
        self.assertNotIn(("path", "skills/build/SKILL.md", "owner", transcript_source(1)), self.triples())
        self.assertIn(("path", "docs/plan.md", "agent", transcript_source(2)), self.triples())


class TranscriptSubAgentTest(TranscriptBase):
    def test_sub_agent_commit_is_recorded_by_agent_with_the_source_of_its_file_and_line(self):
        """Fails when: the sub-agent's file is not read, or its record takes the source of the session's own file,
        another line, or another author than `agent`."""
        # Scenario: A sub-agent's transcript. Line 2 of the sub-agent's file is an assistant line that names the
        # newest commit of the scratch repo.
        self.transcript_ok()
        self.assertIn(("commit", "%s@%s" % (SCRATCH_SLUG, self.second), "agent", transcript_source(2, AGENT_ID)),
                      self.triples())
        self.assertEqual([t for t in self.triples() if t[3].startswith("transcript:%s/" % SESSION_ID)],
                         [("commit", "%s@%s" % (SCRATCH_SLUG, self.second), "agent", transcript_source(2, AGENT_ID))])


class NoTranscriptTest(TranscriptBase):
    def test_session_with_no_transcript_file_exits_2_and_writes_no_record(self):
        """Fails when: a session id with no file in the project folder exits 0 or 1, or writes a record."""
        # Scenario: No transcript for the session.
        done = self.transcript(session=MISSING_SESSION_ID)
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.records(), [])

    def test_home_with_no_project_folder_exits_2_and_writes_no_record(self):
        """Fails when: a missing project folder of Claude Code crashes the command or exits 0."""
        # Scenario: No transcript for the session (no project folder at all under the home folder).
        shutil.rmtree(os.path.join(self.home, ".claude"))
        done = self.transcript()
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(self.records(), [])


class TranscriptDoneWhenTest(TranscriptBase):
    def test_fixture_transcript_gives_the_records_of_each_line_and_a_missing_session_exits_2(self):
        """Fails when: a mention of a line is missing or takes another author, a tool result writes a kind other
        than the four, the envelope of a line (its uuids, its ids), the meta file or another session's file adds
        a record, or a session with no transcript does not exit 2."""
        # Done when: `transcript` on the fixture transcript records the mentions of each line with the author of
        # the line, records only commits, pull requests, issues and artifact links from a tool result, and exits 2
        # for a session with no transcript.
        done = self.transcript_ok()
        first = "%s@%s" % (SCRATCH_SLUG, self.first)
        second = "%s@%s" % (SCRATCH_SLUG, self.second)
        expected = [
            ("path", "skills/build/SKILL.md", "owner", transcript_source(1)),
            ("path", "docs/plan.md", "agent", transcript_source(2)),
            ("commit", second, "tool", transcript_source(3)),
            ("commit", first, "tool", transcript_source(3)),
            ("claude_artifact", "https://claude.ai/artifact/abc123", "tool", transcript_source(6)),
            ("pr_or_issue", "acme/tools#42", "tool", transcript_source(6)),
            ("pr_or_issue", "acme/scratch#9", "session", transcript_source(7)),
            ("commit", second, "agent", transcript_source(2, AGENT_ID)),
        ]
        self.assertEqual(sorted(self.triples()), sorted(expected))
        self.assertEqual(len(done.stdout.splitlines()), len(expected), done.stdout)
        before = self.records()
        missing = self.transcript(session=MISSING_SESSION_ID)
        self.assertEqual(missing.returncode, 2, missing.stderr)
        self.assertEqual(self.records(), before)


INBOX_READER = os.path.join(ROOT, "skills", "context", "context-inbox.py")
RECORD = os.path.join(ROOT, "skills", "context", "context-record.py")
INBOX_DATA = os.path.join(ROOT, "maintainer", "fixtures", "context", "inbox", "data")
INBOX_LINES = os.path.join(ROOT, "maintainer", "fixtures", "context", "artifacts", "inbox")
INBOX_PROJECT = "wombat-repo-3f9a1c2b7d4e"  # the project of the fixture data whose root is the scratch checkout
LINKED_THREAD = "msg_01HXTESTLINKED00000000000"
OWNER_MESSAGE = "msg_01HXTESTSCANOWNER000000000"
AGENT_MESSAGE = "msg_01HXTESTSCANAGENT000000000"
UNLINKED_MESSAGE = "msg_01HXTESTSCANUNLINKED000000"


class InboxHandOverBase(ScanBase):
    """The scratch repo of ScanBase with the `origin` SCRATCH_ORIGIN, as the working folder of `context-inbox read`,
    and a copy of the fixture data of the Inbox reader in a scratch data folder, whose project `wombat-repo` names
    the scratch repo as its root. A test appends the cases of INBOX_LINES that it needs to that project's
    `messages.jsonl` and sets `seq.json` to the newest seq. The run links the thread LINKED_THREAD."""

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.base, "repo-inbox")
        make_repo(self.repo, self.home, origin=SCRATCH_ORIGIN)
        self.commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, env=clean_env(self.home),
                                     check=True, capture_output=True, text=True).stdout.strip()
        self.assertRegex(self.commit, r"^[0-9a-f]{40}$")
        self.data = os.path.join(self.base, "pdata-inbox")
        shutil.copytree(INBOX_DATA, self.data)
        for folder, _dirs, files in os.walk(self.data):
            for name in files:
                if name == "project.json":
                    path = os.path.join(folder, name)
                    with open(path, encoding="utf-8") as f:
                        text = f.read()
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(text.replace("__ROOT__", json.dumps(self.repo)[1:-1]))
        self.run_dir = os.path.join(self.home, ".i2c", "runs", self.repo.replace("/", "-"), "s10-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")
        linked = subprocess.run([sys.executable, RECORD, "add", "event", "--kind", "thread", "--thread", LINKED_THREAD,
                                 "--run", self.run_dir], capture_output=True, text=True, env=self.env(), cwd=self.repo)
        self.assertEqual(linked.returncode, 0, linked.stderr)

    def env(self):
        env = super().env()
        env["PLANNOTATOR_DATA_DIR"] = self.data
        return env

    def append(self, *cases):
        """Append the lines of each case to the project's messages, the commit's short hash filled in."""
        with open(os.path.join(self.data, "inbox", "seq.json"), encoding="utf-8") as f:
            newest = json.load(f)["seq"]
        for case in cases:
            with open(os.path.join(INBOX_LINES, case + ".jsonl"), encoding="utf-8") as f:
                text = f.read().replace("{{FIRST}}", self.commit[:9])
            newest = max([newest] + [json.loads(x)["seq"] for x in text.splitlines() if x])
            with open(os.path.join(self.data, "inbox", "projects", INBOX_PROJECT, "messages.jsonl"), "a",
                      encoding="utf-8") as f:
                f.write(text)
        with open(os.path.join(self.data, "inbox", "seq.json"), "w", encoding="utf-8") as f:
            f.write('{"seq":%d}\n' % newest)

    def read_inbox(self):
        done = subprocess.run([sys.executable, INBOX_READER, "read", "--run", self.run_dir, "--data-dir", self.data],
                              capture_output=True, text=True, env=self.env(), cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done

    def from_start(self):
        """Make the next read start from the first line again: the run's Inbox cursor is gone."""
        os.remove(os.path.join(self.run_dir, "inbox-cursor.json"))

    def mentions(self):
        """The artifact records of the log other than attachments, which the reader writes itself."""
        return [r for r in self.artifacts() if r["body"].get("kind") != "attachment"]


class OwnerMessageHandOverTest(InboxHandOverBase):
    def test_message_of_the_owner_gives_one_path_record_by_the_owner(self):
        """Fails when: the reader hands no message of a person to the extractor, hands it with another author than
        `owner` or a source that does not name the message, writes the path twice, or hands over a message of a
        thread that the run never linked."""
        # Scenario: A message of the owner.
        self.append("owner", "unlinked")
        self.read_inbox()
        paths = [r for r in self.mentions() if r["body"].get("kind") == "path"]
        self.assertEqual(len(paths), 1, paths)
        body = paths[0]["body"]
        self.assertEqual(body["normalized"], "docs/guide.md")
        self.assertEqual(body["author"], "owner")
        self.assertEqual(paths[0]["source"], "inbox:" + OWNER_MESSAGE)
        self.assertFalse([r for r in self.records() if UNLINKED_MESSAGE in str(r.get("source"))])


class AgentMessageHandOverTest(InboxHandOverBase):
    def test_message_of_an_agent_gives_one_commit_record_by_the_agent(self):
        """Fails when: the reader hands no message of an agent to the extractor, or hands it with another author
        than `agent`, or the commit it names is not recorded once in its normal form."""
        # Scenario: A message of an agent.
        self.append("agent")
        self.read_inbox()
        commits = [r for r in self.mentions() if r["body"].get("kind") == "commit"]
        self.assertEqual(len(commits), 1, commits)
        body = commits[0]["body"]
        self.assertEqual(body["author"], "agent")
        self.assertEqual(body["normalized"], "%s@%s" % (SCRATCH_SLUG, self.commit))
        self.assertEqual(commits[0]["source"], "inbox:" + AGENT_MESSAGE)


class MessageReadAgainTest(InboxHandOverBase):
    def test_read_from_the_start_again_writes_no_second_artifact_record(self):
        """Fails when: a second read from the first line hands a message over again and writes a second record
        of a location that the log already holds for it."""
        # Scenario: A message read again.
        self.append("owner", "agent")
        self.read_inbox()
        first = self.mentions()
        self.assertEqual(sorted(r["body"]["kind"] for r in first), ["commit", "path"], first)
        self.from_start()
        self.read_inbox()
        self.assertEqual(self.mentions(), first)

    def test_later_snapshot_of_a_message_writes_no_second_artifact_record(self):
        """Fails when: a later line of the same message (Plannotator writes a new snapshot of a message when it
        changes) is handed over as a new message and writes a second record of the same location."""
        # Scenario: A message read again (the reader reads the message a second time in its later snapshot).
        self.append("owner")
        self.read_inbox()
        first = self.mentions()
        self.assertEqual(len(first), 1, first)
        self.append("owner-again")
        self.read_inbox()
        self.assertEqual(self.mentions(), first)


class InboxHandOverDoneWhenTest(InboxHandOverBase):
    def test_fixture_lines_give_the_records_of_both_authors_and_a_second_read_writes_none(self):
        """Fails when: the message of a person or of an agent writes no artifact record or one with the wrong
        author, or a second read from the start writes any artifact record."""
        # Done when: `context-inbox read` on fixture Inbox lines writes the artifact records of a person's message
        # and of an agent's message with the right authors, and a second read from the start writes none.
        self.append("owner", "agent")
        self.read_inbox()
        found = sorted((r["body"]["kind"], r["body"]["normalized"], r["body"]["author"], r["source"])
                       for r in self.mentions())
        self.assertEqual(found, sorted([
            ("path", "docs/guide.md", "owner", "inbox:" + OWNER_MESSAGE),
            ("commit", "%s@%s" % (SCRATCH_SLUG, self.commit), "agent", "inbox:" + AGENT_MESSAGE),
        ]))
        before = [r for r in self.records() if r["type"] == "artifact"]
        self.from_start()
        self.read_inbox()
        self.assertEqual([r for r in self.records() if r["type"] == "artifact"], before)


PRIVATE_PHRASE = "private plan words"


class PrivateBase(ScanBase):
    """A scratch repo with PATH_FILES and the `origin` acme/scratch, and a scratch HOME that holds `notes/plan.md`."""

    ORIGIN = "https://github.com/acme/scratch.git"

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.base, "repo-private")
        make_repo(self.repo, self.home, files=PATH_FILES, origin=self.ORIGIN)
        os.makedirs(os.path.join(self.home, "notes"))
        with open(os.path.join(self.home, "notes", "plan.md"), "w", encoding="utf-8") as f:
            f.write("# Plan\n")
        self.commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, env=clean_env(self.home),
                                     check=True, capture_output=True, text=True).stdout.strip()

    def log_lines(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log, encoding="utf-8") as f:
            return f.read().splitlines()

    def need_allowed_root(self):
        top = self.home.lstrip(os.sep).split(os.sep)[0]
        if top not in ALLOWED_ROOTS:
            self.skipTest("the temporary folder lies under /%s, a root the spec does not allow" % top)

    def markers(self):
        """Every file named `marker` in the scratch folder or in the root of this repo."""
        found = [os.path.join(top, name) for top, _, names in os.walk(self.base) for name in names
                 if name == "marker"]
        if os.path.exists(os.path.join(ROOT, "marker")):
            found.append(os.path.join(ROOT, "marker"))
        return found

    def normalized(self):
        return sorted(r["body"]["normalized"] for r in self.artifacts())


class NoTextAroundTest(PrivateBase):
    TEXT = "Before the %s go out, please read docs/guide.md and keep the %s to us.\n" % (
        PRIVATE_PHRASE, PRIVATE_PHRASE)

    def test_phrase_around_the_mention_is_in_no_line_of_the_log(self):
        """Fails when: a record keeps the sentence, a window of text around the mention, or the message itself."""
        # Scenario: No text around the mention.
        self.scan_ok(self.TEXT)
        self.assertEqual(self.normalized(), ["docs/guide.md"], self.artifacts())
        lines = self.log_lines()
        self.assertTrue(lines)
        for line in lines:
            self.assertNotIn(PRIVATE_PHRASE, line)
            self.assertNotIn("private", line)

    def test_phrase_is_in_no_printed_line(self):
        """Fails when: the printed line of the record carries text of the message beside the mention."""
        # Scenario: No text around the mention (the printed line).
        done = self.scan_ok(self.TEXT)
        self.assertRegex(done.stdout, r"^%s artifact path docs/guide\.md\n$" % ID)
        self.assertNotIn("private", done.stdout + done.stderr)

    def test_phrase_on_the_lines_of_a_fence_with_the_mention_is_in_no_line_of_the_log(self):
        """Fails when: a mention in a fence keeps the fence, its lines or its info string in its record."""
        # Scenario: No text around the mention (the mention inside a fence, which the record marks with in_fence).
        text = "Look:\n```private-plan-words\n%s: docs/guide.md\n```\n" % PRIVATE_PHRASE
        self.scan_ok(text)
        self.assertEqual(self.normalized(), ["docs/guide.md"], self.artifacts())
        for line in self.log_lines():
            self.assertNotIn("private", line)

    def test_phrase_beside_mentions_of_every_kind_is_in_no_line_of_the_log(self):
        """Fails when: a commit, a pull request, a URL or a bare name keeps text of its sentence in its record."""
        # Scenario: No text around the mention (beside a mention of each other kind of the extractor).
        text = ("The %s name commit %s, then PR #7, then https://docs.example.org/guide/ and README.md, "
                "all %s.\n" % (PRIVATE_PHRASE, self.commit[:9], PRIVATE_PHRASE))
        self.scan_ok(text)
        kinds = sorted(r["body"]["kind"] for r in self.artifacts())
        self.assertEqual(kinds, ["commit", "path", "pr_or_issue", "url"], self.artifacts())
        for line in self.log_lines():
            self.assertNotIn("private", line)


class HomePathMentionTest(PrivateBase):
    def text(self):
        return "My own plan is in %s for now.\n" % os.path.join(self.home, "notes", "plan.md")

    def test_absolute_home_path_is_in_no_line_of_the_log_and_its_location_is_under_home(self):
        """Fails when: the location as written keeps the absolute home folder, or any field of a line holds it."""
        # Scenario: A home path in a mention.
        self.need_allowed_root()
        self.scan_ok(self.text())
        found = [r for r in self.artifacts() if r["body"].get("kind") == "path"]
        self.assertEqual(len(found), 1, self.artifacts())
        body = found[0]["body"]
        self.assertEqual(body["location"], "<home>/notes/plan.md")
        self.assertEqual(body["normalized"], "<home>/notes/plan.md")
        lines = self.log_lines()
        self.assertTrue(lines)
        for line in lines:
            self.assertNotIn(self.home, line)

    def test_absolute_home_path_is_in_no_printed_line(self):
        """Fails when: the printed line names the home folder of the test."""
        # Scenario: A home path in a mention (the printed line).
        self.need_allowed_root()
        done = self.scan_ok(self.text())
        self.assertRegex(done.stdout, r"^%s artifact path <home>/notes/plan\.md\n$" % ID)
        self.assertNotIn(self.home, done.stdout)

    def test_absolute_home_path_of_a_gone_file_is_in_no_line_of_the_log(self):
        """Fails when: a path under the home folder that does not exist keeps the home folder in its record."""
        # Scenario: A home path in a mention (a path that is gone, so no stamp reads the file).
        self.need_allowed_root()
        self.scan_ok("It used to live in %s last week.\n" % os.path.join(self.home, "notes", "gone.md"))
        found = [r["body"] for r in self.artifacts() if r["body"].get("kind") == "path"]
        self.assertEqual([(b["location"], b["normalized"]) for b in found],
                         [("<home>/notes/gone.md", "<home>/notes/gone.md")], self.artifacts())
        for line in self.log_lines():
            self.assertNotIn(self.home, line)


class ShellCharactersTest(PrivateBase):
    def setUp(self):
        super().setUp()
        self.assertEqual(self.markers(), [])

    def test_command_substitution_and_backticks_make_no_marker_and_exit_0(self):
        """Fails when: any part of the text reaches a shell, so `touch marker` runs, or the text is refused."""
        # Scenario: Shell characters in a text.
        done = self.scan("Run $(touch marker) and then `touch marker` on docs/guide.md now.\n")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.markers(), [])
        self.assertEqual(self.normalized(), ["docs/guide.md"], self.artifacts())

    def test_shell_characters_beside_a_commit_and_a_pull_request_make_no_marker(self):
        """Fails when: the text beside a commit (resolved through git) or a pull request (stamped through `gh`)
        reaches a shell on its way to either command."""
        # Scenario: Shell characters in a text (beside the mentions that run git and gh).
        text = ("See %s;touch marker and PR #7 `touch marker`, then $(touch marker) | touch marker "
                "&& touch marker.\n" % self.commit[:9])
        done = self.scan(text)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.markers(), [])
        kinds = sorted(r["body"]["kind"] for r in self.artifacts())
        self.assertEqual(kinds, ["commit", "pr_or_issue"], self.artifacts())

    def test_shell_characters_inside_a_path_word_make_no_marker_and_exit_0(self):
        """Fails when: a word that looks like a path but holds `$(...)` or backticks is checked through a shell."""
        # Scenario: Shell characters in a text (inside a word that the path matcher reads).
        done = self.scan("Read docs/$(touch marker).md and docs/`touch marker`.md please.\n")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.markers(), [])


class NoPrivateContentDoneWhenTest(PrivateBase):
    def test_message_with_private_words_a_home_path_and_shell_characters_leaves_none_of_them(self):
        """Fails when: a line of the log holds the made-up private words or the home folder, a file made by the
        shell characters exists, the command exits other than 0, or the mentions of the message are not recorded."""
        # Done when: after a scan of a message with made-up private words, a home path and shell characters, no
        # line of the log holds the words or the home folder and no file made by the shell characters exists.
        self.need_allowed_root()
        self.assertEqual(self.markers(), [])
        text = ("The %s: read docs/guide.md and %s, then run $(touch marker) and `touch marker`.\n"
                % (PRIVATE_PHRASE, os.path.join(self.home, "notes", "plan.md")))
        done = self.scan(text)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.normalized(), ["<home>/notes/plan.md", "docs/guide.md"], self.artifacts())
        lines = self.log_lines()
        self.assertTrue(lines)
        for line in lines:
            self.assertNotIn(PRIVATE_PHRASE, line)
            self.assertNotIn("private", line)
            self.assertNotIn(self.home, line)
        self.assertEqual(self.markers(), [])


# Fix round 1 (after verify pass 1).


class WrongSourceTest(ScanBase):
    TEXT = "Please read docs/guide.md before you go on.\n"

    def test_source_with_no_kind_exits_2_and_writes_no_record(self):
        """Fails when: a `--source` with no `<kind>:` part reaches the core, which refuses it, so the scan exits 1."""
        # Scenario: A wrong source (`nowhere`).
        done = self.scan(self.TEXT, source="nowhere")
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(self.records(), [])

    def test_source_of_an_unknown_kind_exits_2_and_writes_no_record(self):
        """Fails when: a `--source` whose kind is no source kind of the core reaches the core, so the scan exits 1."""
        # Scenario: A wrong source (`mail:msg-1`).
        done = self.scan(self.TEXT, source="mail:msg-1")
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(self.records(), [])

    def test_wrong_source_with_a_text_of_no_mention_exits_2(self):
        """Fails when: the source is checked only when a record is written, so a text with no mention exits 0."""
        # Requirement: A wrong source is a wrong call ("check its `--source` before it reads the text").
        for source in ("nowhere", "mail:msg-1"):
            with self.subTest(source=source):
                done = self.scan("Thanks, that reads well.\n", source=source)
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertEqual(self.records(), [])


class PathAnchorTest(PrBase):
    def test_path_with_an_anchor_under_a_top_folder_is_no_pull_request(self):
        """Fails when: `docs/guide#2`, whose owner part `docs` is a top folder of the checkout, is recorded as a
        pull request or issue of the repo `docs/guide`."""
        # Scenario: A path with an anchor.
        self.scan_ok("The steps are in docs/guide#2 for now.\n")
        self.assertEqual(self.of_kind("pr_or_issue"), [], self.artifacts())

    def test_reference_beside_a_path_with_an_anchor_is_still_recorded(self):
        """Fails when: the top-folder rule drops every `owner/repo#N`, so `acme/tools#42` beside `docs/guide#2`
        is lost as well."""
        # Requirement: A path with an anchor is no pull request (only an owner part that is a top folder).
        self.scan_ok("The steps are in docs/guide#2, tracked in acme/tools#42.\n")
        self.assertEqual([r["body"]["normalized"] for r in self.of_kind("pr_or_issue")], ["acme/tools#42"],
                         self.artifacts())

    def test_path_with_an_anchor_is_recorded_as_a_path_without_its_anchor(self):
        """Fails when: `docs/guide#2` is recorded as a path that keeps its anchor in `normalized`, or as no path."""
        # Scenario: A path with an anchor ("the log holds one record of kind `path` with the normalized location
        # `docs/guide`").
        self.scan_ok("The steps are in docs/guide#2 for now.\n")
        self.assertEqual([r["body"]["normalized"] for r in self.of_kind("path")], ["docs/guide"], self.artifacts())

    def test_file_path_with_an_anchor_is_the_tracked_file(self):
        """Fails when: the anchor of `docs/guide.md#intro` stays in `normalized`, so the record does not name the
        tracked file `docs/guide.md` and its `exists` is false."""
        # Scenario: A file path with an anchor.
        self.scan_ok("The intro is in docs/guide.md#intro for now.\n")
        found = self.of_kind("path")
        self.assertEqual([r["body"]["normalized"] for r in found], ["docs/guide.md"], self.artifacts())
        self.assertIs(found[0]["body"]["exists"], True, found[0])


class NoRemoteNotAssumedTest(NoRemotePrWordTest):
    def test_pr_word_with_no_github_remote_is_not_marked_repo_assumed(self):
        """Fails when: with no remote `PR #7` is still marked `repo_assumed`, though no repo was assumed."""
        # Scenario: A PR word with no GitHub remote (no `repo_assumed`; absent or false both count as none).
        self.scan_ok(PR_WORD_TEXT)
        body = self.one_pr()["body"]
        self.assertEqual(body["normalized"], "#7")
        self.assertFalse(body.get("repo_assumed"), body)


class NonGitHubRemoteNotAssumedTest(NonGitHubRemotePrWordTest):
    def test_pr_word_with_a_non_github_origin_is_not_marked_repo_assumed(self):
        """Fails when: with an origin that is not on GitHub `PR #7` is still marked `repo_assumed`."""
        # Requirement: A commit or a reference with no GitHub remote is still recorded ("not marked `repo_assumed`").
        self.scan_ok(PR_WORD_TEXT)
        body = self.one_pr()["body"]
        self.assertEqual(body["normalized"], "#7")
        self.assertFalse(body.get("repo_assumed"), body)


BACKSLASH = "\\"


class JsonEscapeTest(PathRuleBase):
    FILES = dict(PATH_FILES, **{"docs/notes.md": "# Notes\n"})

    def assert_clean(self):
        found = self.paths()
        self.assertEqual(sorted(r["body"]["normalized"] for r in found), ["docs/guide.md", "docs/notes.md"],
                         self.artifacts())
        for record in found:
            for field in ("location", "normalized"):
                self.assertFalse(record["body"][field].endswith((BACKSLASH, "n")), record["body"])

    def test_backslash_n_and_a_lone_backslash_at_the_end_of_a_word_are_not_part_of_the_path(self):
        """Fails when: a JSON escape at the end of a word stays in the path, so `docs/guide.md` and a backslash
        and `n` is recorded as a path that ends in `n`, or `docs/notes.md` and a backslash as one that ends in it."""
        # Scenario: JSON escapes at the end of a word.
        self.scan_ok("Read docs/guide.md%sn then docs/notes.md%s to go on.\n" % (BACKSLASH, BACKSLASH))
        self.assert_clean()

    def test_two_backslashes_before_a_letter_at_the_end_of_a_word_are_not_part_of_the_path(self):
        """Fails when: only one backslash is removed, so a word that ends in two backslashes and `n` keeps one."""
        # Requirement: JSON escapes and the repo root are not paths ("one or more backslashes, each alone or
        # before a letter, as in `plan.md\\n`").
        self.scan_ok("Read docs/guide.md%sn then docs/notes.md%s to go on.\n" % (BACKSLASH * 2, BACKSLASH * 2))
        self.assert_clean()

    def test_json_escape_of_a_line_break_inside_a_word_ends_the_word(self):
        """Fails when: an escape of a line break inside a word does not end it, so `docs/guide.md`, a backslash and
        `n` twice and `Next` is recorded as one path that holds the escapes and `Next`."""
        # Scenario: A JSON escape inside a word.
        self.scan_ok("Read docs/guide.md%sn%snNext to go on.\n" % (BACKSLASH, BACKSLASH))
        self.assertEqual([r["body"]["normalized"] for r in self.paths()], ["docs/guide.md"], self.artifacts())

    def test_json_escapes_of_a_tab_a_carriage_return_and_several_backslashes_inside_a_word_end_the_word(self):
        """Fails when: only the escape of a line break after one backslash ends a word, so the escape of a tab or a
        carriage return, or two backslashes before `n` or `t`, stays in the path with the word after it."""
        # Requirement: JSON escapes and the repo root are not paths ("A JSON escape of a line break or a tab (`\\n`,
        # `\\r` or `\\t`, after one or more backslashes) inside a word SHALL end the word").
        for escape in (BACKSLASH + "t", BACKSLASH + "r", BACKSLASH * 2 + "n", BACKSLASH * 2 + "t"):
            with self.subTest(escape=escape):
                before = len(self.paths())
                self.scan_ok("Read docs/guide.md%sNext to go on.\n" % escape, source="inbox:msg-%d" % before)
                found = self.paths()[before:]
                self.assertEqual([r["body"]["normalized"] for r in found], ["docs/guide.md"], self.artifacts())

    def test_path_after_a_json_escape_of_a_line_break_inside_a_word_is_recorded_as_well(self):
        """Fails when: the escape ends the word but the text after it is cut, so `docs/guide.md`, a backslash, `n`
        and `docs/notes.md` with no space give only `docs/guide.md`, or the second path keeps the escape."""
        # Scenario: A path after a JSON escape.
        self.scan_ok("Read docs/guide.md%sndocs/notes.md to go on.\n" % BACKSLASH)
        found = self.paths()
        self.assertEqual(len(found), 2, self.artifacts())
        self.assert_clean()
        for record in found:
            self.assertNotIn(BACKSLASH, record["body"]["location"], record["body"])

    def test_path_after_a_json_escape_of_a_tab_a_carriage_return_or_several_backslashes_is_recorded_as_well(self):
        """Fails when: only the text after one backslash and `n` is read as a word of its own, so a path after the
        escape of a tab or a carriage return, or after two backslashes before `n` or `t`, is lost."""
        # Requirement: JSON escapes and the repo root are not paths ("A JSON escape of a line break or a tab (`\\n`,
        # `\\r` or `\\t`, after one or more backslashes) inside a word SHALL end the word, and the text after it SHALL
        # be read as a word of its own").
        for escape in (BACKSLASH + "t", BACKSLASH + "r", BACKSLASH * 2 + "n", BACKSLASH * 2 + "t"):
            with self.subTest(escape=escape):
                before = len(self.paths())
                self.scan_ok("Read docs/guide.md%sdocs/notes.md to go on.\n" % escape, source="inbox:msg-%d" % before)
                found = self.paths()[before:]
                self.assertEqual(sorted(r["body"]["normalized"] for r in found), ["docs/guide.md", "docs/notes.md"],
                                 self.artifacts())


class RepoRootTest(PathRuleBase):
    def test_absolute_path_of_the_root_of_the_repo_writes_no_path_record(self):
        """Fails when: the absolute path of the repo's root is recorded as a path whose normal form is `.`."""
        # Scenario: The root of the repo.
        self.need_allowed_root()
        self.scan_ok("The checkout is %s and the guide is docs/guide.md.\n" % self.repo)
        self.assertEqual([r["body"]["normalized"] for r in self.paths()], ["docs/guide.md"], self.artifacts())
        self.assertNotIn(".", [r["body"]["normalized"] for r in self.artifacts()])


HARNESS_SESSION_ID = "7e6d5c4b-3a29-4f18-8e07-d6c5b4a39281"  # made up, as in the fixtures of harness/
HARNESS_AGENT_ID = "b6e3f9a2d4c8b0f5"
HARNESS_LINES = {1: "isMeta", 2: "isCompactSummary", 3: "origin task-notification", 4: "origin peer",
                 5: "origin plugin", 6: "text that starts with <task-notification>"}
HUMAN_LINE = 7


def harness_source(line, agent=None):
    return "transcript:%s%s#%d" % (HARNESS_SESSION_ID, "/" + agent if agent else "", line)


class HarnessBase(TranscriptBase):
    """TranscriptBase with the harness fixtures as a session of their own in the same project folder."""

    def setUp(self):
        super().setUp()
        projects = os.path.join(self.home, ".claude", "projects")
        project = os.path.join(projects, "".join(c if c.isascii() and c.isalnum() else "-" for c in self.repo))
        self.place(os.path.join("harness", "session.jsonl"), os.path.join(project, HARNESS_SESSION_ID + ".jsonl"))
        subagents = os.path.join(project, HARNESS_SESSION_ID, "subagents")
        self.place(os.path.join("harness", "subagent.jsonl"),
                   os.path.join(subagents, "agent-%s.jsonl" % HARNESS_AGENT_ID))
        self.place(os.path.join("harness", "subagent.meta.json"),
                   os.path.join(subagents, "agent-%s.meta.json" % HARNESS_AGENT_ID))


class HarnessLinesTest(HarnessBase):
    def test_harness_lines_write_no_record_and_a_human_line_is_the_owners(self):
        """Fails when: a user line marked `isMeta` or `isCompactSummary`, one whose `origin` kind is not `human`, or
        a text that starts with `<task-notification>` writes a record as the owner's, or the line whose `origin`
        kind is `human` writes none or takes another author than `owner`."""
        # Scenario: Harness lines. Lines 1 to 6 of harness/session.jsonl each name docs/guide.md; line 7 has the
        # `origin` kind `human` and names docs/plan.md.
        self.transcript_ok(session=HARNESS_SESSION_ID)
        for line, shape in HARNESS_LINES.items():
            with self.subTest(line=line, shape=shape):
                self.assertEqual(self.from_line(harness_source(line)), [], self.triples())
        self.assertEqual(self.from_line(harness_source(HUMAN_LINE)),
                         [("path", "docs/plan.md", "owner", harness_source(HUMAN_LINE))], self.triples())


class SubAgentPromptTest(HarnessBase):
    def test_first_user_line_of_a_sub_agent_is_recorded_by_the_agent(self):
        """Fails when: the prompt of a sub-agent (the first user line of its file) is credited to the owner, or
        its record takes another source than the sub-agent's file and line."""
        # Scenario: A sub-agent's prompt. Line 1 of harness/subagent.jsonl is a user line that names docs/guide.md.
        self.transcript_ok(session=HARNESS_SESSION_ID)
        self.assertEqual(self.from_line(harness_source(1, HARNESS_AGENT_ID)),
                         [("path", "docs/guide.md", "agent", harness_source(1, HARNESS_AGENT_ID))], self.triples())
        self.assertNotIn("owner", [t[2] for t in self.triples() if t[1] == "docs/guide.md"], self.triples())


class ConfigDirTest(TranscriptBase):
    def test_transcript_is_read_from_the_projects_folder_of_claude_config_dir_guard(self):
        """Guard (the code reads CLAUDE_CONFIG_DIR before this round). Fails when: `transcript` looks only under
        the `.claude` folder of the home folder, so a session whose file lies under CLAUDE_CONFIG_DIR exits 2."""
        # Scenario: The folder of Claude Code from the environment. The session's files move from the home
        # folder's `.claude` to a scratch folder that CLAUDE_CONFIG_DIR names.
        config = os.path.join(self.base, "claude-config")
        shutil.move(os.path.join(self.home, ".claude"), config)
        self.assertFalse(os.path.exists(os.path.join(self.home, ".claude")))
        env = self.env()
        env["CLAUDE_CONFIG_DIR"] = config
        argv = [sys.executable, SCRIPT, "transcript", "--run", self.run_dir, "--session", SESSION_ID,
                "--since", EARLY, "--repo", self.repo]
        done = subprocess.run(argv, capture_output=True, text=True, env=env, cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(("path", "skills/build/SKILL.md", "owner", transcript_source(1)), self.triples())
        self.assertIn(("path", "docs/plan.md", "agent", transcript_source(2)), self.triples())


class SinceNoTimeTest(TranscriptBase):
    def test_since_that_is_no_time_exits_2_and_writes_no_record_guard(self):
        """Guard (the code refuses such a `--since` before this round). Fails when: `--since yesterday` is
        ignored, so every line is read and the command exits 0 with records."""
        # Scenario: A start time that is no time.
        done = self.transcript(since="yesterday")
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.records(), [])


THIRD_MESSAGE = "msg_01HXTESTSCANTHIRD000000000"
FOURTH_MESSAGE = "msg_01HXTESTSCANFOURTH00000000"
STUB_EXTRACTOR = """import json, os, sys, time
here = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
source = args[args.index("--source") + 1]
sys.stdin.read()
with open(os.path.join(here, "calls.txt"), "a", encoding="utf-8") as f:
    f.write(source + "\\n")
with open(os.path.join(here, "mode.json"), encoding="utf-8") as f:
    mode = json.load(f)
time.sleep(mode["sleep"])
picked = mode["only"] is None or source in mode["only"]
if picked and mode.get("print"):
    print(mode["print"])
sys.exit(mode["exit"] if picked else 0)
"""


class StubExtractorBase(InboxHandOverBase):
    """InboxHandOverBase with a copy of the reader and the core in a temporary folder, beside the stub extractor
    STUB_EXTRACTOR in place of `context-artifacts.py`."""

    def setUp(self):
        super().setUp()
        self.tool = os.path.join(self.base, "tool")
        os.makedirs(self.tool)
        shutil.copy(INBOX_READER, os.path.join(self.tool, "context-inbox.py"))
        shutil.copytree(os.path.join(ROOT, "skills", "context", "context_core"), os.path.join(self.tool, "context_core"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        with open(os.path.join(self.tool, "context-artifacts.py"), "w", encoding="utf-8") as f:
            f.write(STUB_EXTRACTOR)
        self.mode(sleep=0, exit=0)

    def mode(self, sleep, exit, only=None, line=None):
        with open(os.path.join(self.tool, "mode.json"), "w", encoding="utf-8") as f:
            json.dump({"sleep": sleep, "exit": exit, "only": only, "print": line}, f)

    def settle(self):
        """Read the messages of the fixture data with a stub that exits 0 and does not sleep; forget its calls."""
        self.mode(sleep=0, exit=0)
        done = self.read_copy()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        if os.path.exists(os.path.join(self.tool, "calls.txt")):
            os.remove(os.path.join(self.tool, "calls.txt"))

    def calls(self):
        path = os.path.join(self.tool, "calls.txt")
        if not os.path.exists(path):
            return []
        with open(path, encoding="utf-8") as f:
            return f.read().splitlines()

    def read_copy(self, *extra):
        argv = [sys.executable, os.path.join(self.tool, "context-inbox.py"), "read", "--run", self.run_dir,
                "--data-dir", self.data, *extra]
        return subprocess.run(argv, capture_output=True, text=True, env=self.env(), cwd=self.repo)

    def faults(self):
        return [r for r in self.records() if r["type"] == "status" and r["body"].get("state") == "fault"]


class FailedScanTest(StubExtractorBase):
    def test_scan_that_exits_1_writes_one_inbox_fault_with_the_message_id_and_the_reader_exits_0(self):
        """Fails when: a scan that exits other than 0 is skipped in silence, writes a fault without part `inbox` or
        the message id in `ref`, or makes the reader exit other than 0."""
        # Scenario: A scan that fails. The stub exits 1 for the owner's message only.
        self.mode(sleep=0, exit=1, only=["inbox:" + OWNER_MESSAGE])
        self.append("owner")
        done = self.read_copy()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("inbox:" + OWNER_MESSAGE, self.calls())
        faults = self.faults()
        self.assertEqual(len(faults), 1, self.records())
        self.assertEqual(faults[0]["body"].get("part"), "inbox", faults[0])
        self.assertEqual(faults[0]["body"].get("ref"), OWNER_MESSAGE, faults[0])

    def test_second_read_from_the_start_writes_no_second_fault(self):
        """Fails when: a message whose scan failed writes a second fault when the reader reads it again from the
        start."""
        # Scenario: A scan that fails ("a second read from the start writes no second fault"). The stub exits 1
        # for the owner's message only, in both reads.
        self.mode(sleep=0, exit=1, only=["inbox:" + OWNER_MESSAGE])
        self.append("owner")
        self.assertEqual(self.read_copy().returncode, 0)
        first = self.faults()
        self.assertEqual(len(first), 1, self.records())
        self.from_start()
        again = self.read_copy()
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertEqual(self.faults(), first)

    def test_record_line_of_a_scan_that_fails_is_printed_beside_the_fault(self):
        """Fails when: the reader drops the output of a scan that exits other than 0, so the record line that the
        scan printed before it failed is lost from the reader's output, or the line of the fault is not printed."""
        # Scenario: A scan that fails after it wrote a record. The stub prints one record line and exits 1 for the
        # owner's message only.
        line = "r-abcdefghijkl artifact path docs/guide.md"
        self.mode(sleep=0, exit=1, only=["inbox:" + OWNER_MESSAGE], line=line)
        self.append("owner")
        done = self.read_copy()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        printed = done.stdout.splitlines()
        self.assertIn(line, printed)
        faults = self.faults()
        self.assertEqual(len(faults), 1, self.records())
        self.assertIn("%s status fault" % faults[0]["id"], printed)


class BudgetCutBase(StubExtractorBase):
    """StubExtractorBase with a read whose budget the first scan spends."""

    # The budget is spent while the first scan runs, on any machine: the reader starts its clock before the scan,
    # and the stub sleeps SLEEP seconds from its own start, so the scan ends more than BUDGET seconds after the
    # clock started. The first scan starts on any machine on which the read of the fixture lines, before it, takes
    # less than BUDGET seconds; it takes well under one second.
    BUDGET = 6
    SLEEP = BUDGET + 0.5

    def cut_read(self, *cases):
        """Read the fixture data, then `cases` with a budget that the first scan spends: only the first is scanned."""
        self.settle()
        self.append(*cases)
        self.mode(sleep=self.SLEEP, exit=0)
        cut = self.read_copy("--budget", str(self.BUDGET))
        self.assertEqual(cut.returncode, 0, cut.stdout + cut.stderr)
        self.assertEqual(self.calls(), ["inbox:" + OWNER_MESSAGE],
                         "no scan, or more than one, in the cut read; no scan means the read before it took more "
                         "than %d seconds" % self.BUDGET)
        self.mode(sleep=0, exit=0)


class ScanBudgetTest(BudgetCutBase):
    def test_budget_spent_in_the_first_scan_leaves_the_other_two_for_the_next_read_first(self):
        """Fails when: the reader starts a scan after its budget is spent, or drops the messages that it did not
        hand over, or the next read does not hand them over before a newer message, or with another source than
        `inbox:<message id>`."""
        # Scenario: A budget spent before a scan. Three new messages of the linked thread wait (owner, agent and
        # third, in seq order); a fourth arrives before the next read, so "first" can be seen. The messages of the
        # fixture data are read before, by settle().
        self.cut_read("owner", "agent", "third")
        self.append("fourth")
        done = self.read_copy()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        later = self.calls()[1:]
        self.assertEqual(len(later), 3, self.calls())
        self.assertEqual(sorted(later[:2]), sorted(["inbox:" + AGENT_MESSAGE, "inbox:" + THIRD_MESSAGE]), later)
        self.assertEqual(later[2], "inbox:" + FOURTH_MESSAGE, later)


class KeptLineGoneTest(BudgetCutBase):
    def drop_raw_lines(self, ident):
        """Remove each line of the message `ident` from the run folder's copy of the linked thread."""
        path = os.path.join(self.run_dir, "inbox", LINKED_THREAD + ".jsonl")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines(keepends=True)
        kept = [x for x in lines if json.loads(x).get("id") != ident]
        self.assertLess(len(kept), len(lines), "the copy of the thread holds no line of %s" % ident)
        with open(path, "w", encoding="utf-8") as f:
            f.write("".join(kept))

    def test_kept_message_whose_line_is_gone_writes_one_inbox_fault_and_is_kept_no_longer(self):
        """Fails when: the next read drops a kept message whose line is gone from the run folder in silence,
        writes its fault without part `inbox` or the message id in `ref`, scans something for it, keeps it in the
        list, or exits other than 0."""
        # Scenario: A kept message whose line is gone. The cut read scans the owner's message and keeps the agent's.
        self.cut_read("owner", "agent")
        self.assertEqual(self.faults(), [], self.records())
        self.drop_raw_lines(AGENT_MESSAGE)
        done = self.read_copy()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(self.calls(), ["inbox:" + OWNER_MESSAGE])
        faults = self.faults()
        self.assertEqual(len(faults), 1, self.records())
        self.assertEqual(faults[0]["body"].get("part"), "inbox", faults[0])
        self.assertEqual(faults[0]["body"].get("ref"), AGENT_MESSAGE, faults[0])
        self.assertIn("%s status fault" % faults[0]["id"], done.stdout.splitlines())
        with open(os.path.join(self.run_dir, "inbox-cursor.json"), encoding="utf-8") as f:
            self.assertNotIn(AGENT_MESSAGE, json.load(f).get("unscanned") or [])

    def test_kept_message_whose_line_is_gone_read_again_from_the_same_cursor_writes_no_second_fault(self):
        """Fails when: the fault of a kept message whose line is gone is appended with no check against the log, so
        a read that starts from the cursor of a read that stopped before it wrote its own writes a second fault."""
        # Scenario: A kept message whose line is gone, read again. The cut read scans the owner's message and keeps
        # the agent's; the cursor it wrote stands in for the one that a stopped read leaves in place.
        self.cut_read("owner", "agent")
        self.drop_raw_lines(AGENT_MESSAGE)
        cursor = os.path.join(self.run_dir, "inbox-cursor.json")
        with open(cursor, "rb") as f:
            saved = f.read()
        self.assertIn(AGENT_MESSAGE, json.loads(saved.decode("utf-8")).get("unscanned") or [], saved)
        first = self.read_copy()
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        faults = self.faults()
        self.assertEqual(len(faults), 1, self.records())
        self.assertEqual(faults[0]["body"].get("ref"), AGENT_MESSAGE, faults[0])
        with open(cursor, "wb") as f:
            f.write(saved)
        again = self.read_copy()
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)
        self.assertEqual(self.faults(), faults, self.records())
        self.assertEqual(self.calls(), ["inbox:" + OWNER_MESSAGE])


# Fix round 1 of change context-capture: the budget of the stamp.

GH_SLEEP = os.path.join(ROOT, "maintainer", "fixtures", "context", "artifacts", "gh-sleep")


class StampBudgetBase(StateBase):
    """`count` pending mentions acme/tools#41 and on, and CONTEXT_GH the slow stub at `seconds` per call."""

    seconds = 2.0

    def setUp(self):
        super().setUp()
        self.sleep_calls = os.path.join(self.base, "gh-sleep-calls.jsonl")
        self.gh_command = " ".join([sys.executable, "-I", "-S", GH_SLEEP, self.sleep_calls, str(self.seconds)])

    def pending_mentions(self, count):
        places = ["acme/tools#%d" % n for n in range(41, 41 + count)]
        done = self.scan_no_stamp("Look at %s later.\n" % ", ".join(places))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(sorted(r["body"]["normalized"] for r in self.of_kind("pr_or_issue")), sorted(places))
        self.assertEqual({r["body"].get("state") for r in self.of_kind("pr_or_issue")}, {"pending"})
        return places

    def stamp_budget(self, budget):
        argv = [sys.executable, SCRIPT, "stamp", "--run", self.run_dir, "--budget", str(budget)]
        began = time.monotonic()
        launched = time.time()
        done = subprocess.run(argv, capture_output=True, text=True, env=self.env(), cwd=self.repo, timeout=60)
        return done, time.monotonic() - began, launched

    def newest(self, place):
        found = [r for r in self.of_kind("pr_or_issue") if r["body"]["normalized"] == place]
        return found[-1]

    def starts(self):
        """The time of each call's start, as the slow stub logged it."""
        if not os.path.exists(self.sleep_calls):
            return []
        with open(self.sleep_calls, encoding="utf-8") as f:
            return [x["at"] for x in (json.loads(line) for line in f.read().splitlines()) if x["event"] == "start"]


class StampBudgetTest(StampBudgetBase):
    def test_stamp_with_budget_5_on_three_mentions_exits_0_within_7_seconds(self):
        """Fails when: `stamp` takes no `--budget`, or runs past the budget and one call of 2 seconds."""
        # Scenario: The stamp stops at its budget (`--budget 5`, three pending mentions, 2 seconds per call).
        places = self.pending_mentions(3)
        done, took, _ = self.stamp_budget(5)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertLess(took, 7.0)
        reached = [p for p in places if self.newest(p)["body"].get("state") != "pending"]
        self.assertTrue(reached, "the stamp reached no mention")

    def test_stamp_with_budget_5_gives_each_reached_mention_its_state_and_leaves_the_rest_pending(self):
        """Fails when: a mention that the stamp reached gets no later record with the state that gh printed, or a
        mention that it did not reach gets a state other than `pending` (such as `unknown`)."""
        # Scenario: The stamp stops at its budget ("the mentions it reached have a later artifact record with their
        # state, and the rest stay pending").
        places = self.pending_mentions(3)
        pending_ids = {p: self.newest(p)["id"] for p in places}
        done, _, _ = self.stamp_budget(5)
        self.assertEqual(done.returncode, 0, done.stderr)
        for place in places:
            with self.subTest(place=place):
                newest = self.newest(place)
                if newest["id"] == pending_ids[place]:
                    continue
                self.assertEqual(newest["body"].get("state"), "merged", newest)
                self.assertEqual(newest["about"], [pending_ids[place]])

    def test_stamp_starts_no_call_past_its_budget_and_leaves_the_mentions_it_did_not_reach_pending(self):
        """Fails when: `--budget` is taken but not kept, so the stamp asks gh for every mention whatever the time."""
        # Requirement: The stamp keeps to a budget ("start no call past the budget"; "A mention it did not reach
        # SHALL stay pending"). Six mentions at 2 seconds per call take 12 seconds with no budget; a budget of 5
        # seconds allows three calls at most. The start time of a call is read against the launch of the command, so
        # it is late by the start of the command; one second of slack covers that on a busy machine.
        places = self.pending_mentions(6)
        done, took, launched = self.stamp_budget(5)
        self.assertEqual(done.returncode, 0, done.stderr)
        starts = self.starts()
        self.assertTrue(starts, "the slow stub gh was not called")
        self.assertLess(max(starts) - launched, 5.0 + 1.0, "a gh call started past the budget")
        left = [p for p in places if self.newest(p)["body"].get("state") == "pending"]
        self.assertTrue(left, "every mention was stamped, past the budget")
        self.assertLess(took, 9.0)


if __name__ == "__main__":
    unittest.main()
