"""Tests of the debt tool, slice S1 of verify-passes-and-findings.

Seam: the command line of `skills/slice-build/debt.py`, run as a command inside a temporary git
repo, with the home folder (the environment variable `HOME`) set to a temporary folder (design.md,
seam map, row The debt tool). Git and the file system are real.

Expected values come from the debt-log spec of the change and from the interface sheet of
design.md, The debt tool:

- `add --type <security|code|test|docs> --text <one line> --where <path>:<line>[-<line>] --why
  <one sentence> --commit <hash> [--change <name> --pass <n> --check <check> --finding <id>]
  [--thread-id <id>] [--thread-name <name>]` writes one open entry and prints its id, `D<n>`. The
  ids run `D1`, `D2` and on.
- The log is `<home>/.i2c/debt/<project>/debt.yaml`, where `<project>` is the path of the main
  checkout of the repo with each `/` turned into `-` (the project `P` of `RUN.md` of the grilling
  skill).
- An entry holds `id`, `type`, `state` (`open` while it is open), `text`, `where`, `why` and
  `found: { at, commit, project, thread_id, thread_name, change, pass, check, finding }`, where
  `project` is the folder name of the main checkout and the thread is empty when the caller gives
  none. maintainer/test_debt_log.py tests the project and the thread.

The contract that these tests read beyond the interface sheet (the code writer follows it):

- The form of the YAML beyond the fields is hidden, so a test finds the entries of a file as each
  mapping in it whose `id` is `D<n>`.
- The path of the main checkout is the path that git gives for the temporary repo, with no
  symbolic link left in it: the real path of the folder.
- A place is kept as the text `<path>:<line>[-<line>]` that `--where` gave, or as a mapping of its
  path (`path` or `file`), its line (`line` or `start`) and its last line (`end`). A commit is kept
  as its full hash or as a short hash of at least seven characters.
- A file of the repo is a file of its working tree, outside its `.git` folder.

The class RepoCase is the temporary repo of these tests and of maintainer/test_findings.py, which
tests the entries that the record tool writes. RepoCase holds no test of its own.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SLICE_BUILD_DIR = REPO_ROOT / "skills" / "slice-build"
DEBT = SLICE_BUILD_DIR / "debt.py"

DEBT_ID = re.compile(r"\bD\d+\b")

UPLOAD = """\
def upload(name, data):
    if not name:
        raise ValueError("a file needs a name")
    return store(name, data)
"""

# The test of the temporary repo, run as a script by its test command: it exits 1. Line 4 is the
# assertion that fails. Its function name does not start with `test_`, so no reader of this file
# takes it for a test of the kit.
FAILING_TEST = """\
import sys

def upload_check():
    assert False, "the file is not uploaded"

try:
    upload_check()
except AssertionError as error:
    print(error)
    sys.exit(1)
"""

GUIDE = """\
# Guide

