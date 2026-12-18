"""Run the test files of maintainer/ in parallel.

Usage: python3 maintainer/run_tests.py [--jobs N] [pattern ...]

Each `maintainer/test_*.py` file runs as `python3 -m unittest <module>` in a process of its
own, at most N at once (N defaults to the number of CPUs). A pattern is a part of a file name;
a file runs when its name holds any pattern, and every file runs when there is none.

A file that holds the line `RUN_ALONE = True` measures time, and the load of other files would
change what it measures: it runs only after every other file has ended, one such file at a time.
It has its line in the report and its place in the last line as any other file.

Output: one line for each file with its result, its time and its name (failed: a test ran and
failed; errored: the file did not run its tests, because its import raised or the loader
crashed); under a file that failed or errored, its output; a last line that counts the files that
passed, failed and errored. Exit 0: every file passed. Exit 1: a file failed or errored. Exit 2: a wrong call
(an option that does not exist, a `--jobs` value that is no whole number above zero, or a
pattern that matches no file).
"""

import argparse
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "maintainer"

# unittest prints this line when it ran: a file that crashes the loader prints a bare traceback
# without it.
RAN = re.compile(r"^Ran \d+ tests? in ", re.MULTILINE)
# A file whose import raises (ImportError, ModuleNotFoundError) does not crash the loader:
# unittest swaps in one failed test of this class and prints `Ran 1 test`.
IMPORT_FAILED = re.compile(r"unittest\.loader\._FailedTest")


# The line that marks a test file to run alone, after every other file has ended.
RUN_ALONE = re.compile(r"^RUN_ALONE = True[ \t]*$", re.MULTILINE)


def runs_alone(path: Path) -> bool:
    return bool(RUN_ALONE.search(path.read_text(encoding="utf-8", errors="replace")))


def whole_number_above_zero(text: str) -> int:
    try:
        number = int(text)
    except ValueError:
        number = 0
    if number < 1:
        raise argparse.ArgumentTypeError("expects a whole number above zero, got %r" % text)
    return number


def parse(argv):
    parser = argparse.ArgumentParser(
        prog="run_tests.py",
        description="Run each maintainer/test_*.py file in a process of its own. A file that "
                    "holds the line `RUN_ALONE = True` runs alone, after every other file has ended.",
    )
    parser.add_argument("--jobs", type=whole_number_above_zero, default=os.cpu_count() or 1,
                        metavar="N", help="files that run at once (default: the number of CPUs)")
    parser.add_argument("pattern", nargs="*",
                        help="a part of a file name; only files whose name holds one run")
    return parser.parse_args(argv)


def run_file(path: Path):
    """Run one file; return (result, seconds, output) with result passed, failed or errored."""
    module = "maintainer." + path.stem
    start = time.monotonic()
    done = subprocess.run(
        [sys.executable, "-m", "unittest", module], cwd=ROOT,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    )
    seconds = time.monotonic() - start
    if done.returncode == 0:
        result = "passed"
    elif RAN.search(done.stdout) and not IMPORT_FAILED.search(done.stdout):
        result = "failed"
    else:
        result = "errored"
    return result, seconds, done.stdout


def main(argv=None) -> int:
    args = parse(sys.argv[1:] if argv is None else argv)
    files = sorted(FOLDER.glob("test_*.py"))
    if args.pattern:
        files = [f for f in files if any(p in f.name for p in args.pattern)]
        if not files:
            print("run_tests.py: no test file holds %s; the options are --jobs N and patterns"
                  % ", ".join(repr(p) for p in args.pattern), file=sys.stderr)
            return 2
    counts = {"passed": 0, "failed": 0, "errored": 0}
    together = [f for f in files if not runs_alone(f)]
    alone = [f for f in files if runs_alone(f)]

    def report(path, outcome):
        result, seconds, output = outcome
        counts[result] += 1
        print("%-7s %6.2fs  %s" % (result, seconds, path.name), flush=True)
        if result != "passed":
            print(output.rstrip("\n"), flush=True)

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = {pool.submit(run_file, f): f for f in together}
        for future in as_completed(futures):
            report(futures[future], future.result())
    for path in alone:
        report(path, run_file(path))
    print("%d passed, %d failed, %d errored" % (counts["passed"], counts["failed"],
                                                counts["errored"]), flush=True)
    return 0 if counts["failed"] == 0 and counts["errored"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
