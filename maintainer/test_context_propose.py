"""Tests of skills/context/context-propose.py (change context-capture), run as a subprocess.

Expected values come from the spec context-propose of the change and its interface sheet (### The proposer
and the transcript net in openspec/changes/context-capture/design.md). Each test runs the command in a
scratch git repo in a temporary folder that holds a copy of maintainer/fixtures/check_config/valid/i2c.yaml,
a file with no `global.capture`, with HOME set to a scratch home, the GIT_* and CLAUDE_* variables removed,
PLANNOTATOR_DATA_DIR an empty scratch folder, CONTEXT_GH the stub gh of maintainer/fixtures/context/artifacts/gh
in its mode `fail`, and CONTEXT_MODEL the stub model command of maintainer/fixtures/context/propose/model, so
no test reaches a model, GitHub, the network or a file of the owner.

The stub model records its argument list and its standard input in a calls file and prints a reply file. The
interface sheet hides the reply form of the model; the tests take the form that the stub's docstring gives:
{"candidates": [{"type", "summary", "quote", "tags", "general"}]}.

Slice S1 (A message becomes a proposal and a card): `context-record add proposal` with its required fields;
`message` on one owner message that the stub model reports as one lasting like
(maintainer/fixtures/context/propose/one-like.json), in a run whose newest `started` event is of the step
`build`. A waiting proposal is read through the replay of the core, the public reading of a log.

Slice S2 (The key sets what a proposal does): the key `global.capture.proposals` is written into the i2c.yaml
of the scratch repo, and into the workspace file, the i2c.yaml with a block `workspace` in the folder that
holds the scratch repo (the folder above the primary checkout, as `context-print autonomy` reads it with no
`--repo`). The value `off` is written as the owner writes it, with no quotes. The stub model reports one want
(maintainer/fixtures/context/propose/one-want.json) or one candidate of type `unsure`
(maintainer/fixtures/context/propose/one-unsure.json), or both for one message
(maintainer/fixtures/context/propose/want-and-unsure.json).

Slice S3 (The proposer sorts, and stops cleanly): an open question is added with `context-record add question`;
the stub model reports no candidate (maintainer/fixtures/context/propose/no-candidates.json) or prints text that
is not JSON (maintainer/fixtures/context/propose/not-json.txt); the stub model command
maintainer/fixtures/context/propose/model-fail records its call like the stub `model`, prints a good reply and
exits 3. With no model command, CONTEXT_MODEL is unset and PATH is one empty scratch folder, so no `claude` is on
it. A status of the proposer is a `status` record whose body holds `part` `proposer` and `state` `off`.

Slice S6 (The confirm and the whole batch): the type files of `proposal` and `confirm` through
`context-record add` and `context-record check --settled`. A record that the scenarios name is added with
`context-record add`. A confirm of a scenario that names no option form is written with `--body-file -` and the
body {"keep": true}, so that its test holds whatever form a boolean option takes. The batch of a run in `direct`
mode is printed with `context-print batch`, the print of the phase-end batch.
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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTEXT = os.path.join(ROOT, "skills", "context")
PROPOSE = os.path.join(CONTEXT, "context-propose.py")
RECORD = os.path.join(CONTEXT, "context-record.py")
# The four answers of a question, each no (writing-for-owner, task 1.6): a question written through
# `context-record add question` must answer the four tests.
FOUR_NO = ["--test", "new=no", "--test", "shape=no", "--test", "weight=no", "--test", "fork=no"]
PRINT = os.path.join(CONTEXT, "context-print.py")
FIXTURES = os.path.join(ROOT, "maintainer", "fixtures", "context")
MODEL_STUB = os.path.join(FIXTURES, "propose", "model")
ONE_LIKE = os.path.join(FIXTURES, "propose", "one-like.json")
GH_STUB = os.path.join(FIXTURES, "artifacts", "gh")
CONFIG_NO_KEY = os.path.join(ROOT, "maintainer", "fixtures", "check_config", "valid", "i2c.yaml")
ID = r"r-[a-z2-7]{12}"
SESSION = "5d1c9e2a-0b7f-4a3e-8c6d-2f4e1a9b7c30"
UNSET = ("CONTEXT_NOW", "CONTEXT_GH", "CONTEXT_MODEL", "PLANNOTATOR_DATA_DIR", "XDG_CONFIG_HOME")

ONE_WANT = os.path.join(FIXTURES, "propose", "one-want.json")
ONE_UNSURE = os.path.join(FIXTURES, "propose", "one-unsure.json")
WANT_AND_UNSURE = os.path.join(FIXTURES, "propose", "want-and-unsure.json")

# The owner's message, and the like that the stub model reports for it (one-like.json).
MESSAGE = "From now on I like short commit titles with a scope."
SUMMARY = "The owner likes short commit titles with a scope"
TAGS = ["commit", "scope"]

# The owner's messages of slice S2, and what the stub model reports for each (one-want.json, one-unsure.json).
WANT_MESSAGE = "The tally must keep one line for each sighting."
UNSURE_MESSAGE = "The wombat notes go in the margin, I think."


class ScratchCase(unittest.TestCase):
    """A scratch home, a scratch git repo with an i2c.yaml that sets no key, and a run folder."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = os.path.realpath(tmp.name)
        self.home = os.path.join(self.tmp, "home")
        self.repo = os.path.join(self.tmp, "repo")
        self.data = os.path.join(self.tmp, "plannotator")
        self.calls = os.path.join(self.tmp, "model-calls.jsonl")
        self.gh_calls = os.path.join(self.tmp, "gh-calls.jsonl")
        self.run_dir = os.path.join(self.tmp, "my-run")
        for folder in (self.home, self.repo, self.data, self.run_dir):
            os.makedirs(folder)
        self.git("init", "-q")
        shutil.copy(CONFIG_NO_KEY, os.path.join(self.repo, "i2c.yaml"))
        self.record("add", "event", "--kind", "started", "--step", "build", "--session", SESSION)

    def env(self, reply=ONE_LIKE):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("GIT_") and not k.startswith("CLAUDE_") and k not in UNSET}
        env["HOME"] = self.home
        env["PLANNOTATOR_DATA_DIR"] = self.data
        env["CONTEXT_MODEL"] = shlex.join([sys.executable, MODEL_STUB, self.calls, reply])
        env["CONTEXT_GH"] = shlex.join([sys.executable, GH_STUB, self.gh_calls, "fail", "acme/tools#42"])
        return env

    def git(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env["HOME"] = self.home
        subprocess.run(["git", *args], cwd=self.repo, env=env, check=True, capture_output=True)

    def record(self, *args):
        done = subprocess.run([sys.executable, RECORD, *args, "--run", self.run_dir], capture_output=True,
                              text=True, env=self.env(), cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def propose(self, text, reply=ONE_LIKE, source="chat:%s" % SESSION):
        return subprocess.run([sys.executable, PROPOSE, "message", "--run", self.run_dir, "--source", source],
                              input=text, capture_output=True, text=True, env=self.env(reply), cwd=self.repo,
                              timeout=60)

    def propose_ok(self, text, reply=ONE_LIKE):
        done = self.propose(text, reply)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done

    def records(self):
        log = os.path.join(self.run_dir, "log.jsonl")
        with open(log, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def of_type(self, kind):
        return [r for r in self.records() if r.get("type") == kind]

    def one_proposal(self):
        proposals = self.of_type("proposal")
        self.assertEqual(len(proposals), 1, proposals)
        return proposals[0]

    def state(self):
        # The replay of the core, its public reading of a log, tells whether a record waits.
        if CONTEXT not in sys.path:
            sys.path.insert(0, CONTEXT)
        import context_core
        return context_core.replay(context_core.read(self.run_dir)[0])


class RecordProposalTest(ScratchCase):
    """Requirement: The proposal type holds a record that a model proposes."""

    def test_a_proposal_with_its_required_fields_is_accepted(self):
        # Scenario "A proposal with its required fields is accepted": `--type want`, a summary and a quote;
        # the record is appended and its id is printed.
        done = subprocess.run([sys.executable, RECORD, "add", "proposal", "--run", self.run_dir, "--type", "want",
                               "--summary", "The tally keeps one line per sighting",
                               "--quote", "Keep one line for each sighting in the tally."],
                              capture_output=True, text=True, env=self.env(), cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertRegex(done.stdout.strip(), "^%s$" % ID)
        proposal = self.one_proposal()
        self.assertEqual(proposal["id"], done.stdout.strip())
        self.assertEqual(proposal["body"]["type"], "want")
        self.assertEqual(proposal["body"]["summary"], "The tally keeps one line per sighting")
        self.assertEqual(proposal["body"]["quote"], "Keep one line for each sighting in the tally.")


class GeneralMessageTest(ScratchCase):
    """Requirement: An owner message becomes a proposal and never a record."""

    def test_a_general_message_becomes_a_like_proposal_by_model_with_the_owners_words(self):
        # Scenario "A general message becomes a proposal": one `proposal` of type `like` by `model`, with the
        # owner's words as the quote.
        self.propose_ok(MESSAGE)
        proposal = self.one_proposal()
        self.assertEqual(proposal["body"]["type"], "like")
        self.assertEqual(proposal["by"], "model")
        self.assertEqual(proposal["body"]["quote"], MESSAGE)

    def test_the_output_is_one_line_id_proposal_like(self):
        # Scenario "A general message becomes a proposal": the output is one line `<id> proposal like`.
        done = self.propose_ok(MESSAGE)
        proposal = self.one_proposal()
        self.assertEqual(done.stdout.splitlines(), ["%s proposal like" % proposal["id"]])

    def test_the_proposal_holds_the_summary_the_tags_and_the_source_of_the_call(self):
        # Requirement text of the scenario: a one-sentence summary and a few tag nouns, and the source that
        # the call names.
        self.propose_ok(MESSAGE)
        proposal = self.one_proposal()
        self.assertEqual(proposal["body"]["summary"], SUMMARY)
        self.assertEqual(proposal["body"]["tags"], TAGS)
        self.assertEqual(proposal["source"], "chat:%s" % SESSION)


class NoKeyTest(ScratchCase):
    """Scenario "A proposal waits when no key is set": the i2c.yaml of the repo sets no `global.capture`."""

    def test_the_replay_shows_the_proposal_as_waiting(self):
        self.propose_ok(MESSAGE)
        proposal = self.one_proposal()
        self.assertIn(proposal["id"], self.state().waiting)

    def test_no_record_of_the_proposed_type_exists(self):
        self.propose_ok(MESSAGE)
        self.one_proposal()
        self.assertEqual(self.of_type("like"), [])



# Slice S2: The key sets what a proposal does.


def config_text(proposals):
    """The i2c.yaml of fixture `valid`, with `global.capture.proposals` set to the given value."""
    with open(CONFIG_NO_KEY, encoding="utf-8") as f:
        text = f.read()
    old = "  plannotator: on\n"
    assert old in text, "fixture valid no longer sets global.plannotator: on"
    return text.replace(old, old + "  capture:\n    proposals: %s\n" % proposals)


def workspace_text(proposals):
    """A workspace file that states `global.capture.proposals`."""
    return "version: 3\nglobal:\n  capture:\n    proposals: %s\nworkspace: {}\n" % proposals


class KeyCase(ScratchCase):
    """A scratch run whose repo file, and maybe its workspace file, state the key."""

    def set_key(self, repo=None, workspace=None):
        if repo is not None:
            with open(os.path.join(self.repo, "i2c.yaml"), "w", encoding="utf-8") as f:
                f.write(config_text(repo))
        if workspace is not None:
            # The folder that holds the scratch repo, the primary checkout, holds the workspace file.
            with open(os.path.join(os.path.dirname(self.repo), "i2c.yaml"), "w", encoding="utf-8") as f:
                f.write(workspace_text(workspace))

    def log_bytes(self):
        with open(os.path.join(self.run_dir, "log.jsonl"), "rb") as f:
            return f.read()

    def model_calls(self):
        if not os.path.exists(self.calls):
            return []
        with open(self.calls, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]


class DirectTest(KeyCase):
    """Scenario "Direct writes the record itself": the key is `direct` and the stub model reports one want."""

    def setUp(self):
        super().setUp()
        self.set_key(repo="direct")

    def test_a_want_record_by_model_is_written_and_no_proposal(self):
        self.propose_ok(WANT_MESSAGE, ONE_WANT)
        wants = self.of_type("want")
        self.assertEqual(len(wants), 1, self.records())
        self.assertEqual(wants[0]["by"], "model")
        self.assertEqual(self.of_type("proposal"), [])

    def test_the_output_is_one_line_id_want(self):
        done = self.propose_ok(WANT_MESSAGE, ONE_WANT)
        wants = self.of_type("want")
        self.assertEqual(len(wants), 1, self.records())
        self.assertEqual(done.stdout.splitlines(), ["%s want" % wants[0]["id"]])

    def test_the_record_counts_at_once_and_nothing_waits(self):
        # Requirement text: with `direct` the record counts at once; the replay shows nothing waiting.
        self.propose_ok(WANT_MESSAGE, ONE_WANT)
        self.assertEqual(len(self.of_type("want")), 1, self.records())
        self.assertEqual(set(self.state().waiting), set())


class OffTest(KeyCase):
    """Scenario "Off writes nothing": the key is `off` and `context-propose message` runs."""

    def setUp(self):
        super().setUp()
        self.set_key(repo="off")

    def test_the_output_is_off_and_the_exit_code_is_0(self):
        done = self.propose(WANT_MESSAGE, ONE_WANT)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.splitlines(), ["off"])

    def test_the_model_command_is_not_run(self):
        self.propose(WANT_MESSAGE, ONE_WANT)
        self.assertEqual(self.model_calls(), [])

    def test_the_log_is_unchanged(self):
        before = self.log_bytes()
        self.propose(WANT_MESSAGE, ONE_WANT)
        self.assertEqual(self.log_bytes(), before)


class WorkspaceWinsTest(KeyCase):
    """Scenario "The workspace file wins", and the requirement text: the workspace file wins over the repo file."""

    def test_a_workspace_off_wins_over_a_repo_confirm(self):
        # Scenario "The workspace file wins": the repo file holds `confirm`, the workspace file `off`.
        self.set_key(repo="confirm", workspace="off")
        done = self.propose(WANT_MESSAGE, ONE_WANT)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.splitlines(), ["off"])

    def test_a_workspace_direct_wins_over_a_repo_off(self):
        # Requirement text: the workspace file wins, also when it turns the proposer on.
        self.set_key(repo="off", workspace="direct")
        done = self.propose_ok(WANT_MESSAGE, ONE_WANT)
        wants = self.of_type("want")
        self.assertEqual(len(wants), 1, done.stdout)
        self.assertEqual(done.stdout.splitlines(), ["%s want" % wants[0]["id"]])


class DirectUnsureTest(KeyCase):
    """Scenario "Direct leaves an unsure candidate waiting": the key is `direct` and the stub model reports one
    candidate of type `unsure`."""

    def setUp(self):
        super().setUp()
        self.set_key(repo="direct")

    def test_one_proposal_of_type_unsure_is_written_and_waits_guard(self):
        # Guard: the code of S1 writes every candidate as a proposal, so this holds before S2; it keeps a
        # `direct` mode from writing a record of the type `unsure`.
        self.propose_ok(UNSURE_MESSAGE, ONE_UNSURE)
        proposal = self.one_proposal()
        self.assertEqual(proposal["body"]["type"], "unsure")
        self.assertIn(proposal["id"], self.state().waiting)

    def test_no_other_record_is_written_guard(self):
        # Guard, as above: it holds before S2 and keeps `direct` mode from writing a second record.
        before = self.records()
        self.propose_ok(UNSURE_MESSAGE, ONE_UNSURE)
        new = self.records()[len(before):]
        self.assertEqual([r["type"] for r in new], ["proposal"], new)

    def test_beside_a_want_only_the_unsure_candidate_waits(self):
        # Requirement text and the design table of the key: in `direct` mode the want counts at once, and the
        # candidate of type `unsure`, with no type to write, stays a proposal that waits.
        self.propose_ok(WANT_MESSAGE + " " + UNSURE_MESSAGE, WANT_AND_UNSURE)
        wants = self.of_type("want")
        self.assertEqual(len(wants), 1, self.records())
        self.assertEqual(wants[0]["by"], "model")
        proposal = self.one_proposal()
        self.assertEqual(proposal["body"]["type"], "unsure")
        self.assertEqual(set(self.state().waiting), {proposal["id"]})


class KeyDoneWhenTest(KeyCase):
    """Done when (the part of context-propose): `context-propose message` writes a proposal, a record by `model`
    or nothing as the key says. One want from the stub model, under each of the three values."""

    def outcome(self, value):
        self.set_key(repo=value)
        done = self.propose_ok(WANT_MESSAGE, ONE_WANT)
        wants = [r for r in self.of_type("want") if r["by"] == "model"]
        return done.stdout.splitlines(), len(self.of_type("proposal")), len(wants)

    def test_confirm_writes_a_proposal_guard(self):
        # Guard: the code of S1 writes a proposal whatever the key says, so `confirm` holds before S2.
        lines, proposals, wants = self.outcome("confirm")
        self.assertEqual((proposals, wants), (1, 0), self.records())
        self.assertEqual(len(lines), 1, lines)
        self.assertRegex(lines[0], "^%s proposal want$" % ID)

    def test_direct_writes_a_record_by_model(self):
        lines, proposals, wants = self.outcome("direct")
        self.assertEqual((proposals, wants), (0, 1), self.records())
        self.assertEqual(len(lines), 1, lines)
        self.assertRegex(lines[0], "^%s want$" % ID)

    def test_off_writes_nothing(self):
        lines, proposals, wants = self.outcome("off")
        self.assertEqual((proposals, wants), (0, 0), self.records())
        self.assertEqual(lines, ["off"])



# Slice S3: The proposer sorts, and stops cleanly.

MODEL_FAIL = os.path.join(FIXTURES, "propose", "model-fail")
NO_CANDIDATES = os.path.join(FIXTURES, "propose", "no-candidates.json")
NOT_JSON = os.path.join(FIXTURES, "propose", "not-json.txt")

# The open question of the run, and an owner message that answers it.
ASK = "Which file holds the tally?"
ANSWER_MESSAGE = "The tally goes in the field notes file."


class StopCase(KeyCase):
    """A scratch run as above, with the calls of slice S3: an open question, another stub model command, no model
    command, and a call with any standard input and run folder."""

    def ask(self, text):
        done = subprocess.run([sys.executable, RECORD, "add", "question", "--ask", text, "--background",
                               "A made-up background.", "--choice", "In the field notes", "--choice",
                               "In the margin", *FOUR_NO, "--run", self.run_dir], capture_output=True, text=True,
                              env=self.env(), cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def run_with(self, env, text=MESSAGE, run=None):
        return subprocess.run([sys.executable, PROPOSE, "message", "--run", run or self.run_dir, "--source",
                               "chat:%s" % SESSION], input=text, capture_output=True, text=True, env=env,
                              cwd=self.repo, timeout=60)

    def failing_env(self, reply=ONE_LIKE):
        env = self.env(reply)
        env["CONTEXT_MODEL"] = shlex.join([sys.executable, MODEL_FAIL, self.calls, reply])
        return env

    def no_model_env(self):
        # No CONTEXT_MODEL, and a PATH of one empty scratch folder, so no `claude` command is on it.
        env = self.env()
        del env["CONTEXT_MODEL"]
        empty_bin = os.path.join(self.tmp, "empty-bin")
        os.makedirs(empty_bin, exist_ok=True)
        env["PATH"] = empty_bin
        return env

    def proposer_off(self):
        return [r for r in self.of_type("status")
                if r["body"].get("part") == "proposer" and r["body"].get("state") == "off"]


class OpenQuestionTest(StopCase):
    """Requirement: A candidate that answers an open question is not proposed."""

    def test_the_stdin_of_the_model_holds_the_ask_of_the_open_question(self):
        # Scenario "The model gets the open questions": a run with one open question.
        self.ask(ASK)
        self.propose_ok(MESSAGE)
        calls = self.model_calls()
        self.assertEqual(len(calls), 1, calls)
        self.assertIn(ASK, calls[0]["stdin"])

    def test_an_answer_to_an_open_question_writes_no_record_and_exits_0_guard(self):
        # Scenario "An answer to an open question is not proposed": the message answers the open question and
        # the stub model returns no candidate. Guard: the code of S1 writes one proposal per candidate, so no
        # candidate gives no record before S3; it keeps the drop from writing anything in its place.
        self.ask(ASK)
        before = self.log_bytes()
        done = self.propose(ANSWER_MESSAGE, NO_CANDIDATES)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.log_bytes(), before)


class UnsureCandidateTest(StopCase):
    """Requirement: A type the model cannot tell is unsure."""

    def test_an_unsure_candidate_is_written_with_type_unsure_guard(self):
        # Scenario "An unsure candidate": the stub model returns a candidate of type `unsure`, under the default
        # key. Guard: the code of S1 already writes it so; it keeps the type `unsure` from being changed.
        done = self.propose_ok(UNSURE_MESSAGE, ONE_UNSURE)
        proposal = self.one_proposal()
        self.assertEqual(proposal["body"]["type"], "unsure")
        self.assertEqual(done.stdout.splitlines(), ["%s proposal unsure" % proposal["id"]])


class NoModelCommandTest(StopCase):
    """Requirement: With no model command the proposer is off. CONTEXT_MODEL is unset and no `claude` command is
    on the PATH."""

    def test_one_status_of_part_proposer_and_state_off_is_written_and_the_exit_code_is_0(self):
        # Scenario "No model command".
        done = self.run_with(self.no_model_env())
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.proposer_off()), 1, self.records())

    def test_the_output_is_off_and_no_proposal_is_written(self):
        # Requirement text: it prints `off`; the status is the one record it writes.
        before = self.records()
        done = self.run_with(self.no_model_env())
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout.splitlines(), ["off"])
        new = self.records()[len(before):]
        self.assertEqual([r["type"] for r in new], ["status"], new)

    def test_a_second_call_writes_no_second_status(self):
        # Scenario "A second call writes no second status": the same call runs again on the same run.
        first = self.run_with(self.no_model_env())
        self.assertEqual(first.returncode, 0, first.stderr)
        second = self.run_with(self.no_model_env())
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(second.stdout.splitlines(), ["off"])
        self.assertEqual(len(self.proposer_off()), 1, self.records())


