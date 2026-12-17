"""Tests of the multi-choice card of skills/ledger/ledger.py (change idea-adr-and-glossary, slice S1).

Each test runs `python3 skills/ledger/ledger.py <command> --run <folder> ...` on a temp run folder
and reads the exit code, the output and the ledger, as maintainer/test_ledger.py does. The
expected values come from the ledger-tool spec of the change and the block The multi-choice entry
of the ledger tool of its interface sheet.

Assumptions of this file (the spec and the design leave them open; the code writer follows them):

- `ask --multi` takes `--option <letter>=<label>` and `--detail <letter>=<text>`, each repeated,
  and every other option of `ask` by its name. `--recommended` and `--predicted-answer` take
  letters with commas between them, or `none`.
- The entry holds `kind: multi`, `options` as the boxes in their order, `details` as a map of a
  letter to its text (a box with no detail holds null or no key), `recommended` and
  `predicted_answer` as lists of letters, and no `pros` and no `cons` (absent or null).
- A refusal exits 1, prints no Python traceback, and leaves questions.yaml and its hash file
  byte for byte the same. The tests read stdout and stderr together.
- The Inbox form holds one choice line per box, `- [ ] <label>` or `- [ ] <label> — <detail>`,
  then `- [ ] None of these`, as the block of the interface sheet shows. The tests do not read
  the join of the labels on the `Recommended:` line, which the interface sheet hides: they read
  which labels the line names.
- The chat form holds the line `**<LETTER>. <label>**` for each box, with the plain label and
  nothing more on it (fix round 1, finding F12: no mark of the recommendation on a box). One line
  holds the word `Recommendation` and names the recommended letters in capitals. The box
  `None of these` stands on one line before the last, with no letter. The last line that is not
  empty asks for the letters, and holds the words `letter` and `none`.
- An answer with no why holds `why: null` or no key `why`.
- `check` prints a warning as a line that starts with `warning:`.

Slice S2 (a card goes through the Inbox round). Its tests put the fake
maintainer/fixtures/plannotator_fake/plannotator first on the PATH, with the helpers of
maintainer/test_ledger_inbox.py, and pick a read mode `multi-...` of the fake (see the docstring of
the fake). Assumptions of these tests:

- The fake gives the question of the card the choices of the three boxes and then `None of these`,
  and returns the ticked labels in `answer.selected`, in the order of the choices, as
  evidence/01-multi-answer-shape/questions.json shows. An answer in words holds them in
  `answer.other`, as on a single-pick question; the evidence holds no such case.
- `pull` settles a card with `answer.by` owner and `answer.at` the `picked_at` of the question, as
  for a question, and exits 0 when it settled the card.
- A card that stays open because it was skipped or not sent gives exit 0, as a skipped question
  does. A card with `None of these` ticked together with a box gives exit 1, and the output names
  its id and holds the word `contradict` (as in "contradicts itself").
- A ticked label that names no box refuses the whole pull, also when a box is ticked beside it:
  the ledger and its hash file stay byte for byte the same.

Slice S3 (a card in the decisions file, checked and asked again). Its tests read `decisions.md`
with the helpers of DecisionsFileCase of maintainer/test_ledger.py. Assumptions of these tests:

- A card of the scope architecture stands in the section `## Architecture design`, with a row in
  the table of that section and a block under the `###` title of its question, as a question does.
- The `**Why:**` line of a card settled with no note holds the words `no note`, and not the reason
  of the entry: the owner gave no why, and no why is taken from the recommendation.
- The list of the boxes not picked follows the line `**Not picked:**`, one `- ` line per box, as
  the list under `**Not chosen:**` of a question does. The block of a card holds no
  `**Not chosen:**` line.
- A ledger that holds a letter that the tool refuses to write is made by a hand edit of the YAML,
  with a new hash file, as maintainer/test_ledger.py makes such ledgers.
- A refused `replace` on a card leaves questions.yaml, its hash file and `decisions.md` byte for
  byte the same.

Fix round 1 after verify (findings F14, F15, F16). Assumptions of these tests:

- `pull --leads-to <id>=<value>` that settles the entry exits 0, as a pull that settles exits 0.
- A pull that leaves the named entry open prints a line that names its id and holds the words
  `not settled` (or `not settle`, as in "did not settle"). The tests do not read its exit code,
  which the spec does not give.
- A refused `pull --leads-to` exits 1, prints no traceback, names the id or the value, and leaves
  questions.yaml and its hash file byte for byte the same; the sent card stays open.
- A refused detail names the box of a detail given twice by its letter, and a detail for a letter
  that is no box by the item as it was given (`d=<text>`).

Fix round 2 after verify (finding F34). Assumptions of these tests:

- "Names the item" of a leads-to with no value means the output holds the item as it was given:
  `q1` for `--leads-to q1`, and `q1=` for `--leads-to q1=`.
- "Reads no thread" is read from the log of the fake: the refused pull logs no call `read_thread`.
- The tests pull a sent card that the owner answered (read mode `multi-two`), so a pull that does
  not refuse settles it, and "no entry is changed" shows as a card that is still open.
"""

import hashlib
import json
import re
import unittest

import yaml

from maintainer import test_ledger as base
from maintainer import test_ledger_inbox as inbox

QUESTION = "Which of your Architecture design answers become a decision record?"
BACKGROUND = "Three answers of the owner settled the shape of the upload service. A record keeps the reason of each for later readers."
BOXES = {
    "a": "Retries live in the config",
    "b": "One queue per tenant",
    "c": "Uploads go through the gateway",
}
TWO_BOXES = {"a": BOXES["a"], "b": BOXES["b"]}
DETAIL = "passes all five tests"
REASON = "The first and the third pass all five tests."
OUTCOME = "Two decision records in docs/adr"
NOTE = "The queue is an operations choice, not a record."
WORDS = "Write one record that holds the retries and the gateway."
NONE_BOX = "None of these"
UNKNOWN_LABEL = "Retries live in the job"  # a ticked label of the fake that is no box
MESSAGE = "msg_01J8K2M3N4P5Q6R7S8T9V0W1X2"  # the message id of the fake send
KEY = "q-0f3a9c21"  # the question key of the fake send
CARD_CHOICE_LINES = [
    "- [ ] Retries live in the config — passes all five tests",
    "- [ ] One queue per tenant",
    "- [ ] Uploads go through the gateway",
    "- [ ] None of these",
]


class CardCase(base.DecisionCase):
    """Helpers for `ask --multi` and for the answer of a card."""

    def card(self, **over):
        defaults = dict(
            phase="idea", scope="architecture", question=QUESTION, option=BOXES,
            detail={"a": DETAIL}, recommended="a,c", reason=REASON,
            predicted_answer="a,c", predicted_outcome=OUTCOME,
            background=BACKGROUND, opened_by="idea", multi=True,
        )
        values = {**defaults, **over}
        details = values.pop("detail", None) or {}
        line = self.args("ask", values)
        for letter, text in details.items():
            line += ["--detail", "%s=%s" % (letter, text)]
        return self.tool(*line)

    def card_id(self, **over):
        code, out = self.card(**over)
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["kind"], "multi", out)
        return entry["id"]

    def pick(self, entry_id, **over):
        defaults = dict(id=entry_id, choice="a,c", by="owner")
        return self.tool(*self.args("answer", defaults, **over))

    def assert_refused_naming(self, code, out, *words):
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        for word in words:
            self.assertIn(word, out)

    def assert_names_letter_d(self, out):
        self.assertRegex(out, r"(?<![A-Za-z])d(?![A-Za-z])")

    def assert_open(self, entry_id):
        entry = next(e for e in self.entries() if e["id"] == entry_id)
        self.assertEqual(entry["status"], "open")
        self.assertIsNone(entry.get("answer"))

    @staticmethod
    def lines(out):
        return [line.rstrip() for line in out.splitlines() if line.strip()]

    def choice_lines(self, out):
        return [line for line in self.lines(out) if line.startswith("- [ ] ")]

    def recommended_lines(self, out):
        return [line for line in self.lines(out) if line.startswith("Recommended:")]


