"""Tests of the multi-choice card on the context commands (slice S17 of context-reconcile).

The seam is The multi-choice card of the interface sheet of design.md: the command lines of
`context-record`, `context-print` and `context-inbox`, run as subprocesses on a scratch run folder,
with HOME in a temporary folder and no session variable of the caller. The reader runs on a scratch
copy of the Plannotator data fixture of change 2 (maintainer/fixtures/context/inbox/data), with the
lines of a card appended, as maintainer/test_context_inbox.py appends its overlays.

Expected values come from the delta specs context-record, context-print, context-inbox and
context-log of the change, and from the block The multi-choice card of the interface sheet. The
text is made up.

Assumptions:
- A card in a test of `answer`, `cards`, `decisions`, `check` and `read` is written into the log by
  hand, as a record of the envelope (as the CardsTest of maintainer/test_context_print.py writes its
  questions), so each test fails on the command it tests and not on `add question`. Its body is the
  form of the interface sheet: `kind` `multi`, `choice` items with `label` and `detail`,
  `recommended_picks` a list of labels; an answer holds `picks`, `note` and `quote`.
- `--recommended-picks` and `--predicted-picks` take one label each and are given once for each
  label, as every list field of `context-record add` is (REFERENCE.md, 2. Record types).
- The `Recommended:` line of a card names its labels in the form of #73: `A`, `A and B`,
  `A, B and C` (interface sheet), so the card that recommends Queue and Cache prints
  `Recommended: Queue and Cache`.
- The last line of the chat form of a card is the line of the interface sheet, word for word.
- The idempotency key of `cards` covers a card as it covers a question: the first 16 hex characters
  of the SHA-256 of the ids of the printed items, joined by newlines (REFERENCE.md, 5.2 cards).
- The `**Note:**` line of a decision of a question of one pick stands after a `**Why:**` line of the
  same block (the spec of "A decision with a note"); the print keeps its `**Why:**` line on a
  question of one pick, empty or not.
- A card line of the Inbox holds `kind` `multi`, `parsed.choices` with each box and then `None of
  these`, and an answer with `kind` `multi`, `selected` (the ticked labels) and `note`, as the
  evidence 01-multi-answer-shape of #73 records the question; the rest of the line is the form of
  the single-pick lines of the fixtures of change 2.
- "A status fault that names the card" holds the id of the card of the log in its `about`, or the
  id `<message id>/<key>` of the Inbox card in its body, as the fault of an unmatched card does.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTEXT = os.path.join(ROOT, "skills", "context")
RECORD = os.path.join(CONTEXT, "context-record.py")
# The four answers of a question, each no (writing-for-owner, task 1.6): a question written through
# `context-record add question` must answer the four tests.
FOUR_NO = ["--test", "new=no", "--test", "shape=no", "--test", "weight=no", "--test", "fork=no"]
PRINT = os.path.join(CONTEXT, "context-print.py")
INBOX = os.path.join(CONTEXT, "context-inbox.py")
DATA_FIXTURE = os.path.join(ROOT, "maintainer", "fixtures", "context", "inbox", "data")
MAIN_KEY = "wombat-repo-3f9a1c2b7d4e"
LINKED = "msg_01HXTESTLINKED00000000000"
FIXED_MTIME = 1_700_000_000

NONE_BOX = "None of these"
ASK = "Which parts take the load of the upload?"
BACKGROUND = "The upload of a sighting goes through three parts. Each one can take the load."
BOXES = ("Queue", "Gateway", "Cache")
DETAIL = "Holds each upload until a worker is free"
WHY = "The queue and the cache cut the load the most"
NOTE = "Tick these two, the gateway can wait."
CHAT_LAST = "Answer with the letters of the boxes to tick, or with none."

CARD_ID = "r-cardaaaaaaaa"
SINGLE_ID = "r-singleaaaaaa"
SEED_ID = "r-seedaaaaaaaa"


def clean_env(home):
    env = {k: v for k, v in os.environ.items()
           if not k.startswith("GIT_") and k not in ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW", "PLANNOTATOR_DATA_DIR")}
    env["HOME"] = home
    return env


def card_body(**more):
    body = {"ask": ASK, "background": BACKGROUND, "kind": "multi",
            "choice": [{"label": BOXES[0], "detail": DETAIL}, {"label": BOXES[1]}, {"label": BOXES[2]}],
            "recommended_picks": [BOXES[0], BOXES[2]], "why": WHY, "scope": "architecture"}
    body.update(more)
    return body


class LogCase(unittest.TestCase):
    """A scratch home with a run folder whose log a test writes by hand."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = os.path.realpath(tmp.name)
        self.run_dir = os.path.join(self.home, "project", "card-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")
        self.written = []

    def add(self, ident, type_, body, about=(), by="agent", source="tool:context-record", phase="idea"):
        self.written.append({"v": 1, "id": ident, "at": "2026-12-12T09:%02d:00Z" % len(self.written),
                             "run": "card-run", "phase": phase, "type": type_, "type_v": 1, "by": by,
                             "source": source, "about": list(about), "body": body})
        with open(self.log, "w", encoding="utf-8") as handle:
            for record in self.written:
                handle.write(json.dumps(record) + "\n")
        return ident

    def command(self, script, *args):
        return subprocess.run([sys.executable, script, *args], capture_output=True, text=True,
                              env=clean_env(self.home), cwd=self.home)

    def record(self, *args):
        return self.command(RECORD, *args, "--run", self.run_dir)

    def log_bytes(self):
        if not os.path.exists(self.log):
            return None
        with open(self.log, "rb") as handle:
            return handle.read()

    def records(self):
        return [json.loads(x) for x in (self.log_bytes() or b"").decode("utf-8").splitlines()]

    def state(self):
        sys.path.insert(0, CONTEXT)
        import context_core
        return context_core.replay(context_core.read(self.run_dir)[0])

    def seed(self):
        """One record, so that 'the log is unchanged' means more than 'the log is empty'."""
        self.add(SEED_ID, "want", {"text": "Count each wombat once", "idea": True}, by="owner")
        return self.log_bytes()

    def open_card(self, **more):
        return self.add(CARD_ID, "question", card_body(**more))

    def answers(self, about):
        return [r for r in self.records() if r["type"] == "answer" and about in r["about"]]

    def shown(self, done):
        return "exit %d\nstdout: %s\nstderr: %s" % (done.returncode, done.stdout, done.stderr)


