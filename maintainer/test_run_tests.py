"""Tests for the test runner, maintainer/run_tests.py (change testing-optimization, slice S2).

Seam: the test runner (design.md, interface sheet, The test runner):
`python3 maintainer/run_tests.py [--jobs N] [pattern ...]`. A pattern is a part of a file name
under `maintainer/`; each `maintainer/test_*.py` file runs as `python3 -m unittest <module>` in
its own process, at most N at once; one line for each file with its result, its time and its
name; the output of a failed or errored file under its line; a last line that counts the files
that passed, failed and errored; exit 0, 1 or 2.

The tests run the runner as a command on a fixture: a temporary folder that holds
`maintainer/__init__.py`, a copy of the real `maintainer/run_tests.py` and small
`maintainer/test_*.py` files, run with that folder as the working directory. Each fixture test
file appends its process id to a record file outside `maintainer/`, so a test sees which files
ran, how often, and in which process. Expected values come from the test-runner spec of the
change. The classes TheTestCommand and TheCIStep read `i2c.yaml` and `.github/workflows/ci.yml` of
this repo.

Slice S13 of change context-reconcile (A test file that measures time runs alone): the classes from
AFileThatMeasuresTimeRunsAlone on run the runner on fixture files that write the wall-clock time
their test starts and ends to a record file outside `maintainer/`, so a test sees which file started
after which ended. A file is marked to run alone by the line `RUN_ALONE = True`; this file builds
that line in code, so that it never holds the line itself. Expected values come from the delta spec
test-runner of change context-reconcile.
"""

import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path

import yaml

from maintainer.test_ci_workflow import CIWorkflow

REPO_ROOT = Path(__file__).resolve().parent.parent
RUNNER = REPO_ROOT / "maintainer" / "run_tests.py"
COMMAND = "python3 maintainer/run_tests.py"

# The time on a line of a file: a number with a unit of seconds, such as `0.12s` or `3 ms`.
TIME = re.compile(r"(?<![\w.])\d+(\.\d+)?\s?(s|ms|sec|secs|seconds?)\b", re.IGNORECASE)

# A count of the summary line, as `1 passed` or as `passed: 1`.
COUNT_AFTER = re.compile(r"(\d+)\s+(passed|pass|failed|fail|failures?|errored|errors?)\b", re.I)
COUNT_BEFORE = re.compile(r"\b(passed|failed|errored|errors?|failures?)\s*[:=]?\s*(\d+)\b", re.I)

FAIL_MARK = "FIXTURE-FAIL-MARK-7f3a"
ERROR_MARK = "FIXTURE-ERROR-MARK-91c2"


def passing(record: Path, sleep: float = 0) -> str:
    return textwrap.dedent(f"""\
        import os, time, unittest

        class T(unittest.TestCase):
            def test_runs(self):
                with open({str(record)!r}, "a") as out:
                    out.write("%d\\n" % os.getpid())
                time.sleep({sleep!r})
        """)


def failing(record: Path) -> str:
    return textwrap.dedent(f"""\
        import os, unittest

        class T(unittest.TestCase):
            def test_runs(self):
                with open({str(record)!r}, "a") as out:
                    out.write("%d\\n" % os.getpid())
                self.fail({FAIL_MARK!r})
        """)


def erroring(record: Path) -> str:
    """A file that errors on import, after it writes its record."""
    return textwrap.dedent(f"""\
        import os
        with open({str(record)!r}, "a") as out:
            out.write("%d\\n" % os.getpid())
        raise RuntimeError({ERROR_MARK!r})
        """)


def missing_module(record: Path) -> str:
    """A file whose import fails with ModuleNotFoundError, after it writes its record."""
    return textwrap.dedent(f"""\
        import os
        with open({str(record)!r}, "a") as out:
            out.write("%d\\n" % os.getpid())
        import nonexistent_module_xyz
        """)


def kind(word: str) -> str:
    word = word.lower()
    if word.startswith("pass"):
        return "passed"
    if word.startswith("fail"):
        return "failed"
    return "errored"


def counts(line: str) -> dict:
    found = {}
    for number, word in COUNT_AFTER.findall(line):
        found[kind(word)] = int(number)
    for word, number in COUNT_BEFORE.findall(line):
        found.setdefault(kind(word), int(number))
    return found


