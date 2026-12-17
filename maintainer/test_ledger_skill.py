"""Tests for slice S8 of decision-log-tool: the example lines of the ledger skill, run on the ledger tool.

The seam is the command line of `ledger.py`. One test class runs each example command line of
skills/ledger/SKILL.md in order on a temp run folder and a temp git repo, and the other classes
assert on the files and the output that the tool gives. No test runs `plannotator`. The tests
that searched the text of the skills and the docs are gone (plugin-release: The suite holds no
word test).

The contract of the example lines (the writer of skills/ledger/SKILL.md follows it):

- An example line stands in a fenced block whose info string is `sh`. The test takes each line
  of such a block that starts with `python3 ledger.py ` (a line may continue with a trailing
  backslash). `ledger.py` names the script beside the SKILL.md that holds the line; the test
  maps that token to skills/ledger/ledger.py.
- Two placeholders of the run are allowed in an example line, and the test fills them:
  `<run folder>` (a temp folder that exists and holds no ledger) and `<source file>` (a file
  that the temp git repo tracks and has committed). Any other `<...>` in an example line fails.
- The test runs the lines in file order, in the temp git repo as the current directory, with
  a temp HOME and a PATH that holds only python3 and git. No `plannotator` is on that PATH, so
  no line reaches an Inbox. The Inbox lines (`--via inbox`, and the command `pull`) are
  skipped, never run.
- Every run line exits 0, except a line right after a line that is exactly `# expect exit 1`
  (inside the same block): it must exit 1.
- The lines cover init, claim add, claim update, claims check, ask, answer, choice, check,
  event and settled (merge-explore-propose S1). The ids of the tool are q1, q2 ... in the order
  of writing, and the lines may name them. The first line is `init`. The example `claim add`
  uses `--mark open` and the example `claim update` uses `--index 1 --mark true`, so the output of the update names `open` and
  `true`. An example `answer` with `--by owner` carries `--why`.
- The example events include `idea` `stopped` with a note that holds the words `plan gate`
  (merge-explore-propose S1). No example line names `explore` or `propose` as `--step` or
  `--phase`: the tool refuses them on a new write.

Assumptions: see the report of the test writer; the one that matters here is that the text may
write the run command with `ledger.py` relative to the skill folder, as `python3 ledger.py`.
"""

import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
LEDGER_SKILL = SKILLS / "ledger" / "SKILL.md"
LEDGER_PY = SKILLS / "ledger" / "ledger.py"

EXPECT_ONE = "# expect exit 1"


def read(path):
    return Path(path).read_text(encoding="utf-8")


def skill_text():
    assert LEDGER_SKILL.is_file(), "skills/ledger/SKILL.md does not exist"
    return read(LEDGER_SKILL)


def example_lines(text):
    """Return (line, expected exit code) for each example line of the `sh` blocks."""
    found = []
    in_sh = False
    prev = None
    pending = None
    for raw in text.splitlines():
        stripped = raw.strip()
        if not in_sh:
            if re.match(r"^```sh\s*$", stripped):
                in_sh = True
                prev = None
            continue
        if stripped.startswith("```"):
            in_sh = False
            continue
        if pending is not None:
            pending[0] += " " + stripped.rstrip("\\").strip()
            if not stripped.endswith("\\"):
                found.append((pending[0], pending[1]))
                pending = None
            continue
        if stripped.startswith("python3 ledger.py "):
            expect = 1 if prev == EXPECT_ONE else 0
            if stripped.endswith("\\"):
                pending = [stripped.rstrip("\\").strip(), expect]
            else:
                found.append((stripped, expect))
        prev = stripped
    return found


def is_inbox(line):
    argv = shlex.split(line.replace("<", "").replace(">", ""))
    return "--via" in argv and argv[argv.index("--via") + 1] == "inbox" or (
        len(argv) > 2 and argv[2] == "pull"
    )


def command_of(line):
    """The words of the command: `claim add`, `ask`, ..."""
    argv = shlex.split(line.replace("<", "_").replace(">", "_"))
    if argv[2] in ("claim", "claims", "critical"):
        return argv[2] + " " + argv[3]
    return argv[2]