class TestACardIsAnEntryOfTheLedger(CardCase):
    def test_a_card_with_three_boxes_writes_one_open_entry_of_the_kind_multi(self):
        # Scenario: A card with three boxes
        # Fails when: ask --multi writes no entry of the kind multi, or its boxes, the detail, the recommended letters as a list or the time of the clock are wrong
        code, out = self.card()
        self.assertEqual(code, 0, out)
        entries = self.entries()
        self.assertEqual(len(entries), 1)
        entry = entries[0]
        self.assertEqual(entry["status"], "open")
        self.assertEqual(entry["kind"], "multi")
        self.assertEqual(list(entry["options"].items()), list(BOXES.items()))
        self.assertEqual(entry["details"]["a"], DETAIL)
        self.assertIsNone(entry["details"].get("b"))
        self.assertEqual(entry["recommended"], ["a", "c"])
        self.assertEqual(entry["predicted_answer"], ["a", "c"])
        self.assertEqual(entry["asked"], self.T_ASK)
        self.assertIsNone(entry.get("pros"))
        self.assertIsNone(entry.get("cons"))
        self.assertIsNone(entry.get("answer"))

    def test_a_card_with_three_boxes_prints_the_question_and_the_three_labels(self):
        # Scenario: A card with three boxes
        # Fails when: the output of ask --multi lacks the question or a label of a box
        code, out = self.card()
        self.assertEqual(code, 0, out)
        for text in (QUESTION, *BOXES.values()):
            self.assertIn(text, out)

    def test_a_card_that_recommends_no_box_holds_an_empty_list(self):
        # Scenario: A card that recommends no box
        # Fails when: --recommended none is refused, or is stored as the word none or as null in place of an empty list
        code, out = self.card(option=TWO_BOXES, detail=None, recommended="none", predicted_answer="a")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entries()[-1]["recommended"], [])

    def test_a_card_with_no_background_is_refused_and_writes_nothing(self):
        # Scenario: A card with no background
        # Fails when: a card with no background is written, or the refusal does not name the background
        before = self.files()
        code, out = self.card(option=TWO_BOXES, detail=None, recommended="a", predicted_answer="a", background=None)
        self.assert_refused_naming(code, out)
        self.assertIn("background", out.lower())
        self.assertEqual(self.files(), before)


class TestAMalformedCardIsRefused(CardCase):
    def two_boxes(self, **over):
        values = dict(option=TWO_BOXES, detail=None, recommended="a", predicted_answer="a")
        values.update(over)
        return self.card(**values)

    def test_a_card_with_a_pro_is_refused_and_writes_nothing(self):
        # Scenario: A card with a pro
        # Fails when: ask --multi takes a --pro, or its refusal does not name --pro
        before = self.files()
        code, out = self.two_boxes(pro={"a": "The count changes with no release"})
        self.assert_refused_naming(code, out, "--pro")
        self.assertEqual(self.files(), before)

    def test_a_card_with_a_con_is_refused_and_writes_nothing(self):
        # Scenario: A card with a pro
        # Fails when: ask --multi takes a --con, or its refusal does not name --con
        before = self.files()
        code, out = self.two_boxes(con={"b": "Each tenant needs its own queue"})
        self.assert_refused_naming(code, out, "--con")
        self.assertEqual(self.files(), before)

    def test_a_box_named_none_of_these_is_refused_and_writes_nothing(self):
        # Scenario: A box named None of these
        # Fails when: a box with the label None of these is written, or the refusal does not name the label
        before = self.files()
        code, out = self.two_boxes(option={"a": BOXES["a"], "b": NONE_BOX})
        self.assert_refused_naming(code, out, NONE_BOX)
        self.assertEqual(self.files(), before)

    def test_a_box_named_none_of_these_in_small_letters_is_refused(self):
        # Scenario: A box named None of these
        # Fails when: the label none of these in another letter case is taken as a box
        before = self.files()
        code, out = self.two_boxes(option={"a": BOXES["a"], "b": "none of these"})
        self.assert_refused_naming(code, out)
        self.assertIn("none of these", out.lower())
        self.assertEqual(self.files(), before)

    def test_two_boxes_with_one_label_are_refused_and_write_nothing(self):
        # Scenario: Two boxes with one label
        # Fails when: two boxes with the same label are written, or the refusal does not name the label
        before = self.files()
        code, out = self.two_boxes(option={"a": BOXES["b"], "b": BOXES["b"]})
        self.assert_refused_naming(code, out, BOXES["b"])
        self.assertEqual(self.files(), before)

    def test_a_label_that_holds_the_dash_of_the_detail_is_refused_and_writes_nothing(self):
        # Scenario: A label that holds the dash of the detail
        # Fails when: a label that holds a dash with a space on each side is written, or the refusal does not name the label
        label = "Retries — with backoff"
        before = self.files()
        code, out = self.two_boxes(option={"a": label, "b": BOXES["b"]})
        self.assert_refused_naming(code, out, label)
        self.assertEqual(self.files(), before)

    def test_a_label_that_holds_a_dash_with_no_spaces_is_taken(self):
        # Scenario: A label that holds the dash of the detail
        # Fails when: a dash with no space on each side of it is refused as the dash of the detail
        label = "Retries—backoff"
        code, out = self.two_boxes(option={"a": label, "b": BOXES["b"]})
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entries()[-1]["options"]["a"], label)

    def test_a_recommended_letter_that_names_no_box_is_refused_and_writes_nothing(self):
        # Scenario: A recommended letter that names no box
        # Fails when: --recommended a,d on the boxes a and b is written, or the refusal does not name the letter d
        before = self.files()
        code, out = self.two_boxes(recommended="a,d")
        self.assert_refused_naming(code, out)
        self.assert_names_letter_d(out)
        self.assertEqual(self.files(), before)

    def test_a_predicted_letter_that_names_no_box_is_refused_and_writes_nothing(self):
        # Scenario: A recommended letter that names no box
        # Fails when: --predicted-answer a,d on the boxes a and b is written, or the refusal does not name the letter d
        before = self.files()
        code, out = self.two_boxes(predicted_answer="a,d")
        self.assert_refused_naming(code, out)
        self.assert_names_letter_d(out)
        self.assertEqual(self.files(), before)