class Fixture:
    """A temporary folder with a copy of the runner and small test files under maintainer/."""

    def __init__(self, test: unittest.TestCase):
        self.test = test
        self.root = Path(tempfile.mkdtemp(prefix="run-tests-"))
        test.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.maintainer = self.root / "maintainer"
        self.maintainer.mkdir()
        (self.maintainer / "__init__.py").write_text("")
        self.records = self.root / "records"
        self.records.mkdir()
        if RUNNER.is_file():
            shutil.copy(RUNNER, self.maintainer / "run_tests.py")

    def record(self, name: str) -> Path:
        return self.records / (name + ".pids")

    def add(self, name: str, make=passing, **options) -> None:
        (self.maintainer / (name + ".py")).write_text(make(self.record(name), **options))

    def pids(self, name: str) -> list[str]:
        path = self.record(name)
        return path.read_text().split() if path.exists() else []

    def run(self, *words: str, timeout: float = 120):
        result = subprocess.run(
            [sys.executable, "maintainer/run_tests.py", *words], cwd=self.root,
            capture_output=True, text=True, timeout=timeout,
        )
        output = (result.stdout + result.stderr).replace(str(self.root), "<root>")
        return result.returncode, result.stdout.replace(str(self.root), "<root>"), output

    def file_lines(self, stdout: str, name: str) -> list[int]:
        """The indexes of the lines of a file: a line that holds its name and a time."""
        return [index for index, line in enumerate(stdout.splitlines())
                if re.search(r"(?<![\w.])%s(\.py)?(?![\w])" % re.escape(name), line)
                and TIME.search(line)]


class EveryFileRuns(unittest.TestCase):
    """Scenario Every file runs."""

    def test_each_of_three_files_runs_once_in_a_process_of_its_own(self):
        """Fails when: the runner skips a file, runs a file twice, or runs the files in one
        process instead of one process each."""
        fixture = Fixture(self)
        names = ["test_one", "test_two", "test_three"]
        for name in names:
            fixture.add(name)
        code, _, output = fixture.run()
        pids = {name: fixture.pids(name) for name in names}
        for name in names:
            self.assertEqual(len(pids[name]), 1,
                             "%s ran %d times, not once:\n%s" % (name, len(pids[name]), output))
        self.assertEqual(len({pids[name][0] for name in names}), 3,
                         "the three files did not run in three processes: %r" % pids)
        self.assertEqual(code, 0, output)


class APatternPicksFiles(unittest.TestCase):
    """Scenario A pattern picks files."""

    def test_the_pattern_test_a_runs_test_a_and_test_ab_and_not_test_b(self):
        """Fails when: a pattern does not pick the files whose name holds it, or picks a file
        whose name does not hold it."""
        fixture = Fixture(self)
        for name in ("test_a", "test_b", "test_ab"):
            fixture.add(name)
        code, _, output = fixture.run("test_a")
        self.assertEqual(len(fixture.pids("test_a")), 1, "test_a.py did not run once:\n" + output)
        self.assertEqual(len(fixture.pids("test_ab")), 1, "test_ab.py did not run once:\n" + output)
        self.assertEqual(fixture.pids("test_b"), [], "test_b.py ran:\n" + output)
        self.assertEqual(code, 0, output)


class NoMoreThanNAtOnce(unittest.TestCase):
    """Scenario No more than N at once."""

    def test_four_files_of_one_second_with_jobs_2_take_at_least_two_seconds(self):
        """Fails when: the runner starts more than N files at once, or does not run them all."""
        fixture = Fixture(self)
        names = ["test_s1", "test_s2", "test_s3", "test_s4"]
        for name in names:
            fixture.add(name, sleep=1.0)
        start = time.monotonic()
        code, _, output = fixture.run("--jobs", "2")
        elapsed = time.monotonic() - start
        for name in names:
            self.assertEqual(len(fixture.pids(name)), 1, "%s did not run once:\n%s" % (name, output))
        self.assertGreaterEqual(elapsed, 2.0, "the run took %.2fs, under two seconds" % elapsed)
        self.assertEqual(code, 0, output)