# ---------------------------------------------------------------------------------------------
# context-record add question --kind multi


class AddCardTest(LogCase):
    """Requirement: A multi-choice card is a question of the kind multi."""

    def add_card(self, *boxes, recommended=(BOXES[0],), extra=()):
        args = ["add", "question", "--kind", "multi", "--ask", ASK, "--background", BACKGROUND, *FOUR_NO]
        for box in boxes:
            args += list(box) if isinstance(box, tuple) else ["--choice", box]
        for label in recommended:
            args += ["--recommended-picks", label]
        return self.record(*args, *extra)

    def test_a_card_with_three_boxes(self):
        """Scenario: A card with three boxes
        Fails when: `add question --kind multi` with three choices, a detail on the first and two
        recommended picks exits other than 0, or the log holds no open `question` of the kind
        `multi` with the three labels in their order, the detail on the first box, and the first
        and the third label as the list `recommended_picks`.
        """
        done = self.add_card(("--choice", BOXES[0], "--detail", DETAIL), BOXES[1], BOXES[2],
                             recommended=(BOXES[0], BOXES[2]))
        self.assertEqual(done.returncode, 0, self.shown(done))
        cards = [r for r in self.records() if r["type"] == "question"]
        self.assertEqual(len(cards), 1, cards)
        body = cards[0]["body"]
        self.assertEqual(body.get("kind"), "multi")
        self.assertEqual([c.get("label") for c in body["choice"]], list(BOXES))
        self.assertEqual(body["choice"][0].get("detail"), DETAIL)
        self.assertFalse(body["choice"][1].get("detail"))
        self.assertEqual(body.get("recommended_picks"), [BOXES[0], BOXES[2]])
        self.assertIn(cards[0]["id"], self.state().open_questions)

    def test_a_card_that_recommends_no_box(self):
        """Scenario: A card that recommends no box
        Fails when: a card of two boxes with `--recommended-picks "None of these"` is refused, or
        its `recommended_picks` hold anything but `None of these` alone.
        """
        done = self.add_card(BOXES[0], BOXES[1], recommended=(NONE_BOX,))
        self.assertEqual(done.returncode, 0, self.shown(done))
        cards = [r for r in self.records() if r["type"] == "question"]
        self.assertEqual(len(cards), 1, cards)
        self.assertEqual(cards[0]["body"].get("recommended_picks"), [NONE_BOX])

    def test_a_card_with_no_recommendation(self):
        """Scenario: A card with no recommendation
        Fails when: a card of two boxes with no `--recommended-picks` is written, or is refused
        with an exit other than 1, or with no word `recommended_picks` on standard error, or the
        log changes.
        """
        before = self.seed()
        done = self.add_card(BOXES[0], BOXES[1], recommended=())
        self.assertEqual(done.returncode, 1, self.shown(done))
        self.assertIn("recommended_picks", done.stderr)
        self.assertEqual(self.log_bytes(), before)