class TestTheInboxFormOfACard(CardCase):
    def test_a_card_that_recommends_none_names_the_box_for_none(self):
        # Scenario: A card that recommends none names the box for none
        # Fails when: the block of a card that recommends no box lacks the last box None of these, or its Recommended line is not Recommended: None of these
        code, out = self.card(option=TWO_BOXES, detail=None, recommended="none", predicted_answer="a", format="inbox")
        self.assertEqual(code, 0, out)
        choices = self.choice_lines(out)
        self.assertEqual(len(choices), 3, out)
        self.assertEqual(choices[-1], "- [ ] " + NONE_BOX)
        self.assertEqual(self.recommended_lines(out), ["Recommended: " + NONE_BOX])

    def test_the_inbox_form_is_one_question_multi_block(self):
        # Scenario: The Inbox form of a card
        # Fails when: ask --multi --format inbox prints no :::question-multi block, more than one block, or a plain :::question block
        code, out = self.card(format="inbox")
        self.assertEqual(code, 0, out)
        lines = self.lines(out)
        self.assertEqual(lines[0], ":::question-multi")
        self.assertEqual(lines[-1], ":::")
        self.assertEqual([line for line in lines if line.startswith(":::question")], [":::question-multi"])
        self.assertIn(QUESTION, lines)
        self.assertIn(BACKGROUND, lines)

    def test_the_inbox_form_holds_four_plain_choice_lines_with_the_detail_after_the_label(self):
        # Scenario: The Inbox form of a card
        # Fails when: a choice line holds a mark of the recommendation, the detail does not stand after its label, a box is out of order, or the last box is not None of these
        code, out = self.card(format="inbox")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.choice_lines(out), [
            "- [ ] Retries live in the config — passes all five tests",
            "- [ ] One queue per tenant",
            "- [ ] Uploads go through the gateway",
            "- [ ] None of these",
        ])

    def test_the_inbox_form_names_the_first_and_the_third_label_on_one_recommended_line(self):
        # Scenario: The Inbox form of a card
        # Fails when: the block holds no Recommended line or two, or the line does not name the first and the third label, or names the second
        code, out = self.card(format="inbox")
        self.assertEqual(code, 0, out)
        recommended = self.recommended_lines(out)
        self.assertEqual(len(recommended), 1, out)
        self.assertIn(BOXES["a"], recommended[0])
        self.assertIn(BOXES["c"], recommended[0])
        self.assertNotIn(BOXES["b"], recommended[0])
        self.assertNotIn(NONE_BOX, recommended[0])

    def test_the_inbox_form_holds_no_pros_and_no_cons_line(self):
        # Scenario: The Inbox form of a card
        # Fails when: the block of a card holds a Pros: or a Cons: line
        code, out = self.card(format="inbox")
        self.assertEqual(code, 0, out)
        self.assertEqual([line for line in self.lines(out) if line.startswith(("Pros:", "Cons:"))], [])

    def test_the_inbox_form_holds_the_why_and_the_stakes_lines(self):
        # Scenario: The Inbox form of a card
        # Fails when: the block lacks the Why line with the reason, or the Stakes, Stopped and Holds up lines of the entry
        code, out = self.card(
            format="inbox", stakes="Program design waits for this card",
            stopped="The next level", holds_up="The plan of the slices",
        )
        self.assertEqual(code, 0, out)
        lines = self.lines(out)
        for line in ("Why: " + REASON, "Stakes: Program design waits for this card",
                     "Stopped: The next level", "Holds up: The plan of the slices"):
            self.assertIn(line, lines)


class TestTheChatFormOfACard(CardCase):
    def line_of(self, lines, text):
        found = [i for i, line in enumerate(lines) if text in line]
        self.assertEqual(len(found), 1, (text, lines))
        return found[0]

    def test_the_chat_form_lists_the_boxes_with_their_letters_and_plain_labels(self):
        # Scenario: The chat form of a card
        # Fails when: a box lacks its letter, a box is out of order, or the line of a box holds a mark of the recommendation beside its plain label
        code, out = self.card(detail=None)
        self.assertEqual(code, 0, out)
        lines = self.lines(out)
        a, b, c = (self.line_of(lines, "**%s. %s" % (letter.upper(), BOXES[letter])) for letter in "abc")
        self.assertLess(a, b)
        self.assertLess(b, c)
        for at, letter in zip((a, b, c), "abc"):
            self.assertEqual(lines[at], "**%s. %s**" % (letter.upper(), BOXES[letter]), lines)
            self.assertNotIn("recommend", lines[at].lower())

    def test_the_chat_form_names_a_and_c_on_one_recommendation_line(self):
        # Scenario: The chat form of a card
        # Fails when: the chat form holds no recommendation line or two, or its recommendation line does not name the letters A and C, or names B
        code, out = self.card(detail=None)
        self.assertEqual(code, 0, out)
        found = [line for line in self.lines(out) if "recommendation" in line.lower()]
        self.assertEqual(len(found), 1, out)
        self.assertRegex(found[0], r"(?<![A-Za-z])A(?![A-Za-z])")
        self.assertRegex(found[0], r"(?<![A-Za-z])C(?![A-Za-z])")
        self.assertNotRegex(found[0], r"(?<![A-Za-z])B(?![A-Za-z])")

    def test_the_chat_form_puts_the_box_for_none_last_with_no_letter(self):
        # Scenario: The chat form of a card
        # Fails when: the chat form lacks the box None of these after the last box, gives it a letter, or marks it as recommended
        code, out = self.card(detail=None)
        self.assertEqual(code, 0, out)
        lines = self.lines(out)
        c = self.line_of(lines, "**C. " + BOXES["c"])
        none = self.line_of(lines[:-1], NONE_BOX)
        self.assertGreater(none, c)
        self.assertNotIn("**D.", out)
        self.assertNotIn("(recommended)", lines[none])

    def test_the_chat_form_ends_with_a_line_that_asks_for_the_letters_or_none(self):
        # Scenario: The chat form of a card
        # Fails when: the last line of the chat form does not ask for the letters of the boxes to tick, or for none
        code, out = self.card(detail=None)
        self.assertEqual(code, 0, out)
        last = self.lines(out)[-1].lower()
        self.assertIn("letter", last)
        self.assertIn("none", last)


