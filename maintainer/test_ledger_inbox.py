"""Tests of the Inbox send of skills/ledger/ledger.py (slice S6): `ask --via inbox`.

The option names are in the docstring of maintainer/test_ledger.py (slice S6). The tests run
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
import unittest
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

    def use_fake(self, mode="ok"):
        self.extra = {
            "PATH": str(FAKE_DIR) + os.pathsep + os.environ.get("PATH", ""),
            "FAKE_PLANNOTATOR_LOG": str(self.log),
            "FAKE_PLANNOTATOR_LEDGER": str(self.ledger),
            "FAKE_PLANNOTATOR_MODE": mode,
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
            phase="explore", scope="program-design", question=self.QUESTION,
            option={"a": self.OPT_A, "b": self.OPT_B}, recommended="a", reason=self.REASON,
            predicted_answer="a", predicted_outcome=self.OUTCOME,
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


class TestRealScratchInbox(InboxCase):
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

    def test_the_scratch_inbox_holds_the_message_and_the_real_inbox_holds_none(self):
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
                        phase="explore", scope="program-design", question=question,
                        option={"a": option_a, "b": option_b}, recommended="a", reason=self.REASON,
                        predicted_answer="a", predicted_outcome=self.OUTCOME, via="inbox",
                        thread="scratch-s6", project=str(project),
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


if __name__ == "__main__":
    unittest.main()