class BadReplyTest(StopCase):
    """Requirement: A bad model reply writes nothing: exit 1 with the cause on standard error."""

    def test_a_reply_that_is_not_json_exits_1_and_leaves_the_log_unchanged_guard(self):
        # Scenario "A reply that is not JSON". Guard: the reply parse of S1 already refuses it so; it keeps a
        # text reply from becoming a record.
        before = self.log_bytes()
        done = self.propose(MESSAGE, NOT_JSON)
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertEqual(self.log_bytes(), before)
        self.assertTrue(done.stderr.strip(), "no cause on standard error")

    def test_a_model_command_that_fails_exits_1_with_its_cause_and_leaves_the_log_unchanged(self):
        # Scenario "A model command that fails": the stub exits 3, and prints a good reply that must not be used.
        # Requirement text: the cause on standard error; the slice stops cleanly, so not with a traceback, whose
        # exit 1 is a crash and not the exit of the spec.
        before = self.log_bytes()
        done = self.run_with(self.failing_env())
        self.assertEqual(len(self.model_calls()), 1, "the failing stub was not run")
        self.assertNotIn("Traceback", done.stderr)
        self.assertTrue(done.stderr.strip(), "no cause on standard error")
        self.assertEqual(done.returncode, 1, done.stdout)
        self.assertEqual(self.log_bytes(), before)