class TestACardIsSettledWithItsPicks(CardCase):
    def test_two_boxes_are_picked_with_a_note(self):
        # Scenario: Two boxes are picked
        # Fails when: answer --choice a,c settles no card, or its answer does not hold the letters a and c as a list, the note as the why and the time
        entry_id = self.card_id()
        self.now = self.T_ANSWER
        code, out = self.pick(entry_id, choice="a,c", why=NOTE)
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled")
        answer = entry["answer"]
        self.assertEqual(answer["choice"], ["a", "c"])
        self.assertEqual(answer["why"], NOTE)
        self.assertEqual(answer["by"], "owner")
        self.assertEqual(answer["at"], self.T_ANSWER)

    def test_no_box_is_picked(self):
        # Scenario: No box is picked
        # Fails when: answer --choice none is refused, or its answer holds the word none or null in place of an empty list
        entry_id = self.card_id()
        code, out = self.pick(entry_id, choice="none")
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["answer"]["choice"], [])

    def test_a_pick_against_the_recommendation_with_no_why_is_settled_with_no_why(self):
        # Scenario: A pick with no why
        # Fails when: an owner pick on a card that departs from the recommendation is refused for a missing why, or gets a why that the owner did not give
        entry_id = self.card_id(option=TWO_BOXES, detail=None, recommended="a", predicted_answer="a")
        code, out = self.pick(entry_id, choice="b")
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["answer"]["choice"], ["b"])
        self.assertIsNone(entry["answer"].get("why"))

    def test_a_picked_letter_that_names_no_box_is_refused_and_the_card_stays_open(self):
        # Scenario: A picked letter that names no box
        # Fails when: answer --choice a,d on a card with the boxes a and b settles it, or the refusal does not name the letter d
        entry_id = self.card_id(option=TWO_BOXES, detail=None, recommended="a", predicted_answer="a")
        before = self.files()
        code, out = self.pick(entry_id, choice="a,d")
        self.assert_refused_naming(code, out)
        self.assert_names_letter_d(out)
        self.assertEqual(self.files(), before)
        self.assert_open(entry_id)

    def test_none_together_with_a_letter_is_refused_and_the_card_stays_open(self):
        # Scenario: A picked letter that names no box
        # Fails when: answer --choice none,a settles a card, as none and a box at once
        entry_id = self.card_id(option=TWO_BOXES, detail=None, recommended="a", predicted_answer="a")
        before = self.files()
        code, out = self.pick(entry_id, choice="none,a")
        self.assert_refused_naming(code, out)
        self.assertEqual(self.files(), before)
        self.assert_open(entry_id)

    def test_a_card_answered_by_the_agent_is_refused_and_stays_open(self):
        # Scenario: A card answered by the agent
        # Fails when: answer --by agent settles a card
        entry_id = self.card_id()
        before = self.files()
        code, out = self.pick(entry_id, choice="a", by="agent")
        self.assert_refused_naming(code, out)
        self.assertEqual(self.files(), before)
        self.assert_open(entry_id)

    def test_a_card_answered_by_a_rule_is_refused_and_stays_open(self):
        # Scenario: A card answered by the agent
        # Fails when: answer --by rule settles a card
        entry_id = self.card_id()
        before = self.files()
        code, out = self.pick(entry_id, choice="a", by="rule", rule="AGENTS.md")
        self.assert_refused_naming(code, out)
        self.assertEqual(self.files(), before)
        self.assert_open(entry_id)

    def test_a_delegated_answer_settles_a_card(self):
        # Scenario: A card answered by the agent
        # Fails when: answer --by delegated on a card is refused along with the agent and the rule
        entry_id = self.card_id()
        code, out = self.pick(entry_id, choice="a", by="delegated")
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["answer"]["by"], "delegated")
        self.assertEqual(entry["answer"]["choice"], ["a"])

    def test_the_owner_answers_a_card_in_words(self):
        # Scenario: The owner answers a card in words
        # Fails when: answer --choice other --text on a card is refused, or its answer lacks the choice other or the words
        entry_id = self.card_id()
        code, out = self.pick(entry_id, choice="other", text=WORDS)
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["answer"]["choice"], "other")
        self.assertEqual(entry["answer"]["text"], WORDS)

    def test_other_with_no_words_is_refused_and_the_card_stays_open(self):
        # Scenario: The owner answers a card in words
        # Fails when: answer --choice other with no --text settles a card
        entry_id = self.card_id()
        before = self.files()
        code, out = self.pick(entry_id, choice="other")
        self.assert_refused_naming(code, out)
        self.assertEqual(self.files(), before)
        self.assert_open(entry_id)


class TestTheCheckReadsACard(CardCase):
    def test_a_sound_card_passes_the_check_with_no_warning(self):
        # Scenario: A sound card passes the check
        # Fails when: check fails on an entry of the kind multi, or warns that the owner answer of a card holds no why
        entry_id = self.card_id()
        code, out = self.pick(entry_id, choice="a,c")
        self.assertEqual(code, 0, out)
        code, out = self.check()
        self.assertEqual(code, 0, out)
        warnings = [line for line in self.lines(out) if line.lower().startswith("warning")]
        self.assertEqual([line for line in warnings if re.search(r"\b%s\b" % re.escape(entry_id), line)], [])


class TestDoneWhen(CardCase):
    def test_a_card_is_written_printed_answered_and_checked(self):
        # Done when of slice S1: ask --multi --format inbox, answer --choice a,c --by owner, check.
        # Scenario: A sound card passes the check
        # Fails when: ask --multi --format inbox writes no open entry of the kind multi or no block whose last box is None of these, answer --choice a,c --by owner does not settle it with no why, or check does not exit 0
        code, out = self.card(format="inbox")
        self.assertEqual(code, 0, out)
        entries = self.entries()
        self.assertEqual(len(entries), 1)
        self.assertEqual((entries[0]["kind"], entries[0]["status"]), ("multi", "open"))
        self.assertEqual(self.lines(out)[0], ":::question-multi")
        self.assertEqual(self.choice_lines(out)[-1], "- [ ] " + NONE_BOX)
        code, out = self.pick(entries[0]["id"], choice="a,c")
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled")
        self.assertEqual(entry["answer"]["choice"], ["a", "c"])
        self.assertIsNone(entry["answer"].get("why"))
        code, out = self.check()
        self.assertEqual(code, 0, out)


class CardRoundCase(CardCase, inbox.RoundCase):
    """Helpers of the Inbox round of a card (slice S2): the fake first on the PATH, with the boxes as its labels."""

    def use_fake(self, mode="ok", read="unanswered"):
        super().use_fake(mode, read)
        self.extra["FAKE_PLANNOTATOR_PROMPT"] = QUESTION
        self.extra["FAKE_PLANNOTATOR_LABELS"] = json.dumps(list(BOXES.values()))

    def sent_card(self, read, **over):
        """Send a card of three boxes, recommended a and c, to the fake Inbox; the clock moves on after."""
        self.use_fake("ok", read)
        code, out = self.card(via="inbox", **over)
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["kind"], "multi", out)
        self.assertEqual(entry["asked_in"]["via"], "inbox", out)
        self.now = self.T_ANSWER
        return entry["id"]

    def card_choice_lines(self, block):
        return [line for line in block if line.startswith("- [ ] ")]


class TestTheCardsOfARoundHoldACard(CardRoundCase):
    def test_a_round_of_a_question_and_a_card_gives_a_question_block_and_a_question_multi_block(self):
        # Scenario: The cards of a round hold a multi-choice card
        # Fails when: cards leaves out the block of an open card, prints a card as a plain :::question block, puts the blocks out of the order of the entries, or changes the ledger
        self.use_fake()
        code, out = self.ask_second()
        self.assertEqual(code, 0, out)
        code, out = self.card()
        self.assertEqual(code, 0, out)
        before = self.files()
        code, out = self.cards()
        self.assertEqual(code, 0, out)
        blocks = self.blocks(out)
        self.assertEqual([block[0] for block in blocks], [":::question", ":::question-multi"], out)
        self.assertIn(self.SECOND, blocks[0])
        self.assertIn(QUESTION, blocks[1])
        self.assertEqual(self.card_choice_lines(blocks[1]), CARD_CHOICE_LINES)
        self.assertEqual(self.files(), before, "cards changes no file")
        self.assertEqual(self.calls(), [], "cards makes no call to plannotator")

    def test_a_card_that_is_sent_to_the_inbox_has_no_block(self):
        # Scenario: The cards of a round hold a multi-choice card
        # Fails when: cards prints the block of a card that was already sent to the Inbox
        self.sent_card("unanswered")
        code, out = self.ask_second()
        self.assertEqual(code, 0, out)
        code, out = self.cards()
        self.assertEqual(code, 0, out)
        blocks = self.blocks(out)
        self.assertEqual([block[0] for block in blocks], [":::question"], out)
        self.assertNotIn(QUESTION, out)


