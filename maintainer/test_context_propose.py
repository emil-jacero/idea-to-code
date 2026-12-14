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
                               "In the margin", "--run", self.run_dir], capture_output=True, text=True,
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


if __name__ == "__main__":
    unittest.main()