class WrongCallTest(StopCase):
    """Requirement: A wrong call exits 2."""

    def test_empty_standard_input_exits_2(self):
        # Scenario "No text": `context-propose message` gets empty standard input.
        before = self.log_bytes()
        done = self.run_with(self.env(), text="")
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_a_run_folder_that_does_not_exist_exits_2(self):
        # Scenario "No run folder": `--run` names a folder that does not exist.
        missing = os.path.join(self.tmp, "no-such-run")
        done = self.run_with(self.env(), run=missing)
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertFalse(os.path.exists(missing))



# Slice S4: The transcript net.
#
# `transcript` on the fixture transcripts of maintainer/fixtures/context/propose/transcript/, copied into Claude
# Code's project folder under the scratch HOME as `context-artifacts transcript` finds them (REFERENCE.md, 5.4
# transcript): the session's file at `.claude/projects/<project>/<session id>.jsonl`, the project folder being the
# path of the scratch repo with each character that is no ASCII letter or digit written as `-`, and its sub-agent's
# file at `<project>/<session id>/subagents/agent-<agent id>.jsonl` with the `.meta.json` file beside it. The
# CLAUDE_* variables are removed, so no transcript of the owner is reached. Each call names `--session`.
#
# The net runs on a run folder of its own whose two `started` events have fixed times (CONTEXT_NOW): `idea` at
# 10:00 and `build`, the newest, at 10:30. The session's transcript holds a choice at 10:10, between the two, and
# the later choices from 10:40; the sub-agent's choice is at 10:42. The stub model command
# maintainer/fixtures/context/propose/model-passes gives each pass its own reply file; its docstring holds the reply
# form the tests take: {"candidates": [{"ask", "summary", "quote", "tags"}]}. The texts hold no quote mark, no
# backslash and no character past ASCII, so they stand the same in a JSON line and as plain text.