class TestACardGoesToTheInbox(CardRoundCase):
    def test_the_send_holds_one_question_multi_block_with_the_boxes_and_the_box_for_none(self):
        # Scenario: A card goes to the Inbox
        # Fails when: the send of ask --multi --via inbox holds no :::question-multi block, two blocks, a plain :::question block, or lacks a box of the entry or the box None of these
        self.sent_card("unanswered")
        sends = self.sends()
        self.assertEqual(len(sends), 1, sends)
        payload = sends[0]["payload"]
        self.assertIsInstance(payload, dict, "the send JSON must parse")
        blocks = self.blocks(payload["body"])
        self.assertEqual([block[0] for block in blocks], [":::question-multi"], payload["body"])
        self.assertIn(QUESTION, blocks[0])
        self.assertEqual(self.card_choice_lines(blocks[0]), CARD_CHOICE_LINES)

    def test_the_card_is_in_the_ledger_when_the_send_happens(self):
        # Scenario: A card goes to the Inbox
        # Fails when: ask --multi --via inbox sends the card before its entry is written to the ledger
        self.sent_card("unanswered")
        sends = self.sends()
        self.assertEqual(len(sends), 1, sends)
        self.assertIn(QUESTION, sends[0]["ledger"])

    def test_the_sent_card_holds_asked_in_with_via_inbox_the_message_and_the_key(self):
        # Scenario: A card goes to the Inbox
        # Fails when: the sent card does not hold asked_in with via inbox, the message id and the key of the send, or is no longer open
        self.sent_card("unanswered")
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "open")
        self.assertEqual(entry["asked_in"], {"via": "inbox", "message": MESSAGE, "key": KEY})
        self.assertEqual(self.check()[0], 0)


class TestAPullReadsThePicksOfACard(CardRoundCase):
    def test_two_boxes_ticked_with_a_note_settle_the_card_with_a_and_c_the_note_and_the_time_of_plannotator(self):
        # Scenario: Two boxes ticked in the Inbox
        # Fails when: pull settles the card with only the first ticked label, with no letter list, without the note as the why, or at the time of the clock in place of the time of Plannotator
        entry_id = self.sent_card("multi-two-note")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertIn(entry_id, out)
        self.assert_settled_by_pull(entry_id, ["a", "c"], NOTE)

    def test_only_the_box_for_none_ticked_settles_the_card_with_no_letter(self):
        # Scenario: The box for none ticked
        # Fails when: pull refuses the label None of these as a label of no box, or settles the card with a letter, the word none or null in place of an empty list
        entry_id = self.sent_card("multi-none")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assert_settled_by_pull(entry_id, [], None)

    def test_a_box_that_the_card_does_not_recommend_ticked_with_no_note_is_settled_with_no_why(self):
        # Scenario: Picks with no note
        # Fails when: pull keeps a card open, or lists it as needing a why, when the owner ticked a box that the card does not recommend and wrote no note
        entry_id = self.sent_card("multi-one")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertNotIn("why", out.lower())
        self.assert_settled_by_pull(entry_id, ["b"], None)

    def test_the_recommended_boxes_ticked_with_no_note_are_settled_with_no_why(self):
        # Scenario: Picks with no note
        # Fails when: pull gives a card whose recommended boxes were ticked with no note the marked why of the recommendation, or settles it with only the first ticked label
        entry_id = self.sent_card("multi-two")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertNotIn("why", out.lower())
        self.assert_settled_by_pull(entry_id, ["a", "c"], None)

    def test_a_card_answered_in_words_holds_the_choice_other_and_the_words(self):
        # Scenario: A card answered in words
        # Fails when: pull leaves a card answered in words open, or settles it without the choice other or without the words
        entry_id = self.sent_card("multi-other")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assert_settled_by_pull(entry_id, "other", None)
        self.assertEqual(self.entries()[-1]["answer"]["text"], WORDS)

    def test_a_pick_on_a_card_saved_and_not_sent_leaves_the_card_open(self):
        # Scenario: A pick on a card saved and not sent
        # Fails when: pull settles a card whose question has the state picked, before the owner sent the reply
        self.sent_card("multi-picked-unsent")
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.reads()), 1, "the pull must read the thread")
        self.assert_open_and_untouched(code, out, before)
        self.assertNotIn("settled", out)


class TestAPullLeavesAnUnclearCardOpen(CardRoundCase):
    def test_none_of_these_ticked_with_a_box_stays_open_is_listed_as_contradicting_itself_and_exits_1(self):
        # Scenario: The box for none ticked with another box
        # Fails when: pull settles a card on which None of these and a box are both ticked, exits 0 on it, or does not list it as a pick that contradicts itself
        entry_id = self.sent_card("multi-none-and-box")
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertIn(entry_id, out)
        self.assertIn("contradict", out.lower())
        self.assert_open_and_untouched(code, out, before)

    def test_a_card_that_is_skipped_stays_open(self):
        # Scenario: A card that is skipped
        # Fails when: pull settles a card whose answer holds no ticked label, no words and no note, as none or as any other pick
        self.sent_card("multi-skipped")
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.reads()), 1, "the pull must read the thread")
        self.assert_open_and_untouched(code, out, before)

    def test_a_ticked_label_that_names_no_box_exits_1_names_the_label_and_changes_no_entry(self):
        # Scenario: A ticked label that names no box
        # Fails when: pull settles a card on a ticked label that is no box of the entry, exits 0, or does not name the label
        self.sent_card("multi-unknown")
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertIn(UNKNOWN_LABEL, out)
        self.assert_open_and_untouched(code, out, before)

    def test_a_box_ticked_beside_a_label_that_names_no_box_exits_1_and_changes_no_entry(self):
        # Scenario: A ticked label that names no box
        # Fails when: pull settles a card on its known ticked label and drops a ticked label beside it that is no box of the entry
        self.sent_card("multi-box-and-unknown")
        before = self.files()
        code, out = self.pull()
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertIn(UNKNOWN_LABEL, out)
        self.assert_open_and_untouched(code, out, before)


class TestTheInboxRoundOfACardDoneWhen(CardRoundCase):
    def test_a_card_is_sent_settled_with_two_letters_settled_with_none_and_left_open_on_none_with_a_box(self):
        # Done when of slice S2: ask --multi --via inbox sends one :::question-multi block; pull settles with two letters, with no letter for None of these alone, and leaves open with exit 1 for None of these with a box.
        # Scenario: Two boxes ticked in the Inbox
        # Fails when: the send holds no single :::question-multi block, or pull does not settle the card with a and c, does not settle a card with only None of these with an empty list, or settles a card with None of these and a box or exits 0 on it
        first = self.sent_card("multi-two-note")
        sends = self.sends()
        self.assertEqual(len(sends), 1, sends)
        self.assertEqual([block[0] for block in self.blocks(sends[0]["payload"]["body"])], [":::question-multi"])
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        second = self.sent_card("multi-none")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        third = self.sent_card("multi-none-and-box")
        code, out = self.pull()
        self.assertEqual(code, 1, out)
        by_id = {entry["id"]: entry for entry in self.entries()}
        self.assertEqual((by_id[first]["status"], by_id[first]["answer"]["choice"]), ("settled", ["a", "c"]))
        self.assertEqual((by_id[second]["status"], by_id[second]["answer"]["choice"]), ("settled", []))
        self.assertEqual(by_id[third]["status"], "open")
        self.assertIsNone(by_id[third].get("answer"))


ARCHITECTURE = "## Architecture design"
NEW_BOXES = {"a": BOXES["a"], "b": "Uploads go through the edge proxy"}
NEW_NOTE = "The edge proxy replaced the gateway."