class AMixedRun(unittest.TestCase):
    """Scenario A mixed run, and the exit 1 of a file that errors."""

    def setUp(self):
        self.fixture = Fixture(self)
        self.fixture.add("test_good")
        self.fixture.add("test_bad", make=failing)
        self.fixture.add("test_broken", make=erroring)
        self.code, self.stdout, self.output = self.fixture.run()

    def test_prints_one_line_for_each_of_the_three_files(self):
        """Fails when: a file has no line with its result, its time and its name, or has more
        than one."""
        for name, result in (("test_good", r"pass|ok"), ("test_bad", r"fail"),
                             ("test_broken", r"error")):
            lines = self.fixture.file_lines(self.stdout, name)
            self.assertEqual(len(lines), 1, "%s has %d lines with its name and a time, not one:\n%s"
                             % (name, len(lines), self.output))
            line = self.stdout.splitlines()[lines[0]]
            self.assertRegex(line.lower(), result, "the line of %s gives no result" % name)

    def test_prints_the_output_of_the_two_files_that_did_not_pass_under_their_lines(self):
        """Fails when: the output of a failed or errored file is not printed, or is printed
        before the line of its file."""
        lines = self.stdout.splitlines()
        for name, mark in (("test_bad", FAIL_MARK), ("test_broken", ERROR_MARK)):
            own = self.fixture.file_lines(self.stdout, name)
            self.assertTrue(own, "%s has no line:\n%s" % (name, self.output))
            marks = [index for index, line in enumerate(lines) if mark in line]
            self.assertTrue(marks, "the output of %s is not printed:\n%s" % (name, self.output))
            self.assertGreater(marks[0], own[0],
                               "the output of %s comes before its line:\n%s" % (name, self.output))

    def test_the_summary_counts_one_pass_one_failure_and_one_error(self):
        """Fails when: the last line does not count the files that passed, failed and errored."""
        lines = [line for line in self.stdout.splitlines() if line.strip()]
        self.assertTrue(lines, "the runner printed nothing:\n" + self.output)
        self.assertEqual(counts(lines[-1]), {"passed": 1, "failed": 1, "errored": 1},
                         "the last line is not a summary of 1, 1 and 1: %r\n%s"
                         % (lines[-1], self.output))

    def test_exits_1(self):
        """Fails when: a run with a failed and an errored file does not exit 1."""
        self.assertEqual(len(self.fixture.pids("test_broken")), 1, self.output)
        self.assertEqual(self.code, 1, self.output)


class AMixedRunWithAFailedImport(unittest.TestCase):
    """Scenario A mixed run, where the file that errors on import imports a module that does
    not exist (verify item 7): unittest's loader turns that import into one failed test, and the
    runner still counts the file as errored."""

    def setUp(self):
        self.fixture = Fixture(self)
        self.fixture.add("test_good")
        self.fixture.add("test_bad", make=failing)
        self.fixture.add("test_noimport", make=missing_module)
        self.code, self.stdout, self.output = self.fixture.run()

    def test_the_line_of_the_file_says_it_errored(self):
        """Fails when: a file whose import raises ModuleNotFoundError has a line that does not
        say error, or says fail."""
        self.assertEqual(len(self.fixture.pids("test_noimport")), 1, self.output)
        lines = self.fixture.file_lines(self.stdout, "test_noimport")
        self.assertEqual(len(lines), 1, "test_noimport has %d lines with its name and a time, "
                         "not one:\n%s" % (len(lines), self.output))
        line = self.stdout.splitlines()[lines[0]].lower()
        self.assertRegex(line, r"error", "the line of test_noimport does not say error:\n"
                         + self.output)
        self.assertNotRegex(line, r"fail", "the line of test_noimport says fail:\n" + self.output)

    def test_the_summary_counts_one_pass_one_failure_and_one_error(self):
        """Fails when: the summary counts a file whose import fails as a failure, not as an
        error."""
        lines = [line for line in self.stdout.splitlines() if line.strip()]
        self.assertTrue(lines, "the runner printed nothing:\n" + self.output)
        self.assertEqual(counts(lines[-1]), {"passed": 1, "failed": 1, "errored": 1},
                         "the last line is not a summary of 1, 1 and 1: %r\n%s"
                         % (lines[-1], self.output))


class AllPass(unittest.TestCase):
    """Scenario All pass."""

    def test_exits_0(self):
        """Fails when: a run where every file passes does not exit 0."""
        fixture = Fixture(self)
        fixture.add("test_first")
        fixture.add("test_second")
        code, _, output = fixture.run()
        self.assertEqual(code, 0, output)
        self.assertEqual(len(fixture.pids("test_first")), 1, output)
        self.assertEqual(len(fixture.pids("test_second")), 1, output)


