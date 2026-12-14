"""Tests of `context-print batch` (change context-capture), run as a subprocess on fixture logs.

Expected values come from the spec context-print of the change and its interface sheet (### The prints in
openspec/changes/context-capture/design.md). HOME is the scratch folder of the test, so no print reads a file
of the owner.

Slice S1 (A message becomes a proposal and a card): the fixture log
maintainer/fixtures/context/batch/one-waiting-like.jsonl holds a `started` event of the step `build` and one
waiting proposal of that phase, of type `like`, with a summary and a quote (made-up text). In the Inbox form a
card is a question block, from the line `:::question` to the line `:::`, as the `cards` print writes it; its
first line is the line after `:::question`.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRINT = os.path.join(ROOT, "skills", "context", "context-print.py")
FIXTURES = os.path.join(ROOT, "maintainer", "fixtures", "context", "batch")
ONE_WAITING_LIKE = os.path.join(FIXTURES, "one-waiting-like.jsonl")
UNSET = ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW", "CONTEXT_MODEL", "PLANNOTATOR_DATA_DIR")

# The summary and the quote of the proposal in one-waiting-like.jsonl.
SUMMARY = "The owner likes a table more than a list in a report"
QUOTE = "In a report I like a table far more than a long list of bullets."


def cards_of(text):
    """The cards of a batch print, each as the list of its lines between `:::question` and `:::`."""
    cards, card = [], None
    for line in text.splitlines():
        if line == ":::question":
            card = []
        elif line == ":::" and card is not None:
            cards.append(card)
            card = None
        elif card is not None:
            card.append(line)
    return cards


class BatchCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = os.path.realpath(tmp.name)
        self.run_dir = os.path.join(self.tmp, "my-run")
        os.makedirs(self.run_dir)

    def env(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k not in UNSET}
        env["HOME"] = self.tmp
        return env

    def batch(self, fixture, *args):
        shutil.copy(fixture, os.path.join(self.run_dir, "log.jsonl"))
        return subprocess.run([sys.executable, PRINT, "batch", "--run", self.run_dir, *args], capture_output=True,
                              text=True, env=self.env(), cwd=self.tmp, timeout=60)

    def one_card(self, fixture):
        done = self.batch(fixture)
        self.assertEqual(done.returncode, 0, done.stderr)
        cards = cards_of(done.stdout)
        self.assertEqual(len(cards), 1, done.stdout)
        return cards[0]


class WaitingProposalTest(BatchCase):
    """Scenario "A waiting proposal gets one card"."""

    def test_the_output_is_one_message_body_with_one_card(self):
        self.one_card(ONE_WAITING_LIKE)

    def test_the_first_line_of_the_card_names_the_type_and_the_summary(self):
        card = self.one_card(ONE_WAITING_LIKE)
        self.assertTrue(card, "the card holds no line")
        self.assertEqual(card[0], "Keep this as a like: %s?" % SUMMARY)

    def test_the_background_of_the_card_holds_the_quote(self):
        card = self.one_card(ONE_WAITING_LIKE)
        self.assertIn(QUOTE, "\n".join(card[1:]))


if __name__ == "__main__":
    unittest.main()