class CardDecisionsCase(CardCase, base.DecisionsFileCase):
    """Helpers of slice S3: a settled card in `decisions.md`, the check of a hand-edited card, and replace."""

    def settled_card(self, choice="a,c", why=NOTE, **over):
        entry_id = self.card_id(**over)
        self.now = self.T_ANSWER
        code, out = self.pick(entry_id, choice=choice, why=why)
        self.assertEqual(code, 0, out)
        return entry_id

    def row_of(self, lines, question):
        """The cells of the one row of the table of a level that names `question`."""
        rows = [r for r in self.table(lines)[1:] if question in r[0]]
        self.assertEqual(len(rows), 1, "\n".join(lines))
        return rows[0]

    def not_picked(self, block):
        """The items of the list under the `**Not picked:**` line."""
        starts = [i for i, l in enumerate(block) if l.lstrip().startswith("**Not picked:**")]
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

    def set_picks(self, entry_id, letters):
        """Write the picked letters of a settled card by hand, and a hash that matches the file."""
        data = yaml.safe_load(self.ledger.read_text(encoding="utf-8"))
        entry = next(e for e in data["entries"] if e["id"] == entry_id)
        entry["answer"]["choice"] = list(letters)
        self.ledger.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True), encoding="utf-8")
        self.hash_file.write_text(hashlib.sha256(self.ledger.read_bytes()).hexdigest() + "\n")

    def replace_card(self, entry_id, **over):
        defaults = dict(
            id=entry_id, phase="build", scope="architecture", question=QUESTION, option=BOXES,
            recommended="a", reason=REASON, choice="a", by="owner", why=NOTE,
        )
        return self.tool(*self.args("replace", defaults, **over))

    def all_files(self):
        return self.files() + (self.decisions_file.read_bytes(),)

    def lines_naming(self, out, entry_id):
        return [l for l in out.splitlines() if re.search(r"(?<!\w)%s(?!\w)" % re.escape(entry_id), l)]


class TestTheDecisionsFileShowsACard(CardDecisionsCase):
    def test_a_card_with_two_picks_shows_them_in_its_row_its_quote_its_why_and_the_second_box_under_not_picked(self):
        # Scenario: A card with two picks in the decisions file
        # Fails when: decisions prints a card settled with the first and the third box with a row that lacks a picked label or names the second, with no quoted line of the two picked labels, with the note off the Why line, or with no Not picked list that holds the second label alone
        self.settled_card(choice="a,c", why=NOTE)
        text = self.printed()
        section = self.section(text, ARCHITECTURE)
        row = self.row_of(section, QUESTION)
        self.assertIn(BOXES["a"], row[1])
        self.assertIn(BOXES["c"], row[1])
        self.assertNotIn(BOXES["b"], row[1])
        self.assertEqual(row[-1], "owner")
        block = self.block(section, QUESTION)
        quoted = [l for l in self.quoted(block) if BOXES["a"] in l and BOXES["c"] in l]
        self.assertEqual(len(quoted), 1, "\n".join(block))
        self.assertNotIn(BOXES["b"], quoted[0])
        self.assertTrue(any(NOTE in l for l in self.why_lines(block)), "\n".join(block))
        items = self.not_picked(block)
        self.assertEqual(len(items), 1, items)
        self.assertIn(BOXES["b"], items[0])
        self.assertFalse([l for l in block if l.lstrip().startswith("**Not chosen:**")], "\n".join(block))
        self.assertEqual(self.titles(self.section(text, "## Product design"), QUESTION), [])

    def test_a_card_with_no_pick_shows_none_of_these_no_note_and_each_box_under_not_picked(self):
        # Scenario: A card with no pick in the decisions file
        # Fails when: decisions prints a card settled with none and no note with a row that does not hold None of these, a Why line that does not say that the owner gave no note or that shows the reason of the entry, or a Not picked list that lacks a box
        self.settled_card(choice="none", why=None)
        section = self.section(self.printed(), ARCHITECTURE)
        self.assertEqual(self.row_of(section, QUESTION)[1], NONE_BOX)
        block = self.block(section, QUESTION)
        why = self.why_lines(block)
        self.assertEqual(len(why), 1, "\n".join(block))
        self.assertIn("no note", why[0].lower())
        self.assertNotIn(REASON, why[0])
        items = self.not_picked(block)
        self.assertEqual(len(items), 3, items)
        for label in BOXES.values():
            self.assertEqual(len([l for l in items if label in l]), 1, (label, items))


class TestACardIsAskedAgain(CardDecisionsCase):
    def test_a_card_asked_again_keeps_both_cards_and_the_decisions_file_shows_only_the_new_one(self):
        # Scenario: A card is asked again
        # Fails when: ask --multi --replaces writes no new card that replaces the settled card, changes the old card, or decisions prints the old card beside the new one or in its place
        old = self.settled_card(choice="a,c", why=NOTE)
        new = self.card_id(replaces=old, opened_by=None, option=NEW_BOXES, detail=None,
                           recommended="a", predicted_answer="a")
        code, out = self.pick(new, choice="a,b", why=NEW_NOTE)
        self.assertEqual(code, 0, out)
        cards = [e for e in self.entries() if e["kind"] == "multi"]
        self.assertEqual([e["id"] for e in cards], [old, new])
        self.assertEqual(cards[1]["replaces"], old)
        self.assertEqual(cards[0]["answer"]["choice"], ["a", "c"])
        self.assertEqual(cards[0]["answer"]["why"], NOTE)
        text = self.printed()
        section = self.section(text, ARCHITECTURE)
        self.assertEqual(len(self.titles(section, QUESTION)), 1, text)
        block = self.block(section, QUESTION)
        self.assertTrue(any(NEW_BOXES["b"] in l for l in self.quoted(block)), "\n".join(block))
        self.assertIn(NEW_NOTE, text)
        for gone in (NOTE, BOXES["b"], BOXES["c"]):
            self.assertNotIn(gone, text)


class TestReplaceRefusesACard(CardDecisionsCase):
    def test_replace_on_a_settled_card_exits_1_names_ask_multi_replaces_and_changes_no_file(self):
        # Scenario: The command replace on a card
        # Fails when: replace on a settled card writes a new entry or marks the card replaced, exits with another code than 1, or does not name ask --multi --replaces
        entry_id = self.settled_card()
        self.assertEqual(self.decisions()[0], 0)
        before = self.all_files()
        code, out = self.replace_card(entry_id)
        self.assert_refused_naming(code, out, "ask --multi --replaces")
        self.assertEqual(self.all_files(), before)

    def test_replace_on_a_card_with_no_answer_for_the_new_entry_is_refused_too(self):
        # Scenario: The command replace on a card
        # Fails when: replace on a settled card in the phase idea, with both predictions and no choice, writes an open entry that replaces the card
        entry_id = self.settled_card()
        before = self.files()
        code, out = self.replace_card(entry_id, phase="idea", choice=None, by=None, why=None,
                                      predicted_answer="a", predicted_outcome=OUTCOME)
        self.assert_refused_naming(code, out, "ask --multi --replaces")
        self.assertEqual(self.files(), before)


class TestTheCheckReadsThePicksOfACard(CardDecisionsCase):
    def test_a_picked_letter_outside_the_boxes_fails_the_check_and_names_the_entry_and_the_letter(self):
        # Scenario: A picked letter outside the boxes fails the check
        # Fails when: check exits 0 on a card with the boxes a and b whose answer holds the letter d, or no line of its output names both the entry and the letter d
        entry_id = self.settled_card(option=TWO_BOXES, detail=None, recommended="a", predicted_answer="a",
                                     choice="a")
        self.set_picks(entry_id, ["a", "d"])
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertNotIn("Traceback", out)
        self.assertNotIn("changed outside the tool", out)
        lines = self.lines_naming(out, entry_id)
        self.assertTrue([l for l in lines if re.search(r"(?<![A-Za-z])d(?![A-Za-z])", l)], out)

    def test_picked_letters_that_are_each_a_box_pass_the_check(self):
        # Scenario: A picked letter outside the boxes fails the check
        # Fails when: check fails on a hand-edited card with the boxes a and b whose answer holds the letters a and b, each a box
        entry_id = self.settled_card(option=TWO_BOXES, detail=None, recommended="a", predicted_answer="a",
                                     choice="a")
        self.set_picks(entry_id, ["a", "b"])
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_a_card_answered_in_words_passes_the_check(self):
        # Scenario: A picked letter outside the boxes fails the check
        # Fails when: check fails on a card whose answer holds the choice other, as a choice that is no list of letters
        entry_id = self.card_id()
        code, out = self.pick(entry_id, choice="other", text=WORDS)
        self.assertEqual(code, 0, out)
        code, out = self.check()
        self.assertEqual(code, 0, out)