MODEL_PASSES = os.path.join(FIXTURES, "propose", "model-passes")
NET_TRANSCRIPT = os.path.join(FIXTURES, "propose", "transcript")
NET_A = os.path.join(FIXTURES, "propose", "net-a.json")
NET_B = os.path.join(FIXTURES, "propose", "net-b.json")
NET_A_AND_B = os.path.join(FIXTURES, "propose", "net-a-and-b.json")
NET_RECORDED = os.path.join(FIXTURES, "propose", "net-recorded.json")
NET_RECORDED_AND_A = os.path.join(FIXTURES, "propose", "net-recorded-and-a.json")

NET_SESSION = "7a3c1e9b-2d4f-4e6a-9b8c-1f2e3d4c5b6a"
NET_AGENT = "b4e7a1c9d2f5e8a3"
NO_TRANSCRIPT_SESSION = "0e9d8c7b-6a5f-4e3d-8c2b-1a0f9e8d7c6b"
OLDER_START = "2026-12-14T10:00:00Z"
NEWEST_START = "2026-12-14T10:30:00Z"

# The agent's words in the fixture transcripts.
EARLY_CHOICE = "I will keep the tally in a CSV file, because the notes tool reads CSV."
CHOICE_A = "I chose to sort the sightings by date, so the newest come first."
CHOICE_RECORDED = "I picked the plain file store for the tally over the database."
SUBAGENT_CHOICE = "I named the new column seen_at, to match the field notes."
RULE_LINE = "The writer runs on the middle model tier."

# The ask of the decision (or question) of the run that the candidate of net-recorded.json restates as
# "**which store  holds the Tally**.", with case, emphasis marks, spacing and closing punctuation changed.
RECORDED_ASK = "Which store holds the tally?"


