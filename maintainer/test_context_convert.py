"""Tests of skills/context/context-convert.py (slice S1 of context-reconcile), run as a subprocess.

Expected values come from the delta spec context-convert of the change and from the map of the
converter in docs/design/context-system.md ("The converter: context-convert"). The converter runs
on a scratch copy of a fixture run folder, maintainer/fixtures/context/convert/small/: a
`questions.yaml` with an idea, one settled question (q1) and one open question (q2), its hash file,
and a `run.yaml` with a `started` and an `ended` event of the step `idea`. The text is made up.

Every command runs with HOME set to a temporary folder, with no `CLAUDE_*`, `GIT_*` or
`CONTEXT_NOW` variable of the caller, and with `PLANNOTATOR_DATA_DIR` set to a folder that does
not exist, so no test reads the Inbox or the transcripts of the person.

Assumptions:
- The command is `skills/context/context-convert.py`, named as the other commands of the folder
  are (task 1.4).
- The count line of a type is a line that holds the type name and its count as words; the
  interface sheet gives no other form ("Output: one line for each record type with its count").
- A question record holds the old `question` as `ask` (the map: "the old question as `ask`").

Slice S2 adds one fixture run folder for each old form under maintainer/fixtures/context/convert/
(made-up text; the folder name says the form) and the tests of the classes below DoneWhenTest.
Its assumptions:
- An old item with no id (the idea, an older wording, a critical mark, an event, a claim of an
  older ledger) is named by a `source` of the old file (`tool:questions.yaml#...` or
  `tool:run.yaml#...`), one source for each item; the spec gives the form only for an old id.
- A choice of the agent is a `decision` and no `question` (the map: "An entry of kind `choice`:
  A `decision`").
- The `thread` block of `run.yaml` becomes an `event` of the kind `thread` with `name` and the
  old `id` as `thread`, and a block of `run.yaml` that no record type holds (`part`) is refused by
  name (requirement: "The converter keeps every entry of an old ledger").

The class EveryRealFormTest holds a test for each form that the dry run on copies of the ledgers of
the runs at work found (task 2.3); its expected values are the session's ruling on each map. Its
assumptions:
- The words of a field that a decision holds no field for follow the old reason, each as a
  paragraph of its own: parts of the reason between blank lines.
- On every entry that becomes a decision, each pro, the con of the pick, the recommended and the
  predicted option follow the old reason as paragraphs `Pro of <label>: <text>`, `Con of the pick:
  <text>`, `Recommended: <label>`, `Predicted: <label>` (the session's wider ruling 1); a closing
  period of such a paragraph does not count, and the order of the middle paragraphs is free.
- A `thread` event of a block with a null id holds no `thread` field at all.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTEXT = ROOT / "skills" / "context"
CONVERT = CONTEXT / "context-convert.py"
RECORD = CONTEXT / "context-record.py"
PRINT = CONTEXT / "context-print.py"
HOOK = ROOT / "hooks" / "compaction.py"
FIXTURES = ROOT / "maintainer" / "fixtures" / "context" / "convert"
SMALL = FIXTURES / "small"
COMPACTION = ROOT / "maintainer" / "fixtures" / "context" / "compaction"
SWITCH_ON = ROOT / "maintainer" / "fixtures" / "check_config" / "compaction_hooks_stated_on" / "i2c.yaml"

# The values of the fixture run folder.
IDEA = "A heron counts the fish of the pond once a day"
SETTLED_ASK = "When does the heron count the fish?"
OPEN_ASK = "Does the heron count the frogs too?"
ENDED_NOTE = "the frog question waits for the owner"
STARTED_AT = "2026-11-02T09:00:00Z"
ENDED_AT = "2026-11-02T09:40:00Z"
SESSION = "6f1d2c3b-4a5e-4f60-8a71-9b2c3d4e5f60"
# The records of the map for the fixture: the idea is a want, each question a question, the
# settled one also an answer, each event an event.
COUNTS = {"want": 1, "question": 2, "answer": 1, "event": 2}


def clean_env(home):
    """The environment of a command: HOME in the temporary folder, nothing of the caller's session."""
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("GIT_", "CLAUDE_")) and key != "CONTEXT_NOW"}
    env["HOME"] = str(home)
    env["PLANNOTATOR_DATA_DIR"] = str(Path(home) / "no-plannotator")
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    return env


def message(done):
    return "exit %d\nstdout: %s\nstderr: %s" % (done.returncode, done.stdout, done.stderr)


