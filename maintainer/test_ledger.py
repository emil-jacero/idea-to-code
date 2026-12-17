"""Tests for skills/ledger/ledger.py (slice S1), run as a command on temp run folders.

Each test runs `python3 skills/ledger/ledger.py <command> --run <folder> ...` and reads the
exit code, the output and the files. The expected values come from the specs of the change
decision-log-tool (ledger-tool) and its design. Fixture ledgers are in
maintainer/fixtures/ledger/. The old form fixture is written by hand.

Assumptions of this file (the design leaves them open; the code writer follows them):

- The clock override is the environment variable LEDGER_NOW (an ISO time such as
  2026-12-06T12:00:00Z). These tests do not need it.
- `init` takes `--run <folder> --idea <text>`.
- `claim add` takes `--run <folder> --claim <text> --mark true|false|open --source <text>`.
  It takes the commit for `read_at` from the git checkout of the current directory of the
  process, as `git rev-parse --short HEAD`. The mark `true` and `false` are written as YAML
  booleans, `open` as a string.
- The hash file holds the lowercase hex SHA-256 of the bytes of questions.yaml, optionally
  followed by white space and a name, and a newline. The tests that build a hash file write
  the digest and a newline.
- Output of a failure goes to stdout or stderr; the tests read both.
- Each test runs with a temp HOME, so no run touches the real home or the real Inbox.

Slice S2 (ask, choice, answer) assumptions:

- `ask --run <folder> --phase <phase> --scope <scope> --question <text> --option <letter>=<text>
  (repeated) --recommended <letter> --reason <text> --predicted-answer <letter>
  --predicted-outcome <text> [--replaces <id>] [--opened-by <id>] [--format chat|inbox]`.
  The tool makes the id of the entry (`q<N>`), writes the entry, then prints the question,
  and the printed text names the id. `--format chat` is the default.
- `answer --run <folder> --id <id> --choice <letter|other> [--text <words>] [--why <text>]
  --by owner|delegated|agent|rule [--no-note]`. `--no-note` is the flag of the agent that says
  the owner gave no note.
- `choice --run <folder> --phase <phase> --scope <scope> --question <text> --option <letter>=<text>
  (repeated) --pick <letter> --reason <text> --predicted-outcome <text> [--by agent|rule]
  [--rule <file>]`. `--by` defaults to `agent`. The tool makes the id.
- The marked why of a recommended pick is `recommendation: ` followed by the reason of the entry.
- A refusal of the tool names the missing thing in its output: `predicted answer`,
  `predicted outcome`, `why`, `rule`; a second answer says the entry is `settled`.
- LEDGER_NOW sets the time; the tests assert `asked` and `answer.at` equal it.
Slice S3 (replace, drop) assumptions:

- `replace --run <folder> --id <old id> --phase <phase> --scope <scope> --question <text>
  --option <letter>=<text> (repeated) --recommended <letter> --reason <text>
  [--predicted-answer <letter>] [--predicted-outcome <text>] [--opened-by <id>] [--format chat|inbox]
  [--choice <letter|other> [--text <words>] [--why <text>] --by owner|delegated|agent|rule [--no-note]]`.
  It takes the new question's fields like `ask` (the prediction rules of `ask` hold: only the
  phases build and verify may omit them). It writes a new entry with `replaces` set to `--id`
  and sets the old entry to `replaced`. With `--choice` it also records the answer on the new
  entry (the answer rules of `answer` hold), so the new entry is settled; with no `--choice` the
  new entry is open. It prints the new id. The old entry must be settled.
- `drop --run <folder> --id <id>` sets the status of an open entry to `dropped` and prints the
  entry id and the status. A refused `replace` or `drop` exits 1 and leaves the ledger and its
  hash file byte for byte the same.
Slice S4 (claims check, claim update) assumptions:

- A claim is addressed by its 1-based position in `claims`, not by an id: `claim add` is
  unchanged and writes no id. `claim update --run <folder> --index <N> --mark true|false|open
  --source <text>` records a new lookup: it sets the mark and the source, and sets `read_at`
  to `git rev-parse --short HEAD` of the current directory. It prints a line that names the
  claim (its text) with its old and its new mark when the mark differs, and exits 0.
- `claims check --run <folder>` runs in the repo of the current directory. It prints, for each
  claim that needs a new lookup, a line with its index and its text, and prints nothing that
  holds the text of any other claim. It exits 1 when it lists a claim, else 0.
- A source of a side step is a folder that exists in the checkout, written with no `:line`.
  `claims check` never lists such a claim.
- A changed file is a tracked file whose working tree differs from the file at `read_at`
  (`git diff --quiet <read_at>`); a later commit of the change counts as changed too.

Slice S5 (event) assumptions:

- `event --run <folder> --step idea|build|verify|ship --event started|ended|stopped
  [--note <text>] [--name <name>]`. The name of a new `run.yaml` is `--name` when given, else the
  base name of the run folder. `created` and the `at` of each event equal LEDGER_NOW. An unknown
  step or event value is a wrong call: exit 2, and the output names the value. `stopped` with no
  note, or an empty note, is a refusal: exit 1, the output names `note`, and `run.yaml` (or its
  absence) stays as it was. `--note` is optional for `started` and `ended` (written as `null`).
  `run.yaml` has no hash file. `--name` on an existing `run.yaml` changes nothing.
Slice S5 of run-ladder (the question round) assumptions; the tests are in TestAskBackground here and
in maintainer/test_ledger_inbox.py (TestCards, TestPlace, TestPullSavesThread, TestPullState):

- `ask` takes `--background <text>` (one to three sentences), `--pro <letter>=<text>` and
  `--con <letter>=<text>` (each repeated, one of each for every option letter), and optionally
  `--stakes <text>` with `--stopped <text>` and `--holds-up <text>`. `--stopped` or `--holds-up`
  with no `--stakes` is a refusal. A refusal exits 1, names the missing thing (`background`,
  `pro`, `con`, `stakes`) in its output, and leaves the ledger and its hash byte for byte the same.
- The entry holds `background`, `pros` and `cons` (mappings from a letter to the text, in the
  order of `options`), and `stakes`, `stopped` and `holds_up` (a text, or null when not given).
  The chat form that `ask` prints holds the background and the pro and the con of each option.
- `replace` accepts the same options but does not require them: the spec makes `ask` refuse, and
  names no refusal of `replace`.
- `cards --run <folder>` prints one message body to stdout and exits 0; with no open entry that is
  not sent it prints no `:::question` block. `place --run <folder> --id <id> --message <message id>
  --key <question key>` writes `asked_in: {via: inbox, message, key}` on the open entry and prints a
  line that names the id. `pull` writes `<run folder>/inbox/<thread id>.json`, where the thread id
  is `thread.thread_id` of the read.
Slice S6 (the Inbox send) assumptions; its tests are in maintainer/test_ledger_inbox.py:

- `ask ... --via chat|inbox [--thread <name>] [--project <path>]`. `--via chat` is the default and
  calls no `plannotator`. `--via inbox` writes the entry, then runs `plannotator` (found on the
  PATH) as `plannotator inbox call send_message <json>` (or with `-` and the JSON on stdin), with
  the JSON fields `body` (the `:::question` block), `thread`, `project_path` and
  `idempotency_key`. `--thread` defaults to the base name of the run folder, `--project` to the
  current directory of the process. The key holds the entry id and differs between run folders.
  The tool stores `asked_in: {via: inbox, message: <message_id of the reply>, key: <questions[0].key
  of the reply, or null when the reply holds none>}`.
- A missing `plannotator` and a refused send (exit code of `plannotator` not 0) both exit 1, leave
  the entry open with `via: chat` (message and key null), and the output says to ask the question
  in the chat (it holds the word `chat`).
- Fake `plannotator`: maintainer/fixtures/plannotator_fake/plannotator, put first on the PATH. The
  real tests run the real `plannotator` (written for 0.29.17) in a scratch environment only.
Slice S10 (the fields that no command wrote) assumptions:

- `answer`, `choice` and `replace` take `[--thoughts <text>] [--evidence <folder>]
  [--leads-to adr|glossary|guide|idea|none|rule]` and write them to `thoughts`, `evidence` and
  `leads_to` of the entry that holds the answer (on `replace`, the new entry). With none of
  them the entry holds `thoughts: null`, `evidence: null`, `leads_to: none`. `--evidence` is a
  path relative to the folder that holds the ledger; an absolute path is a refusal (exit 1,
  the output names `evidence`). A value of `--leads-to` outside the six is a wrong call
  (argparse): exit 2, the output names the value, the files stay as they were. `replace` with
  one of the three options and no `--choice` is a refusal: exit 1, the output names `choice`.
  A refused command leaves questions.yaml and its hash file byte for byte the same.
- `idea --run <folder> --text <new wording>` appends the current `idea` to the end of
  `idea_history`, writes the new wording to `idea`, rewrites the hash file, prints the new
  wording, and leaves `claims` and `entries` as they were. An empty text is a refusal (exit 1,
  output names `text`, files unchanged).
- `rename --run <folder> --name <name>` sets `name` in `run.yaml` and changes nothing else: the
  key order, `created` and every event stay, and no event is added. With no `run.yaml` it exits
  2, names `run.yaml` and creates no file. An empty name is a refusal (exit 1, output names
  `name`, file unchanged).
Slice S9 (lint) assumptions; the tests are in the classes TestClaimId, TestLint and TestLintSkillText:

- `lint <change folder>` takes the change folder as a positional argument (no `--run`). It
  reads `questions.yaml` in that folder only to take ids, never writes, never checks the hash.
  A hit is printed as `<path relative to the change folder>:<line>` (for example `design.md:3`),
  then the id; the line is 1-based. The files read are `proposal.md`, `design.md`, `tasks.md`
  and `specs/**/spec.md`; nothing else (not `questions.yaml`, `evidence/`, other `.md` files).
  A whole word: `q1` in "see q1." is a hit; `q10`, `faq1` and `q1x` are not hits for `q1`.
  Exit 0 with no hit, 1 with a hit, 2 when the folder holds no `questions.yaml` (the output names it).
- A claim gets an id: `claim add` writes `id: c<N>` as the first key of a new claim, N being the
  1-based position the claim takes (`c1`, `c2`). `claim update` and `claims check` still address a
  claim by `--index` / position and keep the id. A claim from an old ledger with no `id` key gives
  no id to lint (it is neither an error nor a hit). No earlier test asserted the exact keys of a
  claim; none was changed.
- Text (moved by merge-explore-propose S2): the first line of skills/idea/WRITE.md that holds
  `ledger.py lint` holds it after `openspec validate`, and the words `no ledger id`, `option
  letter`, `step number` and `plain explanation`. A line of skills/idea/SKILL.md or WRITE.md
  that names the record holds `no ledger id`.
  No lint line is required in skills/ledger/SKILL.md.
Slice S1 of merge-explore-propose (the phase idea and the command settled) assumptions; the tests
are in TestSettled, TestCheckOfThePhases, TestWritesOfThePhaseIdea, TestOldPhaseForANewWrite and
TestEventsOfTheStepIdea:

- `settled --run <folder>` reads `questions.yaml` and writes nothing. Exit 0 when no entry has the
  status `open`; exit 1 when one or more do, and the output names the id of each open entry (as a
  whole word) and no id of an entry that is not open. Exit 2 with no `questions.yaml`, and the
  output names `questions.yaml`. The tests build the ledgers of `settled` by hand, with a hash file.
- `--phase` of `ask`, `choice` and `replace`, and `--step` of `event`, take `idea`, `build`,
  `verify` and (since phases-review-ship) `ship`. `explore` and `propose` exit 2 (a wrong call, as argparse refuses a value), the output
  names the value, and no file changes. `check` still takes `explore` and `propose` in a ledger.
- `event` appends to a `run.yaml` that holds events of `explore` and `propose` as to any other.
- The earlier tests that wrote the phase or the step `explore` or `propose` now write `idea`.
Slice S1 of idea-stages-and-ledger (every new entry names its parent) assumptions; the tests are in
TestEveryNewEntryNamesItsParent, TestAReplacingEntryTakesTheParent and TestCheckOfTheParent:

- `choice` takes `--opened-by <id|idea>` as `ask` and `replace` do. A missing `--opened-by` on
  `choice`, or on `ask` with no `--replaces`, is a refusal (exit 1, not an argparse exit 2), and the
  output names `--opened-by`. An unknown id is a refusal too (exit 1, the output names the id), and a
  refusal leaves questions.yaml and its hash file byte for byte the same.
- The word `idea` is stored as the text `idea` in `opened_by`. An entry that replaces another and
  names no parent takes the `opened_by` of the old entry, null included.
- The helpers `ask` and `choice` of DecisionCase, and each direct `ask` call of
  maintainer/test_ledger_inbox.py, pass `--opened-by idea`; a test that wants no parent passes
  `opened_by=None`. The helpers `replace` pass none, as `replace` does not need it.
- "Hold no `opened_by`" in the scenario of a ledger from before is tested both ways: the key is
  absent, and the key holds null.
Slice S2 of idea-stages-and-ledger (a second look after a replacement) assumptions; the tests are in
TestAReplacedDecisionMarksWhatItOpened, TestTheSameAnswerMarksNothing, TestKeep,
TestOwnerAnswerReplacedOnlyByOwner, TestSettledFindsASecondLook and TestSettledAfterEachSecondLook,
and in TestPullMarksTheEntriesBelow of maintainer/test_ledger_inbox.py:

- `second_look` holds the id of the replacing entry as text. "Holds no `second_look`" means the
  key is absent or null; the tests accept both, so the code writer may write `second_look: null`
  on every entry.
- "Another answer" compares the answer of the replacing entry with the answer of the replaced
  entry: another letter, or `other` with other words in `text`. The why is not part of the answer
  that is compared. The tests change only the letter.
- `keep --run <folder> --id <id> --why <text>`. `--why` is not an argparse-required option: a call
  with no `--why` exits 1 (not 2). `kept` is a list of records, the oldest first (fix round 2
  after verify: every keep stays on record); each record is a mapping that holds the id of the
  replacing entry, the reason and the time of the clock (LEDGER_NOW) among its values; the tests
  read the values, not the keys. Suggested keys: `kept: [{after: <id>, why: <text>, at: <time>}]`.
- A refused `keep`, `replace` or `answer` leaves questions.yaml and its hash file byte for byte
  the same, and prints no Python traceback.
- The refusal of `keep` on an answer of the owner holds the words `owner` and `again`.
- `settled` prints one line for each listed entry, that names its id; the line of an open entry
  holds the word `open`, and the line of a marked entry holds the words `second look`.
- A marked entry whose answer is `by: delegated` can be kept (the requirement refuses only
  `by: owner`).
- The scenarios "The owner answers again" and "The owner delegates the answer" pass before the
  code by design (they say what still works after the refusal of the agent); they are guards.
Slice S4 of idea-stages-and-ledger (the printed decisions file) assumptions; the tests are in
TestDecisionsFileHoldsTheSettledDecisions, TestEachLevelOpensWithATable, TestADecisionShowsItsAnswer,
TestTheLeastConfidentChoicesStandFirst and TestADecisionChangedInTheBuild:

- `decisions --run <folder>` writes `<folder>/decisions.md` and exits 0. A refusal exits 1 and
  writes no `decisions.md`.
- A section is a line that starts with `## ` and its exact heading text (`## Least confident`,
  `## Changed in the build`, `## Product design`, `## Architecture design`, `## Program design`,
  `## Slices and tests`), up to the next line that starts with `## `.
- The first five lines of the file hold the words `ledger` and `print` (case ignored).
- What was decided is the text of the picked option (or the words of `other`). It stands on a
  line that starts with `>`.
- The `**Why:**` line holds `answer.why` for an answer, and `reason` for a choice of the agent
  (whose `answer.why` is null).
- The `**Not chosen:**` line is followed by a list: one line that starts with `- ` for each option
  that was not picked, which holds the text of the option and its con (from `cons`) on that line.
- The table of a level: its first line that is not empty is the header row
  `| Decision | Decided | By |`, then the separator row, then one row per decision in the order of
  the ledger, with the value of `answer.by` in the last cell. No text of these tests holds a `|`.
- A level with no decision holds one line that is not empty, which holds the words `no decision`.
- The section `## Least confident` of a ledger with no choice of the agent holds the words `agent`
  and `no choice`. The refusal for choices with no doubt holds the word `doubt`.
- The tests build most ledgers by hand (PhaseLedgerCase.write_ledger) with texts that name no id,
  and run the tool for `ask --replaces`, `replace` and `keep` where the scenario names them.

Slice S5 of idea-stages-and-ledger (the decisions file follows the ledger) assumptions; the tests
are in TestTheDecisionsFileFollowsTheLedger and TestAnIdInTheDecisionsFile:

- A write that prints the file again exits 0 as it did before; the printed file then matches what
  `decisions` prints, so `check` exits 0 right after the write.
- When the agent made choices and none holds a doubt (allowed at a write only), the section
  `## Least confident` holds the words `no choice` and `doubt` (case ignored).
- `check` on a folder whose `decisions.md` differs from the print exits 1 and names
  `decisions.md` in its output; it changes no file.
- `lint` lists a hit in `decisions.md` as `decisions.md:<line>`, as it does for the other change
  files.

Slice S1 of phases-review-ship (the step and the phase ship) assumptions; the tests are in
TestEventsOfTheStepShip, TestWritesOfThePhaseShip and TestCheckOfThePhaseShip, and the
expected values come from the ledger-tool and run-folder deltas of that change and the block
The ledger tool of its interface sheet:

- `event --step ship` takes `started`, `ended` and `stopped` as the other steps do, with the
  same form of the event, and `stopped` still needs a note (exit 1, `run.yaml` unchanged).
- The note of a final review that waits is `final review at <commit>`, and the tool keeps it as
  given.
- `ask` and `choice` take `--phase ship` with the fields that a complete question of the phase
  idea holds; the entry holds `phase: ship`, and `check` exits 0 on the ledger after the write.
- The old step and the old phases, `explore` and `propose`, and a value outside the values
  (`shipping`), still exit 2 and name the value, and no file changes, once `ship` is taken: these
  two tests are guards of the scenarios An old step is refused for a new event and An old phase
  for a new write.
"""


import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
LEDGER = REPO_ROOT / "skills" / "ledger" / "ledger.py"
FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "ledger"

TRICKY = 'Why: "retry" # twice?'


def norm(value):
    """Make a parsed YAML value comparable: a time becomes its ISO text."""
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%dT%H:%M:%SZ")
    if isinstance(value, dict):
        return {k: norm(v) for k, v in value.items()}
    if isinstance(value, list):
        return [norm(v) for v in value]
    return value


class LedgerCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ledger-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.run_dir = self.tmp / "run"
        self.run_dir.mkdir()

    def env(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("PLANNOTATOR", "LEDGER"))}
        # The shell of the test run may hold the id of its own session: no test reads it.
        env.pop("CLAUDE_CODE_SESSION_ID", None)
        env["HOME"] = str(self.home)
        env["GIT_CONFIG_GLOBAL"] = os.devnull
        env["GIT_CONFIG_SYSTEM"] = os.devnull
        return env

    def tool(self, *args, cwd=None):
        """Run the tool; return (exit code, stdout + stderr)."""
        result = subprocess.run(
            [sys.executable, str(LEDGER), *args],
            capture_output=True,
            text=True,
            cwd=cwd or self.tmp,
            env=self.env(),
        )
        return result.returncode, result.stdout + result.stderr

    @property
    def ledger(self):
        return self.run_dir / "questions.yaml"

    @property
    def hash_file(self):
        return self.run_dir / "questions.yaml.sha256"

    def init(self, idea="Upload retries are configurable"):
        return self.tool("init", "--run", str(self.run_dir), "--idea", idea)

    def check(self):
        return self.tool("check", "--run", str(self.run_dir))

    def load(self):
        return norm(yaml.safe_load(self.ledger.read_text()))

    def place(self, fixture, with_hash=True):
        """Copy a fixture ledger into the run folder, with a hash file made by the test."""
        shutil.copy(FIXTURES / fixture, self.ledger)
        if with_hash:
            digest = hashlib.sha256(self.ledger.read_bytes()).hexdigest()
            self.hash_file.write_text(digest + "\n")

    def snapshot(self, folder):
        return {p.name: p.read_bytes() for p in folder.iterdir() if p.is_file()}

    def git_repo(self):
        repo = self.tmp / "repo"
        repo.mkdir()
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run(git + ["init", "-q"], cwd=repo, env=self.env(), check=True)
        (repo / "a.txt").write_text("one\n")
        subprocess.run(git + ["add", "a.txt"], cwd=repo, env=self.env(), check=True)
        subprocess.run(git + ["commit", "-q", "-m", "first"], cwd=repo, env=self.env(), check=True)
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo, env=self.env(), capture_output=True, text=True, check=True
        ).stdout.strip()
        return repo, head


class TestCommandLine(LedgerCase):
    def test_check_passes_on_a_ledger_made_by_the_tool(self):
        # Scenario: The tool runs by its path
        code, out = self.init()
        self.assertEqual(code, 0, out)
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("sound", out.lower())

    def test_unknown_option_exits_2_names_it_and_changes_no_file(self):
        # Scenario: A wrong call
        code, out = self.tool("init", "--run", str(self.run_dir), "--idea", "x", "--bogus-option")
        self.assertEqual(code, 2, out)
        self.assertIn("--bogus-option", out)
        self.assertEqual(list(self.run_dir.iterdir()), [])

    def test_check_without_a_ledger_exits_2_and_names_the_file(self):
        # Scenario: No run folder
        code, out = self.check()
        self.assertEqual(code, 2, out)
        self.assertIn("questions.yaml", out)


class TestNewLedger(LedgerCase):
    def test_init_writes_ledger_and_hash_and_check_passes(self):
        # Scenario: A new ledger
        code, out = self.init("Retries")
        self.assertEqual(code, 0, out)
        self.assertTrue(self.ledger.is_file())
        self.assertTrue(self.hash_file.is_file())
        data = self.load()
        self.assertEqual(data["idea"], "Retries")
        self.assertEqual(data["idea_history"], [])
        self.assertEqual(data["claims"], [])
        self.assertEqual(data["entries"], [])
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_init_on_an_existing_ledger_exits_1_and_changes_nothing(self):
        # Scenario: A ledger exists; also Scenario: A write that fails
        self.assertEqual(self.init("first")[0], 0)
        before = self.snapshot(self.run_dir)
        code, out = self.init("second")
        self.assertEqual(code, 1, out)
        self.assertIn("questions.yaml", out)
        self.assertEqual(self.snapshot(self.run_dir), before)

    def test_value_with_colon_hash_and_quote_is_kept_word_for_word(self):
        # Scenario: A value with a colon and a quote (through init and claim add; ask is slice S2)
        code, out = self.init(TRICKY)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.load()["idea"], TRICKY)
        repo, _ = self.git_repo()
        code, out = self.tool(
            "claim", "add", "--run", str(self.run_dir), "--claim", TRICKY,
            "--mark", "true", "--source", 'a.txt:1 # "x": y', cwd=repo,
        )
        self.assertEqual(code, 0, out)
        claim = self.load()["claims"][0]
        self.assertEqual(claim["claim"], TRICKY)
        self.assertEqual(claim["source"], 'a.txt:1 # "x": y')
        self.assertEqual(self.check()[0], 0)


class TestClaimAdd(LedgerCase):
    def test_claim_add_writes_text_mark_source_and_commit(self):
        # Requirement: claim add (the claim write)
        self.assertEqual(self.init()[0], 0)
        repo, head = self.git_repo()
        code, out = self.tool(
            "claim", "add", "--run", str(self.run_dir), "--claim", "The count is a constant",
            "--mark", "true", "--source", "a.txt:1", cwd=repo,
        )
        self.assertEqual(code, 0, out)
        claim = self.load()["claims"][0]
        self.assertEqual(claim["claim"], "The count is a constant")
        self.assertIs(claim["mark"], True)
        self.assertEqual(claim["source"], "a.txt:1")
        self.assertGreaterEqual(len(claim["read_at"]), 7)
        self.assertTrue(head.startswith(str(claim["read_at"])), (claim["read_at"], head))
        self.assertEqual(self.check()[0], 0)

    def test_claim_add_keeps_the_open_mark_as_text(self):
        self.assertEqual(self.init()[0], 0)
        repo, _ = self.git_repo()
        code, out = self.tool(
            "claim", "add", "--run", str(self.run_dir), "--claim", "c",
            "--mark", "open", "--source", "a.txt:1", cwd=repo,
        )
        self.assertEqual(code, 0, out)
        self.assertEqual(self.load()["claims"][0]["mark"], "open")


class TestHashAndCheck(LedgerCase):
    def test_check_passes_on_a_strict_ledger_with_its_hash(self):
        # Scenario: The ledger is as the tool left it
        self.place("strict.yaml")
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_check_after_a_write_passes(self):
        # Scenario: The ledger is as the tool left it (after claim add)
        self.assertEqual(self.init()[0], 0)
        repo, _ = self.git_repo()
        self.assertEqual(
            self.tool("claim", "add", "--run", str(self.run_dir), "--claim", "c",
                      "--mark", "false", "--source", "a.txt:1", cwd=repo)[0], 0)
        self.assertEqual(self.check()[0], 0)

    def test_hand_edit_is_found(self):
        # Scenario: The ledger was edited by hand
        self.assertEqual(self.init("Retries are fine")[0], 0)
        text = self.ledger.read_text()
        self.assertIn("fine", text)
        self.ledger.write_text(text.replace("fine", "bad"))
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("changed outside the tool", out.lower())

    def test_missing_hash_file_is_named(self):
        # Scenario: The hash file is missing
        self.place("strict.yaml", with_hash=False)
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("questions.yaml.sha256", out)

    def test_duplicate_id_is_named(self):
        # Scenario: A duplicate id
        self.place("duplicate_id.yaml")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("dup", out)

    def test_replaced_entry_with_no_successor_is_named(self):
        # Scenario: A replaced entry with no successor
        self.place("replaced_no_successor.yaml")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("orphan", out)

    def test_another_type_names_the_entry_and_the_accepted_type(self):
        # Scenario: Another type
        self.place("other_type.yaml")
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("w1", out)
        self.assertIn("decision", out)


class TestOldForm(LedgerCase):
    def write_old(self, folder=None):
        folder = folder or self.run_dir
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copy(FIXTURES / "old_form.yaml", folder / "questions.yaml")

    def add_claim(self, folder=None):
        repo, _ = self.git_repo()
        return self.tool(
            "claim", "add", "--run", str(folder or self.run_dir), "--claim", "New fact",
            "--mark", "open", "--source", "a.txt:1", cwd=repo,
        )

    def test_rewrite_keeps_every_value_and_adds_type(self):
        # Scenario: An open ledger in the old form; also the type of Scenario: A new entry
        # (ask and choice come in slice S2; the rewrite adds type: decision to each entry)
        text = (FIXTURES / "old_form.yaml").read_text()
        original = norm(yaml.safe_load(text))
        # An option is a text value (skills/grilling/LEDGER.md, The form): the hand
        # writer meant `b: No` as the text "No", not as the YAML 1.1 boolean.
        raw = yaml.load(text, Loader=yaml.BaseLoader)
        for entry, raw_entry in zip(original["entries"], raw["entries"]):
            entry["options"] = raw_entry["options"]
        self.write_old()
        code, out = self.add_claim()
        self.assertEqual(code, 0, out)
        self.assertTrue(self.hash_file.is_file())
        after = self.load()
        self.assertEqual(after["idea"], original["idea"])
        self.assertEqual(after["idea_history"], original["idea_history"])
        self.assertEqual(after["claims"][: len(original["claims"])], original["claims"])
        self.assertEqual(after["claims"][-1]["claim"], "New fact")
        self.assertEqual(len(after["entries"]), len(original["entries"]))
        for new, old in zip(after["entries"], original["entries"]):
            self.assertEqual(new.pop("type"), "decision")
            if isinstance(new.get("answer"), dict):
                self.assertIn("why", new["answer"])
                new["answer"].pop("why")
            self.assertEqual(new, old)

    def test_rewrite_puts_every_text_value_in_double_quotes(self):
        # Scenario: An open ledger in the old form
        self.write_old()
        self.assertEqual(self.add_claim()[0], 0)
        text = self.ledger.read_text()
        keys = "idea|claim|source|read_at|question|reason|predicted_outcome|thoughts|text|evidence"
        pattern = re.compile(r"^\s*(?:-\s+)?(?:%s):\s+(.*?)\s*$" % keys, re.M)
        values = pattern.findall(text)
        self.assertTrue(values)
        for value in values:
            self.assertTrue(value == "null" or value.startswith('"'), value)
        for option in re.findall(r"^\s+[a-e]:\s+(.*?)\s*$", text, re.M):
            self.assertTrue(option.startswith('"'), option)
        self.assertNotIn(": '", text)
        self.assertEqual(self.load()["entries"][1]["question"], TRICKY)

    def write_old_with_choice_ids(self):
        self.write_old()
        text = self.ledger.read_text()
        for old, new in (("id: q1", "id: c1"), ("id: q2", "id: c2")):
            self.assertIn(old, text)
            text = text.replace(old, new, 1)
        self.ledger.write_text(text)

    def all_ids(self):
        data = yaml.safe_load(self.ledger.read_text())
        return [e["id"] for e in data["entries"]], [c.get("id") for c in data["claims"]]

    def test_claim_id_is_held_by_no_entry_of_an_old_ledger(self):
        # Requirement: The check finds a broken ledger (an id that stands twice)
        # Finding: a claim id clashes with a hand-written entry id c1
        self.write_old_with_choice_ids()
        code, out = self.add_claim()
        self.assertEqual(code, 0, out)
        entry_ids, claim_ids = self.all_ids()
        self.assertEqual(entry_ids[:2], ["c1", "c2"])
        new_id = claim_ids[-1]
        self.assertTrue(new_id)
        self.assertNotIn(new_id, entry_ids)
        self.assertNotIn(new_id, claim_ids[:-1])

    def test_two_claim_adds_on_an_old_ledger_give_ids_that_stand_once(self):
        # Requirement: A lint finds ledger ids in change files (each id stands for one thing)
        # Finding: claim ids differ from each other and from every entry id
        self.write_old_with_choice_ids()
        self.assertEqual(self.add_claim()[0], 0)
        repo = self.tmp / "repo"  # made by the first add_claim
        code, out = self.tool(
            "claim", "add", "--run", str(self.run_dir), "--claim", "Second fact",
            "--mark", "open", "--source", "a.txt:1", cwd=repo,
        )
        self.assertEqual(code, 0, out)
        entry_ids, claim_ids = self.all_ids()
        new_ids = claim_ids[-2:]
        self.assertEqual(len(set(new_ids)), 2, new_ids)
        for claim_id in new_ids:
            self.assertNotIn(claim_id, entry_ids)
        all_ids = entry_ids + claim_ids
        self.assertEqual(len(all_ids), len(set(all_ids)), all_ids)

    def test_rewritten_ledger_passes_check_with_a_warning_for_the_old_entry(self):
        # Scenario: An old entry with no prediction
        self.write_old()
        self.assertEqual(self.add_claim()[0], 0)
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("warning", out.lower())
        self.assertIn("q2", out)

    def test_archived_ledger_is_refused_and_unchanged(self):
        # Scenario: An archived ledger; also Scenario: A write that fails
        folder = self.tmp / "openspec" / "changes" / "archive" / "2026-01-01-old-change"
        self.write_old(folder)
        before = self.snapshot(folder)
        code, out = self.add_claim(folder)
        self.assertEqual(code, 1, out)
        self.assertIn("archive", out.lower())
        self.assertEqual(self.snapshot(folder), before)
        self.assertFalse((folder / "questions.yaml.sha256").exists())

    def test_init_in_an_archived_folder_is_refused(self):
        # Scenario: An archived ledger (the write command is init)
        folder = self.tmp / "openspec" / "changes" / "archive" / "2026-01-01-other"
        folder.mkdir(parents=True)
        code, out = self.tool("init", "--run", str(folder), "--idea", "x")
        self.assertEqual(code, 1, out)
        self.assertEqual(list(folder.iterdir()), [])


class DecisionCase(LedgerCase):
    """Helpers for the commands ask, choice and answer (slice S2)."""

    T_ASK = "2026-12-06T12:00:00Z"
    T_ANSWER = "2026-12-06T12:05:00Z"
    QUESTION = "Where does the retry count of the upload job live?"
    OPT_A = "A key in the service config, `upload.retries`"
    OPT_B = "A constant in the code"
    REASON = "The count is expected to change. My judgement, not researched."
    OUTCOME = "One slice, and no change to the public config schema"
    BACKGROUND = "The upload job retries a failed call. Today the count is fixed in the job."
    PROS = {"a": "The count changes with no new release", "b": "One place less to read"}
    CONS = {"a": "A new key that every deploy must set", "b": "Each change of the count is a release"}

    def setUp(self):
        super().setUp()
        self.now = self.T_ASK
        self.assertEqual(self.init()[0], 0)

    def env(self):
        env = super().env()
        env["LEDGER_NOW"] = self.now
        return env

    def args(self, command, defaults, **over):
        """Build a command line from option defaults; a value of None drops the option."""
        values = {**defaults, **over}
        out = [command, "--run", str(self.run_dir)]
        for key, value in values.items():
            if value is None or value is False:
                continue
            flag = "--" + key.replace("_", "-")
            if key in ("option", "pro", "con"):
                for letter, text in value.items():
                    out += [flag, "%s=%s" % (letter, text)]
            elif value is True:
                out.append(flag)
            else:
                out += [flag, str(value)]
        return out

    def ask(self, **over):
        defaults = dict(
            phase="idea", scope="program-design", question=self.QUESTION,
            option={"a": self.OPT_A, "b": self.OPT_B}, recommended="a", reason=self.REASON,
            predicted_answer="a", predicted_outcome=self.OUTCOME,
            background=self.BACKGROUND, pro=self.PROS, con=self.CONS, opened_by="idea",
        )
        return self.tool(*self.args("ask", defaults, **over))

    def choice(self, **over):
        defaults = dict(
            phase="idea", scope="program-design", question="Which file holds the parser?",
            option={"a": "parse.py", "b": "util.py"}, pick="a", reason="One concern per file.",
            predicted_outcome="One new test file", opened_by="idea",
            con={"b": "util.py mixes the parser with the helpers."},
        )
        return self.tool(*self.args("choice", defaults, **over))

    def answer(self, entry_id, **over):
        defaults = dict(id=entry_id, choice="b", by="owner", why="No new key before the service has users")
        return self.tool(*self.args("answer", defaults, **over))

    def entries(self):
        return self.load()["entries"]

    def asked_id(self, **over):
        code, out = self.ask(**over)
        self.assertEqual(code, 0, out)
        entry_id = self.entries()[-1]["id"]
        self.assertIn(entry_id, out)
        return entry_id

    def files(self):
        return (self.ledger.read_bytes(), self.hash_file.read_bytes())

    def assert_refused(self, code, out, *words):
        self.assertEqual(code, 1, out)
        for word in words:
            self.assertIn(word, out.lower())


