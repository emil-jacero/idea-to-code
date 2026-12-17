"""Tests of the command runner, slices S1, S3, S7 and S8 of build-stages-and-tests.

Seam: the command line of `skills/slice-build/runner.py`, run as a command on a scratch git
repo with a scratch `i2c.yaml` and a scratch run folder (the seam map of design.md, row The
command runner). Git is real. The commands of the scratch `i2c.yaml` are small real commands
that the test writes: `probe.py`, committed in the scratch repo, appends the words it got (as
text and as the hex of their bytes) and the folder it ran in to a record file outside the repo,
sleeps for a given time, and exits with a given code. A probe whose record is `-` writes
nothing. For S3 the same probe, given as a list of words, stands in for `python3 -m pytest` in
`repo.commands.test_scope`, and the scratch repo holds the change `upload` with its
`design.md`, its `tasks.md` and tests commits that carry the trailer `Tests-For: <slice>`.

Expected values come from the command-runner spec of the change and from the interface sheet
of design.md, The command runner: `run <key> [--run <run folder>] [--stage <stage>] [--slice
<S>] [--part <a-g>] [-- <word>...]`, the keys of a line of `commands.jsonl`, the `-dirty` mark
of the commit, and exit 125 with one line on stderr that starts with `runner:`.

For S7 (`runner.py find --base <branch> --test <path>... [--run <run folder>]`), the scratch
repo's `repo.commands.test_scope` runs `run_tests.py`, committed on the base: it appends the
words it got and the folder it ran in to the record `find`, outside the repo, runs each path it
got as a Python script, and exits 1 when one of them fails. The test `tests/test_upload.py` of
S1 passes only where `src/upload.py` holds `KEEP = True`: the code commit of S1 writes it, and
the code commit of S2 breaks it. No commit title names a slice, so the slice that find prints
comes from a `Tests-For` trailer. The contract that these tests read:

- `--test` takes one or more paths, as `--tests` of `run test_scope` does.
- Find prints the commit as its hash (short or full), its title, and the slice as `S<n>`; its
  stdout names no other slice and no other commit of the branch.
- Find runs the tests in a scratch checkout of each code commit, never in the checkout itself,
  and removes it after: the folder that `run_tests.py` ran in is gone when find exits.
- A given test that does not exist at a code commit does not fail there: find names the first
  code commit at which a given test fails while it exists (fix round after verify). At a commit
  where none of the given tests exists, find runs no command with no path.
- With `--run`, find appends one line to `commands.jsonl` for each run of the test list command,
  in the form of the log of `run`: the key `test_scope`, the exit code of that run, the count of
  the given tests and `"whole_suite": false`. Its commit is the short hash of the code commit of
  the scratch checkout that the command ran in.

With no `repo.commands.test_scope`, `run test_scope` runs `repo.commands.test` also for a small
change with no `design.md` and in a repo whose `i2c.yaml` names no `repo.commands.test_files`:
`configure` and `start` take `test_files=None` for such a repo.

The scenario An input that the runner does not take (fix round after verify, the parts of S1, S3,
S7 and S8): an empty test list in a repo with `repo.commands.test_scope`, `--tests` with `--add`,
an option of `run test_scope` (`--tests`, `--add`, `--change`, `--base`) on another key, a word
after `--` on `test_scope`, a change name that is a path, and a base that starts with `-` in each
command that takes `--base` (`list`, `run test_scope`, `find`, `numbers`). Each test is a guard.
The contract that these tests read:

- The refusal is exit 125, one line on stderr that starts with `runner:` and names the input (the
  option, the change, the base, `--` as a word of its own, or the empty list), nothing on stdout,
  and no file written or changed under the temporary folder: no record of a probe, which is the
  mark of a command that ran, no line of the log, and no file of git.
- A test gives the base as `--base=<value>`, since argparse reads a separate word that starts with
  `-` as an option. The base `--output=x` is one that git reads as its option `--output`, which
  writes the file `x..HEAD` at the root of the repo: that file is the mark of a git command that
  read the base.
- A change name that is a path (`../upload`, `..`, `.`, `nested/upload`, an absolute path) reaches
  a design outside the folder of the change, which the test plants there with `May affect:
  tests/test_planted.py` in its block of S2.
- The refusal of a change name that is a path and of a base that starts with `-` holds in every
  repo, also in one with no `repo.commands.test_scope`, where `run test_scope` runs the whole
  suite and needs no test list. An empty test list is refused only in a repo with
  `repo.commands.test_scope`; with none, the whole suite runs.

The scenario A file name that starts with a dash (fix round after verify, the parts of S3 and S7):
a path of the test list that starts with `-`, such as `--version_test.py`, reaches the command as
the one argument `./<path>` at each place that a path reaches it: `run test_scope --tests`, a test
file of a tests commit, `--add`, the `May affect` line of the slice block, and `find --test` at a
code commit. A path with a `-` inside it, or at the head of a later part, reaches it unchanged.
Each test is a guard. The contract that these tests read:

- A test gives such a path to an option of the runner as `--tests=<path>`, `--add=<path>` or
  `--test=<path>`, since argparse reads a separate word that starts with `-` as an option of its
  own. In that form `--tests` and `--test` take the one path.
- A tests commit adds such a file at the root of the scratch repo, whose `repo.commands.test_files`
  is then `*_test.py`, a glob with no slash that matches the name of the file at any depth.
- In find, the command `run_tests.py` runs each path it gets with Python, which reads a word that
  starts with `-` as an option and exits 2, so a test that passes at every commit makes find exit
  1 only when the command got `./<path>`.

For S8 (`runner.py numbers --run <run folder> --base <branch>`), the scratch repo holds tests
commits of S1 and S2 whose test files carry the two lines of a test, and the run folder holds a
`commands.jsonl` that the test writes in the form of the log of S1. The contract that these tests
read:

- `numbers` prints two Markdown tables, each a header row, a separator row and one body row per
  line: `| Slice | Scenarios | Tests | Seconds of its test list |` and `| Stage | Seconds of the
  whole suite |`, with the header cells in these words. A cell may wrap its value in backticks.
- A row of the first table holds the slice as `S<n>`, its counts as numbers, and in its last cell
  the seconds of each run of its test list from the log, as numbers in any form (`3.2`, `3.2s`),
  in one cell. A row of the second table holds one run of the whole suite: its stage and its
  seconds. The tests read the rows in any order.
- A run of the test list of a slice is a line of the log with the key `test_scope` and that
  slice; a run of the whole suite is a line with the key `test`. A line of `check`, and a run of
  the new tests at the red check (`test_scope` with no slice), is neither.
- The fixture lines of the scratch tests are built from SCENARIO_MARK and FAILS_WHEN_MARK, so no
  line of this file reads as one more test of S8 in the numbers of this build.
- A scenario or fails-when line counts at the head of a comment or a docstring in any comment
  form: after `#`, after `//`, and after the `\"\"\"` that opens a docstring, one line or two. A mark
  inside a string of the code counts for nothing.

The class AStageOfVerify is slice S1 of verify-passes-and-findings (command-runner, requirement
The runner takes the stages of verify): `run test --run <run folder> --stage <stage>` takes each
of the stages of verify and logs it on the line of the run, keeps the six stages of Build, and
still refuses a stage of no phase, such as the old `Repo checks`. The change phases-review-ship
(slice S2) gives verify five stages (Intake, Mechanical checks, Reading checks, Report and
verdict, Fix round) and Ship four (Final review, Push and checks, Archive, Ready and merge): the
class AStageOfShip tests that each stage of Ship is taken and logged, and that the retired stage
`Result gate and hand-off` is refused and runs nothing.

The classes TheBaseReachesThePlantedBugCommand, ALeadToolWithNoBase and TheExamplesOfTheDocs are
slice S6 of verify-passes-and-findings (command-runner, requirements The runner adds the base to
the lead tools and The runner runs a command of the config file by its key): `run coverage --base
<branch>` and `run planted_bugs --base <branch>` run the command through the shell, with each word
after `--` and then the full hash of the commit where the working branch left the base added, each
as one argument, the base last; with no `--base` each is refused; `run doc_examples` runs its
command as it is written, with no base. The scratch `i2c.yaml` is at `version: 7`, which the config
check takes with the three commands. The lead tools are stand-ins: `gremlins` and `diff-cover` are
small scripts in a folder on the PATH that hand their words to the probe, so the command of the
scenario, `gremlins unleash --diff`, stands in `i2c.yaml` as the spec writes it. The working branch
`work` leaves `main` at a commit that the test keeps, then `main` gains a commit, so neither the
tip of `main` nor HEAD is the merge base. The contract that these tests read:

- The base that reaches the command is the full hash of the commit where `work` left `main`, as
  the test kept it when the branch started, not a value that the test asks `git merge-base` for.
- The refusal of a lead tool with no base is exit 125, one line on stderr that starts with
  `runner:` and names `--base` (the line says why, as in the scenario A call that misses an
  option), nothing on stdout, and no file written or changed under the temporary folder: no
  record of a stand-in and no line of the log.
- `run doc_examples` takes no `--base`: the interface sheet gives its form with none, and an
  option of `run test_scope` on another key is refused, so `run doc_examples --base main` is
  refused as `run check --base main` is.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and
a `Fails when:` line.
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


REPO_ROOT = Path(__file__).resolve().parent.parent
RUNNER = REPO_ROOT / "skills" / "slice-build" / "runner.py"

REFUSAL = 125
LOG = "commands.jsonl"
LOG_KEYS = {"at", "key", "command", "stage", "slice", "part", "commit", "exit", "seconds",
            "tests", "whole_suite"}
SECONDS = re.compile(r"(\d+(?:\.\d+)?)\s*(?:s|sec|secs|seconds?)\b")
PAUSE = 1.2  # the seconds that a probe sleeps in a test that reads the seconds

# A line of an earlier run, in the run folder before the run of a test.
EARLIER = ('{"at": "2026-12-12T09:00:00Z", "key": "test", "command": "python3 -m unittest", '
           '"stage": "Set-up", "slice": null, "part": null, "commit": "1a2b3c4", "exit": 0, '
           '"seconds": 612.4, "tests": null, "whole_suite": true}')

PROBE = """\
import json, os, sys, time
record, code, pause = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
if record != "-":
    with open(record, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"words": sys.argv[4:], "cwd": os.getcwd(),
                             "bytes": [os.fsencode(w).hex() for w in sys.argv[4:]]}) + "\\n")
time.sleep(pause)
sys.exit(code)
"""

# The test-file patterns that `configure` writes as `repo.commands.test_files`, unless a test
# gives None for a repo that names none.
TEST_FILES = ("tests/test_*.py",)

CONFIG = """\
version: {version}

global:
  plannotator: off

