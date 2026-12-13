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


if __name__ == "__main__":
    unittest.main()
