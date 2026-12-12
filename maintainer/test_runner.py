"""Tests of the command runner, slice S1 of build-stages-and-tests.

Seam: the command line of `skills/slice-build/runner.py`, run as a command on a scratch git
repo with a scratch `i2c.yaml` and a scratch run folder (the seam map of design.md, row The
command runner). Git is real. The commands of the scratch `i2c.yaml` are small real commands
that the test writes: `probe.py`, committed in the scratch repo, appends the words it got and
the folder it ran in to a record file outside the repo, sleeps for a given time, and exits
with a given code. A probe whose record is `-` writes nothing.

Expected values come from the command-runner spec of the change and from the interface sheet
of design.md, The command runner: `run <key> [--run <run folder>] [--stage <stage>] [--slice
<S>] [--part <a-g>] [-- <word>...]`, the keys of a line of `commands.jsonl`, the `-dirty` mark
of the commit, and exit 125 with one line on stderr that starts with `runner:`.

The last class reads step 8 of Before the first slice in skills/slice-build/SKILL.md (the seam
The text of the skills): the build runs the test command and the check command there through
the runner, with `--run` and the stage `Set-up` (task 1.3).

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

from maintainer.test_idea_skill import SLICE_BUILD, read
from maintainer.test_pick_up import section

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
        fh.write(json.dumps({"words": sys.argv[4:], "cwd": os.getcwd()}) + "\\n")
time.sleep(pause)
sys.exit(code)
"""

CONFIG = """\
version: 4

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
    home folder, all in one temporary folder."""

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

    def configure(self, **commands):
        """Write `i2c.yaml` with these keys of `repo.commands`, and commit the whole repo."""
        lines = ["    %s: %s" % (key, json.dumps(command)) for key, command in commands.items()]
        lines.append('    test_files: ["tests/test_*.py"]')
        (self.repo / "i2c.yaml").write_text(CONFIG.format(commands="\n".join(lines)),
                                            encoding="utf-8")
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
# The build runs the test command and the check command before the first slice through the
# runner (task 1.3): step 8 of Before the first slice in skills/slice-build/SKILL.md
# ---------------------------------------------------------------------------

RUNNER_NAMED = r"runner\.py|\b(the|command) runner\b"


def step_8():
    """The text of step 8 of `## Before the first slice` of the slice-build skill, or ''."""
    before = section(read(SLICE_BUILD), "Before the first slice")
    found = re.search(r"(?ms)^8\. (.*?)(?=^\d+\. |^Done when|\Z)", before)
    return found.group(1) if found else ""


class TheBuildRunsItsFirstCommandsThroughTheRunner(unittest.TestCase):

    def step(self):
        text = step_8()
        self.assertTrue(text.strip(), "step 8 of Before the first slice in "
                                      "skills/slice-build/SKILL.md is missing")
        return text

    def test_step_8_runs_the_test_command_and_the_check_command_through_the_runner(self):
        # Scenario: The build runs the whole suite
        # Fails when: step 8 of Before the first slice runs the test command or the check command by hand, not through the runner
        text = self.step()
        self.assertRegex(text, re.compile(RUNNER_NAMED, re.I),
                         "step 8 of Before the first slice does not name the runner")
        self.assertRegex(text, re.compile(r"\btest command\b|\brun test\b", re.I))
        self.assertRegex(text, re.compile(r"\bcheck command\b|\brun check\b", re.I))

    def test_step_8_gives_the_runner_the_run_folder_and_the_stage_set_up(self):
        # Scenario: The build runs the whole suite
        # Fails when: step 8 of Before the first slice runs the runner without `--run`, or without the stage `Set-up`
        text = self.step()
        self.assertIn("--run", text, "step 8 of Before the first slice gives no `--run`")
        self.assertRegex(text, r"--stage\s+`?\"?Set-up|\bstage\b.*\bSet-up\b|\bSet-up\b.*\bstage\b",
                         "step 8 of Before the first slice names no stage `Set-up`")


if __name__ == "__main__":
    unittest.main()