class TestAskBackground(DecisionCase):
    STAKES = "The slice plan waits for this"
    STOPPED = "The plan gate"
    HOLDS_UP = "The test of the retry"

    def test_ask_records_the_background_and_a_pro_and_a_con_for_each_option(self):
        # Scenario: A question with its background
        code, out = self.ask()
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["background"], self.BACKGROUND)
        self.assertEqual(entry["pros"], self.PROS)
        self.assertEqual(entry["cons"], self.CONS)
        self.assertEqual(self.check()[0], 0)

    def test_ask_records_the_stakes_with_what_it_stops_and_holds_up(self):
        # Scenario: A question with its background (the stakes of a question that stops the run)
        code, out = self.ask(stakes=self.STAKES, stopped=self.STOPPED, holds_up=self.HOLDS_UP)
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(
            (entry["stakes"], entry["stopped"], entry["holds_up"]), (self.STAKES, self.STOPPED, self.HOLDS_UP))

    def test_the_chat_form_holds_the_background_and_the_pro_and_the_con_of_each_option(self):
        # Requirement: ask SHALL print the chat form with the background and the pro and the con
        code, out = self.ask()
        self.assertEqual(code, 0, out)
        for text in (self.BACKGROUND, *self.PROS.values(), *self.CONS.values()):
            self.assertIn(text, out)

    def test_a_question_with_no_background_is_refused_and_writes_nothing(self):
        # Scenario: A question with no background
        before = self.files()
        code, out = self.ask(background=None)
        self.assert_refused(code, out, "background")
        self.assertEqual(self.files(), before)

    def test_an_option_with_no_pro_is_refused_and_writes_nothing(self):
        # Requirement: ask SHALL refuse an option with no pro
        before = self.files()
        code, out = self.ask(pro={"a": self.PROS["a"]})
        self.assert_refused(code, out, "pro")
        self.assertEqual(self.files(), before)

    def test_an_option_with_no_con_is_refused_and_writes_nothing(self):
        # Requirement: ask SHALL refuse an option with no con
        before = self.files()
        code, out = self.ask(con={"b": self.CONS["b"]})
        self.assert_refused(code, out, "con")
        self.assertEqual(self.files(), before)

    def test_a_stop_or_a_hold_up_with_no_stakes_is_refused_and_writes_nothing(self):
        # Requirement: ask SHALL refuse a stop or a hold-up with no stakes
        for over in (dict(stopped=self.STOPPED), dict(holds_up=self.HOLDS_UP)):
            with self.subTest(over=over):
                before = self.files()
                code, out = self.ask(**over)
                self.assert_refused(code, out, "stakes")
                self.assertEqual(self.files(), before)


class TestEntryFromBeforeTheFields(LedgerCase):
    def test_the_check_passes_on_settled_entries_with_no_background(self):
        # Scenario: An entry from before the fields. Guard: the check of the old form holds today.
        self.place("strict.yaml")
        self.assertNotIn("background", self.ledger.read_text())
        code, out = self.check()
        self.assertEqual(code, 0, out)


class TestAsk(DecisionCase):
    def test_ask_writes_an_open_entry_with_both_predictions_and_the_clock_time(self):
        # Scenario: A question with both predictions
        code, out = self.ask()
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "open")
        self.assertEqual(entry["kind"], "question")
        self.assertEqual(entry["phase"], "idea")
        self.assertEqual(entry["scope"], "program-design")
        self.assertEqual(entry["question"], self.QUESTION)
        self.assertEqual(entry["options"], {"a": self.OPT_A, "b": self.OPT_B})
        self.assertEqual(list(entry["options"]), ["a", "b"])
        self.assertEqual(entry["recommended"], "a")
        self.assertEqual(entry["reason"], self.REASON)
        self.assertEqual(entry["predicted_answer"], "a")
        self.assertEqual(entry["predicted_outcome"], self.OUTCOME)
        self.assertEqual(entry["opened_by"], "idea")  # its parent (idea-stages-and-ledger S1)
        self.assertEqual(entry["asked"], self.T_ASK)
        self.assertIsNone(entry.get("answer"))
        self.assertEqual(self.check()[0], 0)

    def test_ask_prints_the_question_in_the_grilling_form_from_the_entry(self):
        # Scenario: A question with both predictions (the output); Requirement: written before shown
        code, out = self.ask()
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]  # the entry is in the ledger when the output holds the question
        self.assertEqual(entry["question"], self.QUESTION)
        self.assertIn(self.QUESTION, out)
        self.assertIn("**Options:**", out)
        positions = [out.index(text) for text in (self.OPT_A, self.OPT_B)]
        self.assertEqual(positions, sorted(positions))
        self.assertRegex(out, r"\*\*A\. .*\(recommended\)\*\*")
        self.assertNotRegex(out, r"\*\*B\. .*\(recommended\)\*\*")
        self.assertIn("**Recommendation: A.**", out)
        self.assertIn(self.REASON, out)

    def test_ask_inbox_format_prints_a_question_block_with_the_recommendation_last(self):
        # design.md, The Inbox: options in natural order, then `Recommended: <label>` on its own line
        code, out = self.ask(format="inbox")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.entries()), 1)
        lines = [line.rstrip() for line in out.splitlines() if line.strip()]
        self.assertTrue(lines[0].startswith(":::question"), lines[0])
        self.assertEqual(lines[-1], ":::")
        self.assertIn("Recommended: " + self.OPT_A, lines)
        self.assertIn("- [ ] " + self.OPT_A, lines)
        self.assertIn("- [ ] " + self.OPT_B, lines)
        self.assertLess(lines.index("- [ ] " + self.OPT_A), lines.index("- [ ] " + self.OPT_B))
        self.assertLess(lines.index("- [ ] " + self.OPT_B), lines.index("Recommended: " + self.OPT_A))
        self.assertIn(self.QUESTION, out)

    def test_ask_with_no_predicted_answer_is_refused_and_writes_nothing(self):
        # Scenario: A question with no prediction
        before = self.files()
        code, out = self.ask(predicted_answer=None)
        self.assert_refused(code, out)
        self.assertRegex(out.lower(), r"predicted[ _-]answer")
        self.assertNotIn(self.QUESTION, out)
        self.assertEqual(self.files(), before)
        self.assertEqual(self.entries(), [])

    def test_ask_with_no_predicted_outcome_is_refused_and_writes_nothing(self):
        # Requirement: refuse a question that lacks the predicted answer or the predicted outcome
        before = self.files()
        code, out = self.ask(predicted_outcome=None)
        self.assert_refused(code, out)
        self.assertRegex(out.lower(), r"predicted[ _-]outcome")
        self.assertNotIn(self.QUESTION, out)
        self.assertEqual(self.files(), before)

    def test_the_outcome_none_is_accepted(self):
        # Scenario: The outcome is none
        code, out = self.ask(predicted_outcome="none")
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["predicted_outcome"], "none")
        self.assertEqual(entry["predicted_answer"], "a")

    def test_a_replacing_entry_in_build_may_hold_no_prediction(self):
        # Scenario: A replacing entry in build
        old = self.asked_id()
        self.assertEqual(self.answer(old)[0], 0)
        code, out = self.ask(
            phase="build", replaces=old, predicted_answer=None, predicted_outcome=None,
            question="Where does the retry count live, now that the tests changed?",
        )
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["phase"], "build")
        self.assertEqual(entry["replaces"], old)
        self.assertIsNone(entry["predicted_answer"])
        self.assertIsNone(entry["predicted_outcome"])
        self.assertIn("predicted_answer", entry)
        self.assertIn("predicted_outcome", entry)

    def test_a_replacing_entry_in_idea_still_needs_its_predictions(self):
        # Requirement: only the phases build and verify MAY hold no prediction
        old = self.asked_id()
        before = self.files()
        code, out = self.ask(replaces=old, predicted_answer=None, predicted_outcome=None)
        self.assert_refused(code, out)
        self.assertRegex(out.lower(), r"predicted")
        self.assertEqual(self.files(), before)

    def test_a_question_with_a_colon_hash_and_quote_is_kept_word_for_word(self):
        # Scenario: A value with a colon and a quote (through ask)
        code, out = self.ask(
            question=TRICKY, reason=TRICKY, predicted_outcome=TRICKY, option={"a": TRICKY, "b": "x: y # z"},
        )
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["question"], TRICKY)
        self.assertEqual(entry["reason"], TRICKY)
        self.assertEqual(entry["predicted_outcome"], TRICKY)
        self.assertEqual(entry["options"], {"a": TRICKY, "b": "x: y # z"})
        self.assertEqual(self.check()[0], 0)

    def test_ask_and_choice_write_the_type_decision(self):
        # Scenario: A new entry (the type)
        self.assertEqual(self.ask()[0], 0)
        self.assertEqual(self.choice()[0], 0)
        entries = self.entries()
        self.assertEqual(len(entries), 2)
        self.assertEqual([e["type"] for e in entries], ["decision", "decision"])

    def test_ids_of_two_entries_differ(self):
        # Assumption: the tool makes the id; two entries never share one (check fails on a duplicate)
        self.assertEqual(self.ask()[0], 0)
        self.assertEqual(self.ask(question="Another question?")[0], 0)
        ids = [e["id"] for e in self.entries()]
        self.assertEqual(len(set(ids)), 2)
        self.assertEqual(self.check()[0], 0)


class TestAnswer(DecisionCase):
    def test_an_owner_answer_with_a_why_settles_the_entry(self):
        # Scenario: An owner answer with a why
        entry_id = self.asked_id()
        self.now = self.T_ANSWER
        code, out = self.answer(entry_id, choice="b", why="No new key before the service has users")
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled")
        answer = entry["answer"]
        self.assertEqual(answer["choice"], "b")
        self.assertEqual(answer["why"], "No new key before the service has users")
        self.assertEqual(answer["by"], "owner")
        self.assertEqual(answer["at"], self.T_ANSWER)
        self.assertEqual(entry["asked"], self.T_ASK)
        self.assertEqual(self.check()[0], 0)

    def test_the_recommendation_with_no_note_takes_the_marked_reason_as_the_why(self):
        # Scenario: The recommendation with no note
        entry_id = self.asked_id()
        code, out = self.answer(entry_id, choice="a", why=None, no_note=True)
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["answer"]["choice"], "a")
        self.assertEqual(entry["answer"]["why"], "recommendation: " + self.REASON)
        self.assertEqual(self.check()[0], 0)

    def test_the_recommendation_with_no_why_and_no_statement_of_no_note_is_refused(self):
        # Requirement: the agent says that the owner gave no note; with no such statement the why is missing
        entry_id = self.asked_id()
        before = self.files()
        code, out = self.answer(entry_id, choice="a", why=None)
        self.assert_refused(code, out, "why")
        self.assertEqual(self.files(), before)

    def test_another_option_with_no_why_is_refused_and_the_entry_stays_open(self):
        # Scenario: Another option with no why
        entry_id = self.asked_id()
        before = self.files()
        code, out = self.answer(entry_id, choice="b", why=None)
        self.assert_refused(code, out, "why")
        self.assertEqual(self.files(), before)
        self.assertEqual(self.entries()[-1]["status"], "open")
        self.assertIsNone(self.entries()[-1].get("answer"))

    def test_another_option_with_the_no_note_flag_is_still_refused(self):
        # Requirement: answer --by owner refuses any other owner answer with no why
        entry_id = self.asked_id()
        before = self.files()
        code, out = self.answer(entry_id, choice="b", why=None, no_note=True)
        self.assert_refused(code, out, "why")
        self.assertEqual(self.files(), before)

    def test_a_second_answer_is_refused_and_changes_nothing(self):
        # Scenario: A second answer
        entry_id = self.asked_id()
        self.assertEqual(self.answer(entry_id, choice="b", why="first")[0], 0)
        before = self.files()
        self.now = self.T_ANSWER
        code, out = self.answer(entry_id, choice="a", why="second")
        self.assert_refused(code, out, "settled")
        self.assertEqual(self.files(), before)
        self.assertEqual(self.entries()[-1]["answer"]["why"], "first")

    def test_the_owner_answers_in_words_with_the_choice_other(self):
        # Scenario: The owner answers in words
        entry_id = self.asked_id()
        words = 'Neither: use the "env" var # for now'
        code, out = self.answer(entry_id, choice="other", text=words, why="The service has one operator")
        self.assertEqual(code, 0, out)
        answer = self.entries()[-1]["answer"]
        self.assertEqual(answer["choice"], "other")
        self.assertEqual(answer["text"], words)
        self.assertEqual(answer["why"], "The service has one operator")
        self.assertEqual(self.entries()[-1]["status"], "settled")
        self.assertEqual(self.check()[0], 0)

    def test_a_delegated_answer_may_hold_no_why(self):
        # Requirement: An answer with --by delegated MAY hold no why
        entry_id = self.asked_id()
        code, out = self.answer(entry_id, choice="a", by="delegated", why=None)
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["answer"]["by"], "delegated")
        self.assertIsNone(entry["answer"]["why"])
        self.assertEqual(self.check()[0], 0)


class TestChoice(DecisionCase):
    def test_a_choice_of_the_agent_is_a_settled_entry_with_no_predicted_answer(self):
        # Scenario: A choice of the agent
        code, out = self.choice()
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["kind"], "choice")
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["options"], {"a": "parse.py", "b": "util.py"})
        self.assertEqual(entry["recommended"], "a")
        self.assertEqual(entry["answer"]["choice"], "a")
        self.assertEqual(entry["answer"]["by"], "agent")
        self.assertEqual(entry["answer"]["at"], self.T_ASK)
        self.assertIsNone(entry["predicted_answer"])
        self.assertIn("predicted_answer", entry)
        self.assertEqual(entry["predicted_outcome"], "One new test file")
        self.assertEqual(self.check()[0], 0)

    def test_a_choice_with_no_predicted_outcome_is_refused_and_writes_nothing(self):
        # Requirement: choice SHALL require the predicted outcome
        before = self.files()
        code, out = self.choice(predicted_outcome=None)
        self.assert_refused(code, out)
        self.assertRegex(out.lower(), r"predicted[ _-]outcome")
        self.assertEqual(self.files(), before)

    def test_a_choice_by_rule_with_no_rule_file_is_refused_and_writes_nothing(self):
        # Scenario: A choice by a rule with no rule file
        before = self.files()
        code, out = self.choice(by="rule")
        self.assert_refused(code, out, "rule")
        self.assertEqual(self.files(), before)
        self.assertEqual(self.entries(), [])

    def test_a_choice_by_rule_with_a_rule_file_holds_the_file(self):
        # Requirement: with --by rule the tool requires the file that holds the rule
        code, out = self.choice(by="rule", rule="AGENTS.md", option={"a": "parse.py"}, con=None)
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["answer"]["by"], "rule")
        self.assertEqual(entry["answer"]["rule"], "AGENTS.md")
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(self.check()[0], 0)


def answer_block(text, entry_id):
    """The serialised lines of the `answer:` key of one entry, cut from the ledger text."""
    lines = text.splitlines()
    pattern = r'\s*(- )?id: "?%s"?\s*$' % re.escape(entry_id)
    start = next(i for i, l in enumerate(lines) if re.match(pattern, l))
    for i in range(start, len(lines)):
        m = re.match(r"(\s*)answer:", lines[i])
        if m:
            block = [lines[i]]
            for l in lines[i + 1:]:
                if l.strip() and len(l) - len(l.lstrip()) <= len(m.group(1)):
                    break
                block.append(l)
            return "\n".join(block)
    raise AssertionError("no answer block for %s" % entry_id)


class TestReplaceAndDrop(DecisionCase):
    NEW_Q = "Where does the retry count live, now that the tests changed?"

    def settled(self):
        old = self.asked_id()
        self.assertEqual(self.answer(old)[0], 0)
        return old

    def replace(self, old, **over):
        defaults = dict(
            id=old, phase="build", scope="program-design", question=self.NEW_Q,
            option={"a": self.OPT_A, "b": self.OPT_B}, recommended="a", reason=self.REASON,
            choice="a", by="owner", why="The owner moved the count into the config",
        )
        return self.tool(*self.args("replace", defaults, **over))

    def drop(self, entry_id):
        return self.tool("drop", "--run", str(self.run_dir), "--id", entry_id)

    def entry(self, entry_id):
        return next(e for e in self.entries() if e["id"] == entry_id)

    # Scenario: An answer is replaced
    def test_replace_marks_the_old_entry_replaced_and_links_the_new_one(self):
        old = self.settled()
        old_entry = self.entry(old)
        self.now = self.T_ANSWER
        code, out = self.replace(old)
        self.assertEqual(code, 0, out)
        entries = self.entries()
        self.assertEqual(len(entries), 2)
        new = entries[-1]
        self.assertNotEqual(new["id"], old)
        self.assertIn(new["id"], out)
        self.assertEqual(new["replaces"], old)
        self.assertEqual(self.entry(old)["status"], "replaced")
        self.assertEqual(new["question"], self.NEW_Q)
        self.assertEqual(new["phase"], "build")
        self.assertEqual(new["status"], "settled")
        self.assertEqual(new["answer"]["choice"], "a")
        self.assertEqual(new["answer"]["why"], "The owner moved the count into the config")
        self.assertEqual(new["answer"]["by"], "owner")
        self.assertIsNone(new["predicted_answer"])
        self.assertIsNone(new["predicted_outcome"])
        # every other field of the old entry stays as it was
        self.assertEqual({**self.entry(old), "status": "settled"}, old_entry)

    # Done when: the old answer is left byte for byte
    def test_replace_leaves_the_old_answer_byte_for_byte(self):
        old = self.settled()
        before_text = self.ledger.read_text()
        before_answer = self.entry(old)["answer"]
        before_block = answer_block(before_text, old)
        self.now = self.T_ANSWER
        self.assertEqual(self.replace(old)[0], 0)
        self.assertEqual(self.entry(old)["answer"], before_answer)
        self.assertEqual(answer_block(self.ledger.read_text(), old), before_block)

    # Done when: check passes on the result
    def test_check_passes_after_a_replace(self):
        old = self.settled()
        self.now = self.T_ANSWER
        self.assertEqual(self.replace(old)[0], 0)
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_replace_with_no_answer_leaves_the_new_entry_open_and_the_old_one_replaced(self):
        old = self.settled()
        self.now = self.T_ANSWER
        code, out = self.replace(
            old, phase="idea", choice=None, by=None, why=None,
            predicted_answer="b", predicted_outcome=self.OUTCOME,
        )
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]
        self.assertEqual(new["status"], "open")
        self.assertEqual(new["replaces"], old)
        self.assertEqual(self.entry(old)["status"], "replaced")
        self.assertEqual(self.check()[0], 0)

    def test_replace_in_idea_with_no_predictions_is_refused_and_changes_nothing(self):
        old = self.settled()
        before = self.files()
        code, out = self.replace(old, phase="idea", predicted_answer=None, predicted_outcome=None)
        self.assert_refused(code, out, "predicted")
        self.assertEqual(self.files(), before)

    def test_replace_of_an_unknown_id_is_refused_and_changes_nothing(self):
        self.settled()
        before = self.files()
        code, out = self.replace("q999")
        self.assert_refused(code, out, "q999")
        self.assertEqual(self.files(), before)

    def test_replace_of_an_open_entry_is_refused_and_changes_nothing(self):
        # an answer is replaced: an open entry holds no answer to replace
        old = self.asked_id()
        before = self.files()
        code, out = self.replace(old)
        self.assert_refused(code, out, "open")
        self.assertEqual(self.files(), before)
        self.assertEqual(self.entry(old)["status"], "open")

    # Scenario: A question is dropped
    def test_drop_of_an_open_entry_sets_the_status_dropped(self):
        entry_id = self.asked_id()
        code, out = self.drop(entry_id)
        self.assertEqual(code, 0, out)
        self.assertIn("dropped", out.lower())
        entry = self.entry(entry_id)
        self.assertEqual(entry["status"], "dropped")
        self.assertIsNone(entry["answer"])
        self.assertEqual(len(self.entries()), 1)
        self.assertEqual(self.check()[0], 0)

    def test_drop_changes_no_other_entry(self):
        keep = self.asked_id()
        other = self.asked_id(question="Which file holds the parser?")
        before_keep = self.entry(keep)
        self.assertEqual(self.drop(other)[0], 0)
        self.assertEqual(self.entry(keep), before_keep)
        self.assertEqual(len(self.entries()), 2)

    # Scenario: A drop of a settled entry
    def test_drop_of_a_settled_entry_exits_1_names_its_status_and_changes_nothing(self):
        entry_id = self.settled()
        before = self.files()
        before_answer = self.entry(entry_id)["answer"]
        code, out = self.drop(entry_id)
        self.assert_refused(code, out, "settled")
        self.assertEqual(self.files(), before)
        self.assertEqual(self.entry(entry_id)["status"], "settled")
        self.assertEqual(self.entry(entry_id)["answer"], before_answer)
        self.assertEqual(self.check()[0], 0)

    def test_drop_of_a_replaced_entry_exits_1_and_changes_nothing(self):
        old = self.settled()
        self.now = self.T_ANSWER
        self.assertEqual(self.replace(old)[0], 0)
        before = self.files()
        code, out = self.drop(old)
        self.assert_refused(code, out, "replaced")
        self.assertEqual(self.files(), before)

    def test_drop_of_a_dropped_entry_exits_1_and_changes_nothing(self):
        entry_id = self.asked_id()
        self.assertEqual(self.drop(entry_id)[0], 0)
        before = self.files()
        code, out = self.drop(entry_id)
        self.assert_refused(code, out, "dropped")
        self.assertEqual(self.files(), before)

    def test_drop_of_an_unknown_id_exits_1_names_it_and_changes_nothing(self):
        self.asked_id()
        before = self.files()
        code, out = self.drop("q999")
        self.assert_refused(code, out, "q999")
        self.assertEqual(self.files(), before)


class ClaimsCase(LedgerCase):
    """A temp run folder and a temp git repo; claims are written by `claim add`."""

    def git(self, repo, *args):
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
            cwd=repo, env=self.env(), check=True, capture_output=True,
        )

    def add(self, repo, text, source, mark="true"):
        code, out = self.tool(
            "claim", "add", "--run", str(self.run_dir), "--claim", text,
            "--mark", mark, "--source", source, cwd=repo,
        )
        self.assertEqual(code, 0, out)

    def claims_check(self, repo):
        return self.tool("claims", "check", "--run", str(self.run_dir), cwd=repo)

    def update(self, repo, index, mark, source):
        return self.tool(
            "claim", "update", "--run", str(self.run_dir), "--index", str(index),
            "--mark", mark, "--source", source, cwd=repo,
        )

    def setUp(self):
        super().setUp()
        self.assertEqual(self.init()[0], 0)
        self.repo, self.head = self.git_repo()