class MalformedCardTest(LogCase):
    """Requirement: A malformed card is refused."""

    add_card = AddCardTest.add_card

    def assertRefused(self, done, before, word):
        self.assertEqual(done.returncode, 1, self.shown(done))
        self.assertIn(word, done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_a_card_with_a_pro(self):
        """Scenario: A card with a pro
        Fails when: a card with a `--pro` on a box is written, or the refusal exits other than 1
        (a wrong call that does not know the card exits 2), names no `pro`, or changes the log.
        """
        before = self.seed()
        done = self.add_card(("--choice", BOXES[0], "--pro", "It is fast"), BOXES[1])
        self.assertEqual(done.returncode, 1, self.shown(done))
        self.assertRegex(done.stderr, r"\bpro\b")
        self.assertEqual(self.log_bytes(), before)

    def test_a_box_for_none(self):
        """Scenario: A box for none
        Fails when: a card with a box labelled `none of these` (in another case than the box the
        prints add) is written, or the refusal exits other than 1, does not name the label, or
        changes the log.
        """
        before = self.seed()
        done = self.add_card("none of these", BOXES[0])
        self.assertRefused(done, before, "none of these")

    def test_two_boxes_with_one_label(self):
        """Scenario: Two boxes with one label
        Fails when: a card whose two boxes hold the label `Gateway` is written, or the refusal exits
        other than 1, does not name `Gateway`, or changes the log.
        """
        before = self.seed()
        done = self.add_card(BOXES[0], BOXES[1], BOXES[1])
        self.assertRefused(done, before, BOXES[1])

    def test_a_label_with_the_dash_of_a_detail(self):
        """Scenario: A label with the dash of a detail
        Fails when: a card with the box `Retries — in the config` is written, or the refusal exits
        other than 1, does not name the label, or changes the log.
        """
        before = self.seed()
        label = "Retries \u2014 in the config"
        done = self.add_card(label, BOXES[0])
        self.assertRefused(done, before, label)

    def test_a_recommended_pick_that_is_no_box(self):
        """Scenario: A recommended pick that is no box
        Fails when: a card of the boxes `Queue` and `Gateway` with `--recommended-picks Cache` is
        written, or the refusal exits other than 1, does not name `Cache`, or changes the log.
        """
        before = self.seed()
        done = self.add_card(BOXES[0], BOXES[1], recommended=("Cache",))
        self.assertRefused(done, before, "Cache")

    def test_none_beside_a_box(self):
        """Scenario: None beside a box
        Fails when: a card with `--recommended-picks "None of these"` and `--recommended-picks
        Queue` is written, or the refusal exits other than 1, does not name `None of these`, or
        changes the log.
        """
        before = self.seed()
        done = self.add_card(BOXES[0], BOXES[1], recommended=(NONE_BOX, BOXES[0]))
        self.assertRefused(done, before, NONE_BOX)

    def test_a_detail_on_a_question_of_one_pick(self):
        """Scenario: A detail on a question of one pick
        Fails when: a question with no `--kind multi` and a `--detail` on a choice is written, or
        the refusal exits other than 1 (a wrong call exits 2), names no `detail`, or changes the
        log.
        """
        before = self.seed()
        done = self.record("add", "question", "--ask", ASK, "--background", BACKGROUND,
                           "--choice", BOXES[0], "--detail", DETAIL, "--choice", BOXES[1],
                           "--recommended", BOXES[0], *FOUR_NO)
        self.assertRefused(done, before, "detail")


# ---------------------------------------------------------------------------------------------
# context-record answer on a card


class AnswerCardTest(LogCase):
    """Requirement: A card is answered with its picks."""

    def answer(self, *args):
        return self.record("answer", CARD_ID, *args)

    def test_two_picks_by_letter(self):
        """Scenario: Two picks by letter
        Fails when: `answer --pick c --pick a --by owner` on an open card of three boxes is refused,
        or writes `picks` other than the first and the third label in the order of the boxes, or
        the card stays open, or `check --settled` names the card.
        """
        self.open_card()
        done = self.answer("--pick", "c", "--pick", "a", "--by", "owner", "--quote", NOTE)
        self.assertEqual(done.returncode, 0, self.shown(done))
        answers = self.answers(CARD_ID)
        self.assertEqual(len(answers), 1, answers)
        self.assertEqual(answers[0]["by"], "owner")
        self.assertEqual(answers[0]["body"].get("picks"), [BOXES[0], BOXES[2]])
        self.assertNotIn(CARD_ID, self.state().open_questions)
        check = self.record("check", "--settled")
        self.assertNotIn(CARD_ID, check.stdout, self.shown(check))

    def test_no_box(self):
        """Scenario: No box
        Fails when: `--pick none --by owner` on an open card is refused, or its `picks` hold
        anything but `None of these` alone.
        """
        self.open_card()
        done = self.answer("--pick", "none", "--by", "owner", "--quote", "None of them.")
        self.assertEqual(done.returncode, 0, self.shown(done))
        answers = self.answers(CARD_ID)
        self.assertEqual([a["body"].get("picks") for a in answers], [[NONE_BOX]])

    def test_a_delegated_answer_of_a_card(self):
        """Scenario: A delegated answer of a card
        Fails when: `--delegated --pick b` on an open card is refused, or the answer is not by
        `agent`, holds no `delegated` true, or its `picks` are not the second label alone.
        """
        self.open_card()
        done = self.answer("--delegated", "--pick", "b")
        self.assertEqual(done.returncode, 0, self.shown(done))
        answers = self.answers(CARD_ID)
        self.assertEqual(len(answers), 1, answers)
        self.assertEqual(answers[0]["by"], "agent")
        self.assertIs(answers[0]["body"].get("delegated"), True)
        self.assertEqual(answers[0]["body"].get("picks"), [BOXES[1]])

    def test_an_answer_of_the_agent_on_a_card(self):
        """Scenario: An answer of the agent on a card
        Fails when: an answer `--by agent` or `--by rule` on a card is written, or either call
        exits other than 1, or its standard error does not name the owner and the delegated
        answer, or the log changes.
        """
        self.open_card()
        before = self.log_bytes()
        for args in (("--by", "agent", "--pick", "a"), ("--by", "rule", "--rule", "AGENTS.md", "--pick", "a")):
            with self.subTest(args=args):
                done = self.answer(*args)
                self.assertEqual(done.returncode, 1, self.shown(done))
                self.assertIn("owner", done.stderr)
                self.assertIn("delegated", done.stderr)
                self.assertEqual(self.log_bytes(), before)

    def test_a_choice_on_a_card(self):
        """Scenario: A choice on a card
        Fails when: `--choice a` on an open card is written as an answer, or the refusal exits
        other than 1, does not name `--pick`, or changes the log.
        """
        self.open_card()
        before = self.log_bytes()
        done = self.answer("--choice", "a", "--by", "owner", "--quote", NOTE)
        self.assertEqual(done.returncode, 1, self.shown(done))
        self.assertIn("--pick", done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_a_pick_on_a_question_of_one_pick(self):
        """Scenario: A pick on a question of one pick
        Fails when: `--pick a` on an open question of the kind `single` is written, or the refusal
        exits other than 1 (a wrong call that does not know `--pick` exits 2), does not name
        `--choice`, or changes the log.
        """
        self.add(SINGLE_ID, "question", {"ask": "Which file holds the tally?", "background": BACKGROUND,
                                         "kind": "single", "choice": [{"label": "In the core"},
                                                                      {"label": "In the reader"}],
                                         "recommended": "In the core"})
        before = self.log_bytes()
        done = self.record("answer", SINGLE_ID, "--pick", "a", "--by", "owner", "--quote", NOTE)
        self.assertEqual(done.returncode, 1, self.shown(done))
        self.assertIn("--choice", done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_none_beside_a_box_in_an_answer(self):
        """Scenario: None beside a box in an answer
        Fails when: `--pick none --pick a` is written, or the refusal exits other than 1, does not
        name `None of these`, or changes the log.
        """
        self.open_card()
        before = self.log_bytes()
        done = self.answer("--pick", "none", "--pick", "a", "--by", "owner", "--quote", NOTE)
        self.assertEqual(done.returncode, 1, self.shown(done))
        self.assertIn(NONE_BOX, done.stderr)
        self.assertEqual(self.log_bytes(), before)

    def test_a_pick_that_names_no_box(self):
        """Scenario: A pick that names no box
        Fails when: `--pick d` on a card of three boxes is written, or the refusal exits other than
        1, does not list the three labels of the card, or changes the log.
        """
        self.open_card()
        before = self.log_bytes()
        done = self.answer("--pick", "d", "--by", "owner", "--quote", NOTE)
        self.assertEqual(done.returncode, 1, self.shown(done))
        for label in BOXES:
            self.assertIn(label, done.stderr)
        self.assertEqual(self.log_bytes(), before)


# ---------------------------------------------------------------------------------------------
# context-print cards


class CardsPrintTest(LogCase):
    """Requirements: The cards print gives a card as a multi-choice block; The chat form of a card."""

    def cards(self, *args):
        return self.command(PRINT, "cards", "--run", self.run_dir, *args)

    def block_of_card(self, out):
        lines = out.splitlines()
        self.assertIn(":::question-multi", lines, out)
        start = lines.index(":::question-multi") + 1
        end = lines.index(":::", start)
        return lines[start:end]

    def test_a_card_among_the_questions(self):
        """Scenario: A card among the questions
        Fails when: an open question and an open card, neither sent, do not give one `:::question`
        block and one `:::question-multi` block in the order of the log, or the idempotency key
        does not cover both ids.
        """
        self.add(SINGLE_ID, "question", {"ask": "Which file holds the tally?", "background": BACKGROUND,
                                         "choice": [{"label": "In the core", "pro": "One place"},
                                                    {"label": "In the reader", "con": "Two places"}],
                                         "recommended": "In the core", "why": "One place is simpler"})
        self.open_card()
        done = self.cards()
        self.assertEqual(done.returncode, 0, self.shown(done))
        openings = [ln for ln in done.stdout.splitlines() if ln.startswith(":::question")]
        self.assertEqual(openings, [":::question", ":::question-multi"], done.stdout)
        keys = [ln for ln in done.stderr.splitlines() if ln.startswith("idempotency_key:")]
        wanted = hashlib.sha256("\n".join([SINGLE_ID, CARD_ID]).encode("utf-8")).hexdigest()[:16]
        self.assertEqual(keys, ["idempotency_key: %s" % wanted], done.stderr)

    def test_the_block_of_a_card(self):
        """Scenario: The block of a card
        Fails when: the block of a card of three boxes holds other `- [ ]` lines than the three
        boxes, the detail after the first label with a spaced dash, and `None of these` last; or
        holds no single `Recommended:` line that names the first and the third label; or holds a
        `Pros:` or `Cons:` line.
        """
        self.open_card()
        done = self.cards()
        self.assertEqual(done.returncode, 0, self.shown(done))
        block = self.block_of_card(done.stdout)
        self.assertEqual([ln for ln in block if ln.startswith("- [ ]")],
                         ["- [ ] %s \u2014 %s" % (BOXES[0], DETAIL), "- [ ] %s" % BOXES[1],
                          "- [ ] %s" % BOXES[2], "- [ ] %s" % NONE_BOX], "\n".join(block))
        self.assertEqual([ln for ln in block if ln.startswith("Recommended:")],
                         ["Recommended: %s and %s" % (BOXES[0], BOXES[2])], "\n".join(block))
        self.assertEqual([ln for ln in block if "Pros:" in ln or "Cons:" in ln], [], "\n".join(block))
        self.assertEqual(block[0], ASK, "\n".join(block))

    def test_a_card_that_recommends_no_box_is_printed(self):
        """Scenario: A card that recommends no box is printed
        Fails when: the block of a card that recommends `None of these` holds no line
        `Recommended: None of these`.
        """
        self.open_card(recommended_picks=[NONE_BOX])
        done = self.cards()
        self.assertEqual(done.returncode, 0, self.shown(done))
        self.assertIn("Recommended: %s" % NONE_BOX, self.block_of_card(done.stdout))

    def test_a_card_in_the_chat_form(self):
        """Scenario: A card in the chat form
        Fails when: `cards --chat` on a card of three boxes does not letter the boxes `a` to `c`
        with the detail on the line under the first, does not put `None of these` after them with
        no letter, holds no `Recommended:` line that names the first and the third label, does not
        end with the line that asks for letters or none, or prints an idempotency key.
        """
        self.open_card()
        done = self.cards("--chat")
        self.assertEqual(done.returncode, 0, self.shown(done))
        lines = [ln for ln in done.stdout.splitlines() if ln.strip()]
        lettered = [n for n, ln in enumerate(lines) if re.match(r"^[\s\-*(]*[a-z][.)]\s", ln)]
        self.assertEqual(len(lettered), 3, done.stdout)
        for number, (letter, label) in enumerate(zip("abc", BOXES)):
            self.assertRegex(lines[lettered[number]], r"^[\s\-*(]*%s[.)]\s*\**%s\**\s*$" % (letter, label))
        self.assertIn(DETAIL, lines[lettered[0] + 1], done.stdout)
        none_lines = [n for n, ln in enumerate(lines) if ln.strip(" *-") == NONE_BOX]
        self.assertEqual(len(none_lines), 1, done.stdout)
        self.assertGreater(none_lines[0], lettered[-1], done.stdout)
        recommended = [ln for ln in lines if ln.startswith("Recommended:")]
        self.assertEqual(len(recommended), 1, done.stdout)
        self.assertIn(BOXES[0], recommended[0])
        self.assertIn(BOXES[2], recommended[0])
        self.assertNotIn(BOXES[1], recommended[0])
        self.assertEqual(lines[-1], CHAT_LAST, done.stdout)
        self.assertNotIn("idempotency_key", done.stdout + done.stderr)
        self.assertNotIn(":::question", done.stdout)


# ---------------------------------------------------------------------------------------------
# context-print decisions

LEVEL_TITLES = ("Least confident", "Changed in the build", "Product design", "Architecture design",
                "Program design", "Slices and tests")


class DecisionsPrintTest(LogCase):
    """Requirements: The decisions print shows a settled card; The decisions print shows the
    owner's note."""

    def decisions(self):
        done = self.command(PRINT, "decisions", "--run", self.run_dir)
        self.assertEqual(done.returncode, 0, self.shown(done))
        return done.stdout

    def section(self, out, title):
        body, inside = [], False
        for line in out.splitlines():
            if line.startswith("## ") and line[3:].strip() in LEVEL_TITLES:
                inside = line[3:].strip() == title
                continue
            if inside:
                body.append(line)
        return body

    def block(self, lines, ask):
        heading = "### " + ask
        self.assertIn(heading, lines, "\n".join(lines))
        start = lines.index(heading) + 1
        end = next((i for i in range(start, len(lines)) if lines[i].startswith("#") or lines[i] == "---"),
                   len(lines))
        return lines[start:end]

    def not_picked(self, block):
        self.assertIn("**Not picked:**", block, "\n".join(block))
        start = block.index("**Not picked:**") + 1
        items = []
        for line in block[start:]:
            if line.startswith("- "):
                items.append(line[2:].strip())
            elif line.strip() and items:
                break
        return items

    def test_a_card_settled_with_two_picks(self):
        """Scenario: A card settled with two picks
        Fails when: `## Architecture design` does not hold the card with `Queue; Cache` as its
        decision (row and quoted line) by `owner`, or its block holds no `**Note:**` line with the
        note, holds a `**Why:**` line, or a `**Not picked:**` list other than `Gateway` alone.
        """
        self.open_card()
        self.add("r-ansaaaaaaaaa", "answer", {"picks": [BOXES[0], BOXES[2]], "note": NOTE, "quote": NOTE},
                 about=[CARD_ID], by="owner", source="inbox:msg_01HXTESTCARDMULTI000000/k#18")
        section = self.section(self.decisions(), "Architecture design")
        rows = [ln for ln in section if ln.startswith("|") and ASK in ln]
        self.assertEqual(len(rows), 1, "\n".join(section))
        self.assertIn("%s; %s" % (BOXES[0], BOXES[2]), rows[0])
        self.assertIn("owner", rows[0])
        block = self.block(section, ASK)
        self.assertIn("> %s; %s" % (BOXES[0], BOXES[2]), block, "\n".join(block))
        self.assertIn("**Note:** %s" % NOTE, block, "\n".join(block))
        self.assertEqual([ln for ln in block if ln.startswith("**Why:**")], [], "\n".join(block))
        self.assertNotIn("**Not chosen:**", block)
        self.assertEqual(self.not_picked(block), [BOXES[1]], "\n".join(block))

    def test_a_card_settled_with_none(self):
        """Scenario: A card settled with none
        Fails when: a card settled with `None of these` and no note does not stand with `None of
        these` as its decision, or its `**Note:**` line does not say that the owner gave no note,
        or its `**Not picked:**` list does not hold every box.
        """
        self.open_card()
        self.add("r-ansaaaaaaaaa", "answer", {"picks": [NONE_BOX]}, about=[CARD_ID], by="owner",
                 source="inbox:msg_01HXTESTCARDMULTI000000/k#18")
        block = self.block(self.section(self.decisions(), "Architecture design"), ASK)
        self.assertIn("> %s" % NONE_BOX, block, "\n".join(block))
        self.assertIn("**Note:** The owner gave no note.", block, "\n".join(block))
        self.assertEqual(self.not_picked(block), list(BOXES), "\n".join(block))

    def test_a_card_asked_again(self):
        """Scenario: A card asked again
        Fails when: the print holds the card that a settled card replaced, or does not hold the
        new card with its own picks as its decision.
        """
        old_ask = "Which parts took the load of the first upload?"
        self.add("r-oldcardaaaaa", "question", card_body(ask=old_ask))
        self.add("r-oldansaaaaaa", "answer", {"picks": [BOXES[0]], "quote": "Only the queue."},
                 about=["r-oldcardaaaaa"], by="owner")
        self.add(CARD_ID, "question", card_body(replaces="r-oldcardaaaaa"), about=["r-oldcardaaaaa"])
        self.add("r-newansaaaaaa", "answer", {"picks": [BOXES[1]], "quote": "The gateway now."},
                 about=[CARD_ID], by="owner")
        out = self.decisions()
        self.assertNotIn(old_ask, out)
        block = self.block(self.section(out, "Architecture design"), ASK)
        self.assertIn("> %s" % BOXES[1], block, "\n".join(block))

    def test_a_decision_with_a_note(self):
        """Scenario: A decision with a note
        Fails when: a question of one pick settled from the Inbox with a label other than the
        recommended one and a note does not stand with that label as its decision by `owner`, or
        its block holds no `**Note:**` line with the note after its `**Why:**` line.
        """
        ask = "Which file holds the tally?"
        self.add(SINGLE_ID, "question", {"ask": ask, "background": BACKGROUND, "kind": "single",
                                         "choice": [{"label": "In the core"}, {"label": "In the reader"}],
                                         "recommended": "In the core", "scope": "product"})
        note = "The reader owns the file now."
        self.add("r-ansaaaaaaaaa", "answer", {"choice": "In the reader", "note": note, "quote": note},
                 about=[SINGLE_ID], by="owner", source="inbox:msg_01HXTESTCARD0000000000000/k#19")
        section = self.section(self.decisions(), "Product design")
        rows = [ln for ln in section if ln.startswith("|") and ask in ln]
        self.assertEqual(len(rows), 1, "\n".join(section))
        self.assertIn("In the reader", rows[0])
        self.assertIn("owner", rows[0])
        block = self.block(section, ask)
        self.assertIn("> In the reader", block, "\n".join(block))
        notes = [n for n, ln in enumerate(block) if ln == "**Note:** %s" % note]
        self.assertEqual(len(notes), 1, "\n".join(block))
        whys = [n for n, ln in enumerate(block) if ln.startswith("**Why:**")]
        self.assertEqual(len(whys), 1, "\n".join(block))
        self.assertGreater(notes[0], whys[0], "\n".join(block))

    def test_a_doubt_on_an_answer_of_the_agent_is_no_note_of_the_owner(self):
        """Scenario: A doubt on an answer of the agent (the print; fix round 2 of context-reconcile,
        verify findings F40 and F46, the owner's answer q116)
        Fails when: `context-print decisions` on a question of one pick settled by an answer by
        `agent` that holds a `doubt` and no `note` does not exit 0, does not show the question with
        the label as its decision, or shows a `**Note:**` line in its block, such as one that puts
        the agent's doubt in the owner's words.
        """
        ask = "Which mark keeps the tally?"
        doubt = "A flood may cover the stone."
        self.add(SINGLE_ID, "question", {"ask": ask, "background": BACKGROUND, "kind": "single",
                                         "choice": [{"label": "A stone"}, {"label": "A reed"}],
                                         "recommended": "A stone", "scope": "product"})
        self.add("r-ansaaaaaaaaa", "answer", {"choice": "A stone", "doubt": doubt}, about=[SINGLE_ID], by="agent")
        block = self.block(self.section(self.decisions(), "Product design"), ask)
        self.assertIn("> A stone", block, "\n".join(block))
        self.assertEqual([ln for ln in block if ln.startswith("**Note:**")], [], "\n".join(block))

    # Fix round 3 of context-reconcile, verify findings F56 and F59: requirement "An answer of the agent
    # keeps its doubt apart from the owner's note" of the delta spec context-log now has the decisions
    # print list a question that an answer of the agent with a doubt settled under Least confident, with
    # that doubt, as it lists a decision of the agent with a doubt.

    AGENT_ASK = "Which mark keeps the tally?"
    AGENT_DOUBT = "A flood may cover the stone."

    def settled_by_the_agent_with_a_doubt(self):
        self.add(SINGLE_ID, "question", {"ask": self.AGENT_ASK, "background": BACKGROUND, "kind": "single",
                                         "choice": [{"label": "A stone"}, {"label": "A reed"}],
                                         "recommended": "A stone", "scope": "product"})
        self.add("r-ansaaaaaaaaa", "answer", {"choice": "A stone", "doubt": self.AGENT_DOUBT},
                 about=[SINGLE_ID], by="agent")

    def assert_least_confident_lists_the_answer(self, out):
        section = self.section(out, "Least confident")
        self.assertIn("### " + self.AGENT_ASK, section, out)
        self.assertEqual(len([ln for ln in section if self.AGENT_DOUBT in ln]), 1, out)

    def test_least_confident_lists_the_doubt_of_an_answer_of_the_agent(self):
        """Scenario: Least confident lists the doubt of an answer of the agent
        Fails when: `context-print decisions` on a log with a question of one pick settled by an answer
        by `agent` with a `doubt` does not exit 0, or its section Least confident does not hold the
        question (its `### ` heading) and the doubt once, such as when Least confident reads the doubt
        of a `decision` record only.
        """
        self.settled_by_the_agent_with_a_doubt()
        self.assert_least_confident_lists_the_answer(self.decisions())

    def test_the_doubt_of_an_answer_of_the_agent_meets_the_refusal_of_no_doubt(self):
        """Scenario: Least confident lists the doubt of an answer of the agent (with a decision of the
        agent that holds no doubt beside it)
        Fails when: `context-print decisions` exits 1 on a log whose only doubt of the agent stands on an
        answer by `agent`, beside a decision of the agent with no doubt, such as when the refusal "agent
        decisions hold no doubt" counts the doubts of `decision` records only; or Least confident does
        not list the question of the answer with its doubt.
        """
        self.settled_by_the_agent_with_a_doubt()
        self.add("r-decaaaaaaaaa", "decision", {"ask": "Which pen writes the tally?",
                                                "choice": [{"label": "Ink"}, {"label": "Chalk"}],
                                                "pick": "Ink", "reason": "Ink stays", "scope": "program-design"})
        self.assert_least_confident_lists_the_answer(self.decisions())


# ---------------------------------------------------------------------------------------------
# The second look on a card (context-log)


class SecondLookCardTest(LogCase):
    """Requirement: The second look reads the picks of a card."""

    def settled_again(self, prefix, old_picks, new_picks):
        """A card settled with `old_picks`, a decision that it opened, and a card that replaces it,
        settled with `new_picks`. Returns the id of the decision."""
        old, new = "r-%soldaaaaaaa" % prefix, "r-%snewaaaaaaa" % prefix
        decision = "r-%sdecaaaaaaa" % prefix
        self.add(old, "question", card_body(ask="Which parts of %s take the load?" % prefix))
        self.add("r-%saoldaaaaaa" % prefix, "answer", {"picks": old_picks, "quote": "q"}, about=[old], by="owner")
        self.add(decision, "decision", {"ask": "Where does the retry of %s live?" % prefix,
                                        "choice": [{"label": "In the worker"}, {"label": "In the client"}],
                                        "pick": "In the worker", "reason": "The worker sees the queue",
                                        "doubt": "The client may retry first", "scope": "program-design",
                                        "opened_by": old}, about=[old])
        self.add(new, "question", card_body(ask="Which parts of %s take the load now?" % prefix, replaces=old),
                 about=[old])
        self.add("r-%sanewaaaaaa" % prefix, "answer", {"picks": new_picks, "quote": "q"}, about=[new], by="owner")
        return decision

    def second_looks(self):
        done = self.record("check", "--settled")
        return [ln.split(":")[0] for ln in done.stdout.splitlines() if ln.endswith("decision waits for a second look")]

    def test_a_card_settled_again_with_other_picks(self):
        """Scenario: A card settled again with other picks
        Fails when: a card that replaces a settled card and is settled with another set of picks
        leaves the decision that the old card opened off the second looks of `check --settled`.
        """
        decision = self.settled_again("ab", [BOXES[0], BOXES[2]], [BOXES[1]])
        self.assertEqual(self.second_looks(), [decision])

    def test_a_card_settled_again_with_the_same_picks(self):
        """Scenario: A card settled again with the same picks
        Fails when: the same labels in another order mark the decision for a second look, or the
        check reads no picks at all, so that the decision of a card settled again with another set,
        in the same log, is not marked either.
        """
        same = self.settled_again("cd", [BOXES[0], BOXES[2]], [BOXES[2], BOXES[0]])
        other = self.settled_again("ef", [BOXES[0]], [BOXES[1]])
        looks = self.second_looks()
        self.assertNotIn(same, looks)
        self.assertEqual(looks, [other])


# ---------------------------------------------------------------------------------------------
# context-inbox read on a ticked card


class InboxCardTest(LogCase):
    """Requirements: A ticked card becomes an answer with its picks; An unclear card stays open.

    The card of the log is written by hand, the run links thread LINKED, and the Inbox gets, in
    that thread, an agent message with the `:::question-multi` block (seq 15), the card
    unanswered (seq 16), the owner's reply (seq 17) and the card with its answer sent (seq 18)."""

    MESSAGE = "msg_01HXTESTCARDMULTI000000"
    KEY = "which-parts-take-the-load-of-the-upload"
    REPLY = "msg_01HXTESTCARDMULTIREPLY0"

    def setUp(self):
        super().setUp()
        self.repo = os.path.join(self.home, "repo")
        self.data = os.path.join(self.home, "pdata")
        os.makedirs(self.repo)
        subprocess.run(["git", "init", "-q", self.repo], check=True, env=clean_env(self.home))
        shutil.copytree(DATA_FIXTURE, self.data)
        for folder, _dirs, files in os.walk(self.data):
            for name in files:
                path = os.path.join(folder, name)
                if name == "project.json":
                    with open(path, encoding="utf-8") as f:
                        text = f.read()
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(text.replace("__ROOT__", json.dumps(self.repo)[1:-1]))
                os.utime(path, (FIXED_MTIME, FIXED_MTIME))
        self.run_dir = os.path.join(self.home, ".i2c", "runs", self.repo.replace("/", "-"), "card-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")

    def env(self):
        env = clean_env(self.home)
        env["PLANNOTATOR_DATA_DIR"] = self.data
        return env

    def link(self):
        done = subprocess.run([sys.executable, RECORD, "add", "event", "--kind", "thread", "--thread", LINKED,
                               "--run", self.run_dir], capture_output=True, text=True, env=self.env(), cwd=self.repo)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.written = [json.loads(x) for x in self.log_bytes().decode("utf-8").splitlines()]

    def read(self):
        return subprocess.run([sys.executable, INBOX, "read", "--run", self.run_dir, "--data-dir", self.data],
                              capture_output=True, text=True, env=self.env(), cwd=self.repo)

    def question_line(self, seq, answer):
        record = {"id": "%s/%s" % (self.MESSAGE, self.KEY), "project_id": "prj_01HXTESTMAIN0000000000000",
                  "message_id": self.MESSAGE, "key": self.KEY, "position": 0, "kind": "multi", "prompt": ASK,
                  "parsed": {"context": BACKGROUND, "choices": list(BOXES) + [NONE_BOX], "aliases": [],
                             "recommendation": "%s and %s" % (BOXES[0], BOXES[2]), "suggested_text": None,
                             "line": 2, "stakes": None, "why": WHY},
                  "stopped": None, "holds_up": [], "asked_by_agent_id": None, "answer": answer,
                  "revision": 1 if answer is None else 3, "sent_revision": 0 if answer is None else 3,
                  "picked_by": None if answer is None else {"id": "person", "name": None},
                  "picked_at": None if answer is None else "2026-12-01T10:00:18.000Z",
                  "sent_reply_id": None if answer is None else self.REPLY}
        return {"v": 1, "seq": seq, "at": "2026-12-01T10:00:%02d.000Z" % seq, "kind": "question",
                "id": record["id"], "record": record}

    def message_line(self, seq, ident, reply_to, author, body):
        return {"v": 1, "seq": seq, "at": "2026-12-01T10:00:%02d.000Z" % seq, "kind": "message", "id": ident,
                "record": {"id": ident, "project_id": "prj_01HXTESTMAIN0000000000000", "thread_id": LINKED,
                           "reply_to": reply_to, "author": author, "subject": None, "body": body,
                           "created_at": "2026-12-01T10:00:%02d.000Z" % seq, "resolved_at": None}}

    def ticked(self, selected=None, note=None, other=None):
        """Append the card and the owner's sent answer to the Inbox of the checkout."""
        answer = {"v": 1, "key": self.KEY, "kind": "multi", "prompt": ASK, "selected": list(selected or [])}
        if note is not None:
            answer["note"] = note
        if other is not None:
            answer["other"] = other
        block = ":::question-multi\n%s\n\n%s\n\n- [ ] %s \u2014 %s\n- [ ] %s\n- [ ] %s\n- [ ] %s\n\n" \
                "Recommended: %s and %s\nWhy: %s\n:::" % (ASK, BACKGROUND, BOXES[0], DETAIL, BOXES[1], BOXES[2],
                                                         NONE_BOX, BOXES[0], BOXES[2], WHY)
        agent = {"kind": "agent", "host": "claude-code", "session": "sess-test-0001", "name": "test agent"}
        messages = [self.message_line(15, self.MESSAGE, LINKED, agent, block),
                    self.message_line(17, self.REPLY, self.MESSAGE, {"kind": "person"},
                                      "Answers to your questions\n\n1. %s" % ASK)]
        questions = [self.question_line(16, None), self.question_line(18, answer)]
        project = os.path.join(self.data, "inbox", "projects", MAIN_KEY)
        for name, lines in (("messages.jsonl", messages), ("questions.jsonl", questions)):
            with open(os.path.join(project, name), "a", encoding="utf-8") as f:
                for line in lines:
                    f.write(json.dumps(line) + "\n")

    def faults(self):
        return [r for r in self.records() if r["type"] == "status" and r["body"].get("state") == "fault"]

    def names_the_card(self, fault):
        card = "%s/%s" % (self.MESSAGE, self.KEY)
        return CARD_ID in fault["about"] or any(isinstance(v, str) and card in v for v in fault["body"].values())

    def test_two_ticks_and_a_note(self):
        """Scenario: Two ticks and a note
        Fails when: a sent card with the third and the first box ticked and a note gives no
        `answer` whose `picks` are the first and the third label in the order of the boxes, or
        the note is not its `note` and its `quote`, or the answer holds a `why`.
        """
        self.open_card()
        self.link()
        self.ticked(selected=[BOXES[2], BOXES[0]], note=NOTE)
        done = self.read()
        self.assertEqual(done.returncode, 0, self.shown(done))
        answers = self.answers(CARD_ID)
        self.assertEqual(len(answers), 1, answers)
        body = answers[0]["body"]
        self.assertEqual(answers[0]["by"], "owner")
        self.assertEqual(body.get("picks"), [BOXES[0], BOXES[2]])
        self.assertEqual(body.get("note"), NOTE)
        self.assertEqual(body.get("quote"), NOTE)
        self.assertNotIn("why", body)

    def test_only_the_box_for_none(self):
        """Scenario: Only the box for none
        Fails when: a sent card with only `None of these` ticked gives an answer whose `picks` are
        not `None of these` alone.
        """
        self.open_card()
        self.link()
        self.ticked(selected=[NONE_BOX])
        done = self.read()
        self.assertEqual(done.returncode, 0, self.shown(done))
        self.assertEqual([a["body"].get("picks") for a in self.answers(CARD_ID)], [[NONE_BOX]])

    def test_words_with_no_tick(self):
        """Scenario: Words with no tick
        Fails when: a card answered in words with no tick does not give an answer with the words
        as `other` and no `picks`, or its note is written as `why` and not as `note` and `quote`.
        """
        words = "Ask me again after the load test."
        self.open_card()
        self.link()
        self.ticked(other=words, note=NOTE)
        done = self.read()
        self.assertEqual(done.returncode, 0, self.shown(done))
        answers = self.answers(CARD_ID)
        self.assertEqual(len(answers), 1, answers)
        body = answers[0]["body"]
        self.assertEqual(body.get("other"), words)
        self.assertNotIn("picks", body)
        self.assertEqual(body.get("note"), NOTE)
        self.assertEqual(body.get("quote"), NOTE)
        self.assertNotIn("why", body)

    def test_a_tick_that_the_card_did_not_recommend_with_no_note(self):
        """Scenario: A tick that the card did not recommend, with no note
        Fails when: a sent card with only a box that the card does not recommend ticked and no
        note gives no answer with that pick, or the answer holds a `note` or a `why`, or `check
        --settled` names the card.
        """
        self.open_card()
        self.link()
        self.ticked(selected=[BOXES[1]])
        done = self.read()
        self.assertEqual(done.returncode, 0, self.shown(done))
        answers = self.answers(CARD_ID)
        self.assertEqual(len(answers), 1, answers)
        self.assertEqual(answers[0]["body"].get("picks"), [BOXES[1]])
        self.assertNotIn("note", answers[0]["body"])
        self.assertNotIn("why", answers[0]["body"])
        check = subprocess.run([sys.executable, RECORD, "check", "--settled", "--run", self.run_dir],
                               capture_output=True, text=True, env=self.env(), cwd=self.repo)
        self.assertNotIn(CARD_ID, check.stdout, self.shown(check))

    def test_a_late_card_with_the_same_ticks(self):
        """Scenario: A late card with the same ticks
        Fails when: a card settled in the chat with the first and the third box, answered again in
        the Inbox with the same boxes in another order, gives no `late-answer` for the card, or
        gives a `status` `fault` (the picks compared as a list, or not read at all).
        """
        self.open_card()
        self.add("r-chatansaaaaa", "answer", {"picks": [BOXES[0], BOXES[2]], "quote": "The queue and the cache."},
                 about=[CARD_ID], by="owner")
        self.link()
        self.ticked(selected=[BOXES[2], BOXES[0]], note="As I said.")
        self.read()
        late = [r for r in self.records() if r["type"] == "interaction" and r["body"].get("kind") == "late-answer"]
        self.assertEqual(len(late), 1, self.records())
        self.assertEqual(late[0]["about"], [CARD_ID])
        self.assertEqual(self.faults(), [])

    def test_none_of_these_beside_a_box(self):
        """Scenario: None of these beside a box
        Fails when: a sent card with `None of these` and the first box ticked is written as an
        answer, or the read exits other than 1, or writes no `status` `fault` with part `inbox`
        that names the card, or the card is no longer open.
        """
        self.open_card()
        self.link()
        self.ticked(selected=[BOXES[0], NONE_BOX])
        done = self.read()
        self.assertEqual(done.returncode, 1, self.shown(done))
        self.assertEqual(self.answers(CARD_ID), [])
        faults = self.faults()
        self.assertEqual(len(faults), 1, faults)
        self.assertEqual(faults[0]["body"].get("part"), "inbox")
        self.assertTrue(self.names_the_card(faults[0]), faults[0])
        self.assertIn(CARD_ID, self.state().open_questions)

    def test_a_tick_that_is_no_box(self):
        """Scenario: A tick that is no box
        Fails when: a sent card with a ticked label that no box holds is written as an answer, or
        the read exits other than 1, does not name the label on standard error, writes no `status`
        `fault`, or the card is no longer open.
        """
        stray = "Cache pool"
        self.open_card()
        self.link()
        self.ticked(selected=[BOXES[0], stray])
        done = self.read()
        self.assertEqual(done.returncode, 1, self.shown(done))
        self.assertIn(stray, done.stderr)
        self.assertEqual(self.answers(CARD_ID), [])
        faults = self.faults()
        self.assertEqual(len(faults), 1, faults)
        self.assertEqual(faults[0]["body"].get("part"), "inbox")
        self.assertIn(CARD_ID, self.state().open_questions)


if __name__ == "__main__":
    unittest.main()