repo:
  specs: on
  side_steps: on
  gates:
    plan: on
    result: on
  commands:
{commands}
"""


class RunnerCase(unittest.TestCase):
    """A scratch git repo with `probe.py` and a README, a run folder, a record folder and a
    home folder, all in one temporary folder. `configure` writes `i2c.yaml` at VERSION."""

    VERSION = 5

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="runner-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.tmp / "home"
        self.repo = self.tmp / "repo"
        self.records = self.tmp / "records"
        self.run_dir = self.tmp / "run"
        for folder in (self.home, self.repo, self.records, self.run_dir):
            folder.mkdir()
        self.git("init", "-q")
        (self.repo / "probe.py").write_text(PROBE, encoding="utf-8")
        (self.repo / "README.md").write_text("A scratch repo of the runner tests.\n",
                                             encoding="utf-8")

    def env(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "PLANNOTATOR"))}
        env["HOME"] = str(self.home)
        env["GIT_CONFIG_GLOBAL"] = os.devnull
        env["GIT_CONFIG_SYSTEM"] = os.devnull
        env["GIT_AUTHOR_NAME"] = env["GIT_COMMITTER_NAME"] = "t"
        env["GIT_AUTHOR_EMAIL"] = env["GIT_COMMITTER_EMAIL"] = "t@example.com"
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        return env

    def git(self, *args):
        done = subprocess.run(["git", *args], cwd=self.repo, env=self.env(),
                              capture_output=True, text=True, check=True)
        return done.stdout

    def probe(self, name, code=0, pause=0, record=True):
        """The command of a probe that appends its words to the record `name`, sleeps `pause`
        seconds and exits with `code`; with `record` false it writes nothing."""
        target = str(self.records / (name + ".jsonl")) if record else "-"
        return " ".join([shlex.quote(sys.executable), "probe.py", shlex.quote(target),
                         str(code), str(pause)])

    def configure(self, test_files=TEST_FILES, **commands):
        """Write `i2c.yaml` with these keys of `repo.commands`, and commit the whole repo.
        `test_files` gives the patterns of `repo.commands.test_files`; None leaves the key out."""
        lines = ["    %s: %s" % (key, json.dumps(command)) for key, command in commands.items()]
        if test_files is not None:
            lines.append("    test_files: %s" % json.dumps(list(test_files)))
        (self.repo / "i2c.yaml").write_text(
            CONFIG.format(version=self.VERSION, commands="\n".join(lines)), encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "scratch repo")

    def runner(self, *args, cwd=None):
        return subprocess.run([sys.executable, str(RUNNER), *args], cwd=cwd or self.repo,
                              env=self.env(), capture_output=True, text=True, timeout=120)

    def in_flow(self, *args, stage="Code", slice_name="S2", part="g"):
        """The arguments of a run in a run of the flow, after `run <key>`."""
        return ["--run", str(self.run_dir), "--stage", stage, "--slice", slice_name,
                "--part", part, *args]

    def ran(self, name):
        """The records of the probe `name`, one per run: empty when it never ran."""
        path = self.records / (name + ".jsonl")
        if not path.is_file():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
                if line.strip()]

    def log_lines(self):
        path = self.run_dir / LOG
        if not path.is_file():
            return []
        return [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def stderr_lines(self, done):
        return [line for line in done.stderr.splitlines() if line.strip()]

    def where(self, done):
        return "exit %s\nstdout:\n%s\nstderr:\n%s\nlog:\n%s" % (
            done.returncode, done.stdout[-2000:], done.stderr[-2000:],
            "\n".join(self.log_lines()))

    def only_line(self, done):
        """The one line of the log, as a JSON object."""
        lines = self.log_lines()
        self.assertEqual(len(lines), 1, self.where(done))
        try:
            line = json.loads(lines[0])
        except json.JSONDecodeError as error:
            self.fail("the line of the log is no JSON object (%s):\n%s" % (error, lines[0]))
        self.assertIsInstance(line, dict, lines[0])
        return line

    def files(self):
        """Every file and folder under the temporary folder, but the `.git` folder of the
        repo: the path, with the bytes of a file and None for a folder."""
        found = {}
        for path in self.tmp.rglob("*"):
            rel = path.relative_to(self.tmp)
            if ".git" in rel.parts:
                continue
            found[str(rel)] = path.read_bytes() if path.is_file() else None
        return found

    def assertShortHead(self, commit, dirty):
        head = self.git("rev-parse", "HEAD").strip()
        self.assertIsInstance(commit, str, "the commit of the line is %r" % (commit,))
        if dirty:
            self.assertTrue(commit.endswith("-dirty"),
                            "the commit %r of a changed tree does not end with -dirty" % commit)
            commit = commit[:-len("-dirty")]
        else:
            self.assertNotIn("dirty", commit, "the commit %r of a clean tree is marked" % commit)
        self.assertTrue(7 <= len(commit) < 40 and head.startswith(commit),
                        "the commit %r is not a short hash of HEAD %s" % (commit, head))

    def assertSeconds(self, value, at_least=0.0):
        self.assertTrue(isinstance(value, (int, float)) and not isinstance(value, bool),
                        "the seconds %r are no number" % (value,))
        self.assertGreaterEqual(value, at_least)
        self.assertLess(value, 60)


# ---------------------------------------------------------------------------
# The runner runs a command of the config file by its key
# ---------------------------------------------------------------------------


class TheCheckCommandPasses(RunnerCase):

    def test_the_check_command_runs_once_and_the_runner_exits_0(self):
        # Scenario: The check command passes
        # Fails when: the runner exits with a code other than 0, or runs the check command more or less than once
        self.configure(check=self.probe("check"), test=self.probe("test"))
        done = self.runner("run", "check")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual((len(self.ran("check")), len(self.ran("test"))), (1, 0),
                         self.where(done))

    def test_each_key_runs_its_own_command(self):
        # Scenario: The check command passes
        # Fails when: the runner runs the command of another key than the one it is given
        keys = ("check", "test", "slice_check", "test_check")
        self.configure(**{key: self.probe(key) for key in keys})
        for key in keys:
            with self.subTest(key=key):
                before = {name: len(self.ran(name)) for name in keys}
                done = self.runner("run", key)
                self.assertEqual(done.returncode, 0, self.where(done))
                after = {name: len(self.ran(name)) for name in keys}
                expected = dict(before, **{key: before[key] + 1})
                self.assertEqual(after, expected, self.where(done))

    def test_the_command_runs_at_the_root_of_the_repo_from_a_folder_inside_it(self):
        # Scenario: The check command passes
        # Fails when: the command runs in the folder that the runner started in, not at the root of the repo
        self.configure(check=self.probe("check"))
        inside = self.repo / "docs" / "notes"
        inside.mkdir(parents=True)
        done = self.runner("run", "check", cwd=inside)
        self.assertEqual(done.returncode, 0, self.where(done))
        records = self.ran("check")
        self.assertEqual(len(records), 1, self.where(done))
        self.assertEqual(Path(records[0]["cwd"]).resolve(), self.repo.resolve())

    def test_the_command_runs_through_the_shell_as_it_is_written(self):
        # Scenario: The check command passes
        # Fails when: the runner splits the command into words and runs it with no shell, so the `&&` of the command does not run its second part
        self.configure(check=self.probe("first") + " && " + self.probe("second"))
        done = self.runner("run", "check")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual([record["words"] for record in self.ran("first")], [[]],
                         self.where(done))
        self.assertEqual(len(self.ran("second")), 1, self.where(done))


class TheTestCommandFails(RunnerCase):

    def test_the_runner_exits_3_when_the_test_command_exits_3(self):
        # Scenario: The test command fails
        # Fails when: the runner exits with another code than the 3 of the test command
        self.configure(check=self.probe("check"), test=self.probe("test", code=3))
        done = self.runner("run", "test")
        self.assertEqual(done.returncode, 3, self.where(done))
        self.assertEqual(len(self.ran("test")), 1, self.where(done))


class ExtraWordsReachTheCommand(RunnerCase):

    def test_k_and_upload_reach_the_test_command_as_two_arguments(self):
        # Scenario: Extra words reach the command
        # Fails when: the words after `--` do not reach the test command, or reach it as one argument
        self.configure(test=self.probe("test"))
        done = self.runner("run", "test", "--", "-k", "upload")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual([record["words"] for record in self.ran("test")], [["-k", "upload"]],
                         self.where(done))

    def test_each_word_reaches_the_command_unchanged_as_one_argument(self):
        # Scenario: Extra words reach the command
        # Fails when: the shell splits, changes or runs a word after `--` that holds a space, a quote, a semicolon, a `$(...)` or a backquote
        words = ["two words", "it's", "a; touch pwned", "$(touch pwned)", "`touch pwned`"]
        self.configure(test=self.probe("test"))
        done = self.runner("run", "test", "--", *words)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual([record["words"] for record in self.ran("test")], [words],
                         self.where(done))
        self.assertEqual([str(path) for path in self.tmp.rglob("*pwned*")], [])


# ---------------------------------------------------------------------------
# The runner tells its own refusal from a failure of the command
# ---------------------------------------------------------------------------


class AKeyThatTheConfigFileDoesNotName(RunnerCase):

    def setUp(self):
        super().setUp()
        self.configure(check=self.probe("check"), test=self.probe("test"))

    def test_slice_check_exits_125_and_runs_nothing(self):
        # Scenario: A key that the config file does not name
        # Fails when: the runner exits with another code than 125, or runs a command of the config file
        done = self.runner("run", "slice_check")
        self.assertEqual(done.returncode, REFUSAL, self.where(done))
        self.assertEqual((self.ran("check"), self.ran("test")), ([], []), self.where(done))

    def test_slice_check_prints_one_runner_line_that_names_the_key(self):
        # Scenario: A key that the config file does not name
        # Fails when: stderr holds no line, or more than one, or a line that does not start with `runner:` and name `slice_check`
        done = self.runner("run", "slice_check")
        lines = self.stderr_lines(done)
        self.assertEqual(len(lines), 1, self.where(done))
        self.assertTrue(lines[0].startswith("runner:"), self.where(done))
        self.assertIn("slice_check", lines[0], self.where(done))

    def test_a_refused_key_logs_no_line_in_the_run_folder(self):
        # Scenario: A key that the config file does not name
        # Fails when: the runner refuses a key with `--run` but logs a line for it, as for a command that ran
        done = self.runner("run", "slice_check",
                           *self.in_flow(stage="Tests first", slice_name="S1", part="a"))
        self.assertEqual(done.returncode, REFUSAL, self.where(done))
        self.assertEqual(self.log_lines(), [], self.where(done))


# ---------------------------------------------------------------------------
# The runner logs each run in the run folder
# ---------------------------------------------------------------------------


class ARunInARunOfTheFlow(RunnerCase):

    def run_check(self, *words, pause=0):
        """`run check` in a run of the flow, with the stage Code, the slice S2 and the part g;
        return the run and its line of the log."""
        self.configure(check=self.probe("check", pause=pause))
        done = self.runner("run", "check", *self.in_flow(*(["--", *words] if words else [])))
        self.assertEqual(done.returncode, 0, self.where(done))
        return done, self.only_line(done)

    def test_the_log_holds_one_more_line_with_the_key_stage_slice_part_exit_and_seconds(self):
        # Scenario: A run in a run of the flow
        # Fails when: the log does not gain one line, after the line it held, with the key check, the stage Code, the slice S2, the part g, the exit 0 and the seconds
        self.configure(check=self.probe("check"))
        (self.run_dir / LOG).write_text(EARLIER + "\n", encoding="utf-8")
        done = self.runner("run", "check", *self.in_flow())
        self.assertEqual(done.returncode, 0, self.where(done))
        lines = self.log_lines()
        self.assertEqual(len(lines), 2, self.where(done))
        self.assertEqual(lines[0], EARLIER, self.where(done))
        line = json.loads(lines[1])
        self.assertEqual({key: line.get(key) for key in ("key", "stage", "slice", "part", "exit")},
                         {"key": "check", "stage": "Code", "slice": "S2", "part": "g", "exit": 0},
                         lines[1])
        self.assertSeconds(line.get("seconds"))

    def test_the_line_holds_every_key_of_the_interface_sheet(self):
        # Scenario: A run in a run of the flow
        # Fails when: a line of the log lacks one of the keys at, key, command, stage, slice, part, commit, exit, seconds, tests and whole_suite
        _, line = self.run_check()
        self.assertEqual(sorted(LOG_KEYS - set(line)), [], line)

    def test_the_line_gives_the_time_of_the_run_in_utc(self):
        # Scenario: A run in a run of the flow
        # Fails when: `at` is not a time in UTC, or not a time of the run
        start = datetime.now(timezone.utc)
        _, line = self.run_check()
        end = datetime.now(timezone.utc)
        text = str(line.get("at"))
        try:
            at = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            self.fail("`at` is no ISO 8601 time: %r" % text)
        self.assertEqual(at.utcoffset(), timedelta(0), "`at` is not marked as UTC: %r" % text)
        self.assertTrue(start - timedelta(seconds=2) <= at <= end + timedelta(seconds=2),
                        "`at` %r is not a time of the run (%s to %s)" % (text, start, end))

    def test_the_line_names_the_words_that_ran(self):
        # Scenario: A run in a run of the flow
        # Fails when: `command` does not hold the words of the check command and the words added after `--`
        _, line = self.run_check("--strict")
        words = line.get("command")
        text = " ".join(map(str, words)) if isinstance(words, list) else str(words)
        self.assertIn("probe.py", text, line)
        self.assertIn("--strict", text, line)

    def test_the_commit_of_a_clean_tree_is_the_short_hash_of_head(self):
        # Scenario: A run in a run of the flow
        # Fails when: the commit of a run on a clean tree is not a short hash of HEAD, or carries a mark
        _, line = self.run_check()
        self.assertShortHead(line.get("commit"), dirty=False)

    def test_the_seconds_count_the_time_of_the_command(self):
        # Scenario: A run in a run of the flow
        # Fails when: the seconds of the line do not count the time that the command took
        _, line = self.run_check(pause=PAUSE)
        self.assertSeconds(line.get("seconds"), at_least=1.0)


class ARunOutsideARunOfTheFlow(RunnerCase):

    def test_no_file_is_written(self):
        # Scenario: A run outside a run of the flow
        # Fails when: a run with no `--run` writes or changes a file or a folder, in the repo, the run folder, the home folder or beside them
        self.configure(test=self.probe("test", record=False))
        before = self.files()
        done = self.runner("run", "test")
        self.assertEqual(done.returncode, 0, self.where(done))
        after = self.files()
        changed = sorted(path for path in set(before) | set(after)
                         if before.get(path, b"<none>") != after.get(path, b"<none>"))
        self.assertEqual(changed, [], self.where(done))

    def test_stderr_holds_one_runner_line_that_gives_the_seconds(self):
        # Scenario: A run outside a run of the flow
        # Fails when: stderr holds no line, or more than one, or a line that does not start with `runner:` and give the seconds
        self.configure(test=self.probe("test", record=False))
        done = self.runner("run", "test")
        lines = self.stderr_lines(done)
        self.assertEqual(len(lines), 1, self.where(done))
        self.assertTrue(lines[0].startswith("runner:"), self.where(done))
        self.assertRegex(lines[0], SECONDS)

    def test_the_seconds_on_stderr_count_the_time_of_the_command(self):
        # Scenario: A run outside a run of the flow
        # Fails when: the seconds of the `runner:` line do not count the time that the command took
        self.configure(test=self.probe("test", record=False, pause=PAUSE))
        done = self.runner("run", "test")
        lines = [line for line in self.stderr_lines(done) if line.startswith("runner:")]
        self.assertEqual(len(lines), 1, self.where(done))
        found = SECONDS.search(lines[0])
        self.assertIsNotNone(found, lines[0])
        self.assertSeconds(float(found.group(1)), at_least=1.0)


class ARunOnAChangedTree(RunnerCase):

    def test_the_commit_is_the_short_hash_of_head_with_dirty(self):
        # Scenario: A run on a changed tree
        # Fails when: the commit of a run on a tree that differs from HEAD lacks `-dirty`, or is not a short hash of HEAD
        self.configure(check=self.probe("check"))
        (self.repo / "README.md").write_text("A changed line.\n", encoding="utf-8")
        done = self.runner("run", "check", *self.in_flow())
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertShortHead(self.only_line(done).get("commit"), dirty=True)


class AFailedCommandIsLoggedToo(RunnerCase):

    def test_the_line_of_a_command_that_exits_1_holds_the_exit_code_1(self):
        # Scenario: A failed command is logged too
        # Fails when: a command that exits 1 leaves no line in the log, or a line with another exit code
        self.configure(test=self.probe("test", code=1))
        done = self.runner("run", "test", *self.in_flow())
        self.assertEqual(done.returncode, 1, self.where(done))
        line = self.only_line(done)
        self.assertEqual(line.get("exit"), 1, line)


class DoneWhenOfS1(RunnerCase):
    """The Done when line of S1: on a scratch repo, `runner.py run check --run <folder>` runs
    the check command of its `i2c.yaml`, exits with its exit code and writes one line to
    `commands.jsonl`. Its last part, a key that the file does not name exits 125, is
    AKeyThatTheConfigFileDoesNotName."""

    def test_run_check_with_only_a_run_folder_runs_exits_with_its_code_and_logs_one_line(self):
        # Scenario: A run in a run of the flow
        # Fails when: `run check --run <folder>` with no stage, slice or part does not run the check command once, exit with its exit code 4 and write one line of the key check
        self.configure(check=self.probe("check", code=4))
        done = self.runner("run", "check", "--run", str(self.run_dir))
        self.assertEqual(done.returncode, 4, self.where(done))
        self.assertEqual(len(self.ran("check")), 1, self.where(done))
        self.assertEqual(self.only_line(done).get("key"), "check", self.where(done))


# ---------------------------------------------------------------------------
# Slice S3: the test list of a slice and its run
# ---------------------------------------------------------------------------

CHANGE = "upload"
BASE = "main"
TEST_BODY = "def test_it():\n    pass\n"
CODE_BODY = "VALUE = 1\n"

# The design of the scratch change: three slice blocks in the form of design.md, ## Slices.
DESIGN = """\
# Design

## Context

A scratch change of the runner tests.

## Slices

### S1: Upload a file

Delivers: upload "A file is uploaded"
Seam: The upload command
May affect: none
Depends on: none
Done when: a file is uploaded.
Evidence: none

### S2: The names of uploaded files

Delivers: upload "A name is kept"
Seam: The upload command
May affect: tests/test_store.py
Depends on: S1
Done when: a name is kept.
Evidence: none

### S3: The quota of a user

Delivers: upload "A quota is kept"
Seam: The upload command
May affect: tests/test_auth.py, tests/test_store.py
Depends on: S2
Done when: a quota is kept.
Evidence: none
"""

TASKS = """\
# Tasks

## 1. Upload a file

- [ ] 1.1 Add the tests of the upload
- [ ] 1.2 Write the upload

## 2. The names of uploaded files

- [ ] 2.1 Add the tests of the names
- [ ] 2.2 Write the names

## 3. The quota of a user