class TestTheDecisionsFileOfACardDoneWhen(CardDecisionsCase):
    def test_a_card_is_printed_with_its_picks_refused_by_replace_and_failed_by_check_on_a_letter_that_is_no_box(self):
        # Done when of slice S3: decisions prints the picked labels in the table of the level and the unticked boxes under Not picked; replace on a card exits 1 and names ask --multi --replaces; check exits 1 on a letter that is no box.
        # Scenario: A card with two picks in the decisions file
        # Fails when: decisions does not print the picked labels in the table of the level or the unticked box under Not picked, replace on a card does not exit 1 naming ask --multi --replaces, or check does not exit 1 on a picked letter that is no box
        entry_id = self.settled_card(choice="a,c", why=NOTE)
        section = self.section(self.printed(), ARCHITECTURE)
        row = self.row_of(section, QUESTION)
        self.assertIn(BOXES["a"], row[1])
        self.assertIn(BOXES["c"], row[1])
        items = self.not_picked(self.block(section, QUESTION))
        self.assertEqual(len(items), 1, items)
        self.assertIn(BOXES["b"], items[0])
        code, out = self.replace_card(entry_id)
        self.assert_refused_naming(code, out, "ask --multi --replaces")
        self.set_picks(entry_id, ["a", "d"])
        code, out = self.check()
        self.assertEqual(code, 1, out)


class LeadsToCase(CardRoundCase):
    """Helpers of fix round 1, finding F14: `pull --leads-to <id>=<value>` with the fake first on the PATH."""

    def pull_leading(self, *pairs):
        line = ["pull", "--run", str(self.run_dir)]
        for pair in pairs:
            line += ["--leads-to", pair]
        return self.tool(*line)

    def sent_question(self, read):
        """Send a plain question of two options, recommended a, to the fake Inbox; the clock moves on after."""
        inbox.InboxCase.use_fake(self, "ok", read)
        code, out = self.ask_inbox()
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual((entry["kind"], entry["asked_in"]["via"]), ("question", "inbox"), out)
        self.now = self.T_ANSWER
        return entry["id"]

    def entry(self, entry_id):
        return next(e for e in self.entries() if e["id"] == entry_id)

    def lines_naming(self, out, entry_id):
        return [l for l in out.splitlines() if re.search(r"(?<!\w)%s(?!\w)" % re.escape(entry_id), l)]


class TestAPullWritesWhatAnAnswerLedTo(LeadsToCase):
    def test_a_card_with_two_ticked_boxes_is_settled_and_holds_leads_to_adr(self):
        # Scenario: A card with a ticked box led to a decision record
        # Fails when: pull --leads-to q1=adr on a sent card with two ticked labels does not settle it with the two letters, or leaves its leads_to other than adr
        entry_id = self.sent_card("multi-two")
        code, out = self.pull_leading("%s=adr" % entry_id)
        self.assertEqual(code, 0, out)
        entry = self.entry(entry_id)
        self.assertEqual(entry["status"], "settled", out)
        self.assertEqual(entry["answer"]["choice"], ["a", "c"])
        self.assertEqual(entry["leads_to"], "adr")
        self.assertEqual(self.check()[0], 0)

    def test_a_card_with_a_ticked_box_can_lead_to_the_glossary(self):
        # Scenario: A card with a ticked box led to a decision record
        # Fails when: pull --leads-to <id>=glossary, the other value that a card takes, is refused or leaves leads_to other than glossary
        entry_id = self.sent_card("multi-one")
        code, out = self.pull_leading("%s=glossary" % entry_id)
        self.assertEqual(code, 0, out)
        entry = self.entry(entry_id)
        self.assertEqual((entry["status"], entry["answer"]["choice"]), ("settled", ["b"]), out)
        self.assertEqual(entry["leads_to"], "glossary")

    def test_a_question_with_a_picked_option_is_settled_and_holds_leads_to_rule(self):
        # Scenario: A question led to a rule
        # Fails when: pull --leads-to q1=rule on a sent question with a picked option does not settle it, or leaves its leads_to other than rule
        entry_id = self.sent_question("pick-b-note")
        code, out = self.pull_leading("%s=rule" % entry_id)
        self.assertEqual(code, 0, out)
        entry = self.entry(entry_id)
        self.assertEqual(entry["status"], "settled", out)
        self.assertEqual(entry["answer"]["choice"], "b")
        self.assertEqual(entry["leads_to"], "rule")
        self.assertEqual(self.check()[0], 0)

    def test_a_pull_with_no_leads_to_settles_a_card_with_leads_to_none(self):
        # Scenario: A pull with no leads-to
        # Guard: pull with no --leads-to keeps the leads_to that ask wrote, as it did before this round.
        # Fails when: pull with no --leads-to settles a card and writes a leads_to other than none onto it
        entry_id = self.sent_card("multi-two")
        code, out = self.pull()
        self.assertEqual(code, 0, out)
        entry = self.entry(entry_id)
        self.assertEqual(entry["status"], "settled", out)
        self.assertEqual(entry["leads_to"], "none")

    def test_a_leads_to_for_a_skipped_card_keeps_it_open_with_none_and_names_it(self):
        # Scenario: A leads-to for a card that stays open
        # Fails when: pull --leads-to q1=adr on a card that the owner skipped settles it, writes adr onto it, or prints no line that names q1 as not settled
        entry_id = self.sent_card("multi-skipped")
        code, out = self.pull_leading("%s=adr" % entry_id)
        self.assertNotIn("Traceback", out)
        entry = self.entry(entry_id)
        self.assertEqual(entry["status"], "open", out)
        self.assertIsNone(entry.get("answer"))
        self.assertEqual(entry["leads_to"], "none")
        named = self.lines_naming(out, entry_id)
        self.assertTrue([l for l in named if re.search(r"\bnot settle", l)], out)

    def test_a_leads_to_that_names_no_entry_exits_1_names_it_and_changes_no_entry(self):
        # Scenario: A leads-to that names no entry
        # Fails when: pull --leads-to q9=adr on a ledger with no entry q9 exits other than 1, does not name q9, or settles the sent card q1 all the same
        entry_id = self.sent_card("multi-two")
        self.assertNotEqual(entry_id, "q9")
        before = self.files()
        code, out = self.pull_leading("q9=adr")
        self.assert_refused_naming(code, out, "q9")
        self.assertEqual(self.files(), before)
        self.assert_open(entry_id)

    def test_a_leads_to_with_an_unknown_value_exits_1_names_the_value_and_changes_no_entry(self):
        # Scenario: A leads-to with an unknown value
        # Fails when: pull --leads-to q1=paper exits other than 1 (the usage error 2 of the parser included), does not name paper, or settles the card all the same
        entry_id = self.sent_card("multi-two")
        before = self.files()
        code, out = self.pull_leading("%s=paper" % entry_id)
        self.assert_refused_naming(code, out, "paper")
        self.assertEqual(self.files(), before)
        self.assert_open(entry_id)