class OneFails(unittest.TestCase):
    """Scenario One fails."""

    def test_exits_1(self):
        """Fails when: a run where one file fails does not run the files or does not exit 1."""
        fixture = Fixture(self)
        fixture.add("test_fine")
        fixture.add("test_wrong", make=failing)
        code, _, output = fixture.run()
        self.assertEqual(len(fixture.pids("test_fine")), 1, "test_fine.py did not run:\n" + output)
        self.assertEqual(len(fixture.pids("test_wrong")), 1, "test_wrong.py did not run:\n" + output)
        self.assertEqual(code, 1, output)


class AWrongCall(unittest.TestCase):
    """Scenario A wrong call, and the other wrong calls of the requirement: an option that does
    not exist and a `--jobs` value that is no whole number above zero."""

    def check_wrong_call(self, *words: str):
        fixture = Fixture(self)
        fixture.add("test_only")
        code, _, output = fixture.run(*words)
        self.assertEqual(code, 2, "%r did not exit 2:\n%s" % (words, output))
        self.assertIn("--jobs", output, "%r does not print what it expects:\n%s" % (words, output))
        self.assertEqual(fixture.pids("test_only"), [], "%r ran a file:\n%s" % (words, output))

    def test_jobs_0_exits_2_and_prints_what_it_expects(self):
        """Fails when: `--jobs 0` runs, or exits 2 without the usage."""
        self.check_wrong_call("--jobs", "0")

    def test_jobs_that_is_no_whole_number_exits_2(self):
        """Fails when: a `--jobs` value that is no whole number above zero is taken."""
        for value in ("-1", "two", "1.5"):
            with self.subTest(value=value):
                self.check_wrong_call("--jobs", value)

    def test_an_option_that_does_not_exist_exits_2(self):
        """Fails when: an option that does not exist is taken."""
        self.check_wrong_call("--no-such-option")


class APatternThatMatchesNothing(unittest.TestCase):
    """Scenario A pattern that matches nothing."""

    def test_exits_2(self):
        """Fails when: a pattern that matches no file passes as an empty run."""
        fixture = Fixture(self)
        fixture.add("test_only")
        code, _, output = fixture.run("no_file_holds_this")
        self.assertEqual(code, 2, output)
        self.assertEqual(fixture.pids("test_only"), [], output)


class TheTestCommand(unittest.TestCase):
    """Scenario The test command."""

    def test_repo_commands_test_is_the_runner(self):
        """Fails when: `repo.commands.test` of i2c.yaml is not the runner."""
        data = yaml.safe_load((REPO_ROOT / "i2c.yaml").read_text())
        self.assertEqual(data["repo"]["commands"]["test"], COMMAND)


class TheCIStep(unittest.TestCase):
    """Scenario The CI step."""

    def test_the_test_step_runs_the_runner(self):
        """Fails when: no step of ci.yml runs the runner, or a step still runs the whole suite
        with `python3 -m unittest`."""
        ci = CIWorkflow(self)
        lines = [line.strip() for step in ci.steps for line in ci.run(step).splitlines()]
        self.assertTrue(COMMAND in lines, "no step of ci.yml runs `%s`" % COMMAND)
        self.assertFalse("python3 -m unittest" in lines,
                         "a step of ci.yml still runs `python3 -m unittest`")


# The line that marks a test file to run alone, built in code so that this file does not hold it.
ALONE = "RUN_ALONE" + " = True"


def timed(record: Path, sleep: float = 0, mark: str = "", wait_for: Path = None,
          fail: bool = False) -> str:
    """A test file that writes `start <time>` when its test starts and `end <time>` when it ends.

    `mark` is a line at the top level of the file (such as the run-alone line). `wait_for` is the
    record of another file: the test waits, at most 10 seconds, until that record holds a start.
    """
    return textwrap.dedent(f"""\
        import os, time, unittest

        {mark}

        class T(unittest.TestCase):
            def test_runs(self):
                with open({str(record)!r}, "a") as out:
                    out.write("start %r\\n" % time.time())
                other = {str(wait_for) if wait_for else ""!r}
                deadline = time.time() + 10
                while other and time.time() < deadline:
                    if os.path.exists(other) and "start" in open(other).read():
                        break
                    time.sleep(0.02)
                time.sleep({sleep!r})
                with open({str(record)!r}, "a") as out:
                    out.write("end %r\\n" % time.time())
                if {fail!r}:
                    self.fail({FAIL_MARK!r})
        """)