- [ ] 3.1 Add the tests of the quota
- [ ] 3.2 Write the quota
"""


class SliceCase(RunnerCase):
    """The scratch repo of RunnerCase with the change `upload` (its design.md and tasks.md) and
    three tests that stand on the base before the build: `tests/test_store.py`,
    `tests/test_quota.py` and `tests/test_auth.py`. `start` commits the base on the branch
    `main` and starts the working branch `upload`."""

    def setUp(self):
        super().setUp()
        self.change = self.repo / "openspec" / "changes" / CHANGE
        self.change.mkdir(parents=True)
        (self.change / "design.md").write_text(DESIGN, encoding="utf-8")
        (self.change / "tasks.md").write_text(TASKS, encoding="utf-8")
        for rel in ("tests/test_store.py", "tests/test_quota.py", "tests/test_auth.py"):
            self.write(rel)

    def write(self, rel, text=TEST_BODY):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def scope(self, name="scope", each=None, code=0):
        """The block `repo.commands.test_scope` whose command is the probe `name`, as a list of
        words; `each` is left out when None."""
        block = {"command": [sys.executable, "probe.py", str(self.records / (name + ".jsonl")),
                             str(code), "0"]}
        if each is not None:
            block["each"] = each
        return block

    def start(self, test_scope=None, base_tests=(), test_files=TEST_FILES):
        """Write `i2c.yaml` and commit the base on `main`, then start the branch `upload`.
        `test_scope` is the block of `repo.commands.test_scope`: the probe `scope` when None,
        and no key when False. Each path of `base_tests` goes into a tests commit of S1 on the
        base, before the working branch starts. `test_files` goes to `configure`: None writes
        no `repo.commands.test_files`."""
        commands = {"check": self.probe("check"), "test": self.probe("test")}
        if test_scope is not False:
            commands["test_scope"] = test_scope or self.scope()
        self.configure(test_files=test_files, **commands)
        self.git("branch", "-M", BASE)
        if base_tests:
            self.commit_tests("S1", *base_tests)
        self.git("checkout", "-q", "-b", CHANGE)

    def commit(self, title, files=(), delete=(), trailer=None, text=TEST_BODY):
        for rel in files:
            self.write(rel, text)
        for rel in delete:
            (self.repo / rel).unlink()
        self.git("add", "-A")
        args = ["commit", "-q", "-m", title]
        if trailer:
            args += ["--trailer", trailer]
        self.git(*args)

    def commit_tests(self, slice_name, *files, delete=()):
        self.commit("test(upload): cover slice %s" % slice_name, files, delete,
                    trailer="Tests-For: " + slice_name)

    def code_commit(self, number, *files):
        """The code commit of slice S<number>: it writes its files and ticks the boxes of its
        section of tasks.md, so the slice is closed."""
        tasks = self.change / "tasks.md"
        tasks.write_text(tasks.read_text(encoding="utf-8").replace(
            "- [ ] %d." % number, "- [x] %d." % number), encoding="utf-8")
        self.commit("feat(upload): build slice S%d" % number, files, text=CODE_BODY)

    def refine_commit(self, slice_name):
        """The plan commit of a refine that stopped at `slice_name`: it rewrites the block of S2
        and carries the trailer `Refine-Of: <slice>`."""
        design = self.change / "design.md"
        design.write_text(design.read_text(encoding="utf-8").replace(
            "Done when: a name is kept.", "Done when: a name is kept in its own case."),
            encoding="utf-8")
        self.commit("docs(upload): refine the open slices", trailer="Refine-Of: " + slice_name)

    def list_of(self, slice_name, *extra):
        return self.runner("list", "--change", CHANGE, "--slice", slice_name, "--base", BASE,
                           *extra)

    def run_scope(self, slice_name, *extra):
        return self.runner("run", "test_scope", "--change", CHANGE, "--slice", slice_name,
                           "--base", BASE, *extra)

    def run_tests(self, *paths):
        return self.runner("run", "test_scope", "--tests", *paths)

    def listed(self, done):
        """The lines that `list` printed, after a check that it exited 0."""
        self.assertEqual(done.returncode, 0, self.where(done))
        return [line for line in done.stdout.splitlines() if line.strip()]

    def assertArguments(self, name, done, expected):
        """The probe `name` ran once, and the arguments that the runner added are the paths of
        `expected`, byte for byte, one argument each, in any order."""
        records = self.ran(name)
        self.assertEqual(len(records), 1, self.where(done))
        got = sorted(bytes.fromhex(word) for word in records[0]["bytes"])
        want = sorted(path.encode("utf-8") for path in expected)
        self.assertEqual(got, want, "the command got the arguments %r\n%s"
                         % (records[0]["words"], self.where(done)))

    def assertNoPwned(self):
        self.assertEqual([str(path) for path in self.tmp.rglob("pwned")], [],
                         "a path of the test list ran a command of its own")

    def assertRefused(self, done, named):
        """Exit 125, and one line on stderr that starts with `runner:` and names `named`."""
        self.assertEqual(done.returncode, REFUSAL, self.where(done))
        lines = self.stderr_lines(done)
        self.assertEqual(len(lines), 1, self.where(done))
        self.assertTrue(lines[0].startswith("runner:"), self.where(done))
        self.assertIn(named, lines[0], self.where(done))

    def changed_since(self, before):
        """The paths under the temporary folder that were written, changed or removed since
        `before`, a snapshot of `files`."""
        after = self.files()
        return sorted(path for path in set(before) | set(after)
                      if before.get(path, b"<none>") != after.get(path, b"<none>"))

    def assertTookNothing(self, before, done, says):
        """The runner refused an input that it does not take. No file under the temporary folder
        was written or changed since `before`: no record of a probe (the mark of a command that
        ran), no line of the log, and no file that git writes for an option. Then exit 125, one
        line on stderr that starts with `runner:` and matches the pattern `says`, and nothing on
        stdout."""
        self.assertEqual(self.changed_since(before), [],
                         "the refused call wrote or changed these files\n%s" % self.where(done))
        self.assertEqual(done.returncode, REFUSAL, self.where(done))
        lines = self.stderr_lines(done)
        self.assertEqual(len(lines), 1, self.where(done))
        self.assertTrue(lines[0].startswith("runner:"), self.where(done))
        self.assertRegex(lines[0], says, self.where(done))
        self.assertEqual(done.stdout, "", self.where(done))


# ---------------------------------------------------------------------------
# The runner builds the test list of a slice
# ---------------------------------------------------------------------------


class TheTestsOfTheBuildSoFar(SliceCase):

    def refined(self):
        """S1 closed with its tests commit, a void tests commit of S2 that added
        `tests/test_draft.py`, the refine that stopped at S2, and the new tests commit of S2.
        `tests/test_draft.py` stays at HEAD."""
        self.start()
        self.commit_tests("S1", "tests/test_upload.py")
        self.code_commit(1, "src/upload.py")
        self.commit_tests("S2", "tests/test_draft.py")
        self.refine_commit("S2")
        self.commit_tests("S2", "tests/test_names.py")

    def test_the_list_of_s2_holds_the_tests_of_s1_and_s2_from_their_tests_commits(self):
        # Scenario: The tests of the build so far
        # Fails when: the list of S2 lacks the test of the tests commit of S1 or of S2, or gives either a source other than `tests commit`
        self.start()
        self.commit_tests("S1", "tests/test_upload.py")
        self.code_commit(1, "src/upload.py")
        self.commit_tests("S2", "tests/test_names.py")
        lines = self.listed(self.list_of("S2"))
        for line in ("tests/test_names.py  tests commit", "tests/test_upload.py  tests commit"):
            with self.subTest(line=line):
                self.assertIn(line, lines)

    def test_a_stub_of_a_tests_commit_is_no_test_of_the_list(self):
        # Scenario: The tests of the build so far
        # Fails when: the list holds a file of a tests commit that matches no pattern of `repo.commands.test_files`, such as a stub
        self.start()
        self.commit("test(upload): cover slice S2", ("tests/test_names.py",),
                    trailer="Tests-For: S2")
        self.commit("test(upload): stub the names", ("src/names.py",), trailer="Tests-For: S2",
                    text=CODE_BODY)
        lines = self.listed(self.list_of("S2"))
        self.assertIn("tests/test_names.py  tests commit", lines)
        self.assertEqual([line for line in lines if "src/" in line], [], lines)

    def test_a_tests_commit_on_the_base_branch_stays_out_of_the_list(self):
        # Scenario: The tests of the build so far
        # Fails when: the list holds a test of a tests commit that stands on the base branch, before the working branch starts
        self.start(base_tests=("tests/test_legacy.py",))
        self.commit_tests("S2", "tests/test_names.py")
        lines = self.listed(self.list_of("S2"))
        self.assertIn("tests/test_names.py  tests commit", lines)
        self.assertEqual([line for line in lines if "test_legacy" in line], [], lines)

    def test_a_tests_commit_of_an_open_slice_below_a_refine_is_void(self):
        # Scenario: The tests of the build so far
        # Fails when: the list holds a test that only a tests commit of an open slice below the newest `Refine-Of` commit added
        self.refined()
        lines = self.listed(self.list_of("S2"))
        self.assertIn("tests/test_names.py  tests commit", lines)
        self.assertEqual([line for line in lines if "test_draft" in line], [], lines)

    def test_a_refine_keeps_the_tests_commit_of_a_closed_slice(self):
        # Scenario: The tests of the build so far
        # Fails when: a `Refine-Of` commit voids the tests commit of a slice whose boxes in tasks.md are all ticked
        self.refined()
        self.assertIn("tests/test_upload.py  tests commit", self.listed(self.list_of("S2")))


class ATestThatTheSliceMayAffect(SliceCase):

    def test_the_list_of_s2_holds_the_path_of_its_may_affect_line(self):
        # Scenario: A test that the slice may affect
        # Fails when: the list of S2 lacks `tests/test_store.py` of its May affect line, or gives it a source other than `may affect`
        self.start()
        self.assertIn("tests/test_store.py  may affect", self.listed(self.list_of("S2")))

    def test_a_may_affect_line_of_two_paths_gives_two_lines(self):
        # Scenario: A test that the slice may affect
        # Fails when: a May affect line that names two paths, split by a comma, gives the list one path, or a path that keeps the comma
        self.start()
        self.assertEqual(self.listed(self.list_of("S3")),
                         ["tests/test_auth.py  may affect", "tests/test_store.py  may affect"])

    def test_the_may_affect_line_of_another_slice_stays_out_of_the_list(self):
        # Scenario: A test that the slice may affect
        # Fails when: the list of S2 holds a path that only the May affect line of another slice names
        self.start()
        lines = self.listed(self.list_of("S2"))
        self.assertIn("tests/test_store.py  may affect", lines)
        self.assertEqual([line for line in lines if "test_auth" in line], [], lines)

    def test_a_may_affect_line_of_none_adds_no_path(self):
        # Scenario: A test that the slice may affect
        # Fails when: the word `none` of a May affect line stands in the list as a path
        self.start()
        self.commit_tests("S1", "tests/test_upload.py")
        self.assertEqual(self.listed(self.list_of("S1")), ["tests/test_upload.py  tests commit"])


class ATestThatTheTestWriterAdds(SliceCase):

    def test_a_path_given_with_add_is_in_the_list_as_added(self):
        # Scenario: A test that the test writer adds
        # Fails when: the list printed with `--add tests/test_quota.py` lacks that path, or gives it a source other than `added`
        self.start()
        self.assertIn("tests/test_quota.py  added",
                      self.listed(self.list_of("S2", "--add", "tests/test_quota.py")))

    def test_each_add_puts_its_path_in_the_list(self):
        # Scenario: A test that the test writer adds
        # Fails when: a list given `--add` twice keeps only one of the two paths
        self.start()
        lines = self.listed(self.list_of("S1", "--add", "tests/test_quota.py",
                                         "--add", "tests/test_auth.py"))
        self.assertEqual(lines, ["tests/test_auth.py  added", "tests/test_quota.py  added"])

    def test_a_path_that_two_sources_name_stands_in_the_list_once(self):
        # Scenario: A test that the test writer adds
        # Fails when: a path that a tests commit and `--add` both name stands in the list twice
        self.start()
        self.commit_tests("S1", "tests/test_upload.py")
        lines = self.listed(self.list_of("S2", "--add", "tests/test_upload.py"))
        self.assertEqual(len([line for line in lines
                              if line.split("  ")[0] == "tests/test_upload.py"]), 1, lines)


class ATestFileThatALaterCommitDeleted(SliceCase):

    def test_a_test_file_that_a_later_commit_deleted_is_not_in_the_list(self):
        # Scenario: A test file that a later commit deleted
        # Fails when: the list holds a test file that a tests commit added and a later commit deleted, which HEAD no longer holds
        self.start()
        self.commit_tests("S1", "tests/test_upload.py", "tests/test_old.py")
        self.commit("refactor(upload): drop the old test", delete=("tests/test_old.py",))
        lines = self.listed(self.list_of("S2"))
        self.assertIn("tests/test_upload.py  tests commit", lines)
        self.assertEqual([line for line in lines if "test_old" in line], [], lines)


# ---------------------------------------------------------------------------
# The runner tells its own refusal from a failure of the command (the parts of S3)
# ---------------------------------------------------------------------------


class ASliceWithNoBlock(SliceCase):

    def test_list_of_a_slice_with_no_block_exits_125_and_names_the_slice(self):
        # Scenario: A slice with no block
        # Fails when: `list` for the slice S9, which the design holds no block for, prints a list, or does not exit 125 with one `runner:` line on stderr that names S9
        self.start()
        done = self.list_of("S9")
        self.assertRefused(done, "S9")
        self.assertEqual(done.stdout.strip(), "", self.where(done))

    def test_run_test_scope_of_a_slice_with_no_block_runs_nothing(self):
        # Scenario: A slice with no block
        # Fails when: `run test_scope` for a slice with no block runs the command of the test list or the test command, logs a line, or does not name the slice
        self.start()
        done = self.run_scope("S9", "--run", str(self.run_dir))
        self.assertRefused(done, "S9")
        self.assertEqual((self.ran("scope"), self.ran("test"), self.log_lines()), ([], [], []))


class ACallThatMissesAnOption(SliceCase):

    def test_list_with_no_base_exits_125_and_names_base(self):
        # Scenario: A call that misses an option
        # Fails when: `list --change upload --slice S2` with no `--base` does not exit 125 with one `runner:` line that names `--base`
        self.start()
        self.assertRefused(self.runner("list", "--change", CHANGE, "--slice", "S2"), "--base")

    def test_list_names_the_change_or_the_slice_that_it_misses(self):
        # Scenario: A call that misses an option
        # Fails when: `list` with no `--change`, or with no `--slice`, does not exit 125 with one `runner:` line that names the missing option
        self.start()
        given = {"--change": CHANGE, "--slice": "S2", "--base": BASE}
        for missing in ("--change", "--slice"):
            with self.subTest(missing=missing):
                args = [word for option, value in given.items() if option != missing
                        for word in (option, value)]
                self.assertRefused(self.runner("list", *args), missing)

    def test_run_test_scope_with_no_base_runs_nothing_and_names_base(self):
        # Scenario: A call that misses an option
        # Fails when: `run test_scope --change upload --slice S2` with no `--base` runs a command or logs a line, or does not name `--base`
        self.start()
        done = self.runner("run", "test_scope", "--change", CHANGE, "--slice", "S2",
                           "--run", str(self.run_dir))
        self.assertRefused(done, "--base")
        self.assertEqual((self.ran("scope"), self.ran("test"), self.log_lines()), ([], [], []))


# ---------------------------------------------------------------------------
# The runner tells its own refusal from a failure of the command: an input that the runner does
# not take (fix round after verify, the parts of S1 and S3)
# ---------------------------------------------------------------------------

# A base that git reads as its option `--output`: `git log --output=x..HEAD` writes its log to the
# file `x..HEAD` at the root of the repo, so that file is the mark of a git command that read the
# base. A test gives it as `--base=--output=x`: argparse reads a separate word that starts with
# `-` as an option of its own.
OPTION_BASE = "--output=x"
# A design outside the folder of the change, put at each place that a change name that is a path
# reaches from `openspec/changes/`: its block of S2 names a test that no design of the change
# names, so a list or a run that read it shows that path.
PLANTED = "tests/test_planted.py"
PLANTED_DESIGN = DESIGN.replace("May affect: tests/test_store.py", "May affect: " + PLANTED)
# The `runner:` line of an empty test list says that the list is empty.
EMPTY_LIST = re.compile(r"\bempty\b|\bno tests?\b", re.I)


def token(word):
    """A pattern that finds `word` on a line as a word of its own: a space, a quote, a backquote
    or the edge of the line on each side, or a comma, a colon or a full stop after it."""
    return r"(?:^|[\s`'\"])" + re.escape(word) + r"(?=$|[\s`'\",:;.])"


class AnInputThatTheRunnerDoesNotTake(SliceCase):
    """The scenario An input that the runner does not take: each input is refused, and the call
    writes no file. The probes of `check`, `test` and `test_scope` leave a record when they run,
    the run folder gains a line when a command runs with `--run`, and git leaves the file
    `x..HEAD` when it reads the base `--output=x`.

    Each test here is a guard: the runner refused these inputs before the scenario was written.
    The other side of each edge stands in another test: a test list of one test runs
    (test_an_added_path_with_a_command_reaches_the_command_unchanged), `--tests` alone and `--add`
    alone run (AFileNameWithASpace, AFileNameWithACommandInIt), `--run`, `--stage`, `--slice` and
    `--part` on `run check` run (ARunInARunOfTheFlow), a word after `--` on `run test` reaches the
    command (ExtraWordsReachTheCommand), and the change name `upload` and the base `main` are taken
    in each test of the list. The tests below add the two sides that no other test holds: an empty
    list in a repo with no `repo.commands.test_scope`, and a base with a `-` inside its name. A
    change name that is a path and a base that starts with `-` are refused also in a repo with no
    `repo.commands.test_scope`, where `run test_scope` needs no test list."""

    def plant_designs(self):
        """PLANTED_DESIGN at each place outside the folder of the change that a change name that
        is a path reaches; returns those names."""
        outside = self.tmp / "outside"
        places = {"../upload": self.repo / "openspec" / "upload",
                  "..": self.repo / "openspec",
                  ".": self.repo / "openspec" / "changes",
                  "nested/upload": self.repo / "openspec" / "changes" / "nested" / "upload",
                  str(outside): outside}
        for folder in places.values():
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "design.md").write_text(PLANTED_DESIGN, encoding="utf-8")
        return list(places)

    def test_guard_an_empty_test_list_runs_neither_its_command_nor_the_whole_suite(self):
        # A guard of the scenario An input that the runner does not take. The test list of S1 is
        # empty: no tests commit, `May affect: none` and no `--add`.
        # Scenario: An input that the runner does not take
        # Fails when: in a repo with `repo.commands.test_scope`, `run test_scope` of a slice whose test list is empty runs the command of the test list with no path, or the whole suite of `repo.commands.test`, or logs a line, in place of exit 125 with one `runner:` line that says the list is empty
        self.start()
        before = self.files()
        done = self.run_scope("S1", "--run", str(self.run_dir))
        self.assertTookNothing(before, done, EMPTY_LIST)

    def test_guard_an_empty_test_list_with_no_test_scope_runs_the_whole_suite(self):
        # A guard of the other side of the edge: the refusal of an empty list holds only in a repo
        # with `repo.commands.test_scope`. With none, the list is not used, and the whole suite
        # runs as the scenario A repo with no test list says.
        # Scenario: An input that the runner does not take
        # Fails when: in a repo with no `repo.commands.test_scope`, `run test_scope` of a slice whose test list is empty exits 125, as if the refusal of an empty list held in every repo, and does not run the command of `repo.commands.test` once with no path
        self.start(test_scope=False)
        done = self.run_scope("S1")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual([record["words"] for record in self.ran("test")], [[]],
                         self.where(done))

    def test_guard_tests_with_add_runs_nothing(self):
        # A guard of the scenario An input that the runner does not take.
        # Scenario: An input that the runner does not take
        # Fails when: `run test_scope --tests <path> --add <path>` runs the command of the test list on the exact list, on the added path or on both, or logs a line, in place of exit 125 with one `runner:` line that names `--tests` and `--add`
        self.start()
        before = self.files()
        done = self.runner("run", "test_scope", "--tests", "tests/test_store.py",
                           "--add", "tests/test_quota.py", "--run", str(self.run_dir))
        self.assertTookNothing(before, done, r"--tests\b.*--add\b|--add\b.*--tests\b")

    def test_guard_an_option_of_test_scope_on_another_key_runs_nothing(self):
        # A guard of the scenario An input that the runner does not take. The options of
        # `run test_scope` on the interface sheet: `--tests`, `--add`, `--change` and `--base`.
        # Scenario: An input that the runner does not take
        # Fails when: `run check` or `run test` given `--tests`, `--add`, `--change` or `--base`, an option of `run test_scope`, runs its command and drops the option, or logs a line, in place of exit 125 with one `runner:` line that names the option
        self.start()
        for key in ("check", "test"):
            for option, value in (("--tests", "tests/test_store.py"),
                                  ("--add", "tests/test_store.py"),
                                  ("--change", CHANGE), ("--base", BASE)):
                with self.subTest(key=key, option=option):
                    before = self.files()
                    done = self.runner("run", key, option, value, "--run", str(self.run_dir))
                    self.assertTookNothing(before, done, re.escape(option) + r"\b")

    def test_guard_a_word_after_the_double_dash_on_test_scope_runs_nothing(self):
        # A guard of the scenario An input that the runner does not take, in both forms of
        # `run test_scope`.
        # Scenario: An input that the runner does not take
        # Fails when: `run test_scope` with a word after `--`, in the form `--tests` or in the form of a slice, runs the command of the test list and drops the word or adds it to the list, or logs a line, in place of exit 125 with one `runner:` line that names `--`
        self.start()
        for form in (("--tests", "tests/test_store.py"),
                     ("--change", CHANGE, "--slice", "S2", "--base", BASE)):
            with self.subTest(form=form[0]):
                before = self.files()
                done = self.runner("run", "test_scope", *form, "--run", str(self.run_dir),
                                   "--", "-k", "upload")
                self.assertTookNothing(before, done, token("--"))

    def test_guard_list_with_a_change_name_that_is_a_path_reads_no_design_outside_its_folder(
            self):
        # A guard of the scenario An input that the runner does not take.
        # Scenario: An input that the runner does not take
        # Fails when: `list` with a change name that is a path, such as `../upload`, `..`, `.`, `nested/upload` or an absolute path, reads the design that the path reaches outside the folder of its change and prints its `May affect` path, in place of exit 125 with one `runner:` line that names the change
        names = self.plant_designs()
        self.start()
        for name in names:
            with self.subTest(change=name):
                before = self.files()
                done = self.runner("list", "--change", name, "--slice", "S2", "--base", BASE)
                self.assertTookNothing(before, done, token(name))

    def test_guard_run_test_scope_with_a_change_name_that_is_a_path_runs_nothing(self):
        # A guard of the scenario An input that the runner does not take.
        # Scenario: An input that the runner does not take
        # Fails when: `run test_scope` with a change name that is a path runs the command of the test list on the `May affect` path of a design outside the folder of its change, or logs a line, in place of exit 125 with one `runner:` line that names the change
        names = self.plant_designs()
        self.start()
        for name in names:
            with self.subTest(change=name):
                before = self.files()
                done = self.runner("run", "test_scope", "--change", name, "--slice", "S2",
                                   "--base", BASE, "--run", str(self.run_dir))
                self.assertTookNothing(before, done, token(name))

    def test_guard_list_with_a_base_that_starts_with_a_dash_writes_no_file_and_prints_nothing(
            self):
        # A guard of the scenario An input that the runner does not take.
        # Scenario: An input that the runner does not take
        # Fails when: `list` with a base that starts with `-`, such as `--output=x`, hands it to git, which reads it as an option and writes the file `x..HEAD`, and prints a list, in place of exit 125 with one `runner:` line that names the base
        self.start()
        self.commit_tests("S1", "tests/test_upload.py")
        before = self.files()
        done = self.runner("list", "--change", CHANGE, "--slice", "S2", "--base=" + OPTION_BASE)
        self.assertTookNothing(before, done, token(OPTION_BASE))

    def test_guard_run_test_scope_with_a_base_that_starts_with_a_dash_runs_nothing(self):
        # A guard of the scenario An input that the runner does not take.
        # Scenario: An input that the runner does not take
        # Fails when: `run test_scope` of a slice with a base that starts with `-` hands it to git as an option or runs the command of the test list, or logs a line, in place of exit 125 with one `runner:` line that names the base
        self.start()
        self.commit_tests("S1", "tests/test_upload.py")
        before = self.files()
        done = self.runner("run", "test_scope", "--change", CHANGE, "--slice", "S2",
                           "--base=" + OPTION_BASE, "--run", str(self.run_dir))
        self.assertTookNothing(before, done, token(OPTION_BASE))

    def test_guard_a_repo_with_no_test_scope_refuses_a_change_path_and_a_dash_base_too(self):
        # A guard of the scenario in the other form of the repo. With no
        # `repo.commands.test_scope`, `run test_scope` runs the whole suite and needs no test
        # list, yet the requirement names these two refusals with no condition on the repo.
        # Scenario: An input that the runner does not take
        # Fails when: in a repo with no `repo.commands.test_scope`, `run test_scope` with a change name that is a path or a base that starts with `-` runs the whole suite of `repo.commands.test`, or logs a line, in place of exit 125 with one `runner:` line that names the input
        names = self.plant_designs()
        self.start(test_scope=False)
        for change, base in [(name, BASE) for name in names] + [(CHANGE, OPTION_BASE)]:
            with self.subTest(change=change, base=base):
                before = self.files()
                done = self.runner("run", "test_scope", "--change", change, "--slice", "S2",
                                   "--base=" + base, "--run", str(self.run_dir))
                self.assertTookNothing(before, done, token(change if base == BASE else base))

    def test_guard_a_base_with_a_dash_inside_its_name_is_taken_by_each_command(self):
        # A guard of the other side of the edge: a base that holds a `-` but does not start with
        # one is a branch. Each command reads the branch `release-1`: list and run find the tests
        # commit after it, find runs the test list at the code commit after it (the probe passes,
        # so no commit fails), and numbers prints the row of its slice.
        # Scenario: An input that the runner does not take
        # Fails when: the runner refuses a base whose `-` stands inside its name, such as the branch `release-1`, in `list`, `run test_scope`, `find` or `numbers`, as if every base that holds a `-` were an option of git
        self.start()
        self.git("branch", "release-1", BASE)
        self.commit_tests("S1", "tests/test_upload.py")
        self.code_commit(1, "src/upload.py")
        base = ("--base", "release-1")
        with self.subTest(command="list"):
            done = self.runner("list", "--change", CHANGE, "--slice", "S1", *base)
            self.assertEqual(self.listed(done), ["tests/test_upload.py  tests commit"])
        with self.subTest(command="run test_scope"):
            done = self.runner("run", "test_scope", "--change", CHANGE, "--slice", "S1", *base)
            self.assertEqual(done.returncode, 0, self.where(done))
            self.assertEqual([record["words"] for record in self.ran("scope")],
                             [["tests/test_upload.py"]], self.where(done))
        with self.subTest(command="find"):
            runs = len(self.ran("scope"))
            done = self.runner("find", *base, "--test", "tests/test_upload.py")
            self.assertEqual(done.returncode, 1, self.where(done))
            self.assertEqual(len(self.ran("scope")), runs + 1, self.where(done))
        with self.subTest(command="numbers"):
            done = self.runner("numbers", "--run", str(self.run_dir), *base)
            self.assertEqual(done.returncode, 0, self.where(done))
            self.assertRegex(done.stdout, r"(?m)^\|\s*`?S1`?\s*\|", self.where(done))


# ---------------------------------------------------------------------------
# The runner runs the test list of a slice
# ---------------------------------------------------------------------------


class AListOfTwoTests(SliceCase):

    def two_tests(self, test_scope=None):
        self.start(test_scope=test_scope)
        self.commit_tests("S1", "tests/test_upload.py", "tests/test_names.py")

    def test_the_command_of_the_test_list_gets_the_two_paths_as_two_more_arguments(self):
        # Scenario: A list of two tests
        # Fails when: the command of `repo.commands.test_scope` does not get the two paths of the list of S1 as two arguments after its own words, or the test command runs in its place
        self.two_tests()
        done = self.run_scope("S1")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done, ["tests/test_names.py", "tests/test_upload.py"])
        self.assertEqual(self.ran("test"), [], "the test command ran in place of the test list")

    def test_the_line_of_a_test_list_run_counts_its_tests_and_is_not_the_whole_suite(self):
        # Scenario: A list of two tests
        # Fails when: the line of the log of a test-list run lacks the key test_scope, the slice S1 or the count 2 of its tests, or marks the run as the whole suite
        self.two_tests()
        done = self.run_scope("S1", "--run", str(self.run_dir), "--stage", "Code", "--part", "g")
        self.assertEqual(done.returncode, 0, self.where(done))
        line = self.only_line(done)
        self.assertEqual({key: line.get(key) for key in ("key", "slice", "tests", "whole_suite")},
                         {"key": "test_scope", "slice": "S1", "tests": 2, "whole_suite": False},
                         line)

    def test_the_runner_exits_with_the_code_of_a_failed_test_list(self):
        # Scenario: A list of two tests
        # Fails when: the runner exits with another code than the 1 of a test-list command that fails
        self.two_tests(test_scope=self.scope(code=1))
        done = self.run_scope("S1")
        self.assertEqual(done.returncode, 1, self.where(done))
        self.assertEqual(len(self.ran("scope")), 1, self.where(done))

    def test_each_path_given_in_so_many_words_passes_each_path(self):
        # Scenario: A list of two tests
        # Fails when: `each: path`, written out, passes anything but the path of each test
        self.two_tests(test_scope=self.scope(each="path"))
        done = self.run_scope("S1")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done, ["tests/test_names.py", "tests/test_upload.py"])


class EachTestAsItsFolder(SliceCase):

    def folders(self, done):
        """The words that the probe `scope` got in its one run, with no trailing slash."""
        records = self.ran("scope")
        self.assertEqual(len(records), 1, self.where(done))
        return sorted(word.rstrip("/") for word in records[0]["words"])

    def test_two_files_of_one_folder_give_that_folder_once(self):
        # Scenario: Each test as its folder
        # Fails when: with `each: folder`, the two files of the folder `tests` in the list do not give that folder once, as one argument
        self.start(test_scope=self.scope(each="folder"))
        self.commit_tests("S1", "tests/test_upload.py", "tests/test_names.py")
        done = self.run_scope("S1")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual(self.folders(done), ["tests"])

    def test_files_of_two_folders_give_each_folder_once(self):
        # Scenario: Each test as its folder
        # Fails when: with `each: folder`, files of two folders give a folder twice, or lose one of the two
        paths = ("tests/unit/test_a.py", "tests/unit/test_b.py", "tests/api/test_c.py")
        for rel in paths:
            self.write(rel)
        self.start(test_scope=self.scope(each="folder"))
        done = self.run_tests(*paths)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual(self.folders(done), ["tests/api", "tests/unit"])


class ARepoWithNoTestList(SliceCase):
    """With no `repo.commands.test_scope`, `run test_scope` runs the whole suite in every form of
    the repo: also a small change with no `design.md` (the slice-build skill builds each section
    of its `tasks.md` as a slice), and a repo whose `i2c.yaml` names no `repo.commands.test_files`
    once a tests commit exists. Neither form needs the test list, so neither is refused."""

    def no_test_list(self, design=True, test_files=TEST_FILES):
        """No `repo.commands.test_scope`, and a tests commit of S1. With `design` false the change
        holds no `design.md`; `test_files` goes to `start`."""
        if not design:
            (self.change / "design.md").unlink()
        self.start(test_scope=False, test_files=test_files)
        self.commit_tests("S1", "tests/test_upload.py")

    def assertWholeSuiteRanOnce(self, done):
        """The runner exits 0, and the command of `repo.commands.test` ran once with no path."""
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual([record["words"] for record in self.ran("test")], [[]],
                         self.where(done))

    def test_a_small_change_with_no_design_runs_the_test_command(self):
        # Scenario: A repo with no test list
        # Fails when: with no `repo.commands.test_scope`, `run test_scope` for a slice of a small change with no `design.md` refuses with 125 for a slice with no block, and does not run the command of `repo.commands.test` with a log line that says the whole suite ran
        self.no_test_list(design=False)
        done = self.run_scope("S1", "--run", str(self.run_dir), "--stage", "Code", "--part", "g")
        self.assertWholeSuiteRanOnce(done)
        self.assertIs(self.only_line(done).get("whole_suite"), True, self.log_lines())

    def test_a_repo_with_no_test_files_runs_the_test_command_after_a_tests_commit(self):
        # Scenario: A repo with no test list
        # Fails when: with no `repo.commands.test_scope` and no `repo.commands.test_files`, `run test_scope` after a tests commit refuses with 125 for the missing patterns, and does not run the command of `repo.commands.test`
        self.no_test_list(test_files=None)
        self.assertWholeSuiteRanOnce(self.run_scope("S1"))

    def test_the_test_command_runs_once_with_no_path_added(self):
        # Scenario: A repo with no test list
        # Fails when: with no `repo.commands.test_scope`, `run test_scope` does not run the command of `repo.commands.test` once, or adds a path of the list to it
        self.no_test_list()
        self.assertWholeSuiteRanOnce(self.run_scope("S1"))

    def test_the_line_of_the_log_says_that_the_whole_suite_ran(self):
        # Scenario: A repo with no test list
        # Fails when: the line of the log of a test-list run that fell back to the test command lacks `"whole_suite": true`
        self.no_test_list()
        done = self.run_scope("S1", "--run", str(self.run_dir), "--stage", "Code", "--part", "c")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertIs(self.only_line(done).get("whole_suite"), True, self.log_lines())


# ---------------------------------------------------------------------------
# The runner passes each test of the list as one argument (critical: security)
# ---------------------------------------------------------------------------


class AFileNameWithASemicolon(SliceCase):

    def test_a_path_with_a_semicolon_reaches_the_command_as_one_argument(self):
        # Scenario: A file name with a semicolon
        # Fails when: the path `tests/a; touch pwned.py` given with `--tests` reaches the command split or changed, or a file `pwned` is created
        path = "tests/a; touch pwned.py"
        self.write(path)
        self.start()
        done = self.run_tests(path)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done, [path])
        self.assertNoPwned()


class AFileNameWithACommandInIt(SliceCase):

    def test_a_path_with_a_command_reaches_the_command_unchanged(self):
        # Scenario: A file name with a command in it
        # Fails when: the path `tests/$(touch pwned).py` given with `--tests` reaches the command expanded or changed, or a file `pwned` is created
        path = "tests/$(touch pwned).py"
        self.write(path)
        self.start()
        done = self.run_tests(path)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done, [path])
        self.assertNoPwned()

    def test_an_added_path_with_a_command_reaches_the_command_unchanged(self):
        # Scenario: A file name with a command in it
        # Fails when: a path with `$(touch pwned)` that the list gets from `--add` reaches the command of the test list expanded or changed, or runs `touch`
        path = "tests/$(touch pwned).py"
        self.write(path)
        self.start()
        done = self.run_scope("S1", "--add", path)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done, [path])
        self.assertNoPwned()

    def test_quotes_a_backquote_a_variable_and_a_glob_reach_the_command_unchanged(self):
        # Scenario: A file name with a command in it
        # Fails when: a path with a quote, a double quote, a backquote, a `$HOME` or a `*` reaches the command expanded, split or changed
        paths = ["tests/it's.py", 'tests/say "hi".py', "tests/`touch pwned`.py",
                 "tests/$HOME.py", "tests/test_*.py"]
        for rel in paths:
            self.write(rel)
        self.start()
        done = self.run_tests(*paths)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done, paths)
        self.assertNoPwned()

    def test_a_crafted_name_read_from_git_reaches_the_command_byte_for_byte(self):
        # Scenario: A file name with a command in it
        # Fails when: a test file of a tests commit whose name holds a double quote, a `$(...)` and a letter outside ASCII reaches the command in the quoted form of git's output, or runs its command
        path = 'tests/test_say "hi" $(touch pwned) å.py'
        self.start()
        self.commit_tests("S1", path)
        done = self.run_scope("S1")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done, [path])
        self.assertNoPwned()


class AFileNameWithASpace(SliceCase):

    def test_a_path_with_a_space_reaches_the_command_as_one_argument(self):
        # Scenario: A file name with a space
        # Fails when: the path `tests/upload names.py` reaches the command as two arguments, or changed
        path = "tests/upload names.py"
        self.write(path)
        self.start()
        done = self.run_tests(path)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done, [path])

    def test_a_path_with_a_space_from_a_tests_commit_reaches_the_command_as_one_argument(self):
        # Scenario: A file name with a space
        # Fails when: a test file of a tests commit whose name holds a space is split into two arguments when the list is read from git
        self.start()
        self.commit_tests("S1", "tests/test_upload names.py")
        done = self.run_scope("S1")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done, ["tests/test_upload names.py"])


# The path of the scenario A file name that starts with a dash. A tests commit adds such a file at
# the root of the scratch repo, so `repo.commands.test_files` is DASH_FILES there: a glob with no
# slash, which matches the name of the file at any depth.
DASHED = "--version_test.py"
DASH_FILES = ("*_test.py",)


class AFileNameThatStartsWithADash(SliceCase):
    """The scenario A file name that starts with a dash, at each place that a path reaches the
    command of the test list in `run test_scope`: `--tests`, a test file of a tests commit,
    `--add` and the `May affect` line of the slice block. A test gives such a path to an option of
    the runner as `--tests=<path>` or `--add=<path>`, since argparse reads a separate word that
    starts with `-` as an option of its own.

    Each test here is a guard: the runner rewrote such a path before the scenario was written.
    The expected arguments are the literals of the scenario, `./--version_test.py`, and of the
    rule that it stands for, `./<path>`."""

    def test_guard_a_path_given_with_tests_that_starts_with_a_dash_reaches_the_command_as_dot_path(
            self):
        # A guard of the scenario A file name that starts with a dash, in the form `--tests`.
        # Scenario: A file name that starts with a dash
        # Fails when: `run test_scope --tests=--version_test.py` hands the command the path as it is, a word that starts with `-` and that the command reads as an option, in place of the one argument `./--version_test.py`
        self.write(DASHED)
        self.start()
        done = self.runner("run", "test_scope", "--tests=" + DASHED)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done, ["./--version_test.py"])

    def test_guard_test_files_of_a_tests_commit_that_start_with_a_dash_reach_it_as_dot_paths(
            self):
        # A guard of the scenario in the test list of a slice, from names read from git. The
        # second name starts with one `-` only.
        # Scenario: A file name that starts with a dash
        # Fails when: a test file of a tests commit whose name starts with `-`, such as `--version_test.py` or `-k_test.py`, reaches the command of the test list as git holds it, in place of `./--version_test.py` and `./-k_test.py`
        self.start(test_files=DASH_FILES)
        self.commit_tests("S1", DASHED, "-k_test.py")
        done = self.run_scope("S1")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done, ["./--version_test.py", "./-k_test.py"])

    def test_guard_an_added_path_that_starts_with_a_dash_reaches_the_command_as_dot_path(self):
        # A guard of the scenario in the test list of a slice, from `--add`.
        # Scenario: A file name that starts with a dash
        # Fails when: a path that the test list of a slice gets from `--add=--version_test.py` reaches the command of the test list as it is, in place of `./--version_test.py`
        self.write(DASHED)
        self.start()
        done = self.run_scope("S1", "--add=" + DASHED)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done, ["./--version_test.py"])

    def test_guard_a_may_affect_path_that_starts_with_a_dash_reaches_the_command_as_dot_path(self):
        # A guard of the scenario in the test list of a slice, from the plan: the May affect line
        # of the block of S2 names `--version_test.py` in place of `tests/test_store.py`.
        # Scenario: A file name that starts with a dash
        # Fails when: the path `--version_test.py` of the May affect line of a slice block reaches the command of the test list as it is, in place of `./--version_test.py`
        (self.change / "design.md").write_text(
            DESIGN.replace("May affect: tests/test_store.py", "May affect: " + DASHED),
            encoding="utf-8")
        self.write(DASHED)
        self.start()
        done = self.run_scope("S2")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done, ["./--version_test.py"])

    def test_guard_a_dash_inside_a_path_or_at_the_head_of_a_later_part_reaches_it_unchanged(
            self):
        # A guard of the other side of the edge: only a path whose first character is `-` is
        # rewritten. A `-` inside a name, or at the head of the name of the file after a folder,
        # leaves the path as it is.
        # Scenario: A file name that starts with a dash
        # Fails when: the runner rewrites a path that holds a `-` but does not start with one, such as `tests/a-b_test.py` or `tests/-x_test.py`, or puts `./` before every path of the list
        paths = ["tests/a-b_test.py", "tests/-x_test.py"]
        for rel in paths:
            self.write(rel)
        self.start()
        done = self.run_tests(*paths)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done, ["tests/a-b_test.py", "tests/-x_test.py"])


class DoneWhenOfS3(SliceCase):
    """The Done when line of S3: on a scratch repo with two tests commits and a `May affect`
    line, `runner.py list` prints the three tests with their sources, and `runner.py run
    test_scope` passes a path that holds `; touch pwned` as one argument and creates no file
    `pwned`. The path comes from the tests commit of S2, as git holds it."""

    CRAFTED = "tests/test_a; touch pwned.py"

    def setUp(self):
        super().setUp()
        self.start()
        self.commit_tests("S1", "tests/test_upload.py")
        self.code_commit(1, "src/upload.py")
        self.commit_tests("S2", self.CRAFTED)

    def test_list_prints_the_three_tests_sorted_each_with_its_source(self):
        # Scenario: The tests of the build so far
        # Fails when: `list` of S2 prints other lines than the tests of its two tests commits and of its May affect line, sorted, each once, in the form `<path>  <source>`
        self.assertEqual(self.listed(self.list_of("S2")), [
            "tests/test_a; touch pwned.py  tests commit",
            "tests/test_store.py  may affect",
            "tests/test_upload.py  tests commit",
        ])

    def test_run_test_scope_passes_the_path_with_a_semicolon_as_one_argument(self):
        # Scenario: A file name with a semicolon
        # Fails when: `run test_scope` of S2 does not pass the three tests of its list, with the path that holds `; touch pwned` as one of them, or creates a file `pwned`
        done = self.run_scope("S2")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertArguments("scope", done,
                             [self.CRAFTED, "tests/test_store.py", "tests/test_upload.py"])
        self.assertNoPwned()


# ---------------------------------------------------------------------------
# Slice S7: the runner finds the slice that broke a test
# ---------------------------------------------------------------------------

# The command of the test list of the scratch repo for find. It runs each path that it gets as a
# Python script, from the folder it runs in, and exits 1 when one of them exits non-zero.
RUN_TESTS = """\
import json, os, subprocess, sys
record, paths = sys.argv[1], sys.argv[2:]
with open(record, "a", encoding="utf-8") as fh:
    fh.write(json.dumps({"words": paths, "cwd": os.getcwd()}) + "\\n")
