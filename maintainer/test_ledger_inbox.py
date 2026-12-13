"""Tests of the Inbox send and pull of skills/ledger/ledger.py (slices S6 and S7).

The option names of the send are in the docstring of maintainer/test_ledger.py (slice S6). The
option names of the pull (slice S7) are these:

- `pull --run <folder>`. It reads, for each open entry whose `asked_in` holds `via: inbox`, the
  thread with `plannotator inbox call read_thread '{"message_id": <stored id>, "format": "full"}'`
  and matches the question by the stored message id and key (by the prompt, the question text of
  the entry, when the stored key is null). A thread holds more messages than the one of the
  entry, and a message holds more questions, so the match must use both.
- Mapping: a selected label maps to the letter of the option with that text. A note is the why.
  The recommended pick with no note takes the why `recommendation: ` and the reason of the entry.
  An `other` or `text` answer gives the choice `other`, the words in `text`, and the note as the
  why. Any other owner answer with no note stays open (the rule of `answer`). A question with no
  answer, or an answer with no label, no words and no note (a skip), stays open. A settled entry
  has `answer.by` owner, and `answer.at` is the `picked_at` of the question, not the clock.
- Output: one line per settled entry that names its id and the word `settled`, and one line per
  entry that stays open for a why that names its id and the word `why`. Exit code 0 when no entry
  needs a why; 1 when one or more entries need a why, and 1 when plannotator is missing or
  refuses the call, or the reply lacks a field that `pull` reads (the output names the field,
  and no entry changes).
- The tests run the tool as a command. The real tests of S7 record the answer through the
  undocumented endpoint of the scratch server (see `RealPullCase.record_pick`).

Slice S5 of run-ladder: an answered question of the fake has the state `sent`, and the fake mode
`picked-unsent` gives a pick with the state `picked`. A pick that the real server records through
`RealPullCase.record_pick` is `picked` too: a real test that expects a settled entry sends the
reply first (`RealPullCase.send_reply`). The option names of `cards`, `place` and the saved thread
are in the docstring of maintainer/test_ledger.py (Slice S5 of run-ladder).

The tests run
the tool as a command. The fake tests put maintainer/fixtures/plannotator_fake/plannotator first
on the PATH. The real tests run the real `plannotator` (written for 0.29.17) against a scratch
Inbox only: a temp data folder, a temp HOME, no variable of a session of the Inbox. They skip
when `plannotator` is not installed, and each ends with `plannotator inbox stop`.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import urllib.request
import uuid
from pathlib import Path

from maintainer import test_ledger as base

FAKE_DIR = base.REPO_ROOT / "maintainer" / "fixtures" / "plannotator_fake"
REAL_HOME = os.path.expanduser("~")  # read once, for read-only checks of the real Inbox files
REAL_PLANNOTATOR = shutil.which("plannotator")
BLOCK_RECOMMENDED_AFTER_OPTIONS = "options in natural order, then `Recommended: <label>` on its own line"


def scrubbed(env):
    """Drop every variable that can point plannotator at a real Inbox or a live session."""
    return {k: v for k, v in env.items() if not k.startswith(("PLANNOTATOR", "CLAUDE_CODE", "LEDGER"))}


class InboxCase(base.DecisionCase):
    extra = {}  # environment of the test, over the scrubbed one; a test replaces it with a new dict

    @property
    def log(self):
        return self.tmp / "calls.jsonl"

    @property
    def data(self):
        return self.tmp / "data"

    def env(self):
        env = scrubbed(super().env())
        env["LEDGER_NOW"] = self.now
        # Defence: even a stray call to the real plannotator reaches a scratch Inbox, never a real one.
        env["PLANNOTATOR_DATA_DIR"] = str(self.data)
        env["PLANNOTATOR_INBOX_CONNECT"] = "0"
        env["PLANNOTATOR_INBOX_TAILSCALE"] = "0"
        env.update(self.extra)
        return env

    def use_fake(self, mode="ok", read="unanswered"):
        self.extra = {
            "PATH": str(FAKE_DIR) + os.pathsep + os.environ.get("PATH", ""),
            "FAKE_PLANNOTATOR_LOG": str(self.log),
            "FAKE_PLANNOTATOR_LEDGER": str(self.ledger),
            "FAKE_PLANNOTATOR_MODE": mode,
            "FAKE_PLANNOTATOR_READ": read,
            "FAKE_PLANNOTATOR_PROMPT": self.QUESTION,
            "FAKE_PLANNOTATOR_LABELS": json.dumps([self.OPT_A, self.OPT_B]),
        }

    def use_no_plannotator(self):
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        (bin_dir / "python3").symlink_to(sys.executable)
        self.extra = {"PATH": str(bin_dir)}

    def calls(self):
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text().splitlines()]

    def sends(self):
        return [c for c in self.calls() if "send_message" in c["argv"]]

    def reads(self):
        return [c for c in self.calls() if "read_thread" in c["argv"]]

    def ask_inbox(self, **over):
        return self.ask(via="inbox", **over)

    def assert_block_of_the_entry(self, body, question, options, recommended_text):
        lines = [line.rstrip() for line in body.splitlines() if line.strip()]
        self.assertTrue(lines[0].startswith(":::question"), lines[0])
        self.assertEqual(lines[-1], ":::")
        self.assertIn(question, lines)
        positions = [lines.index("- [ ] " + text) for text in options]
        self.assertEqual(positions, sorted(positions), "options in natural order")
        recommended = lines.index("Recommended: " + recommended_text)
        self.assertGreater(recommended, positions[-1], BLOCK_RECOMMENDED_AFTER_OPTIONS)
        self.assertEqual(lines.count("Recommended: " + recommended_text), 1)

    def assert_open_in_chat(self):
        entries = self.entries()
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["status"], "open")
        self.assertEqual(entries[0]["asked_in"], {"via": "chat", "message": None, "key": None})
        self.assertEqual(self.check()[0], 0)


class TestSendWithFake(InboxCase):
    def test_the_send_call_holds_the_block_of_the_entry_and_the_key(self):
        # Scenario: A question goes to the Inbox; Done when: the call holds the block and the key
        self.use_fake()
        code, out = self.ask_inbox()
        self.assertEqual(code, 0, out)
        sends = self.sends()
        self.assertEqual(len(sends), 1, sends)
        self.assertEqual(sends[0]["argv"][:2], ["inbox", "call"])
        payload = sends[0]["payload"]
        self.assertIsInstance(payload, dict, "the send JSON must parse")
        self.assert_block_of_the_entry(payload["body"], self.QUESTION, [self.OPT_A, self.OPT_B], self.OPT_A)
        entry_id = self.entries()[-1]["id"]
        self.assertIsInstance(payload["idempotency_key"], str)
        self.assertIn(entry_id, payload["idempotency_key"])

    def test_the_entry_is_in_the_ledger_when_the_send_happens(self):
        # Requirement: `ask --via inbox` SHALL write the entry first
        self.use_fake()
        code, out = self.ask_inbox()
        self.assertEqual(code, 0, out)
        sends = self.sends()
        self.assertEqual(len(sends), 1, out)
        self.assertIn(self.QUESTION, sends[0]["ledger"])

    def test_the_send_is_recorded_with_via_message_and_key(self):
        # Scenario: The send is recorded; Done when: the entry holds asked_in
        self.use_fake()
        code, out = self.ask_inbox()
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "open")
        self.assertEqual(
            entry["asked_in"],
            {"via": "inbox", "message": "msg_01J8K2M3N4P5Q6R7S8T9V0W1X2", "key": "q-0f3a9c21"},
        )
        self.assertEqual(self.check()[0], 0)

    def test_a_reply_with_no_question_key_leaves_the_key_null(self):
        # design.md, Risks: the reply may hold no key; the message id is still stored
        self.use_fake("no-keys")
        code, out = self.ask_inbox()
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.sends()), 1)
        self.assertEqual(
            self.entries()[-1]["asked_in"],
            {"via": "inbox", "message": "msg_01J8K2M3N4P5Q6R7S8T9V0W1X2", "key": None},
        )

    def test_thread_and_project_default_to_the_run_folder_name_and_the_current_directory(self):
        self.use_fake()
        cwd = self.tmp / "workdir"
        cwd.mkdir()
        code, out = self.tool(*self.args_for_ask(via="inbox"), cwd=cwd)
        self.assertEqual(code, 0, out)
        payload = self.sends()[0]["payload"]
        self.assertEqual(payload["thread"], self.run_dir.name)
        self.assertEqual(Path(payload["project_path"]).resolve(), cwd.resolve())

    def test_thread_and_project_options_are_sent(self):
        self.use_fake()
        project = self.tmp / "other-project"
        project.mkdir()
        code, out = self.ask_inbox(thread="my-thread", project=str(project))
        self.assertEqual(code, 0, out)
        payload = self.sends()[0]["payload"]
        self.assertEqual(payload["thread"], "my-thread")
        self.assertEqual(Path(payload["project_path"]).resolve(), project.resolve())

    def test_the_key_differs_between_two_entries_and_between_two_run_folders(self):
        # design.md, The Inbox: the key is made of the ledger path and the entry id
        self.use_fake()
        self.assertEqual(self.ask_inbox()[0], 0)
        self.assertEqual(self.ask_inbox(question="Another question?")[0], 0)
        first, second = [s["payload"]["idempotency_key"] for s in self.sends()]
        self.assertNotEqual(first, second)
        other = self.tmp / "run2"
        other.mkdir()
        self.assertEqual(self.tool("init", "--run", str(other), "--idea", "x")[0], 0)
        code, out = self.tool(*self.args_for_ask(via="inbox", run=str(other)))
        self.assertEqual(code, 0, out)
        third = self.sends()[-1]["payload"]["idempotency_key"]
        self.assertEqual(self.load_run(other)["entries"][0]["id"], self.entries()[0]["id"])
        self.assertNotEqual(third, first, "same entry id in another run folder needs another key")

    def test_a_body_with_a_colon_hash_and_quote_reaches_the_send_word_for_word(self):
        self.use_fake()
        code, out = self.ask_inbox(question=base.TRICKY, option={"a": base.TRICKY, "b": "x: y # z"})
        self.assertEqual(code, 0, out)
        body = self.sends()[0]["payload"]["body"]
        self.assertIn(base.TRICKY, body)
        self.assertIn("- [ ] x: y # z", body)

    def args_for_ask(self, run=None, **over):
        defaults = dict(
            phase="idea", scope="program-design", question=self.QUESTION,
            option={"a": self.OPT_A, "b": self.OPT_B}, recommended="a", reason=self.REASON,
            predicted_answer="a", predicted_outcome=self.OUTCOME,
            background=self.BACKGROUND, pro=self.PROS, con=self.CONS, opened_by="idea",
        )
        out = self.args("ask", defaults, **over)
        if run is not None:
            out[out.index("--run") + 1] = run
        return out

    def load_run(self, folder):
        return base.norm(base.yaml.safe_load((Path(folder) / "questions.yaml").read_text()))


class TestNoSendWithoutTheOption(InboxCase):
    def test_ask_with_no_via_records_chat_and_calls_no_plannotator(self):
        # Scenario: A question asked in the chat (guard: S2 already records via: chat)
        self.use_fake()
        code, out = self.ask()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.entries()[-1]["asked_in"], {"via": "chat", "message": None, "key": None})

    def test_via_chat_calls_no_plannotator(self):
        self.use_fake()
        code, out = self.ask(via="chat")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.entries()[-1]["asked_in"]["via"], "chat")

    def test_the_inbox_print_format_alone_sends_nothing(self):
        # Requirement: the tool SHALL send nothing unless the command asks for it
        self.use_fake()
        code, out = self.ask(format="inbox")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.entries()[-1]["asked_in"]["via"], "chat")


class TestSendFails(InboxCase):
    def test_a_missing_plannotator_exits_1_and_leaves_the_entry_open_in_chat(self):
        # Scenario: Plannotator is missing; Done when: exit 1 and via: chat
        self.use_no_plannotator()
        code, out = self.ask_inbox()
        self.assertEqual(code, 1, out)
        self.assertNotIn("unrecognized arguments", out)
        self.assertIn("chat", out.lower())
        self.assertIn("plannotator", out.lower())
        self.assert_open_in_chat()
        self.assertEqual(self.entries()[0]["question"], self.QUESTION)

    def test_a_refused_send_exits_1_and_leaves_the_entry_open_in_chat(self):
        # Requirement: the entry records where it was asked (plannotator refuses the send)
        self.use_fake("refuse")
        code, out = self.ask_inbox()
        self.assertEqual(code, 1, out)
        self.assertEqual(len(self.sends()), 1, "the tool tried the send once")
        self.assertIn("chat", out.lower())
        self.assert_open_in_chat()


class RealScratchCase(InboxCase):
    """The real `plannotator` against a scratch Inbox. Written for plannotator 0.29.17."""

    def setUp(self):
        if REAL_PLANNOTATOR is None:
            self.skipTest("plannotator is not installed")
        super().setUp()
        self.scratch_env = scrubbed(os.environ)
        self.scratch_env.update(
            HOME=str(self.home),
            PLANNOTATOR_DATA_DIR=str(self.data),
            PLANNOTATOR_INBOX_CONNECT="0",
            PLANNOTATOR_INBOX_TAILSCALE="0",
        )
        self.assertTrue(str(self.data).startswith(str(self.tmp)))
        self.assertNotEqual(str(self.home), REAL_HOME)
        # Registered after the folder cleanup of LedgerCase, so it runs first.
        self.addCleanup(self.stop_scratch_inbox)
        self.extra = {"PATH": os.environ.get("PATH", "")}
        # One-time setup: a short run of the Inbox writes the turned-on marker of the scratch data folder.
        try:
            subprocess.run(
                [REAL_PLANNOTATOR, "inbox", "--no-open"], env=self.scratch_env, cwd=self.tmp,
                capture_output=True, timeout=6,
            )
        except subprocess.TimeoutExpired:
            pass

    def stop_scratch_inbox(self):
        try:
            subprocess.run(
                [REAL_PLANNOTATOR, "inbox", "stop"], env=self.scratch_env, cwd=self.tmp,
                capture_output=True, timeout=30,
            )
        except (subprocess.TimeoutExpired, OSError):
            pass

    def env(self):
        env = super().env()
        env["HOME"] = str(self.home)
        return env

    def scratch_call(self, action, payload):
        result = subprocess.run(
            [REAL_PLANNOTATOR, "inbox", "call", action, json.dumps(payload)],
            env=self.scratch_env, cwd=self.tmp, capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def real_inbox_files_holding(self, marker):
        """Read-only scan of the files of the real Inbox for a marker text."""
        root = Path(REAL_HOME) / ".plannotator"
        needle = marker.encode()
        hits = []
        for path in root.rglob("*") if root.is_dir() else []:
            try:
                if path.is_file() and path.stat().st_size < 64 * 1024 * 1024 and needle in path.read_bytes():
                    hits.append(str(path))
            except OSError:
                continue
        return hits

class TestRealScratchInbox(RealScratchCase):
    def test_the_scratch_inbox_holds_the_message_and_the_real_inbox_holds_none(self):
        # Guard of a behaviour that stays: ask --via inbox still sends to a scratch Inbox (design: "The ledger builds the cards, the session sends them"; scenarios A question goes to the Inbox, The send is recorded).
        # Scenarios: A question goes to the Inbox, The send is recorded; Done when: the real tool
        marker = "scratch-" + uuid.uuid4().hex
        question = "Where does the %s retry count live?" % marker
        option_a, option_b = "Alpha %s" % marker, "Beta %s" % marker
        project = self.tmp / "proj"
        project.mkdir()
        try:
            result = subprocess.run(
                [sys.executable, str(base.LEDGER)] + self.args(
                    "ask", dict(
                        phase="idea", scope="program-design", question=question,
                        option={"a": option_a, "b": option_b}, recommended="a", reason=self.REASON,
                        predicted_answer="a", predicted_outcome=self.OUTCOME, via="inbox",
                        thread="scratch-s6", project=str(project),
                        background=self.BACKGROUND, pro=self.PROS, con=self.CONS, opened_by="idea",
                    )),
                env=self.env(), cwd=self.tmp, capture_output=True, text=True, timeout=120,
            )
            code, out = result.returncode, result.stdout + result.stderr
        except subprocess.TimeoutExpired:
            self.fail("the send did not finish in 120 seconds")
        self.assertEqual(code, 0, out)
        asked_in = self.entries()[-1]["asked_in"]
        self.assertEqual(asked_in["via"], "inbox")
        self.assertRegex(asked_in["message"], r"^msg_[0-9A-Za-z]{26}$")
        if asked_in["key"] is not None:
            self.assertRegex(asked_in["key"], r"^q-[0-9a-f]{8}(-\d{1,3})?$")
        thread = self.scratch_call("read_thread", {"message_id": asked_in["message"], "format": "full"})
        text = json.dumps(thread)
        for expected in (question, option_a, option_b):
            self.assertIn(expected, text)
        if asked_in["key"] is not None:
            self.assertIn(asked_in["key"], text)
        self.assertEqual(self.real_inbox_files_holding(marker), [])
        self.assertEqual(self.real_inbox_files_holding(asked_in["message"]), [])


class PullCase(InboxCase):
    """Helpers of the pull with the fake."""

    ANSWERED_AT = "2026-12-06T12:30:00"  # the picked_at of the fake, to the second
    NOTE = "No new key before the service has users"
    WORDS = 'Neither: use the "env" var # for now'

    def pull(self):
        return self.tool("pull", "--run", str(self.run_dir))

    def asked(self, mode="ok", read="unanswered"):
        self.use_fake(mode, read)
        code, out = self.ask_inbox()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entries()[-1]["asked_in"]["via"], "inbox")
        self.now = self.T_ANSWER
        return self.entries()[-1]["id"]

    def assert_open_and_untouched(self, code, out, before):
        self.assertEqual(self.files(), before, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "open")
        self.assertIsNone(entry.get("answer"))

    def assert_settled_by_pull(self, entry_id, choice, why):
        entry = self.entries()[-1]
        self.assertEqual(entry["id"], entry_id)
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["answer"]["choice"], choice)
        self.assertEqual(entry["answer"]["why"], why)
        self.assertEqual(entry["answer"]["by"], "owner")
        self.assertTrue(str(entry["answer"]["at"]).startswith(self.ANSWERED_AT), entry["answer"]["at"])
        self.assertNotEqual(entry["answer"]["at"], self.T_ANSWER, "the time is the one of Plannotator, not the clock")
        self.assertEqual(entry["asked"], self.T_ASK)
        self.assertEqual(self.check()[0], 0)


class TestPullWithFake(PullCase):
    def test_the_pull_reads_the_thread_of_the_stored_message_in_the_full_format(self):
        # Requirement: pull SHALL read the thread of each open entry with via: inbox
        entry_id = self.asked(read="pick-b-note")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        reads = self.reads()
        self.assertEqual(len(reads), 1, reads)
        self.assertEqual(reads[0]["argv"][:3], ["inbox", "call", "read_thread"])
        self.assertEqual(reads[0]["payload"]["message_id"], self.entries()[-1]["asked_in"]["message"])
        self.assertEqual(reads[0]["payload"]["format"], "full")

    def test_a_selected_option_with_a_note_settles_the_entry_with_the_note_as_the_why(self):
        # Scenario: A selected option with a note (the owner picked a non-recommended option)
        entry_id = self.asked(read="pick-b-note")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertIn(entry_id, out)
        self.assertIn("settled", out.lower())
        self.assert_settled_by_pull(entry_id, "b", self.NOTE)

    def test_the_recommended_pick_with_a_note_keeps_the_note_as_the_why(self):
        # Requirement: a note on it SHALL be the why (the recommended option too)
        entry_id = self.asked(read="pick-a-note")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assert_settled_by_pull(entry_id, "a", "Cheap to change later")

    def test_the_recommendation_with_no_note_is_settled_with_the_marked_reason(self):
        # Scenario: The recommendation with no note (the pull); Done when: the marked why
        entry_id = self.asked(read="pick-a")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertIn(entry_id, out)
        self.assert_settled_by_pull(entry_id, "a", "recommendation: " + self.REASON)

    def test_another_option_with_no_note_stays_open_and_the_output_lists_it_as_needing_a_why(self):
        # Scenario: Another option with no note; Done when: a pick with no why stays open
        entry_id = self.asked(read="pick-b")
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 1, out)
        self.assertNotIn("unrecognized arguments", out)
        self.assertIn(entry_id, out)
        self.assertIn("why", out.lower())
        self.assert_open_and_untouched(code, out, before)
        self.assertEqual(self.check()[0], 0)

    def test_an_other_answer_gives_the_choice_other_the_words_and_the_note_as_the_why(self):
        # Scenario: An Other answer
        entry_id = self.asked(read="other-note")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assert_settled_by_pull(entry_id, "other", "The service has one operator")
        self.assertEqual(self.entries()[-1]["answer"]["text"], self.WORDS)

    def test_a_text_answer_gives_the_choice_other_and_the_words(self):
        # Requirement: An "Other" or text answer SHALL give the choice other with the words
        entry_id = self.asked(read="text-note")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assert_settled_by_pull(entry_id, "other", "The service has one operator")
        self.assertEqual(self.entries()[-1]["answer"]["text"], self.WORDS)

    def test_an_other_answer_with_no_note_stays_open_and_is_listed_as_needing_a_why(self):
        # Requirement: A pull keeps the rule of the why (an owner answer needs a why)
        entry_id = self.asked(read="other-bare")
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 1, out)
        self.assertIn(entry_id, out)
        self.assertIn("why", out.lower())
        self.assert_open_and_untouched(code, out, before)

    def test_a_skipped_question_stays_open(self):
        # Scenario: A question that is skipped
        self.asked(read="skipped")
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertNotIn("unrecognized arguments", out)
        self.assertEqual(len(self.reads()), 1, "the pull must read the thread")
        self.assert_open_and_untouched(code, out, before)

    def test_an_unanswered_question_stays_open(self):
        # Requirement: A skipped or unanswered question SHALL stay open
        self.asked(read="unanswered")
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.reads()), 1, "the pull must read the thread")
        self.assert_open_and_untouched(code, out, before)

    def test_a_reply_with_no_key_at_the_send_matches_the_question_by_its_prompt(self):
        # design.md, Risks: no key from the send; Tasks 7.2: the match is by prompt on the first pull
        entry_id = self.asked(mode="no-keys", read="pick-b-note")
        self.assertIsNone(self.entries()[-1]["asked_in"]["key"])
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assert_settled_by_pull(entry_id, "b", self.NOTE)

    def test_the_decoy_and_the_sibling_question_are_not_taken_for_the_entry(self):
        # Requirement: match each question by the stored message id and key; the fake thread holds
        # another message with the same key (decoy note) and a sibling question (sibling note)
        entry_id = self.asked(read="pick-b-note")
        self.assertEqual(self.pull()[0], 0)
        answer = self.entries()[-1]["answer"]
        self.assertNotIn("decoy", answer["why"])
        self.assertNotIn("sibling", answer["why"])
        self.assertEqual(answer["choice"], "b")

    def test_a_pull_leaves_an_open_entry_with_a_sibling_answer_open_when_it_has_none_of_its_own(self):
        # The sibling and the decoy are answered; the entry is not: it must stay open
        self.asked(read="unanswered")
        before = self.files()
        self.assertEqual(self.pull()[0], 0)
        self.assertEqual(self.files(), before)

    def test_a_second_pull_reads_nothing_and_changes_nothing(self):
        entry_id = self.asked(read="pick-b-note")
        self.assertEqual(self.pull()[0], 0)
        before = self.files()
        reads = len(self.reads())
        self.assertEqual(reads, 1, "the first pull must read the thread")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.reads()), reads, "a settled entry is not read again")
        self.assertEqual(self.files(), before)

    def test_an_entry_asked_in_the_chat_is_not_read(self):
        # Requirement: pull reads only the open entries that hold via: inbox
        self.use_fake()
        self.assertEqual(self.ask()[0], 0)
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertNotIn("unrecognized arguments", out)
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.files(), before)

    def test_a_pull_on_a_ledger_with_no_open_entry_exits_0_and_calls_nothing(self):
        self.use_fake()
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertNotIn("unrecognized arguments", out)
        self.assertEqual(self.calls(), [])

    def test_the_hash_file_follows_a_pull(self):
        self.asked(read="pick-a")
        self.assertEqual(self.pull()[0], 0)
        self.assertEqual(self.check()[0], 0)
        self.assertEqual(self.entries()[-1]["status"], "settled")


class TestPullMarksTheEntriesBelow(PullCase):
    def test_a_pull_that_settles_a_replacing_entry_with_another_answer_marks_the_entries_below(self):
        # Requirement of idea-stages-and-ledger S2: the marks are written in the call that settles
        # the replacing entry, `pull` included. q1 holds the owner's a; q3 replaces it, asked in the
        # Inbox, and the pull settles it with b.
        self.use_fake(read="pick-b-note")
        first = self.asked_id()
        code, out = self.answer(first, choice="a", by="owner", why="The count may change.")
        self.assertEqual(code, 0, out)
        code, out = self.choice(opened_by=first)
        self.assertEqual(code, 0, out)
        below = self.entries()[-1]["id"]
        code, out = self.ask_inbox(phase="build", replaces=first, opened_by=None,
                                   predicted_answer=None, predicted_outcome=None)
        self.assertEqual(code, 0, out)
        replacing = self.entries()[-1]["id"]
        self.assertEqual(self.entries()[-1]["asked_in"]["via"], "inbox")
        self.assertIsNone(next(e for e in self.entries() if e["id"] == below).get("second_look"))
        self.now = self.T_ANSWER
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        entries = {e["id"]: e for e in self.entries()}
        self.assertEqual(entries[replacing]["status"], "settled")
        self.assertEqual(entries[replacing]["answer"]["choice"], "b")
        self.assertEqual(entries[below].get("second_look"), replacing)
        self.assertEqual(entries[below]["status"], "settled")
        self.assertEqual(self.check()[0], 0)


class TestPullFails(PullCase):
    def test_a_reply_with_none_of_the_fields_that_pull_reads_exits_1_names_the_field_and_changes_nothing(self):
        # Scenario: The schema of the Inbox changed; Done when: names the missing field
        self.asked(read="schema-changed")
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 1, out)
        self.assertNotIn("unrecognized arguments", out)
        self.assertEqual(len(self.reads()), 1, "the pull must read the thread")
        self.assertTrue(any(name in out for name in ("thread", "messages", "questions")), out)
        self.assertEqual(self.files(), before)
        self.assertEqual(self.entries()[-1]["status"], "open")

    def test_a_question_with_no_answer_field_exits_1_and_names_it(self):
        # Scenario: The schema of the Inbox changed (the question lost the fields it reads)
        self.asked(read="no-answer-field")
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 1, out)
        self.assertEqual(len(self.reads()), 1, "the pull must read the thread")
        self.assertIn("answer", out)
        self.assertEqual(self.files(), before)

    def test_a_refused_read_exits_1_names_plannotator_and_changes_nothing(self):
        self.asked(read="refuse")
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 1, out)
        self.assertEqual(len(self.reads()), 1, "the pull must try the read")
        self.assertIn("plannotator", out.lower())
        self.assertEqual(self.files(), before)

    def test_a_missing_plannotator_exits_1_names_it_and_changes_nothing(self):
        self.asked(read="pick-b-note")
        self.use_no_plannotator()
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 1, out)
        self.assertNotIn("unrecognized arguments", out)
        self.assertIn("plannotator", out.lower())
        self.assertEqual(self.files(), before)

    def test_an_unknown_run_folder_exits_2_names_the_file(self):
        # Guard of the shape of the other commands: a missing ledger exits 2 and names the file
        code, out = self.tool("pull", "--run", str(self.tmp / "nowhere"))
        self.assertEqual(code, 2, out)
        self.assertNotIn("unrecognized arguments", out)
        self.assertIn("questions.yaml", out)


class RoundCase(PullCase):
    """Helpers of the question round: cards, place and the saved thread (slice S5 of run-ladder)."""

    MESSAGE = "msg_01J8K2M3N4P5Q6R7S8T9V0W1X2"  # the message id of the fake send
    KEY = "q-0f3a9c21"  # the question key of the fake send
    SECOND = "Which name does the run take?"
    SECOND_OPTIONS = {"a": "upload-retries", "b": "retries"}
    SECOND_PROS = {"a": "The name says what the run is for", "b": "Short to type"}
    SECOND_CONS = {"a": "Long", "b": "Says nothing of uploads"}
    SECOND_BACKGROUND = "The run folder and the branch take the name of the run."
    SECOND_REASON = "Short names are easier to read."

    def ask_second(self, **over):
        return self.ask(
            question=self.SECOND, option=self.SECOND_OPTIONS, recommended="b", reason=self.SECOND_REASON,
            background=self.SECOND_BACKGROUND, pro=self.SECOND_PROS, con=self.SECOND_CONS, **over)

    def cards(self, cwd=None):
        return self.tool("cards", "--run", str(self.run_dir), cwd=cwd)

    def place_entry(self, entry_id, message=None, key=None):
        return self.tool(
            "place", "--run", str(self.run_dir), "--id", entry_id,
            "--message", message or self.MESSAGE, "--key", key or self.KEY)

    @staticmethod
    def blocks(body):
        """The question blocks of a message body, each as its list of stripped, non-empty lines."""
        found, current = [], None
        for raw in body.splitlines():
            line = raw.strip()
            if line.startswith(":::question"):
                current = [line]
            elif line == ":::" and current is not None:
                found.append(current + [line])
                current = None
            elif current is not None and line:
                current.append(line)
        return found

    def assert_card(self, block, question, options, pros, cons, recommended, reason, background):
        """`options` maps a letter to the text of the choice; the block must show it with no letter."""
        self.assertEqual(block[0], ":::question")
        self.assertEqual(block[-1], ":::")
        self.assertIn(question, block)
        starts = {letter: block.index("- [ ] " + text) for letter, text in options.items()}
        order = list(options)
        self.assertEqual([starts[k] for k in order], sorted(starts.values()), "choices in natural order")
        background_at = next(i for i, line in enumerate(block) if background in line)
        self.assertLess(background_at, starts[order[0]], "the background opens the block")
        rec_at = block.index("Recommended: " + options[recommended])
        ends = [starts[k] for k in order[1:]] + [rec_at]
        for letter, end in zip(order, ends):
            part = block[starts[letter]:end]
            self.assertIn("Pros: " + pros[letter], part)
            self.assertIn("Cons: " + cons[letter], part)
            self.assertLess(part.index("Pros: " + pros[letter]), part.index("Cons: " + cons[letter]))
        self.assertEqual(sum(1 for line in block if line.startswith("Recommended:")), 1)
        self.assertIn("Why: " + reason, block[rec_at:])
        for line in block:
            if line.startswith("- [ ]"):
                self.assertNotIn("recommended", line.lower())


class TestCards(RoundCase):
    def test_a_round_of_two_open_entries_gives_two_question_blocks_built_from_the_ledger(self):
        # Scenario: The cards of a round
        self.use_fake()
        self.assertEqual(self.ask()[0], 0)
        self.assertEqual(self.ask_second()[0], 0)
        before = self.files()
        code, out = self.cards()
        self.assertEqual(code, 0, out)
        blocks = self.blocks(out)
        self.assertEqual(len(blocks), 2, out)
        self.assert_card(blocks[0], self.QUESTION, {"a": self.OPT_A, "b": self.OPT_B}, self.PROS, self.CONS, "a",
                         self.REASON, self.BACKGROUND)
        self.assert_card(blocks[1], self.SECOND, self.SECOND_OPTIONS, self.SECOND_PROS, self.SECOND_CONS, "b",
                         self.SECOND_REASON, self.SECOND_BACKGROUND)
        self.assertEqual(self.files(), before, "cards changes no file")
        self.assertEqual(self.calls(), [], "cards makes no call to plannotator")

    def test_a_block_holds_the_stakes_with_what_it_stops_and_holds_up(self):
        # Scenario: The cards of a round; the block form of the inbox skill (the Stakes line)
        code, out = self.ask(stakes="The plan waits for it", stopped="The plan gate", holds_up="The retry test")
        self.assertEqual(code, 0, out)
        code, out = self.cards()
        self.assertEqual(code, 0, out)
        block = self.blocks(out)[0]
        for line in ("Stakes: The plan waits for it", "Stopped: The plan gate", "Holds up: The retry test"):
            self.assertIn(line, block)
        self.assertLess(block.index("Stakes: The plan waits for it"), block.index("Stopped: The plan gate"))

    def test_an_entry_that_is_sent_to_the_inbox_has_no_block(self):
        # Scenario: A round with one sent entry
        self.use_fake()
        self.assertEqual(self.ask_inbox()[0], 0)
        self.assertEqual(self.entries()[0]["asked_in"]["via"], "inbox")
        self.assertEqual(self.ask_second()[0], 0)
        code, out = self.cards()
        self.assertEqual(code, 0, out)
        blocks = self.blocks(out)
        self.assertEqual(len(blocks), 1, out)
        self.assertIn(self.SECOND, blocks[0])
        self.assertNotIn(self.QUESTION, out)

    def test_a_settled_entry_has_no_block(self):
        # Requirement: cards holds a block for each open entry only
        first = self.asked_id()
        self.assertEqual(self.ask_second()[0], 0)
        self.assertEqual(self.answer(first)[0], 0)
        code, out = self.cards()
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.blocks(out)), 1, out)
        self.assertNotIn(self.QUESTION, out)


class TestPlace(RoundCase):
    def test_place_records_the_message_and_the_key_and_a_later_pull_reads_that_thread(self):
        # Scenario: The place of a question
        self.use_fake(read="pick-b-note")
        entry_id = self.asked_id()
        code, out = self.place_entry(entry_id)
        self.assertEqual(code, 0, out)
        self.assertIn(entry_id, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "open")
        self.assertEqual(entry["asked_in"], {"via": "inbox", "message": self.MESSAGE, "key": self.KEY})
        self.assertEqual(self.check()[0], 0)
        self.now = self.T_ANSWER
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        reads = self.reads()
        self.assertEqual(len(reads), 1, reads)
        self.assertEqual(reads[0]["payload"]["message_id"], self.MESSAGE)
        self.assert_settled_by_pull(entry_id, "b", self.NOTE)

    def test_an_id_that_names_no_entry_is_refused_and_the_ledger_is_not_changed(self):
        # Scenario: The place of an unknown entry
        self.asked_id()
        before = self.files()
        code, out = self.place_entry("q99")
        self.assert_refused(code, out, "q99")
        self.assertEqual(self.files(), before)

    def test_an_entry_that_is_not_open_is_refused_and_the_ledger_is_not_changed(self):
        # Requirement: place SHALL refuse an entry that is not open
        entry_id = self.asked_id()
        self.assertEqual(self.answer(entry_id)[0], 0)
        before = self.files()
        code, out = self.place_entry(entry_id)
        self.assert_refused(code, out, entry_id)
        self.assertEqual(self.files(), before)


class TestPullSavesThread(RoundCase):
    def saved(self):
        return self.run_dir / "inbox" / ("%s.json" % self.MESSAGE)

    def test_the_run_folder_holds_the_full_read_of_the_thread(self):
        # Scenario: A pull saves the thread
        self.asked(read="pick-b-note")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertTrue(self.saved().is_file(), sorted(str(p) for p in self.run_dir.rglob("*")))
        thread = json.loads(self.saved().read_text())["thread"]
        self.assertEqual(thread["thread_id"], self.MESSAGE)
        self.assertEqual([m["id"] for m in thread["messages"]], ["msg_01ZZZZZZZZZZZZZZZZZZZZZZZZ", self.MESSAGE])
        answered = [q for q in thread["messages"][1]["questions"] if q["key"] == self.KEY][0]
        self.assertEqual(answered["state"], "sent")
        self.assertEqual(answered["answer"]["note"], self.NOTE)

    def test_a_pull_that_settles_nothing_saves_the_thread_too(self):
        # Requirement: each pull saves the thread that it read
        self.asked(read="unanswered")
        self.assertEqual(self.pull()[0], 0)
        self.assertTrue(self.saved().is_file())

    def test_a_later_pull_replaces_the_file_of_the_earlier_pull(self):
        # Requirement: a pull SHALL replace the file of an earlier pull
        self.asked(read="unanswered")
        self.assertEqual(self.pull()[0], 0)
        self.assertTrue(self.saved().is_file(), "the first pull must save the thread")
        self.saved().write_text("not the read of a thread")
        self.assertEqual(self.pull()[0], 0)
        self.assertEqual(json.loads(self.saved().read_text())["thread"]["thread_id"], self.MESSAGE)

    def test_the_saved_thread_stands_in_the_run_folder_and_the_checkout_holds_no_new_file(self):
        # Scenario: The saved thread stays out of the repo
        repo, _ = self.git_repo()
        self.asked(read="pick-b-note")
        code, out = self.tool("pull", "--run", str(self.run_dir), cwd=repo)
        self.assertEqual(code, 0, out)
        self.assertTrue(self.saved().is_file())
        status = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=all"], cwd=repo, env=self.env(),
            capture_output=True, text=True, check=True).stdout
        self.assertEqual(status, "")
        self.assertEqual(sorted(p.name for p in repo.iterdir() if p.name != ".git"), ["a.txt"])


class TestPullState(RoundCase):
    def test_a_pick_that_was_saved_and_not_sent_leaves_the_entry_open(self):
        # Scenario: A pick saved and not sent
        self.asked(read="picked-unsent")
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.reads()), 1, "the pull must read the thread")
        self.assert_open_and_untouched(code, out, before)
        self.assertNotIn("settled", out)

    def test_a_pick_that_is_sent_settles_the_entry_with_that_option(self):
        # Scenario: A sent pick
        entry_id = self.asked(read="pick-a")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assert_settled_by_pull(entry_id, "a", "recommendation: " + self.REASON)

    def test_the_entry_of_a_pick_not_sent_settles_at_the_pull_after_the_send(self):
        # Scenario: A pick saved and not sent, then sent
        self.asked(read="picked-unsent")
        self.assertEqual(self.pull()[0], 0)
        self.assertEqual(self.entries()[-1]["status"], "open")
        self.use_fake(read="pick-b-note")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entries()[-1]["status"], "settled")
        self.assertEqual(self.entries()[-1]["answer"]["choice"], "b")


class TestInboxTestsInCI(unittest.TestCase):
    def test_the_ci_workflow_installs_no_plannotator_and_uses_no_secret(self):
        # Scenario: CI has no plannotator (guard: the workflow is that way today)
        workflows = base.REPO_ROOT / ".github" / "workflows" / "ci.yml"
        text = workflows.read_text()
        self.assertIn("python3 maintainer/run_tests.py", text)
        self.assertNotIn("plannotator", text.lower())
        self.assertNotIn("secrets.", text)

    def test_the_real_tests_are_skipped_not_failed_with_no_plannotator(self):
        # Scenario: CI has no plannotator; Done when: skipped, not failed (guard of the skip in setUp)
        empty = Path(tempfile.mkdtemp(prefix="ledger-nopath-"))
        self.addCleanup(shutil.rmtree, empty, ignore_errors=True)
        env = scrubbed(os.environ)
        env.update(PATH=str(empty), HOME=str(empty))
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "-v",
             "maintainer.test_ledger_inbox.TestRealScratchInbox", "maintainer.test_ledger_inbox.TestRealPull"],
            cwd=base.REPO_ROOT, env=env, capture_output=True, text=True, timeout=120,
        )
        out = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0, out)
        self.assertIn("skipped", out)
        self.assertNotIn("FAIL", out)
        self.assertIn("TestRealPull", out, "the real pull tests must exist, and be skipped")


class RealPullCase(RealScratchCase):
    """Pull against the real `plannotator` and a scratch Inbox."""

    def ledger_ask(self, question, option_a, option_b, project):
        result = subprocess.run(
            [sys.executable, str(base.LEDGER)] + self.args(
                "ask", dict(
                    phase="idea", scope="program-design", question=question,
                    option={"a": option_a, "b": option_b}, recommended="a", reason=self.REASON,
                    predicted_answer="a", predicted_outcome=self.OUTCOME, via="inbox",
                    thread="scratch-s7", project=str(project),
                    background=self.BACKGROUND, pro=self.PROS, con=self.CONS, opened_by="idea",
                )),
            env=self.env(), cwd=self.tmp, capture_output=True, text=True, timeout=120,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return self.entries()[-1]

    def sent(self):
        """Send one entry to the scratch Inbox; return (entry, marker)."""
        marker = "scratch-" + uuid.uuid4().hex
        project = self.tmp / "proj"
        project.mkdir(exist_ok=True)
        entry = self.ledger_ask(
            "Where does the %s retry count live?" % marker, "Alpha %s" % marker, "Beta %s" % marker, project)
        self.marker = marker
        self.assertEqual(entry["asked_in"]["via"], "inbox")
        return entry

    def question_of(self, entry):
        thread = self.scratch_call("read_thread", {"message_id": entry["asked_in"]["message"], "format": "full"})
        for message in thread["thread"]["messages"]:
            if message["id"] == entry["asked_in"]["message"]:
                return message["questions"][0]
        self.fail("the scratch thread holds no message %s" % entry["asked_in"]["message"])

    def scratch_port(self):
        result = subprocess.run(
            [REAL_PLANNOTATOR, "inbox", "status", "--json"], env=self.scratch_env, cwd=self.tmp,
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        status = json.loads(result.stdout)
        # Safety: never post to a server whose data folder is not the scratch one of this test.
        self.assertEqual(os.path.realpath(status["data_dir"]), os.path.realpath(str(self.data)))
        return int(status["port"])

    def record_pick(self, entry, selected_index=None, note=None, other=None):
        """Record the answer of a person on the scratch server.

        The endpoint is NOT documented: `POST /api/inbox/messages/<id>/picks` is the internal
        HTTP API of the Inbox window (plannotator 0.29.17), found by trial in the scratch
        Inbox (evidence/05-scratch-inbox-check). The body is {"questions": [{"key", "revision",
        "answer": <QuestionAnswer v1>}]}, with the current `revision` of the question. A change
        of plannotator can break this helper; then the test is skipped with the status and body
        that the endpoint gave, and the fake tests keep covering the pull.
        """
        question = self.question_of(entry)
        selected = [] if selected_index is None else [question["choices"][selected_index]["label"]]
        answer = {
            "v": 1, "key": question["key"], "kind": question["kind"], "prompt": question["prompt"],
            "selected": selected, "sourceLine": 2 + (selected_index or 0),
        }
        if note is not None:
            answer["note"] = note
        if other is not None:
            answer["other"] = other
        body = {"questions": [{"key": question["key"], "revision": question["revision"], "answer": answer}]}
        url = "http://127.0.0.1:%d/api/inbox/messages/%s/picks" % (self.scratch_port(), entry["asked_in"]["message"])
        request = urllib.request.Request(
            url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                status = response.status
                reply = response.read().decode()
        except urllib.error.HTTPError as error:
            status, reply = error.code, error.read().decode()
        except (urllib.error.URLError, OSError) as error:
            self.skipTest("the endpoint of the scratch server is not reachable: %s" % error)
        if status != 200:
            self.skipTest("the undocumented answer endpoint refused the pick: %s %s" % (status, reply[:300]))
        recorded = self.question_of(entry)
        if recorded["answer"] is None:
            self.skipTest("the undocumented answer endpoint took the pick but the thread holds no answer")
        return recorded

    def send_reply(self, entry):
        """Send the reply of the person on the scratch server, so that the picked question is `sent`.

        The endpoint is NOT documented: `POST /api/inbox/messages/<id>/reply` is the internal HTTP
        API of the Inbox window (plannotator 0.29.21). It takes an `idempotency_key`, the `words`
        and the `questions` to send by key. A change of plannotator can break this helper; then the
        test is skipped with the status and body that the endpoint gave.
        """
        question = self.question_of(entry)
        body = {"idempotency_key": "scratch-" + uuid.uuid4().hex, "words": "", "questions": [{"key": question["key"], "revision": question["revision"]}]}
        url = "http://127.0.0.1:%d/api/inbox/messages/%s/reply" % (self.scratch_port(), entry["asked_in"]["message"])
        request = urllib.request.Request(
            url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                status, reply = response.status, response.read().decode()
        except urllib.error.HTTPError as error:
            status, reply = error.code, error.read().decode()
        except (urllib.error.URLError, OSError) as error:
            self.skipTest("the reply endpoint of the scratch server is not reachable: %s" % error)
        if status != 200:
            self.skipTest("the undocumented reply endpoint refused the send: %s %s" % (status, reply[:300]))
        sent = self.question_of(entry)
        if sent.get("state") != "sent":
            self.skipTest("the reply endpoint took the send but the question is %r, not sent" % sent.get("state"))
        return sent

    def assert_real_inbox_untouched(self, entry):
        self.assertEqual(self.real_inbox_files_holding(self.marker), [])
        self.assertEqual(self.real_inbox_files_holding(entry["asked_in"]["message"]), [])


class TestRealPull(RealPullCase):
    def run_pull(self):
        try:
            result = subprocess.run(
                [sys.executable, str(base.LEDGER), "pull", "--run", str(self.run_dir)],
                env=self.env(), cwd=self.tmp, capture_output=True, text=True, timeout=120,
            )
        except subprocess.TimeoutExpired:
            self.fail("the pull did not finish in 120 seconds")
        return result.returncode, result.stdout + result.stderr

    def test_a_pick_with_a_note_settles_the_entry_at_the_time_of_plannotator(self):
        # Scenarios: A selected option with a note, A local run with plannotator; Done when: the real tool
        entry = self.sent()
        self.record_pick(entry, selected_index=1, note="No new key before the service has users")
        recorded = self.send_reply(entry)
        code, out = self.run_pull()
        self.assertEqual(code, 0, out)
        self.assertNotIn("unrecognized arguments", out)
        settled = self.entries()[-1]
        self.assertEqual(settled["status"], "settled")
        self.assertEqual(settled["answer"]["choice"], "b")
        self.assertEqual(settled["answer"]["why"], "No new key before the service has users")
        self.assertEqual(settled["answer"]["by"], "owner")
        self.assertTrue(str(settled["answer"]["at"]).startswith(recorded["picked_at"][:19]), settled["answer"]["at"])
        self.assertEqual(self.check()[0], 0)
        self.assert_real_inbox_untouched(entry)

    def test_the_recommended_pick_with_no_note_settles_with_the_marked_why(self):
        entry = self.sent()
        self.record_pick(entry, selected_index=0)
        self.send_reply(entry)
        code, out = self.run_pull()
        self.assertEqual(code, 0, out)
        settled = self.entries()[-1]
        self.assertEqual(settled["status"], "settled")
        self.assertEqual(settled["answer"]["choice"], "a")
        self.assertEqual(settled["answer"]["why"], "recommendation: " + self.REASON)
        self.assertEqual(self.check()[0], 0)

    def test_another_option_with_no_note_stays_open_and_is_listed(self):
        entry = self.sent()
        self.record_pick(entry, selected_index=1)
        self.send_reply(entry)
        before = self.files()
        code, out = self.run_pull()
        self.assertEqual(code, 1, out)
        self.assertIn(entry["id"], out)
        self.assertIn("why", out.lower())
        self.assertEqual(self.files(), before)
        self.assertEqual(self.entries()[-1]["status"], "open")

    def test_an_other_answer_gives_the_choice_other_and_the_words(self):
        entry = self.sent()
        self.record_pick(entry, other="Neither: use the env var for now", note="The service has one operator")
        self.send_reply(entry)
        code, out = self.run_pull()
        self.assertEqual(code, 0, out)
        settled = self.entries()[-1]
        self.assertEqual(settled["status"], "settled")
        self.assertEqual(settled["answer"]["choice"], "other")
        self.assertEqual(settled["answer"]["text"], "Neither: use the env var for now")
        self.assertEqual(settled["answer"]["why"], "The service has one operator")

    def test_a_pick_that_was_not_sent_leaves_the_entry_open_and_the_thread_is_saved(self):
        # Scenarios: A pick saved and not sent, A pull saves the thread (the real tool, a scratch Inbox)
        entry = self.sent()
        recorded = self.record_pick(entry, selected_index=0)
        self.assertEqual(recorded["state"], "picked")
        before = self.files()
        code, out = self.run_pull()
        self.assertEqual(code, 0, out)
        self.assertEqual(self.files(), before)
        self.assertEqual(self.entries()[-1]["status"], "open")
        read = self.scratch_call("read_thread", {"message_id": entry["asked_in"]["message"], "format": "full"})
        saved = self.run_dir / "inbox" / ("%s.json" % read["thread"]["thread_id"])
        self.assertTrue(saved.is_file(), out)
        self.assertIn(entry["asked_in"]["message"], saved.read_text())
        self.assert_real_inbox_untouched(entry)

    def test_a_question_nobody_answered_stays_open(self):
        # Scenario: A question that is skipped (the real tool: an unanswered question, answer null)
        entry = self.sent()
        before = self.files()
        code, out = self.run_pull()
        self.assertEqual(code, 0, out)
        self.assertNotIn("unrecognized arguments", out)
        self.assertEqual(self.files(), before)
        self.assertEqual(self.entries()[-1]["status"], "open")
        self.assert_real_inbox_untouched(entry)


if __name__ == "__main__":
    unittest.main()