def add_timed(fixture: Fixture, name: str, **options) -> None:
    wait_for = options.pop("wait_for", None)
    if wait_for:
        options["wait_for"] = times_path(fixture, wait_for)
    (fixture.maintainer / (name + ".py")).write_text(timed(times_path(fixture, name), **options))


def times_path(fixture: Fixture, name: str) -> Path:
    return fixture.records / (name + ".times")


def times(fixture: Fixture, name: str) -> dict:
    """The start and end time of the test of a file; the test fails when the file did not run once."""
    path = times_path(fixture, name)
    lines = path.read_text().split("\n") if path.exists() else []
    found = {}
    for line in lines:
        if line.strip():
            word, value = line.split()
            fixture.test.assertNotIn(word, found, "%s wrote %s twice: it ran more than once" % (name, word))
            found[word] = float(value)
    fixture.test.assertEqual(set(found), {"start", "end"}, "%s did not run once: %r" % (name, lines))
    return found


def last_line(test: unittest.TestCase, stdout: str, output: str) -> str:
    lines = [line for line in stdout.splitlines() if line.strip()]
    test.assertTrue(lines, "the runner printed nothing:\n" + output)
    return lines[-1]


class AFileThatMeasuresTimeRunsAlone(unittest.TestCase):
    """Scenario A file that measures time runs alone: three files, `test_c.py` marked to run alone,
    run with `--jobs 3`. The two other files take half a second each, so a runner that starts
    `test_c.py` with them starts it before they end."""

    def setUp(self):
        self.fixture = Fixture(self)
        add_timed(self.fixture, "test_a", sleep=0.5)
        add_timed(self.fixture, "test_b", sleep=0.5)
        add_timed(self.fixture, "test_c", mark=ALONE)
        self.code, self.stdout, self.output = self.fixture.run("--jobs", "3")

    def test_c_starts_after_a_and_b_have_ended(self):
        """Scenario: A file that measures time runs alone
        Fails when: the runner starts the file that holds `RUN_ALONE = True` while another file of
        the run is still running."""
        c = times(self.fixture, "test_c")
        for name in ("test_a", "test_b"):
            other = times(self.fixture, name)
            self.assertGreater(c["start"], other["end"],
                               "test_c.py started %.3fs before %s.py ended:\n%s"
                               % (other["end"] - c["start"], name, self.output))
        self.assertEqual(self.code, 0, self.output)

    def test_the_last_line_counts_three_files(self):
        """Scenario: A file that measures time runs alone
        Fails when: the file that runs alone is left out of the count of the last line, or is
        counted twice."""
        line = last_line(self, self.stdout, self.output)
        self.assertEqual(counts(line), {"passed": 3, "failed": 0, "errored": 0},
                         "the last line does not count three files that passed: %r\n%s"
                         % (line, self.output))

    def test_the_file_that_runs_alone_has_its_line_in_the_report(self):
        """Scenario: A file that measures time runs alone
        Fails when: the file that runs alone has no line with its result, its time and its name in
        the report, or has more than one."""
        for name in ("test_a", "test_b", "test_c"):
            lines = self.fixture.file_lines(self.stdout, name)
            self.assertEqual(len(lines), 1, "%s has %d lines with its name and a time, not one:\n%s"
                             % (name, len(lines), self.output))


class FilesThatRunAloneRunOneAtATime(unittest.TestCase):
    """Requirement A file that measures time runs alone: "one such file at a time". Two marked files
    and two others, run with `--jobs 4`; the marked files sort first, so a runner that only puts
    them at the end of the queue does not pass."""

    def test_two_marked_files_do_not_overlap_and_start_after_the_others_end(self):
        """Scenario: A file that measures time runs alone
        Fails when: two files that hold `RUN_ALONE = True` run at the same time, or a marked file
        starts while an unmarked file still runs."""
        fixture = Fixture(self)
        add_timed(fixture, "test_0_alone", mark=ALONE, sleep=0.3)
        add_timed(fixture, "test_1_alone", mark=ALONE, sleep=0.3)
        add_timed(fixture, "test_x", sleep=0.5)
        add_timed(fixture, "test_y", sleep=0.5)
        code, stdout, output = fixture.run("--jobs", "4")
        first, second = times(fixture, "test_0_alone"), times(fixture, "test_1_alone")
        self.assertTrue(first["end"] < second["start"] or second["end"] < first["start"],
                        "the two files that run alone overlapped: %r and %r\n%s"
                        % (first, second, output))
        for name in ("test_x", "test_y"):
            other = times(fixture, name)
            for alone, span in (("test_0_alone", first), ("test_1_alone", second)):
                self.assertGreater(span["start"], other["end"],
                                   "%s.py started before %s.py ended:\n%s" % (alone, name, output))
        self.assertEqual(counts(last_line(self, stdout, output)),
                         {"passed": 4, "failed": 0, "errored": 0}, output)
        self.assertEqual(code, 0, output)