Run `upload <name>` to upload a file.
Run `upload --dry-run` to see what would be uploaded.
"""


def mappings(data):
    """Each mapping in the parsed YAML, at any depth."""
    if isinstance(data, dict):
        yield data
        for value in data.values():
            yield from mappings(value)
    elif isinstance(data, list):
        for value in data:
            yield from mappings(value)


def entries_in(path):
    """The debt entries of a file: each mapping whose `id` is `D<n>`. A missing file holds none."""
    path = Path(path)
    if not path.is_file():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return [m for m in mappings(data)
            if isinstance(m.get("id"), str) and re.fullmatch(r"D\d+", m["id"])]


def as_time(value):
    """A time of a file: a datetime that YAML parsed, or ISO 8601 text."""
    if isinstance(value, datetime):
        return value
    return datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))


class RepoCase(unittest.TestCase):
    """A temporary folder that holds the home folder `home` and the git repo `repo`. The repo holds
    one commit on `main`: a README, `src/upload.py`, `docs/guide.md`, a failing test
    `tests/test_upload.py`, `openspec/verify.md`, the change folder `openspec/changes/upload/`
    with its proposal, and an `i2c.yaml` whose test command runs the failing test."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="debt-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.tmp / "home"
        self.repo = self.tmp / "repo"
        self.home.mkdir()
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.write("README.md", "A temporary repo of the debt and record tool tests.\n")
        self.write("src/upload.py", UPLOAD)
        self.write("docs/guide.md", GUIDE)
        self.write("tests/test_upload.py", FAILING_TEST)
        self.write("openspec/verify.md", "# Verify rules\n\nRun the code review.\n")
        self.write("openspec/changes/upload/proposal.md", "# Proposal\n\nUpload a file.\n")
        self.write("i2c.yaml", self.config())
        self.commit("chore: start the repo")

    def config(self):
        test = "%s tests/test_upload.py" % shlex.quote(sys.executable)
        return ("version: 5\n\nglobal:\n  plannotator: off\n\nrepo:\n  specs: on\n"
                "  side_steps: on\n  gates:\n    plan: on\n    result: on\n  commands:\n"
                "    test: %s\n    test_files:\n      - \"tests/test_*.py\"\n"
                % json.dumps(test))

    def env(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PLANNOTATOR"))}
        env["HOME"] = str(self.home)
        env["GIT_CONFIG_GLOBAL"] = os.devnull
        env["GIT_CONFIG_SYSTEM"] = os.devnull
        env["GIT_AUTHOR_NAME"] = env["GIT_COMMITTER_NAME"] = "t"
        env["GIT_AUTHOR_EMAIL"] = env["GIT_COMMITTER_EMAIL"] = "t"
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        return env

    def git(self, *args):
        done = subprocess.run(["git", *args], cwd=self.repo, env=self.env(),
                              capture_output=True, text=True, check=True)
        return done.stdout

    def write(self, rel, text):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def commit(self, title):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", title)
        return self.head()

    def head(self):
        return self.git("rev-parse", "HEAD").strip()

    def tool(self, script, *args, cwd=None):
        return subprocess.run([sys.executable, str(script), *args], cwd=cwd or self.repo,
                              env=self.env(), capture_output=True, text=True, timeout=120)

    def debt(self, *args):
        return self.tool(DEBT, *args)

    def add_entry(self, **given):
        """`debt.py add` with an entry of the type `code`; `given` replaces an option."""
        options = {"type": "code", "text": "The upload checks the name in two places.",
                   "where": "src/upload.py:2", "why": "Two checks of one rule drift apart.",
                   "commit": self.head()}
        options.update(given)
        args = ["add"]
        for key, value in options.items():
            args += ["--" + key, value]
        return self.debt(*args)

    def project(self):
        """The project of the repo: the path of its main checkout with each `/` turned into `-`."""
        return str(self.repo.resolve()).replace("/", "-")

    def log_path(self, project=None):
        return self.home / ".i2c" / "debt" / (project or self.project()) / "debt.yaml"

    def entries(self):
        return entries_in(self.log_path())

    def status(self):
        """The lines of `git status` of the repo, untracked files included."""
        return [line for line in self.git("status", "--porcelain",
                                          "--untracked-files=all").splitlines() if line.strip()]

    def tree_files(self):
        """Each file of the working tree of the repo, outside `.git`, with its bytes."""
        found = {}
        for path in self.repo.rglob("*"):
            rel = path.relative_to(self.repo)
            if rel.parts[0] == ".git" or not path.is_file():
                continue
            found[str(rel)] = path.read_bytes()
        return found

    def where(self, done):
        log = self.log_path()
        return "exit %s\nstdout:\n%s\nstderr:\n%s\ndebt.yaml:\n%s" % (
            done.returncode, done.stdout[-2000:], done.stderr[-2000:],
            log.read_text(encoding="utf-8") if log.is_file() else "<none>")

    def assertDone(self, done):
        self.assertEqual(done.returncode, 0, self.where(done))

    def assertCommit(self, value, full, what="the commit"):
        text = "" if value is None else str(value)
        self.assertTrue(7 <= len(text) <= 40 and full.startswith(text),
                        "%s %r is not the commit %s" % (what, value, full))

    def assertPlace(self, value, place):
        if isinstance(value, dict):
            line = value.get("line", value.get("start"))
            end = value.get("end")
            got = "%s:%s" % (value.get("path", value.get("file")), line)
            if end is not None and end != line:
                got += "-%s" % end
        else:
            got = "" if value is None else str(value)
        self.assertEqual(got, place, "the place %r is not %s" % (value, place))

    def assertTimeOfCall(self, value, start, end, what="the time"):
        try:
            at = as_time(value)
        except (TypeError, ValueError):
            self.fail("%s %r is no ISO 8601 time" % (what, value))
        if at.tzinfo is None:
            candidates = [at.replace(tzinfo=timezone.utc), at.astimezone()]
        else:
            candidates = [at]
        slack = timedelta(seconds=2)
        self.assertTrue(any(start - slack <= c <= end + slack for c in candidates),
                        "%s %r is not a time of the call (%s to %s)" % (what, value, start, end))


# ---------------------------------------------------------------------------
# debt-log: The debt log is one file per project
# ---------------------------------------------------------------------------


class TheFirstEntryOfAProject(RepoCase):

    def test_add_creates_debt_yaml_in_the_debt_folder_of_the_project(self):
        # Scenario: The first entry of a project
        # Fails when: the first add of a project writes no `debt.yaml` at `<home>/.i2c/debt/<project>/`, the project being the path of the repo with each `/` turned into `-`, or writes a log there that holds not one entry
        self.assertFalse(self.log_path().exists())
        done = self.add_entry()
        self.assertDone(done)
        self.assertTrue(self.log_path().is_file(),
                        "no debt.yaml in the debt folder of the project %s\n%s"
                        % (self.project(), self.where(done)))
        self.assertEqual(len(self.entries()), 1, self.where(done))

    def test_the_one_entry_holds_what_add_was_given_and_is_open(self):
        # Scenario: The first entry of a project
        # Fails when: the entry of the first add lacks its type, text, place, why or commit, holds another value than the one given, or a state other than `open`
        head = self.head()
        done = self.add_entry(type="docs", text="The guide names no dry run.",
                              where="docs/guide.md:3-4", why="A reader cannot find the flag.")
        self.assertDone(done)
        entries = self.entries()
        self.assertEqual(len(entries), 1, self.where(done))
        entry = entries[0]
        self.assertEqual({key: entry.get(key) for key in ("type", "state", "text", "why")},
                         {"type": "docs", "state": "open", "text": "The guide names no dry run.",
                          "why": "A reader cannot find the flag."}, entry)
        self.assertPlace(entry.get("where"), "docs/guide.md:3-4")
        found = entry.get("found")
        self.assertIsInstance(found, dict, "the entry holds no found: %r" % entry)
        self.assertCommit(found.get("commit"), head, "the commit of the found")

    def test_add_prints_the_id_d1_that_the_entry_holds(self):
        # Scenario: The first entry of a project
        # Fails when: the first add of a project prints no id, or an id other than `D1`, or an id that its entry in the log does not hold
        done = self.add_entry()
        self.assertDone(done)
        self.assertEqual(DEBT_ID.findall(done.stdout), ["D1"], self.where(done))
        self.assertEqual([entry.get("id") for entry in self.entries()], ["D1"], self.where(done))

    def test_the_log_of_another_project_is_left_as_it_was(self):
        # Scenario: The first entry of a project
        # Fails when: the first add of a project writes its entry into the log of another project, or changes that log
        other = self.log_path("-srv-other")
        other.parent.mkdir(parents=True)
        text = ("- id: D1\n  type: test\n  state: open\n  text: Another repo.\n"
                "  where: lib/a.py:1\n  why: Another project.\n")
        other.write_text(text, encoding="utf-8")
        done = self.add_entry()
        self.assertDone(done)
        self.assertEqual(other.read_text(encoding="utf-8"), text, self.where(done))
        self.assertEqual(len(self.entries()), 1, self.where(done))


# ---------------------------------------------------------------------------
# debt-log: The debt log stays out of the repo
# ---------------------------------------------------------------------------


class NoFileInTheRepo(RepoCase):

    def test_git_status_shows_no_new_or_changed_file_after_add(self):
        # Scenario: No file in the repo
        # Fails when: `add` writes or changes a file in the repo that `git status` shows
        self.assertEqual(self.status(), [])
        done = self.add_entry()
        self.assertDone(done)
        self.assertEqual(self.status(), [], self.where(done))

    def test_add_writes_no_file_that_the_gitignore_of_the_repo_hides(self):
        # Scenario: No file in the repo
        # Fails when: `add` writes a file into the working tree of the repo that the repo's `.gitignore` hides from `git status`, such as a log or a lock under `.i2c/`
        self.write(".gitignore", ".i2c/\n*.lock\n*.tmp\n*.yaml.*\n")
        self.commit("chore: ignore local files")
        before = self.tree_files()
        done = self.add_entry()
        self.assertDone(done)
        after = self.tree_files()
        changed = sorted(path for path in set(before) | set(after)
                         if before.get(path) != after.get(path))
        self.assertEqual(changed, [], self.where(done))


if __name__ == "__main__":
    unittest.main()
