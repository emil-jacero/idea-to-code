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

# The owner's message, and the like that the stub model reports for it (one-like.json).
MESSAGE = "From now on I like short commit titles with a scope."
SUMMARY = "The owner likes short commit titles with a scope"
TAGS = ["commit", "scope"]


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


if __name__ == "__main__":
    unittest.main()