class TestClaimsCheck(ClaimsCase):
    def test_unchanged_tracked_file_lists_no_claim(self):
        # Scenario: A tracked file is unchanged
        self.add(self.repo, "Alpha fact", "a.txt:1")
        code, out = self.claims_check(self.repo)
        self.assertEqual(code, 0, out)
        self.assertNotIn("Alpha fact", out)

    def test_changed_tracked_file_exits_1_and_lists_the_claim(self):
        # Scenario: A tracked file changed
        self.add(self.repo, "Alpha fact", "a.txt:1")
        (self.repo / "a.txt").write_text("two\n")
        code, out = self.claims_check(self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("Alpha fact", out)

    def test_file_changed_by_a_later_commit_lists_the_claim(self):
        # Scenario: A tracked file changed (the change is committed after read_at)
        self.add(self.repo, "Alpha fact", "a.txt:1")
        (self.repo / "a.txt").write_text("two\n")
        self.git(self.repo, "commit", "-q", "-am", "second")
        code, out = self.claims_check(self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("Alpha fact", out)

    def test_only_the_changed_claim_is_listed(self):
        # Scenario: A tracked file changed (a second, unchanged claim stays out)
        (self.repo / "b.txt").write_text("b\n")
        self.git(self.repo, "add", "b.txt")
        self.git(self.repo, "commit", "-q", "-m", "b")
        self.add(self.repo, "Alpha fact", "a.txt:1")
        self.add(self.repo, "Beta fact", "b.txt:1")
        (self.repo / "a.txt").write_text("two\n")
        code, out = self.claims_check(self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("Alpha fact", out)
        self.assertNotIn("Beta fact", out)

    def test_untracked_source_is_listed_at_every_run(self):
        # Scenario: An untracked source
        (self.repo / "u.txt").write_text("u\n")
        self.add(self.repo, "Untracked fact", "u.txt:1")
        for _ in range(2):
            code, out = self.claims_check(self.repo)
            self.assertEqual(code, 1, out)
            self.assertIn("Untracked fact", out)

    def test_unknown_read_at_lists_the_claim(self):
        # Scenario: A commit that the repo does not hold
        self.add(self.repo, "Alpha fact", "a.txt:1")
        text = self.ledger.read_text()
        read_at = self.load()["claims"][0]["read_at"]
        self.assertIn(str(read_at), text)
        self.ledger.write_text(text.replace(str(read_at), "deadbee", 1))
        if self.hash_file.exists():
            self.hash_file.write_text(hashlib.sha256(self.ledger.read_bytes()).hexdigest() + "\n")
        code, out = self.claims_check(self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("Alpha fact", out)

    def test_side_step_folder_claim_keeps_its_mark_and_is_not_listed(self):
        # Requirement: Claims are checked with git (a side step keeps its mark)
        (self.repo / "side").mkdir()
        (self.repo / "side" / "note.txt").write_text("n\n")
        self.git(self.repo, "add", "side")
        self.git(self.repo, "commit", "-q", "-m", "side")
        self.add(self.repo, "Side fact", "side", mark="false")
        (self.repo / "side" / "note.txt").write_text("changed\n")
        code, out = self.claims_check(self.repo)
        self.assertEqual(code, 0, out)
        self.assertNotIn("Side fact", out)
        self.assertIs(self.load()["claims"][0]["mark"], False)

    def test_side_step_folder_relative_to_the_run_folder_keeps_its_mark(self):
        # Requirement: Claims are checked with git (a side step keeps its mark)
        # Finding: the folder is written relative to the run folder (skills/grilling/RUN.md),
        # the run folder is outside the repo, and the folder exists only inside the run folder.
        folder = self.run_dir / "evidence" / "01-retry-backoff"
        folder.mkdir(parents=True)
        (folder / "note.txt").write_text("n\n")
        self.assertFalse((self.repo / "evidence").exists())
        self.add(self.repo, "Side fact", "evidence/01-retry-backoff", mark="false")
        code, out = self.claims_check(self.repo)
        self.assertEqual(code, 0, out)
        self.assertNotIn("Side fact", out)
        self.assertIs(self.load()["claims"][0]["mark"], False)

    def test_claims_check_leaves_the_ledger_unchanged(self):
        # Requirement: Claims are checked with git (a check only lists)
        self.add(self.repo, "Alpha fact", "a.txt:1")
        (self.repo / "a.txt").write_text("two\n")
        before = self.snapshot(self.run_dir)
        code, out = self.claims_check(self.repo)
        self.assertEqual(code, 1, out)
        self.assertIn("Alpha fact", out)
        self.assertEqual(self.snapshot(self.run_dir), before)


class TestClaimUpdate(ClaimsCase):
    def test_changed_mark_is_reported_with_old_and_new_mark(self):
        # Scenario: The mark changes
        self.add(self.repo, "Alpha fact", "a.txt:1", mark="true")
        code, out = self.update(self.repo, 1, "false", "a.txt:2")
        self.assertEqual(code, 0, out)
        self.assertIn("Alpha fact", out)
        self.assertIn("true", out)
        self.assertIn("false", out)

    def test_update_records_the_new_lookup(self):
        # Requirement: Claims are written with git facts (claim update)
        self.add(self.repo, "Alpha fact", "a.txt:1", mark="true")
        (self.repo / "a.txt").write_text("two\n")
        self.git(self.repo, "commit", "-q", "-am", "second")
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=self.repo, env=self.env(), capture_output=True, text=True, check=True
        ).stdout.strip()
        code, out = self.update(self.repo, 1, "false", "a.txt:5")
        self.assertEqual(code, 0, out)
        claim = self.load()["claims"][0]
        self.assertIs(claim["mark"], False)
        self.assertEqual(claim["source"], "a.txt:5")
        self.assertEqual(claim["claim"], "Alpha fact")
        self.assertTrue(head.startswith(str(claim["read_at"])), (claim["read_at"], head))
        self.assertEqual(self.check()[0], 0)
        self.assertEqual(self.claims_check(self.repo)[0], 0)

    def test_update_touches_only_the_named_claim(self):
        self.add(self.repo, "Alpha fact", "a.txt:1")
        self.add(self.repo, "Beta fact", "a.txt:1")
        before = self.load()["claims"][1]
        self.assertEqual(self.update(self.repo, 1, "open", "a.txt:3")[0], 0)
        claims = self.load()["claims"]
        self.assertEqual(claims[1], before)
        self.assertEqual(claims[0]["mark"], "open")

    def test_update_with_an_unknown_index_exits_1_and_changes_nothing(self):
        self.add(self.repo, "Alpha fact", "a.txt:1")
        before = self.snapshot(self.run_dir)
        code, out = self.update(self.repo, 7, "false", "a.txt:2")
        self.assertEqual(code, 1, out)
        self.assertIn("7", out)
        self.assertEqual(self.snapshot(self.run_dir), before)


NOW = "2026-12-06T12:00:00Z"
LATER = "2026-12-06T13:30:00Z"


class TestEvent(LedgerCase):
    @property
    def run_yaml(self):
        return self.run_dir / "run.yaml"

    def env(self):
        env = super().env()
        env["LEDGER_NOW"] = self.now
        return env

    def setUp(self):
        super().setUp()
        self.now = NOW

    def event(self, step, kind, note=None, name=None):
        args = ["event", "--run", str(self.run_dir), "--step", step, "--event", kind]
        if note is not None:
            args += ["--note", note]
        if name is not None:
            args += ["--name", name]
        return self.tool(*args)

    def data(self):
        return norm(yaml.safe_load(self.run_yaml.read_text()))

    def test_first_event_creates_run_yaml_with_name_time_and_one_event(self):
        # Scenario: A step starts
        code, out = self.event("idea", "started", name="upload-retries")
        self.assertEqual(code, 0, out)
        self.assertEqual(
            self.data(),
            {
                "name": "upload-retries",
                "created": NOW,
                "events": [
                    {"at": NOW, "step": "idea", "event": "started", "note": None, "session": None}
                ],
            },
        )

    def test_name_defaults_to_the_run_folder_name(self):
        # Scenario: A step starts (the name)
        code, out = self.event("idea", "started")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.data()["name"], "run")

    def test_run_yaml_has_the_run_form_and_no_hash_file(self):
        # Done when: run.yaml has the form of RUN.md
        self.assertEqual(self.event("idea", "started", name="upload-retries")[0], 0)
        text = self.run_yaml.read_text()
        self.assertIn('name: "upload-retries"\n', text)
        self.assertIn("note: null", text)
        keys = [line.split(":")[0] for line in text.splitlines() if re.match(r"[a-z]", line)]
        self.assertEqual(keys, ["name", "created", "events"])
        self.assertEqual([p.name for p in self.run_dir.iterdir()], ["run.yaml"])

    def test_stopped_with_no_note_exits_1_and_creates_no_file(self):
        # Scenario: A step stops without a note (no run.yaml yet)
        code, out = self.event("build", "stopped")
        self.assertEqual(code, 1, out)
        self.assertIn("note", out.lower())
        self.assertFalse(self.run_yaml.exists())

    def test_stopped_with_no_note_leaves_run_yaml_byte_for_byte(self):
        # Scenario: A step stops without a note
        self.assertEqual(self.event("idea", "started", name="x")[0], 0)
        before = self.run_yaml.read_bytes()
        self.now = LATER
        code, out = self.event("idea", "stopped")
        self.assertEqual(code, 1, out)
        self.assertIn("note", out.lower())
        self.assertEqual(self.run_yaml.read_bytes(), before)

    def test_stopped_with_an_empty_note_is_refused(self):
        # Scenario: A step stops without a note (empty note)
        self.assertEqual(self.event("idea", "started", name="x")[0], 0)
        before = self.run_yaml.read_bytes()
        code, out = self.event("idea", "stopped", note="")
        self.assertEqual(code, 1, out)
        self.assertIn("note", out.lower())
        self.assertEqual(self.run_yaml.read_bytes(), before)

    def test_stopped_with_a_note_is_appended(self):
        # Scenario: A step stops (with its note)
        self.assertEqual(self.event("idea", "started", name="x")[0], 0)
        code, out = self.event("idea", "stopped", note="the plan gate waits for the owner")
        self.assertEqual(code, 0, out)
        last = self.data()["events"][-1]
        self.assertEqual(last["event"], "stopped")
        self.assertEqual(last["note"], "the plan gate waits for the owner")

    def test_second_event_keeps_the_first_and_comes_last(self):
        # Scenario: The events stay
        self.assertEqual(self.event("idea", "started", name="x")[0], 0)
        first_bytes = self.run_yaml.read_bytes()
        first = self.data()["events"][0]
        self.now = LATER
        code, out = self.event("idea", "ended")
        self.assertEqual(code, 0, out)
        data = self.data()
        self.assertEqual(data["events"][0], first)
        self.assertEqual(
            data["events"][1],
            {"at": LATER, "step": "idea", "event": "ended", "note": None, "session": None},
        )
        self.assertEqual(len(data["events"]), 2)
        self.assertEqual(data["created"], NOW)
        self.assertEqual(data["name"], "x")
        # earlier text stays as it was: the old file is a prefix of the new one
        self.assertTrue(self.run_yaml.read_bytes().startswith(first_bytes))

    def test_events_append_in_order_and_run_yaml_parses_after_each_call(self):
        # Done when: appends in order, parses after each call
        calls = [
            ("idea", "started", None),
            ("idea", "stopped", "waits for question q1"),
            ("idea", "started", None),
            ("idea", "ended", None),
            ("build", "started", None),
        ]
        for n, (step, kind, note) in enumerate(calls, 1):
            code, out = self.event(step, kind, note=note, name="x")
            self.assertEqual(code, 0, out)
            events = self.data()["events"]
            self.assertEqual(len(events), n)
        self.assertEqual(
            [(e["step"], e["event"], e["note"]) for e in events], calls
        )

    def test_name_option_does_not_rename_an_existing_run(self):
        # Scenario: The events stay (name is fixed)
        self.assertEqual(self.event("idea", "started", name="first")[0], 0)
        self.assertEqual(self.event("idea", "ended", name="other")[0], 0)
        self.assertEqual(self.data()["name"], "first")

    def test_note_with_colon_hash_and_quote_is_kept_word_for_word(self):
        # Scenario: A step stops with a note (quoting)
        self.assertEqual(self.event("verify", "started", name="x")[0], 0)
        code, out = self.event("verify", "stopped", note=TRICKY)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.data()["events"][-1]["note"], TRICKY)
        self.assertIn('note: "', self.run_yaml.read_text())

    def test_unknown_step_exits_2_and_names_it(self):
        # Scenario: A wrong call
        code, out = self.event("bogusstep", "started")
        self.assertEqual(code, 2, out)
        self.assertIn("bogusstep", out)
        self.assertFalse(self.run_yaml.exists())

    def test_unknown_event_exits_2_and_names_it(self):
        # Scenario: A wrong call
        code, out = self.event("idea", "bogusevent")
        self.assertEqual(code, 2, out)
        self.assertIn("bogusevent", out)
        self.assertFalse(self.run_yaml.exists())


SESSION = "3f2b8c1e-7a4d-4e2b-9c1f-0d5e6a7b8c9d"

# A run file in the form the tool wrote before the session field, written by hand.
OLD_RUN = (
    'name: "upload-retries"\n'
    "created: 2026-12-06T12:00:00Z\n"
    "events:\n"
    "  - at: 2026-12-06T12:00:00Z\n"
    "    step: explore\n"
    "    event: started\n"
    "    note: null\n"
    "  - at: 2026-12-06T12:30:00Z\n"
    "    step: explore\n"
    "    event: stopped\n"
    '    note: "waits for question q1"\n'
)
OLD_EVENTS = [
    {"at": NOW, "step": "explore", "event": "started", "note": None},
    {"at": "2026-12-06T12:30:00Z", "step": "explore", "event": "stopped", "note": "waits for question q1"},
]


class TestEventSession(LedgerCase):
    """Slice S1 of compaction-hooks: `event` names the session that wrote it.

    Each test sets CLAUDE_CODE_SESSION_ID in the environment of the command, or removes it
    (self.session is None), and never reads it from the environment of the test run.
    Expected values come from the spec (ledger-tool, An event names the session that wrote it)
    and design.md (session is the last key of the event, its value in double quotes, an empty
    variable gives null).
    """

    def setUp(self):
        super().setUp()
        self.session = None

    @property
    def run_yaml(self):
        return self.run_dir / "run.yaml"

    def env(self):
        env = super().env()
        env["LEDGER_NOW"] = LATER
        if self.session is not None:
            env["CLAUDE_CODE_SESSION_ID"] = self.session
        return env

    def event(self, step, kind, note=None):
        args = ["event", "--run", str(self.run_dir), "--step", step, "--event", kind, "--name", "x"]
        if note is not None:
            args += ["--note", note]
        return self.tool(*args)

    def data(self):
        return norm(yaml.safe_load(self.run_yaml.read_text()))

    def old_run(self):
        self.run_yaml.write_text(OLD_RUN, encoding="utf-8")

    def test_an_event_holds_the_id_of_its_session(self):
        # Scenario: An event names its session
        self.session = SESSION
        code, out = self.event("idea", "started")
        self.assertEqual(code, 0, out)
        self.assertEqual(
            self.data()["events"],
            [{"at": LATER, "step": "idea", "event": "started", "note": None, "session": SESSION}],
        )

    def test_the_session_is_the_last_key_of_the_event_in_double_quotes(self):
        # Scenario: An event names its session (the form of design.md)
        self.session = SESSION
        self.assertEqual(self.event("idea", "started")[0], 0)
        lines = self.run_yaml.read_text().splitlines()
        self.assertEqual(lines[-1], '    session: "%s"' % SESSION)
        self.assertEqual(lines[-2], "    note: null")

    def test_with_no_session_variable_the_event_holds_session_null(self):
        # Scenario: No session is known (the variable is not set)
        code, out = self.event("idea", "started")
        self.assertEqual(code, 0, out)
        self.assertEqual(
            self.data()["events"],
            [{"at": LATER, "step": "idea", "event": "started", "note": None, "session": None}],
        )
        self.assertEqual(self.run_yaml.read_text().splitlines()[-1], "    session: null")

    def test_an_empty_session_variable_gives_session_null(self):
        # Scenario: No session is known (the variable is empty)
        self.session = ""
        code, out = self.event("idea", "started")
        self.assertEqual(code, 0, out)
        event = self.data()["events"][-1]
        self.assertIn("session", event)
        self.assertIsNone(event["session"])

    def test_an_event_on_a_run_file_from_before_the_session_field_keeps_the_earlier_events(self):
        # Scenario: A run file from before the session field
        self.old_run()
        self.session = SESSION
        code, out = self.event("idea", "started")
        self.assertEqual(code, 0, out)
        self.assertTrue(self.run_yaml.read_text().startswith(OLD_RUN))
        data = self.data()
        self.assertEqual(data["events"][:2], OLD_EVENTS)
        self.assertEqual(
            data["events"][2],
            {"at": LATER, "step": "idea", "event": "started", "note": None, "session": SESSION},
        )
        self.assertEqual(len(data["events"]), 3)

    def test_rename_works_on_a_run_file_from_before_the_session_field(self):
        # Scenario: A run file from before the session field (rename still works); guard
        self.old_run()
        code, out = self.tool("rename", "--run", str(self.run_dir), "--name", "retries")
        self.assertEqual(code, 0, out)
        data = self.data()
        self.assertEqual(data["name"], "retries")
        self.assertEqual(data["events"], OLD_EVENTS)

    def test_autonomy_set_works_on_a_run_file_from_before_the_session_field(self):
        # Scenario: A run file from before the session field (autonomy set still works); guard
        self.old_run()
        code, out = self.tool(
            "autonomy", "set", "--run", str(self.run_dir), "--value", "run", "--source", "owner"
        )
        self.assertEqual(code, 0, out)
        data = self.data()
        self.assertEqual(data["autonomy"], {"value": "run", "source": "owner"})
        self.assertEqual(data["events"], OLD_EVENTS)

    def test_rename_and_autonomy_set_work_after_an_event_with_a_session_on_that_file(self):
        # Scenario: A run file from before the session field (the file after the new event)
        self.old_run()
        self.session = SESSION
        self.assertEqual(self.event("idea", "started")[0], 0)
        code, out = self.tool("rename", "--run", str(self.run_dir), "--name", "retries")
        self.assertEqual(code, 0, out)
        code, out = self.tool(
            "autonomy", "set", "--run", str(self.run_dir), "--value", "run", "--source", "owner"
        )
        self.assertEqual(code, 0, out)
        data = self.data()
        self.assertEqual(data["name"], "retries")
        self.assertEqual(data["autonomy"], {"value": "run", "source": "owner"})
        self.assertEqual(
            data["events"],
            OLD_EVENTS
            + [{"at": LATER, "step": "idea", "event": "started", "note": None, "session": SESSION}],
        )


class FieldCase(DecisionCase):
    """Helpers for the fields thoughts, evidence and leads_to (slice S10)."""

    THOUGHTS = 'The owner wants no new key before users exist: "retry" # twice?'
    EVIDENCE = "evidence/01-retry-backoff"

    def fields(self, **over):
        return {"thoughts": self.THOUGHTS, "evidence": self.EVIDENCE, "leads_to": "adr", **over}

    def assert_fields(self, entry, thoughts, evidence, leads_to):
        self.assertEqual(entry["thoughts"], thoughts)
        self.assertEqual(entry["evidence"], evidence)
        self.assertEqual(entry["leads_to"], leads_to)

    def assert_lists_the_values(self, out):
        # the refusal of a value outside the set says which values are allowed
        for value in ("adr", "glossary", "guide", "idea", "none", "rule"):
            self.assertIn(value, out)

    def assert_no_such_fields(self, entry):
        self.assert_fields(entry, None, None, "none")


class TestAnswerFields(FieldCase):
    def test_an_owner_answer_holds_why_thoughts_evidence_and_leads_to_after_check(self):
        # Done when: an owner answer with a why, thoughts, an evidence folder and leads_to adr
        entry_id = self.asked_id()
        self.now = self.T_ANSWER
        code, out = self.answer(entry_id, **self.fields())
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["answer"]["why"], "No new key before the service has users")
        self.assertEqual(entry["answer"]["by"], "owner")
        self.assert_fields(entry, self.THOUGHTS, self.EVIDENCE, "adr")
        self.assertEqual(self.check()[0], 0, self.check()[1])

    def test_an_answer_with_no_such_options_leaves_the_defaults(self):
        # guard: the defaults exist before S10 and stay
        entry_id = self.asked_id()
        self.assertEqual(self.answer(entry_id)[0], 0)
        self.assert_no_such_fields(self.entries()[-1])

    def test_each_value_of_leads_to_but_rule_is_written(self):
        # the value rule has tests of its own in TestLeadsToRule
        for value in ("adr", "glossary", "guide", "idea", "none"):
            with self.subTest(leads_to=value):
                entry_id = self.asked_id()
                code, out = self.answer(entry_id, leads_to=value)
                self.assertEqual(code, 0, out)
                self.assertEqual(self.entries()[-1]["leads_to"], value)
                self.assertEqual(self.check()[0], 0)

    def test_a_value_of_leads_to_outside_its_values_exits_2_names_it_and_changes_nothing(self):
        entry_id = self.asked_id()
        before = self.files()
        code, out = self.answer(entry_id, leads_to="bogusdoc")
        self.assertEqual(code, 2, out)
        self.assertIn("bogusdoc", out)
        self.assert_lists_the_values(out)
        self.assertEqual(self.files(), before)
        self.assertEqual(self.entries()[-1]["status"], "open")

    def test_an_absolute_evidence_path_is_refused(self):
        entry_id = self.asked_id()
        before = self.files()
        code, out = self.answer(entry_id, evidence="/etc/evidence/01-x")
        self.assert_refused(code, out, "evidence")
        self.assertEqual(self.files(), before)

    def test_a_refused_answer_leaves_the_files_the_same_when_it_carries_the_fields(self):
        # Requirement: another option with no why is refused, with or without the new options
        entry_id = self.asked_id()
        before = self.files()
        code, out = self.answer(entry_id, choice="b", why=None, **self.fields())
        self.assert_refused(code, out, "why")
        self.assertEqual(self.files(), before)

    def test_a_second_answer_with_the_fields_is_refused_and_keeps_the_first_fields(self):
        entry_id = self.asked_id()
        self.assertEqual(self.answer(entry_id, **self.fields())[0], 0)
        before = self.files()
        code, out = self.answer(entry_id, thoughts="other", evidence="evidence/02-y", leads_to="guide")
        self.assert_refused(code, out, "settled")
        self.assertEqual(self.files(), before)
        self.assert_fields(self.entries()[-1], self.THOUGHTS, self.EVIDENCE, "adr")

    def test_a_delegated_answer_takes_the_fields_too(self):
        entry_id = self.asked_id()
        code, out = self.answer(entry_id, by="delegated", why=None, **self.fields(leads_to="glossary"))
        self.assertEqual(code, 0, out)
        self.assert_fields(self.entries()[-1], self.THOUGHTS, self.EVIDENCE, "glossary")
        self.assertEqual(self.check()[0], 0)

    def test_the_fields_of_another_entry_stay(self):
        first = self.asked_id()
        self.assertEqual(self.answer(first, **self.fields())[0], 0)
        second = self.asked_id(question="Where does the timeout live?")
        self.assertEqual(self.answer(second, thoughts="Second.", leads_to="guide")[0], 0)
        entries = self.entries()
        self.assert_fields(entries[0], self.THOUGHTS, self.EVIDENCE, "adr")
        self.assert_fields(entries[1], "Second.", None, "guide")


class TestChoiceFields(FieldCase):
    def test_a_choice_holds_thoughts_evidence_and_leads_to(self):
        code, out = self.choice(**self.fields(leads_to="guide"))
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["kind"], "choice")
        self.assert_fields(entry, self.THOUGHTS, self.EVIDENCE, "guide")
        self.assertEqual(self.check()[0], 0)

    def test_a_choice_with_no_such_options_leaves_the_defaults(self):
        # guard: the defaults exist before S10 and stay
        self.assertEqual(self.choice()[0], 0)
        self.assert_no_such_fields(self.entries()[-1])

    def test_a_choice_with_a_wrong_leads_to_exits_2_and_writes_nothing(self):
        before = self.files()
        code, out = self.choice(leads_to="bogusdoc")
        self.assertEqual(code, 2, out)
        self.assertIn("bogusdoc", out)
        self.assert_lists_the_values(out)
        self.assertEqual(self.files(), before)
        self.assertEqual(self.entries(), [])

    def test_a_choice_with_an_absolute_evidence_is_refused(self):
        before = self.files()
        code, out = self.choice(evidence="/tmp/evidence/01-x")
        self.assert_refused(code, out, "evidence")
        self.assertEqual(self.files(), before)


class TestReplaceWithFields(FieldCase):
    NEW_Q = "Where does the retry count live, now that the tests changed?"

    def setUp(self):
        super().setUp()
        self.old = self.asked_id()
        self.assertEqual(self.answer(self.old)[0], 0)
        self.now = self.T_ANSWER

    def replace(self, old, **over):
        defaults = dict(
            id=old, phase="build", scope="program-design", question=self.NEW_Q,
            option={"a": self.OPT_A, "b": self.OPT_B}, recommended="a", reason=self.REASON,
            choice="a", by="owner", why="The owner moved the count into the config",
        )
        return self.tool(*self.args("replace", defaults, **over))

    def entry(self, entry_id):
        return next(e for e in self.entries() if e["id"] == entry_id)

    def test_the_new_entry_holds_the_fields_and_the_old_entry_stays(self):
        old_before = self.entry(self.old)
        code, out = self.replace(
            self.old, thoughts=self.THOUGHTS, evidence=self.EVIDENCE, leads_to="adr"
        )
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]
        self.assertEqual(new["thoughts"], self.THOUGHTS)
        self.assertEqual(new["evidence"], self.EVIDENCE)
        self.assertEqual(new["leads_to"], "adr")
        old_after = self.entry(self.old)
        self.assertEqual(old_after["status"], "replaced")
        for key in ("thoughts", "evidence", "leads_to", "answer"):
            self.assertEqual(old_after[key], old_before[key])
        self.assertEqual(self.check()[0], 0)

    def test_replace_with_no_such_options_leaves_the_defaults(self):
        # guard: the defaults exist before S10 and stay
        self.assertEqual(self.replace(self.old)[0], 0)
        new = self.entries()[-1]
        self.assertEqual((new["thoughts"], new["evidence"], new["leads_to"]), (None, None, "none"))

    def test_replace_with_a_wrong_leads_to_exits_2_and_changes_nothing(self):
        before = self.files()
        code, out = self.replace(self.old, leads_to="bogusdoc")
        self.assertEqual(code, 2, out)
        self.assertIn("bogusdoc", out)
        self.assert_lists_the_values(out)
        self.assertEqual(self.files(), before)

    def test_the_fields_with_no_choice_are_a_refusal_that_names_choice(self):
        before = self.files()
        code, out = self.replace(self.old, choice=None, by=None, why=None, thoughts=self.THOUGHTS)
        self.assert_refused(code, out, "choice")
        self.assertEqual(self.files(), before)

    def test_a_refused_replace_with_the_fields_changes_nothing(self):
        # the old entry is open here, so replace is refused
        open_id = self.asked_id(question="Another open question?")
        before = self.files()
        code, out = self.replace(open_id, thoughts=self.THOUGHTS, leads_to="adr")
        self.assert_refused(code, out, "settled")
        self.assertEqual(self.files(), before)


class TestLeadsToRule(FieldCase):
    """Scenario: An answer that became a rule (ledger-tool, requirement An answer writes its
    thoughts, evidence and outcome document), slice S6."""

    replace = TestReplaceWithFields.replace
    NEW_Q = TestReplaceWithFields.NEW_Q

    def test_an_owner_answer_with_leads_to_rule_holds_rule_and_check_exits_0(self):
        # Done when: `check` exits 0 on a ledger whose entry holds `leads_to: rule`
        entry_id = self.asked_id()
        code, out = self.answer(entry_id, leads_to="rule")
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["answer"]["by"], "owner")
        self.assertEqual(entry["leads_to"], "rule")
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_an_owner_answer_with_thoughts_evidence_and_leads_to_rule_holds_the_three(self):
        entry_id = self.asked_id()
        code, out = self.answer(entry_id, **self.fields(leads_to="rule"))
        self.assertEqual(code, 0, out)
        self.assert_fields(self.entries()[-1], self.THOUGHTS, self.EVIDENCE, "rule")
        self.assertEqual(self.check()[0], 0, self.check()[1])

    def test_a_choice_with_leads_to_rule_holds_rule(self):
        code, out = self.choice(leads_to="rule")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entries()[-1]["leads_to"], "rule")
        self.assertEqual(self.check()[0], 0, self.check()[1])

    def test_a_replace_with_leads_to_rule_holds_rule(self):
        old = self.asked_id()
        self.assertEqual(self.answer(old)[0], 0)
        code, out = self.replace(old, leads_to="rule")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entries()[-1]["leads_to"], "rule")
        self.assertEqual(self.check()[0], 0, self.check()[1])

    def test_check_exits_0_on_a_ledger_written_with_leads_to_rule(self):
        # Done when: `check` reads `leads_to: rule` as an allowed value, apart from the write
        entry_id = self.asked_id()
        self.assertEqual(self.answer(entry_id, leads_to="adr")[0], 0)
        text = self.ledger.read_text()
        self.assertEqual(text.count('leads_to: "adr"'), 1, text)
        self.ledger.write_text(text.replace('leads_to: "adr"', 'leads_to: "rule"'))
        digest = hashlib.sha256(self.ledger.read_bytes()).hexdigest()
        self.hash_file.write_text(digest + "\n")
        self.assertEqual(self.entries()[-1]["leads_to"], "rule")
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_a_wrong_value_of_leads_to_names_rule_among_the_allowed_values(self):
        entry_id = self.asked_id()
        code, out = self.answer(entry_id, leads_to="bogusdoc")
        self.assertEqual(code, 2, out)
        allowed = re.search(r"choose from ([^)]*)\)", out)
        self.assertIsNotNone(allowed, out)
        self.assertRegex(allowed.group(1), r"\brule\b")


class TestIdeaCommand(LedgerCase):
    def idea(self, text):
        return self.tool("idea", "--run", str(self.run_dir), "--text", text)

    def setUp(self):
        super().setUp()
        self.assertEqual(self.init(idea="Upload retries are configurable")[0], 0)

    def test_the_old_wording_moves_last_to_idea_history_and_the_new_one_is_the_idea(self):
        # Done when: the idea command leaves the old wording last in idea_history
        code, out = self.idea("Uploads retry with a backoff")
        self.assertEqual(code, 0, out)
        data = self.load()
        self.assertEqual(data["idea"], "Uploads retry with a backoff")
        self.assertEqual(data["idea_history"], ["Upload retries are configurable"])
        self.assertEqual(self.check()[0], 0, self.check()[1])

    def test_a_second_change_keeps_the_history_oldest_first(self):
        self.assertEqual(self.idea("Second wording")[0], 0)
        self.assertEqual(self.idea("Third wording")[0], 0)
        data = self.load()
        self.assertEqual(data["idea"], "Third wording")
        self.assertEqual(data["idea_history"], ["Upload retries are configurable", "Second wording"])

    def test_a_text_with_quotes_and_a_hash_is_kept_word_for_word(self):
        self.assertEqual(self.idea(TRICKY)[0], 0)
        self.assertEqual(self.idea("Next")[0], 0)
        data = self.load()
        self.assertEqual(data["idea_history"][-1], TRICKY)
        self.assertEqual(self.check()[0], 0)

    def test_claims_and_entries_stay_as_they_were(self):
        repo, _ = self.git_repo()
        code, out = self.tool(
            "claim", "add", "--run", str(self.run_dir), "--claim", "A fact", "--mark", "open",
            "--source", "a.txt", cwd=repo,
        )
        self.assertEqual(code, 0, out)
        before = self.load()
        self.assertEqual(self.idea("New wording")[0], 0)
        after = self.load()
        self.assertEqual(after["claims"], before["claims"])
        self.assertEqual(after["entries"], before["entries"])

    def test_an_empty_text_is_refused_and_changes_nothing(self):
        before = (self.ledger.read_bytes(), self.hash_file.read_bytes())
        code, out = self.idea("")
        self.assertEqual(code, 1, out)
        self.assertIn("text", out.lower())
        self.assertEqual((self.ledger.read_bytes(), self.hash_file.read_bytes()), before)


class TestRenameCommand(LedgerCase):
    @property
    def run_yaml(self):
        return self.run_dir / "run.yaml"

    def env(self):
        env = super().env()
        env["LEDGER_NOW"] = NOW
        return env

    def event(self, step, kind, note=None):
        args = ["event", "--run", str(self.run_dir), "--step", step, "--event", kind, "--name", "retries"]
        if note is not None:
            args += ["--note", note]
        return self.tool(*args)

    def rename(self, name):
        return self.tool("rename", "--run", str(self.run_dir), "--name", name)

    def data(self):
        return norm(yaml.safe_load(self.run_yaml.read_text()))

    def started(self):
        self.assertEqual(self.event("idea", "started")[0], 0)
        self.assertEqual(self.event("idea", "stopped", note="waits for q1")[0], 0)
        self.assertEqual(self.event("idea", "started")[0], 0)

    def test_rename_sets_name_and_keeps_created_and_every_event(self):
        # Done when: the rename command sets name in run.yaml and keeps every event
        self.started()
        before = self.data()
        code, out = self.rename("upload-retries")
        self.assertEqual(code, 0, out)
        after = self.data()
        self.assertEqual(after["name"], "upload-retries")
        self.assertEqual(after["created"], before["created"])
        self.assertEqual(after["events"], before["events"])
        self.assertEqual(len(after["events"]), 3)

    def test_rename_keeps_the_form_of_run_yaml(self):
        self.started()
        self.assertEqual(self.rename("upload-retries")[0], 0)
        text = self.run_yaml.read_text()
        self.assertIn('name: "upload-retries"\n', text)
        keys = [line.split(":")[0] for line in text.splitlines() if re.match(r"[a-z]", line)]
        self.assertEqual(keys, ["name", "created", "events"])
        self.assertEqual([p.name for p in self.run_dir.iterdir()], ["run.yaml"])

    def test_a_later_event_still_appends_after_a_rename(self):
        self.started()
        self.assertEqual(self.rename("upload-retries")[0], 0)
        self.assertEqual(self.event("idea", "ended")[0], 0)
        data = self.data()
        self.assertEqual(data["name"], "upload-retries")
        self.assertEqual(len(data["events"]), 4)

    def test_a_name_with_a_colon_a_hash_and_quotes_is_kept_word_for_word(self):
        self.started()
        self.assertEqual(self.rename(TRICKY)[0], 0)
        self.assertEqual(self.data()["name"], TRICKY)

    def test_rename_with_no_run_yaml_exits_2_names_it_and_creates_no_file(self):
        code, out = self.rename("upload-retries")
        self.assertEqual(code, 2, out)
        self.assertIn("run.yaml", out)
        self.assertFalse(self.run_yaml.exists())

    def test_an_empty_name_is_refused_and_changes_nothing(self):
        self.started()
        before = self.run_yaml.read_bytes()
        code, out = self.rename("")
        self.assertEqual(code, 1, out)
        self.assertIn("name", out.lower())
        self.assertEqual(self.run_yaml.read_bytes(), before)


class LintCase(DecisionCase):
    """The run folder is used as a change folder: it holds the ledger, and the change files."""

    def write(self, relative, text):
        path = self.run_dir / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def lint(self):
        return self.tool("lint", str(self.run_dir))

    def with_entry_and_claim(self):
        self.assertEqual(self.ask()[0], 0)  # entry q1
        repo, _ = self.git_repo()
        code, out = self.tool(
            "claim", "add", "--run", str(self.run_dir), "--claim", "A fact",
            "--mark", "true", "--source", "a.txt:1", cwd=repo,
        )
        self.assertEqual(code, 0, out)


class TestClaimId(LintCase):
    def test_claim_add_writes_an_id_as_the_first_key(self):
        # Contract: a claim has an id c<N>, first key
        repo, _ = self.git_repo()
        for text in ("one", "two"):
            code, out = self.tool(
                "claim", "add", "--run", str(self.run_dir), "--claim", text,
                "--mark", "true", "--source", "a.txt:1", cwd=repo,
            )
            self.assertEqual(code, 0, out)
        claims = yaml.safe_load(self.ledger.read_text())["claims"]
        self.assertEqual([c.get("id") for c in claims], ["c1", "c2"])
        self.assertEqual(list(claims[0])[0], "id")
        self.assertEqual(self.check()[0], 0)

    def test_claim_update_keeps_the_id_and_the_index_address(self):
        repo, _ = self.git_repo()
        code, out = self.tool(
            "claim", "add", "--run", str(self.run_dir), "--claim", "one",
            "--mark", "open", "--source", "a.txt:1", cwd=repo,
        )
        self.assertEqual(code, 0, out)
        code, out = self.tool(
            "claim", "update", "--run", str(self.run_dir), "--index", "1",
            "--mark", "true", "--source", "a.txt:1", cwd=repo,
        )
        self.assertEqual(code, 0, out)
        claim = self.load()["claims"][0]
        self.assertEqual(claim.get("id"), "c1")
        self.assertIs(claim["mark"], True)
        self.assertEqual(self.tool("claims", "check", "--run", str(self.run_dir), cwd=repo)[0], 0)


class TestLint(LintCase):
    def test_clean_change_folder_exits_0(self):
        # Scenario: A clean change folder
        self.with_entry_and_claim()
        self.write("proposal.md", "# Proposal\nPlain words only.\n")
        self.write("design.md", "# Design\n### Retry count\nIt lives in the config.\n")
        self.write("tasks.md", "## 1. Slice\n- [ ] 1.1 Do it\n")
        self.write("specs/x/spec.md", "### Requirement: R\nThe tool SHALL work.\n")
        code, out = self.lint()
        self.assertEqual(code, 0, out)

    def test_id_in_design_exits_1_and_names_file_and_line(self):
        # Scenario: An id in a change file
        self.with_entry_and_claim()
        self.write("design.md", "# Design\n\nAs decided in q1, the count is a key.\n")
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"design\.md:3\b")
        self.assertIn("q1", out)

    def test_claim_id_in_a_spec_exits_1_and_names_file_and_line(self):
        # Scenario: A claim id in a change file
        self.with_entry_and_claim()
        self.write("specs/ledger-tool/spec.md", "### Requirement: R\nThe fact c1 holds.\n")
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"specs/ledger-tool/spec\.md:2\b")
        self.assertIn("c1", out)

    def test_no_ledger_exits_2_and_names_the_file(self):
        # Scenario: A change folder with no ledger
        empty = self.tmp / "empty"
        empty.mkdir()
        self.write("design.md", "# Design\n")
        code, out = self.tool("lint", str(empty))
        self.assertEqual(code, 2, out)
        self.assertIn("questions.yaml", out)

    def test_each_hit_in_each_read_file_is_listed(self):
        self.with_entry_and_claim()
        self.write("proposal.md", "ok\nq1 here\n")
        self.write("tasks.md", "ok\nok\n(c1)\n")
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"proposal\.md:2\b")
        self.assertRegex(out, r"tasks\.md:3\b")

    def test_only_a_whole_word_is_a_hit(self):
        self.with_entry_and_claim()
        self.write("design.md", "q10 faq1 q1x c10 xc1 are words.\n")
        code, out = self.lint()
        self.assertEqual(code, 0, out)

    def test_ids_in_the_ledger_evidence_and_other_files_are_no_hit(self):
        self.with_entry_and_claim()
        self.assertIn("q1", self.ledger.read_text())
        self.write("evidence/run1/note.md", "q1 and c1 live here\n")
        self.write("specs/x/notes.md", "q1 in a file that is not a spec\n")
        self.write("README.md", "q1\n")
        code, out = self.lint()
        self.assertEqual(code, 0, out)

    def test_a_claim_with_no_id_gives_no_id(self):
        # An old ledger: claims have no id key; the text "c1" is no hit
        self.ledger.write_text(
            "idea: x\nidea_history: []\nclaims:\n- claim: A fact\n  mark: true\n"
            "  source: a.txt:1\n  read_at: abc1234\nentries: []\n"
        )
        self.write("design.md", "c1 and q1 are plain words here.\n")
        code, out = self.lint()
        self.assertEqual(code, 0, out)

    def test_lint_writes_nothing(self):
        self.with_entry_and_claim()
        self.write("design.md", "q1\n")
        before = self.snapshot(self.run_dir)
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assertEqual(self.snapshot(self.run_dir), before)


def repo_file_text(autonomy=None):
    """A repo file of the new form (config-form): the version, the block `global` and the block
    `repo` with its required switches, with `global.autonomy` when `autonomy` is given."""
    text = "version: 1\nglobal:\n  plannotator: on\n"
    if autonomy is not None:
        text += "  autonomy: %s\n" % autonomy
    return text + ("repo:\n  specs: on\n  side_steps: on\n"
                   "  gates:\n    plan: on\n    result: on\n")


def workspace_file_text(autonomy=None):
    """A workspace file of the new form (config-form), with `global.autonomy` when `autonomy` is
    given."""
    text = "version: 1\nglobal:\n  plannotator: on\n"
    if autonomy is not None:
        text += "  autonomy: %s\n" % autonomy
    return text + "workspace: {}\n"


