"""Tests for slice S5 of idea-seams-and-program-design: the library check as side work, and the
libraries of a plan.

The seam is the script skills/library-check/library_check.py, run as a command. The tests of the
text of the skill files are gone (plugin-release: The suite holds no word test).

One test runs the example line of the script in skills/library-check/SKILL.md that names
`--answers`, on the saved answers of the fixture of that library, with the network refused.
"""

import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
LIBRARY_CHECK = SKILLS / "library-check" / "SKILL.md"
SCRIPT = SKILLS / "library-check" / "library_check.py"
FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "library-check"


# Runs the script as __main__ with every outside connection refused. The first argument after
# `-c` is the log file, the rest is the command line of the script.
NO_NETWORK = r"""
import os, runpy, socket, sys
log = sys.argv[1]
def refuse(*args, **kwargs):
    with open(log, "a", encoding="utf-8") as fh:
        fh.write("network call: %r\n" % (args[1:] if args else (),))
    raise OSError("the network is off in this test")
socket.socket.connect = refuse
socket.socket.connect_ex = refuse
socket.create_connection = refuse
socket.getaddrinfo = refuse
sys.argv = sys.argv[2:]
sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
runpy.run_path(sys.argv[0], run_name="__main__")
"""


def read_or_empty(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


# ---------------------------------------------------------------------------
# Done when: the example line of the script runs on saved answers with exit 0
# ---------------------------------------------------------------------------


class TheExampleLineRunsOnSavedAnswers(unittest.TestCase):
    """Done when: the example line of the script in skills/library-check/SKILL.md runs on saved
    answers with exit 0. Guard: the line stands since slice S4 and stays runnable."""

    def example_line(self):
        text = read_or_empty(LIBRARY_CHECK)
        blocks = re.findall(r"(?ms)^```[a-z]*\n(.*?)^```", text)
        lines = [ln for b in blocks for ln in b.splitlines()
                 if "library_check.py" in ln and "--answers" in ln]
        self.assertEqual(len(lines), 1, "skills/library-check/SKILL.md holds no single example "
                                        "line of the script with --answers")
        return shlex.split(lines[0])

    def test_guard_the_example_line_with_saved_answers_exits_0(self):
        args = self.example_line()
        self.assertEqual(args[:2], ["python3", "library_check.py"])
        opts = dict(zip(args[2::2], args[3::2]))
        case = "%s-%s-%s" % (opts["--system"], opts["--name"], opts["--version"])
        self.assertTrue((FIXTURES / case).is_dir(), "no fixture folder %s" % case)
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        answers = tmp / "answers-in"
        shutil.copytree(FIXTURES / case, answers)
        out = tmp / "out"
        netlog = tmp / "net.log"
        rest = [{"<result folder>": str(out), "<saved answers>": str(answers)}.get(a, a)
                for a in args[2:]]
        cmd = [sys.executable, "-I", "-c", NO_NETWORK, str(netlog), str(SCRIPT)] + rest
        proc = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True,
                              timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertTrue((out / "sheet.md").is_file(), "the example line wrote no sheet.md")
        self.assertFalse(netlog.exists() and netlog.read_text(encoding="utf-8"),
                         "the example line called the network")


if __name__ == "__main__":
    unittest.main()