class AnUnmarkedFileStillRunsWithTheOthers(unittest.TestCase):
    """Requirement A file that measures time runs alone, its other side: a file that does not hold
    the line `RUN_ALONE = True` (here it holds `RUN_ALONE = False`) is any other file and runs at
    once with the rest. Guard, delivered early: the runner runs every file in its pool today."""

    def test_a_file_with_run_alone_false_runs_at_the_same_time_as_the_others(self):
        """Scenario: A file that measures time runs alone (guard, delivered early)
        Fails when: the runner holds back a file that does not hold `RUN_ALONE = True`, such as
        one that holds `RUN_ALONE = False`, or runs every file one at a time."""
        fixture = Fixture(self)
        add_timed(fixture, "test_a", wait_for="test_c")
        add_timed(fixture, "test_b", wait_for="test_c")
        add_timed(fixture, "test_c", mark="RUN_ALONE = False")
        code, _, output = fixture.run("--jobs", "3")
        c = times(fixture, "test_c")
        for name in ("test_a", "test_b"):
            other = times(fixture, name)
            self.assertLess(c["start"], other["end"],
                            "test_c.py, not marked to run alone, started only after %s.py ended:\n%s"
                            % (name, output))
        self.assertEqual(code, 0, output)


class AFileThatRunsAloneCountsAsAnyOther(unittest.TestCase):
    """Requirement A file that measures time runs alone: "Such a file SHALL count in the report
    and in the last line as any other file", for a marked file that fails. Guard, delivered early:
    the runner reports and counts every file today."""

    def test_a_marked_file_that_fails_prints_its_output_counts_as_failed_and_exits_1(self):
        """Scenario: A file that measures time runs alone (guard, delivered early)
        Fails when: a failed file that runs alone has no line, its output is not printed under its
        line, the last line does not count it as failed, or the run does not exit 1."""
        fixture = Fixture(self)
        add_timed(fixture, "test_a")
        add_timed(fixture, "test_c", mark=ALONE, fail=True)
        code, stdout, output = fixture.run("--jobs", "2")
        own = fixture.file_lines(stdout, "test_c")
        self.assertEqual(len(own), 1, "test_c has %d lines, not one:\n%s" % (len(own), output))
        lines = stdout.splitlines()
        self.assertRegex(lines[own[0]].lower(), r"fail", output)
        marks = [index for index, line in enumerate(lines) if FAIL_MARK in line]
        self.assertTrue(marks and marks[0] > own[0],
                        "the output of test_c is not printed under its line:\n" + output)
        self.assertEqual(counts(last_line(self, stdout, output)),
                         {"passed": 1, "failed": 1, "errored": 0}, output)
        self.assertEqual(code, 1, output)


class TheHelpNamesTheMark(unittest.TestCase):
    """Task 13.1: the help of the runner names the line that marks a file to run alone."""

    def test_help_names_run_alone(self):
        """Scenario: A file that measures time runs alone
        Fails when: `--help` does not say that a file holding `RUN_ALONE = True` runs alone."""
        fixture = Fixture(self)
        code, stdout, output = fixture.run("--help")
        self.assertEqual(code, 0, output)
        self.assertIn("RUN_ALONE", stdout, "the help does not name RUN_ALONE:\n" + output)


class TheCaptureTestsRunAlone(unittest.TestCase):
    """Done when of slice S13: the whole suite passes with maintainer/test_context_capture.py in
    it, whose budget tests measure the time of the hook; that file is marked to run alone."""

    def test_test_context_capture_holds_the_run_alone_line(self):
        """Scenario: Done when (slice S13)
        Fails when: maintainer/test_context_capture.py does not hold the line `RUN_ALONE = True`,
        so the runner runs it under the load of the other files."""
        source = (REPO_ROOT / "maintainer" / "test_context_capture.py").read_text()
        self.assertTrue(ALONE in source.splitlines(),
                      "maintainer/test_context_capture.py does not hold the line %r" % ALONE)


if __name__ == "__main__":
    unittest.main()