class TestAutonomy(LedgerCase):
    """Slice S6 of run-ladder: `autonomy set` and `autonomy show` on a temp run folder and a temp repo.

    Assumptions (the design leaves the form open; the code writer follows them):
    - `autonomy set --run <folder> --value <v> --source owner|thread`; `--value` takes no argparse
      choices: a value other than step and run is a refusal (exit 1, the output names `step` and
      `run`, no traceback), not a wrong call.
    - `autonomy show --run <folder> [--root <dir>]`; the checkout is `--root`, else the current
      directory. The tests pass the repo as the current directory.
    - The first word of the output of `show` is the value. The place is named in the rest of the
      output: `default` (the default of the flow), `run.yaml` with `owner` or `thread`, `i2c.yaml`
      (with `chief` where the default is chief).
    - The run file exists (made by `event`) when `set` runs; the key `autonomy` has `value` and
      `source`, and stands before `events`, so `events` stays the last key.

    Slice S4 of config-form: `autonomy show` reads `global.autonomy`, first in the workspace file
    and then in the repo file. The repo file of each test has the new form (`version: 1`, the
    block `global` and the block `repo` with its switches). The repo is `<tmp>/repo`, so the
    folder above the main checkout is `<tmp>`, and the workspace file is `<tmp>/i2c.yaml`.
    Assumptions of S4 (the spec leaves the form of the line open; the code writer follows them):
    - The first word is still the value.
    - A value from the workspace file names the path of that file. The tests accept the path
      as written or resolved.
    - A value from the repo file names `i2c.yaml` and not the path of the file above.
    - A file above that holds the block `repo` is not read, and its path is not named.
    """

    def setUp(self):
        super().setUp()
        self.repo, _ = self.git_repo()
        code, out = self.tool(
            "event", "--run", str(self.run_dir), "--step", "idea", "--event", "started"
        )
        self.assertEqual(code, 0, out)

    @property
    def run_yaml(self):
        return self.run_dir / "run.yaml"

    @property
    def above(self):
        """The i2c.yaml in the folder above the main checkout."""
        return self.tmp / "i2c.yaml"

    def config(self, text):
        (self.repo / "i2c.yaml").write_text(text, encoding="utf-8")

    def repo_file(self, autonomy=None):
        """A repo file of the new form, with `global.autonomy` when `autonomy` is given."""
        self.config(repo_file_text(autonomy))

    def workspace_file(self, autonomy=None):
        """A workspace file above the repo, with `global.autonomy` when `autonomy` is given."""
        self.above.write_text(workspace_file_text(autonomy), encoding="utf-8")

    def names_path(self, out, path):
        return str(path) in out or str(path.resolve()) in out

    def set(self, value, source="owner"):
        return self.tool(
            "autonomy", "set", "--run", str(self.run_dir), "--value", value, "--source", source,
            cwd=self.repo,
        )

    def show(self):
        return self.tool("autonomy", "show", "--run", str(self.run_dir), cwd=self.repo)

    def first_word(self, out):
        return out.split()[0] if out.split() else ""

    def test_no_value_anywhere_prints_step_as_the_default_of_the_flow(self):
        # Scenario: No value anywhere (a repo file of the new form with no global.autonomy, and
        # no workspace file)
        self.repo_file()
        code, out = self.show()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.first_word(out), "step")
        self.assertIn("default", out.lower())

    def test_no_value_anywhere_also_holds_with_no_i2c_yaml(self):
        # Scenario: No value anywhere (a repo with no i2c.yaml at all)
        code, out = self.show()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.first_word(out), "step")

    def test_no_value_anywhere_also_holds_with_a_workspace_file_that_states_no_autonomy(self):
        # Scenario: No value anywhere (the workspace file leaves global.autonomy out)
        self.repo_file()
        self.workspace_file()
        code, out = self.show()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.first_word(out), "step")
        self.assertIn("default", out.lower())

    def test_the_default_of_the_project_prints_run_and_names_i2c_yaml(self):
        # Scenario: The default of the project
        self.repo_file("run")
        code, out = self.show()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.first_word(out), "run")
        self.assertIn("i2c.yaml", out)

    def test_the_run_file_wins_over_the_default_of_the_project(self):
        # Scenario: Both places hold a value
        self.repo_file("run")
        code, out = self.set("step", "owner")
        self.assertEqual(code, 0, out)
        code, out = self.show()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.first_word(out), "step")
        self.assertIn("run.yaml", out)
        self.assertIn("owner", out)

    def test_the_run_file_wins_over_the_workspace_file(self):
        # Requirement Where the value of a run comes from: the run file comes before the
        # workspace file
        self.repo_file("run")
        self.workspace_file("run")
        code, out = self.set("step", "owner")
        self.assertEqual(code, 0, out)
        code, out = self.show()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.first_word(out), "step")
        self.assertIn("run.yaml", out)
        self.assertIn("owner", out)

    def test_a_run_started_as_a_new_inbox_thread_holds_run_with_source_thread(self):
        # Scenario: A run started as a new Inbox thread
        self.repo_file()
        code, out = self.set("run", "thread")
        self.assertEqual(code, 0, out)
        autonomy = yaml.safe_load(self.run_yaml.read_text())["autonomy"]
        self.assertEqual(autonomy, {"value": "run", "source": "thread"})
        code, out = self.show()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.first_word(out), "run")
        self.assertIn("thread", out)

    def test_a_default_of_chief_prints_run_and_names_chief_in_i2c_yaml(self):
        # Scenario: A default of chief; and A run in a repo at chief, at the print command
        self.repo_file("chief")
        code, out = self.show()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.first_word(out), "run")
        self.assertIn("chief", out)
        self.assertIn("i2c.yaml", out)

    def test_the_workspace_file_states_a_value_prints_run_and_names_the_workspace_file(self):
        # Scenario: The workspace file states a value; Done when of slice S4
        self.repo_file("step")
        self.workspace_file("run")
        code, out = self.show()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.first_word(out), "run")
        self.assertTrue(self.names_path(out, self.above),
                        "the output does not name the workspace file %s:\n%s" % (self.above, out))

    def test_a_workspace_file_that_states_no_autonomy_leaves_the_value_of_the_repo(self):
        # Requirement Where the value of a run comes from: with no global.autonomy in the
        # workspace file, the default of the project holds
        self.repo_file("run")
        self.workspace_file()
        code, out = self.show()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.first_word(out), "run")
        self.assertIn("i2c.yaml", out)
        self.assertFalse(self.names_path(out, self.above),
                         "the output names the workspace file, which states no autonomy:\n%s" % out)

    def test_chief_in_the_workspace_file_reads_as_run_and_names_the_workspace_file(self):
        # Requirement Where the value of a run comes from: in both files chief is read as run
        self.repo_file("step")
        self.workspace_file("chief")
        code, out = self.show()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.first_word(out), "run")
        self.assertIn("chief", out)
        self.assertTrue(self.names_path(out, self.above),
                        "the output does not name the workspace file %s:\n%s" % (self.above, out))

    def test_a_file_above_that_holds_the_block_repo_does_not_count(self):
        # Design: a file above that holds the block repo is another repo; its global.autonomy
        # does not count, and the repo file gives the value
        self.repo_file("step")
        self.above.write_text(repo_file_text("run"), encoding="utf-8")
        code, out = self.show()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.first_word(out), "step")
        self.assertIn("i2c.yaml", out)
        self.assertFalse(self.names_path(out, self.above),
                         "the output names the file above, which is another repo:\n%s" % out)

    def test_from_a_linked_worktree_the_workspace_file_above_the_main_checkout_counts(self):
        # Scenario: The workspace file states a value, run from a linked worktree. The folder
        # above the linked worktree holds no i2c.yaml; the folder above the main checkout does.
        main = self.tmp / "ws" / "main"
        main.mkdir(parents=True)
        (main / "i2c.yaml").write_text(repo_file_text("step"), encoding="utf-8")
        workspace = self.tmp / "ws" / "i2c.yaml"
        workspace.write_text(workspace_file_text("run"), encoding="utf-8")
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@localhost"]
        subprocess.run(git + ["init", "-q"], cwd=main, env=self.env(), check=True)
        subprocess.run(git + ["add", "i2c.yaml"], cwd=main, env=self.env(), check=True)
        subprocess.run(git + ["commit", "-q", "-m", "first"], cwd=main, env=self.env(), check=True)
        linked = self.tmp / "elsewhere" / "linked"
        linked.parent.mkdir()
        subprocess.run(git + ["worktree", "add", "-q", "--detach", str(linked)], cwd=main,
                       env=self.env(), check=True)
        code, out = self.tool("autonomy", "show", "--run", str(self.run_dir), cwd=linked)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.first_word(out), "run")
        self.assertTrue(self.names_path(out, workspace),
                        "the output does not name the workspace file %s:\n%s" % (workspace, out))

    def test_a_value_that_is_none_of_the_values_is_refused_and_the_file_stays(self):
        # Scenario: A value that is none of the values
        before = self.run_yaml.read_bytes()
        code, out = self.set("chief")
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertIn("step", out)
        self.assertIn("run", out)
        self.assertEqual(self.run_yaml.read_bytes(), before)

    def test_a_refused_value_leaves_a_value_that_the_file_held(self):
        # Scenario: A value that is none of the values (the file held a value)
        self.assertEqual(self.set("run")[0], 0)
        before = self.run_yaml.read_bytes()
        code, out = self.set("chief")
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertEqual(self.run_yaml.read_bytes(), before)

    def test_the_value_is_changed_and_every_event_stays(self):
        # Scenario: The value is changed
        self.assertEqual(self.set("run", "owner")[0], 0)
        events = norm(yaml.safe_load(self.run_yaml.read_text()))["events"]
        code, out = self.set("step", "owner")
        self.assertEqual(code, 0, out)
        data = norm(yaml.safe_load(self.run_yaml.read_text()))
        self.assertEqual(data["autonomy"], {"value": "step", "source": "owner"})
        self.assertEqual(data["events"], events)

    def test_autonomy_stands_before_events_so_that_events_stays_last(self):
        # Design: the key autonomy stands before events
        self.assertEqual(self.set("run", "owner")[0], 0)
        keys = list(yaml.safe_load(self.run_yaml.read_text()))
        self.assertEqual(keys[-1], "events")
        self.assertLess(keys.index("autonomy"), keys.index("events"))
        code, out = self.tool(
            "event", "--run", str(self.run_dir), "--step", "idea", "--event", "ended"
        )
        self.assertEqual(code, 0, out)
        data = yaml.safe_load(self.run_yaml.read_text())
        self.assertEqual(data["autonomy"], {"value": "run", "source": "owner"})
        self.assertEqual(len(data["events"]), 2)


# ---------------------------------------------------------------------------
# merge-explore-propose, slice S1: the step and the phase idea, the old values that still read,
# and the command settled. The expected values come from the ledger-tool delta of that change.

OLD_PHASES = ("explore", "propose")

OLD_RUN_YAML = (
    'name: "upload-retries"\n'
    "created: 2026-11-27T09:00:00Z\n"
    "events:\n"
    "  - at: 2026-11-27T09:00:00Z\n"
    "    step: explore\n"
    "    event: started\n"
    "    note: null\n"
    "  - at: 2026-11-27T10:00:00Z\n"
    "    step: explore\n"
    "    event: ended\n"
    "    note: null\n"
    "  - at: 2026-11-27T10:05:00Z\n"
    "    step: propose\n"
    "    event: started\n"
    "    note: null\n"
    "  - at: 2026-11-27T11:00:00Z\n"
    "    step: propose\n"
    "    event: stopped\n"
    '    note: "The plan gate waits for the owner"\n'
)
OLD_RUN_EVENTS = [
    {"at": "2026-11-27T09:00:00Z", "step": "explore", "event": "started", "note": None},
    {"at": "2026-11-27T10:00:00Z", "step": "explore", "event": "ended", "note": None},
    {"at": "2026-11-27T10:05:00Z", "step": "propose", "event": "started", "note": None},
    {"at": "2026-11-27T11:00:00Z", "step": "propose", "event": "stopped",
     "note": "The plan gate waits for the owner"},
]


def ledger_entry(entry_id, phase, status, **over):
    """An entry in the form of the tool; settled and replaced entries hold an owner answer."""
    entry = {
        "id": entry_id, "type": "decision", "phase": phase, "scope": "flow", "kind": "question",
        "status": status, "opened_by": None, "replaces": None, "asked": "2026-11-27T09:58:00Z",
        "question": "Is %s fine?" % entry_id, "options": {"a": "Yes", "b": "No"},
        "recommended": "a", "reason": "It is simple.", "predicted_answer": "a",
        "predicted_outcome": "none", "answer": None, "thoughts": None, "evidence": None,
        "leads_to": "none", "observed": None,
    }
    if status in ("settled", "replaced"):
        entry["answer"] = {
            "choice": "b", "text": None, "why": "The owner wants no change.", "by": "owner",
            "rule": None, "at": "2026-11-27T10:00:00Z",
        }
    entry.update(over)
    return entry


class PhaseLedgerCase(LedgerCase):
    """A ledger written by the test, with its hash, so that no command of the tool builds it."""

    def write_ledger(self, *entries):
        data = {"idea": "Upload retries are configurable", "idea_history": [], "claims": [],
                "entries": list(entries)}
        self.ledger.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
        digest = hashlib.sha256(self.ledger.read_bytes()).hexdigest()
        self.hash_file.write_text(digest + "\n")

    def settled(self):
        return self.tool("settled", "--run", str(self.run_dir))

    def files(self):
        return (self.ledger.read_bytes(), self.hash_file.read_bytes())

    def assert_names(self, out, *ids):
        for entry_id in ids:
            self.assertRegex(out, r"(?<!\w)%s(?!\w)" % re.escape(entry_id))


class TestSettled(PhaseLedgerCase):
    def test_a_ledger_with_every_entry_settled_dropped_or_replaced_exits_0(self):
        # Scenario: No entry is open
        self.write_ledger(
            ledger_entry("q1", "idea", "settled"),
            ledger_entry("q2", "build", "dropped"),
            ledger_entry("q3", "verify", "replaced"),
            ledger_entry("q4", "verify", "settled", replaces="q3"),
        )
        before = self.files()
        code, out = self.settled()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.files(), before)

    def test_a_ledger_with_one_open_entry_exits_1_and_names_its_id(self):
        # Done when: settled exits 1 with the open id on a ledger with one open entry
        self.write_ledger(
            ledger_entry("q1", "build", "settled"),
            ledger_entry("q2", "build", "open"),
        )
        before = self.files()
        code, out = self.settled()
        self.assertEqual(code, 1, out)
        self.assert_names(out, "q2")
        self.assertNotRegex(out, r"(?<!\w)q1(?!\w)")
        self.assertEqual(self.files(), before)

    def test_two_open_entries_exit_1_list_both_and_leave_the_files_byte_for_byte(self):
        # Scenario: Two entries are open
        self.write_ledger(
            ledger_entry("q1", "build", "open"),
            ledger_entry("q2", "build", "settled"),
            ledger_entry("q3", "verify", "open"),
        )
        before = self.files()
        code, out = self.settled()
        self.assertEqual(code, 1, out)
        self.assert_names(out, "q1", "q3")
        self.assertEqual(self.files(), before)

    def test_no_ledger_exits_2_names_the_file_and_writes_nothing(self):
        # Scenario: No ledger
        code, out = self.settled()
        self.assertEqual(code, 2, out)
        self.assertIn("questions.yaml", out)
        self.assertEqual(list(self.run_dir.iterdir()), [])

    def test_an_open_entry_of_an_old_phase_is_listed_like_one_of_the_idea_phase(self):
        # Requirement: A new write names the phase idea (old entries are read as entries of Idea)
        self.write_ledger(
            ledger_entry("q1", "explore", "settled"),
            ledger_entry("q2", "propose", "open"),
        )
        code, out = self.settled()
        self.assertEqual(code, 1, out)
        self.assert_names(out, "q2")


class TestCheckOfThePhases(PhaseLedgerCase):
    def test_an_old_ledger_with_the_phases_explore_and_propose_passes_check(self):
        # Scenario: An old ledger with the phase explore (guard: check accepts them today)
        self.write_ledger(
            ledger_entry("q1", "explore", "settled"),
            ledger_entry("q2", "propose", "settled"),
            ledger_entry("q3", "propose", "open"),
        )
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_the_fixtures_with_old_phases_pass_check_or_fail_only_for_their_own_fault(self):
        # Done when: the fixtures with old phases still pass check (guard)
        self.place("strict.yaml")
        code, out = self.check()
        self.assertEqual(code, 0, out)
        for fixture in ("duplicate_id.yaml", "other_type.yaml", "replaced_no_successor.yaml"):
            with self.subTest(fixture=fixture):
                self.place(fixture)
                code, out = self.check()
                self.assertEqual(code, 1, out)
                self.assertNotIn("phase", out.lower())

    def test_a_ledger_with_the_phase_idea_beside_an_old_phase_passes_check(self):
        # Requirement: The check finds a broken ledger (the values of phase are idea, build, verify)
        self.write_ledger(
            ledger_entry("q1", "explore", "settled"),
            ledger_entry("q2", "idea", "settled"),
            ledger_entry("q3", "idea", "open"),
        )
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_a_phase_outside_the_values_still_fails_and_is_named(self):
        # Requirement: The check finds a broken ledger (an unknown phase; guard)
        self.write_ledger(ledger_entry("q1", "design", "settled"))
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("design", out)


class TestWritesOfThePhaseIdea(DecisionCase):
    NEW_Q = "Where does the retry count live, now that the idea changed?"

    def replace(self, old, **over):
        defaults = dict(
            id=old, phase="idea", scope="program-design", question=self.NEW_Q,
            option={"a": self.OPT_A, "b": self.OPT_B}, recommended="a", reason=self.REASON,
            predicted_answer="a", predicted_outcome=self.OUTCOME,
        )
        return self.tool(*self.args("replace", defaults, **over))

    def settled_in_build(self):
        """A settled entry, written with the phase build, which the tool takes today."""
        old = self.asked_id(phase="build")
        self.assertEqual(self.answer(old)[0], 0)
        return old

    def test_ask_with_the_phase_idea_writes_an_open_entry_of_the_phase_idea(self):
        # Scenario: A question in the Idea phase
        code, out = self.ask(phase="idea")
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "open")
        self.assertEqual(entry["phase"], "idea")
        self.assertEqual(self.check()[0], 0)

    def test_choice_with_the_phase_idea_writes_a_settled_entry_of_the_phase_idea(self):
        # Requirement: A new write names the phase idea (choice)
        code, out = self.choice(phase="idea")
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["phase"], "idea")
        self.assertEqual(self.check()[0], 0)

    def test_replace_with_the_phase_idea_writes_the_new_entry_in_the_phase_idea(self):
        # Requirement: A new write names the phase idea (replace)
        old = self.settled_in_build()
        self.now = self.T_ANSWER
        code, out = self.replace(old)
        self.assertEqual(code, 0, out)
        entries = self.entries()
        self.assertEqual(entries[-1]["phase"], "idea")
        self.assertEqual(entries[-1]["replaces"], old)
        self.assertEqual(entries[0]["status"], "replaced")
        self.assertEqual(self.check()[0], 0)

    def test_an_entry_of_an_old_ledger_is_replaced_by_an_entry_of_the_phase_idea(self):
        # Requirement: A new write names the phase idea (the old ledger stays valid and is read)
        self.place("strict.yaml")
        self.now = self.T_ANSWER
        code, out = self.replace("q1")
        self.assertEqual(code, 0, out)
        entries = self.entries()
        self.assertEqual(entries[0]["phase"], "explore")
        self.assertEqual(entries[0]["status"], "replaced")
        self.assertEqual(entries[-1]["phase"], "idea")
        self.assertEqual(self.check()[0], 0)


class TestOldPhaseForANewWrite(DecisionCase):
    def replace(self, old, **over):
        defaults = dict(
            id=old, phase="idea", scope="program-design", question="Where now?",
            option={"a": self.OPT_A, "b": self.OPT_B}, recommended="a", reason=self.REASON,
            predicted_answer="a", predicted_outcome=self.OUTCOME,
        )
        return self.tool(*self.args("replace", defaults, **over))

    def assert_refused_with_2(self, code, out, phase, before):
        self.assertEqual(code, 2, out)
        self.assertIn(phase, out)
        self.assertEqual(self.files(), before)

    def test_ask_with_an_old_phase_exits_2_names_it_and_writes_no_entry(self):
        # Scenario: An old phase for a new write
        for phase in OLD_PHASES:
            with self.subTest(phase=phase):
                before = self.files()
                code, out = self.ask(phase=phase)
                self.assert_refused_with_2(code, out, phase, before)
                self.assertEqual(self.entries(), [])

    def test_choice_with_an_old_phase_exits_2_names_it_and_writes_no_entry(self):
        # Requirement: A new write names the phase idea (choice refuses explore and propose)
        for phase in OLD_PHASES:
            with self.subTest(phase=phase):
                before = self.files()
                code, out = self.choice(phase=phase)
                self.assert_refused_with_2(code, out, phase, before)
                self.assertEqual(self.entries(), [])

    def test_replace_with_an_old_phase_exits_2_names_it_and_changes_nothing(self):
        # Requirement: A new write names the phase idea (replace refuses explore and propose)
        old = self.asked_id(phase="build")
        self.assertEqual(self.answer(old)[0], 0)
        for phase in OLD_PHASES:
            with self.subTest(phase=phase):
                before = self.files()
                code, out = self.replace(old, phase=phase)
                self.assert_refused_with_2(code, out, phase, before)
                self.assertEqual(len(self.entries()), 1)
                self.assertEqual(self.entries()[0]["status"], "settled")


class TestEventsOfTheStepIdea(LedgerCase):
    def setUp(self):
        super().setUp()
        self.now = NOW
        self.run_yaml = self.run_dir / "run.yaml"

    def env(self):
        env = super().env()
        env["LEDGER_NOW"] = self.now
        return env

    def event(self, step, kind, note=None):
        args = ["event", "--run", str(self.run_dir), "--step", step, "--event", kind]
        if note is not None:
            args += ["--note", note]
        return self.tool(*args)

    def data(self):
        return norm(yaml.safe_load(self.run_yaml.read_text()))

    def test_idea_started_creates_run_yaml_with_the_name_the_time_and_one_event(self):
        # Scenario: A step starts; Done when: event --step idea passes
        code, out = self.event("idea", "started")
        self.assertEqual(code, 0, out)
        self.assertEqual(
            self.data(),
            {"name": "run", "created": NOW,
             "events": [{"at": NOW, "step": "idea", "event": "started", "note": None, "session": None}]},
        )

    def test_idea_stopped_with_no_note_exits_1_and_leaves_run_yaml_byte_for_byte(self):
        # Scenario: A step stops without a note
        self.assertEqual(self.event("build", "started")[0], 0)
        before = self.run_yaml.read_bytes()
        self.now = LATER
        code, out = self.event("idea", "stopped")
        self.assertEqual(code, 1, out)
        self.assertIn("note", out.lower())
        self.assertEqual(self.run_yaml.read_bytes(), before)

    def test_an_idea_event_keeps_the_first_event_and_comes_last(self):
        # Scenario: The events stay
        self.assertEqual(self.event("build", "started")[0], 0)
        first_bytes = self.run_yaml.read_bytes()
        first = self.data()["events"][0]
        self.now = LATER
        code, out = self.event("idea", "started")
        self.assertEqual(code, 0, out)
        events = self.data()["events"]
        self.assertEqual(events[0], first)
        self.assertEqual(events[-1], {"at": LATER, "step": "idea", "event": "started", "note": None, "session": None})
        self.assertEqual(len(events), 2)
        self.assertTrue(self.run_yaml.read_bytes().startswith(first_bytes))

    def test_an_old_step_with_no_run_yaml_exits_2_names_it_and_creates_no_file(self):
        # Scenario: An old step is refused for a new event; Done when: event --step propose exits 2
        for step in OLD_PHASES:
            with self.subTest(step=step):
                code, out = self.event(step, "started")
                self.assertEqual(code, 2, out)
                self.assertIn(step, out)
                self.assertFalse(self.run_yaml.exists())

    def test_an_old_step_leaves_an_existing_run_yaml_byte_for_byte(self):
        # Scenario: An old step is refused for a new event (run.yaml is not changed)
        self.assertEqual(self.event("build", "started")[0], 0)
        before = self.run_yaml.read_bytes()
        self.now = LATER
        for step in OLD_PHASES:
            with self.subTest(step=step):
                code, out = self.event(step, "started")
                self.assertEqual(code, 2, out)
                self.assertEqual(self.run_yaml.read_bytes(), before)

    def test_an_old_run_yaml_takes_an_idea_event_after_its_old_events(self):
        # Scenario: An old run.yaml takes a new event
        self.run_yaml.write_text(OLD_RUN_YAML)
        before = self.run_yaml.read_bytes()
        self.now = LATER
        code, out = self.event("idea", "started")
        self.assertEqual(code, 0, out)
        data = self.data()
        self.assertEqual(data["name"], "upload-retries")
        self.assertEqual(data["events"][:-1], OLD_RUN_EVENTS)
        self.assertEqual(
            data["events"][-1], {"at": LATER, "step": "idea", "event": "started", "note": None, "session": None}
        )
        self.assertTrue(self.run_yaml.read_bytes().startswith(before))


class ParentCase(DecisionCase, PhaseLedgerCase):
    """Slice S1 of idea-stages-and-ledger: every new entry names its parent (`opened_by`).

    The ledgers that a test starts from are written by the test (PhaseLedgerCase.write_ledger), so
    that a red test fails on the parent and not on an earlier command of the tool.
    """

    def entry(self, entry_id):
        return next(e for e in self.entries() if e["id"] == entry_id)

    def replace(self, old, **over):
        defaults = dict(
            id=old, phase="build", scope="program-design", question="Is it still fine?",
            option={"a": "Yes", "b": "No"}, recommended="a", reason="It is simple.",
            choice="a", by="owner", why="The owner moved the count into the config",
        )
        return self.tool(*self.args("replace", defaults, **over))

    def parent_and_child(self):
        """q1 settled with no parent, q2 settled and opened by q1, q3 settled with no parent."""
        self.write_ledger(
            ledger_entry("q1", "idea", "settled"),
            ledger_entry("q2", "idea", "settled", opened_by="q1"),
            ledger_entry("q3", "idea", "settled"),
        )


class TestEveryNewEntryNamesItsParent(ParentCase):
    def test_a_question_with_no_parent_is_refused_and_writes_nothing(self):
        # Scenario: A question with no parent is refused
        before = self.files()
        code, out = self.ask(opened_by=None)
        self.assertEqual(code, 1, out)
        self.assertIn("--opened-by", out)
        self.assertEqual(self.files(), before)

    def test_a_first_question_names_the_idea(self):
        # Scenario: A first question names the idea
        self.assertEqual(self.entries(), [])
        code, out = self.ask(opened_by="idea")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entries()[-1]["opened_by"], "idea")
        self.assertIn("opened_by: idea", self.ledger.read_text().replace('"', ""))

    def test_a_choice_names_its_parent(self):
        # Scenario: A choice names its parent
        self.write_ledger(ledger_entry("q1", "idea", "settled"))
        code, out = self.choice(opened_by="q1")
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]
        self.assertEqual(new["kind"], "choice")
        self.assertEqual(new["opened_by"], "q1")

    def test_a_choice_with_no_parent_is_refused_and_writes_no_entry(self):
        # Scenario: A choice with no parent is refused
        self.write_ledger(ledger_entry("q1", "idea", "settled"))
        before = self.files()
        code, out = self.choice(opened_by=None)
        self.assertEqual(code, 1, out)
        self.assertEqual([e["id"] for e in self.entries()], ["q1"])
        self.assertEqual(self.files(), before)

    def test_a_choice_whose_parent_is_no_entry_is_refused_and_names_the_id(self):
        # Scenario: A parent that is no entry
        self.write_ledger(ledger_entry("q1", "idea", "settled"))
        before = self.files()
        code, out = self.choice(opened_by="q9")
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"(?<!\w)q9(?!\w)")
        self.assertEqual(self.files(), before)


class TestAReplacingEntryTakesTheParent(ParentCase):
    def test_a_replace_with_no_parent_named_takes_the_parent_of_the_old_entry(self):
        # Scenario: A replace with no parent named
        self.parent_and_child()
        code, out = self.replace("q2")
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]
        self.assertEqual(new["replaces"], "q2")
        self.assertEqual(new["opened_by"], "q1")
        self.assertEqual(self.check()[0], 0)

    def test_a_replace_with_a_parent_of_its_own_holds_that_parent(self):
        # Scenario: A replace with a parent of its own
        self.parent_and_child()
        code, out = self.replace("q2", opened_by="q3")
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]
        self.assertEqual(new["replaces"], "q2")
        self.assertEqual(new["opened_by"], "q3")

    def test_a_question_asked_again_in_build_takes_the_parent(self):
        # Scenario: A question asked again takes the parent
        self.parent_and_child()
        code, out = self.ask(
            phase="build", replaces="q2", opened_by=None, predicted_answer=None, predicted_outcome=None,
        )
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]
        self.assertEqual(new["replaces"], "q2")
        self.assertEqual(new["opened_by"], "q1")

    def test_a_replace_of_an_entry_with_no_parent_writes_no_parent(self):
        # Requirement: the replacing entry takes the parent "also when that entry holds none"
        self.parent_and_child()
        code, out = self.replace("q1")
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]
        self.assertEqual(new["replaces"], "q1")
        self.assertIsNone(new["opened_by"])

    def test_a_question_asked_again_of_an_entry_with_no_parent_is_not_refused(self):
        # Requirement: `ask` with --replaces needs no --opened-by, also when the old entry holds none
        self.parent_and_child()
        code, out = self.ask(
            phase="build", replaces="q1", opened_by=None, predicted_answer=None, predicted_outcome=None,
        )
        self.assertEqual(code, 0, out)
        self.assertIsNone(self.entries()[-1]["opened_by"])


class TestCheckOfTheParent(ParentCase):
    def test_a_ledger_from_before_with_no_parent_key_passes_the_check(self):
        # Scenario: A ledger from before still passes the check (the key stands nowhere)
        first, second = ledger_entry("q1", "idea", "settled"), ledger_entry("q2", "idea", "settled")
        del first["opened_by"], second["opened_by"]
        self.write_ledger(first, second)
        self.assertNotIn("opened_by", self.ledger.read_text())
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_a_ledger_from_before_with_null_parents_passes_the_check(self):
        # Scenario: A ledger from before still passes the check (the key holds null)
        self.write_ledger(ledger_entry("q1", "idea", "settled"), ledger_entry("q2", "idea", "settled"))
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_a_ledger_whose_first_entry_names_the_idea_passes_the_check(self):
        # Scenario: A ledger whose first entry names the idea
        self.write_ledger(
            ledger_entry("q1", "idea", "settled", opened_by="idea"),
            ledger_entry("q2", "idea", "settled", opened_by="q1"),
        )
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_a_parent_that_no_entry_holds_fails_the_check_and_names_the_entry(self):
        # Scenario: A parent that no entry holds
        self.write_ledger(
            ledger_entry("q1", "idea", "settled", opened_by="idea"),
            ledger_entry("q2", "idea", "settled", opened_by="q7"),
        )
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"(?<!\w)q2(?!\w)")


def agent_answer(**over):
    answer = {"choice": "a", "text": None, "why": "One concern per file.", "by": "agent", "rule": None,
              "at": "2026-11-27T10:00:00Z"}
    answer.update(over)
    return answer


def owner_answer(choice, why="The owner changed the plan."):
    return {"choice": choice, "text": None, "why": why, "by": "owner", "rule": None, "at": "2026-11-27T10:10:00Z"}


class SecondLookCase(ParentCase):
    """Slice S2 of idea-stages-and-ledger: a second look after a replacement.

    The ledgers that a test starts from are written by the test. Every entry of `ledger_entry` holds
    the options a=Yes, b=No and, when settled, the owner's answer b; the `replace` helper of
    ParentCase offers the same options.
    """

    KEEP_WHY = "The parser still stands alone after the change of the config."

    def keep(self, entry_id, why=KEEP_WHY):
        argv = ["keep", "--run", str(self.run_dir), "--id", entry_id]
        if why is not None:
            argv += ["--why", why]
        return self.tool(*argv)

    def look(self, entry_id):
        return self.entry(entry_id).get("second_look")

    def assert_unchanged_refusal(self, code, out, before):
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertEqual(self.files(), before)

    def marked_ledger(self, by="agent", *more):
        """q1 replaced by q3 with another answer; q2, opened by q1, waits for a second look after q3."""
        if by == "owner":
            child = ledger_entry("q2", "idea", "settled", opened_by="q1", second_look="q3")
        else:
            child = ledger_entry("q2", "idea", "settled", kind="choice", opened_by="q1", second_look="q3",
                                 predicted_answer=None, answer=agent_answer(by=by))
        self.write_ledger(
            ledger_entry("q1", "idea", "replaced", opened_by="idea"),
            child,
            ledger_entry("q3", "idea", "settled", opened_by="idea", replaces="q1", answer=owner_answer("a")),
            *more,
        )

    def line_of(self, out, entry_id):
        lines = [l for l in out.splitlines() if re.search(r"(?<!\w)%s(?!\w)" % re.escape(entry_id), l)]
        self.assertTrue(lines, "no line names %s:\n%s" % (entry_id, out))
        return lines[0].lower()


class TestAReplacedDecisionMarksWhatItOpened(SecondLookCase):
    def test_another_answer_marks_the_two_entries_below_and_changes_neither(self):
        # Scenario: Another answer marks the entries below
        self.write_ledger(
            ledger_entry("q1", "idea", "settled", opened_by="idea"),
            ledger_entry("q2", "idea", "settled", opened_by="q1"),
            ledger_entry("q3", "idea", "settled", kind="choice", opened_by="q1", predicted_answer=None,
                         answer=agent_answer()),
            ledger_entry("q4", "idea", "settled", opened_by="idea"),
        )
        below = {i: (self.entry(i)["status"], self.entry(i)["answer"]) for i in ("q2", "q3")}
        code, out = self.replace("q1", choice="a", by="owner", why="The owner wants the change after all.")
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]["id"]
        self.assertEqual(self.entry(new)["replaces"], "q1")
        for entry_id in ("q2", "q3"):
            self.assertEqual(self.look(entry_id), new, entry_id)
            self.assertEqual((self.entry(entry_id)["status"], self.entry(entry_id)["answer"]), below[entry_id])
        self.assertIsNone(self.look("q4"))
        self.assertEqual(self.check()[0], 0)

    def test_only_the_entries_that_the_replaced_entry_opened_are_marked(self):
        # Scenario: Only the entries that the replaced entry opened are marked
        self.write_ledger(
            ledger_entry("q1", "idea", "settled", opened_by="idea"),
            ledger_entry("q2", "idea", "settled", opened_by="q1"),
            ledger_entry("q3", "idea", "settled", opened_by="q2"),
        )
        code, out = self.replace("q1", choice="a", by="owner", why="The owner wants the change after all.")
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]["id"]
        self.assertEqual(self.look("q2"), new)
        self.assertIsNone(self.look("q3"))

    def test_an_open_or_dropped_entry_below_is_not_marked(self):
        # Requirement: the mark goes to "each settled entry" whose opened_by names the replaced entry
        self.write_ledger(
            ledger_entry("q1", "idea", "settled", opened_by="idea"),
            ledger_entry("q2", "idea", "open", opened_by="q1"),
            ledger_entry("q3", "idea", "dropped", opened_by="q1"),
            ledger_entry("q4", "idea", "settled", opened_by="q1"),
        )
        code, out = self.replace("q1", choice="a", by="owner", why="The owner wants the change after all.")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.look("q4"), self.entries()[-1]["id"])
        self.assertIsNone(self.look("q2"))
        self.assertIsNone(self.look("q3"))


class TestTheSameAnswerMarksNothing(SecondLookCase):
    def test_the_same_choice_in_the_same_words_marks_nothing(self):
        # Scenario: The same answer marks nothing. q3 -> q4 is the control: another answer marks.
        self.write_ledger(
            ledger_entry("q1", "idea", "settled", opened_by="idea"),
            ledger_entry("q2", "idea", "settled", opened_by="q1"),
            ledger_entry("q3", "idea", "settled", opened_by="idea"),
            ledger_entry("q4", "idea", "settled", opened_by="q3"),
        )
        code, out = self.replace("q1", choice="b", by="owner", why="The owner keeps the answer.")
        self.assertEqual(code, 0, out)
        self.assertIsNone(self.look("q2"))
        code, out = self.replace("q3", choice="a", by="owner", why="The owner wants the change after all.")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.look("q4"), self.entries()[-1]["id"])
        marked = [e["id"] for e in self.entries() if e.get("second_look") is not None]
        self.assertEqual(marked, ["q4"])

    def test_the_mark_comes_with_the_answer_and_not_with_the_replace(self):
        # Scenario: The mark comes with the answer
        self.write_ledger(
            ledger_entry("q1", "idea", "settled", opened_by="idea"),
            ledger_entry("q2", "idea", "settled", opened_by="q1"),
        )
        code, out = self.replace("q1", choice=None, by=None, why=None)
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]["id"]
        self.assertEqual(self.entry(new)["status"], "open")
        self.assertIsNone(self.look("q2"))
        code, out = self.answer(new, choice="a", by="owner", why="The owner wants the change after all.")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.look("q2"), new)
        self.assertEqual(self.entry("q2")["status"], "settled")