failed = [path for path in paths if subprocess.run([sys.executable, path]).returncode != 0]
sys.exit(1 if failed else 0)
"""

# A test of S1: it passes where `src/upload.py` holds `KEEP = True`, and fails where the file is
# missing or holds anything else.
UPLOAD_TEST = """\
import pathlib, sys
code = pathlib.Path(__file__).resolve().parent.parent / "src" / "upload.py"
sys.exit(0 if code.is_file() and "KEEP = True" in code.read_text(encoding="utf-8") else 1)
"""
STEADY_TEST = "import sys\nsys.exit(0)\n"  # a test that passes at every commit
KEPT = "KEEP = True\n"
BROKEN = "KEEP = False\n"
# A test that a tests commit of S2 adds: it passes where `src/names.py` holds `KEEP = True`. Run
# at a commit where the file of the test does not exist yet, `run_tests.py` fails, as a real test
# runner fails on a path that it cannot find.
NAMES_TEST = UPLOAD_TEST.replace('"upload.py"', '"names.py"')

UPLOAD = "tests/test_upload.py"
STEADY = "tests/test_steady.py"
NAMES = "tests/test_names.py"
FIND_RECORD = "find"

# The titles of the code commits: none names a slice.
CODE_TITLES = {1: "feat(upload): write the upload",
               2: "feat(upload): keep the names of the files",
               3: "feat(upload): keep the quota of a user"}
REFACTOR_TITLE = "refactor(upload): fold the upload into one module"

SLICE_NAME = re.compile(r"\bS\d+\b")
HASH_WORD = re.compile(r"\b[0-9a-f]{7,40}\b")


class FindCase(SliceCase):
    """The scratch repo of SliceCase with `run_tests.py`, whose `repo.commands.test_scope` runs
    `run_tests.py` and appends to the record `find`. `build` makes the working branch of a build
    of three slices, each with a tests commit and a code commit: the tests commit of S1 adds
    `tests/test_upload.py` and `tests/test_steady.py`, the code commit of S1 makes the first
    pass, and the code commit of S2 breaks it (unless `breaks` is false)."""

    def setUp(self):
        super().setUp()
        (self.repo / "run_tests.py").write_text(RUN_TESTS, encoding="utf-8")

    def start_find(self, test_scope=True):
        """Commit the base on `main`, with the test list command `run_tests.py` when
        `test_scope` is true and no `repo.commands.test_scope` when it is false, and start the
        branch `upload`."""
        block = {"command": [sys.executable, "run_tests.py",
                             str(self.records / (FIND_RECORD + ".jsonl"))]}
        self.start(test_scope=block if test_scope else False)

    def head(self):
        return self.git("rev-parse", "HEAD").strip()

    def add_tests(self, slice_name, title, files):
        """A tests commit: it writes the files (path -> text) and carries `Tests-For`."""
        for rel, text in files.items():
            self.write(rel, text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", title, "--trailer", "Tests-For: " + slice_name)
        return self.head()

    def add_code(self, number, title, files, tick=True):
        """A commit with no trailer that writes the files; with `tick` it also ticks the boxes
        of the section `## <number>.` of tasks.md, as the code commit of a slice does."""
        if tick:
            tasks = self.change / "tasks.md"
            tasks.write_text(tasks.read_text(encoding="utf-8").replace(
                "- [ ] %d." % number, "- [x] %d." % number), encoding="utf-8")
        for rel, text in files.items():
            self.write(rel, text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", title)
        return self.head()

    def build(self, breaks=True, test_scope=True):
        self.start_find(test_scope)
        self.add_tests("S1", "test(upload): cover the upload",
                      {UPLOAD: UPLOAD_TEST, STEADY: STEADY_TEST})
        self.s1 = self.add_code(1, CODE_TITLES[1], {"src/upload.py": KEPT})
        self.add_tests("S2", "test(upload): cover the names", {"tests/test_names.py": STEADY_TEST})
        self.s2 = self.add_code(2, CODE_TITLES[2], {"src/upload.py": BROKEN if breaks else KEPT,
                                                    "src/names.py": CODE_BODY})
        self.add_tests("S3", "test(upload): cover the quota", {"tests/test_limits.py": STEADY_TEST})
        self.s3 = self.add_code(3, CODE_TITLES[3], {"src/quota.py": CODE_BODY})

    def find(self, *tests, extra=()):
        return self.runner("find", "--base", BASE, "--test", *tests, *extra)

    def runs(self):
        """The runs of the test list command, one record each: its words and its folder."""
        return self.ran(FIND_RECORD)

    def assertNamesCommit(self, done, commit):
        """Find exits 0 and its stdout holds the hash of `commit`, short or full, and the hash of
        no other commit of the branch or of the base."""
        self.assertEqual(done.returncode, 0, self.where(done))
        words = HASH_WORD.findall(done.stdout)
        self.assertTrue(any(commit.startswith(word) for word in words),
                        "find printed no hash of the commit %s\n%s" % (commit, self.where(done)))
        others = [other for other in self.git("rev-list", BASE + "..HEAD").split()
                  + [self.git("rev-parse", BASE).strip()] if other != commit]
        wrong = [word for word in words if any(other.startswith(word) for other in others)]
        self.assertEqual(wrong, [], "find printed the hash of another commit\n%s"
                         % self.where(done))

    def assertSlice(self, done, slice_name):
        self.assertEqual(sorted(set(SLICE_NAME.findall(done.stdout))), [slice_name],
                         self.where(done))


# ---------------------------------------------------------------------------
# The runner finds the slice that broke a test
# ---------------------------------------------------------------------------


class TheSecondSliceBrokeATest(FindCase):

    def setUp(self):
        super().setUp()
        self.build()

    def test_find_names_the_code_commit_of_s2_and_exits_0(self):
        # Scenario: The second slice broke a test
        # Fails when: find does not exit 0 with the hash of the code commit of S2, where the test of S1 fails first, or names the tests commit of S1 or the code commit of S3 in its place
        self.assertNamesCommit(self.find(UPLOAD), self.s2)

    def test_find_prints_the_title_of_the_commit_that_broke_the_test(self):
        # Scenario: The second slice broke a test
        # Fails when: the output of find lacks the title of the commit where the given test first fails
        done = self.find(UPLOAD)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertIn(CODE_TITLES[2], done.stdout, self.where(done))

    def test_find_names_the_slice_of_the_nearest_tests_commit_before_the_commit(self):
        # Scenario: The second slice broke a test
        # Fails when: find names another slice than S2, such as S1 of the tests commit that added the failing test, or S3 of the tests commit after the commit that broke it
        done = self.find(UPLOAD)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertSlice(done, "S2")

    def test_find_runs_only_the_given_test_through_the_test_list_command(self):
        # Scenario: The second slice broke a test
        # Fails when: find runs the whole suite of `repo.commands.test` at a commit, or gives the command of `repo.commands.test_scope` other words than the one test it was given
        done = self.find(UPLOAD)
        self.assertEqual(done.returncode, 0, self.where(done))
        runs = self.runs()
        self.assertGreaterEqual(len(runs), 2, "find ran the test list command %d times, not at "
                                              "the code commits of S1 and S2\n%s"
                                % (len(runs), self.where(done)))
        self.assertEqual([run["words"] for run in runs], [[UPLOAD]] * len(runs), self.where(done))
        self.assertEqual(self.ran("test"), [], "find ran the whole suite of repo.commands.test")

    def test_of_two_given_tests_find_names_the_commit_where_the_second_fails(self):
        # Scenario: The second slice broke a test
        # Fails when: find runs only the first path after `--test`, so a test given second that fails at the code commit of S2 is never run
        self.assertNamesCommit(self.find(STEADY, UPLOAD), self.s2)

    def find_in_flow(self):
        """Find on the test that S2 breaks, with `--run <run folder>`: it runs the test list
        command at the code commit of S1 (exit 0) and of S2 (exit 1), then stops. Returns the
        run and the lines of the log, each as a JSON object."""
        done = self.find(UPLOAD, extra=("--run", str(self.run_dir)))
        self.assertNamesCommit(done, self.s2)
        lines = []
        for text in self.log_lines():
            try:
                lines.append(json.loads(text))
            except json.JSONDecodeError as error:
                self.fail("a line of the log of find is no JSON object (%s):\n%s" % (error, text))
        return done, lines

    def test_find_with_a_run_folder_logs_one_line_for_each_run_of_the_test_list(self):
        # The requirement The runner logs each run in the run folder: with `--run`, one line
        # for each command that the runner runs. Find runs the test list command once at each
        # code commit up to the one that fails.
        # Scenario: A run in a run of the flow
        # Fails when: find with `--run <run folder>` names another commit than the code commit of S2, or appends no line to `commands.jsonl` for a run of the test list command at a code commit, as it only checks that the run folder exists
        done, lines = self.find_in_flow()
        self.assertEqual(len(self.runs()), 2, "find ran the test list command %d times, not at "
                                              "the code commits of S1 and S2\n%s"
                         % (len(self.runs()), self.where(done)))
        self.assertEqual(len(lines), len(self.runs()), self.where(done))

    def test_each_line_of_find_holds_the_key_test_scope_its_exit_and_its_count_of_tests(self):
        # Scenario: A run in a run of the flow
        # Fails when: a line that find logs lacks a key of the interface sheet, names a key other than `test_scope`, or does not give the exit code of its own run (0 at S1, then 1 at S2), the count 1 of its tests, the seconds and `"whole_suite": false`
        done, lines = self.find_in_flow()
        self.assertEqual(len(lines), 2, self.where(done))
        for line in lines:
            self.assertEqual(sorted(LOG_KEYS - set(line)), [], line)
            self.assertSeconds(line.get("seconds"))
        self.assertEqual([tuple(line.get(key) for key in ("key", "exit", "tests", "whole_suite"))
                          for line in lines],
                         [("test_scope", 0, 1, False), ("test_scope", 1, 1, False)], lines)

    def test_each_line_of_find_names_the_code_commit_that_its_tests_ran_at(self):
        # Assumption: the commit of a line is that of the checkout the command ran in, as for
        # `run`; find runs it in a scratch checkout of each code commit.
        # Scenario: A run in a run of the flow
        # Fails when: the commit of a line that find logs is the HEAD of the checkout, or any commit other than the code commit of the scratch checkout that this run of the test list ran in
        done, lines = self.find_in_flow()
        commits = [line.get("commit") for line in lines]
        self.assertEqual(len(commits), 2, self.where(done))
        for commit, full in zip(commits, (self.s1, self.s2)):
            self.assertTrue(isinstance(commit, str) and 7 <= len(commit) < 40
                            and full.startswith(commit),
                            "the commit %r of a line of find is no short hash of the code commit "
                            "%s that it ran at\n%s" % (commit, full, self.where(done)))


class ACodeCommitThatTicksNoBox(FindCase):

    def test_a_commit_with_no_trailer_that_changes_only_files_outside_openspec_is_a_code_commit(
            self):
        # A code commit holds no Tests-For trailer and changes a file outside openspec/: this
        # edge of the rule changes nothing under openspec/.
        # Scenario: The second slice broke a test
        # Fails when: find skips a commit with no `Tests-For` trailer that changes only files outside `openspec/`, such as a refactor that ticks no box of tasks.md
        self.start_find()
        self.add_tests("S1", "test(upload): cover the upload", {UPLOAD: UPLOAD_TEST})
        self.add_code(1, CODE_TITLES[1], {"src/upload.py": KEPT})
        self.add_tests("S2", "test(upload): cover the names", {"tests/test_names.py": STEADY_TEST})
        refactor = self.add_code(2, REFACTOR_TITLE, {"src/upload.py": BROKEN}, tick=False)
        self.add_code(2, CODE_TITLES[2], {"src/names.py": CODE_BODY})
        done = self.find(UPLOAD)
        self.assertNamesCommit(done, refactor)
        self.assertSlice(done, "S2")


class NoCommitFails(FindCase):

    def test_find_exits_1_when_the_test_passes_at_each_code_commit(self):
        # Scenario: No commit fails
        # Fails when: find exits with another code than 1 when the given test passes at every code commit of the build
        self.build()
        done = self.find(STEADY)
        self.assertEqual(done.returncode, 1, self.where(done))

    def test_find_runs_the_test_once_at_each_of_the_three_code_commits(self):
        # Scenario: No commit fails
        # Fails when: find, with no commit that fails, runs the given test at a commit that is no code commit, or misses one of the three code commits
        self.build()
        done = self.find(STEADY)
        self.assertEqual(done.returncode, 1, self.where(done))
        self.assertEqual(len(self.runs()), 3, self.where(done))

    def test_a_tests_commit_where_the_test_fails_is_no_code_commit(self):
        # A code commit holds no Tests-For trailer: the test of S1 fails at its own tests commit,
        # where src/upload.py does not exist yet, and passes at each code commit.
        # Scenario: No commit fails
        # Fails when: find runs the tests at a tests commit and names it, so a test that fails only before the code of its slice exists counts as broken
        self.build(breaks=False)
        done = self.find(UPLOAD)
        self.assertEqual(done.returncode, 1, self.where(done))

    def test_a_commit_that_changes_only_files_under_openspec_is_no_code_commit(self):
        # A code commit changes a file outside openspec/: the test stands on the base with no
        # code, so it fails at the commit that only notes the plan, and passes at the code
        # commit of S1.
        # Scenario: No commit fails
        # Fails when: find counts a commit with no trailer that changes only files under `openspec/` as a code commit, and names it
        self.write(UPLOAD, UPLOAD_TEST)
        self.start_find()
        design = self.change / "design.md"
        design.write_text(design.read_text(encoding="utf-8") + "\nA note of the plan.\n",
                          encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "docs(upload): note the plan")
        self.add_code(1, CODE_TITLES[1], {"src/upload.py": KEPT})
        done = self.find(UPLOAD)
        self.assertEqual(done.returncode, 1, self.where(done))


class ATestThatALaterTestsCommitAdded(FindCase):
    """Find runs the given tests at each code commit where they exist: a commit where a given test
    does not exist yet is no commit where it fails. The expected value: find names the first code
    commit at which a given test fails while it exists. The test `tests/test_names.py` of S2 does
    not exist at the code commit of S1."""

    def late_test(self, breaks=True):
        """S1 adds `tests/test_upload.py` and makes it pass; the tests commit of S2 adds
        `tests/test_names.py` and the code commit of S2 makes it pass; the code commit of S3
        breaks it, unless `breaks` is false."""
        self.start_find()
        self.add_tests("S1", "test(upload): cover the upload", {UPLOAD: UPLOAD_TEST})
        self.s1 = self.add_code(1, CODE_TITLES[1], {"src/upload.py": KEPT})
        self.add_tests("S2", "test(upload): cover the names", {NAMES: NAMES_TEST})
        self.s2 = self.add_code(2, CODE_TITLES[2], {"src/names.py": KEPT})
        self.add_tests("S3", "test(upload): cover the quota", {"tests/test_limits.py": STEADY_TEST})
        self.s3 = self.add_code(3, CODE_TITLES[3], {"src/names.py": BROKEN if breaks else KEPT,
                                                    "src/quota.py": CODE_BODY})

    def test_find_names_the_code_commit_of_s3_that_broke_a_test_that_s2_added(self):
        # The edge of the rule: the test exists at the code commit that breaks it and does not
        # exist at the code commit of S1 before it.
        # Scenario: The second slice broke a test
        # Fails when: find counts the code commit of S1, where the test that the tests commit of S2 added does not exist yet, as the commit where it fails, and names S1 in place of the code commit of S3 and the slice S3
        self.late_test()
        done = self.find(NAMES)
        self.assertNamesCommit(done, self.s3)
        self.assertSlice(done, "S3")

    def test_find_exits_1_when_a_test_that_s2_added_passes_wherever_it_exists(self):
        # Scenario: No commit fails
        # Fails when: find exits 0 and names a code commit before the tests commit that added the given test, although the test passes at each code commit where it exists
        self.late_test(breaks=False)
        done = self.find(NAMES)
        self.assertEqual(done.returncode, 1, self.where(done))

    def test_guard_find_runs_no_command_with_no_test_where_no_given_test_exists(self):
        # A guard: it passes before the fix, and keeps a fix from running the command of the test
        # list with no path at a commit where none of the given tests exists.
        # Scenario: No commit fails
        # Fails when: at a code commit where none of the given tests exists, find runs the command of the test list with no path at all, which runs the whole suite of a runner such as pytest
        self.late_test(breaks=False)
        done = self.find(NAMES)
        self.assertEqual([run["words"] for run in self.runs() if not run["words"]], [],
                         self.where(done))

    def test_guard_a_given_test_that_fails_where_another_does_not_exist_yet_names_that_commit(
            self):
        # A guard: it passes before the fix, and keeps a fix from skipping a whole commit where
        # one of the given tests does not exist yet. `tests/test_upload.py` stands on the base
        # and passes there; the code commit of S1 breaks it, before the tests commit of S2 adds
        # `tests/test_names.py`.
        # Scenario: The second slice broke a test
        # Fails when: find skips a code commit because one given test does not exist there, so the code commit of S1, where the other given test exists and fails, is not named
        self.write(UPLOAD, UPLOAD_TEST)
        self.write("src/upload.py", KEPT)
        self.start_find()
        self.add_tests("S1", "test(upload): cover the upload", {STEADY: STEADY_TEST})
        broke = self.add_code(1, CODE_TITLES[1], {"src/upload.py": BROKEN})
        self.add_tests("S2", "test(upload): cover the names", {NAMES: NAMES_TEST})
        self.add_code(2, CODE_TITLES[2], {"src/names.py": KEPT})
        done = self.find(NAMES, UPLOAD)
        self.assertNamesCommit(done, broke)
        self.assertSlice(done, "S1")


class TheCheckoutIsLeftAsItWas(FindCase):
    """The build of three slices, with an unstaged change, a staged change and an untracked file
    in the checkout, so that a reset, a checkout or a stash that find leaves behind shows. Each
    test runs find twice: once on the test that S2 breaks (exit 0) and once on a test that
    never fails (exit 1)."""

    OUTCOMES = ((UPLOAD, 0), (STEADY, 1))

    def setUp(self):
        super().setUp()
        self.build()
        (self.repo / "README.md").write_text("A line that is not committed.\n", encoding="utf-8")
        self.write("src/names.py", "NAMES = []\n")
        self.git("add", "src/names.py")
        (self.repo / "notes.txt").write_text("A note that git does not track.\n",
                                             encoding="utf-8")

    def status(self):
        return self.git("status", "--porcelain=v2", "--branch", "--untracked-files=all")

    def tree(self):
        """Each file of the working tree, outside `.git`, with its bytes."""
        return {str(path.relative_to(self.repo)): path.read_bytes()
                for path in self.repo.rglob("*")
                if path.is_file() and ".git" not in path.relative_to(self.repo).parts}

    def assertSameAfterFind(self, observe):
        for test, code in self.OUTCOMES:
            with self.subTest(test=test):
                before = observe()
                done = self.find(test)
                self.assertEqual(done.returncode, code, self.where(done))
                self.assertEqual(observe(), before, self.where(done))

    def test_git_status_shows_what_it_showed_before(self):
        # Scenario: The checkout is left as it was
        # Fails when: after find, `git status` of the checkout differs from before: HEAD moved or left the branch `upload`, or a staged, an unstaged or an untracked change is lost or added
        self.assertSameAfterFind(self.status)

    def test_the_files_of_the_working_tree_keep_their_bytes(self):
        # Scenario: The checkout is left as it was
        # Fails when: find writes over a file of the working tree, so an uncommitted change comes back with other bytes even where `git status` still shows the file as changed
        self.assertSameAfterFind(self.tree)

    def test_no_worktree_of_find_is_left(self):
        # Scenario: The checkout is left as it was
        # Fails when: find leaves a scratch worktree behind, so `git worktree list` holds an entry after find that it did not hold before
        self.assertSameAfterFind(lambda: self.git("worktree", "list", "--porcelain"))

    def test_no_branch_tag_or_stash_of_find_is_left(self):
        # Scenario: The checkout is left as it was
        # Fails when: find leaves a branch, a tag, a stash entry or another ref of its own in the repo, or moves a ref that was there
        self.assertSameAfterFind(
            lambda: self.git("for-each-ref", "--format=%(refname) %(objectname)"))

    def test_the_folder_that_the_tests_ran_in_is_removed_after_find(self):
        # Scenario: The checkout is left as it was
        # Fails when: a folder that find ran the tests in still exists after find, as a scratch checkout left behind outside git's list of worktrees
        for test, code in self.OUTCOMES:
            done = self.find(test)
            self.assertEqual(done.returncode, code, self.where(done))
        folders = sorted({run["cwd"] for run in self.runs()})
        self.assertTrue(folders, "find ran no test")
        self.assertEqual([folder for folder in folders if Path(folder).exists()], [],
                         "the folders that find ran the tests in are left")

    def test_the_tests_run_in_a_scratch_checkout_and_not_in_the_checkout(self):
        # Scenario: The checkout is left as it was
        # Fails when: find checks out each commit in the checkout itself and runs the tests there, not in a scratch checkout of the commit
        for test, code in self.OUTCOMES:
            done = self.find(test)
            self.assertEqual(done.returncode, code, self.where(done))
        folders = [run["cwd"] for run in self.runs()]
        self.assertTrue(folders, "find ran no test")
        self.assertEqual([folder for folder in folders
                          if Path(folder).resolve() == self.repo.resolve()], [],
                         "find ran the tests in the checkout itself")


# ---------------------------------------------------------------------------
# The runner tells its own refusal from a failure of the command (the parts of S7)
# ---------------------------------------------------------------------------


class FindInARepoWithNoTestList(FindCase):

    def test_find_with_no_test_list_exits_125_names_the_key_and_runs_nothing(self):
        # Scenario: Find in a repo with no test list
        # Fails when: with no `repo.commands.test_scope`, find falls back to the whole suite of `repo.commands.test` at a commit, logs a line, or does not exit 125 with one `runner:` line that names `repo.commands.test_scope`
        self.build(test_scope=False)
        done = self.find(UPLOAD, extra=("--run", str(self.run_dir)))
        self.assertRefused(done, "repo.commands.test_scope")
        self.assertEqual((self.ran("test"), self.ran("check"), self.runs(), self.log_lines()),
                         ([], [], [], []), self.where(done))


class AFindThatMissesAnOption(FindCase):

    def test_find_with_no_base_or_no_test_exits_125_and_names_the_option(self):
        # Scenario: A call that misses an option
        # Fails when: find with no `--base`, or with no `--test`, runs the tests at a commit, or does not exit 125 with one `runner:` line that names the option it misses
        self.build()
        for missing, args in (("--base", ("find", "--test", UPLOAD)),
                              ("--test", ("find", "--base", BASE))):
            with self.subTest(missing=missing):
                done = self.runner(*args)
                self.assertRefused(done, missing)
                self.assertEqual(self.runs(), [], self.where(done))


class AFindWithABaseThatStartsWithADash(FindCase):

    def test_guard_find_with_a_base_that_starts_with_a_dash_runs_nothing(self):
        # A guard of the scenario An input that the runner does not take, in find: OPTION_BASE.
        # Scenario: An input that the runner does not take
        # Fails when: `find` with a base that starts with `-`, such as `--output=x`, hands it to git, which writes the file `x..HEAD`, or runs the test list command at a commit, or logs a line, in place of exit 125 with one `runner:` line that names the base
        self.build()
        before = self.files()
        done = self.runner("find", "--base=" + OPTION_BASE, "--test", UPLOAD,
                           "--run", str(self.run_dir))
        self.assertTookNothing(before, done, token(OPTION_BASE))


# ---------------------------------------------------------------------------
# The runner passes each test of the list as one argument (critical: security), in find
# ---------------------------------------------------------------------------


class FindPassesEachTestAsOneArgument(FindCase):

    def test_a_failing_test_whose_path_holds_a_semicolon_reaches_the_command_as_one_word(self):
        # Scenario: A file name with a semicolon
        # Fails when: find hands a failing test whose path holds `; touch pwned` to the command of the test list split or through a shell, so the command gets other words or a file `pwned` is created
        crafted = "tests/test_a; touch pwned.py"
        self.start_find()
        self.add_tests("S1", "test(upload): cover the upload", {crafted: UPLOAD_TEST})
        self.add_code(1, CODE_TITLES[1], {"src/upload.py": KEPT})
        self.add_tests("S2", "test(upload): cover the names", {"tests/test_names.py": STEADY_TEST})
        broke = self.add_code(2, CODE_TITLES[2], {"src/upload.py": BROKEN})
        done = self.find(crafted)
        self.assertNamesCommit(done, broke)
        runs = self.runs()
        self.assertEqual([run["words"] for run in runs], [[crafted]] * len(runs), self.where(done))
        self.assertNoPwned()

    def test_guard_find_hands_a_test_that_starts_with_a_dash_to_the_command_as_a_dot_path(self):
        # A guard of the scenario A file name that starts with a dash, in find, at the one code
        # commit of the branch. The command of the test list runs each path it gets with Python,
        # which reads a word that starts with `-` as an option of its own and exits 2; the test
        # passes at every commit only when the command runs the file. The path goes to find as
        # `--test=<path>`, since argparse reads a separate word that starts with `-` as an option.
        # Scenario: A file name that starts with a dash
        # Fails when: find hands the test `--version_test.py` to the command of the test list at a code commit as it is, so Python reads it as an option and fails there and find names that commit, in place of the one argument `./--version_test.py`
        self.start_find()
        self.add_tests("S1", "test(upload): cover the upload", {DASHED: STEADY_TEST})
        self.add_code(1, CODE_TITLES[1], {"src/upload.py": KEPT})
        done = self.runner("find", "--base", BASE, "--test=" + DASHED)
        self.assertEqual([run["words"] for run in self.runs()], [["./--version_test.py"]],
                         self.where(done))
        self.assertEqual(done.returncode, 1, self.where(done))


# ---------------------------------------------------------------------------
# Slice S8: the runner prints the numbers of the build report
# ---------------------------------------------------------------------------

# The two marks of a test, built so that no line of this file is a line of either form.
SCENARIO_MARK = "Scenario" + ":"
FAILS_WHEN_MARK = "Fails when" + ":"

SLICE_HEADER = ["Slice", "Scenarios", "Tests", "Seconds of its test list"]
STAGE_HEADER = ["Stage", "Seconds of the whole suite"]
NUMBER = re.compile(r"\d+(?:\.\d+)?")


def scratch_test(name, scenario, fails_when):
    """One test of a scratch test file, with its two lines; with no scenario, the line
    `Scenario:` is left out."""
    lines = ["def test_%s():" % name]
    if scenario is not None:
        lines.append("    # %s %s" % (SCENARIO_MARK, scenario))
    lines.append("    # %s %s" % (FAILS_WHEN_MARK, fails_when))
    lines.append("    pass")
    return "\n".join(lines) + "\n\n"


# The tests commits of the two slices. S1: two tests commits, the second a correction that adds
# one more test with a scenario line that the first already holds; 2 distinct scenario lines and
# 3 fails-when lines. S2: two tests with one scenario line; 1 scenario and 2 tests.
S1_FIRST = (scratch_test("a_file_is_uploaded", "A file is uploaded", "an upload stores no file")
            + scratch_test("a_name_that_is_too_long", "A name is too long",
                           "a name of 256 bytes is stored"))
S1_CORRECTION = scratch_test("a_file_is_uploaded_twice", "A file is uploaded",
                             "a second upload of one file stores two copies")
S2_TESTS = (scratch_test("a_name_is_kept", "A name is kept",
                         "the stored name differs from the given one")
            + scratch_test("a_name_keeps_its_case", "A name is kept",
                           "the case of a name is changed"))
# S1 of the scenario A slice whose tests name no scenario: two tests with no scenario line.
S1_NO_SCENARIO = (scratch_test("an_upload_of_a_file", None, "an upload stores no file")
                  + scratch_test("an_upload_of_a_long_name", None, "a name of 256 bytes is stored"))


# The two lines stand "in a comment or in the docstring" (test-rules: Each test names its scenario
# and what makes it fail), in any comment form (the decision "In what form does a test name its
# scenario and its Fails when line?"). S1 in two more forms, each with 2 distinct scenario lines
# and 2 fails-when lines.
def docstring_test(name, scenario, fails_when, one_line):
    """A test whose docstring opens with the scenario line: a one-line docstring with a comment of
    the fails-when line under it, or a docstring of the two lines."""
    lines = ["def test_%s():" % name]
    if one_line:
        lines += ['    """%s %s"""' % (SCENARIO_MARK, scenario),
                  "    # %s %s" % (FAILS_WHEN_MARK, fails_when)]
    else:
        lines += ['    """%s %s' % (SCENARIO_MARK, scenario),
                  '    %s %s"""' % (FAILS_WHEN_MARK, fails_when)]
    return "\n".join(lines + ["    pass"]) + "\n\n"


