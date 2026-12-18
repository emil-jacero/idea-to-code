"""Test of a departure of a writer, run as the session runs it: a decision of the build that
replaces a decision of the agent, written with `context-record add decision --replaces`, stands
under `## Changed in the build` of the decisions print, `context-print decisions`.

Slice S6 of build-stages-and-tests wrote this test on the old ledger tool; slice S15 of
context-reconcile ports it to the context commands (context-skills, "A departure of a writer").
The seam is the context commands of the interface sheet of context-reconcile: the command lines of
`context-record` and `context-print`, run on a scratch run folder with a scratch home.

The tests of the text of the briefs and of the skills of the slice are gone: the suite holds no
test that searches the prose of a Markdown file (plugin-release: The suite holds no word test).

Assumption: the section shows the decision before by its pick, as the old tool showed it, because
the decisions print keeps the form of today (the migration note of the removed requirement "A
decision changed in the build stands in its own section" of ledger-tool).
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RECORD = REPO_ROOT / "skills" / "context" / "context-record.py"
PRINT = REPO_ROOT / "skills" / "context" / "context-print.py"


class ADepartureOfAWriterStandsUnderChangedInTheBuild(unittest.TestCase):
    """Scenario: A departure of a writer. A writer of the build departs from a decision of the
    agent: the build writes a `decision` that names the old decision in `replaces`, and
    `context-print decisions` shows it under `## Changed in the build`."""

    QUESTION = "Which file holds the function that runs a command of the config file?"
    OLD = "runner.py, beside the other commands"
    NEW = "A module of its own that runner.py imports"
    OTHER_QUESTION = "Which key holds the test list?"
    WHY = "The tests import the module alone."

    def env(self):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("GIT_") and k not in ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW")}
        env["HOME"] = str(self.home)
        return env

    def tool(self, script, *args):
        done = subprocess.run([sys.executable, str(script), *args, "--run", str(self.run)],
                              capture_output=True, text=True, cwd=str(self.home), env=self.env())
        self.assertEqual(done.returncode, 0, "%s %s: %s%s"
                         % (script.name, args[0], done.stdout, done.stderr))
        return done.stdout

    def decision(self, *args):
        return self.tool(RECORD, "add", "decision", *args).strip()

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.home = Path(scratch.name)
        self.run = self.home / "runs" / "config-runner"
        self.run.mkdir(parents=True)
        self.tool(RECORD, "add", "want", "--text", "A runner for the commands of the config file", "--idea")
        self.first = self.decision(
            "--phase", "idea", "--scope", "program-design", "--ask", self.QUESTION,
            "--choice", self.OLD, "--choice", self.NEW, "--con", "Two files to read",
            "--pick", self.OLD, "--reason", "One file keeps the runner together.")
        self.decision(
            "--phase", "idea", "--scope", "program-design", "--ask", self.OTHER_QUESTION,
            "--choice", "repo.commands.test_scope", "--choice", "repo.test_list",
            "--con", "A key outside the commands", "--pick", "repo.commands.test_scope",
            "--reason", "It stands with the other commands.",
            "--doubt", "A repo may keep its test list elsewhere.")

    def depart(self):
        """The departure of the writer, as the build writes it."""
        new = self.decision(
            "--phase", "build", "--scope", "program-design", "--ask", self.QUESTION,
            "--choice", self.OLD, "--choice", self.NEW, "--pick", self.NEW,
            "--reason", self.WHY, "--replaces", self.first)
        records = [json.loads(line) for line in
                   (self.run / "log.jsonl").read_text(encoding="utf-8").splitlines()]
        written = [r for r in records if r["id"] == new]
        self.assertEqual(len(written), 1)
        self.assertEqual(written[0]["body"]["replaces"], self.first)
        self.assertIn(self.first, written[0]["about"])

    def changed_in_the_build(self):
        text = self.tool(PRINT, "decisions")
        lines = text.splitlines()
        starts = [i for i, line in enumerate(lines) if line.strip() == "## Changed in the build"]
        self.assertEqual(len(starts), 1, "the print holds `## Changed in the build` %d times:\n%s"
                         % (len(starts), text))
        rest = lines[starts[0] + 1:]
        end = next((i for i, line in enumerate(rest) if line.startswith("## ")), len(rest))
        return "\n".join(rest[:end])

    def test_guard_the_departure_stands_under_changed_in_the_build(self):
        """Guard, delivered early (change 1 built `replaces` and the section of the print).
        Scenario: A departure of a writer
        Fails when: a decision of the phase build by the agent that replaces a decision of the
        idea is printed into no section `## Changed in the build`, or that section does not hold
        the question, the decision now and the agent as the one who decided.
        """
        self.depart()
        changed = self.changed_in_the_build()
        for part in (self.QUESTION, self.NEW, "agent"):
            with self.subTest(part=part):
                self.assertIn(part, changed)

    def test_the_section_shows_the_decision_before(self):
        """Scenario: A departure of a writer (the decision before, as the old tool showed it)
        Fails when: the section `## Changed in the build` does not hold the pick of the replaced
        decision of the agent, `runner.py, beside the other commands`.
        """
        self.depart()
        self.assertIn(self.OLD, self.changed_in_the_build())

    def test_guard_no_departure_no_section(self):
        """Guard, delivered early (change 1 built the section of the print).
        Scenario: A departure of a writer (the other side: a print with no departure)
        Fails when: a log with no decision of the build that replaces one holds a section
        `## Changed in the build`.
        """
        text = self.tool(PRINT, "decisions")
        self.assertNotIn("## Changed in the build", text)


if __name__ == "__main__":
    unittest.main()