class TestKeep(SecondLookCase):
    def test_a_marked_choice_is_kept_with_the_replacing_entry_and_the_reason(self):
        # Scenario: A marked choice is kept
        self.marked_ledger()
        answer = self.entry("q2")["answer"]
        self.now = self.T_ANSWER
        code, out = self.keep("q2")
        self.assertEqual(code, 0, out)
        entry = self.entry("q2")
        self.assertIsNone(entry.get("second_look"))
        self.assertIsInstance(entry.get("kept"), list, entry)
        self.assertEqual(len(entry["kept"]), 1, entry["kept"])
        self.assertIsInstance(entry["kept"][0], dict, entry["kept"])
        values = [norm(v) for v in entry["kept"][0].values()]
        self.assertIn("q3", values)
        self.assertIn(self.KEEP_WHY, values)
        self.assertIn(self.T_ANSWER, values)
        self.assertEqual(entry["answer"], answer)
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(self.check()[0], 0)

    def test_a_keep_with_no_mark_exits_1_and_changes_nothing(self):
        # Scenario: A keep with no mark
        self.marked_ledger("agent", ledger_entry(
            "q4", "idea", "settled", kind="choice", opened_by="idea", predicted_answer=None, answer=agent_answer()))
        before = self.files()
        code, out = self.keep("q4")
        self.assert_unchanged_refusal(code, out, before)

    def test_a_keep_with_no_why_exits_1_and_changes_nothing(self):
        # Requirement: keep exits 1 and writes nothing for a call with no --why
        self.marked_ledger()
        before = self.files()
        code, out = self.keep("q2", why=None)
        self.assert_unchanged_refusal(code, out, before)
        self.assertIn("why", out.lower())

    def test_a_keep_of_an_answer_of_the_owner_says_the_owner_answers_again(self):
        # Scenario: A keep of an answer of the owner
        self.marked_ledger("owner")
        before = self.files()
        code, out = self.keep("q2")
        self.assert_unchanged_refusal(code, out, before)
        self.assertIn("owner", out.lower())
        self.assertIn("again", out.lower())

    def test_a_marked_delegated_answer_is_kept(self):
        # Requirement: keep refuses only an answer by: owner; a delegated answer is the agent's to keep
        self.marked_ledger("delegated")
        code, out = self.keep("q2")
        self.assertEqual(code, 0, out)
        self.assertIsNone(self.look("q2"))


class TestOwnerAnswerReplacedOnlyByOwner(SecondLookCase):
    def owner_entry(self):
        self.write_ledger(
            ledger_entry("q1", "idea", "settled", opened_by="idea"),
            ledger_entry("q2", "idea", "settled", opened_by="q1"),
        )

    def test_a_replace_settled_by_the_agent_is_refused(self):
        # Scenario: The agent settles the replacement of an owner's answer
        self.owner_entry()
        before = self.files()
        code, out = self.replace("q1", choice="a", by="agent", why="It is simpler.")
        self.assert_unchanged_refusal(code, out, before)

    def test_a_replace_settled_by_a_rule_is_refused(self):
        # Requirement: replace with an answer by: rule on an owner's answer exits 1 and writes nothing
        self.owner_entry()
        before = self.files()
        code, out = self.replace("q1", choice="a", by="rule", why="The rule says so.", rule="AGENTS.md")
        self.assert_unchanged_refusal(code, out, before)

    def test_an_answer_by_the_agent_on_the_replacing_entry_is_refused(self):
        # Requirement: answer by: agent on an entry that replaces an owner's answer exits 1
        self.owner_entry()
        code, out = self.replace("q1", choice=None, by=None, why=None)
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]["id"]
        before = self.files()
        code, out = self.answer(new, choice="a", by="agent", why="It is simpler.")
        self.assert_unchanged_refusal(code, out, before)
        self.assertEqual(self.entry(new)["status"], "open")

    def test_the_owner_answers_again(self):
        # Scenario: The owner answers again (guard: this works before the change and stays)
        self.owner_entry()
        code, out = self.replace("q1", choice=None, by=None, why=None)
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]["id"]
        code, out = self.answer(new, choice="a", by="owner", why="The owner wants the change after all.")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entry(new)["status"], "settled")
        self.assertEqual(self.entry(new)["answer"]["by"], "owner")
        self.assertEqual(self.entry("q1")["status"], "replaced")

    def test_the_owner_delegates_the_answer(self):
        # Scenario: The owner delegates the answer (guard: this works before the change and stays)
        self.owner_entry()
        code, out = self.replace("q1", choice=None, by=None, why=None)
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]["id"]
        code, out = self.answer(new, choice="a", by="delegated", why=None)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entry(new)["status"], "settled")
        self.assertEqual(self.entry(new)["answer"]["by"], "delegated")


class TestSettledFindsASecondLook(SecondLookCase):
    def test_an_entry_that_waits_for_a_second_look_is_listed(self):
        # Scenario: An entry waits for a second look
        self.marked_ledger()
        before = self.files()
        code, out = self.tool("settled", "--run", str(self.run_dir))
        self.assertEqual(code, 1, out)
        self.assertIn("second look", self.line_of(out, "q2"))
        self.assertEqual(self.files(), before)

    def test_an_open_entry_and_a_marked_entry_are_told_apart(self):
        # Requirement: settled says for each listed entry whether it is open or waits for a second look
        self.marked_ledger("agent", ledger_entry("q4", "build", "open", opened_by="idea"))
        code, out = self.tool("settled", "--run", str(self.run_dir))
        self.assertEqual(code, 1, out)
        self.assertIn("open", self.line_of(out, "q4"))
        self.assertNotIn("second look", self.line_of(out, "q4"))
        self.assertIn("second look", self.line_of(out, "q2"))

    def test_a_kept_entry_no_longer_waits(self):
        # Scenario: A kept entry no longer waits
        self.marked_ledger()
        code, out = self.keep("q2")
        self.assertEqual(code, 0, out)
        code, out = self.tool("settled", "--run", str(self.run_dir))
        self.assertEqual(code, 0, out)


class TestSettledAfterEachSecondLook(SecondLookCase):
    def test_settled_exits_0_again_after_each_marked_entry_is_kept_or_replaced(self):
        # Done when of S2: settled exits 0 again after each marked entry is kept or replaced
        self.marked_ledger("agent", ledger_entry("q4", "idea", "settled", opened_by="q1", second_look="q3"))
        code, out = self.tool("settled", "--run", str(self.run_dir))
        self.assertEqual(code, 1, out)
        code, out = self.keep("q2")
        self.assertEqual(code, 0, out)
        code, out = self.tool("settled", "--run", str(self.run_dir))
        self.assertEqual(code, 1, out)
        self.assertIn("second look", self.line_of(out, "q4"))
        self.assertNotRegex(out, r"(?<!\w)q2(?!\w)")
        code, out = self.replace("q4", choice="a", by="owner", why="The owner looked again and changed it.")
        self.assertEqual(code, 0, out)
        code, out = self.tool("settled", "--run", str(self.run_dir))
        self.assertEqual(code, 0, out)
        self.assertEqual(self.check()[0], 0)


class ChoiceReasonCase(SecondLookCase):
    """Slice S3 of idea-stages-and-ledger: a choice with its reasons and its doubt.

    The `choice` helper of DecisionCase gives a `--con` for the option b that it does not pick.
    """

    DOUBT = "The parser may need a second file once the config grows."

    def doubt(self, entry_id, text=DOUBT):
        argv = ["doubt", "--run", str(self.run_dir), "--id", entry_id]
        if text is not None:
            argv += ["--text", text]
        return self.tool(*argv)

    def chosen_id(self, **over):
        code, out = self.choice(**over)
        self.assertEqual(code, 0, out)
        return self.entries()[-1]["id"]


class TestAChoiceHoldsTheReasonForEachOptionNotPicked(ChoiceReasonCase):
    THREE = {"a": "parse.py", "b": "util.py", "c": "A new package"}
    CON_A = "parse.py would hold the config reader too."
    CON_C = "A package is too much for one parser."

    def test_a_choice_with_its_reasons_holds_the_two_cons_under_their_letters(self):
        # Scenario: A choice with its reasons
        code, out = self.choice(option=self.THREE, pick="b", con={"a": self.CON_A, "c": self.CON_C})
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["answer"]["choice"], "b")
        self.assertEqual(entry.get("cons"), {"a": self.CON_A, "c": self.CON_C})
        self.assertEqual(self.check()[0], 0)

    def test_a_choice_with_no_reason_for_the_option_not_picked_is_refused_and_names_it(self):
        # Scenario: A choice with no reason for an option not picked
        before = self.files()
        code, out = self.choice(option={"a": "parse.py", "b": "util.py"}, pick="a", con=None)
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertRegex(out, r"(?<![\w-])b(?![\w-])")
        self.assertEqual(self.entries(), [])
        self.assertEqual(self.files(), before)

    def test_a_choice_of_three_with_one_con_missing_is_refused_and_names_the_missing_letter(self):
        # Requirement: refused when "an option that was not picked holds no --con"
        before = self.files()
        code, out = self.choice(option=self.THREE, pick="b", con={"a": self.CON_A})
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertRegex(out, r"(?<![\w-])c(?![\w-])")
        self.assertEqual(self.files(), before)

    def test_a_choice_of_one_option_by_a_rule_needs_no_con(self):
        # Scenario: A choice of one option by a rule (guard: settles before the change and stays)
        code, out = self.choice(by="rule", rule="AGENTS.md", option={"a": "parse.py"}, pick="a", con=None)
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["answer"]["by"], "rule")

    def test_a_choice_of_the_agent_is_settled_with_no_predicted_answer_and_holds_its_con(self):
        # Scenario: A choice of the agent (with its parent, two options, a pick, a con, an outcome)
        self.write_ledger(ledger_entry("q1", "idea", "settled", opened_by="idea"))
        code, out = self.choice(
            opened_by="q1", option={"a": "parse.py", "b": "util.py"}, pick="a",
            con={"b": "util.py mixes the parser with the helpers."}, predicted_outcome="One new test file",
        )
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["kind"], "choice")
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["answer"]["by"], "agent")
        self.assertIn("predicted_answer", entry)
        self.assertIsNone(entry["predicted_answer"])
        self.assertEqual(entry.get("cons"), {"b": "util.py mixes the parser with the helpers."})
        self.assertEqual(self.check()[0], 0)


class TestTheAgentMarksAChoiceWithADoubt(ChoiceReasonCase):
    def test_a_doubt_on_a_choice_of_the_agent_is_written_and_the_answer_stays(self):
        # Scenario: A doubt on a choice of the agent
        entry_id = self.chosen_id()
        answer = self.entry(entry_id)["answer"]
        code, out = self.doubt(entry_id)
        self.assertEqual(code, 0, out)
        entry = self.entry(entry_id)
        self.assertEqual(entry.get("doubt"), self.DOUBT)
        self.assertEqual(entry["answer"], answer)
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(self.check()[0], 0)

    def test_a_doubt_on_a_choice_of_the_agent_written_by_replace_is_written(self):
        # Requirement: a choice of the agent is "written by choice or by replace"
        self.write_ledger(ledger_entry("q1", "idea", "settled", kind="choice", opened_by="idea",
                                       predicted_answer=None, answer=agent_answer()))
        code, out = self.replace("q1", choice="b", by="agent", why="The agent looked again.")
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]["id"]
        code, out = self.doubt(new)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entry(new).get("doubt"), self.DOUBT)
        self.assertEqual(self.entry(new)["answer"]["choice"], "b")

    def test_a_choice_with_no_doubt_holds_doubt_null(self):
        # Requirement: an entry with no doubt SHALL hold `doubt: null`
        entry_id = self.chosen_id()
        entry = self.entry(entry_id)
        self.assertIn("doubt", entry)
        self.assertIsNone(entry["doubt"])

    def test_a_doubt_on_an_answer_of_the_owner_is_refused_and_changes_nothing(self):
        # Scenario: A doubt on an answer of the owner
        self.write_ledger(ledger_entry("q1", "idea", "settled", opened_by="idea"))
        before = self.files()
        code, out = self.doubt("q1")
        self.assert_unchanged_refusal(code, out, before)

    def test_a_doubt_on_a_choice_by_a_rule_is_refused_and_changes_nothing(self):
        # Scenario: A doubt on a choice by a rule
        self.write_ledger(ledger_entry("q1", "idea", "settled", kind="choice", opened_by="idea",
                                       predicted_answer=None, answer=agent_answer(by="rule", rule="AGENTS.md")))
        before = self.files()
        code, out = self.doubt("q1")
        self.assert_unchanged_refusal(code, out, before)

    def test_a_doubt_on_another_entry_is_refused_and_changes_nothing(self):
        # Requirement: doubt exits 1 and writes nothing "for another entry": open, delegated
        cases = {
            "open": ledger_entry("q1", "idea", "open", opened_by="idea"),
            "delegated": ledger_entry("q1", "idea", "settled", opened_by="idea",
                                      answer=dict(agent_answer(), by="delegated")),
        }
        for name, entry in cases.items():
            with self.subTest(entry=name):
                self.write_ledger(entry)
                before = self.files()
                code, out = self.doubt("q1")
                self.assert_unchanged_refusal(code, out, before)

    def test_a_doubt_with_an_empty_text_is_refused_and_changes_nothing(self):
        # Requirement: doubt exits 1 and writes nothing for an empty text
        entry_id = self.chosen_id()
        before = self.files()
        for text in ("", "   "):
            with self.subTest(text=text):
                code, out = self.doubt(entry_id, text=text)
                self.assert_unchanged_refusal(code, out, before)


class TestTheScopeOfTheSlices(ChoiceReasonCase):
    def test_a_seam_with_the_scope_of_the_slices_is_written_and_checked(self):
        # Scenario: A seam with the scope of the slices
        code, out = self.ask(scope="slices")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entries()[-1]["scope"], "slices")
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_choice_and_replace_take_the_scope_of_the_slices(self):
        # Requirement: ask, choice and replace SHALL take `slices` as a value of --scope
        entry_id = self.chosen_id(scope="slices")
        self.assertEqual(self.entry(entry_id)["scope"], "slices")
        code, out = self.replace(entry_id, scope="slices", choice="b", by="agent", why="The agent looked again.")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entries()[-1]["scope"], "slices")
        self.assertEqual(self.check()[0], 0)

    def test_check_accepts_an_entry_of_the_scope_of_the_slices(self):
        # Requirement: check SHALL accept an entry with the scope `slices`
        self.write_ledger(ledger_entry("q1", "idea", "settled", opened_by="idea", scope="slices"))
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_an_unknown_scope_exits_2_and_writes_no_entry(self):
        # Scenario: An unknown scope (guard: argparse refuses it before the change and still does)
        before = self.files()
        code, out = self.ask(scope="tests")
        self.assertEqual(code, 2, out)
        self.assertIn("tests", out)
        self.assertEqual(self.entries(), [])
        self.assertEqual(self.files(), before)


LEVELS = ("## Product design", "## Architecture design", "## Program design", "## Slices and tests")


def owner_decision(entry_id, scope, question, options, pick, why, cons, phase="idea", status="settled", **over):
    """A question of the owner in the form of the tool: one con per option, answered with `pick`."""
    fields = dict(scope=scope, question=question, options=options, recommended=pick,
                  reason="The recommendation rests on the plan.", opened_by="idea",
                  background="The plan needs this answer.", cons=cons)
    fields.update(over)
    entry = ledger_entry(entry_id, phase, status, **fields)
    if status in ("settled", "replaced"):
        entry["answer"] = owner_answer(pick, why=why)
    return entry


def agent_decision(entry_id, scope, question, options, pick, reason, cons, doubt=None, **over):
    """A settled choice of the agent: `reason` is its why, `cons` holds the options not picked."""
    fields = dict(kind="choice", scope=scope, question=question, options=options, recommended=pick,
                  reason=reason, predicted_answer=None, opened_by="idea", cons=cons,
                  answer=agent_answer(choice=pick, why=None), doubt=doubt)
    fields.update(over)
    return ledger_entry(entry_id, "idea", "settled", **fields)


class DecisionsFileCase(ChoiceReasonCase):
    """Slice S4 of idea-stages-and-ledger: `decisions` prints `decisions.md` beside the ledger."""

    @property
    def decisions_file(self):
        return self.run_dir / "decisions.md"

    def write_checked(self, *entries):
        """Write a ledger by hand and make sure the tool of today takes it as sound."""
        self.write_ledger(*entries)
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def decisions(self):
        return self.tool("decisions", "--run", str(self.run_dir))

    def printed(self):
        """Run `decisions`, which must exit 0 and write the file; return the text of the file."""
        code, out = self.decisions()
        self.assertEqual(code, 0, out)
        self.assertTrue(self.decisions_file.is_file(), "no decisions.md beside the ledger:\n" + out)
        return self.decisions_file.read_text(encoding="utf-8")

    def section(self, text, heading):
        """The lines of the section `heading`, up to the next `## ` heading."""
        lines = text.splitlines()
        starts = [i for i, l in enumerate(lines) if l.strip() == heading]
        self.assertEqual(len(starts), 1, "%s stands %d times:\n%s" % (heading, len(starts), text))
        body = []
        for line in lines[starts[0] + 1:]:
            if line.startswith("## "):
                break
            body.append(line)
        return body

    def heading_index(self, text, heading):
        lines = [l.strip() for l in text.splitlines()]
        self.assertIn(heading, lines, text)
        return lines.index(heading)

    def titles(self, lines, question):
        return [l for l in lines if l.startswith("### ") and question in l]

    def block(self, lines, question):
        """The lines of the decision under the `###` title of `question`, up to the next title or `---`."""
        starts = [i for i, l in enumerate(lines) if l.startswith("### ") and question in l]
        self.assertEqual(len(starts), 1, "the title of %r stands %d times:\n%s" % (question, len(starts), "\n".join(lines)))
        body = []
        for line in lines[starts[0] + 1:]:
            if line.startswith("### ") or line.strip() == "---":
                break
            body.append(line)
        return body

    def quoted(self, block):
        return [l for l in block if l.lstrip().startswith(">")]

    def why_lines(self, block):
        return [l for l in block if l.lstrip().startswith("**Why:**")]

    def not_chosen(self, block):
        """The items of the list under the `**Not chosen:**` line."""
        starts = [i for i, l in enumerate(block) if l.lstrip().startswith("**Not chosen:**")]
        self.assertEqual(len(starts), 1, "\n".join(block))
        items = []
        for line in block[starts[0] + 1:]:
            if not line.strip():
                if items:
                    break
                continue
            if not line.lstrip().startswith("- "):
                break
            items.append(line)
        return items

    def table(self, lines):
        """The rows of the table that opens a section, as lists of cells."""
        filled = [l.strip() for l in lines if l.strip()]
        self.assertTrue(filled and filled[0].startswith("|"), "the section opens with no table:\n" + "\n".join(lines))
        rows = []
        for line in filled:
            if not line.startswith("|"):
                break
            rows.append([c.strip() for c in line.strip("|").split("|")])
        return rows


class TestDecisionsFileHoldsTheSettledDecisions(DecisionsFileCase):
    def every_kind_of_entry(self):
        self.write_checked(
            owner_decision("q1", "product", "Who may change the retry count?",
                           {"a": "Each operator", "b": "Only the service owner"}, "b",
                           "Operators change too much at night.",
                           {"a": "Too many hands on one value", "b": "One person waits on another"}),
            owner_decision("q2", "flow", "Which name does the run take?",
                           {"a": "upload-retries", "b": "retries-run"}, "a",
                           "The run name tells the reader what it is for.",
                           {"a": "A longer name", "b": "A name that hides the purpose"}),
            owner_decision("q3", "architecture", "Where does the retry state live?",
                           {"a": "In the job record", "b": "In a side table"}, "a",
                           "The job record already travels with the job.",
                           {"a": "The record grows", "b": "A join on each retry"}),
            owner_decision("q4", "product", "Does a user see the retry count?",
                           {"a": "Shown on the status page", "b": "Kept internal"}, "a",
                           "Users asked why uploads hang.",
                           {"a": "One more number to explain", "b": "Users keep asking"}),
            owner_decision("q5", "program-design", "Which module holds the backoff?",
                           {"a": "The upload worker", "b": "A shared helper module"}, "b",
                           "Two jobs need the same backoff.",
                           {"a": "A copy in each job", "b": "One more import"}),
            owner_decision("q6", "slices", "Which seam tests the retry?",
                           {"a": "The command line of the worker", "b": "The queue client"}, "a",
                           "The command line reaches the whole retry.",
                           {"a": "A slower test", "b": "Misses the worker loop"}),
            owner_decision("q7", "architecture", "Which queue carries the jobs?",
                           {"a": "A Redis list", "b": "A Kafka topic"}, "a",
                           "Redis already runs beside the service.",
                           {"a": "No replay of old jobs", "b": "A new cluster to run"}, status="replaced"),
            owner_decision("q8", "architecture", "Which queue carries the upload jobs from now on?",
                           {"a": "A Postgres table", "b": "A cloud queue"}, "a",
                           "The database already holds the jobs.",
                           {"a": "Polling load on the database", "b": "A vendor to pay"}, replaces="q7"),
            owner_decision("q9", "product", "Do retries pause at night?",
                           {"a": "They pause from midnight", "b": "They never pause"}, "a",
                           "Nobody watches at night.",
                           {"a": "Uploads wait until morning", "b": "Silent failures at night"}, status="dropped",
                           answer=None),
        )

    def test_each_settled_decision_of_the_four_scopes_stands_once_in_the_order_of_the_ledger(self):
        # Scenario: Every settled decision stands in the file
        self.every_kind_of_entry()
        text = self.printed()
        lines = text.splitlines()
        for question in ("Who may change the retry count?", "Where does the retry state live?",
                         "Does a user see the retry count?", "Which module holds the backoff?",
                         "Which seam tests the retry?", "Which queue carries the upload jobs from now on?"):
            self.assertEqual(len(self.titles(lines, question)), 1, "%r:\n%s" % (question, text))
        first = text.index("### Who may change the retry count?")
        second = text.index("### Does a user see the retry count?")
        self.assertLess(first, second, "two product decisions out of the order of the ledger")
        state = text.index("### Where does the retry state live?")
        queue = text.index("### Which queue carries the upload jobs from now on?")
        self.assertLess(state, queue, "two architecture decisions out of the order of the ledger")

    def test_no_line_of_the_flow_the_dropped_or_the_replaced_entry_stands_in_the_file(self):
        # Scenario: Every settled decision stands in the file (AND: no line of the three)
        self.every_kind_of_entry()
        text = self.printed()
        for gone in ("Which name does the run take?", "upload-retries", "The run name tells the reader",
                     "Which queue carries the jobs?", "A Redis list", "Redis already runs beside",
                     "Do retries pause at night?", "They pause from midnight", "Nobody watches at night"):
            self.assertNotIn(gone, text)

    def test_a_choice_of_the_agent_at_the_scope_flow_needs_no_doubt_and_stays_out(self):
        # Requirement: the refusal for no doubt counts the choices "at one of the four scopes"; flow is not printed
        self.write_checked(
            owner_decision("q1", "product", "Who may change the retry count?",
                           {"a": "Each operator", "b": "Only the service owner"}, "b",
                           "Operators change too much at night.",
                           {"a": "Too many hands on one value", "b": "One person waits on another"}),
            agent_decision("q2", "flow", "Which name does the run take?",
                           {"a": "upload-retries", "b": "retries-run"}, "a",
                           "The run name tells the reader what it is for.", {"b": "A name that hides the purpose"}),
        )
        text = self.printed()
        self.assertNotIn("Which name does the run take?", text)

    def test_the_file_names_no_id_of_an_entry_or_of_a_claim(self):
        # Scenario: The file names no id
        self.every_kind_of_entry()
        data = yaml.safe_load(self.ledger.read_text())
        data["claims"] = [{"id": "c1", "claim": "The worker retries three times", "mark": True,
                           "source": "worker.py:12", "read_at": "abc1234"}]
        self.ledger.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
        self.hash_file.write_text(hashlib.sha256(self.ledger.read_bytes()).hexdigest() + "\n")
        self.assertEqual(self.check()[0], 0)
        text = self.printed()
        for entry_id in ["q%d" % n for n in range(1, 10)] + ["c1"]:
            self.assertNotRegex(text, r"(?<!\w)%s(?!\w)" % entry_id)

    def test_the_first_lines_say_that_the_tool_printed_the_file_from_the_ledger(self):
        # Requirement: the file SHALL say in its first lines that the tool printed it from the ledger
        self.every_kind_of_entry()
        head = "\n".join(self.printed().splitlines()[:5]).lower()
        self.assertIn("ledger", head)
        self.assertIn("print", head)

    def test_a_question_asked_again_shows_the_new_decision_and_not_the_one_it_replaces(self):
        # Scenario: A decision that was asked again (ask --replaces leaves the old entry settled)
        old = self.asked_id(scope="product")
        code, out = self.answer(old, choice="b", why="No new key before the service has users")
        self.assertEqual(code, 0, out)
        new_options = {"a": "A key in the service config", "b": "An environment variable"}
        new = self.asked_id(
            scope="product", replaces=old, opened_by=None, option=new_options,
            pro={"a": "Read with the rest of the config", "b": "Set per host"},
            con={"a": "Each deploy sets the key", "b": "Hidden from the config review"})
        code, out = self.answer(new, choice="a", why="The service has users now")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entry(old)["status"], "settled")
        text = self.printed()
        product = self.section(text, "## Product design")
        block = self.block(product, self.QUESTION)
        self.assertTrue(any("A key in the service config" in l for l in self.quoted(block)), "\n".join(block))
        self.assertIn("The service has users now", text)
        self.assertNotIn(self.OPT_B, text)
        self.assertNotIn("No new key before the service has users", text)


class TestEachLevelOpensWithATable(DecisionsFileCase):
    def two_product_decisions(self):
        self.write_checked(
            owner_decision("q1", "product", "Who may change the retry count?",
                           {"a": "Each operator", "b": "Only the service owner"}, "b",
                           "Operators change too much at night.",
                           {"a": "Too many hands on one value", "b": "One person waits on another"}),
            agent_decision("q2", "product", "Does a user see the retry count?",
                           {"a": "Shown on the status page", "b": "Kept internal"}, "a",
                           "Users asked why uploads hang.", {"b": "Users keep asking"},
                           doubt="Users may read the count as a fault."),
        )

    def test_the_product_section_opens_with_a_table_of_a_row_for_each_decision(self):
        # Scenario: A level opens with its table
        self.two_product_decisions()
        rows = self.table(self.section(self.printed(), "## Product design"))
        self.assertEqual(rows[0], ["Decision", "Decided", "By"])
        data = [r for r in rows[1:] if not set("".join(r)) <= set("-: ")]
        self.assertEqual(len(data), 2, rows)
        self.assertEqual([r[-1] for r in data], ["owner", "agent"])

    def test_a_line_of_three_dashes_stands_between_two_decisions_of_a_level(self):
        # Requirement: a `---` line SHALL stand between two decisions of a level
        self.two_product_decisions()
        product = self.section(self.printed(), "## Product design")
        first = next(i for i, l in enumerate(product) if l.startswith("### ") and "Who may change" in l)
        second = next(i for i, l in enumerate(product) if l.startswith("### ") and "Does a user see" in l)
        self.assertIn("---", [l.strip() for l in product[first + 1:second]])

    def test_the_four_levels_stand_in_order_and_each_opens_with_its_table(self):
        # Requirement: the four sections in that order, each opening with a table of Decision, Decided, By
        self.write_checked(
            owner_decision("q1", "product", "Who may change the retry count?",
                           {"a": "Each operator", "b": "Only the service owner"}, "b",
                           "Operators change too much at night.",
                           {"a": "Too many hands on one value", "b": "One person waits on another"}),
            owner_decision("q2", "architecture", "Where does the retry state live?",
                           {"a": "In the job record", "b": "In a side table"}, "a",
                           "The job record already travels with the job.",
                           {"a": "The record grows", "b": "A join on each retry"}),
            owner_decision("q3", "program-design", "Which module holds the backoff?",
                           {"a": "The upload worker", "b": "A shared helper module"}, "b",
                           "Two jobs need the same backoff.",
                           {"a": "A copy in each job", "b": "One more import"}),
            owner_decision("q4", "slices", "Which seam tests the retry?",
                           {"a": "The command line of the worker", "b": "The queue client"}, "a",
                           "The command line reaches the whole retry.",
                           {"a": "A slower test", "b": "Misses the worker loop"}),
        )
        text = self.printed()
        places = [self.heading_index(text, h) for h in LEVELS]
        self.assertEqual(places, sorted(places))
        for heading, question in zip(LEVELS, ("Who may change", "Where does the retry state", "Which module holds",
                                              "Which seam tests")):
            with self.subTest(level=heading):
                lines = self.section(text, heading)
                self.assertEqual(self.table(lines)[0], ["Decision", "Decided", "By"])
                self.assertEqual(len(self.titles(lines, question)), 1, "\n".join(lines))

    def test_a_seam_stands_under_slices_and_tests_after_program_design(self):
        # Scenario: A seam stands under Slices and tests
        self.write_checked(
            owner_decision("q1", "program-design", "Which module holds the backoff?",
                           {"a": "The upload worker", "b": "A shared helper module"}, "b",
                           "Two jobs need the same backoff.",
                           {"a": "A copy in each job", "b": "One more import"}),
            owner_decision("q2", "slices", "Which seam tests the retry?",
                           {"a": "The command line of the worker", "b": "The queue client"}, "a",
                           "The command line reaches the whole retry.",
                           {"a": "A slower test", "b": "Misses the worker loop"}),
        )
        text = self.printed()
        self.assertLess(self.heading_index(text, "## Program design"), self.heading_index(text, "## Slices and tests"))
        self.assertEqual(len(self.titles(self.section(text, "## Slices and tests"), "Which seam tests the retry?")), 1)
        self.assertEqual(self.titles(self.section(text, "## Program design"), "Which seam tests the retry?"), [])

    def test_a_level_with_no_decision_holds_its_heading_and_one_line(self):
        # Scenario: A level with no decision
        self.write_checked(
            owner_decision("q1", "program-design", "Which module holds the backoff?",
                           {"a": "The upload worker", "b": "A shared helper module"}, "b",
                           "Two jobs need the same backoff.",
                           {"a": "A copy in each job", "b": "One more import"}),
        )
        filled = [l for l in self.section(self.printed(), "## Slices and tests") if l.strip()]
        self.assertEqual(len(filled), 1, filled)
        self.assertIn("no decision", filled[0].lower())


class TestADecisionShowsItsAnswer(DecisionsFileCase):
    THREE = {"a": "A key in the service config", "b": "A constant in the code", "c": "A flag of the command line"}
    PROS3 = {"a": "No release to change it", "b": "One place to read", "c": "Set per run"}
    CONS3 = {"a": "Each deploy must set the key", "b": "Each change is a release", "c": "Easy to forget on a run"}
    WHY = "The count must change with no release."

    def test_an_owner_answer_shows_the_decision_the_why_and_the_two_options_not_chosen(self):
        # Scenario: A decision shows what was not chosen
        entry_id = self.asked_id(scope="product", option=self.THREE, pro=self.PROS3, con=self.CONS3)
        code, out = self.answer(entry_id, choice="a", why=self.WHY)
        self.assertEqual(code, 0, out)
        block = self.block(self.section(self.printed(), "## Product design"), self.QUESTION)
        self.assertTrue(any(self.THREE["a"] in l for l in self.quoted(block)), "\n".join(block))
        self.assertTrue(any(self.WHY in l for l in self.why_lines(block)), "\n".join(block))
        items = self.not_chosen(block)
        self.assertEqual(len(items), 2, items)
        for letter in ("b", "c"):
            self.assertTrue(any(self.THREE[letter] in l and self.CONS3[letter] in l for l in items), items)
        self.assertFalse(any(self.THREE["a"] in l for l in items), items)

    def test_a_choice_of_the_agent_shows_its_reason_and_the_option_not_picked_with_its_con(self):
        # Scenario: A choice of the agent shows its reasons
        entry_id = self.chosen_id()
        code, out = self.doubt(entry_id)
        self.assertEqual(code, 0, out)
        block = self.block(self.section(self.printed(), "## Program design"), "Which file holds the parser?")
        self.assertTrue(any("One concern per file." in l for l in self.why_lines(block)), "\n".join(block))
        items = self.not_chosen(block)
        self.assertEqual(len(items), 1, items)
        self.assertIn("util.py", items[0])
        self.assertIn("util.py mixes the parser with the helpers.", items[0])

    def test_a_kept_decision_shows_the_reason_of_the_keep(self):
        # Scenario: A kept decision shows why it was kept
        self.write_checked(
            owner_decision("q1", "architecture", "Where does the retry state live?",
                           {"a": "In the job record", "b": "In a side table"}, "a",
                           "The job record already travels with the job.",
                           {"a": "The record grows", "b": "A join on each retry"}, status="replaced"),
            agent_decision("q2", "program-design", "Which file holds the parser?",
                           {"a": "parse.py", "b": "util.py"}, "a", "One concern per file.",
                           {"b": "util.py mixes the parser with the helpers."}, doubt=self.DOUBT,
                           opened_by="q1", second_look="q3"),
            owner_decision("q3", "architecture", "Where does the retry state live now?",
                           {"a": "In the job record", "b": "In a side table"}, "b",
                           "The record grew too large.",
                           {"a": "The record grows", "b": "A join on each retry"}, replaces="q1"),
        )
        code, out = self.keep("q2")
        self.assertEqual(code, 0, out)
        block = self.block(self.section(self.printed(), "## Program design"), "Which file holds the parser?")
        self.assertIn(self.KEEP_WHY, "\n".join(block))


class TestTheLeastConfidentChoicesStandFirst(DecisionsFileCase):
    def test_the_least_confident_section_stands_first_with_the_one_choice_that_holds_a_doubt(self):
        # Scenario: The least-confident choices come first
        doubt = "The status page may not have room for one more number."
        self.write_checked(
            agent_decision("q1", "product", "Does a user see the retry count?",
                           {"a": "Shown on the status page", "b": "Kept internal"}, "a",
                           "Users asked why uploads hang.", {"b": "Users keep asking"}, doubt=doubt),
            agent_decision("q2", "architecture", "Where does the retry state live?",
                           {"a": "In the job record", "b": "In a side table"}, "a",
                           "The job record already travels with the job.", {"b": "A join on each retry"}),
            agent_decision("q3", "program-design", "Which module holds the backoff?",
                           {"a": "The upload worker", "b": "A shared helper module"}, "b",
                           "Two jobs need the same backoff.", {"a": "A copy in each job"}),
        )
        text = self.printed()
        self.assertLess(self.heading_index(text, "## Least confident"), self.heading_index(text, "## Product design"))
        least = "\n".join(self.section(text, "## Least confident"))
        self.assertIn("Does a user see the retry count?", least)
        self.assertIn("Shown on the status page", least)
        self.assertIn(doubt, least)
        self.assertNotIn("Where does the retry state live?", least)
        self.assertNotIn("Which module holds the backoff?", least)

    def test_choices_of_the_agent_with_no_doubt_are_refused_and_no_file_is_written(self):
        # Scenario: Choices with no doubt
        self.write_checked(
            agent_decision("q1", "program-design", "Which file holds the parser?",
                           {"a": "parse.py", "b": "util.py"}, "a", "One concern per file.",
                           {"b": "util.py mixes the parser with the helpers."}),
            agent_decision("q2", "program-design", "Which module holds the backoff?",
                           {"a": "The upload worker", "b": "A shared helper module"}, "b",
                           "Two jobs need the same backoff.", {"a": "A copy in each job"}),
        )
        code, out = self.decisions()
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertIn("doubt", out.lower())
        self.assertFalse(self.decisions_file.exists())

    def test_a_ledger_of_owner_answers_only_says_that_the_agent_made_no_choice(self):
        # Scenario: A ledger with no choice of the agent
        self.write_checked(
            owner_decision("q1", "product", "Who may change the retry count?",
                           {"a": "Each operator", "b": "Only the service owner"}, "b",
                           "Operators change too much at night.",
                           {"a": "Too many hands on one value", "b": "One person waits on another"}),
            owner_decision("q2", "program-design", "Which module holds the backoff?",
                           {"a": "The upload worker", "b": "A shared helper module"}, "b",
                           "Two jobs need the same backoff.",
                           {"a": "A copy in each job", "b": "One more import"}),
        )
        code, out = self.decisions()
        self.assertEqual(code, 0, out)
        least = "\n".join(self.section(self.decisions_file.read_text(encoding="utf-8"), "## Least confident")).lower()
        self.assertIn("agent", least)
        self.assertIn("no choice", least)