class NetCase(KeyCase):
    """A run folder of the net with two `started` events of fixed times, and the fixture transcripts of one
    session and its sub-agent in the scratch Claude Code folder."""

    def setUp(self):
        super().setUp()
        self.run_dir = os.path.join(self.tmp, "net-run")
        os.makedirs(self.run_dir)
        self.record_at(OLDER_START, "add", "event", "--kind", "started", "--step", "idea", "--session", NET_SESSION)
        self.record_at(NEWEST_START, "add", "event", "--kind", "started", "--step", "build", "--session",
                       NET_SESSION)
        project = "".join(c if c.isascii() and c.isalnum() else "-" for c in self.repo)
        folder = os.path.join(self.home, ".claude", "projects", project)
        subagents = os.path.join(folder, NET_SESSION, "subagents")
        os.makedirs(subagents)
        shutil.copy(os.path.join(NET_TRANSCRIPT, "session.jsonl"), os.path.join(folder, NET_SESSION + ".jsonl"))
        shutil.copy(os.path.join(NET_TRANSCRIPT, "subagent.jsonl"),
                    os.path.join(subagents, "agent-%s.jsonl" % NET_AGENT))
        shutil.copy(os.path.join(NET_TRANSCRIPT, "subagent.meta.json"),
                    os.path.join(subagents, "agent-%s.meta.json" % NET_AGENT))

    def record_at(self, at, *args):
        env = self.env()
        env["CONTEXT_NOW"] = at
        done = subprocess.run([sys.executable, RECORD, *args, "--run", self.run_dir], capture_output=True,
                              text=True, env=env, cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def net(self, *replies, session=NET_SESSION, extra=()):
        env = self.env()
        env["CONTEXT_MODEL"] = shlex.join([sys.executable, MODEL_PASSES, self.calls, *replies])
        return subprocess.run([sys.executable, PROPOSE, "transcript", "--run", self.run_dir, "--session", session,
                               *extra], capture_output=True, text=True, env=env, cwd=self.repo, timeout=60)

    def net_ok(self, *replies, extra=()):
        done = self.net(*replies, extra=extra)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done

    def rules_file(self, text):
        path = os.path.join(self.tmp, "rules.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def add_decision(self, ask):
        self.record("add", "decision", "--ask", ask, "--choice", "A plain file", "--choice", "A database",
                    "--pick", "A plain file", "--reason", "A made-up reason.")

    def add_question(self, ask):
        self.record("add", "question", "--ask", ask, "--background", "A made-up background.", "--choice",
                    "A plain file", "--choice", "A database", *FOUR_NO)

    def stdins(self):
        calls = self.model_calls()
        self.assertTrue(calls, "the stub model was not run")
        return [call["stdin"] for call in calls]

    def quotes(self):
        return sorted(r["body"]["quote"] for r in self.of_type("proposal"))


class NoTranscriptTest(NetCase):
    """Requirement: A wrong call exits 2. Scenario "No transcript": `context-propose transcript` names a session
    with no transcript file."""

    def test_a_session_with_no_transcript_file_exits_2(self):
        done = self.net(NET_A, session=NO_TRANSCRIPT_SESSION)
        self.assertEqual(done.returncode, 2, done.stderr)

    def test_a_session_with_no_transcript_file_exits_2_runs_no_model_and_leaves_the_log_unchanged(self):
        # A wrong call writes nothing and asks no model.
        before = self.log_bytes()
        done = self.net(NET_A, session=NO_TRANSCRIPT_SESSION)
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertEqual(self.model_calls(), [])
        self.assertEqual(self.log_bytes(), before)


class UnionTest(NetCase):
    """Requirement: The net reads the stretch of the phase in two passes. Scenario "The union of two passes"."""

    def test_choice_a_of_the_first_pass_and_choice_b_of_the_second_both_become_proposals(self):
        # The stub model lists choice A in the first pass and choice B in the second.
        self.net_ok(NET_A, NET_B)
        self.assertEqual(self.quotes(), sorted([CHOICE_A, SUBAGENT_CHOICE]))

    def test_two_passes_run_by_default(self):
        # Requirement text: `--passes` defaults to 2.
        self.net_ok(NET_A, NET_B)
        self.assertEqual(len(self.model_calls()), 2)

    def test_a_choice_listed_in_both_passes_is_proposed_once(self):
        # Requirement text: the union of the lists keeps each choice once.
        self.net_ok(NET_A, NET_A_AND_B)
        self.assertEqual(self.quotes(), sorted([CHOICE_A, SUBAGENT_CHOICE]))

    def test_passes_1_runs_one_pass(self):
        # Requirement text: it runs `--passes` passes.
        self.net_ok(NET_A, NET_B, extra=("--passes", "1"))
        self.assertEqual(len(self.model_calls()), 1)
        self.assertEqual(self.quotes(), [CHOICE_A])


class SubagentTest(NetCase):
    """Scenario "The sub-agent transcripts are read": the session has one sub-agent whose transcript holds a
    choice."""

    def test_the_stdin_of_the_model_holds_the_sub_agent_transcript_text(self):
        self.net_ok(NO_CANDIDATES)
        for stdin in self.stdins():
            self.assertIn(SUBAGENT_CHOICE, stdin)

    def test_the_stdin_of_the_model_holds_the_session_transcript_text(self):
        # Requirement text: the transcript of the session itself is read beside its sub-agents'.
        self.net_ok(NO_CANDIDATES)
        for stdin in self.stdins():
            self.assertIn(CHOICE_A, stdin)


class StretchTest(NetCase):
    """Scenario "The stretch starts at the phase start": the transcript holds a choice before the newest `started`
    event (10:30) and choices after it; no `--since` is given."""

    def test_only_the_text_after_the_newest_started_event_reaches_the_model(self):
        self.net_ok(NO_CANDIDATES)
        for stdin in self.stdins():
            self.assertIn(CHOICE_A, stdin)
            self.assertNotIn(EARLY_CHOICE, stdin)

    def test_an_earlier_since_lets_the_earlier_text_reach_the_model(self):
        # Requirement text: the stretch is read from `--since`, which overrides the time of the phase start.
        self.net_ok(NO_CANDIDATES, extra=("--since", OLDER_START))
        for stdin in self.stdins():
            self.assertIn(EARLY_CHOICE, stdin)
            self.assertIn(CHOICE_A, stdin)


class RuleLineTest(NetCase):
    """Requirement: The net drops what the rules dictate and what the log holds. Scenario "A rule line reaches the
    model": `--rules` names a file with one line."""

    def test_the_stdin_of_the_model_holds_the_rule_line(self):
        self.net_ok(NO_CANDIDATES, extra=("--rules", self.rules_file(RULE_LINE + "\n")))
        for stdin in self.stdins():
            self.assertIn(RULE_LINE, stdin)


class RecordedChoiceTest(NetCase):
    """Scenario "A recorded choice is dropped": the stub model lists a choice whose ask equals the ask of a
    `decision` of the run, with case, emphasis marks, spacing and closing punctuation set aside."""

    def test_a_choice_whose_ask_matches_a_decision_writes_no_proposal(self):
        self.add_decision(RECORDED_ASK)
        before = self.log_bytes()
        done = self.net_ok(NET_RECORDED)
        self.assertEqual(self.of_type("proposal"), [])
        self.assertEqual(self.log_bytes(), before)
        self.assertEqual(done.stdout.strip(), "")

    def test_a_choice_whose_ask_matches_a_question_writes_no_proposal(self):
        # Requirement text: code drops a candidate that matches a `decision` or a `question` of the run.
        self.add_question(RECORDED_ASK)
        before = self.log_bytes()
        self.net_ok(NET_RECORDED)
        self.assertEqual(self.of_type("proposal"), [])
        self.assertEqual(self.log_bytes(), before)

    def test_beside_a_recorded_choice_the_unrecorded_one_is_still_proposed(self):
        # The drop takes only the matching candidate.
        self.add_decision(RECORDED_ASK)
        self.net_ok(NET_RECORDED_AND_A)
        self.assertEqual(self.quotes(), [CHOICE_A])


class UnrecordedChoiceTest(NetCase):
    """Scenario "An unrecorded choice becomes a decision proposal": the stub model lists a choice that no record
    holds, in both passes."""

    def test_one_decision_proposal_by_model_is_written_with_the_agents_words_as_the_quote(self):
        self.net_ok(NET_A)
        proposal = self.one_proposal()
        self.assertEqual(proposal["body"]["type"], "decision")
        self.assertEqual(proposal["by"], "model")
        self.assertEqual(proposal["body"]["quote"], CHOICE_A)

    def test_the_output_is_one_line_id_proposal_decision(self):
        # Interface sheet, Output: one line per record written, `<id> proposal <type>`.
        done = self.net_ok(NET_A)
        proposal = self.one_proposal()
        self.assertEqual(done.stdout.splitlines(), ["%s proposal decision" % proposal["id"]])

    def test_the_proposal_waits_for_the_batch(self):
        # Under the default key (`confirm`) a proposal waits, as for a message, and no decision record is written.
        self.net_ok(NET_A)
        proposal = self.one_proposal()
        self.assertIn(proposal["id"], self.state().waiting)
        self.assertEqual(self.of_type("decision"), [])


class NetDoneWhenTest(NetCase):
    """Done when: `context-propose transcript` on a fixture transcript with a sub-agent writes one `decision`
    proposal for each choice that no record or rule holds. The run holds a decision whose ask the recorded choice
    restates, the rules file holds the rule that dictates the tier choice (the stub model leaves it out, as the
    model drops what a rule dictates), the first pass lists the recorded choice and choice A, the second choice A
    and the sub-agent's choice B."""

    def test_one_decision_proposal_for_each_choice_that_no_record_or_rule_holds(self):
        self.add_decision(RECORDED_ASK)
        done = self.net_ok(NET_RECORDED_AND_A, NET_A_AND_B,
                           extra=("--rules", self.rules_file(RULE_LINE + "\n")))
        proposals = self.of_type("proposal")
        self.assertEqual(sorted(p["body"]["quote"] for p in proposals), sorted([CHOICE_A, SUBAGENT_CHOICE]))
        self.assertEqual({p["body"]["type"] for p in proposals}, {"decision"})
        self.assertEqual({p["by"] for p in proposals}, {"model"})
        self.assertEqual(sorted(done.stdout.splitlines()),
                         sorted("%s proposal decision" % p["id"] for p in proposals))


# Slice S6: The confirm and the whole batch.


class RecordCase(KeyCase):
    """`context-record` calls of slice S6 that may fail, and the bytes of the log around them."""

    def record_call(self, *args, stdin=None):
        return subprocess.run([sys.executable, RECORD, *args, "--run", self.run_dir], input=stdin,
                              capture_output=True, text=True, env=self.env(), cwd=self.repo, timeout=60)

    def add_proposal(self):
        return self.record("add", "proposal", "--by", "model", "--type", "want",
                           "--summary", "The tally keeps one line for each sighting",
                           "--quote", "The tally must keep one line for each sighting.")

    def add_confirm(self, about):
        done = self.record_call("add", "confirm", "--about", about, "--body-file", "-", stdin='{"keep": true}')
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def assert_refused_unchanged(self, *args, stdin=None):
        before = self.log_bytes()
        done = self.record_call(*args, stdin=stdin)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), before)


