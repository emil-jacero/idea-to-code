"""Tests for slice S8 of decision-log-tool: the skill text that names the ledger tool.

The seam is the command line and the text of the skills. One test class runs each example
command line of skills/ledger/SKILL.md in order on a temp run folder and a temp git repo; the
other classes read the text of the other skills and the docs. No test runs `plannotator`.

The contract of the example lines (the writer of skills/ledger/SKILL.md follows it):

- An example line stands in a fenced block whose info string is `sh`. The test takes each line
  of such a block that starts with `python3 ledger.py ` (a line may continue with a trailing
  backslash). `ledger.py` names the script beside the SKILL.md that holds the line; the test
  maps that token to skills/ledger/ledger.py. No hook, server or harness placeholder
  (CLAUDE_PLUGIN_ROOT or `${...}`) stands anywhere in SKILL.md.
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

The retired lines (the exact text that no file under skills/ may hold, case ignored):

- the sentence part `write a `"` inside a value as`
- `with a yaml parser that the machine has`
- `yaml.safe_load(open(sys.argv[1]))`
- `write each text value in double quotes`
- a hand append of an event: `append the event `started` to `run.yaml``, and the same with
  `ended`, `stopped`, or `last` in place of the event name (regex in RETIRED_EVENT)
- in the grilling folder only: `date -u +%y-%m-%dt%h:%m:%sz`

The five files that write the ledger (grilling SKILL.md, idea SKILL.md and WRITE.md, build,
verify; merge-explore-propose S2 merged explore and propose into the idea skill) and the two
reference files LEDGER.md and RUN.md each name `ledger.py` or `idea-to-code:ledger`. The write
stage (idea WRITE.md) names `questions.yaml.sha256`. The idea skill (SKILL.md) names the `ask`
command. The count phrase is `sixteen method skills, three step commands and the setup
command` (idea-seams-and-program-design S4 adds library-check, tracking-item S2 adds tracking);
docs/reference/ holds one
link to skills/ledger/SKILL.md, in docs/reference/README.md, in the form
`](../../skills/ledger/SKILL.md`.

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
DOCS_REFERENCE = REPO_ROOT / "docs" / "reference"

ALLOWED_PLACEHOLDERS = ("<run folder>", "<source file>")
EXPECT_ONE = "# expect exit 1"

RETIRED = [
    'write a `"` inside a value as',
    "with a yaml parser that the machine has",
    "yaml.safe_load(open(sys.argv[1]))",
    "write each text value in double quotes",
]
RETIRED_EVENT = re.compile(r"append the (last |one more )?event( `\w+`)? to `run\.yaml`", re.I)
RETIRED_DATE = "date -u +%y-%m-%dt%h:%m:%sz"

NEW_COUNT = "sixteen method skills, three step commands and the setup command"
OLD_COUNT = "fourteen method skills"
LINK_RE = re.compile(r"\]\((?:\.\./)+skills/ledger/SKILL\.md")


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

    def test_example_lines_cover_the_core_commands(self):
        commands = [command_of(l) for l, _ in self.lines()]
        for needed in ("init", "claim add", "claim update", "claims check", "ask", "answer",
                       "choice", "check", "event", "settled", "critical add"):
            self.assertIn(needed, commands)
        self.assertEqual(commands[0], "init")

    def test_example_lines_use_only_the_allowed_placeholders(self):
        for line, _ in example_lines(skill_text()):
            rest = line
            for ok in ALLOWED_PLACEHOLDERS:
                rest = rest.replace(ok, "")
            self.assertNotRegex(rest, r"<[^>]*>", line)

    def test_skill_needs_no_hook_server_or_harness_placeholder(self):
        text = skill_text()
        self.assertNotIn("PLUGIN_ROOT", text)
        self.assertNotIn("${", text)
        self.assertIn("ledger.py", text)

    def test_skill_states_exit_codes_and_the_rule_of_no_hand_edit(self):
        text = skill_text().lower()
        for code in ("0", "1", "2"):
            self.assertRegex(text, rf"exit(s| code)?[^\n]*\b{code}\b")
        self.assertRegex(text, r"(never|not|no one)[^.\n]*(by hand|with an editor|edit)")
        self.assertIn("why", text)


class TestLedgerScenarios(SkillRunCase):
    def test_the_grill_asks_a_question_through_ask(self):
        """Scenario: The grill asks a question. The idea skill runs ask; the line writes first."""
        self.assertTrue((SKILLS / "idea" / "SKILL.md").is_file(), "skills/idea/SKILL.md does not exist")
        self.assertRegex(read(SKILLS / "idea" / "SKILL.md"), r"ledger\.py ask|`ask`")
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
        text = skill_text()
        self.assertIn("--predicted-answer", text)
        self.assertIn("--predicted-outcome", text)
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

    def test_skill_tells_the_agent_to_ask_for_the_why_of_another_option(self):
        """Scenario: The owner picks another option and gives no reason."""
        text = re.sub(r"\s+", " ", skill_text().lower())
        self.assertRegex(text, r"ask(s)? (the owner )?for (the|a) why")
        self.assertIn("--no-note", text)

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


class TestDecisionsFileInTheText(unittest.TestCase):
    """Task 4.3 of idea-stages-and-ledger (slice S4): the ledger skill names the command `decisions`
    and the form in LEDGER.md names the file and its sections."""

    def test_the_ledger_skill_names_the_command_decisions_and_the_file(self):
        text = skill_text()
        self.assertIn("`decisions`", text)
        self.assertIn("decisions.md", text)

    def test_the_form_names_the_decisions_file_and_its_sections(self):
        form = read(SKILLS / "grilling" / "LEDGER.md")
        self.assertIn("decisions.md", form)
        for name in ("Least confident", "Changed in the build", "Product design", "Architecture design",
                     "Program design", "Slices and tests"):
            self.assertIn(name, form)


class TestTheCriticalMarksInTheText(unittest.TestCase):
    """Task 1.4 of idea-seams-and-program-design (slice S1): the ledger skill, the form in LEDGER.md
    and examples/questions.yaml describe the list `critical`, the command and the block."""

    CRITERIA = ("money", "lost-data", "security", "public-contract")

    def test_the_form_holds_the_list_critical_after_claims_with_the_four_criteria(self):
        form = read(SKILLS / "grilling" / "LEDGER.md")
        block = form.split("## The form", 1)[1].split("```yaml", 1)[1].split("```", 1)[0]
        keys = [l.split(":")[0] for l in block.splitlines() if re.match(r"[a-z_]+:", l)]
        self.assertIn("critical", keys, "the form of LEDGER.md holds no top key critical")
        self.assertEqual(keys.index("critical"), keys.index("claims") + 1, keys)
        for criterion in self.CRITERIA:
            self.assertIn(criterion, block)
        self.assertIn("### Critical behaviours", form)

    def test_the_example_ledger_holds_a_list_critical(self):
        data = yaml.safe_load(read(REPO_ROOT / "examples" / "questions.yaml"))
        self.assertTrue("critical" in data, "examples/questions.yaml holds no list critical")
        self.assertEqual(list(data).index("critical"), list(data).index("claims") + 1, list(data))
        for mark in data["critical"]:
            self.assertIn(mark["criterion"], self.CRITERIA)

    def test_the_ledger_skill_names_the_command_and_the_block(self):
        text = skill_text()
        self.assertTrue("`critical add`" in text, "skills/ledger/SKILL.md does not name `critical add`")
        self.assertTrue("### Critical behaviours" in text, "skills/ledger/SKILL.md does not name ### Critical behaviours")


class TestTheDropAndTheLintOfAMarkInTheText(unittest.TestCase):
    """Task 8.4 of idea-seams-and-program-design (slice S8): skills/ledger/SKILL.md and
    skills/grilling/LEDGER.md describe `critical drop`, the option `--by` of a mark and the lint of
    a mark that names no requirement."""

    def test_the_ledger_skill_names_critical_drop_and_by_owner(self):
        text = skill_text()
        self.assertTrue("`critical drop`" in text, "skills/ledger/SKILL.md does not name `critical drop`")
        self.assertTrue(any("critical" in s and "--by owner" in s for s in sentences(text)),
                        "no sentence of skills/ledger/SKILL.md names `--by owner` for a mark")

    def test_the_lint_line_of_the_ledger_skill_names_the_mark_and_the_requirement(self):
        lint = [l for l in skill_text().splitlines() if l.startswith("- `lint")]
        self.assertEqual(len(lint), 1, "skills/ledger/SKILL.md has no single item of `lint`")
        self.assertRegex(lint[0], r"(?i)\bmarks?\b")
        self.assertRegex(lint[0], r"(?i)\brequirement\b")

    def test_ledger_md_names_critical_drop_and_the_owner(self):
        text = read(SKILLS / "grilling" / "LEDGER.md")
        self.assertTrue("critical drop" in text, "skills/grilling/LEDGER.md does not name `critical drop`")
        self.assertTrue(any("critical" in s and "--by owner" in s for s in sentences(text)),
                        "no sentence of skills/grilling/LEDGER.md names `--by owner` for a mark")


EACH_WRITE = re.compile(r"\b(each|every) (command that writes|write)\b", re.IGNORECASE)


def sentences(text):
    """The sentences of a text, its white space made single: a sentence ends at `. ` or at a line end."""
    flat = re.sub(r"[ \t]+", " ", text)
    return [s.strip() for s in re.split(r"(?<=\.)\s+|\n", flat) if s.strip()]


class TestDecisionsFileFollowsTheLedgerInTheText(unittest.TestCase):
    """Task 5.3 of idea-stages-and-ledger (slice S5): the ledger skill and the form in LEDGER.md say
    that each write prints `decisions.md` again, that `check` fails on a file that differs from the
    print, and that `lint` reads `decisions.md`."""

    def bullet(self, text, command):
        """The bullet of the command list that opens with the command in backticks."""
        lines = [l for l in text.splitlines() if re.match(r"- `%s[` ]" % re.escape(command), l)]
        self.assertEqual(len(lines), 1, "no single bullet of `%s`" % command)
        return lines[0]

    def assert_print_at_each_write(self, text, where):
        hits = [s for s in sentences(text) if "decisions.md" in s and EACH_WRITE.search(s)]
        self.assertTrue(hits, "%s says in no sentence that each write prints decisions.md again" % where)

    def test_the_ledger_skill_says_each_write_prints_the_decisions_file_again(self):
        self.assert_print_at_each_write(skill_text(), "skills/ledger/SKILL.md")

    def test_the_check_and_lint_bullets_of_the_ledger_skill_name_the_decisions_file(self):
        text = skill_text()
        self.assertIn("decisions.md", self.bullet(text, "check"))
        self.assertIn("decisions.md", self.bullet(text, "lint"))

    def test_the_decisions_section_of_the_form_names_the_print_at_each_write_and_both_checks(self):
        form = read(SKILLS / "grilling" / "LEDGER.md")
        self.assertIn("## The decisions file", form)
        section = form.split("## The decisions file", 1)[1].split("\n## ", 1)[0]
        self.assert_print_at_each_write(section, "the section The decisions file of LEDGER.md")
        self.assertIn("`check`", section)
        self.assertIn("`lint`", section)


class TestSlicesScopeInTheText(unittest.TestCase):
    """Task 3.3 of idea-stages-and-ledger (slice S3): the form names the scope `slices` and the
    field `doubt`."""

    def test_the_scope_line_of_the_form_names_slices_beside_the_four(self):
        form = read(SKILLS / "grilling" / "LEDGER.md")
        scope_lines = [l for l in form.splitlines() if re.match(r"\s*scope:", l)]
        self.assertTrue(scope_lines, "the form in skills/grilling/LEDGER.md holds no scope line")
        for scope in ("product", "architecture", "program-design", "flow", "slices"):
            self.assertRegex(scope_lines[0], r"(?<![\w-])%s(?![\w-])" % re.escape(scope), scope_lines[0])

    def test_the_scopes_section_holds_slices(self):
        form = read(SKILLS / "grilling" / "LEDGER.md")
        section = form.split("## The scopes", 1)[1].split("\n## ", 1)[0]
        self.assertRegex(section, r"(?m)^- `slices`:")

    def test_the_scope_architecture_names_a_seam_and_program_design_and_slices_do_not(self):
        # Finding of the docs check after verify of idea-stages-and-ledger: a seam stands under one
        # scope only. Slice S2 of idea-seams-and-program-design moves it from `slices` to
        # `architecture`; the scope `slices` may name a seam only as an entry from before.
        form = read(SKILLS / "grilling" / "LEDGER.md")
        section = form.split("## The scopes", 1)[1].split("\n## ", 1)[0]
        items = {m.group(1): m.group(2) for m in re.finditer(r"(?m)^- `([\w-]+)`:(.*)$", section)}
        for scope in ("architecture", "program-design", "slices"):
            self.assertIn(scope, items, section)
        self.assertRegex(items["architecture"], r"(?i)\bseams?\b",
                         "the scope architecture names no seam: " + items["architecture"])
        self.assertNotRegex(items["program-design"], r"(?i)\bseams?\b",
                            "the scope program-design still names a seam: " + items["program-design"])
        if re.search(r"(?i)\bseams?\b", items["slices"]):
            self.assertRegex(items["slices"], r"(?i)\bfrom before\b|\bresum|\bearlier\b|\bolder\b",
                             "the scope slices still names a seam as its own: " + items["slices"])

    def test_the_form_holds_the_field_doubt(self):
        form = read(SKILLS / "grilling" / "LEDGER.md")
        self.assertIsNotNone(re.search(r"(?m)^\s*doubt:", form), "the form in LEDGER.md holds no doubt: line")

    def test_the_ledger_skill_names_the_command_doubt_and_the_scope_slices(self):
        text = skill_text()
        self.assertTrue("`doubt`" in text, "skills/ledger/SKILL.md does not name the command `doubt`")
        self.assertTrue("slices" in text, "skills/ledger/SKILL.md does not name the scope slices")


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

    def test_no_example_line_names_an_old_step_or_phase(self):
        """Requirement (ledger-tool of merge-explore-propose): explore and propose are refused on a new write."""
        for line, _ in self.lines():
            argv = shlex.split(line.replace("<", "_").replace(">", "_"))
            for option in ("--step", "--phase"):
                if option in argv:
                    self.assertNotIn(argv[argv.index(option) + 1], ("explore", "propose"), line)

    def test_the_idea_skill_text_calls_the_event_command(self):
        for rel in ("SKILL.md", "WRITE.md"):
            path = SKILLS / "idea" / rel
            self.assertTrue(path.is_file(), "skills/idea/%s does not exist" % rel)
            self.assertRegex(read(path), r"ledger\.py event|idea-to-code:ledger", rel)
        self.assertIn("plan gate", read(SKILLS / "idea" / "WRITE.md").lower())


class TestSkillText(unittest.TestCase):
    FIVE = ("grilling/SKILL.md", "idea/SKILL.md", "idea/WRITE.md", "build/SKILL.md",
            "verify/SKILL.md")
    REFERENCES = ("grilling/LEDGER.md", "grilling/RUN.md")

    def test_no_skill_holds_a_retired_line(self):
        for path in sorted(SKILLS.rglob("*.md")):
            text = read(path)
            low = text.lower()
            rel = path.relative_to(REPO_ROOT)
            for line in RETIRED:
                self.assertNotIn(line, low, f"{rel} holds the retired line: {line}")
            self.assertIsNone(RETIRED_EVENT.search(text), f"{rel} appends an event by hand")
            if "grilling" in path.parts:
                self.assertNotIn(RETIRED_DATE, low, f"{rel} takes a time by hand")

    def test_step_commands_and_grilling_name_the_tool(self):
        for rel in self.FIVE + self.REFERENCES:
            self.assertTrue((SKILLS / rel).is_file(), "skills/%s does not exist" % rel)
            text = read(SKILLS / rel)
            self.assertTrue(
                "ledger.py" in text or "idea-to-code:ledger" in text,
                f"skills/{rel} does not name the ledger tool",
            )

    def test_the_write_stage_moves_the_hash_file_with_the_ledger(self):
        self.assertTrue((SKILLS / "idea" / "WRITE.md").is_file(), "skills/idea/WRITE.md does not exist")
        self.assertIn("questions.yaml.sha256", read(SKILLS / "idea" / "WRITE.md"))


# Slice S10: the text names the options that write thoughts, evidence, leads_to, the idea and the
# name of run.yaml. The strings of the S8 workaround, lower case; no file under skills/ holds them.
WORKAROUND = [
    "it has no option for them yet",
    "put what the answer taught you in the `why`",
    "the `why` of the answer carries it",
    "into the `--reason` of the entry, or into the `--source`",
    "write it in the `reason` of the entry, or in the `--source` of the claim",
    "and set `name` in `run.yaml` to the change name",
    "and name it in the reason of the entry that cites it",
]
S10_OPTIONS = ("--thoughts", "--evidence", "--leads-to")


class TestFieldOptionsInTheText(unittest.TestCase):
    def flat(self, *parts):
        return re.sub(r"\s+", " ", read(SKILLS.joinpath(*parts)))

    def test_no_file_under_skills_holds_the_workaround_text(self):
        for path in sorted(SKILLS.rglob("*.md")):
            low = re.sub(r"\s+", " ", read(path).lower())
            for text in WORKAROUND:
                self.assertNotIn(text, low, f"{path.relative_to(REPO_ROOT)} holds: {text}")

    def test_the_ledger_form_names_the_three_options_and_the_idea_command(self):
        text = self.flat("grilling", "LEDGER.md")
        for option in S10_OPTIONS:
            self.assertIn(option, text)
        self.assertRegex(text, r"ledger\.py idea|run `idea`|`idea` command")

    def test_the_run_file_names_the_evidence_option_and_the_rename_command(self):
        text = self.flat("grilling", "RUN.md")
        self.assertIn("--evidence", text)
        self.assertRegex(text, r"ledger\.py rename|run `rename`|`rename` command")
        self.assertIn("--name", text)

    def test_the_ledger_skill_names_the_options_and_has_example_lines_of_idea_and_rename(self):
        text = skill_text()
        for option in S10_OPTIONS:
            self.assertIn(option, text)
        commands = [command_of(line) for line, _ in example_lines(text)]
        self.assertIn("idea", commands)
        self.assertIn("rename", commands)


class TestAutonomyLines(SkillRunCase):
    """Slice S6 of run-ladder: the ledger skill names `autonomy set` and `autonomy show` with one
    example line each; the lines run in order, in a temp git repo with no i2c.yaml."""

    def autonomy_lines(self, word):
        return [l for l, _ in example_lines(skill_text()) if l.startswith("python3 ledger.py autonomy %s " % word)]

    def test_the_skill_has_one_example_line_for_each_command(self):
        self.assertEqual(len(self.autonomy_lines("set")), 1)
        self.assertEqual(len(self.autonomy_lines("show")), 1)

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

    def all_lines(self):
        return [(l, e) for l, e in example_lines(skill_text())]

    def test_the_example_lines_run_the_round_in_order(self):
        # Done when: the example lines of the ledger skill run in order (with cards and place)
        commands = [command_of(l) for l, _ in self.all_lines()]
        for needed in ("ask", "cards", "place", "pull"):
            self.assertIn(needed, commands)
        self.assertLess(commands.index("ask"), commands.index("cards"))
        self.assertLess(commands.index("cards"), commands.index("place"))
        self.assertLess(commands.index("place"), commands.index("pull"))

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
        asks = [l for l, _ in self.lines() if command_of(l) == "ask"]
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

    def test_no_example_line_sends_with_ask_via_inbox(self):
        for line, _ in self.all_lines():
            self.assertNotIn("--via inbox", line)

    def test_the_text_names_the_round_and_the_saved_thread(self):
        text = re.sub(r"\s+", " ", skill_text())
        for word in ("`cards`", "`place`", "`pull`", "inbox/"):
            self.assertIn(word, text)
        low = text.lower()
        self.assertRegex(low, r"`cards`.*\bsend\b.*`place`.*`pull`")


class TestCountAndDocs(unittest.TestCase):
    def test_count_phrase_counts_the_ledger_skill(self):
        for rel in ("README.md", "docs/reference/setup.md"):
            text = read(REPO_ROOT / rel)
            self.assertIn(NEW_COUNT, text, rel)
            self.assertNotIn(OLD_COUNT, text, rel)
        self.assertNotIn(OLD_COUNT, read(REPO_ROOT / "maintainer" / "check_tree.py"))
        self.assertIn(NEW_COUNT, read(REPO_ROOT / "maintainer" / "check_tree.py"))

    def test_reference_docs_hold_one_link_to_the_ledger_skill(self):
        hits = {}
        for path in sorted(DOCS_REFERENCE.rglob("*.md")):
            n = len(LINK_RE.findall(read(path)))
            if n:
                hits[path.name] = n
        self.assertEqual(hits, {"README.md": 1})


KEPT_LIST = re.compile(r"\blist\b|\brecords?\b", re.IGNORECASE)
EACH_KEEP = re.compile(r"\b(each|every|per)\b[^.]*\bkeep\b|\badds?\b|\bappends?\b|\boldest\b", re.IGNORECASE)
NEWEST = re.compile(r"\b(newest|latest|last|most recent)\b", re.IGNORECASE)
WRITER = re.compile(r"\b(written|wrote|writes)\b[^.;)]*`(ask|answer|choice|replace)`", re.IGNORECASE)


class TestTheRecordOfAKeepInTheText(unittest.TestCase):
    """Fix round 2 after verify of idea-stages-and-ledger, finding 2: the text says that `kept` is a
    list with one record for each keep, and that the `**Kept:**` line holds the reason of the newest
    keep. Each test looks for the fact with loose patterns, in one sentence."""

    def ledger_bullet(self, command):
        lines = [l for l in skill_text().splitlines() if re.match(r"- `%s[` ]" % re.escape(command), l)]
        self.assertEqual(len(lines), 1, "no single bullet of `%s` in skills/ledger/SKILL.md" % command)
        return lines[0]

    def assert_list_of_keeps(self, text, where):
        hits = [s for s in sentences(text) if "kept" in s and KEPT_LIST.search(s) and EACH_KEEP.search(s)]
        self.assertTrue(hits, "%s says in no sentence that `kept` is a list with one record for each keep:\n%s"
                        % (where, text))

    def test_the_keep_item_of_the_ledger_skill_says_kept_is_a_list_of_one_record_per_keep(self):
        self.assert_list_of_keeps(self.ledger_bullet("keep"), "the item of `keep` in skills/ledger/SKILL.md")

    def test_the_kept_line_of_the_form_says_kept_is_a_list(self):
        form = read(SKILLS / "grilling" / "LEDGER.md")
        kept_lines = [l for l in form.splitlines() if re.match(r"\s*kept:", l)]
        self.assertTrue(kept_lines, "the form in skills/grilling/LEDGER.md holds no kept: line")
        self.assertRegex(kept_lines[0], r"(?i)\blist\b|\[\]|\brecords?\b|\beach keep\b",
                         "the kept: line of the form does not say that `kept` is a list")

    def test_the_text_on_keep_in_the_form_says_each_keep_adds_a_record(self):
        form = read(SKILLS / "grilling" / "LEDGER.md")
        items = [l for l in form.splitlines() if re.match(r"- `keep[` ]", l)]
        self.assertEqual(len(items), 1, "no single item of `keep` in skills/grilling/LEDGER.md")
        self.assert_list_of_keeps(items[0], "the item of `keep` in skills/grilling/LEDGER.md")

    def test_the_kept_line_of_the_decisions_file_holds_the_reason_of_the_newest_keep(self):
        form = read(SKILLS / "grilling" / "LEDGER.md")
        hits = [s for s in sentences(form) if "**Kept:**" in s and NEWEST.search(s)]
        self.assertTrue(hits, "no sentence of skills/grilling/LEDGER.md says that the **Kept:** line "
                              "holds the reason of the newest keep")


class TestTheDoubtItemNamesNoWriter(unittest.TestCase):
    """Fix round 2 after verify of idea-stages-and-ledger, finding 3: a doubt goes on every decision
    that the agent settled, so the item of `doubt` in skills/ledger/SKILL.md names no command as the
    writer of the entry."""

    def test_the_doubt_item_names_no_command_as_the_writer_of_the_entry(self):
        lines = [l for l in skill_text().splitlines() if re.match(r"- `doubt[` ]", l)]
        self.assertEqual(len(lines), 1, "no single bullet of `doubt` in skills/ledger/SKILL.md")
        self.assertIsNone(WRITER.search(lines[0]),
                          "the item of `doubt` still names a command as the writer: %s" % lines[0])


if __name__ == "__main__":
    unittest.main()