class TestADecisionChangedInTheBuild(DecisionsFileCase):
    OPTIONS = {"a": "Only the service owner", "b": "Each operator"}
    CONS = {"a": "One person waits on another", "b": "Too many hands on one value"}
    QUESTION_P = "Who may change the retry count?"

    def test_a_product_decision_replaced_in_the_build_stands_in_its_own_section(self):
        # Scenario: A decision changed in the build
        self.write_checked(
            owner_decision("q1", "product", self.QUESTION_P, self.OPTIONS, "a",
                           "Operators change too much at night.", self.CONS),
        )
        code, out = self.replace("q1", phase="build", scope="product", question=self.QUESTION_P,
                                 option=self.OPTIONS, choice="b", by="owner",
                                 why="The night shift needs to change it now.")
        self.assertEqual(code, 0, out)
        text = self.printed()
        least = self.heading_index(text, "## Least confident")
        changed_at = self.heading_index(text, "## Changed in the build")
        self.assertLess(least, changed_at)
        changed = "\n".join(self.section(text, "## Changed in the build"))
        self.assertIn(self.QUESTION_P, changed)
        self.assertIn(self.OPTIONS["a"], changed)
        self.assertIn(self.OPTIONS["b"], changed)
        self.assertIn("owner", changed)
        product = self.section(text, "## Product design")
        block = self.block(product, self.QUESTION_P)
        quoted = self.quoted(block)
        self.assertTrue(any(self.OPTIONS["b"] in l for l in quoted), "\n".join(block))
        self.assertFalse(any(self.OPTIONS["a"] in l for l in quoted), "\n".join(block))
        self.assertNotIn("Operators change too much at night.", "\n".join(product))

    def test_a_plan_of_the_phase_idea_holds_no_section_for_the_build(self):
        # Scenario: No section for the build in a plan (an idea-phase replacement included)
        self.write_checked(
            owner_decision("q1", "product", self.QUESTION_P, self.OPTIONS, "a",
                           "Operators change too much at night.", self.CONS),
        )
        code, out = self.replace("q1", phase="idea", scope="product", question=self.QUESTION_P,
                                 option=self.OPTIONS, choice="b", by="owner",
                                 why="The night shift needs to change it now.",
                                 predicted_answer="b", predicted_outcome="none")
        self.assertEqual(code, 0, out)
        self.assertTrue(all(e["phase"] == "idea" for e in self.entries()))
        text = self.printed()
        self.assertNotIn("## Changed in the build", [l.strip() for l in text.splitlines()])
        self.assertIn("## Product design", [l.strip() for l in text.splitlines()])


class TestTheDecisionsFileFollowsTheLedger(DecisionsFileCase):
    """Slice S5 of idea-stages-and-ledger: each write prints decisions.md again, and check reads it."""

    QUESTION_P = "Who may change the retry count?"
    OPTIONS_P = {"a": "Only the service owner", "b": "Each operator"}
    CONS_P = {"a": "One person waits on another", "b": "Too many hands on one value"}
    QUESTION_D = "Which file holds the parser?"
    OPTIONS_D = {"a": "parse.py", "b": "util.py"}
    QUESTION_E = "Which module holds the backoff?"

    def product_decision(self):
        return owner_decision("q1", "product", self.QUESTION_P, self.OPTIONS_P, "a",
                              "Operators change too much at night.", self.CONS_P)

    def quoted_of(self, text, heading, question):
        return self.quoted(self.block(self.section(text, heading), question))

    def test_a_replace_with_an_answer_on_a_product_decision_prints_the_file_again(self):
        # Scenario: A write prints the file again
        self.write_checked(self.product_decision())
        before = self.printed()
        self.assertTrue(any(self.OPTIONS_P["a"] in l for l in self.quoted_of(before, "## Product design", self.QUESTION_P)))
        code, out = self.replace("q1", phase="idea", scope="product", question=self.QUESTION_P,
                                 option=self.OPTIONS_P, choice="b", by="owner",
                                 why="The night shift needs to change it now.",
                                 predicted_answer="b", predicted_outcome="none")
        self.assertEqual(code, 0, out)
        text = self.decisions_file.read_text(encoding="utf-8")
        quoted = self.quoted_of(text, "## Product design", self.QUESTION_P)
        self.assertTrue(any(self.OPTIONS_P["b"] in l for l in quoted), text)
        self.assertFalse(any(self.OPTIONS_P["a"] in l for l in quoted), text)
        self.assertIn("The night shift needs to change it now.", text)
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_a_replace_of_the_one_choice_with_a_doubt_prints_and_says_no_choice_holds_a_doubt(self):
        # Scenario: A write that leaves no doubt
        self.write_checked(
            agent_decision("q1", "program-design", self.QUESTION_D, self.OPTIONS_D, "a",
                           "One concern per file.", {"b": "util.py mixes the parser with the helpers."},
                           doubt=self.DOUBT),
            agent_decision("q2", "architecture", "Where does the retry state live?",
                           {"a": "In the job record", "b": "In a side table"}, "a",
                           "The job record already travels with the job.", {"b": "A join on each retry"}),
        )
        self.assertIn(self.DOUBT, "\n".join(self.section(self.printed(), "## Least confident")))
        code, out = self.replace("q1", phase="idea", scope="program-design", question=self.QUESTION_D,
                                 option=self.OPTIONS_D, choice="b", by="agent",
                                 why="The helpers already parse the other files.",
                                 predicted_answer="b", predicted_outcome="none")
        self.assertEqual(code, 0, out)
        self.assertNotIn("Traceback", out)
        text = self.decisions_file.read_text(encoding="utf-8")
        quoted = self.quoted_of(text, "## Program design", self.QUESTION_D)
        self.assertTrue(any(self.OPTIONS_D["b"] in l for l in quoted), text)
        self.assertFalse(any(self.OPTIONS_D["a"] in l for l in quoted), text)
        least = "\n".join(self.section(text, "## Least confident"))
        self.assertNotIn(self.DOUBT, least)
        self.assertIn("no choice", least.lower())
        self.assertIn("doubt", least.lower())

    def test_each_write_command_prints_the_file_again(self):
        # Requirement: each command that writes the ledger prints the file again in the same call
        self.write_checked(self.product_decision())
        self.printed()
        steps = [
            ("ask", lambda: self.ask(scope="architecture", question="Where does the retry state live?",
                                     option={"a": "In the job record", "b": "In a side table"})),
            ("answer", lambda: self.answer("q2", choice="b", by="owner", why="The record grew too large.")),
            ("choice", lambda: self.choice(scope="program-design", question=self.QUESTION_E,
                                           option={"a": "The upload worker", "b": "A shared helper module"},
                                           pick="b", con={"a": "A copy in each job"})),
            ("doubt", lambda: self.doubt("q3")),
        ]
        for name, run in steps:
            with self.subTest(command=name):
                code, out = run()
                self.assertEqual(code, 0, out)
                code, out = self.check()
                self.assertEqual(code, 0, out)
        text = self.decisions_file.read_text(encoding="utf-8")
        architecture = self.block(self.section(text, "## Architecture design"), "Where does the retry state live?")
        self.assertTrue(any("In a side table" in l for l in self.quoted(architecture)), text)
        program = self.block(self.section(text, "## Program design"), self.QUESTION_E)
        self.assertTrue(any("A shared helper module" in l for l in self.quoted(program)), text)
        self.assertIn(self.DOUBT, "\n".join(self.section(text, "## Least confident")))

    def test_a_hand_edit_of_one_word_of_the_decisions_file_fails_check_and_names_it(self):
        # Scenario: A hand edit of the decisions file
        self.write_checked(self.product_decision())
        text = self.printed()
        self.assertIn("Operators change too much at night.", text)
        self.decisions_file.write_text(text.replace("Operators change too much at night.",
                                                    "Operators change too much at noon."), encoding="utf-8")
        edited = self.decisions_file.read_bytes()
        before = self.files()
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertIn("decisions.md", out)
        self.assertEqual(self.files(), before)
        self.assertEqual(self.decisions_file.read_bytes(), edited)

    def test_check_on_a_sound_ledger_with_no_decisions_file_exits_0_and_writes_none(self):
        # Scenario: A ledger with no decisions file (guard: check passes and writes no file today)
        self.write_ledger(self.product_decision())
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertFalse(self.decisions_file.exists())

    def test_a_write_on_a_ledger_with_no_decisions_file_writes_none(self):
        # Requirement: the print follows a write only "when a decisions.md stands beside the ledger"
        # (guard: no write prints the file today)
        self.write_ledger(self.product_decision())
        code, out = self.replace("q1", phase="idea", scope="product", question=self.QUESTION_P,
                                 option=self.OPTIONS_P, choice="b", by="owner",
                                 why="The night shift needs to change it now.",
                                 predicted_answer="b", predicted_outcome="none")
        self.assertEqual(code, 0, out)
        self.assertFalse(self.decisions_file.exists())
        self.assertEqual(self.check()[0], 0)

    def test_check_exits_0_right_after_decisions_has_printed_the_file(self):
        # Done when: `check` exits 0 on a folder right after `decisions` has printed its file
        # (guard: check does not read the file today)
        self.write_checked(
            self.product_decision(),
            agent_decision("q2", "program-design", self.QUESTION_D, self.OPTIONS_D, "a",
                           "One concern per file.", {"b": "util.py mixes the parser with the helpers."},
                           doubt=self.DOUBT, opened_by="q1"),
        )
        self.printed()
        code, out = self.check()
        self.assertEqual(code, 0, out)


class TestAnIdInTheDecisionsFile(DecisionsFileCase, LintCase):
    def test_lint_names_the_decisions_file_and_the_line_of_an_id_in_a_reason(self):
        # Scenario: An id in the decisions file
        reason = "It follows the answer of q1 on who may change the count."
        self.write_checked(
            owner_decision("q1", "product", "Who may change the retry count?",
                           {"a": "Each operator", "b": "Only the service owner"}, "b",
                           "Operators change too much at night.",
                           {"a": "Too many hands on one value", "b": "One person waits on another"}),
            agent_decision("q2", "program-design", "Which file holds the parser?",
                           {"a": "parse.py", "b": "util.py"}, "a", reason,
                           {"b": "util.py mixes the parser with the helpers."}, doubt=self.DOUBT,
                           opened_by="q1"),
        )
        lines = self.printed().splitlines()
        hits = [n for n, l in enumerate(lines, 1) if re.search(r"(?<!\w)q1(?!\w)", l)]
        self.assertEqual(len(hits), 1, "\n".join(lines))
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"decisions\.md:%d\b" % hits[0])
        self.assertIn("q1", out)


class TestTheSameLetterWithOtherWordsMarks(SecondLookCase):
    """Fix round after verify of idea-stages-and-ledger, finding 2: the tool compares the words of
    the picked option, not only its letter."""

    def stored_ledger(self):
        """q1 picked a=Postgres; q2 is settled and opened by q1."""
        self.write_ledger(
            ledger_entry("q1", "idea", "settled", opened_by="idea", question="Store?",
                         options={"a": "Postgres", "b": "MySQL"}, answer=owner_answer("a")),
            ledger_entry("q2", "idea", "settled", opened_by="q1", question="Driver?"),
        )

    def replace_with_sqlite(self):
        code, out = self.replace("q1", question="Store?", option={"a": "SQLite", "b": "MySQL"},
                                 choice="a", by="owner", why="The owner wants one file and no server.")
        self.assertEqual(code, 0, out)
        return self.entries()[-1]["id"]

    def test_the_same_letter_with_another_option_text_marks_the_entry_below(self):
        # Requirement: A replaced decision marks what it opened ("settled with another answer than
        # the replaced entry held"); Requirement: The same answer marks nothing (only "the same
        # choice in the same words")
        self.stored_ledger()
        new = self.replace_with_sqlite()
        self.assertEqual(self.entry(new)["replaces"], "q1")
        self.assertEqual(self.look("q2"), new)
        self.assertEqual(self.entry("q2")["status"], "settled")
        self.assertEqual(self.check()[0], 0)

    def test_settled_lists_the_entry_below_after_the_same_letter_with_other_words(self):
        # Requirement: A replaced decision marks what it opened; a marked entry waits for a second look
        self.stored_ledger()
        self.replace_with_sqlite()
        code, out = self.settled()
        self.assertEqual(code, 1, out)
        self.assertIn("second look", self.line_of(out, "q2"))


class TestADecisionReplacedTwice(SecondLookCase):
    """Fix round after verify of idea-stages-and-ledger, finding 3."""

    def replace_twice(self):
        """q1 is replaced with the same answer, and that entry with another answer; return its id."""
        code, out = self.replace("q1", choice="b", by="owner", why="The owner keeps the answer.")
        self.assertEqual(code, 0, out)
        second = self.entries()[-1]["id"]
        self.assertIsNone(self.look("q2"))
        code, out = self.replace(second, choice="a", by="owner", why="The owner wants the change after all.")
        self.assertEqual(code, 0, out)
        last = self.entries()[-1]["id"]
        self.assertEqual(self.entry(last)["replaces"], second)
        return last

    def test_a_decision_replaced_twice_marks_what_its_first_entry_opened(self):
        # Scenario: A decision replaced twice marks what its first entry opened
        self.write_ledger(
            ledger_entry("q1", "idea", "settled", opened_by="idea"),
            ledger_entry("q2", "idea", "settled", opened_by="q1"),
        )
        last = self.replace_twice()
        self.assertEqual(self.look("q2"), last)
        self.assertEqual(self.entry("q2")["status"], "settled")
        code, out = self.settled()
        self.assertEqual(code, 1, out)
        self.assertIn("second look", self.line_of(out, "q2"))
        self.assertEqual(self.check()[0], 0)

    def test_after_two_replacements_an_entry_below_a_marked_child_holds_no_mark(self):
        # Scenario: Only the entries that the replaced entry opened are marked (still true when the
        # decision was replaced twice)
        self.write_ledger(
            ledger_entry("q1", "idea", "settled", opened_by="idea"),
            ledger_entry("q2", "idea", "settled", opened_by="q1"),
            ledger_entry("q3", "idea", "settled", opened_by="q2"),
        )
        last = self.replace_twice()
        self.assertEqual(self.look("q2"), last)
        self.assertIsNone(self.look("q3"))


class TestRefusalsOfAChoiceWithCons(ChoiceReasonCase):
    """Fix round after verify of idea-stages-and-ledger, point 4: guards of refusals that exist."""

    def test_a_reason_against_the_picked_option_is_refused_and_names_its_letter(self):
        # Scenario: A reason against the picked option (guard)
        before = self.files()
        code, out = self.choice(option={"a": "parse.py", "b": "util.py"}, pick="a",
                                con={"b": "util.py mixes the parser with the helpers.",
                                     "a": "parse.py is one more file."})
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertRegex(out, r"(?<![\w-])a(?![\w-])")
        self.assertEqual(self.entries(), [])
        self.assertEqual(self.files(), before)

    def test_two_reasons_against_one_option_are_refused_and_name_its_letter(self):
        # Scenario: Two reasons against one option (guard)
        before = self.files()
        argv = self.args("choice", dict(
            phase="idea", scope="program-design", question="Which file holds the parser?",
            option={"a": "parse.py", "b": "util.py"}, pick="a", reason="One concern per file.",
            predicted_outcome="One new test file", opened_by="idea",
        ))
        argv += ["--con", "b=util.py mixes the parser with the helpers.",
                 "--con", "b=util.py is read by every module."]
        code, out = self.tool(*argv)
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertRegex(out, r"(?<![\w-])b(?![\w-])")
        self.assertEqual(self.entries(), [])
        self.assertEqual(self.files(), before)


class TestTheDecisionsCommandRefusesAnArchivedChange(DecisionsFileCase):
    """Fix round after verify of idea-stages-and-ledger, point 4: a guard of a refusal that exists."""

    def test_decisions_on_an_archived_change_folder_exits_1_and_writes_no_file(self):
        # Scenario: An archived change folder (guard)
        self.write_checked(
            owner_decision("q1", "product", "Who may change the retry count?",
                           {"a": "Each operator", "b": "Only the service owner"}, "b",
                           "Operators change too much at night.",
                           {"a": "Too many hands on one value", "b": "One person waits on another"}),
        )
        folder = self.tmp / "openspec" / "changes" / "archive" / "2026-01-01-old-change"
        folder.mkdir(parents=True)
        shutil.copy(self.ledger, folder / "questions.yaml")
        shutil.copy(self.hash_file, folder / "questions.yaml.sha256")
        before = self.snapshot(folder)
        code, out = self.tool("decisions", "--run", str(folder))
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertFalse((folder / "decisions.md").exists())
        self.assertEqual(self.snapshot(folder), before)


class KeptRecordCase(DecisionsFileCase):
    """Fix round 2 after verify of idea-stages-and-ledger, finding 1: every keep of an entry stays on
    record. `kept` is a list of records, the oldest first; the tests read the values of a record,
    not its keys.

    The chain of the spec (scenario "A decision replaced twice marks what its first entry opened"):
    q1 opens q2; q1 is replaced with another answer (the first replacing entry), q2 is kept; that
    entry is replaced again with another answer (the second replacing entry), which marks q2 again.
    """

    T_KEEP_1 = "2026-12-06T12:05:00Z"
    T_KEEP_2 = "2026-12-06T12:15:00Z"
    KEEP_WHY_2 = "The parser still stands alone after the second change of the config."

    def records(self, entry_id):
        kept = self.entry(entry_id).get("kept")
        self.assertIsInstance(kept, list, self.entry(entry_id))
        for record in kept:
            self.assertIsInstance(record, dict, kept)
        return kept

    def values(self, record):
        return [norm(v) for v in record.values()]

    def start(self, q1=None, q2=None):
        """q1 settled by the owner; q2, a choice of the agent, opened by q1."""
        self.write_ledger(
            q1 or ledger_entry("q1", "idea", "settled", opened_by="idea"),
            q2 or ledger_entry("q2", "idea", "settled", kind="choice", opened_by="q1",
                               predicted_answer=None, answer=agent_answer()),
        )

    def replace_with_another_answer(self, old_id, choice, **over):
        code, out = self.replace(old_id, choice=choice, by="owner",
                                 why="The owner changed the answer again.", **over)
        self.assertEqual(code, 0, out)
        new = self.entries()[-1]["id"]
        self.assertEqual(self.entry(new)["replaces"], old_id)
        return new

    def keep_at(self, entry_id, at, why):
        self.now = at
        code, out = self.keep(entry_id, why=why)
        self.assertEqual(code, 0, out)

    def kept_once(self, **over):
        """q1 replaced with another answer, q2 kept; return the id of the first replacing entry."""
        first = self.replace_with_another_answer("q1", "a", **over)
        self.assertEqual(self.look("q2"), first)
        self.keep_at("q2", self.T_KEEP_1, self.KEEP_WHY)
        return first

    def marked_again(self, first, **over):
        """The first replacing entry is replaced once more with another answer; return its id."""
        return self.replace_with_another_answer(first, "b", **over)


class TestEveryKeepOfAnEntryStaysOnRecord(KeptRecordCase):
    def test_after_one_keep_kept_holds_one_record_with_the_replacing_entry_and_the_reason(self):
        # Scenario: A marked choice is kept (on the chain that the two scenarios below start from)
        self.start()
        first = self.kept_once()
        records = self.records("q2")
        self.assertEqual(len(records), 1, records)
        values = self.values(records[0])
        self.assertIn(first, values)
        self.assertIn(self.KEEP_WHY, values)
        self.assertIn(self.T_KEEP_1, values)
        self.assertIsNone(self.look("q2"))

    def test_a_kept_entry_marked_again_holds_the_newest_mark_and_the_record_of_the_first_keep(self):
        # Scenario: A kept entry is marked again
        self.start()
        first = self.kept_once()
        before = self.records("q2")
        self.assertEqual(len(before), 1, before)
        second = self.marked_again(first)
        self.assertEqual(self.look("q2"), second)
        after = self.records("q2")
        self.assertEqual(after, before)
        values = self.values(after[0])
        self.assertIn(first, values)
        self.assertIn(self.KEEP_WHY, values)
        self.assertEqual(self.entry("q2")["status"], "settled")
        self.assertEqual(self.check()[0], 0)

    def test_a_second_keep_adds_a_record_after_the_first(self):
        # Scenario: A second keep adds a record
        self.start()
        first = self.kept_once()
        second = self.marked_again(first)
        self.keep_at("q2", self.T_KEEP_2, self.KEEP_WHY_2)
        self.assertIsNone(self.look("q2"))
        records = self.records("q2")
        self.assertEqual(len(records), 2, records)
        old, new = (self.values(r) for r in records)
        self.assertIn(first, old)
        self.assertIn(self.KEEP_WHY, old)
        self.assertIn(self.T_KEEP_1, old)
        self.assertNotIn(self.KEEP_WHY_2, old)
        self.assertIn(second, new)
        self.assertIn(self.KEEP_WHY_2, new)
        self.assertIn(self.T_KEEP_2, new)
        self.assertNotIn(self.KEEP_WHY, new)
        self.assertEqual(self.check()[0], 0)


class TestADecisionKeptTwiceShowsItsNewestReason(KeptRecordCase):
    QUESTION_Q2 = "Which file holds the parser?"

    def test_the_decision_holds_the_reason_of_the_second_keep_and_not_of_the_first(self):
        # Scenario: A decision kept twice shows its newest reason
        options = {"a": "In the job record", "b": "In a side table"}
        cons = {"a": "The record grows", "b": "A join on each retry"}
        self.start(
            q1=owner_decision("q1", "architecture", "Where does the retry state live?", options, "a",
                              "The job record already travels with the job.", cons),
            q2=agent_decision("q2", "program-design", self.QUESTION_Q2, {"a": "parse.py", "b": "util.py"}, "a",
                              "One concern per file.", {"b": "util.py mixes the parser with the helpers."},
                              doubt=self.DOUBT, opened_by="q1"),
        )
        self.assertEqual(self.check()[0], 0)
        shape = dict(scope="architecture", question="Where does the retry state live?", option=options,
                     background="The plan needs this answer.", con=cons)
        first = self.replace_with_another_answer("q1", "b", **shape)
        self.assertEqual(self.look("q2"), first)
        self.keep_at("q2", self.T_KEEP_1, self.KEEP_WHY)
        self.replace_with_another_answer(first, "a", **shape)
        self.keep_at("q2", self.T_KEEP_2, self.KEEP_WHY_2)
        # The ledger holds a choice that was kept twice: two records of a keep (the WHEN of the
        # scenario; the tool of today overwrites the first keep, so its print shows the newest reason).
        self.assertEqual(len(self.records("q2")), 2, self.entry("q2").get("kept"))
        block = "\n".join(self.block(self.section(self.printed(), "## Program design"), self.QUESTION_Q2))
        self.assertIn(self.KEEP_WHY_2, block)
        self.assertNotIn(self.KEEP_WHY, block)


class TestADoubtOnAQuestionThatTheAgentAnswered(DecisionsFileCase):
    """Fix round 2 after verify of idea-stages-and-ledger, finding 3: a doubt on every decision that
    the agent settled. Both tests are guards: the behaviour exists before the round."""

    AGENT_WHY = "A key in the config needs no release."

    def answered_by_the_agent(self):
        entry_id = self.asked_id()
        code, out = self.answer(entry_id, choice="a", by="agent", why=self.AGENT_WHY)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entry(entry_id)["kind"], "question")
        self.assertEqual(self.entry(entry_id)["answer"]["by"], "agent")
        return entry_id

    def test_a_doubt_on_a_question_that_the_agent_answered_is_written_and_the_answer_stays(self):
        # Scenario: A doubt on a question that the agent answered (guard)
        entry_id = self.answered_by_the_agent()
        answer = self.entry(entry_id)["answer"]
        code, out = self.doubt(entry_id)
        self.assertEqual(code, 0, out)
        entry = self.entry(entry_id)
        self.assertEqual(entry.get("doubt"), self.DOUBT)
        self.assertEqual(entry["answer"], answer)
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(self.check()[0], 0)

    def test_a_question_that_the_agent_answered_with_a_doubt_is_on_the_least_confident_list(self):
        # Scenario: A question that the agent answered is on the list (guard)
        entry_id = self.answered_by_the_agent()
        code, out = self.doubt(entry_id)
        self.assertEqual(code, 0, out)
        least = "\n".join(self.section(self.printed(), "## Least confident"))
        self.assertIn(self.QUESTION, least)
        self.assertIn(self.OPT_A, least)
        self.assertIn(self.DOUBT, least)


# ---------------------------------------------------------------------------
# Slice S1 of idea-seams-and-program-design: a critical mark, from the command to the decisions file.
#
# Assumptions of these tests (the spec leaves them open; the code writer follows them):
#
# - `critical add --run <folder> --behaviour <name> --criterion <criterion> --why <text>`; the
#   criterion is one of `money`, `lost-data`, `security` and `public-contract`, or (slice S9 of
#   build-stages-and-tests) a criterion of the project. An unknown criterion is a refusal since
#   that slice: exit 1, the output lists the criteria that the command accepts, and nothing is
#   written (it was a wrong call of argparse, exit 2, before).
# - The `at` of a mark is the clock of the tool, which LEDGER_NOW overrides.
# - A refusal (exit 1) names its cause: the word `why` for an empty why, and the behaviour for a
#   second mark on it.
# - `check` names a broken mark by its behaviour; a mark with no behaviour is named by the word
#   `critical` and the word `behaviour` on one fail line.
# - The criterion cell of the table holds the criterion as written in the ledger (`money`,
#   `security`), and the `Marked by` cell holds the `by` of the mark.

BEFORE_CRITICAL = "before_critical.yaml"
BEFORE_CRITICAL_PRINT = "before_critical.decisions.md"
CRITICAL_HEADER = ["Behaviour", "Criterion", "Why", "Marked by"]
NO_MARK_LINE = "No behaviour of this change is marked as critical."
MARK_KEYS = ["behaviour", "criterion", "why", "by", "at", "dropped_by", "dropped_why", "dropped_at"]


class CriticalCase(DecisionsFileCase):
    """A run folder that `init` started; marks are written by `critical add`."""

    READ = "Who may read a stored file"
    READ_WHY = "A wrong check shows a private file to a stranger."
    REFUND = "A refund of a failed upload"
    REFUND_WHY = "A wrong sum pays out money that is not owed."

    def critical_add(self, behaviour, criterion, why, *extra):
        return self.tool("critical", "add", "--run", str(self.run_dir), "--behaviour", behaviour,
                         "--criterion", criterion, "--why", why, *extra)

    def marks(self):
        data = self.load()
        self.assertIn("critical", data, "the ledger holds no list critical")
        return data["critical"]

    def critical_block(self, text):
        """The lines of `### Critical behaviours`, which must be the last `###` block of `## Product design`."""
        product = self.section(text, "## Product design")
        titles = [i for i, l in enumerate(product) if l.startswith("### ")]
        self.assertTrue(titles, "## Product design holds no ### block:\n" + text)
        self.assertEqual(product[titles[-1]].strip(), "### Critical behaviours",
                         "## Product design does not end with ### Critical behaviours:\n" + "\n".join(product))
        return product[titles[-1] + 1:]

    def critical_rows(self, text):
        rows = self.table(self.critical_block(text))
        self.assertEqual(rows[0], CRITICAL_HEADER, rows)
        return [r for r in rows[1:] if not set("".join(r)) <= set("-: ")]

    def assert_fail_names(self, out, *words):
        """A `fail:` line of `check` holds each word."""
        fails = [l for l in out.splitlines() if l.startswith("fail:")]
        self.assertTrue(any(all(w in l for w in words) for l in fails),
                        "no fail line names %s:\n%s" % (words, out))

    def write_marks(self, *marks):
        """A ledger written by hand with the list critical and a hash that matches it."""
        data = {"idea": "Stored files are shared by link", "idea_history": [], "claims": [],
                "critical": list(marks), "entries": []}
        self.ledger.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True))
        self.hash_file.write_text(hashlib.sha256(self.ledger.read_bytes()).hexdigest() + "\n")

    def mark(self, behaviour, criterion="security", by="agent", **extra):
        return {"behaviour": behaviour, "criterion": criterion, "why": "A wrong check leaks a file.",
                "by": by, "at": "2026-12-06T12:00:00Z", "dropped_by": None, "dropped_why": None,
                "dropped_at": None, **extra}

    # A criterion of the project (slice S9 of build-stages-and-tests): a scratch git repo beside the
    # run folder, with an i2c.yaml that names the test strategy document and the document itself.
    STRATEGY = "docs/test-strategy.md"
    DESTRUCTIVE = "destructive operation"
    DESTRUCTIVE_LINE = "- destructive operation: a command that deletes resources outside the repo"
    AVAILABILITY_LINE = "- availability: the service that people depend on stays up"
    DELETE = "The cleanup deletes the buckets of a test run"
    DELETE_WHY = "A wrong match deletes a bucket that another team still uses."
    FOUR = ("money", "lost-data", "security", "public-contract")

    def strategy_repo(self, criteria=None, not_tested=(), key=STRATEGY, config=True,
                      document=True):
        """A git repo at <tmp>/repo. Its i2c.yaml names `key` as `repo.test_strategy` (no key when
        `key` is None, no i2c.yaml when `config` is False). The document at docs/test-strategy.md
        (none when `document` is False) holds the four sections; `criteria` are the lines of its
        last section (the line of `destructive operation` when None), `not_tested` are more lines
        of its section `## Not tested`."""
        repo = self.tmp / "repo"
        repo.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=repo, env=self.env(), check=True)
        if config:
            text = "version: 5\nrepo:\n  specs: on\n"
            if key is not None:
                text += '  test_strategy: "%s"\n' % key
            (repo / "i2c.yaml").write_text(text, encoding="utf-8")
        if document:
            lines = [
                "# Test strategy", "",
                "## Kinds of test", "",
                "| Kind | Runs against | Where | Catches | Misses | Costs |",
                "| --- | --- | --- | --- | --- | --- |",
                "| Unit | one process | `tests/unit/` | a wrong branch | a wrong call of the cloud API "
                "| seconds |", "",
                "## Outside systems", "",
                "| System | Stand-in |", "| --- | --- |",
                "| The cloud API | a fake in `tests/fakes/` |", "",
                "## Not tested", "",
                "- The speed of the cloud API: no test reaches the real service.",
                *not_tested, "",
                "## Criteria of a critical behaviour", "",
                *([self.DESTRUCTIVE_LINE] if criteria is None else criteria),
            ]
            (repo / "docs").mkdir()
            (repo / self.STRATEGY).write_text("\n".join(lines) + "\n", encoding="utf-8")
        return repo

    def critical_add_in(self, cwd, behaviour, criterion, why, *extra):
        return self.tool("critical", "add", "--run", str(self.run_dir), "--behaviour", behaviour,
                         "--criterion", criterion, "--why", why, *extra, cwd=cwd)

    def check_in(self, cwd):
        return self.tool("check", "--run", str(self.run_dir), cwd=cwd)

    def mark_values(self, mark):
        return {key: mark.get(key) for key in ("behaviour", "criterion", "criterion_from", "why", "by")}

    def assert_refused_with_the_list(self, code, out, before, accepted):
        """Exit 1, each accepted criterion in the output, and no file of the run folder changed."""
        self.assertEqual(code, 1, out)
        for criterion in accepted:
            self.assertIn(criterion, out, "the refusal does not list `%s`" % criterion)
        self.assertEqual(self.snapshot(self.run_dir), before)


class TestACriticalMarkIsARecordOfTheLedger(CriticalCase):
    """ledger-tool: A critical mark is a record of the ledger."""

    def test_a_mark_is_added_with_its_values_and_by_agent(self):
        # Scenario: A mark is added
        code, out = self.critical_add(self.READ, "security", self.READ_WHY)
        self.assertEqual(code, 0, out)
        marks = self.marks()
        self.assertEqual(len(marks), 1, marks)
        self.assertEqual(list(marks[0]), MARK_KEYS)
        self.assertEqual(marks[0], {
            "behaviour": self.READ, "criterion": "security", "why": self.READ_WHY, "by": "agent",
            "at": self.T_ASK, "dropped_by": None, "dropped_why": None, "dropped_at": None})
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_each_of_the_four_criteria_is_taken(self):
        # Requirement: the criterion is one of money, lost-data, security and public-contract
        for number, criterion in enumerate(("money", "lost-data", "security", "public-contract")):
            code, out = self.critical_add("Behaviour %d" % number, criterion, "It matters.")
            self.assertEqual(code, 0, out)
        self.assertEqual([m["criterion"] for m in self.marks()],
                         ["money", "lost-data", "security", "public-contract"])
        self.assertEqual(self.check()[0], 0)

    def test_an_unknown_criterion_exits_1_lists_what_it_accepts_and_writes_no_record(self):
        # Scenario: An unknown criterion
        # Fails when: `critical add --criterion important` in a repo whose document lists no `important` is a wrong call with exit 2, or its refusal leaves out a criterion that the command accepts there, the four or `destructive operation`, or a record is written
        repo = self.strategy_repo()
        before = self.snapshot(self.run_dir)
        code, out = self.critical_add_in(repo, self.READ, "important", self.READ_WHY)
        self.assert_refused_with_the_list(code, out, before, self.FOUR + (self.DESTRUCTIVE,))

    def test_a_mark_on_a_ledger_from_before_creates_the_list(self):
        # Scenario: A mark on a ledger from before
        self.place(BEFORE_CRITICAL)
        self.assertNotIn("critical", self.load())
        code, out = self.critical_add(self.READ, "security", self.READ_WHY)
        self.assertEqual(code, 0, out)
        marks = self.marks()
        self.assertEqual(len(marks), 1, marks)
        self.assertEqual((marks[0]["behaviour"], marks[0]["criterion"], marks[0]["why"], marks[0]["by"]),
                         (self.READ, "security", self.READ_WHY, "agent"))
        self.assertEqual(len(self.load()["entries"]), 2)
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_the_list_critical_stands_after_claims(self):
        # Names of the interface sheet: the list critical, after claims
        self.assertEqual(self.critical_add(self.READ, "security", self.READ_WHY)[0], 0)
        self.assertEqual(list(self.load()), ["idea", "idea_history", "claims", "critical", "entries"])