class TestAMalformedLeadsToOfAPullIsRefused(LeadsToCase):
    """Fix round 2, finding F34: a `--leads-to` that is not `<id>=<value>`, or two for one id, is refused."""

    def assert_refused_before_any_read(self, entry_id, before, code, out, *words):
        self.assert_refused_naming(code, out, *words)
        self.assertEqual(self.reads(), [], "the refused pull read a thread")
        self.assertEqual(self.files(), before)
        self.assert_open(entry_id)

    def test_a_leads_to_with_no_equals_sign_exits_1_names_it_and_reads_no_thread(self):
        # Scenario: A leads-to with no value
        # Fails when: pull --leads-to q1 with no equals sign exits other than 1, does not name q1, reads a thread, or settles the answered card all the same
        entry_id = self.sent_card("multi-two")
        before = self.files()
        code, out = self.pull_leading(entry_id)
        self.assert_refused_before_any_read(entry_id, before, code, out, entry_id)

    def test_a_leads_to_with_an_empty_value_exits_1_names_it_and_reads_no_thread(self):
        # Scenario: A leads-to with no value
        # Fails when: pull --leads-to q1= with an empty value exits other than 1, does not name the item q1=, reads a thread, or settles the answered card all the same
        entry_id = self.sent_card("multi-two")
        before = self.files()
        code, out = self.pull_leading("%s=" % entry_id)
        self.assert_refused_before_any_read(entry_id, before, code, out, "%s=" % entry_id)

    def test_two_leads_to_for_one_entry_exit_1_name_it_and_read_no_thread(self):
        # Scenario: Two leads-to for one entry
        # Fails when: pull --leads-to q1=adr --leads-to q1=glossary exits other than 1, does not name q1, reads a thread, or settles the answered card with either value
        entry_id = self.sent_card("multi-two")
        before = self.files()
        code, out = self.pull_leading("%s=adr" % entry_id, "%s=glossary" % entry_id)
        self.assert_refused_before_any_read(entry_id, before, code, out, entry_id)


class MalformedDetailCase(CardCase):
    """Helpers of fix round 1, findings F15 and F16: a card of the boxes a and b, with raw `--detail` items."""

    def card_with_details(self, *items, **over):
        defaults = dict(
            phase="idea", scope="architecture", question=QUESTION, option=TWO_BOXES,
            recommended="a", reason=REASON, predicted_answer="a", predicted_outcome=OUTCOME,
            background=BACKGROUND, opened_by="idea", multi=True,
        )
        line = self.args("ask", defaults, **over)
        for item in items:
            line += ["--detail", item]
        return self.tool(*line)

    def assert_refused_and_unchanged(self, before, code, out, *words):
        self.assert_refused_naming(code, out, *words)
        self.assertEqual(self.files(), before)


class TestAMalformedDetailOrListOfLettersIsRefused(MalformedDetailCase):
    def test_a_detail_with_no_multi_is_refused_and_names_detail(self):
        # Scenario: A detail with no card
        # Fails when: ask with --detail a=text and no --multi writes a question, or its refusal does not name --detail
        before = self.files()
        code, out = self.ask(detail="a=passes all five tests")
        self.assert_refused_and_unchanged(before, code, out, "--detail")

    def test_a_detail_given_twice_for_a_box_is_refused_and_names_the_box(self):
        # Scenario: A detail given twice
        # Fails when: ask --multi with two --detail for the box b writes the card, keeping one of them, or the refusal does not name the box b
        before = self.files()
        code, out = self.card_with_details("b=first detail", "b=second detail")
        self.assert_refused_and_unchanged(before, code, out)
        self.assertRegex(out, r"(?<![A-Za-z])b(?![A-Za-z])")

    def test_a_detail_for_a_letter_that_is_no_box_is_refused_and_names_the_detail(self):
        # Scenario: A detail for a letter that is no box
        # Fails when: ask --multi with the boxes a and b and --detail d=text drops the detail and writes the card, or the refusal does not name the detail
        before = self.files()
        code, out = self.card_with_details("d=only for the edge proxy")
        self.assert_refused_and_unchanged(before, code, out, "d=only for the edge proxy")

    def test_a_detail_whose_text_holds_a_line_break_is_refused(self):
        # Scenario: A detail of two lines
        # Fails when: ask --multi writes a card whose detail holds a line break inside its text
        before = self.files()
        code, out = self.card_with_details("a=first line\nsecond line")
        self.assert_refused_and_unchanged(before, code, out)

    def test_a_detail_with_no_equals_sign_is_refused(self):
        # Scenario: A detail with no text
        # Fails when: ask --multi with --detail a, which holds no equals sign and no text, writes the card
        before = self.files()
        code, out = self.card_with_details("a")
        self.assert_refused_and_unchanged(before, code, out)

    def test_a_detail_with_an_empty_text_is_refused(self):
        # Scenario: A detail with no text
        # Fails when: ask --multi with --detail a= writes the card with an empty detail for the box a
        before = self.files()
        code, out = self.card_with_details("a=")
        self.assert_refused_and_unchanged(before, code, out)

    def test_none_beside_a_recommended_letter_is_refused_and_says_to_give_letters_or_none_alone(self):
        # Scenario: None beside a letter on a card that is asked
        # Fails when: ask --multi with --recommended none,a writes the card, or its refusal does not say to give letters, or none alone
        before = self.files()
        code, out = self.card_with_details(recommended="none,a")
        self.assert_refused_and_unchanged(before, code, out)
        self.assertIn("letters", out.lower())
        self.assertIn("none alone", out.lower())

    def test_none_after_a_predicted_letter_is_refused_and_says_to_give_letters_or_none_alone(self):
        # Scenario: None beside a letter on a card that is asked
        # Fails when: ask --multi with --predicted-answer a,none writes the card, or its refusal does not say to give none alone
        before = self.files()
        code, out = self.card_with_details(predicted_answer="a,none")
        self.assert_refused_and_unchanged(before, code, out)
        self.assertIn("none alone", out.lower())

    def test_an_empty_letter_between_two_commas_is_refused(self):
        # Scenario: An empty letter
        # Fails when: ask --multi with --predicted-answer a,,b drops the empty letter and writes the card with the letters a and b
        before = self.files()
        code, out = self.card_with_details(predicted_answer="a,,b")
        self.assert_refused_and_unchanged(before, code, out)

    def test_an_empty_letter_after_a_last_comma_is_refused(self):
        # Scenario: An empty letter
        # Fails when: ask --multi with --recommended a, and its comma at the end drops the empty letter and writes the card
        before = self.files()
        code, out = self.card_with_details(recommended="a,")
        self.assert_refused_and_unchanged(before, code, out)

    def test_a_recommended_letter_given_twice_counts_once(self):
        # Scenario: A letter given twice
        # Fails when: ask --multi with --recommended a,a stores the recommended letters as any list other than [a]
        code, out = self.card(detail=None, recommended="a,a")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.entries()[-1]["recommended"], ["a"])

    def test_a_picked_letter_given_twice_counts_once(self):
        # Scenario: A letter given twice
        # Fails when: answer --choice b,b --by owner on a card stores the picked letters as any list other than [b]
        entry_id = self.card_id(detail=None, recommended="a,a")
        code, out = self.pick(entry_id, choice="b,b")
        self.assertEqual(code, 0, out)
        entry = self.entries()[-1]
        self.assertEqual(entry["status"], "settled", out)
        self.assertEqual(entry["answer"]["choice"], ["b"])


if __name__ == "__main__":
    unittest.main()