def slash_test(name, scenario, fails_when):
    """A test of a language whose comments start with `//`, such as JavaScript or Go."""
    return "\n".join(['test("%s", () => {' % name,
                      "  // %s %s" % (SCENARIO_MARK, scenario),
                      "  // %s %s" % (FAILS_WHEN_MARK, fails_when),
                      "});"]) + "\n\n"


S1_DOCSTRINGS = (docstring_test("a_file_is_uploaded", "A file is uploaded",
                                "an upload stores no file", one_line=True)
                 + docstring_test("a_name_that_is_too_long", "A name is too long",
                                  "a name of 256 bytes is stored", one_line=False))
S1_SLASHES = (slash_test("a file is uploaded", "A file is uploaded", "an upload stores no file")
              + slash_test("a name that is too long", "A name is too long",
                           "a name of 256 bytes is stored"))
# The other side: one test with its two lines in comments, whose code holds both marks inside a
# string, not at the head of a comment or a docstring; 1 scenario and 1 fails-when line.
S1_MARKS_IN_CODE = scratch_test("the_marks_of_a_fixture", "A file is uploaded",
                                "an upload stores no file").replace(
    "    pass\n", '    lines = ["%s a line of a fixture", "%s a line of a fixture"]\n'
    % (SCENARIO_MARK, FAILS_WHEN_MARK))