class ConvertCase(unittest.TestCase):
    """A scratch home that holds a copy of the fixture run folder."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="context-convert-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.tmp / "home"
        self.home.mkdir()
        self.run_dir = self.copy_run(self.home / ".i2c" / "runs" / "-scratch-project" / "heron-count")

    def copy_run(self, run_dir):
        run_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(SMALL, run_dir)
        return run_dir

    def command(self, script, *args, run_dir=None, cwd=None):
        return subprocess.run(
            [sys.executable, str(script), *args, "--run", str(run_dir or self.run_dir)],
            capture_output=True, text=True, env=clean_env(self.home), cwd=str(cwd or self.tmp),
            timeout=120)

    def convert(self, run_dir=None):
        done = self.command(CONVERT, run_dir=run_dir)
        return done

    def records(self, run_dir=None):
        log = Path(run_dir or self.run_dir) / "log.jsonl"
        self.assertTrue(log.is_file(), "no log.jsonl in the run folder")
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines() if line.strip()]

    def converted(self, run_dir=None):
        """Convert the run folder and return its records; the conversion must exit 0."""
        done = self.convert(run_dir)
        self.assertEqual(done.returncode, 0, message(done))
        return self.records(run_dir)


class ConvertSmallRunTest(ConvertCase):
    """Requirement A run at work is converted into a log, and the records of the first slice."""

    def test_a_run_with_a_ledger_and_a_run_file(self):
        """Scenario: A run with a ledger and a run file
        Fails when: the converter exits other than 0, writes no log.jsonl, writes a record count
        per type other than one record for each old record of the map, or prints no line with the
        count of a type it wrote.
        """
        self.assertFalse((self.run_dir / "log.jsonl").exists())
        done = self.convert()
        self.assertEqual(done.returncode, 0, message(done))
        records = self.records()
        counts = {}
        for record in records:
            counts[record.get("type")] = counts.get(record.get("type"), 0) + 1
        self.assertEqual(counts, COUNTS)
        lines = done.stdout.splitlines()
        for kind, count in COUNTS.items():
            with self.subTest(type=kind):
                self.assertTrue(
                    any(re.search(r"\b%s\b" % kind, line) and re.search(r"\b%d\b" % count, line)
                        for line in lines),
                    "no line of the output gives the count %d of %s:\n%s" % (count, kind, done.stdout))

    def test_a_converted_log_passes_the_check(self):
        """Scenario: A converted log passes the check
        Fails when: `context-record check` finds a line of the converted log that does not fit its
        type, an `about` that names no record, or a home path, so it exits other than 0 or prints.
        """
        self.converted()
        done = self.command(RECORD, "check")
        self.assertEqual(done.returncode, 0, message(done))
        self.assertEqual(done.stdout, "")
        self.assertEqual(done.stderr, "")

    def test_a_converted_run_resumes(self):
        """Scenario: A converted run resumes
        Fails when: `context-print resume` on the converted run does not print the idea, the newest
        event with its note, or the open question, or prints the settled question as open.
        """
        self.converted()
        done = self.command(PRINT, "resume")
        self.assertEqual(done.returncode, 0, message(done))
        lines = done.stdout.splitlines()
        self.assertIn("Idea: %s" % IDEA, lines)
        self.assertIn("Last event: ended, step idea: %s" % ENDED_NOTE, lines)
        self.assertIn("Open questions:", lines)
        self.assertIn("- %s (not sent)" % OPEN_ASK, lines)
        self.assertNotIn("- %s (not sent)" % SETTLED_ASK, lines)

    def test_the_idea_of_a_ledger(self):
        """Scenario: The idea of a ledger
        Fails when: the idea of a ledger with an empty `idea_history` becomes no `want`, a `want`
        with no `idea` true, a `want` with other words, or more than one `want`.
        """
        wants = [r for r in self.converted() if r.get("type") == "want"]
        self.assertEqual([(r["body"].get("text"), r["body"].get("idea")) for r in wants],
                         [(IDEA, True)])

    def test_an_open_question(self):
        """Scenario: An open question
        Fails when: the open entry becomes no `question` record, more than one, or a `question`
        with an `answer` that names it.
        """
        records = self.converted()
        asked = [r for r in records if r.get("type") == "question" and r["body"].get("ask") == OPEN_ASK]
        self.assertEqual(len(asked), 1, "the question records of the open entry: %r" % asked)
        answers = [r for r in records if r.get("type") == "answer" and asked[0]["id"] in r.get("about", [])]
        self.assertEqual(answers, [])

    def test_a_started_and_an_ended_event(self):
        """Scenario: A started and an ended event
        Fails when: the two events of run.yaml do not become two `event` records of the kinds
        `started` and `ended` with the step `idea`, in the order of the old times, each with its
        old time in `at`.
        """
        events = [(r["body"].get("kind"), r["body"].get("step"), r.get("at"))
                  for r in self.converted() if r.get("type") == "event"]
        self.assertEqual(events, [("started", "idea", STARTED_AT), ("ended", "idea", ENDED_AT)])


class DoneWhenTest(ConvertCase):
    """Done when of slice S1: the fixture run converts into a log that the check accepts and the
    resume prints, and the compaction hook finds that run by its log."""

    def git(self, *args):
        subprocess.run(["git", *args], env=clean_env(self.home), check=True, capture_output=True)

    def test_done_when_the_converted_run_is_found_by_its_log(self):
        """Scenario: Done when
        Fails when: the converted log is refused by `context-record check`, has no resume print,
        or the hook after a compaction does not save the summary in the converted run folder,
        whose log holds the newest event of the session.

        The project holds a second run folder with only a run file whose event of the session is
        later: a hook that still finds its run by `run.yaml` saves the summary there.
        """
        repo = self.tmp / "repo"
        repo.mkdir()
        self.git("init", "-q", str(repo))
        shutil.copyfile(SWITCH_ON, repo / "i2c.yaml")
        project = str(repo.resolve()).replace("/", "-")
        runs = self.home / ".i2c" / "runs" / project
        run_dir = self.copy_run(runs / "heron-count")
        unconverted = runs / "older-tool"
        unconverted.mkdir()
        (unconverted / "run.yaml").write_text(
            'name: "older-tool"\ncreated: 2026-11-03T08:00:00Z\nevents:\n'
            "  - at: 2026-11-03T08:00:00Z\n    step: idea\n    event: started\n"
            '    note: null\n    session: "%s"\n' % SESSION, encoding="utf-8")

        self.converted(run_dir)
        check = self.command(RECORD, "check", run_dir=run_dir)
        self.assertEqual((check.returncode, check.stdout), (0, ""), message(check))
        resume = self.command(PRINT, "resume", run_dir=run_dir)
        self.assertEqual(resume.returncode, 0, message(resume))
        self.assertIn("Idea: %s" % IDEA, resume.stdout.splitlines())

        payload = json.loads((COMPACTION / "post.json").read_text(encoding="utf-8"))
        payload.update({"cwd": str(repo), "session_id": SESSION})
        hook = subprocess.run([sys.executable, str(HOOK), "post"], input=json.dumps(payload),
                              capture_output=True, text=True, cwd=str(repo),
                              env=clean_env(self.home), timeout=60)
        self.assertEqual(hook.returncode, 0, message(hook))
        saved = sorted((run_dir / "compactions").glob("*.md")) if (run_dir / "compactions").is_dir() else []
        self.assertEqual([p.read_text(encoding="utf-8").rstrip("\n") for p in saved],
                         [payload["compact_summary"]])
        self.assertFalse((unconverted / "compactions").exists())


# ---------------------------------------------------------------------------------------------
# Slice S2: the converter maps every old form. Each test converts one fixture folder of
# maintainer/fixtures/context/convert/; the expected values are the made-up text of that folder.

OWNER_WHY = "A count at dawn sees each fish once."
MARK_ASK = "Which mark does the heron use to keep the count?"
STONE = "A tally on a stone"
STONE_REASON = "A stone keeps the tally through rain."
STONE_DOUBT = "A flood may cover the stone."
BEHAVIOUR = "The count of the fish"
FAKE_SESSION = "00000000-0000-4000-8000-00000000a001"


def from_old(records, old_id, type_=None):
    """The records whose source names the old id `old_id` of the ledger, of `type_` when given."""
    return [r for r in records if r.get("source") == "tool:questions.yaml#%s" % old_id
            and (type_ is None or r.get("type") == type_)]


def naming(records, record, type_):
    """The records of `type_` whose `about` names `record`."""
    return [r for r in records if r.get("type") == type_ and record["id"] in (r.get("about") or [])]


def paragraphs(text):
    """The paragraphs of a text: the parts between blank lines."""
    return [part for part in (text or "").split("\n\n") if part.strip()]


def of_type(records, type_):
    return [r for r in records if r.get("type") == type_]


class FixtureCase(ConvertCase):
    """A scratch home; each test copies the fixture folder of the form it converts."""

    def fixture(self, name):
        run_dir = self.home / ".i2c" / "runs" / "-scratch-project" / name
        run_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(FIXTURES / name, run_dir)
        return run_dir

    def single(self, records, old_id, type_):
        found = from_old(records, old_id, type_)
        self.assertEqual(len(found), 1, "the %s records of %s: %r" % (type_, old_id, found))
        return found[0]


class EveryEntryTest(FixtureCase):
    """Requirement The converter keeps every entry of an old ledger."""

    def test_every_old_entry_has_its_record(self):
        """Scenario: Every old entry has its record
        Fails when: an old entry, claim, mark, event or the idea of the fixture is named by the
        source of no record (dropped in silence or refused), or the counts that the converter
        prints do not add up to the records of the log, type by type.
        """
        run_dir = self.fixture("every-entry")
        done = self.convert(run_dir)
        self.assertEqual(done.returncode, 0, message(done))
        records = self.records(run_dir)
        sources = [r.get("source") for r in records]
        for old_id in ("q1", "q2", "q3", "c1", "c2"):
            with self.subTest(old=old_id):
                self.assertIn("tool:questions.yaml#%s" % old_id, sources)
        for type_, many, prefix in (("want", 1, "tool:questions.yaml#"), ("critical", 1, "tool:questions.yaml#"),
                                    ("event", 3, "tool:run.yaml#")):
            with self.subTest(type=type_):
                found = of_type(records, type_)
                self.assertEqual(len(found), many, found)
                self.assertTrue(all(r["source"].startswith(prefix) for r in found), found)
                self.assertEqual(len({r["source"] for r in found}), many, "one source for each old item")
        actual = {}
        for record in records:
            actual[record["type"]] = actual.get(record["type"], 0) + 1
        printed = {}
        for line in done.stdout.splitlines():
            names = [t for t in actual if re.search(r"\b%s\b" % t, line)]
            numbers = re.findall(r"\b\d+\b", line)
            if len(names) == 1 and len(numbers) == 1:
                printed[names[0]] = int(numbers[0])
        self.assertEqual(printed, actual, "the printed counts:\n%s" % done.stdout)
        self.assertEqual(sum(printed.values()), len(records))

    def test_a_thread_block_becomes_a_thread_event(self):
        """Scenario: Every old entry has its record (the `thread` block of run.yaml)
        Fails when: the `thread` block of run.yaml is dropped in silence, or becomes no `event`
        of the kind `thread` with its name and its id, so the resume print shows no thread.
        """
        run_dir = self.fixture("thread")
        records = self.converted(run_dir)
        threads = [r["body"] for r in of_type(records, "event") if r["body"].get("kind") == "thread"]
        self.assertEqual([(b.get("name"), b.get("thread")) for b in threads],
                         [("Heron count", "msg_000000heron0000000000009")])
        resume = self.command(PRINT, "resume", run_dir=run_dir)
        self.assertEqual(resume.returncode, 0, message(resume))
        lines = resume.stdout.splitlines()
        self.assertIn("Threads:", lines)
        self.assertIn("- msg_000000heron0000000000009 Heron count", lines)

    def test_a_block_that_no_type_holds_is_refused_by_name(self):
        """Scenario: Every old entry has its record (a block of run.yaml that no type holds)
        Fails when: the `part` block of run.yaml, which no record type holds, is dropped in
        silence (exit 0, or a log is written), or the refusal does not name `part`.
        """
        run_dir = self.fixture("part")
        done = self.convert(run_dir)
        self.assertEqual(done.returncode, 1, message(done))
        self.assertRegex(done.stderr, r"\bpart\b")
        self.assertFalse((run_dir / "log.jsonl").exists())


class OldFormTest(FixtureCase):
    """The requirements of the map: the idea, the questions, the choices, the links, the claims,
    the critical marks, the events and the autonomy."""

    def test_an_event_of_an_old_step(self):
        """Scenario: An event of an old step
        Guard (delivered early by S1).
        Fails when: a `started` event of the step `explore` or `propose` becomes an event of
        another step than `idea`, or is refused.
        """
        records = self.converted(self.fixture("old-steps"))
        self.assertEqual([(r["body"].get("kind"), r["body"].get("step")) for r in of_type(records, "event")],
                         [("started", "idea"), ("started", "idea")])

    def test_a_ledger_with_older_wordings(self):
        """Scenario: A ledger with older wordings
        Fails when: the two older wordings of `idea_history` do not become two `want` records
        after the `want` with `idea` true, an older wording takes `idea` true (so the resume
        shows an old wording), or the run is refused.
        """
        run_dir = self.fixture("idea-history")
        records = self.converted(run_dir)
        wants = [(i, r) for i, r in enumerate(records) if r.get("type") == "want"]
        ideas = [(i, r) for i, r in wants if r["body"].get("idea") is True]
        self.assertEqual([r["body"].get("text") for _, r in ideas],
                         ["A heron counts the fish and the frogs of the pond"])
        older = [(i, r) for i, r in wants if r["body"].get("idea") is not True]
        self.assertEqual(sorted(r["body"].get("text") for _, r in older),
                         ["A heron counts the fish", "A heron counts the fish of the pond once a day"])
        self.assertTrue(all(i > ideas[0][0] for i, _ in older), "an older wording stands before the idea")
        resume = self.command(PRINT, "resume", run_dir=run_dir)
        self.assertIn("Idea: A heron counts the fish and the frogs of the pond", resume.stdout.splitlines())

    def test_a_settled_question(self):
        """Scenario: A settled question
        Guard (delivered early by S1).
        Fails when: the entry that the owner settled with the letter a and a why gives no
        `question`, or no `answer` by `owner` that names it with the label of a as `choice` and
        the why.
        """
        records = self.converted(self.copy_run(self.home / ".i2c" / "runs" / "-scratch-project" / "settled"))
        question = self.single(records, "q1", "question")
        answers = naming(records, question, "answer")
        self.assertEqual([(a.get("by"), a["body"].get("choice"), a["body"].get("why")) for a in answers],
                         [("owner", "At dawn", OWNER_WHY)])

    def test_an_answer_in_the_owners_words(self):
        """Scenario: An answer in the owner's words
        Guard (delivered early by S1).
        Fails when: an answer with the letter `other` does not hold the owner's words as
        `other`, or holds a `choice`.
        """
        records = self.converted(self.fixture("answer-other"))
        answer = naming(records, self.single(records, "q1", "question"), "answer")
        self.assertEqual(len(answer), 1, answer)
        self.assertEqual(answer[0]["body"].get("other"), "Count them when the mist lifts")
        self.assertNotIn("choice", answer[0]["body"])

    def test_a_delegated_answer(self):
        """Scenario: A delegated answer
        Fails when: an old answer `by: delegated` is refused, or becomes an `answer` that is not
        by `agent` or does not hold `delegated` true.
        """
        records = self.converted(self.fixture("answer-delegated"))
        answer = naming(records, self.single(records, "q1", "question"), "answer")
        self.assertEqual([(a.get("by"), a["body"].get("delegated"), a["body"].get("choice")) for a in answer],
                         [("agent", True, "At noon")])

    def test_a_rule_answer(self):
        """Scenario: A rule answer
        Fails when: an old answer `by: rule` is refused, or becomes an `answer` that is not by
        `rule` or does not hold the file of the rule as `rule`.
        """
        records = self.converted(self.fixture("answer-rule"))
        answer = naming(records, self.single(records, "q1", "question"), "answer")
        self.assertEqual([(a.get("by"), a["body"].get("rule")) for a in answer],
                         [("rule", "docs/rules/counting.md")])

    def test_the_fields_that_no_reader_used(self):
        """Scenario: The fields that no reader used
        Fails when: the words of `thoughts` are not in the `background` of the question (or the
        old background is lost), or a record keeps `thoughts`, `predicted_outcome`, `observed` or
        `leads_to` as a field, or a line of the log holds their words.
        """
        run_dir = self.fixture("unused-fields")
        records = self.converted(run_dir)
        background = self.single(records, "q1", "question")["body"].get("background") or ""
        self.assertIn("The owner counts by the light, not by the clock.", background)
        self.assertIn("The pond is quiet at dawn and busy at noon.", background)
        for record in records:
            for key in ("thoughts", "predicted_outcome", "observed", "leads_to"):
                self.assertNotIn(key, record["body"], record)
        log = (run_dir / "log.jsonl").read_text(encoding="utf-8")
        self.assertNotIn("One requirement on the hour of the count", log)
        self.assertNotIn("The count ran at dawn for a week", log)

    def test_a_choice_of_the_agent(self):
        """Scenario: A choice of the agent
        Fails when: an entry of the kind `choice` by the agent is refused, becomes a `question`,
        or its `decision` is not by `agent` or lacks the old question as `ask`, the label of the
        pick, the reason, the doubt, each option as a choice, a `con` for each option not picked
        (and none on the pick), the scope or the evidence folder.
        """
        records = self.converted(self.fixture("choice-agent"))
        self.assertEqual(from_old(records, "q1", "question"), [])
        decision = self.single(records, "q1", "decision")
        body = decision["body"]
        self.assertEqual(decision.get("by"), "agent")
        self.assertEqual((body.get("ask"), body.get("pick"), paragraphs(body.get("reason"))[:1], body.get("doubt"),
                          body.get("scope")),
                         (MARK_ASK, STONE, [STONE_REASON], STONE_DOUBT, "program-design"))
        self.assertEqual([(c.get("label"), c.get("con")) for c in body.get("choice") or []],
                         [(STONE, None), ("A notch in a reed", "A reed breaks in the wind"),
                          ("A song of numbers", "A song is forgotten by noon")])
        self.assertEqual(body.get("evidence"), ["evidence/01-stone-tally"])

    def test_a_converted_run_resumes_with_its_decisions(self):
        """Scenario: A converted run resumes (the decisions with their why)
        Fails when: the resume print of a converted run with a choice of the agent shows no
        `Decisions:` line, or not the decision with its pick and its reason.
        """
        run_dir = self.fixture("choice-agent")
        self.converted(run_dir)
        resume = self.command(PRINT, "resume", run_dir=run_dir)
        self.assertEqual(resume.returncode, 0, message(resume))
        lines = resume.stdout.splitlines()
        self.assertIn("Decisions:", lines)
        self.assertIn("- %s: %s, because %s" % (MARK_ASK, STONE, STONE_REASON), lines)

    def test_a_choice_by_a_rule(self):
        """Scenario: A choice by a rule
        Fails when: an entry of the kind `choice` by a rule is refused, or its `decision` is not
        by `rule` or does not hold the file of the rule as `rule`.
        """
        records = self.converted(self.fixture("choice-rule"))
        decision = self.single(records, "q1", "decision")
        self.assertEqual((decision.get("by"), decision["body"].get("rule"), decision["body"].get("pick")),
                         ("rule", "docs/rules/tally.md", STONE))

    def test_a_sent_question(self):
        """Scenario: A sent question
        Fails when: an entry with `asked_in` of an Inbox send is refused, or gives no `status`
        `sent` on its `question`, or the `ref` of that status lacks the message id or the key.
        """
        records = self.converted(self.fixture("sent"))
        statuses = naming(records, self.single(records, "q1", "question"), "status")
        self.assertEqual([s["body"].get("state") for s in statuses], ["sent"])
        ref = statuses[0]["body"].get("ref") or ""
        self.assertIn("msg_000000heron0000000000001", ref)
        self.assertIn("q-heron001", ref)

    def test_a_replaced_entry(self):
        """Scenario: A replaced entry
        Fails when: an entry that replaces another is refused, or its new record does not hold
        the id of the new record of the replaced entry in `replaces`.
        """
        records = self.converted(self.fixture("replaced"))
        old = self.single(records, "q1", "question")
        new = self.single(records, "q2", "question")
        self.assertEqual(new["body"].get("replaces"), old["id"])

    def test_a_dropped_entry(self):
        """Scenario: A dropped entry
        Fails when: a dropped entry is refused, gives no record, or gives no `status` `dropped`
        that names its record.
        """
        records = self.converted(self.fixture("dropped"))
        statuses = naming(records, self.single(records, "q1", "question"), "status")
        self.assertEqual([s["body"].get("state") for s in statuses], ["dropped"])

    def test_a_kept_entry(self):
        """Scenario: A kept entry
        Fails when: an entry with two keeps in `kept` is refused, or its `decision` does not get
        two `status` `kept` records, one for each keep with the why of that keep.
        """
        records = self.converted(self.fixture("kept"))
        statuses = naming(records, self.single(records, "q2", "decision"), "status")
        self.assertEqual([(s["body"].get("state"), s["body"].get("why")) for s in statuses],
                         [("kept", "The mark does not hang on the hour of the count."),
                          ("kept", "A stone keeps the tally at any hour.")])

    def test_an_entry_that_waits_for_a_second_look(self):
        """Scenario: An entry that waits for a second look
        Fails when: the `second_look` mark is refused, is written as a record or a field, or
        `context-record check --settled` does not find the second look of the decision from the
        links of the converted log.
        """
        run_dir = self.fixture("second-look")
        records = self.converted(run_dir)
        decision = self.single(records, "q2", "decision")
        self.assertEqual(naming(records, decision, "status"), [])
        for record in records:
            self.assertNotIn("second_look", record["body"], record)
        check = self.command(RECORD, "check", "--settled", run_dir=run_dir)
        self.assertIn("%s: decision waits for a second look" % decision["id"], check.stdout.splitlines(),
                      message(check))

    def test_a_claim_of_each_mark(self):
        """Scenario: A claim of each mark
        Fails when: a claim is refused or dropped, or a `claim` record lacks its mark (`true`,
        `false` or `open`), its source or its `read_at` commit.
        """
        records = self.converted(self.fixture("claims"))
        claims = {r["body"].get("claim"): (r["body"].get("mark"), r["body"].get("source"), r["body"].get("read_at"))
                  for r in of_type(records, "claim")}
        self.assertEqual(claims, {
            "The pond holds one kind of fish": ("true", "pond/fish.md:3", "1a2b3c4"),
            "The heron counts at night": ("false", "pond/heron.md:7", "1a2b3c4"),
            "The heron sees in the dark": ("open", "evidence/02-heron-eyes", "5d6e7f8"),
        })
        self.assertEqual(len(of_type(records, "claim")), 3)

    def test_a_claim_with_no_id(self):
        """Scenario: A claim of each mark (a claim of an older ledger, with no id)
        Fails when: a claim with no `id`, the form of the older ledgers, is refused or dropped.
        """
        records = self.converted(self.fixture("claim-no-id"))
        self.assertEqual([(r["body"].get("claim"), r["body"].get("mark")) for r in of_type(records, "claim")],
                         [("The pond holds one kind of fish", "true")])

    def test_a_mark_that_stands(self):
        """Scenario: A mark that stands
        Fails when: a mark of the list `critical` is refused, or gives no `critical` record by
        `agent` with the behaviour, the criterion and the why, or gets a `status` on it.
        """
        records = self.converted(self.fixture("critical-stands"))
        marks = of_type(records, "critical")
        self.assertEqual([(m.get("by"), m["body"].get("behaviour"), m["body"].get("criterion"), m["body"].get("why"))
                          for m in marks],
                         [("agent", BEHAVIOUR, "lost-data", "A lost count cannot be made again.")])
        self.assertEqual(naming(records, marks[0], "status"), [])

    def test_a_mark_that_the_owner_dropped(self):
        """Scenario: A mark that the owner dropped
        Fails when: a mark with `dropped_by: owner` is refused, or gives no `critical` record, or
        no `status` `dropped` by `owner` that names it and holds the why of the drop.
        """
        records = self.converted(self.fixture("critical-dropped"))
        marks = of_type(records, "critical")
        self.assertEqual([m["body"].get("behaviour") for m in marks], [BEHAVIOUR])
        statuses = naming(records, marks[0], "status")
        self.assertEqual([(s.get("by"), s["body"].get("state"), s["body"].get("why")) for s in statuses],
                         [("owner", "dropped", "A count is made again the next dawn, so none is lost.")])

    def test_a_stopped_event_with_its_note(self):
        """Scenario: A stopped event with its note
        Guard (delivered early by S1).
        Fails when: a `stopped` event with the note `plan gate` gives no `event` of the kind
        `stopped` that holds that note.
        """
        records = self.converted(self.fixture("stopped"))
        stopped = [r["body"] for r in of_type(records, "event") if r["body"].get("kind") == "stopped"]
        self.assertEqual([b.get("note") for b in stopped], ["plan gate"])

    def test_the_session_of_an_event(self):
        """Scenario: The session of an event
        Guard (delivered early by S1).
        Fails when: an old event that holds the id of a session gives an `event` record that does
        not hold that id as `session`.
        """
        records = self.converted(self.fixture("stopped"))
        self.assertEqual([r["body"].get("session") for r in of_type(records, "event")],
                         [FAKE_SESSION, FAKE_SESSION])

    def test_a_run_with_an_autonomy(self):
        """Scenario: A run with an autonomy
        Fails when: the `autonomy` block of run.yaml is refused or dropped, gives other than one
        `event` of the kind `autonomy` with the value `run`, or `context-print autonomy` does not
        print `run` from the run.
        """
        run_dir = self.fixture("autonomy")
        records = self.converted(run_dir)
        autonomy = [r["body"].get("value") for r in of_type(records, "event") if r["body"].get("kind") == "autonomy"]
        self.assertEqual(autonomy, ["run"])
        shown = self.command(PRINT, "autonomy", run_dir=run_dir)
        self.assertEqual((shown.returncode, shown.stdout.strip()), (0, "run (run)"), message(shown))

    def test_a_run_with_no_autonomy(self):
        """Scenario: A run with no autonomy
        Guard (delivered early by S1).
        Fails when: a run file with no `autonomy` block gives an `event` of the kind `autonomy`.
        """
        records = self.converted()
        self.assertEqual([r for r in of_type(records, "event") if r["body"].get("kind") == "autonomy"], [])


NO_BACKGROUND = "The old ledger kept no background for this question."
NEST_WHY = "The stone sits by the nest."


class EveryRealFormTest(FixtureCase):
    """Requirement The converter keeps every entry of an old ledger: the forms that the dry run on
    copies of the ledgers of the runs at work found (task 2.3), with the session's ruling on each map.
    One fixture folder for each form; the text is made up."""

    def test_a_question_settled_by_the_agent_becomes_a_decision(self):
        """Scenario: Every old entry has its record (a question settled with `answer.by: agent`)
        Guard (delivered early by S2).
        Fails when: an entry of the kind `question` settled with `by: agent` is refused, becomes a
        `question` or an `answer`, or its `decision` is not by `agent` or lacks the old question as
        `ask`, the label of the picked letter as `pick`, the doubt, the scope, each option as a
        choice, or a `con` for each option not picked (and none on the pick).
        """
        records = self.converted(self.fixture("question-by-agent"))
        self.assertEqual(from_old(records, "q1", "question"), [])
        self.assertEqual(from_old(records, "q1", "answer"), [])
        decision = self.single(records, "q1", "decision")
        body = decision["body"]
        self.assertEqual((decision.get("by"), body.get("ask"), body.get("pick"), body.get("doubt"), body.get("scope")),
                         ("agent", MARK_ASK, STONE, STONE_DOUBT, "program-design"))
        self.assertEqual([(c.get("label"), c.get("con")) for c in body.get("choice") or []],
                         [(STONE, None), ("A notch in a reed", "A reed breaks in the wind"),
                          ("A song of numbers", "A song is forgotten by noon")])

    def assertFolded(self, reason, expected):
        """The reason starts with the old reason and holds each expected line as a paragraph of its
        own after it; a closing period of a paragraph does not count."""
        parts = [part.strip().rstrip(".") for part in paragraphs(reason)]
        self.assertEqual(parts[:1], [STONE_REASON.rstrip(".")], reason)
        for line in expected:
            with self.subTest(paragraph=line):
                self.assertIn(line.rstrip("."), parts[1:], "no paragraph %r in the reason:\n%s" % (line, reason))

    def test_a_question_settled_by_the_agent_keeps_its_folded_fields(self):
        """Scenario: Every old entry has its record (the pros, the con of the pick, the recommended
        and the predicted option of a question settled with `answer.by: agent`)
        Fails when: a field of the old question that the decision type has no field for is dropped:
        the reason does not start with the old reason, or lacks a paragraph of its own `Pro of
        <label>: <text>` for each pro (the pick's included), `Con of the pick: <text>`,
        `Recommended: <label>` or `Predicted: <label>`; or the con of the pick stands on its choice.
        """
        records = self.converted(self.fixture("question-by-agent"))
        body = self.single(records, "q1", "decision")["body"]
        self.assertFolded(body.get("reason"), [
            "Pro of A tally on a stone: A stone lasts through the rain.",
            "Pro of A notch in a reed: A reed is easy to carry.",
            "Con of the pick: A stone is heavy to lift.",
            "Recommended: A song of numbers",
            "Predicted: A notch in a reed",
        ])
        self.assertEqual([c.get("con") for c in body.get("choice") or [] if c.get("label") == STONE], [None])

    def test_a_choice_of_the_agent_keeps_its_folded_fields(self):
        """Scenario: Every old entry has its record (the pros, the con of the pick, the recommended
        and the predicted option of an entry of the kind `choice` by the agent)
        Fails when: a field of the old choice that the decision type has no field for is dropped:
        the reason does not start with the old reason, or lacks a paragraph of its own `Pro of
        <label>: <text>` for each of the three pros, `Con of the pick: <text>`, `Recommended:
        <label>` or `Predicted: <label>`; or the con of an option not picked is not a `con` of its
        choice, or the con of the pick stands on its choice.
        """
        records = self.converted(self.fixture("choice-folded-options"))
        body = self.single(records, "q1", "decision")["body"]
        self.assertFolded(body.get("reason"), [
            "Pro of A tally on a stone: A stone lasts through the rain.",
            "Pro of A notch in a reed: A reed is easy to carry.",
            "Pro of A song of numbers: A song needs nothing to carry.",
            "Con of the pick: A stone is heavy to lift.",
            "Recommended: A notch in a reed",
            "Predicted: A song of numbers",
        ])
        self.assertEqual([(c.get("label"), c.get("con")) for c in body.get("choice") or []],
                         [(STONE, None), ("A notch in a reed", "A reed breaks in the wind"),
                          ("A song of numbers", "A song is forgotten by noon")])

    def test_the_fields_a_decision_holds_no_field_for_follow_its_reason(self):
        """Scenario: Every old entry has its record (thoughts, background, stakes, stopped,
        holds_up and the answer's why on an entry that becomes a decision)
        Guard (delivered early by S2).
        Fails when: one of `thoughts`, `background`, `stakes`, `stopped`, `holds_up` or the why of
        the answer of a choice is dropped, is not a paragraph of its own after the old reason, or
        the old reason is not the first paragraph.
        """
        records = self.converted(self.fixture("decision-folded-fields"))
        parts = paragraphs(self.single(records, "q1", "decision")["body"].get("reason"))
        self.assertEqual(parts[:1], [STONE_REASON])
        self.assertEqual(sorted(parts[1:]), sorted([
            "A mark the heron can read from the air is best.",
            "The heron keeps the count from one dawn to the next.",
            "A lost tally means a day with no count.",
            "The heron waited for the rain to stop.",
            "The count of the frogs waits on this mark.",
            NEST_WHY,
        ]))

    def test_a_question_written_before_the_field_background(self):
        """Scenario: Every old entry has its record (a question with no `background` key)
        Guard (delivered early by S2).
        Fails when: a question of a ledger written before the field `background` existed is
        refused, or its `question` record does not hold the fixed background that says the old
        ledger kept none.
        """
        records = self.converted(self.fixture("no-background"))
        self.assertEqual(self.single(records, "q1", "question")["body"].get("background"), NO_BACKGROUND)

    def test_a_question_asked_in_the_chat(self):
        """Scenario: Every old entry has its record (`asked_in` with `via: chat` and a null message
        and key, on a question)
        Guard (delivered early by S2).
        Fails when: a question asked in the chat is refused, or gives other than one `status`
        `sent` on its `question`, or that status lacks the why `asked in the chat` or holds a ref.
        """
        records = self.converted(self.fixture("sent-chat"))
        statuses = naming(records, self.single(records, "q1", "question"), "status")
        self.assertEqual([(s["body"].get("state"), s["body"].get("why"), "ref" in s["body"]) for s in statuses],
                         [("sent", "asked in the chat", False)])

    def test_a_choice_asked_in_the_chat(self):
        """Scenario: Every old entry has its record (`asked_in` with `via: chat` and a null message
        and key, on an entry that becomes a decision)
        Guard (delivered early by S2).
        Fails when: a choice asked in the chat is refused, its reason holds more than the old
        reason (a line `Asked in the Inbox` for a chat send), or a `status` names its decision.
        """
        records = self.converted(self.fixture("sent-chat"))
        decision = self.single(records, "q2", "decision")
        self.assertEqual(decision["body"].get("reason"), STONE_REASON)
        self.assertEqual(naming(records, decision, "status"), [])

    def test_a_choice_sent_in_the_inbox(self):
        """Scenario: Every old entry has its record (a `sent` status on a decision: an Inbox
        `asked_in` on an entry that becomes a decision)
        Guard (delivered early by S2).
        Fails when: a choice with an Inbox `asked_in` is refused, its reason does not end with the
        paragraph `Asked in the Inbox: <message>/<key>.`, or a `status` names its decision.
        """
        records = self.converted(self.fixture("sent-decision"))
        decision = self.single(records, "q1", "decision")
        self.assertEqual(paragraphs(decision["body"].get("reason")),
                         [STONE_REASON, NEST_WHY, "Asked in the Inbox: msg_000000heron0000000000002/q-heron002."])
        self.assertEqual(naming(records, decision, "status"), [])

    def test_a_thread_block_with_a_null_id(self):
        """Scenario: Every old entry has its record (a `thread` block of run.yaml with a null id)
        Guard (delivered early by S2).
        Fails when: a `thread` block whose `id` is null is refused or dropped, or gives other than
        one `event` of the kind `thread` that holds the name and no `thread` field.
        """
        records = self.converted(self.fixture("thread-no-id"))
        threads = [r["body"] for r in of_type(records, "event") if r["body"].get("kind") == "thread"]
        self.assertEqual(threads, [{"kind": "thread", "name": "Heron count"}])


class DoneWhenS2Test(FixtureCase):
    """Done when of slice S2: each old form has a fixture, and the converter turns it into records
    that the check accepts."""

    def test_done_when_each_fixture_converts_and_passes_the_check(self):
        """Scenario: Done when
        Fails when: a fixture folder of an old form (every folder under
        maintainer/fixtures/context/convert/ but `part`, which holds a block no type holds) is
        refused by the converter, or its log is refused by `context-record check`.
        """
        names = sorted(p.name for p in FIXTURES.iterdir() if p.is_dir() and p.name != "part")
        self.assertGreaterEqual(len(names), 21, names)
        for name in names:
            with self.subTest(fixture=name):
                run_dir = self.fixture(name)
                done = self.convert(run_dir)
                self.assertEqual(done.returncode, 0, message(done))
                check = self.command(RECORD, "check", run_dir=run_dir)
                self.assertEqual((check.returncode, check.stdout), (0, ""), message(check))


if __name__ == "__main__":
    unittest.main()