class SkillRunCase(unittest.TestCase):
    """A temp run folder, a temp git repo and a PATH with no plannotator."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ledger-skill-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        for tool in ("python3", "git"):
            (self.bin / tool).symlink_to(shutil.which(tool))
        self.run_dir = self.tmp / "runs" / "demo"
        self.run_dir.mkdir(parents=True)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        self.git("init", "-q")
        (self.repo / "notes.txt").write_text("one\ntwo\n", encoding="utf-8")
        self.git("add", "notes.txt")
        self.git("-c", "user.email=t@example.invalid", "-c", "user.name=t", "commit", "-qm", "first")

    def env(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("PLANNOTATOR", "LEDGER"))}
        env["HOME"] = str(self.home)
        env["PATH"] = str(self.bin)
        env["GIT_CONFIG_GLOBAL"] = os.devnull
        return env

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True, env=self.env())

    def argv_of(self, line):
        line = line.replace("<run folder>", str(self.run_dir)).replace("<source file>", "notes.txt")
        argv = shlex.split(line)
        self.assertEqual(argv[:2], ["python3", "ledger.py"], line)
        return [sys.executable, str(LEDGER_PY), *argv[2:]]

    def run_argv(self, argv):
        return subprocess.run(
            argv, cwd=self.repo, env=self.env(), capture_output=True, text=True, timeout=60
        )

    def run_line(self, line):
        return self.run_argv(self.argv_of(line))

    def lines(self):
        lines = [(l, e) for l, e in example_lines(skill_text()) if not is_inbox(l)]
        self.assertTrue(lines, "skills/ledger/SKILL.md holds no example line")
        return lines

    def run_all(self, stop_before=None):
        """Run the example lines in order; return a list of (line, result)."""
        results = []
        for line, expect in self.lines():
            if stop_before and stop_before(line):
                break
            res = self.run_line(line)
            self.assertEqual(
                res.returncode, expect, f"{line}\n{res.stdout}\n{res.stderr}"
            )
            results.append((line, res))
        return results

    def ledger(self):
        return yaml.safe_load(read(self.run_dir / "questions.yaml"))


class TestExampleLines(SkillRunCase):
    def test_example_lines_exit_as_marked_in_order(self):
        """Done when: the example lines all exit 0 (or 1 where marked), in order."""
        self.run_all()


class TestLedgerScenarios(SkillRunCase):
    def test_the_grill_asks_a_question_through_ask(self):
        """Scenario: The grill asks a question. The example line of ask writes the first entry."""
        self.run_all()
        entries = self.ledger()["entries"]
        self.assertTrue(entries)
        self.assertEqual(entries[0]["kind"], "question")
        self.assertEqual(entries[0]["id"], "q1")

    def test_hand_edit_fails_check(self):
        """Scenario: A hand edit."""
        results = self.run_all()
        check = [l for l, _ in results if command_of(l) == "check"]
        self.assertTrue(check)
        path = self.run_dir / "questions.yaml"
        path.write_text(read(path) + "# edited by hand\n", encoding="utf-8")
        res = self.run_line(check[0])
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)

    def test_question_with_no_prediction_is_refused(self):
        """Scenarios: A question with no prediction (both specs)."""
        asks = [l for l, _ in self.lines() if command_of(l) == "ask"]
        self.assertTrue(asks)
        self.run_all(stop_before=lambda l: command_of(l) == "ask")
        before = len(self.ledger()["entries"])
        argv = self.argv_of(asks[0])
        i = argv.index("--predicted-answer")
        del argv[i:i + 2]
        res = self.run_argv(argv)
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertEqual(len(self.ledger()["entries"]), before)

    def test_owner_explains_the_pick_and_the_why_is_recorded(self):
        """Scenario: The owner explains the pick."""
        owner = [l for l, _ in self.lines()
                 if command_of(l) == "answer" and "--by owner" in l and "--why" in l]
        self.assertTrue(owner, "no example answer with --by owner and --why")
        why = shlex.split(owner[0])[shlex.split(owner[0]).index("--why") + 1]
        self.run_all()
        whys = [e["answer"].get("why") for e in self.ledger()["entries"] if e.get("answer")]
        self.assertIn(why, whys)


    def test_each_entry_holds_type_decision(self):
        """Scenario: A new entry."""
        self.run_all()
        entries = self.ledger()["entries"]
        self.assertTrue(entries)
        self.assertEqual({e["type"] for e in entries}, {"decision"})

    def test_claim_update_reports_the_old_and_the_new_mark(self):
        """Scenario: The mark changes."""
        results = self.run_all()
        update = [(l, r) for l, r in results if command_of(l) == "claim update"]
        add = [l for l, _ in results if command_of(l) == "claim add"]
        self.assertTrue(update and add)
        self.assertIn("--mark open", add[0])
        self.assertIn("--index 1", update[0][0])
        self.assertIn("--mark true", update[0][0])
        out = update[0][1].stdout + update[0][1].stderr
        self.assertIn("open", out)
        self.assertIn("true", out)

    def test_the_example_lines_give_each_new_entry_a_parent(self):
        """Done when of idea-stages-and-ledger S1: the example lines run in order with a parent on
        each new entry. Each `choice` line, and each `ask` line with no `--replaces`, names
        `--opened-by`; after the lines run, every entry of the ledger holds a parent."""
        new_lines = [l for l, _ in self.lines()
                     if command_of(l) == "choice" or (command_of(l) == "ask" and "--replaces" not in l)]
        self.assertTrue(new_lines)
        for line in new_lines:
            self.assertIn("--opened-by", shlex.split(line.replace("<", "_").replace(">", "_")), line)
        self.run_all()
        entries = self.ledger()["entries"]
        self.assertTrue(entries)
        for entry in entries:
            self.assertIsNotNone(entry.get("opened_by"), entry["id"])

    def test_the_example_lines_keep_a_marked_choice(self):
        """Task 2.3 of idea-stages-and-ledger (slice S2): the example lines hold one `keep` line with
        `--id` and `--why`, that exits 0 in the order of the lines. After the lines run, the entry
        that it names holds no `second_look`, and its `kept` holds one record with the reason of the
        line (fix round 2 after verify: `kept` is a list of records)."""
        keeps = [(l, e) for l, e in self.lines() if command_of(l) == "keep"]
        self.assertTrue(keeps, "no example line of keep")
        line, expect = keeps[0]
        self.assertEqual(expect, 0, line)
        argv = shlex.split(line.replace("<", "_").replace(">", "_"))
        self.assertIn("--id", argv, line)
        self.assertIn("--why", argv, line)
        entry_id, why = argv[argv.index("--id") + 1], argv[argv.index("--why") + 1]
        self.run_all()
        entry = next(e for e in self.ledger()["entries"] if e["id"] == entry_id)
        self.assertIsNone(entry.get("second_look"))
        self.assertIsInstance(entry.get("kept"), list, entry)
        self.assertEqual(len(entry["kept"]), 1, entry["kept"])
        self.assertIn(why, list(entry["kept"][0].values()))

    def test_the_choice_example_line_gives_a_con_for_each_option_not_picked(self):
        """Task 3.3 of idea-stages-and-ledger (slice S3): each `choice` line of more than one option
        gives a `--con` for each option that it does not pick; after the lines run, the entry of the
        first such line holds those texts in `cons`."""
        choices = [l for l, _ in self.lines() if command_of(l) == "choice"]
        self.assertTrue(choices, "no example line of choice")
        checked = 0
        for line in choices:
            argv = shlex.split(line.replace("<", "_").replace(">", "_"))
            letters = [argv[i + 1].partition("=")[0] for i, a in enumerate(argv) if a == "--option"]
            if len(letters) < 2:
                continue
            pick = argv[argv.index("--pick") + 1]
            cons = dict(argv[i + 1].partition("=")[::2] for i, a in enumerate(argv) if a == "--con")
            self.assertEqual(sorted(cons), sorted(l for l in letters if l != pick), line)
            checked += 1
        self.assertTrue(checked, "no example line of choice with more than one option")
        line = next(l for l in choices if l.count("--option") > 1)
        argv = shlex.split(line.replace("<", "_").replace(">", "_"))
        cons = dict(argv[i + 1].partition("=")[::2] for i, a in enumerate(argv) if a == "--con")
        question = argv[argv.index("--question") + 1]
        self.run_all()
        entry = next(e for e in self.ledger()["entries"] if e["question"] == question and e["kind"] == "choice")
        self.assertEqual(entry.get("cons"), cons)

    def test_the_example_lines_mark_a_choice_of_the_agent_with_a_doubt(self):
        """Task 3.3 of idea-stages-and-ledger (slice S3): the example lines hold one `doubt` line with
        `--id` and `--text`, that exits 0 in the order of the lines. After the lines run, the entry
        that it names holds the text in `doubt`."""
        doubts = [(l, e) for l, e in self.lines() if command_of(l) == "doubt"]
        self.assertTrue(doubts, "no example line of doubt")
        line, expect = doubts[0]
        self.assertEqual(expect, 0, line)
        argv = shlex.split(line.replace("<", "_").replace(">", "_"))
        self.assertIn("--id", argv, line)
        self.assertIn("--text", argv, line)
        entry_id, text = argv[argv.index("--id") + 1], argv[argv.index("--text") + 1]
        self.run_all()
        entry = next(e for e in self.ledger()["entries"] if e["id"] == entry_id)
        self.assertEqual(entry.get("doubt"), text)
        self.assertEqual(entry["answer"]["by"], "agent")

    def test_the_example_lines_print_the_decisions_file(self):
        """Task 4.3 of idea-stages-and-ledger (slice S4): the example lines hold one `decisions` line
        with `--run`, that exits 0 in the order of the lines. After the lines run, `decisions.md`
        stands beside the ledger and holds the four levels."""
        lines = [(l, e) for l, e in self.lines() if command_of(l) == "decisions"]
        self.assertTrue(lines, "no example line of decisions")
        line, expect = lines[0]
        self.assertEqual(expect, 0, line)
        self.assertIn("--run", shlex.split(line.replace("<", "_").replace(">", "_")), line)
        self.run_all()
        printed = self.run_dir / "decisions.md"
        self.assertTrue(printed.is_file(), "no decisions.md after the example lines")
        heads = [l.strip() for l in read(printed).splitlines()]
        for heading in ("## Product design", "## Architecture design", "## Program design", "## Slices and tests"):
            self.assertIn(heading, heads)


class TestRunYamlScenarios(SkillRunCase):
    def run_yaml(self):
        return yaml.safe_load(read(self.run_dir / "run.yaml"))

    def test_run_yaml_parses_after_the_example_events(self):
        """Scenario: The file parses after each write."""
        self.run_all()
        data = self.run_yaml()
        self.assertTrue(data["events"])

    def test_idea_stopped_at_the_plan_gate(self):
        """Scenario (run-folder of merge-explore-propose): The Idea phase waits at the plan gate."""
        events = [l for l, _ in self.lines() if command_of(l) == "event"]
        stop = [l for l in events if "--step idea" in l and "--event stopped" in l]
        self.assertTrue(stop)
        self.assertIn("plan gate", stop[0].lower())
        self.run_all()
        steps = [(e["step"], e["event"]) for e in self.run_yaml()["events"]]
        self.assertIn(("idea", "stopped"), steps)


class TestAutonomyLines(SkillRunCase):
    """Slice S6 of run-ladder: the ledger skill names `autonomy set` and `autonomy show` with one
    example line each; the lines run in order, in a temp git repo with no i2c.yaml."""

    def autonomy_lines(self, word):
        return [l for l, _ in example_lines(skill_text()) if l.startswith("python3 ledger.py autonomy %s " % word)]


    def test_the_example_lines_run_in_order_and_show_prints_the_value_that_set_wrote(self):
        self.assertTrue(self.autonomy_lines("set") and self.autonomy_lines("show"), "no autonomy example line")
        results = self.run_all()
        set_line = self.autonomy_lines("set")[0]
        show_line = self.autonomy_lines("show")[0]
        out = {l: r for l, r in results}
        self.assertIn(set_line, out)
        self.assertIn(show_line, out)
        value = shlex.split(set_line)[shlex.split(set_line).index("--value") + 1]
        self.assertEqual(out[show_line].stdout.split()[0], value)


class TestQuestionRoundLines(SkillRunCase):
    """Slice S5 of run-ladder: the example lines name `ask` with its background, `cards`, `place`, `pull`
    and the saved thread, in the order of the round; the line on `ask --via inbox` is gone.

    `cards` and `place` run (no plannotator is needed); `pull` is skipped, as before. The lines
    must put an open entry before `cards`, and `place` on an entry that is open at that point.
    """


    def test_the_cards_line_prints_a_block_and_the_place_line_records_the_entry(self):
        results = self.run_all()
        cards = [res for l, res in results if command_of(l) == "cards"]
        self.assertTrue(cards, "no cards line ran")
        self.assertIn(":::question", cards[0].stdout)
        placed = [e for e in self.ledger()["entries"] if (e.get("asked_in") or {}).get("via") == "inbox"]
        self.assertTrue(placed, "no place line left an entry with via inbox")
        self.assertTrue(placed[0]["asked_in"]["message"])

    def test_the_ask_line_gives_the_background_and_a_pro_and_a_con_for_each_option(self):
        # Requirement: ask takes the background and a pro and a con per option (the line must run)
        # A line of ask --multi takes no pro and no con (idea-adr-and-glossary S1), so it is left out.
        asks = [l for l, _ in self.lines() if command_of(l) == "ask" and "--multi" not in l.split()]
        self.assertTrue(asks)
        for line in asks:
            self.assertIn("--background", line)
            self.assertGreaterEqual(line.count("--pro "), line.count("--option "))
            self.assertGreaterEqual(line.count("--con "), line.count("--option "))
        self.run_all()
        entry = self.ledger()["entries"][0]
        self.assertTrue(entry["background"])
        self.assertEqual(sorted(entry["pros"]), sorted(entry["options"]))
        self.assertEqual(sorted(entry["cons"]), sorted(entry["options"]))


if __name__ == "__main__":
    unittest.main()
