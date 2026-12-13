"""Test of slice S6 of build-stages-and-tests that runs code: the ledger tool, run on a scratch
ledger as the session runs it for a departure from a choice of the agent, prints the change
under `## Changed in the build` of `decisions.md`.

The tests of the text of the briefs and of the skills of the slice are gone: the suite holds no
test that searches the prose of a Markdown file (plugin-release: The suite holds no word test).
"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LEDGER_TOOL = REPO_ROOT / "skills" / "ledger" / "ledger.py"


class AWriterKeepsTheRunnerInAnotherFileInTheLedger(unittest.TestCase):
    """Scenario: A writer keeps the runner in another file. The ledger tool, run as the session
    runs it for a departure (`replace --phase build --by agent`, then `decisions`), names the
    change under `## Changed in the build` of `decisions.md`."""

    QUESTION = "Which file holds the function that runs a command of the config file?"
    OLD = "runner.py, beside the other commands"
    NEW = "A module of its own that runner.py imports"
    OTHER_QUESTION = "Which key holds the test list?"

    def tool(self, *args):
        done = subprocess.run([sys.executable, str(LEDGER_TOOL), *args, "--run", str(self.run)],
                              capture_output=True, text=True, cwd=str(self.run))
        self.assertEqual(done.returncode, 0, "ledger.py %s: %s%s"
                         % (args[0], done.stdout, done.stderr))
        return done.stdout

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.run = Path(scratch.name)
        self.tool("init", "--idea", "A runner for the commands of the config file")
        self.tool("choice", "--phase", "idea", "--scope", "program-design",
                  "--question", self.QUESTION, "--option", "a=" + self.OLD,
                  "--option", "b=" + self.NEW, "--reason", "One file keeps the runner together.",
                  "--con", "b=Two files to read", "--pick", "a", "--opened-by", "idea",
                  "--predicted-outcome", "none")
        self.tool("choice", "--phase", "idea", "--scope", "program-design",
                  "--question", self.OTHER_QUESTION, "--option", "a=repo.commands.test_scope",
                  "--option", "b=repo.test_list", "--reason", "It stands with the other commands.",
                  "--con", "b=A key outside the commands", "--pick", "a", "--opened-by", "idea",
                  "--predicted-outcome", "none")
        self.tool("doubt", "--id", "q2", "--text", "A repo may keep its test list elsewhere.")
        self.tool("decisions")

    def changed_in_the_build(self):
        text = (self.run / "decisions.md").read_text(encoding="utf-8")
        lines = text.splitlines()
        starts = [i for i, line in enumerate(lines) if line.strip() == "## Changed in the build"]
        self.assertEqual(len(starts), 1, "decisions.md holds `## Changed in the build` %d times:\n%s"
                         % (len(starts), text))
        rest = lines[starts[0] + 1:]
        end = next((i for i, line in enumerate(rest) if line.startswith("## ")), len(rest))
        return "\n".join(rest[:end])

    def test_guard_a_replace_by_the_agent_in_the_build_stands_under_changed_in_the_build(self):
        # Scenario: A writer keeps the runner in another file
        # Fails when: the ledger tool prints a replace of the phase build by the agent into no section Changed in the build of decisions.md, or with no decision before and now and no agent as the one who decided
        self.tool("replace", "--id", "q1", "--phase", "build", "--scope", "program-design",
                  "--question", self.QUESTION, "--option", "a=" + self.OLD,
                  "--option", "b=" + self.NEW, "--reason", "The tests import the module alone.",
                  "--recommended", "b", "--choice", "b", "--by", "agent",
                  "--why", "The tests import the module alone.")
        self.tool("decisions")
        changed = self.changed_in_the_build()
        for part in (self.QUESTION, self.OLD, self.NEW, "agent"):
            with self.subTest(part=part):
                self.assertIn(part, changed)


if __name__ == "__main__":
    unittest.main()