def log_line(minute, key, stage, seconds, slice_name=None, part=None, tests=None, code=0):
    """One line of `commands.jsonl` in the form of the log of S1: `test` is the whole suite,
    `test_scope` with a slice the test list of that slice."""
    words = {"test": "python3 -m unittest", "check": "python3 -I -B maintainer/check_tree.py",
             "test_scope": "python3 -m unittest tests/test_upload.py tests/test_names.py"}
    return {"at": "2026-12-12T09:%02d:00Z" % minute, "key": key, "command": words[key],
            "stage": stage, "slice": slice_name, "part": part, "commit": "1a2b3c4", "exit": code,
            "seconds": seconds, "tests": tests, "whole_suite": key == "test"}


# The log of the scenario Two slices and three runs of the whole suite: a run of `test` in the
# stage Set-up, the test-list runs of S1 and S2, and two runs of `test` in the stage Whole suite
# and docs.
SCENARIO_LOG = [
    log_line(0, "test", "Set-up", 612.4),
    log_line(20, "test_scope", "Code", 3.2, slice_name="S1", part="g", tests=2),
    log_line(40, "test_scope", "Code", 4.5, slice_name="S2", part="g", tests=4),
    log_line(50, "test", "Whole suite and docs", 640.1),
    log_line(59, "test", "Whole suite and docs", 655.0),
]
WHOLE_SUITE_ROWS = [("Set-up", [612.4]), ("Whole suite and docs", [640.1]),
                    ("Whole suite and docs", [655.0])]