class ProposalTypeRefusedTest(RecordCase):
    """Scenario "A proposal with another type is refused"."""

    def test_a_proposal_of_type_story_exits_1_and_leaves_the_log_unchanged(self):
        # Delivered early by S1 (the type file of `proposal`). Break check: `story` added to the `allowed` list
        # of `type` in skills/context/context_core/types/proposal.yaml turns it red on the exit code (0 != 1).
        self.assert_refused_unchanged("add", "proposal", "--type", "story", "--summary", "A story of the tally",
                                      "--quote", "Tell the story of the tally.")


class SettledCheckTest(RecordCase):
    """Scenario "A waiting proposal fails the settled check"."""

    def check(self):
        return subprocess.run([sys.executable, RECORD, "check", "--run", self.run_dir, "--settled"],
                              capture_output=True, text=True, env=self.env(), cwd=self.repo, timeout=60)

    def test_a_proposal_that_no_confirm_names_fails_the_check_and_is_named(self):
        # Delivered early by S1 (the type file of `proposal`). Break check: the line `waits_for: confirm` deleted
        # from skills/context/context_core/types/proposal.yaml turns it red on the exit code (0 != 1).
        proposal = self.add_proposal()
        done = self.check()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(proposal, done.stdout)

    def test_once_a_confirm_names_it_the_check_exits_0(self):
        # Delivered early by S1 (the type file of `proposal`). Break check: `waits_for: confirm` made
        # `waits_for: answer` in skills/context/context_core/types/proposal.yaml turns it red on the exit code (1 != 0).
        proposal = self.add_proposal()
        self.add_confirm(proposal)
        done = self.check()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


class ConfirmAcceptedTest(RecordCase):
    """Scenario "A confirm that keeps a proposal is accepted": `--keep true` and `--output rule`."""

    def test_the_confirm_is_appended_with_keep_true_and_output_rule(self):
        proposal = self.add_proposal()
        done = self.record_call("add", "confirm", "--about", proposal, "--keep", "true", "--output", "rule")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertRegex(done.stdout.strip(), "^%s$" % ID)
        confirms = self.of_type("confirm")
        self.assertEqual(len(confirms), 1, self.records())
        self.assertEqual(confirms[0]["id"], done.stdout.strip())
        self.assertEqual(confirms[0]["about"], [proposal])
        self.assertIs(confirms[0]["body"]["keep"], True)
        self.assertEqual(confirms[0]["body"]["output"], "rule")


class ConfirmRefusedTest(RecordCase):
    """Requirement: The confirm type holds the owner's word on a proposal: a confirm names a proposal."""

    def test_a_confirm_that_names_a_question_exits_1_and_leaves_the_log_unchanged(self):
        # Delivered early by S1 (the type file of `confirm`). Break check: `about: [proposal]` made
        # `about: [proposal, question]` in skills/context/context_core/types/confirm.yaml turns it red on the exit code (0 != 1).
        # Scenario "A confirm of a record that is no proposal is refused".
        question = self.record("add", "question", "--ask", "Which tally form do we keep?",
                               "--background", "Two forms of the tally are in use.",
                               "--choice", "one line per sighting", "--choice", "one line per night", *FOUR_NO)
        self.assert_refused_unchanged("add", "confirm", "--about", question, "--body-file", "-",
                                      stdin='{"keep": true}')

    def test_a_confirm_that_names_no_record_exits_1_and_leaves_the_log_unchanged(self):
        # Requirement text: `context-record add confirm` refuses a confirm that names no record.
        self.assert_refused_unchanged("add", "confirm", "--body-file", "-", stdin='{"keep": true}')


class DraftedStatusTest(RecordCase):
    """Scenario "A drafted status is allowed on a confirm"."""

    def test_a_status_drafted_that_names_a_confirm_is_appended(self):
        # Delivered early by S1 (the type file of `confirm`). Break check: `states: [drafted]` made `states: []`
        # in skills/context/context_core/types/confirm.yaml turns it red on the exit code (1 != 0).
        confirm = self.add_confirm(self.add_proposal())
        done = self.record_call("add", "status", "--state", "drafted", "--about", confirm)
        self.assertEqual(done.returncode, 0, done.stderr)
        statuses = self.of_type("status")
        self.assertEqual(len(statuses), 1, self.records())
        self.assertEqual(statuses[0]["about"], [confirm])
        self.assertEqual(statuses[0]["body"]["state"], "drafted")