class TestAnEmptyOrDoubledMarkIsRefused(CriticalCase):
    """ledger-tool: An empty or doubled mark is refused."""

    def test_a_second_mark_on_one_behaviour_exits_1_and_changes_nothing(self):
        # Scenario: A second mark on one behaviour
        code, out = self.critical_add(self.READ, "security", self.READ_WHY)
        self.assertEqual(code, 0, out)
        before = self.snapshot(self.run_dir)
        code, out = self.critical_add(self.READ, "public-contract", "Clients rely on the answer.")
        self.assertEqual(code, 1, out)
        self.assertIn(self.READ, out)
        self.assertEqual(self.snapshot(self.run_dir), before)

    def test_a_mark_with_no_why_exits_1_and_changes_nothing(self):
        # Scenario: A mark with no why
        before = self.snapshot(self.run_dir)
        code, out = self.critical_add(self.READ, "security", "")
        self.assertEqual(code, 1, out)
        self.assertIn("why", out.lower())
        self.assertEqual(self.snapshot(self.run_dir), before)

    def test_a_why_of_white_space_only_is_empty(self):
        # Scenario: A mark with no why (a why of blanks is empty)
        before = self.snapshot(self.run_dir)
        code, out = self.critical_add(self.READ, "security", "   ")
        self.assertEqual(code, 1, out)
        self.assertIn("why", out.lower())
        self.assertEqual(self.snapshot(self.run_dir), before)

    def test_guard_an_add_with_an_empty_behaviour_exits_1_and_changes_nothing(self):
        # Scenario: An add with an empty behaviour (guard: the refusal stands since slice S1)
        before = self.snapshot(self.run_dir)
        code, out = self.critical_add("", "security", self.READ_WHY)
        self.assertEqual(code, 1, out)
        self.assertIn("--behaviour", out)
        self.assertEqual(self.snapshot(self.run_dir), before)


class TestTheDecisionsFilePrintsTheCriticalBehaviours(CriticalCase):
    """ledger-tool: The decisions file prints the critical behaviours."""

    def test_two_marks_end_the_product_section_with_a_row_each(self):
        # Scenario: Two marks
        self.assertEqual(self.critical_add(self.READ, "security", self.READ_WHY)[0], 0)
        self.assertEqual(self.critical_add(self.REFUND, "money", self.REFUND_WHY)[0], 0)
        text = self.printed()
        rows = self.critical_rows(text)
        self.assertEqual(rows, [[self.READ, "security", self.READ_WHY, "agent"],
                                [self.REFUND, "money", self.REFUND_WHY, "agent"]])
        # The block stands in Product design and in no other section.
        self.assertEqual(text.count("### Critical behaviours"), 1, text)

    def test_two_marks_stand_after_the_decisions_of_product_design(self):
        # Scenario: Two marks (the block is the last block of a section that holds decisions)
        self.place(BEFORE_CRITICAL)
        self.assertEqual(self.critical_add(self.READ, "security", self.READ_WHY)[0], 0)
        self.assertEqual(self.critical_add(self.REFUND, "money", self.REFUND_WHY)[0], 0)
        text = self.printed()
        product = self.section(text, "## Product design")
        self.assertEqual(self.table(product)[0], ["Decision", "Decided", "By"])
        rows = self.critical_rows(text)
        self.assertEqual([(r[0], r[1]) for r in rows], [(self.READ, "security"), (self.REFUND, "money")])

    def test_a_mark_prints_the_file_again_in_the_same_call(self):
        # Scenario: A mark prints the file again; Done when: a mark that `critical add` wrote
        # stands in the table of a decisions.md that the same call printed
        self.printed()
        code, out = self.critical_add(self.READ, "security", self.READ_WHY)
        self.assertEqual(code, 0, out)
        text = self.decisions_file.read_text(encoding="utf-8")
        self.assertEqual(self.critical_rows(text), [[self.READ, "security", self.READ_WHY, "agent"]])
        self.assertNotIn(NO_MARK_LINE, text)
        code, out = self.check()
        self.assertEqual(code, 0, out)


class TestALedgerFromBeforePrintsNoBlockOfMarks(CriticalCase):
    """ledger-tool: A ledger from before prints no block of marks (guard tests)."""

    def place_with_print(self):
        self.place(BEFORE_CRITICAL)
        shutil.copy(FIXTURES / BEFORE_CRITICAL_PRINT, self.decisions_file)

    def test_check_passes_and_the_file_holds_no_block(self):
        # Scenario: A ledger from before (guard)
        self.place_with_print()
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertNotIn("### Critical behaviours", self.decisions_file.read_text(encoding="utf-8"))

    def test_a_print_again_is_the_print_of_the_earlier_version(self):
        # Requirement: the file SHALL be the same as an earlier version of the tool printed it (guard)
        self.place_with_print()
        code, out = self.decisions()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.decisions_file.read_bytes(), (FIXTURES / BEFORE_CRITICAL_PRINT).read_bytes())


class TestTheCheckReadsTheListOfMarks(CriticalCase):
    """ledger-tool: The check reads the list of marks."""

    def test_a_mark_with_a_broken_criterion_fails_and_is_named(self):
        # Scenario: A mark with a broken criterion
        self.write_marks(self.mark(self.READ), self.mark(self.REFUND, criterion="important"))
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assert_fail_names(out, self.REFUND, "important")
        self.assertFalse(any(self.READ in l for l in out.splitlines() if l.startswith("fail:")), out)

    def test_a_mark_with_no_behaviour_fails_and_is_named(self):
        # Scenario: A mark with no behaviour
        self.write_marks(self.mark(self.READ), self.mark(""))
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assert_fail_names(out, "critical", "behaviour")

    def test_a_mark_by_an_unknown_name_fails_and_is_named(self):
        # Scenario: A mark by an unknown name
        self.write_marks(self.mark(self.READ), self.mark(self.REFUND, by="robot"))
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assert_fail_names(out, self.REFUND, "robot")
        self.assertFalse(any(self.READ in l for l in out.splitlines() if l.startswith("fail:")), out)


# ---------------------------------------------------------------------------
# Slice S9 of build-stages-and-tests: a criterion of the project comes from the test strategy
# document (ledger-tool: A criterion of the project comes from the test strategy document; A
# critical mark is a record of the ledger; The check reads the list of marks; test-strategy: A
# repo may keep a test strategy document). Each test runs the tool as a command on the scratch run
# folder, from a scratch git repo beside it (CriticalCase.strategy_repo). Assumptions:
# - The tool reads the `i2c.yaml` at the root of the git repo of the folder that it runs in, also
#   from a folder below the root, and the path of `repo.test_strategy` from that root.
# - A criterion of the project is the text between `- ` and the first `:` of a line of the
#   section `## Criteria of a critical behaviour`, up to the next `## ` heading.
# - `criterion_from` holds the path as `repo.test_strategy` gives it. A mark by one of the four
#   holds no `criterion_from`, or holds it as null, so the record of the four keeps its keys of
#   slice S1 of idea-seams-and-program-design.
# - A refusal names each criterion that the command accepts, the four as `ledger.py` writes them
#   (`lost-data`, `public-contract`); the tests read stdout and stderr.
# ---------------------------------------------------------------------------


class TestACriterionOfTheProjectComesFromTheDocument(CriticalCase):
    """ledger-tool: A criterion of the project comes from the test strategy document."""

    def test_a_criterion_that_the_document_lists_is_marked_with_its_document(self):
        # Scenario: A criterion of the project
        # Fails when: `critical add` refuses `destructive operation` that the document of `repo.test_strategy` lists, or writes its record with no `criterion_from: docs/test-strategy.md`, or `check` fails on that record
        repo = self.strategy_repo()
        code, out = self.critical_add_in(repo, self.DELETE, self.DESTRUCTIVE, self.DELETE_WHY)
        self.assertEqual(code, 0, out)
        marks = self.marks()
        self.assertEqual(len(marks), 1, marks)
        self.assertEqual(self.mark_values(marks[0]), {
            "behaviour": self.DELETE, "criterion": self.DESTRUCTIVE,
            "criterion_from": self.STRATEGY, "why": self.DELETE_WHY, "by": "agent"})
        code, out = self.check_in(repo)
        self.assertEqual(code, 0, out)

    def test_each_line_of_the_section_of_the_criteria_names_one_criterion(self):
        # Scenario: A criterion of the project
        # Fails when: the tool takes only the first line of `## Criteria of a critical behaviour`, or a whole line with its sentence, as the criterion, so `destructive operation` on the second line is refused or written with its sentence
        repo = self.strategy_repo(criteria=[self.AVAILABILITY_LINE, self.DESTRUCTIVE_LINE])
        code, out = self.critical_add_in(repo, self.DELETE, self.DESTRUCTIVE, self.DELETE_WHY)
        self.assertEqual(code, 0, out)
        self.assertEqual([m["criterion"] for m in self.marks()], [self.DESTRUCTIVE])

    def test_a_line_outside_the_section_of_the_criteria_names_no_criterion(self):
        # Scenario: A criterion of the project
        # Fails when: the tool takes a criterion from a line `- <name>: ...` of another section of the document, such as `## Not tested`
        repo = self.strategy_repo(criteria=[self.AVAILABILITY_LINE],
                                  not_tested=[self.DESTRUCTIVE_LINE])
        before = self.snapshot(self.run_dir)
        code, out = self.critical_add_in(repo, self.DELETE, self.DESTRUCTIVE, self.DELETE_WHY)
        self.assert_refused_with_the_list(code, out, before, self.FOUR + ("availability",))

    def test_a_criterion_is_found_from_a_folder_below_the_root_of_the_repo(self):
        # Scenario: A criterion of the project
        # Fails when: the tool looks for `i2c.yaml` in the folder that it runs in and not at the root of its repo, so a call from `src/` refuses a criterion that the document lists
        repo = self.strategy_repo()
        below = repo / "src"
        below.mkdir()
        code, out = self.critical_add_in(below, self.DELETE, self.DESTRUCTIVE, self.DELETE_WHY)
        self.assertEqual(code, 0, out)
        self.assertEqual([m.get("criterion_from") for m in self.marks()], [self.STRATEGY])

    def test_guard_the_four_criteria_still_count_beside_those_of_the_document(self):
        # Scenario: A mark is added (guard: the four count in a repo with a document too)
        # Fails when: in a repo with a test strategy document the tool takes only the criteria of the document, so `security` or another of the four is refused there
        repo = self.strategy_repo()
        for number, criterion in enumerate(self.FOUR):
            code, out = self.critical_add_in(repo, "Behaviour %d" % number, criterion, "It matters.")
            self.assertEqual(code, 0, out)
        marks = self.marks()
        self.assertEqual([m["criterion"] for m in marks], list(self.FOUR))
        self.assertEqual([m.get("criterion_from") for m in marks], [None] * 4)
        code, out = self.check_in(repo)
        self.assertEqual(code, 0, out)


class TestOnlyTheFourCountWithNoDocument(CriticalCase):
    """ledger-tool: A criterion of the project comes from the test strategy document (with no such
    key or no such file, only the four criteria count)."""

    def assert_only_the_four(self, repo):
        before = self.snapshot(self.run_dir)
        code, out = self.critical_add_in(repo, self.DELETE, self.DESTRUCTIVE, self.DELETE_WHY)
        self.assert_refused_with_the_list(code, out, before, self.FOUR)

    def test_a_config_file_with_no_key_counts_only_the_four(self):
        # Scenario: A repo with no document
        # Fails when: a repo whose `i2c.yaml` names no `repo.test_strategy` takes `destructive operation` from a document at `docs/test-strategy.md`, or refuses it with an exit other than 1 or with no list of the four criteria
        self.assert_only_the_four(self.strategy_repo(key=None))

    def test_a_repo_with_no_config_file_counts_only_the_four(self):
        # Scenario: A repo with no document
        # Fails when: a repo with no `i2c.yaml` takes a criterion from a document that stands at the default path, or the tool stops there with an exit other than 1
        self.assert_only_the_four(self.strategy_repo(config=False))

    def test_a_key_that_names_no_file_counts_only_the_four(self):
        # Scenario: A repo with no document
        # Fails when: a `repo.test_strategy` that names a file that does not exist ends `critical add` with exit 2 or a traceback, in place of exit 1 with the four criteria
        self.assert_only_the_four(self.strategy_repo(document=False))


class TestTheCheckReadsTheMarksOfTheProject(CriticalCase):
    """ledger-tool: The check reads the list of marks (a criterion outside the four counts only with
    `criterion_from`, and the check reads no test strategy document)."""

    def project_mark(self, **extra):
        return self.mark(self.DELETE, criterion=self.DESTRUCTIVE, **extra)

    def test_a_mark_of_the_project_passes_after_its_document_dropped_the_criterion(self):
        # Scenario: A mark of the project after its document changed
        # Fails when: `check` fails a mark with `criterion_from` because its criterion is none of the four, or because the document no longer lists it
        repo = self.strategy_repo(criteria=[self.AVAILABILITY_LINE])
        self.write_marks(self.mark(self.READ), self.project_mark(criterion_from=self.STRATEGY))
        code, out = self.check_in(repo)
        self.assertEqual(code, 0, out)

    def test_a_mark_of_the_project_passes_with_no_repo_beside_the_ledger(self):
        # Scenario: A mark of the project after its document changed
        # Fails when: `check` needs the repo and its test strategy document beside the ledger, so a ledger checked outside any repo fails its mark of the project
        self.write_marks(self.project_mark(criterion_from=self.STRATEGY))
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_guard_a_mark_outside_the_four_with_a_null_criterion_from_fails(self):
        # Scenario: A mark with a broken criterion (guard: a criterion outside the four needs a `criterion_from` that holds a path)
        # Fails when: `check` passes a mark whose criterion is none of the four and whose `criterion_from` is null, as if the key alone made it a criterion of the project
        self.write_marks(self.mark(self.READ), self.project_mark(criterion_from=None))
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assert_fail_names(out, self.DELETE, self.DESTRUCTIVE)
        self.assertFalse(any(self.READ in l for l in out.splitlines() if l.startswith("fail:")), out)


class TestALedgerStartsWithInitAndAnEmptyListOfMarks(CriticalCase):
    """ledger-tool: A ledger starts with init."""

    def fresh(self):
        self.ledger.unlink()
        self.hash_file.unlink()

    def test_a_new_ledger_holds_the_lists_in_order_and_check_passes(self):
        # Scenario: A new ledger
        self.fresh()
        code, out = self.init("Stored files are shared by link")
        self.assertEqual(code, 0, out)
        self.assertTrue(self.ledger.is_file())
        self.assertTrue(self.hash_file.is_file())
        self.assertEqual(list(self.load()), ["idea", "idea_history", "claims", "critical", "entries"])
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_init_on_a_ledger_from_before_exits_1_and_changes_nothing(self):
        # Scenario: A ledger exists (guard): init leaves a ledger with no list critical as it is
        self.place(BEFORE_CRITICAL)
        before = self.snapshot(self.run_dir)
        code, out = self.init("Another idea")
        self.assertEqual(code, 1, out)
        self.assertEqual(self.snapshot(self.run_dir), before)

    def test_a_new_ledger_holds_an_empty_list_and_the_file_says_no_mark(self):
        # Scenario: A new ledger holds an empty list of marks
        self.fresh()
        self.assertEqual(self.init("Stored files are shared by link")[0], 0)
        self.assertEqual(self.marks(), [])
        block = [l.strip() for l in self.critical_block(self.printed()) if l.strip()]
        self.assertEqual(block, [NO_MARK_LINE])


# ---------------------------------------------------------------------------
# Slice S7 of idea-seams-and-program-design: the lint checks the `Seam:` lines against the seam
# map, and the four sections of a new plan. Each test runs `lint <change folder>` as a command on
# a scratch change folder. Assumptions:
# - A slice block is a `### <heading>` under `## Slices` of `design.md`; the `Seam:` line of a
#   block names the slice by its heading, so a hit line names `S2` for the block `### S2: ...`.
# - A row of the seam map is named by its first cell, the text between the first two `|` of a
#   row, with white space trimmed; the header row and the separator row are no row.
# - A hit of the four sections names the section with its `## `, as `## Libraries`.
# - The ledger that `init` writes holds the list `critical` (empty); the fixture
#   before_critical.yaml holds none. Neither holds an id that the texts below use.
# ---------------------------------------------------------------------------

UPLOAD_API = "The upload API"
IMPORT_CLI = "The command line of the import tool"


def seam_map(*parts):
    rows = "".join("| %s | Its own interface | What it gets | Nothing | None |\n" % p for p in parts)
    return ("## Seam map\n\nSettled at Architecture design.\n\n"
            "| Part | Its tests go through | Catches | Misses | Outside systems |\n"
            "| --- | --- | --- | --- | --- |\n" + rows)


def slice_block(number, seam):
    return ("### S%d: Slice %d\n\nDelivers: the scenario A file is uploaded.\nSeam: %s\n"
            "May affect: none\nDepends on: none\nDone when: the scenario passes.\n\n"
            % (number, number, seam))


SHEET = "## Interface sheet\n\nSettled at Program design.\n\n### %s\n\nThe routes.\n\n" % UPLOAD_API
LIBRARIES = "## Libraries\n\nSettled at Program design.\n\nnone\n\n"
DOCS = ("## Docs\n\nSettled at Slices and tests.\n\n### New\n\nnone\n\n### Changed\n\nnone\n\n"
        "### Retired\n\nnone\n\n### Removed\n\nnone\n\n")


def design(*slices, sections=None):
    """A design of a new plan: the four sections in order, then `## Slices` with the slices."""
    if sections is None:
        sections = [seam_map(UPLOAD_API, IMPORT_CLI), SHEET, LIBRARIES, DOCS]
    body = "".join(s if s.endswith("\n\n") else s + "\n" for s in sections)
    return ("# Design\n\n## Context\n\nUploads are retried.\n\n" + body + "## Slices\n\n"
            + "".join(slices))


class SeamLintCase(LintCase):
    """A change folder whose ledger `init` wrote, so it holds the list `critical`."""

    def write_change(self, design_text):
        self.write("proposal.md", "# Proposal\nPlain words only.\n")
        self.write("tasks.md", "## 1. Slice\n\n- [ ] 1.1 Do it\n")
        self.write("specs/upload/spec.md", "### Requirement: R\nThe tool SHALL work.\n")
        if design_text is not None:
            self.write("design.md", design_text)

    def assert_hit(self, out, *words):
        lines = [l for l in out.splitlines() if all(w in l for w in words)]
        self.assertTrue(lines, "no line of the lint names %s:\n%s" % (words, out))

    def assert_live(self, design_text, *words):
        """The control of a test that wants exit 0: a design that differs in one point exits 1,
        so the check reads this design."""
        self.write("design.md", design_text)
        code, out = self.lint()
        self.assertEqual(code, 1, "the lint does not check this design:\n" + out)
        self.assert_hit(out, *words)


class TestTheLintChecksTheSeamLines(SeamLintCase):
    """ledger-tool: The lint checks the Seam lines against the seam map."""

    def test_a_seam_line_that_names_a_row_exits_0(self):
        # Scenario: A Seam line that names a row
        self.write_change(None)
        self.assert_live(design(slice_block(1, "The upload service")), "S1", "The upload service")
        self.write("design.md", design(slice_block(1, UPLOAD_API), slice_block(2, IMPORT_CLI)))
        code, out = self.lint()
        self.assertEqual(code, 0, out)

    def test_a_seam_line_that_names_no_row_exits_1_and_names_the_slice_and_the_name(self):
        # Scenario: A Seam line that names no row
        self.write_change(design(slice_block(1, UPLOAD_API), slice_block(2, "The upload page")))
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assert_hit(out, "S2", "The upload page")
        self.assertFalse([l for l in out.splitlines() if "S1" in l], out)

    def test_each_name_that_is_no_row_is_listed(self):
        # Requirement: lint lists each name on a Seam line that is not the name of a row
        self.write_change(design(slice_block(1, "The upload page"), slice_block(2, "The import job")))
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assert_hit(out, "S1", "The upload page")
        self.assert_hit(out, "S2", "The import job")

    def test_a_seam_line_with_two_rows_exits_0(self):
        # Scenario: A Seam line with two rows
        self.write_change(None)
        self.assert_live(design(slice_block(1, "%s; The import job" % UPLOAD_API)),
                         "S1", "The import job")
        self.write("design.md", design(slice_block(1, "%s; %s" % (UPLOAD_API, IMPORT_CLI))))
        code, out = self.lint()
        self.assertEqual(code, 0, out)

    def test_the_second_name_of_a_line_with_two_names_is_checked_too(self):
        # Requirement: a semicolon divides two names on one line; each name is checked
        self.write_change(design(slice_block(1, "%s; The import job" % UPLOAD_API)))
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assert_hit(out, "S1", "The import job")
        self.assertFalse([l for l in out.splitlines() if UPLOAD_API in l and "The import job" not in l],
                         out)

    def test_guard_a_design_with_no_seam_map_is_not_checked(self):
        # Scenario: A design with no seam map is not checked (guard: the lint before the change
        # reads no Seam line). The ledger holds no list critical, so the four sections are not
        # checked either.
        self.place(BEFORE_CRITICAL)
        self.write_change("# Design\n\n## Context\n\nUploads are retried.\n\n## Slices\n\n"
                          + slice_block(1, "the upload API and the page that calls it"))
        code, out = self.lint()
        self.assertEqual(code, 0, out)

    def test_the_seam_lines_are_checked_with_no_list_critical(self):
        # Requirement: the Seam lines are checked wherever design.md holds `## Seam map`
        self.place(BEFORE_CRITICAL)
        self.write_change(design(slice_block(1, "The upload page")))
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assert_hit(out, "S1", "The upload page")


def fenced(text, mark="```"):
    """A fenced code block of the design that holds the text."""
    return "%s markdown\n%s%s\n\n" % (mark, text, mark)


class TestTheLintReadsNoLineInsideACodeBlock(SeamLintCase):
    """ledger-tool: The lint reads no line inside a code block of the design."""

    SEAM = slice_block(1, UPLOAD_API)

    def test_a_section_heading_inside_a_code_block_is_missing(self):
        # Scenario: A section heading inside a code block
        self.assertIn("critical", self.load())
        sheet_with_example = SHEET + "An example of a section:\n\n" + fenced(LIBRARIES)
        self.write_change(design(self.SEAM, sections=[seam_map(UPLOAD_API), sheet_with_example, DOCS]))
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assert_hit(out, "## Libraries")
        for present in ("## Seam map", "## Interface sheet", "## Docs"):
            self.assertNotIn(present, out)

    def test_a_seam_map_inside_a_code_block_checks_no_seam_line(self):
        # Scenario: A seam map inside a code block. The ledger holds no list critical, so the four
        # sections are not checked.
        self.place(BEFORE_CRITICAL)
        plain = "the upload API and the page that calls it"
        head = "# Design\n\n## Context\n\nUploads are retried.\n\n"
        tail = "## Slices\n\n" + slice_block(1, plain)
        self.write_change(None)
        # Control: the same seam map outside a code block checks the Seam line.
        self.assert_live(head + seam_map(UPLOAD_API) + "\n" + tail, "S1", plain)
        self.write("design.md", head + "An example of a seam map:\n\n" + fenced(seam_map(UPLOAD_API)) + tail)
        code, out = self.lint()
        self.assertEqual(code, 0, out)

    def test_a_row_inside_a_code_block_is_no_row_of_the_seam_map(self):
        # Scenario: A row inside a code block
        old_row = "| The old tool | Its own interface | What it gets | Nothing | None |\n"
        map_with_example = (seam_map(UPLOAD_API, IMPORT_CLI) + "\nA row of an old plan:\n\n"
                            + fenced(old_row, "~~~"))
        self.write_change(design(self.SEAM, slice_block(2, "The old tool"),
                                 sections=[map_with_example, SHEET, LIBRARIES, DOCS]))
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assert_hit(out, "S2", "The old tool")
        self.assertFalse([l for l in out.splitlines() if "S1" in l], out)


class TestTheLintChecksTheFourSections(SeamLintCase):
    """ledger-tool: The lint checks the four sections of a new plan."""

    SEAM = slice_block(1, UPLOAD_API)

    def test_a_new_plan_with_the_four_sections_exits_0(self):
        # Scenario: A new plan with the four sections
        self.write_change(None)
        self.assert_live(design(self.SEAM, sections=[seam_map(UPLOAD_API), SHEET, DOCS]),
                         "## Libraries")
        self.write("design.md", design(self.SEAM))
        code, out = self.lint()
        self.assertEqual(code, 0, out)

    def test_a_new_plan_with_a_section_missing_exits_1_and_names_it(self):
        # Scenario: A new plan with a section missing
        self.write_change(design(self.SEAM, sections=[seam_map(UPLOAD_API), SHEET, DOCS]))
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assert_hit(out, "## Libraries")
        for present in ("## Seam map", "## Interface sheet", "## Docs"):
            self.assertNotIn(present, out)

    def test_each_missing_section_is_listed(self):
        self.write_change("# Design\n\n## Context\n\nUploads are retried.\n\n## Slices\n\n"
                          + slice_block(1, "the upload API"))
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        for section in ("## Seam map", "## Interface sheet", "## Libraries", "## Docs"):
            self.assert_hit(out, section)

    def test_a_section_out_of_order_exits_1_and_is_named(self):
        # Requirement: a section that is out of order is listed
        self.write_change(design(self.SEAM, sections=[seam_map(UPLOAD_API), LIBRARIES, SHEET, DOCS]))
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assertTrue([l for l in out.splitlines() if "## Interface sheet" in l or "## Libraries" in l],
                        out)

    def test_a_section_after_the_slices_exits_1_and_is_named(self):
        # Requirement: a section that stands after `## Slices` is listed
        text = design(self.SEAM, sections=[seam_map(UPLOAD_API), SHEET, LIBRARIES]) + "\n" + DOCS
        self.write_change(text)
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assert_hit(out, "## Docs")

    def test_guard_a_plan_from_before_is_not_checked(self):
        # Scenario: A plan from before is not checked (guard: the lint before the change checks no
        # section)
        self.place(BEFORE_CRITICAL)
        self.write_change("# Design\n\n## Context\n\nUploads are retried.\n\n## Slices\n\n"
                          + slice_block(1, "the upload API"))
        code, out = self.lint()
        self.assertEqual(code, 0, out)

    def test_guard_a_small_change_with_no_design_is_not_checked(self):
        # Scenario: A small change with no design is not checked (guard)
        self.assertIn("critical", self.load())
        self.write_change(None)
        self.write("tasks.md", "## 1. Upload retries\n\nSeam: the upload API\n\n- [ ] 1.1 Do it\n")
        self.assertFalse((self.run_dir / "design.md").exists())
        code, out = self.lint()
        self.assertEqual(code, 0, out)


class TestTheLintPassesOnThisChange(unittest.TestCase):
    """Done when of slice S7 of idea-seams-and-program-design: `lint` exits 0 on the folder of this
    change. The folder is found in openspec/changes/ or, after the archive, in its archive/."""

    def lint(self, folder):
        result = subprocess.run([sys.executable, str(LEDGER), "lint", str(folder)],
                                capture_output=True, text=True)
        return result.returncode, result.stdout + result.stderr

    def test_lint_exits_0_on_the_folder_of_this_change(self):
        found = sorted(REPO_ROOT.glob("openspec/changes/**/*idea-seams-and-program-design"))
        found = [f for f in found if (f / "questions.yaml").is_file()]
        if not found:
            self.skipTest("the folder of the change idea-seams-and-program-design is gone")
        folder = found[0]
        # Control: a copy of the folder whose design names, on the Seam line of S7, a row that
        # the seam map does not hold, exits 1 and names S7 and that name. So the lint reads the
        # Seam lines of this design, and the exit 0 below means they name rows of its map.
        scratch = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, scratch, True)
        copy = scratch / folder.name
        shutil.copytree(folder, copy)
        text = (copy / "design.md").read_text(encoding="utf-8")
        good = "\nSeam: The command line of the ledger tool"
        bad = "The command line of the lint tool"
        line = text.index(good, text.index("### S7:"))
        text = text[:line] + "\nSeam: " + bad + text[line + len(good):]
        (copy / "design.md").write_text(text, encoding="utf-8")
        code, out = self.lint(copy)
        self.assertEqual(code, 1, "the lint does not check the Seam lines of this design:\n" + out)
        hits = [l for l in out.splitlines() if "S7" in l and bad in l]
        self.assertTrue(hits, "no line of the lint names S7 and %r:\n%s" % (bad, out))
        # The real folder.
        code, out = self.lint(folder)
        self.assertEqual(code, 0, out)


# ---------------------------------------------------------------------------
# Slice S8 of idea-seams-and-program-design: `critical add --by owner`, `critical drop`, the print
# that leaves out a dropped mark, and the lint of a mark that names no requirement. Each test runs
# the tool as a command on a scratch run folder, which is also the change folder of the lint.
# Assumptions:
# - `critical drop` takes `--run`, `--behaviour`, `--why` and `--by`, as the interface sheet names
#   them; `--by` is `agent` when it is left out, and the time of the drop is the time of the call
#   (LEDGER_NOW in the tests).
# - A drop sets `dropped_by`, `dropped_why` and `dropped_at` and leaves each other key of the record
#   as it was.
# - A requirement is named by the text after `### Requirement:` in a `spec.md` under `specs/` of
#   the change folder, with white space trimmed; a hit line of the lint names the behaviour of the
#   mark.
# ---------------------------------------------------------------------------

DROP_WHY = "The owner says a wrong refund is fixed by hand within a day."


class DropCase(CriticalCase):
    """A run folder that `init` started, with the commands `critical add` and `critical drop`."""

    def critical_drop(self, behaviour, why, *extra):
        return self.tool("critical", "drop", "--run", str(self.run_dir), "--behaviour", behaviour,
                         "--why", why, *extra)

    def added(self, behaviour, criterion, why, *extra):
        code, out = self.critical_add(behaviour, criterion, why, *extra)
        self.assertEqual(code, 0, out)


class TestAMarkOfTheOwner(DropCase):
    """ledger-tool: A critical mark is a record of the ledger (the option --by)."""

    def test_a_mark_with_by_owner_holds_by_owner(self):
        # Scenario: A mark of the owner
        code, out = self.critical_add(self.READ, "security", self.READ_WHY, "--by", "owner")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.marks(), [{
            "behaviour": self.READ, "criterion": "security", "why": self.READ_WHY, "by": "owner",
            "at": self.T_ASK, "dropped_by": None, "dropped_why": None, "dropped_at": None}])
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_a_mark_with_by_agent_holds_by_agent(self):
        # Requirement: the record holds `by: agent` (the option given as agent)
        code, out = self.critical_add(self.READ, "security", self.READ_WHY, "--by", "agent")
        self.assertEqual(code, 0, out)
        self.assertEqual([m["by"] for m in self.marks()], ["agent"])

    def test_the_mark_of_the_owner_is_printed_as_marked_by_owner(self):
        # Requirement: the column Marked by of the block holds who marked it
        self.printed()
        self.added(self.READ, "security", self.READ_WHY, "--by", "owner")
        text = self.decisions_file.read_text(encoding="utf-8")
        self.assertEqual(self.critical_rows(text), [[self.READ, "security", self.READ_WHY, "owner"]])

    def test_an_unknown_by_exits_2_and_writes_nothing(self):
        # Interface sheet: exit 2 for a wrong call; --by is agent or owner
        before = self.snapshot(self.run_dir)
        code, out = self.critical_add(self.READ, "security", self.READ_WHY, "--by", "robot")
        self.assertEqual(code, 2, out)
        self.assertIn("robot", out)
        # The refusal names the values that --by takes, not an unknown option.
        self.assertNotIn("unrecognized arguments", out)
        self.assertIn("owner", out)
        self.assertEqual(self.snapshot(self.run_dir), before)