def is_row(line):
    return line.startswith("|")


def cells(line):
    """The cells of a table row, each without its spaces and its backticks or stars."""
    inner = line[1:-1] if len(line) > 1 and line.endswith("|") else line[1:]
    return [cell.strip().strip("`*").strip() for cell in inner.split("|")]


def is_separator(line):
    return is_row(line) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells(line))


def tables(text):
    """Each Markdown table of text, as (its header cells, its body rows as lists of cells). A
    table starts at a row that a separator row follows, and ends at a line that is no row or at
    the header of the next table."""
    lines = [line.strip() for line in text.splitlines()]
    headers = [at for at in range(len(lines) - 1)
               if is_row(lines[at]) and not is_separator(lines[at]) and is_separator(lines[at + 1])]
    found = []
    for at in headers:
        rows = []
        for line_at in range(at + 2, len(lines)):
            if not is_row(lines[line_at]) or line_at in headers:
                break
            rows.append(cells(lines[line_at]))
        found.append((cells(lines[at]), rows))
    return found


def numbers_of(cell):
    return [float(value) for value in NUMBER.findall(cell)]


class NumbersCase(SliceCase):
    """The scratch repo of SliceCase on the branch `upload`, with the tests commits of S1 and S2
    and a code commit after each slice, and the run folder with a log that the test writes."""

    def add_tests(self, slice_name, files, append=False):
        """A tests commit of `slice_name`: it writes (or, with `append`, extends) each file."""
        for rel, text in files.items():
            path = self.repo / rel
            old = path.read_text(encoding="utf-8") if append and path.is_file() else ""
            self.write(rel, old + text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "test(upload): cover slice %s" % slice_name,
                 "--trailer", "Tests-For: " + slice_name)

    def two_slices(self, s1=None, base=None, s1_file="tests/test_upload.py"):
        """The tests commits of S1 (with their correction) and of S2, each slice closed by its
        code commit. `s1` replaces the tests of S1 and its correction, in the file `s1_file`.
        `base` is a file (path -> text) of a tests commit of S1 on the base branch, before the
        working branch starts."""
        self.configure(check=self.probe("check"), test=self.probe("test"),
                       test_scope=self.scope())
        self.git("branch", "-M", BASE)
        if base is not None:
            self.add_tests("S1", base)
        self.git("checkout", "-q", "-b", CHANGE)
        if s1 is None:
            self.add_tests("S1", {"tests/test_upload.py": S1_FIRST})
            self.add_tests("S1", {"tests/test_upload.py": S1_CORRECTION}, append=True)
        else:
            self.add_tests("S1", {s1_file: s1})
        self.code_commit(1, "src/upload.py")
        self.add_tests("S2", {"tests/test_names.py": S2_TESTS})
        self.code_commit(2, "src/names.py")

    def write_log(self, lines):
        (self.run_dir / LOG).write_text("".join(json.dumps(line) + "\n" for line in lines),
                                        encoding="utf-8")

    def numbers(self, *args):
        return self.runner("numbers", *args)

    def printed(self, lines=SCENARIO_LOG):
        """Write the log, run `numbers` and return its two tables: (the slice table, the stage
        table), each as (its header, its rows), after a check that it exited 0."""
        self.write_log(lines)
        done = self.numbers("--run", str(self.run_dir), "--base", BASE)
        self.assertEqual(done.returncode, 0, self.where(done))
        found = tables(done.stdout)
        slices = [table for table in found if table[0] and table[0][0] == "Slice"]
        stages = [table for table in found if table[0] and table[0][0] == "Stage"]
        self.assertEqual((len(slices), len(stages)), (1, 1),
                         "numbers printed no table of the slices and one of the whole suite, "
                         "each once:\n%s" % done.stdout)
        return slices[0], stages[0]

    def slice_rows(self, table):
        """The rows of the slice table, by slice: (scenarios, tests, the seconds sorted)."""
        rows = {}
        for row in table[1]:
            self.assertEqual(len(row), 4, "a row of the slice table has no four cells: %r" % row)
            self.assertNotIn(row[0], rows, "the slice table holds two rows of %s" % row[0])
            rows[row[0]] = (numbers_of(row[1]), numbers_of(row[2]), sorted(numbers_of(row[3])))
        return rows

    def stage_rows(self, table):
        """The rows of the stage table, sorted: (stage, its seconds)."""
        for row in table[1]:
            self.assertEqual(len(row), 2, "a row of the stage table has no two cells: %r" % row)
        return sorted((row[0], numbers_of(row[1])) for row in table[1])


# ---------------------------------------------------------------------------
# The runner prints the numbers of the build report
# ---------------------------------------------------------------------------


class TwoSlicesAndThreeRunsOfTheWholeSuite(NumbersCase):

    def test_the_numbers_hold_one_row_for_s1_and_one_for_s2_with_the_seconds_of_its_test_list(
            self):
        # Scenario: Two slices and three runs of the whole suite
        # Fails when: the slice table of `numbers` lacks the row of S1 or of S2, holds a row of another slice, or gives a slice other seconds than those of its test-list run in the log
        self.two_slices()
        slices, _ = self.printed()
        rows = self.slice_rows(slices)
        self.assertEqual({name: row[2] for name, row in rows.items()},
                         {"S1": [3.2], "S2": [4.5]})

    def test_the_numbers_hold_three_rows_for_the_whole_suite_each_with_its_stage_and_seconds(
            self):
        # Scenario: Two slices and three runs of the whole suite
        # Fails when: the whole-suite table of `numbers` does not hold exactly the run of Set-up and the two runs of Whole suite and docs, each with its own stage and its own seconds from the log
        self.two_slices()
        _, stages = self.printed()
        self.assertEqual(self.stage_rows(stages), WHOLE_SUITE_ROWS)

    def test_the_row_of_a_slice_counts_its_distinct_scenario_lines_and_its_fails_when_lines(self):
        # Scenario: Two slices and three runs of the whole suite
        # Fails when: the counts of a slice row miss a correction tests commit, count a scenario line that two tests share twice, or count the lines of the file and not the lines that the tests commits add
        self.two_slices()
        slices, _ = self.printed()
        rows = self.slice_rows(slices)
        self.assertEqual({name: row[:2] for name, row in rows.items()},
                         {"S1": ([2.0], [3.0]), "S2": ([1.0], [2.0])})

    def test_the_two_tables_have_the_columns_of_the_interface_sheet(self):
        # Scenario: Two slices and three runs of the whole suite
        # Fails when: the tables of `numbers` name their columns other than `| Slice | Scenarios | Tests | Seconds of its test list |` and `| Stage | Seconds of the whole suite |`
        self.two_slices()
        slices, stages = self.printed()
        self.assertEqual((slices[0], stages[0]), (SLICE_HEADER, STAGE_HEADER))

    def test_each_run_of_the_test_list_of_a_slice_gives_its_seconds(self):
        # Scenario: Two slices and three runs of the whole suite
        # Fails when: the row of a slice whose test list ran twice gives only one of the two runs, or their sum, and not the seconds of each run
        self.two_slices()
        log = SCENARIO_LOG[:2] + [
            log_line(25, "test_scope", "Code", 3.4, slice_name="S1", part="g", tests=2, code=1),
        ] + SCENARIO_LOG[2:]
        slices, _ = self.printed(log)
        self.assertEqual(self.slice_rows(slices)["S1"][2], [3.2, 3.4])

    def test_a_run_of_the_check_command_or_of_the_new_tests_counts_for_no_row(self):
        # Scenario: Two slices and three runs of the whole suite
        # Fails when: a run of the check command, or a run of the new tests at the red check that names no slice, shows in the numbers as a run of a test list or of the whole suite
        self.two_slices()
        log = list(SCENARIO_LOG)
        log.insert(1, log_line(10, "check", "Set-up", 41.3))
        log.insert(2, log_line(15, "test_scope", "Tests first", 0.8, tests=2))
        log.insert(4, log_line(21, "check", "Code", 40.2, slice_name="S1", part="g"))
        log.append(log_line(59, "check", "Whole suite and docs", 43.0))
        slices, stages = self.printed(log)
        self.assertEqual(({name: row[2] for name, row in self.slice_rows(slices).items()},
                          self.stage_rows(stages)),
                         ({"S1": [3.2], "S2": [4.5]}, WHOLE_SUITE_ROWS))

    def test_a_tests_commit_on_the_base_branch_counts_for_no_slice(self):
        # Scenario: Two slices and three runs of the whole suite
        # Fails when: `numbers` counts the scenario and fails-when lines of a tests commit that stands on the base branch, before the working branch, for the slice of its trailer
        self.two_slices(base={"tests/test_store.py": scratch_test(
            "a_file_is_stored", "A file is stored on the base", "a stored file is lost")})
        slices, _ = self.printed()
        self.assertEqual(self.slice_rows(slices)["S1"][:2], ([2.0], [3.0]))

    def counts_of_s1(self, text, path="tests/test_upload.py"):
        """The counts of scenarios and tests of the row of S1, with `text` as its tests."""
        self.two_slices(s1=text, s1_file=path)
        slices, _ = self.printed()
        rows = self.slice_rows(slices)
        self.assertIn("S1", rows, "the slice table holds no row of S1")
        return rows["S1"][:2]

    def test_a_scenario_line_that_opens_a_docstring_counts(self):
        # Scenario: Two slices and three runs of the whole suite
        # Fails when: `numbers` counts a scenario line only after an optional `#`, so a docstring that opens with it, one line or two, gives the slice fewer scenarios than its tests name
        self.assertEqual(self.counts_of_s1(S1_DOCSTRINGS), ([2.0], [2.0]))

    def test_the_two_lines_in_slash_comments_count(self):
        # Scenario: Two slices and three runs of the whole suite
        # Fails when: `numbers` reads no scenario line and no fails-when line in a `//` comment, so the tests of a JavaScript or Go file count 0 scenarios and 0 tests
        self.assertEqual(self.counts_of_s1(S1_SLASHES, "tests/upload.test.js"), ([2.0], [2.0]))

    def test_guard_a_mark_inside_a_string_of_the_code_counts_for_nothing(self):
        # A guard of the other side: it passes before the fix, and keeps a fix from counting a
        # mark that stands anywhere in a line.
        # Scenario: Two slices and three runs of the whole suite
        # Fails when: `numbers` counts a scenario or fails-when mark that stands inside a string of the code of a test, not at the head of a comment or a docstring, as one more scenario or test
        self.assertEqual(self.counts_of_s1(S1_MARKS_IN_CODE), ([1.0], [1.0]))


class ASliceWhoseTestsNameNoScenario(NumbersCase):

    def test_the_row_of_s1_gives_0_scenarios(self):
        # Scenario: A slice whose tests name no scenario
        # Fails when: the row of a slice whose tests commit adds tests with no scenario line gives a count other than 0, or the slice has no row
        self.two_slices(s1=S1_NO_SCENARIO)
        slices, _ = self.printed()
        rows = self.slice_rows(slices)
        self.assertIn("S1", rows, "the slice table holds no row of S1")
        self.assertEqual(rows["S1"][0], [0.0])


class ANumbersCallThatMissesAnOption(NumbersCase):

    def test_numbers_with_no_run_or_no_base_exits_125_and_names_the_option(self):
        # Scenario: A call that misses an option
        # Fails when: `numbers` with no `--run`, or with no `--base`, prints a table, or does not exit 125 with one `runner:` line that names the option it misses
        self.two_slices()
        self.write_log(SCENARIO_LOG)
        for missing, args in (("--run", ("--base", BASE)),
                              ("--base", ("--run", str(self.run_dir)))):
            with self.subTest(missing=missing):
                done = self.numbers(*args)
                self.assertRefused(done, missing)
                self.assertEqual(done.stdout, "", self.where(done))


class ANumbersCallWithABaseThatStartsWithADash(NumbersCase):

    def test_guard_numbers_with_a_base_that_starts_with_a_dash_prints_no_table(self):
        # A guard of the scenario An input that the runner does not take, in numbers: OPTION_BASE.
        # Scenario: An input that the runner does not take
        # Fails when: `numbers` with a base that starts with `-`, such as `--output=x`, hands it to git, which writes the file `x..HEAD`, and prints the two tables, in place of exit 125 with one `runner:` line that names the base
        self.two_slices()
        self.write_log(SCENARIO_LOG)
        before = self.files()
        done = self.numbers("--run", str(self.run_dir), "--base=" + OPTION_BASE)
        self.assertTookNothing(before, done, token(OPTION_BASE))


# ---------------------------------------------------------------------------
# The runner takes the stages of verify (verify-passes-and-findings, slice S1)
# ---------------------------------------------------------------------------

# The five stages of verify, the four stages of Ship and the six stages of Build, as `--stage`
# takes them (design.md of phases-review-ship, interface sheet The runner).
VERIFY_STAGES = ("Intake", "Mechanical checks", "Reading checks", "Report and verdict",
                 "Fix round")