class DirectNoBatchTest(KeyCase):
    """Scenario "Direct mode leaves no batch": the key is `direct`, the proposer writes a `want` by `model`, and
    the batch print of the phase prints nothing."""

    def test_the_batch_print_is_empty_after_a_direct_proposal(self):
        # Delivered early by S1 and S2 (the batch print and direct mode). Break check: the statement that picks
        # `waiting` in batch() of skills/context/context-print.py made one line, `waiting = [r for r in records if
        # r.get("phase") == phase]`, turns it red on the empty output.
        self.set_key(repo="direct")
        self.propose_ok(WANT_MESSAGE, ONE_WANT)
        self.assertEqual(len(self.of_type("want")), 1, self.records())
        done = subprocess.run([sys.executable, PRINT, "batch", "--run", self.run_dir], capture_output=True,
                              text=True, env=self.env(), cwd=self.repo, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertNotIn("idempotency_key", done.stderr)



# Fix round 1 (after verify pass 1). Expected values come from the uncommitted spec edits of the round: the scenarios
# "Direct writes a decision", "A source with no kind", "A wrong option of the net" and "A quote that is not in the
# stretch" of the spec context-propose. The stub model reports one decision
# (maintainer/fixtures/context/propose/one-decision.json) or one claim (one-claim.json) for a message; the net's stub
# lists choice A with its spacing changed (net-respaced.json). The core accepts a record when `context-record check`
# on the run finds nothing (exit 0). The guard tests of this round end in `_guard` and pass before the code of the
# round by design.

ONE_DECISION = os.path.join(FIXTURES, "propose", "one-decision.json")
ONE_CLAIM = os.path.join(FIXTURES, "propose", "one-claim.json")
NET_RESPACED = os.path.join(FIXTURES, "propose", "net-respaced.json")

DECISION_MESSAGE = "We keep the tally in one plain file."
CLAIM_MESSAGE = "The notes tool reads only CSV files."
# The quote of net-respaced.json: CHOICE_A with two spaces doubled, so it is no piece of the stretch.
RESPACED_CHOICE_A = "I chose to sort the sightings  by date,  so the newest come first."


def check_run(case):
    """`context-record check` on the run of a case: the core's reading of whether each record fits its type."""
    return subprocess.run([sys.executable, RECORD, "check", "--run", case.run_dir], capture_output=True, text=True,
                          env=case.env(), cwd=case.repo, timeout=60)


class DirectDecisionMessageTest(KeyCase):
    """Scenario "Direct writes a decision", for `message`: the key is `direct` and the stub model reports one
    decision."""

    def setUp(self):
        super().setUp()
        self.set_key(repo="direct")

    def test_a_decision_record_by_model_is_written_and_no_proposal(self):
        done = self.propose(DECISION_MESSAGE, ONE_DECISION)
        self.assertEqual(done.returncode, 0, done.stderr)
        decisions = self.of_type("decision")
        self.assertEqual(len(decisions), 1, self.records())
        self.assertEqual(decisions[0]["by"], "model")
        self.assertEqual(self.of_type("proposal"), [])

    def test_the_core_accepts_the_decision_record(self):
        done = self.propose(DECISION_MESSAGE, ONE_DECISION)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.of_type("decision")), 1, self.records())
        checked = check_run(self)
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)

    def test_the_output_is_one_line_id_decision(self):
        done = self.propose(DECISION_MESSAGE, ONE_DECISION)
        self.assertEqual(done.returncode, 0, done.stderr)
        decisions = self.of_type("decision")
        self.assertEqual(len(decisions), 1, self.records())
        self.assertEqual(done.stdout.splitlines(), ["%s decision" % decisions[0]["id"]])


class DirectClaimMessageTest(KeyCase):
    """Requirement "The key sets what a proposal does": with `direct`, the record of the proposed type itself. The
    stub model reports one claim."""

    def setUp(self):
        super().setUp()
        self.set_key(repo="direct")

    def test_a_claim_record_by_model_is_written_that_the_core_accepts_guard(self):
        # Guard: verify 1 found that a claim is written in `direct` mode already; it keeps the claim body in the form
        # of its type file. Break check: `"mark": "open"` made `"mark": "maybe"` in record_body() of
        # skills/context/context-propose.py turns it red (the core refuses the mark, exit 1).
        done = self.propose(CLAIM_MESSAGE, ONE_CLAIM)
        self.assertEqual(done.returncode, 0, done.stderr)
        claims = self.of_type("claim")
        self.assertEqual(len(claims), 1, self.records())
        self.assertEqual(claims[0]["by"], "model")
        self.assertEqual(self.of_type("proposal"), [])
        self.assertEqual(done.stdout.splitlines(), ["%s claim" % claims[0]["id"]])
        checked = check_run(self)
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)


class DirectDecisionNetTest(NetCase):
    """Scenario "Direct writes a decision", for `transcript`: the key is `direct` and the stub model lists one
    choice that no record holds (net-a.json, in both passes)."""

    def setUp(self):
        super().setUp()
        self.set_key(repo="direct")

    def test_a_decision_record_by_model_is_written_and_no_proposal(self):
        done = self.net(NET_A)
        self.assertEqual(done.returncode, 0, done.stderr)
        decisions = self.of_type("decision")
        self.assertEqual(len(decisions), 1, self.records())
        self.assertEqual(decisions[0]["by"], "model")
        self.assertEqual(self.of_type("proposal"), [])

    def test_the_core_accepts_the_decision_record(self):
        done = self.net(NET_A)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.of_type("decision")), 1, self.records())
        checked = check_run(self)
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)

    def test_the_output_is_one_line_id_decision(self):
        done = self.net(NET_A)
        self.assertEqual(done.returncode, 0, done.stderr)
        decisions = self.of_type("decision")
        self.assertEqual(len(decisions), 1, self.records())
        self.assertEqual(done.stdout.splitlines(), ["%s decision" % decisions[0]["id"]])


class BadSourceTest(StopCase):
    """Requirement "A wrong call exits 2": a `--source` that is not `<kind>:<ref>` with a known kind writes nothing
    and prints no traceback."""

    def test_a_source_with_no_colon_exits_2_leaves_the_log_unchanged_and_prints_no_traceback(self):
        # Scenario "A source with no kind": `--source` is a word with no colon.
        before = self.log_bytes()
        done = self.propose(MESSAGE, source="wombat")
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_a_source_of_an_unknown_kind_exits_2_and_leaves_the_log_unchanged(self):
        # Requirement text: "a `--source` that is not `<kind>:<ref>` with a known kind".
        before = self.log_bytes()
        done = self.propose(MESSAGE, source="wombat:tally")
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), before)


class WrongNetOptionTest(NetCase):
    """Scenario "A wrong option of the net": `--passes 0`, a `--rules` file that does not exist, or a `--since` that
    is no time. The code exits 2 for each already: these are guards."""

    def assert_wrong(self, *extra):
        before = self.log_bytes()
        done = self.net(NET_A, extra=extra)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_passes_0_exits_2_and_leaves_the_log_unchanged_guard(self):
        # Break check: `if args.passes < 1:` made `if args.passes < 0:` in transcript() of
        # skills/context/context-propose.py turns it red (exit 0 != 2).
        self.assert_wrong("--passes", "0")

    def test_a_rules_file_that_does_not_exist_exits_2_and_leaves_the_log_unchanged_guard(self):
        # Break check: `return context_core.wrong("the rules file cannot be read: %s" % error)` made `lines = []` in
        # transcript() of skills/context/context-propose.py turns it red (exit 0 != 2).
        self.assert_wrong("--rules", os.path.join(self.tmp, "no-such-rules.txt"))

    def test_a_since_that_is_no_time_exits_2_and_leaves_the_log_unchanged_guard(self):
        # Break check: `if since is None:` made `if False:` in transcript() of skills/context/context-propose.py turns
        # it red (exit 0 != 2).
        self.assert_wrong("--since", "yesterday")


class QuoteNotInStretchTest(NetCase):
    """Requirement "The net keeps a candidate whose quote it cannot find". Scenario "A quote that is not in the
    stretch": the stub model lists choice A, which no record holds, with its spacing changed (net-respaced.json)."""

    def test_one_decision_proposal_is_written_with_the_models_words_as_the_quote(self):
        done = self.net(NET_RESPACED)
        self.assertEqual(done.returncode, 0, done.stderr)
        proposal = self.one_proposal()
        self.assertEqual(proposal["body"]["type"], "decision")
        self.assertEqual(proposal["body"]["quote"], RESPACED_CHOICE_A)


# "A choice with no quote" of the spec context-propose. The net's stub lists choice A, which no record holds, with
# no `quote` key (net-no-quote.json), an empty quote (net-empty-quote.json) or a quote that is a number
# (net-number-quote.json); net-no-and-empty-quote.json lists choice A with no quote and the sub-agent's choice with
# an empty one, the two choices of the scenario in one reply. The texts of the stretch are read from the fixture
# transcripts, each message of the session and of its sub-agent.