class TestAMarkIsDroppedAndNotDeleted(DropCase):
    """ledger-tool: A mark is dropped and not deleted."""

    def test_the_owner_drops_a_mark_and_the_record_stays(self):
        # Scenario: The owner drops a mark
        self.added(self.READ, "security", self.READ_WHY)
        self.added(self.REFUND, "money", self.REFUND_WHY)
        self.now = self.T_ANSWER
        code, out = self.critical_drop(self.REFUND, DROP_WHY, "--by", "owner")
        self.assertEqual(code, 0, out)
        marks = self.marks()
        self.assertEqual(len(marks), 2, marks)
        self.assertEqual(marks[1], {
            "behaviour": self.REFUND, "criterion": "money", "why": self.REFUND_WHY, "by": "agent",
            "at": self.T_ASK, "dropped_by": "owner", "dropped_why": DROP_WHY,
            "dropped_at": self.T_ANSWER})
        # The other mark is not touched.
        self.assertEqual((marks[0]["behaviour"], marks[0]["dropped_by"], marks[0]["dropped_at"]),
                         (self.READ, None, None))
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_a_drop_with_no_by_is_by_agent(self):
        # Interface sheet: --by is agent when it is left out
        self.added(self.READ, "security", self.READ_WHY)
        code, out = self.critical_drop(self.READ, "It is not critical after all.")
        self.assertEqual(code, 0, out)
        mark = self.marks()[0]
        self.assertEqual((mark["dropped_by"], mark["dropped_why"]),
                         ("agent", "It is not critical after all."))

    def test_a_mark_that_is_dropped_already_exits_1_and_changes_nothing(self):
        # Scenario: A mark that is dropped already
        self.added(self.READ, "security", self.READ_WHY)
        code, out = self.critical_drop(self.READ, DROP_WHY, "--by", "owner")
        self.assertEqual(code, 0, out)
        before = self.snapshot(self.run_dir)
        code, out = self.critical_drop(self.READ, "Dropped a second time.", "--by", "owner")
        self.assertEqual(code, 1, out)
        self.assertEqual(self.snapshot(self.run_dir), before)

    def test_a_behaviour_that_holds_no_mark_exits_1_and_changes_nothing(self):
        # Scenario: A behaviour that holds no mark
        self.added(self.READ, "security", self.READ_WHY)
        before = self.snapshot(self.run_dir)
        code, out = self.critical_drop(self.REFUND, DROP_WHY, "--by", "owner")
        self.assertEqual(code, 1, out)
        self.assertEqual(self.snapshot(self.run_dir), before)

    def test_a_drop_on_a_ledger_with_no_mark_exits_1_and_changes_nothing(self):
        # Scenario: A behaviour that holds no mark (the list is empty)
        before = self.snapshot(self.run_dir)
        code, out = self.critical_drop(self.READ, DROP_WHY)
        self.assertEqual(code, 1, out)
        self.assertEqual(self.snapshot(self.run_dir), before)

    def test_a_drop_with_no_why_exits_1_and_changes_nothing(self):
        # Scenario: A drop with no why
        self.added(self.READ, "security", self.READ_WHY)
        before = self.snapshot(self.run_dir)
        code, out = self.critical_drop(self.READ, "", "--by", "owner")
        self.assertEqual(code, 1, out)
        self.assertIn("why", out.lower())
        self.assertEqual(self.snapshot(self.run_dir), before)

    def test_a_drop_with_a_why_of_blanks_exits_1_and_changes_nothing(self):
        # Scenario: A drop with no why (a why of blanks is empty)
        self.added(self.READ, "security", self.READ_WHY)
        before = self.snapshot(self.run_dir)
        code, out = self.critical_drop(self.READ, "   ")
        self.assertEqual(code, 1, out)
        self.assertEqual(self.snapshot(self.run_dir), before)

    def test_a_behaviour_is_marked_again_after_a_drop(self):
        # Scenario: A behaviour is marked again after a drop
        self.added(self.READ, "security", self.READ_WHY)
        self.now = self.T_ANSWER
        self.assertEqual(self.critical_drop(self.READ, DROP_WHY, "--by", "owner")[0], 0)
        code, out = self.critical_add(self.READ, "public-contract", "Clients rely on the answer.")
        self.assertEqual(code, 0, out)
        marks = self.marks()
        self.assertEqual(len(marks), 2, marks)
        self.assertEqual([m["behaviour"] for m in marks], [self.READ, self.READ])
        self.assertEqual((marks[0]["criterion"], marks[0]["dropped_by"], marks[0]["dropped_why"],
                          marks[0]["dropped_at"]), ("security", "owner", DROP_WHY, self.T_ANSWER))
        self.assertEqual(marks[1], {
            "behaviour": self.READ, "criterion": "public-contract",
            "why": "Clients rely on the answer.", "by": "agent", "at": self.T_ANSWER,
            "dropped_by": None, "dropped_why": None, "dropped_at": None})
        self.assertEqual(self.critical_rows(self.printed()),
                         [[self.READ, "public-contract", "Clients rely on the answer.", "agent"]])
        code, out = self.check()
        self.assertEqual(code, 0, out)


class TestTheDecisionsFileLeavesOutADroppedMark(DropCase):
    """ledger-tool: The decisions file prints the critical behaviours (a dropped mark)."""

    def test_a_dropped_mark_holds_no_row_and_the_block_says_no_mark(self):
        # Scenario: A dropped mark
        self.added(self.READ, "security", self.READ_WHY)
        self.assertEqual(self.critical_drop(self.READ, DROP_WHY, "--by", "owner")[0], 0)
        block = [l.strip() for l in self.critical_block(self.printed()) if l.strip()]
        self.assertEqual(block, [NO_MARK_LINE])

    def test_a_mark_that_the_owner_dropped_is_gone_from_the_printed_table(self):
        # Done when: a mark that the owner dropped is gone from the table of decisions.md (the
        # drop prints the file again in the same call, as each write of the ledger does)
        self.printed()
        self.added(self.READ, "security", self.READ_WHY)
        self.added(self.REFUND, "money", self.REFUND_WHY)
        code, out = self.critical_drop(self.REFUND, DROP_WHY, "--by", "owner")
        self.assertEqual(code, 0, out)
        text = self.decisions_file.read_text(encoding="utf-8")
        self.assertEqual(self.critical_rows(text), [[self.READ, "security", self.READ_WHY, "agent"]])
        self.assertNotIn(self.REFUND, text)
        code, out = self.check()
        self.assertEqual(code, 0, out)


SPEC_READ = ("## ADDED Requirements\n\n### Requirement: %s\n\nThe service SHALL check who reads a "
             "stored file.\n\n#### Scenario: A stranger\n\n- **WHEN** a stranger opens the link\n"
             "- **THEN** the service refuses\n" % CriticalCase.READ)
SPEC_REFUND = ("## ADDED Requirements\n\n### Requirement: %s\n\nThe service SHALL pay back a "
               "failed upload once.\n" % CriticalCase.REFUND)
SPEC_OTHER = ("## ADDED Requirements\n\n### Requirement: A link expires\n\nThe link SHALL expire "
              "after a day.\n")


class TestTheLintFindsAMarkThatNamesNoRequirement(DropCase):
    """ledger-tool: The lint finds a mark that names no requirement. The run folder is the change
    folder: it holds the ledger that `init` wrote, the change files and no design.md, so the lint
    makes none of the checks of the design."""

    def write(self, relative, text):
        path = self.run_dir / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def lint(self):
        return self.tool("lint", str(self.run_dir))

    def write_change(self, *specs):
        self.write("proposal.md", "# Proposal\nPlain words only.\n")
        self.write("tasks.md", "## 1. Slice\n\n- [ ] 1.1 Do it\n")
        for capability, text in specs:
            self.write("specs/%s/spec.md" % capability, text)

    def hit_lines(self, out, behaviour):
        return [l for l in out.splitlines() if behaviour in l]

    def test_a_mark_on_a_requirement_of_the_change_exits_0(self):
        # Scenario: A mark on a requirement of the change
        self.added(self.READ, "security", self.READ_WHY)
        # Control: the same mark, with no spec that holds its requirement, is a hit; so the
        # lint reads the marks, and the exit 0 below means the mark names a requirement.
        self.write_change(("sharing", SPEC_OTHER))
        code, out = self.lint()
        self.assertEqual(code, 1, "the lint does not check the marks:\n" + out)
        self.assertTrue(self.hit_lines(out, self.READ), out)
        self.write("specs/sharing/spec.md", SPEC_READ)
        code, out = self.lint()
        self.assertEqual(code, 0, out)

    def test_marks_on_requirements_of_two_specs_exit_0(self):
        # Scenario: A mark on a requirement of the change (each mark names a requirement that a
        # spec of the change folder holds, in two specs)
        self.added(self.READ, "security", self.READ_WHY)
        self.added(self.REFUND, "money", self.REFUND_WHY, "--by", "owner")
        self.write_change(("sharing", SPEC_READ), ("refunds", SPEC_REFUND))
        code, out = self.lint()
        self.assertEqual(code, 0, out)
        # Control: the second spec gone, the mark of the refund is a hit.
        (self.run_dir / "specs" / "refunds" / "spec.md").unlink()
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assertTrue(self.hit_lines(out, self.REFUND), out)

    def test_a_mark_on_a_name_that_no_spec_holds_exits_1_and_names_it(self):
        # Scenario: A mark on a name that no spec holds
        self.added(self.READ, "security", self.READ_WHY)
        self.added(self.REFUND, "money", self.REFUND_WHY)
        self.write_change(("sharing", SPEC_READ))
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assertTrue(self.hit_lines(out, self.REFUND), "no line of the lint names %r:\n%s"
                        % (self.REFUND, out))
        self.assertFalse(self.hit_lines(out, self.READ), out)

    def test_a_name_in_the_text_of_a_spec_is_no_requirement(self):
        # Requirement: the behaviour is the name of a requirement, not a word of its text
        self.added(self.REFUND, "money", self.REFUND_WHY)
        self.write_change(("sharing", SPEC_READ + "\nThe text names %s once.\n" % self.REFUND))
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assertTrue(self.hit_lines(out, self.REFUND), out)

    def test_a_dropped_mark_on_a_name_that_no_spec_holds_exits_0(self):
        # Scenario: A dropped mark on a name that no spec holds
        self.added(self.READ, "security", self.READ_WHY)
        self.added(self.REFUND, "money", self.REFUND_WHY)
        self.write_change(("sharing", SPEC_READ))
        # Control: while the mark stands, the lint names it.
        code, out = self.lint()
        self.assertEqual(code, 1, "the lint does not check the marks:\n" + out)
        self.assertTrue(self.hit_lines(out, self.REFUND), out)
        self.assertEqual(self.critical_drop(self.REFUND, DROP_WHY, "--by", "owner")[0], 0)
        code, out = self.lint()
        self.assertEqual(code, 0, out)

    def test_the_lint_of_a_mark_writes_nothing(self):
        # Requirement of lint: it writes nothing
        self.added(self.REFUND, "money", self.REFUND_WHY)
        self.write_change(("sharing", SPEC_READ))
        before = self.snapshot(self.run_dir)
        code, out = self.lint()
        self.assertEqual(code, 1, out)
        self.assertEqual(self.snapshot(self.run_dir), before)


class TestNameCommand(LedgerCase):
    """Slice S1 of pr-rewrite: `name` (seam: the name check)."""

    def git(self, repo, *args):
        git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
        subprocess.run(git + list(args), cwd=repo, env=self.env(), check=True, capture_output=True)

    def name(self, title, repo=None, new=False):
        args = ["name", "--title", title]
        if new:
            args.append("--new")
        if repo is not None:
            args += ["--root", str(repo)]
        return self.tool(*args, cwd=repo)

    def project_runs(self, repo):
        project = str(repo.resolve()).replace("/", "-")
        return self.home / ".i2c" / "runs" / project

    def test_a_short_title_prints_its_kebab_form(self):
        # Scenario: A short title
        code, out = self.name("PR Rewrite")
        self.assertEqual((code, out.strip()), (0, "pr-rewrite"))

    def test_other_characters_become_one_dash(self):
        # Scenario: A title with other characters
        code, out = self.name("Ledger/Capture system")
        self.assertEqual((code, out.strip()), (0, "ledger-capture-system"))

    def test_four_words_are_refused(self):
        # Scenario: Four words
        code, out = self.name("Upload retries with backoff")
        self.assertEqual(code, 1, out)
        self.assertIn("more than 3 words", out)
        self.assertNotIn("upload-retries", out)

    def test_too_many_characters_are_refused(self):
        # Scenario: Too many characters
        title = "Verification passes everywhere"
        self.assertEqual(len(title), 30)
        code, out = self.name(title)
        self.assertEqual(code, 1, out)
        self.assertIn("more than 24 characters", out)
        self.assertNotIn("verification-passes", out)

    def test_a_title_with_no_letter_or_digit_gives_no_name(self):
        # Scenario: No letter or digit
        code, out = self.name("!!!")
        self.assertEqual(code, 1, out)
        self.assertIn("gives no name", out)

    def test_a_local_branch_holds_the_name(self):
        # Scenarios: The name of a branch; Done when (a title held by a branch)
        repo, _ = self.git_repo()
        self.git(repo, "branch", "pr-rewrite")
        code, out = self.name("PR Rewrite", repo, new=True)
        self.assertEqual(code, 1, out)
        self.assertIn("branch pr-rewrite", out)

    def test_a_remote_branch_holds_the_name(self):
        # Requirement: a local or remote branch counts
        repo, head = self.git_repo()
        self.git(repo, "update-ref", "refs/remotes/origin/pr-rewrite", head)
        code, out = self.name("PR Rewrite", repo, new=True)
        self.assertEqual(code, 1, out)
        self.assertIn("pr-rewrite", out)

    def test_an_active_change_folder_holds_the_name(self):
        # Requirement: an active change folder counts as taken
        repo, _ = self.git_repo()
        (repo / "openspec" / "changes" / "pr-rewrite").mkdir(parents=True)
        code, out = self.name("PR Rewrite", repo, new=True)
        self.assertEqual(code, 1, out)
        self.assertIn("change folder openspec/changes/pr-rewrite", out)

    def test_an_archived_change_folder_does_not_hold_the_name(self):
        # Requirement: a change folder in the archive does not count as taken
        repo, _ = self.git_repo()
        (repo / "openspec" / "changes" / "archive" / "pr-rewrite").mkdir(parents=True)
        code, out = self.name("PR Rewrite", repo, new=True)
        self.assertEqual((code, out.strip()), (0, "pr-rewrite"))

    def test_a_run_folder_holds_the_name(self):
        # Scenario: The name of a run folder
        repo, _ = self.git_repo()
        run = self.project_runs(repo) / "pr-rewrite"
        run.mkdir(parents=True)
        code, out = self.name("PR Rewrite", repo, new=True)
        self.assertEqual(code, 1, out)
        self.assertIn("run folder", out)
        self.assertIn(str(run), out)

    def test_a_free_name_prints_the_kebab_form(self):
        # Scenarios: A free name; Done when (name --new prints pr-rewrite)
        repo, _ = self.git_repo()
        code, out = self.name("PR Rewrite", repo, new=True)
        self.assertEqual((code, out.strip()), (0, "pr-rewrite"))

    def test_without_new_a_taken_name_passes(self):
        # Scenario: The form only
        repo, _ = self.git_repo()
        self.git(repo, "branch", "pr-rewrite")
        code, out = self.name("PR Rewrite", repo)
        self.assertEqual((code, out.strip()), (0, "pr-rewrite"))

    def test_the_limits_hold_with_new(self):
        # Done when: --new refuses a title of four words
        repo, _ = self.git_repo()
        code, out = self.name("Upload retries with backoff", repo, new=True)
        self.assertEqual(code, 1, out)
        self.assertIn("more than 3 words", out)


class TestThreadCommand(LedgerCase):
    """Slice S1 of pr-rewrite: `thread` (seam: the run record)."""

    RUN_YAML = (
        "name: pr-rewrite\n"
        "created: 2026-12-06T12:00:00Z\n"
        "autonomy:\n"
        "  value: run\n"
        "  source: owner\n"
        "events:\n"
        "- at: 2026-12-06T12:00:00Z\n"
        "  step: idea\n"
        "  event: started\n"
        "  note: null\n"
        "  session: null\n"
        "- at: 2026-12-06T12:30:00Z\n"
        "  step: idea\n"
        "  event: ended\n"
        "  note: null\n"
        "  session: null\n"
    )

    @property
    def run_yaml(self):
        return self.run_dir / "run.yaml"

    def start(self):
        self.run_yaml.write_text(self.RUN_YAML)

    def data(self):
        return norm(yaml.safe_load(self.run_yaml.read_text()))

    def thread(self, name, id=None):
        args = ["thread", "--run", str(self.run_dir), "--name", name]
        if id is not None:
            args += ["--id", id]
        return self.tool(*args)

    def test_the_thread_is_recorded_before_the_events(self):
        # Scenarios: The thread is recorded; Done when (thread into run.yaml, events unchanged)
        self.start()
        before = yaml.safe_load(self.RUN_YAML)
        code, out = self.thread("PR Rewrite", "msg_01")
        self.assertEqual(code, 0, out)
        data = self.data()
        self.assertEqual(data["thread"], {"name": "PR Rewrite", "id": "msg_01"})
        keys = list(data)
        self.assertLess(keys.index("thread"), keys.index("events"))
        self.assertEqual(data["events"], norm(before["events"]))
        self.assertEqual(data["name"], "pr-rewrite")
        self.assertEqual(data["autonomy"], {"value": "run", "source": "owner"})
        events_text = self.RUN_YAML[self.RUN_YAML.index("events:"):]
        self.assertIn(events_text, self.run_yaml.read_text())

    def test_the_id_is_null_when_not_given(self):
        # Interface sheet: `id` is null when not given
        self.start()
        code, out = self.thread("PR Rewrite")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.data()["thread"], {"name": "PR Rewrite", "id": None})

    def test_a_second_call_replaces_the_block(self):
        # Scenario: A second call
        self.start()
        self.assertEqual(self.thread("PR Rewrite")[0], 0)
        code, out = self.thread("PR Rewrite", "msg_02")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.data()["thread"], {"name": "PR Rewrite", "id": "msg_02"})
        self.assertEqual(self.run_yaml.read_text().count("thread:"), 1)
        self.assertEqual(len(self.data()["events"]), 2)

    def test_an_empty_name_is_refused_and_writes_nothing(self):
        # Scenario: An empty thread name
        self.start()
        code, out = self.thread("")
        self.assertEqual(code, 1, out)
        self.assertEqual(self.run_yaml.read_text(), self.RUN_YAML)

    def test_no_run_file_exits_2_and_writes_nothing(self):
        # Scenario: No run file
        code, out = self.thread("PR Rewrite", "msg_01")
        self.assertEqual(code, 2, out)
        self.assertNotIn("invalid choice", out)  # exit 2 must come from the missing run.yaml
        self.assertIn("run.yaml", out)
        self.assertEqual(list(self.run_dir.iterdir()), [])


class TestBlockCommand(LedgerCase):
    """Slice S2 of pr-rewrite: `block`, its thread and run lines (seam: the PR box)."""

    RUN_YAML = TestThreadCommand.RUN_YAML
    NO_THREAD_YAML = RUN_YAML.replace("name: pr-rewrite", "name: upload-retries")

    @property
    def run_yaml(self):
        return self.run_dir / "run.yaml"

    def start(self):
        self.run_yaml.write_text(self.RUN_YAML)

    def thread(self, name, id):
        return self.tool("thread", "--run", str(self.run_dir), "--name", name, "--id", id)

    def block(self):
        return self.tool("block", "--run", str(self.run_dir))

    def test_a_run_with_a_thread_prints_the_box_with_the_thread(self):
        # Scenario: A run with a thread; Done when (thread line)
        self.start()
        self.assertEqual(self.thread("PR Rewrite", "msg_01")[0], 0)
        code, out = self.block()
        self.assertEqual(code, 0, out)
        self.assertEqual(out.splitlines(), ["> [!NOTE]", "> **Thread:** PR Rewrite"])

    def test_a_run_with_no_thread_prints_the_box_with_the_run_name(self):
        # Scenario: No thread; Done when (run line)
        self.run_yaml.write_text(self.NO_THREAD_YAML)
        code, out = self.block()
        self.assertEqual(code, 0, out)
        self.assertEqual(out.splitlines(), ["> [!NOTE]", "> **Run:** upload-retries"])

    def test_a_run_with_no_thread_and_no_name_exits_1_and_prints_nothing(self):
        # Scenario: No name for the box (guard test of a behaviour that stays)
        self.run_yaml.write_text(self.RUN_YAML.replace("name: pr-rewrite\n", ""))
        result = subprocess.run(
            [sys.executable, str(LEDGER), "block", "--run", str(self.run_dir)],
            capture_output=True, text=True, cwd=self.tmp, env=self.env(),
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertNotIn("unrecognized", result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertIn("run.yaml", result.stderr)

    def test_no_run_file_exits_2_and_writes_nothing(self):
        # Scenario: No run file
        code, out = self.block()
        self.assertEqual(code, 2, out)
        self.assertNotIn("invalid choice", out)  # exit 2 must come from the missing run.yaml
        self.assertIn("run.yaml", out)
        self.assertEqual(list(self.run_dir.iterdir()), [])


class TestPartCommand(LedgerCase):
    """Slice S3 of pr-rewrite: `part` (seam: the run record)."""

    RUN_YAML = TestThreadCommand.RUN_YAML

    @property
    def run_yaml(self):
        return self.run_dir / "run.yaml"

    def start(self):
        self.run_yaml.write_text(self.RUN_YAML)

    def data(self):
        return norm(yaml.safe_load(self.run_yaml.read_text()))

    def part(self, number, of, after=None):
        args = ["part", "--run", str(self.run_dir), "--number", str(number), "--of", str(of)]
        if after is not None:
            args += ["--after", after]
        return self.tool(*args)

    def assert_refused(self, code, out):
        self.assertEqual(code, 1, out)
        self.assertNotIn("invalid choice", out)  # exit 1 must come from the check, not argparse
        self.assertEqual(self.run_yaml.read_text(), self.RUN_YAML)

    def test_the_part_is_recorded_before_the_events(self):
        # Scenarios: The part is recorded; Done when (part into run.yaml, events unchanged)
        self.start()
        before = yaml.safe_load(self.RUN_YAML)
        code, out = self.part(4, 6, "context-artifacts")
        self.assertEqual(code, 0, out)
        data = self.data()
        self.assertEqual(data["part"], {"number": 4, "of": 6, "after": "context-artifacts"})
        keys = list(data)
        self.assertLess(keys.index("part"), keys.index("events"))
        self.assertEqual(data["events"], norm(before["events"]))
        self.assertEqual(data["name"], "pr-rewrite")
        self.assertEqual(data["autonomy"], {"value": "run", "source": "owner"})
        events_text = self.RUN_YAML[self.RUN_YAML.index("events:"):]
        self.assertIn(events_text, self.run_yaml.read_text())

    def test_a_first_part_needs_no_after_and_records_null(self):
        # Interface sheet: `after` is null when not given
        self.start()
        code, out = self.part(1, 6)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.data()["part"], {"number": 1, "of": 6, "after": None})

    def test_a_second_call_replaces_the_block(self):
        # Requirement: a second call replaces its block
        self.start()
        self.assertEqual(self.part(3, 6, "context-leads")[0], 0)
        code, out = self.part(4, 6, "context-artifacts")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.data()["part"], {"number": 4, "of": 6, "after": "context-artifacts"})
        self.assertEqual(self.run_yaml.read_text().count("part:"), 1)
        self.assertEqual(len(self.data()["events"]), 2)

    def test_the_part_leaves_the_thread_as_it_was(self):
        # Requirement: each call keeps every other key
        self.start()
        self.assertEqual(self.tool("thread", "--run", str(self.run_dir), "--name", "PR Rewrite",
                                   "--id", "msg_01")[0], 0)
        self.assertEqual(self.part(4, 6, "context-artifacts")[0], 0)
        data = self.data()
        self.assertEqual(data["thread"], {"name": "PR Rewrite", "id": "msg_01"})
        self.assertEqual(data["part"]["number"], 4)

    def test_a_part_out_of_range_is_refused(self):
        # Scenario: A part out of range
        self.start()
        self.assert_refused(*self.part(7, 6, "context-leads"))

    def test_a_later_part_with_no_part_before_it_is_refused(self):
        # Scenario: A later part with no part before it
        self.start()
        self.assert_refused(*self.part(2, 6))

    def test_a_total_below_two_is_refused(self):
        # Scenario: A total below two
        self.start()
        self.assert_refused(*self.part(1, 1))

    def test_a_number_below_one_is_refused(self):
        # Interface sheet: a number below 1 is refused
        self.start()
        self.assert_refused(*self.part(0, 6, "context-leads"))

    def test_a_refused_call_keeps_the_block_before_it(self):
        # Requirement: a call that exits 1 writes nothing
        self.start()
        self.assertEqual(self.part(4, 6, "context-artifacts")[0], 0)
        written = self.run_yaml.read_text()
        code, out = self.part(7, 6, "context-leads")
        self.assertEqual(code, 1, out)
        self.assertNotIn("invalid choice", out)
        self.assertEqual(self.run_yaml.read_text(), written)

    def test_no_run_file_exits_2_and_writes_nothing(self):
        # Scenario: No run file
        code, out = self.part(4, 6, "context-artifacts")
        self.assertEqual(code, 2, out)
        self.assertNotIn("invalid choice", out)  # exit 2 must come from the missing run.yaml
        self.assertIn("run.yaml", out)
        self.assertEqual(list(self.run_dir.iterdir()), [])


class TestBlockCommandOfAPart(LedgerCase):
    """Slice S3 of pr-rewrite: `block`, its part line and `--after-pr` (seam: the PR box)."""

    RUN_YAML = TestThreadCommand.RUN_YAML

    @property
    def run_yaml(self):
        return self.run_dir / "run.yaml"

    def start(self, thread="Ledger/Capture system", number=4, after="context-artifacts"):
        self.run_yaml.write_text(self.RUN_YAML)
        if thread is not None:
            self.assertEqual(self.tool("thread", "--run", str(self.run_dir), "--name", thread)[0], 0)
        args = ["part", "--run", str(self.run_dir), "--number", str(number), "--of", "6"]
        if after is not None:
            args += ["--after", after]
        code, out = self.tool(*args)
        self.assertEqual(code, 0, out)

    def block(self, after_pr=None):
        args = ["block", "--run", str(self.run_dir)]
        if after_pr is not None:
            args += ["--after-pr", str(after_pr)]
        return self.tool(*args)

    def test_a_part_names_the_pull_request_before_it(self):
        # Scenario: A part; Done when (Part: 4 of 6, after #58)
        self.start()
        code, out = self.block(58)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.splitlines(), [
            "> [!NOTE]",
            "> **Thread:** Ledger/Capture system \u00b7 **Part:** 4 of 6, after #58",
        ])

    def test_the_first_part_has_no_after(self):
        # Scenario: The first part (pull-request)
        self.start(number=1, after=None)
        code, out = self.block()
        self.assertEqual(code, 0, out)
        self.assertEqual(out.splitlines(), [
            "> [!NOTE]",
            "> **Thread:** Ledger/Capture system \u00b7 **Part:** 1 of 6",
        ])

    def test_a_part_of_a_run_with_no_thread_names_the_run(self):
        # Requirement: the run line takes the part line too
        self.start(thread=None)
        code, out = self.block(58)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.splitlines(), [
            "> [!NOTE]",
            "> **Run:** pr-rewrite \u00b7 **Part:** 4 of 6, after #58",
        ])

    def test_a_part_with_no_number_before_it_prints_nothing(self):
        # Scenario: A part with no number before it
        self.start()
        result = subprocess.run(
            [sys.executable, str(LEDGER), "block", "--run", str(self.run_dir)],
            capture_output=True, text=True, cwd=self.tmp, env=self.env(),
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertNotIn("unrecognized", result.stderr)
        self.assertEqual(result.stdout, "")



# ---------------------------------------------------------------------------
# phases-review-ship, slice S1: the step and the phase ship. The expected values come from the
# ledger-tool and run-folder deltas of that change, and from the block The ledger tool of its
# interface sheet.

# The full hash of the head that a final review showed, as the note of the event names it.
REVIEW_COMMIT = "4f1c2b9e8d7a6c5b4a3f2e1d0c9b8a7f6e5d4c3b"


class TestEventsOfTheStepShip(LedgerCase):
    """`event --step ship` on a run folder whose `run.yaml` holds the events of idea, build and
    verify, as a run that reaches Ship holds them."""

    def setUp(self):
        super().setUp()
        self.now = NOW
        self.run_yaml = self.run_dir / "run.yaml"

    def env(self):
        env = super().env()
        env["LEDGER_NOW"] = self.now
        return env

    def event(self, step, kind, note=None):
        args = ["event", "--run", str(self.run_dir), "--step", step, "--event", kind]
        if note is not None:
            args += ["--note", note]
        return self.tool(*args)

    def data(self):
        return norm(yaml.safe_load(self.run_yaml.read_text()))

    def earlier_steps(self):
        """The events of the three earlier steps, written with the tool; returns them."""
        for step in ("idea", "build", "verify"):
            for kind in ("started", "ended"):
                code, out = self.event(step, kind)
                self.assertEqual(code, 0, out)
        self.now = LATER
        return self.data()["events"]

    def test_ship_started_appends_one_event_and_keeps_the_earlier_events(self):
        """Scenario: Ship starts

        Fails when: the tool refuses the step `ship` (exit 2), or writes the event `started` of
        the step `ship` with another form, or changes or drops an earlier event of the run.
        """
        before = self.earlier_steps()
        first_bytes = self.run_yaml.read_bytes()
        code, out = self.event("ship", "started")
        self.assertEqual(code, 0, out)
        events = self.data()["events"]
        self.assertEqual(len(events), len(before) + 1)
        self.assertEqual(events[:-1], before)
        self.assertEqual(events[-1], {"at": LATER, "step": "ship", "event": "started",
                                      "note": None, "session": None})
        self.assertTrue(self.run_yaml.read_bytes().startswith(first_bytes))

    def test_ship_started_on_a_run_folder_with_no_run_yaml_creates_it(self):
        """Scenario: Ship starts
        The edge: a run folder with no `run.yaml`, which the tool creates.

        Fails when: the tool takes the step `ship` only on a `run.yaml` that exists, or creates
        the file without the name, the creation time or the one event `started` of `ship`.
        """
        code, out = self.event("ship", "started")
        self.assertEqual(code, 0, out)
        self.assertEqual(
            self.data(),
            {"name": "run", "created": NOW,
             "events": [{"at": NOW, "step": "ship", "event": "started", "note": None,
                         "session": None}]},
        )

    def test_ship_ended_is_the_last_event(self):
        """Scenario: Ship ends

        Fails when: the tool refuses the event `ended` of the step `ship`, or the last event of
        `run.yaml` after the call is not the event `ended` of the step `ship`.
        """
        self.earlier_steps()
        code, out = self.event("ship", "started")
        self.assertEqual(code, 0, out)
        code, out = self.event("ship", "ended")
        self.assertEqual(code, 0, out)
        last = self.data()["events"][-1]
        self.assertEqual((last["step"], last["event"]), ("ship", "ended"))
        self.assertEqual(yaml.safe_load(self.run_yaml.read_text())["events"][-2]["step"], "ship")

    def test_ship_stopped_at_the_final_review_names_the_commit_in_its_note(self):
        """Scenario: Ship waits for the final review

        Fails when: the tool refuses the event `stopped` of the step `ship`, or the last event
        is not that event, or its note does not hold the commit of the review as given.
        """
        self.earlier_steps()
        code, out = self.event("ship", "started")
        self.assertEqual(code, 0, out)
        note = "final review at %s" % REVIEW_COMMIT
        code, out = self.event("ship", "stopped", note=note)
        self.assertEqual(code, 0, out)
        last = self.data()["events"][-1]
        self.assertEqual((last["step"], last["event"]), ("ship", "stopped"))
        self.assertEqual(last["note"], note)
        self.assertIn(REVIEW_COMMIT, last["note"])

    def test_ship_stopped_with_no_note_exits_1_and_leaves_run_yaml_byte_for_byte(self):
        """Scenario: A step stops without a note
        The edge: the step `ship`.

        Fails when: the step `ship` is refused as a wrong call (exit 2) in place of the refusal
        of a missing note (exit 1 that names `note`), or the tool writes a `stopped` of `ship`
        with no note.
        """
        self.earlier_steps()
        before = self.run_yaml.read_bytes()
        code, out = self.event("ship", "stopped")
        self.assertEqual(code, 1, out)
        self.assertIn("note", out.lower())
        self.assertEqual(self.run_yaml.read_bytes(), before)

    def test_an_old_step_and_a_step_outside_the_values_are_still_refused(self):
        """Scenario: An old step is refused for a new event
        Guard: it passes before the code, and holds once the tool takes the step `ship`. Beside
        the old steps it tries `shipping`, a value outside the values.

        Fails when: the tool takes `explore`, `propose` or any other step once it takes `ship`,
        so `--step explore` writes an event to `run.yaml`, or exits with another code than 2, or
        the refusal does not name the value.
        """
        self.earlier_steps()
        for step in OLD_PHASES + ("shipping",):
            with self.subTest(step=step):
                before = self.run_yaml.read_bytes()
                code, out = self.event(step, "started")
                self.assertEqual(code, 2, out)
                self.assertIn(step, out)
                self.assertEqual(self.run_yaml.read_bytes(), before)


class TestWritesOfThePhaseShip(DecisionCase):
    """`ask` and `choice` with `--phase ship`."""

    def test_ask_with_the_phase_ship_writes_an_open_entry_of_the_phase_ship(self):
        """Scenario: A question in Ship

        Fails when: `ask` refuses the phase `ship` (exit 2), or the entry that it writes is not
        open or does not hold `phase: ship`, or `check` fails on the ledger after the write.
        """
        code, out = self.ask(phase="ship")
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "open")
        self.assertEqual(entry["phase"], "ship")
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_choice_with_the_phase_ship_writes_a_settled_entry_of_the_phase_ship(self):
        """Scenario: A question in Ship
        The edge: `choice` in place of `ask`, which writes a settled entry.

        Fails when: `choice` refuses the phase `ship`, or its entry does not hold `phase: ship`,
        or `check` fails on the ledger after the write.
        """
        code, out = self.choice(phase="ship")
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["phase"], "ship")
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_ask_with_an_old_phase_or_a_phase_outside_the_values_is_still_refused(self):
        """Scenario: An old phase for a new write
        Guard: it passes before the code, and holds once `ask` takes the phase `ship`. Beside
        the old phases it tries `shipping`, a value outside the values.

        Fails when: `ask` takes `explore`, `propose` or any other phase once it takes `ship`, so
        `--phase explore` writes an entry to the ledger, or exits with another code than 2, or
        the refusal does not name the phase.
        """
        for phase in OLD_PHASES + ("shipping",):
            with self.subTest(phase=phase):
                before = self.files()
                code, out = self.ask(phase=phase)
                self.assertEqual(code, 2, out)
                self.assertIn(phase, out)
                self.assertEqual(self.files(), before)
                self.assertEqual(self.entries(), [])


class TestCheckOfThePhaseShip(PhaseLedgerCase):
    """`check` on a ledger written by the test."""

    def test_a_ledger_with_an_entry_of_the_phase_ship_passes_check(self):
        """Scenario: An old ledger with the phase explore
        The edge: the values of `phase` hold `ship`, beside `idea` and `verify`.

        Fails when: `check` takes `ship` as an unknown value of `phase`, so a ledger with an
        entry of Ship beside entries of the other phases exits 1.
        """
        self.write_ledger(ledger_entry("q1", "idea", "settled"),
                          ledger_entry("q2", "verify", "settled"),
                          ledger_entry("q3", "ship", "open"))
        code, out = self.check()
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