SHIP_STAGES = ("Final review", "Push and checks", "Archive", "Ready and merge")
BUILD_STAGES = ("Intake", "Set-up", "Tests first", "Code", "Whole suite and docs",
                "Report and hand-off")
# Stages of no phase: the old stages of verify that the stages of verify-passes-and-findings
# replaced.
OLD_VERIFY_STAGES = ("Repo checks", "Review")
# The sixth stage of verify that phases-review-ship retires: the final review of Ship takes its
# place.
RETIRED_STAGE = "Result gate and hand-off"


class StageCase(RunnerCase):
    """RunnerCase with a probe as the test command, run at a stage of a run of the flow."""

    def setUp(self):
        super().setUp()
        self.configure(test=self.probe("test"))

    def run_at(self, stage):
        return self.runner("run", "test", "--run", str(self.run_dir), "--stage", stage)

    def assertEachStageIsLogged(self, stages):
        """Each stage runs the test command once and adds one line of that stage to the log."""
        for stage in stages:
            with self.subTest(stage=stage):
                before = len(self.log_lines())
                done = self.run_at(stage)
                self.assertEqual(done.returncode, 0, self.where(done))
                lines = self.log_lines()
                self.assertEqual(len(lines), before + 1, self.where(done))
                self.assertEqual(json.loads(lines[-1]).get("stage"), stage, lines[-1])


class AStageOfVerify(StageCase):
    """The requirement The runner takes the stages of verify: `--stage` takes each stage of the
    build and each stage of verify, and refuses any other stage. The refusal is not tested for its
    exit code: the interface sheet gives 2, and the requirement The runner tells its own refusal
    from a failure of the command gives 125."""

    def test_run_test_at_the_stage_mechanical_checks_logs_that_stage(self):
        # Scenario: A stage of verify
        # Fails when: `run test --run <run folder> --stage "Mechanical checks"` is refused, runs no test command, or logs a line whose stage is not `Mechanical checks`
        done = self.run_at("Mechanical checks")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual(len(self.ran("test")), 1, self.where(done))
        self.assertEqual(self.only_line(done).get("stage"), "Mechanical checks")

    def test_each_stage_of_verify_is_taken_and_logged_as_given(self):
        """Scenario: A stage of verify
        The five stages of verify of phases-review-ship.

        Fails when: the runner refuses one of the five stages of verify, Intake, Mechanical
        checks, Reading checks, Report and verdict or Fix round, or logs it under another name
        """
        self.assertEachStageIsLogged(VERIFY_STAGES)

    def test_guard_each_stage_of_the_build_is_still_taken(self):
        # A guard: the six stages of Build, which the runner took before the change, stay taken.
        # Scenario: A stage of verify
        # Fails when: a stage of the build that the runner took before the change, such as Set-up or Whole suite and docs, is refused once the stages of verify are added
        self.assertEachStageIsLogged(BUILD_STAGES)

    def test_guard_a_stage_of_neither_phase_is_refused_and_runs_nothing(self):
        # A guard of the other side: the runner refused these stages before the change too.
        # Scenario: A stage of verify
        # Fails when: the runner takes a stage that is neither of the build nor of verify, such as the old stage `Repo checks` of verify, and runs the command or logs a line for it
        for stage in OLD_VERIFY_STAGES:
            with self.subTest(stage=stage):
                done = self.run_at(stage)
                self.assertNotEqual(done.returncode, 0, self.where(done))
                self.assertEqual(self.ran("test"), [], self.where(done))
                self.assertEqual(self.log_lines(), [], self.where(done))


class AStageOfShip(StageCase):
    """The requirement The runner takes the stages of verify, as phases-review-ship changes it:
    `--stage` takes each of the four stages of Ship and logs it on the line of the run, and
    refuses the stage `Result gate and hand-off`, which is no stage of verify any more, as it
    refuses any unknown stage: it runs nothing and writes no line."""

    def test_run_test_at_the_stage_push_and_checks_logs_that_stage(self):
        """Scenario: A stage of Ship

        Fails when: `run test --run <run folder> --stage "Push and checks"` is refused, runs no
        test command, or logs a line whose stage is not `Push and checks`
        """
        done = self.run_at("Push and checks")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual(len(self.ran("test")), 1, self.where(done))
        self.assertEqual(self.only_line(done).get("stage"), "Push and checks")

    def test_run_test_at_the_stage_final_review_logs_that_stage(self):
        """Scenario: A stage of Ship
        The Done when line of S2: the runner takes the stage `Final review`.

        Fails when: `run test --run <run folder> --stage "Final review"`, the stage at which Ship
        records the commit of the gate, is refused or logs a line whose stage is not
        `Final review`
        """
        done = self.run_at("Final review")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual(len(self.ran("test")), 1, self.where(done))
        self.assertEqual(self.only_line(done).get("stage"), "Final review")

    def test_each_stage_of_ship_is_taken_and_logged_as_given(self):
        """Scenario: A stage of Ship
        The edge: each of the four stages of Ship, the first and the last included.

        Fails when: the runner refuses one of the four stages of Ship, Final review, Push and
        checks, Archive or Ready and merge, or logs it under another name
        """
        self.assertEachStageIsLogged(SHIP_STAGES)

    def test_the_retired_stage_result_gate_and_hand_off_is_refused_and_runs_nothing(self):
        """Scenario: The retired stage is refused
        The Done when line of S2: the runner refuses `Result gate and hand-off`.

        Fails when: the runner still takes the stage `Result gate and hand-off`, so it runs the
        test command or writes a line of the log for it
        """
        done = self.run_at(RETIRED_STAGE)
        self.assertNotEqual(done.returncode, 0, self.where(done))
        self.assertEqual(self.ran("test"), [], self.where(done))
        self.assertEqual(self.log_lines(), [], self.where(done))


# ---------------------------------------------------------------------------
# The runner runs the three commands of verify, with the base for two (verify-passes-and-findings,
# slice S6)
# ---------------------------------------------------------------------------

# The planted-bug command of the scenario, and a coverage command in the form of research note 03
# of the change: diff-cover takes the base as the value of `--compare-branch`.
PLANTED_BUGS = "gremlins unleash --diff"
COVERAGE = "diff-cover coverage.xml --compare-branch"
# The working branch of the lead tools, which leaves BASE.
WORK = "work"

# A stand-in tool on the PATH: it hands the words it gets to the probe of RunnerCase.
STAND_IN = """\
#!/bin/sh
exec {python} {probe} {record} {code} 0 "$@"
"""


class LeadToolCase(RunnerCase):
    """The scratch repo of RunnerCase at `version: 7`, with a folder of stand-in tools on the PATH.
    `branch` commits the repo on `main`, starts the working branch `work` there and keeps that
    commit, then gives `work` a commit and `main` a commit after the branch left it."""

    VERSION = 7

    def setUp(self):
        super().setUp()
        self.bin().mkdir()

    def bin(self):
        """The folder of the stand-in tools, first on the PATH."""
        return self.tmp / "bin"

    def env(self):
        env = super().env()
        env["PATH"] = str(self.bin()) + os.pathsep + env.get("PATH", os.defpath)
        return env

    def stand_in(self, tool, code=0):
        """Write the tool `tool` on the PATH: the probe records the words that it gets under the
        record `tool`, and it exits `code`."""
        script = self.bin() / tool
        script.write_text(STAND_IN.format(
            python=shlex.quote(sys.executable), probe=shlex.quote(str(self.repo / "probe.py")),
            record=shlex.quote(str(self.records / (tool + ".jsonl"))), code=code),
            encoding="utf-8")
        script.chmod(0o755)

    def branch(self, **commands):
        """Write `i2c.yaml` with these keys of `repo.commands`, commit the repo on `main`, start
        `work` there, commit on `work` and then on `main`, and end on `work`. Return the full hash
        of the commit where `work` left `main`."""
        self.configure(**commands)
        self.git("branch", "-M", BASE)
        fork = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-q", "-b", WORK)
        for branch, rel, title in ((WORK, "work.py", "feat: the work of the branch"),
                                   (BASE, "NEWS.md", "docs: main moves on")):
            self.git("checkout", "-q", branch)
            (self.repo / rel).write_text("A line of %s.\n" % branch, encoding="utf-8")
            self.git("add", "-A")
            self.git("commit", "-q", "-m", title)
        self.git("checkout", "-q", WORK)
        self.assertNotIn(fork, (self.git("rev-parse", BASE).strip(),
                                self.git("rev-parse", "HEAD").strip()),
                         "the fixture: the merge base is neither the tip of main nor HEAD")
        return fork

    def words(self, name):
        """The words of each run of the probe or the stand-in `name`."""
        return [record["words"] for record in self.ran(name)]

    def assertRefusedAndRanNothing(self, before, done, named):
        """No file under the temporary folder was written or changed since `before`, a snapshot
        of `files`: no record of a probe or a stand-in and no line of the log. Then exit 125, one
        line on stderr that starts with `runner:` and names `named`, and nothing on stdout."""
        after = self.files()
        changed = sorted(path for path in set(before) | set(after)
                         if before.get(path, b"<none>") != after.get(path, b"<none>"))
        self.assertEqual(changed, [],
                         "the refused call wrote or changed these files\n%s" % self.where(done))
        self.assertEqual(done.returncode, REFUSAL, self.where(done))
        lines = self.stderr_lines(done)
        self.assertEqual(len(lines), 1, self.where(done))
        self.assertTrue(lines[0].startswith("runner:"), self.where(done))
        self.assertRegex(lines[0], token(named), self.where(done))
        self.assertEqual(done.stdout, "", self.where(done))


# ---------------------------------------------------------------------------
# The runner adds the base to the lead tools
# ---------------------------------------------------------------------------


class TheBaseReachesThePlantedBugCommand(LeadToolCase):

    def test_the_planted_bug_command_gets_the_full_hash_of_the_merge_base_as_its_last_argument(
            self):
        # Scenario: The base reaches the planted-bug command
        # Fails when: `run planted_bugs --base main` runs `gremlins unleash --diff` with no hash, with a short hash, with the tip of `main` or the word `main`, or with the hash in another place than its last argument, in place of the full hash of the commit where the branch left `main`
        self.stand_in("gremlins")
        fork = self.branch(planted_bugs=PLANTED_BUGS)
        done = self.runner("run", "planted_bugs", "--base", BASE)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual(self.words("gremlins"), [["unleash", "--diff", fork]], self.where(done))

    def test_the_coverage_command_gets_the_merge_base_as_its_last_argument(self):
        # Scenario: The base reaches the planted-bug command
        # Fails when: `run coverage --base main` runs the coverage command with no hash, or with another commit than the one where the branch left `main`, or not as its last argument, as if only `planted_bugs` took the base
        self.stand_in("diff-cover")
        fork = self.branch(coverage=COVERAGE)
        done = self.runner("run", "coverage", "--base", BASE)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual(self.words("diff-cover"), [["coverage.xml", "--compare-branch", fork]],
                         self.where(done))

    def test_the_words_after_the_double_dash_come_before_the_base(self):
        # Scenario: The base reaches the planted-bug command
        # Fails when: a word after `--` on a lead tool is dropped, split or run by the shell, or stands after the base, so that the base is not the last argument
        words = ["--output=leads.json", "two words", "$(touch pwned)"]
        fork = self.branch(planted_bugs=self.probe("planted"))
        done = self.runner("run", "planted_bugs", "--base", BASE, "--", *words)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual(self.words("planted"), [words + [fork]], self.where(done))
        self.assertEqual([str(path) for path in self.tmp.rglob("*pwned*")], [])

    def test_a_lead_tool_runs_through_the_shell_with_the_base_after_its_last_part(self):
        # Scenario: The base reaches the planted-bug command
        # Fails when: the runner splits the command of a lead tool into words and runs it with no shell, so the second part of its `&&` does not run, or adds the base to the first part
        fork = self.branch(coverage=self.probe("report") + " && " + self.probe("coverage"),
                           planted_bugs=self.probe("build") + " && " + self.probe("planted"))
        for key, first, last in (("coverage", "report", "coverage"),
                                 ("planted_bugs", "build", "planted")):
            with self.subTest(key=key):
                done = self.runner("run", key, "--base", BASE)
                self.assertEqual(done.returncode, 0, self.where(done))
                self.assertEqual((self.words(first), self.words(last)), ([[]], [[fork]]),
                                 self.where(done))

    def test_the_runner_exits_with_the_code_of_the_planted_bug_command(self):
        # Scenario: The base reaches the planted-bug command
        # Fails when: the runner exits with another code than the 2 of a planted-bug command that exits 2, or runs that command more or less than once
        self.stand_in("gremlins", code=2)
        self.branch(planted_bugs=PLANTED_BUGS)
        done = self.runner("run", "planted_bugs", "--base", BASE)
        self.assertEqual(done.returncode, 2, self.where(done))
        self.assertEqual(len(self.ran("gremlins")), 1, self.where(done))


class ALeadToolWithNoBase(LeadToolCase):

    def setUp(self):
        super().setUp()
        self.stand_in("diff-cover")
        self.stand_in("gremlins")
        self.branch(coverage=COVERAGE, planted_bugs=PLANTED_BUGS)

    def test_coverage_with_no_base_exits_125_and_runs_nothing(self):
        # Scenario: A lead tool with no base
        # Fails when: `run coverage` with no `--base` runs the coverage command, with no base or with a base of its own choice, or logs a line, in place of exit 125 with one `runner:` line on stderr that names `--base`
        before = self.files()
        done = self.runner("run", "coverage", "--run", str(self.run_dir))
        self.assertRefusedAndRanNothing(before, done, "--base")

    def test_planted_bugs_with_no_base_exits_125_and_runs_nothing(self):
        # Scenario: A lead tool with no base
        # Fails when: `run planted_bugs` with no `--base` runs the planted-bug command or logs a line, as if only `coverage` needed the base, in place of exit 125 with one `runner:` line on stderr that names `--base`
        before = self.files()
        done = self.runner("run", "planted_bugs", "--run", str(self.run_dir))
        self.assertRefusedAndRanNothing(before, done, "--base")


# ---------------------------------------------------------------------------
# The runner runs a command of the config file by its key: the examples of the docs
# ---------------------------------------------------------------------------


class TheExamplesOfTheDocs(LeadToolCase):
    """The scratch repo has the branch `main` that `work` left, so a runner that adds a base of
    its own choice to the examples shows it."""

    def test_doc_examples_runs_its_command_once_with_no_word_added(self):
        # Scenario: The examples of the docs
        # Fails when: `run doc_examples` is refused, runs the command of the examples more or less than once, or adds a word to it, such as the hash of the base that the branch left
        self.branch(doc_examples=self.probe("examples"))
        done = self.runner("run", "doc_examples")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual(self.words("examples"), [[]], self.where(done))

    def test_doc_examples_runs_through_the_shell_as_it_is_written(self):
        # Scenario: The examples of the docs
        # Fails when: the runner splits the command of the examples into words and runs it with no shell, so the second part of its `&&` does not run
        self.branch(doc_examples=self.probe("first") + " && " + self.probe("second"))
        done = self.runner("run", "doc_examples")
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual((self.words("first"), self.words("second")), ([[]], [[]]),
                         self.where(done))

    def test_the_runner_exits_with_the_code_of_a_failing_example(self):
        # Scenario: The examples of the docs
        # Fails when: the runner exits with another code than the 1 of a command of the examples that fails, or runs that command more or less than once
        self.branch(doc_examples=self.probe("examples", code=1))
        done = self.runner("run", "doc_examples")
        self.assertEqual(done.returncode, 1, self.where(done))
        self.assertEqual(len(self.ran("examples")), 1, self.where(done))

    def test_words_after_the_double_dash_reach_the_examples_as_one_argument_each(self):
        # Scenario: The examples of the docs
        # Fails when: a word after `--` on `run doc_examples` is dropped, split or run by the shell, or a base is added after it
        words = ["docs/reference/setup.md", "two words", "$(touch pwned)"]
        self.branch(doc_examples=self.probe("examples"))
        done = self.runner("run", "doc_examples", "--", *words)
        self.assertEqual(done.returncode, 0, self.where(done))
        self.assertEqual(self.words("examples"), [words], self.where(done))
        self.assertEqual([str(path) for path in self.tmp.rglob("*pwned*")], [])

    def test_doc_examples_with_a_base_is_refused_and_runs_nothing(self):
        # Scenario: The examples of the docs
        # Fails when: `run doc_examples --base main` adds the hash of the base to the command of the examples, or runs it and drops the option, or logs a line, in place of exit 125 with one `runner:` line that names `--base`
        self.branch(doc_examples=self.probe("examples"))
        before = self.files()
        done = self.runner("run", "doc_examples", "--base", BASE, "--run", str(self.run_dir))
        self.assertRefusedAndRanNothing(before, done, "--base")


if __name__ == "__main__":
    unittest.main()