NET_NO_QUOTE = os.path.join(FIXTURES, "propose", "net-no-quote.json")
NET_EMPTY_QUOTE = os.path.join(FIXTURES, "propose", "net-empty-quote.json")
NET_NUMBER_QUOTE = os.path.join(FIXTURES, "propose", "net-number-quote.json")
NET_NO_AND_EMPTY_QUOTE = os.path.join(FIXTURES, "propose", "net-no-and-empty-quote.json")

# The summaries of the fixtures above: choice A and the sub-agent's choice.
SUMMARY_A = "The sightings are sorted by date, newest first"
SUMMARY_SUBAGENT = "The new column of the tally is named seen_at"


def transcript_texts():
    """The text of each message of the fixture transcripts, the session's and its sub-agent's."""
    texts = []
    for name in ("session.jsonl", "subagent.jsonl"):
        with open(os.path.join(NET_TRANSCRIPT, name), encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                content = json.loads(line)["message"]["content"]
                if isinstance(content, str):
                    texts.append(content)
                else:
                    texts.extend(part["text"] for part in content if part.get("type") == "text")
    return texts


class ChoiceWithNoQuoteTest(NetCase):
    """Requirement "The net keeps a candidate whose quote it cannot find". Scenario "A choice with no quote": the
    stub model lists a choice that no record holds with no quote, an empty quote or a quote that is not a
    string."""

    def assert_summary_quote(self, proposal, summary):
        self.assertEqual(proposal["body"]["type"], "decision")
        self.assertEqual(proposal["body"]["quote"], summary)
        # "no text of the stretch": no message of the fixture transcripts stands in the quote.
        for text in transcript_texts():
            self.assertNotIn(text, proposal["body"]["quote"])

    def test_a_choice_with_no_quote_key_is_written_with_its_summary_as_the_quote(self):
        self.assert_summary_quote(self.one_net_proposal(NET_NO_QUOTE), SUMMARY_A)

    def test_a_choice_with_an_empty_quote_is_written_with_its_summary_as_the_quote(self):
        self.assert_summary_quote(self.one_net_proposal(NET_EMPTY_QUOTE), SUMMARY_A)

    def test_a_choice_whose_quote_is_a_number_is_written_with_its_summary_as_the_quote(self):
        # Requirement text: "one that is not a string".
        self.assert_summary_quote(self.one_net_proposal(NET_NUMBER_QUOTE), SUMMARY_A)

    def test_a_choice_with_no_quote_and_one_with_an_empty_quote_each_get_a_proposal_with_its_summary(self):
        # The scenario as written: two choices in one reply, one proposal for each.
        self.net_ok(NET_NO_AND_EMPTY_QUOTE)
        proposals = sorted(self.of_type("proposal"), key=lambda r: r["body"]["summary"])
        expected = sorted([SUMMARY_A, SUMMARY_SUBAGENT])
        self.assertEqual([p["body"]["summary"] for p in proposals], expected)
        for proposal, summary in zip(proposals, expected):
            self.assert_summary_quote(proposal, summary)

    def one_net_proposal(self, reply):
        self.net_ok(reply)
        return self.one_proposal()



# Change context-leads, slice S7 (The search in the batch card and the net).
#
# Expected values come from the requirement "The transcript net looks up recorded choices with the search" of the
# spec context-search of the change context-leads (openspec/changes/context-leads/specs/context-search/spec.md)
# and from the block "The proposer and the transcript net" of its interface sheet (## Interface sheet in
# openspec/changes/context-leads/design.md): `context-propose transcript` asks the search, with the types
# `decision` and `question` of the run and the rerank, whether a candidate is already recorded; a candidate that
# the rerank picks is dropped, each other becomes a `proposal`.
#
# The net runs one pass (`--passes 1`), so the stub model command `model-passes` answers call 1, the pass, with
# the candidates of net-recorded.json, and each later call, the rerank of the search, with the reply of the
# rerank. The rerank reply form is the one the tests of the search take (maintainer/test_context_search.py, an
# assumption of slice S6): {"picks": [<id>, ...]}; the rerank lists each keyword hit by its id, since the model
# answers with ids. The run holds a `decision` (or a `question`) whose ask restates the store choice of the
# candidate in other words: it shares the words "store" and "tally" with the ask, the summary and the quote of
# the candidate, but its ask is not equal to the candidate's ask in the form the exact check sets aside, so only
# the search can find it.

RERANK_NONE = os.path.join(FIXTURES, "search", "rerank-none.json")
REWORDED_ASK = "Is a plain file store or a database the home of the tally?"


class SearchLookupCase(NetCase):
    def picks_file(self, *ids):
        """A reply of the stub rerank that picks the records named."""
        path = os.path.join(self.tmp, "rerank-picks.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"picks": list(ids)}, f)
        return path

    def add_decision_id(self, ask):
        self.add_decision(ask)
        return self.of_type("decision")[-1]["id"]

    def add_question_id(self, ask):
        self.add_question(ask)
        return self.of_type("question")[-1]["id"]

    def rerank_stdins(self):
        """The standard input of each model call after the one pass."""
        return self.stdins()[1:]


class RecordedInOtherWordsTest(SearchLookupCase):
    """Scenario "A choice that is recorded in other words": the stub model lists a candidate whose words match a
    `decision` of the run, and the stub rerank picks that decision."""

    def test_no_proposal_is_written_for_the_candidate(self):
        decision = self.add_decision_id(REWORDED_ASK)
        before = self.log_bytes()
        done = self.net_ok(NET_RECORDED, self.picks_file(decision), extra=("--passes", "1"))
        self.assertEqual(self.of_type("proposal"), [])
        self.assertEqual(self.log_bytes(), before)
        self.assertEqual(done.stdout.strip(), "")

    def test_a_question_of_the_run_that_the_rerank_picks_also_drops_the_candidate(self):
        # Requirement text: the search looks among the `decision` and `question` records of the run.
        question = self.add_question_id(REWORDED_ASK)
        before = self.log_bytes()
        self.net_ok(NET_RECORDED, self.picks_file(question), extra=("--passes", "1"))
        self.assertEqual(self.of_type("proposal"), [])
        self.assertEqual(self.log_bytes(), before)


class NotRecordedTest(SearchLookupCase):
    """Scenario "A choice that is not recorded": the search picks no record for a candidate. The run holds the
    decision in other words, so the search has a keyword hit to give the rerank, and the stub rerank picks none."""

    def test_one_decision_proposal_by_model_is_written_after_the_search_was_asked(self):
        decision = self.add_decision_id(REWORDED_ASK)
        done = self.net_ok(NET_RECORDED, RERANK_NONE, extra=("--passes", "1"))
        proposal = self.one_proposal()
        self.assertEqual(proposal["body"]["type"], "decision")
        self.assertEqual(proposal["by"], "model")
        self.assertEqual(proposal["body"]["quote"], CHOICE_RECORDED)
        self.assertEqual(done.stdout.splitlines(), ["%s proposal decision" % proposal["id"]])
        # The search was asked: a model call after the pass, the rerank, lists the decision of the run.
        self.assertTrue([stdin for stdin in self.rerank_stdins() if decision in stdin],
                        "%d model calls, none lists the decision" % len(self.model_calls()))


if __name__ == "__main__":
    unittest.main()
