"""Tests of `context-print batch` (change context-capture), run as a subprocess on fixture logs.

Expected values come from the spec context-print of the change and its interface sheet (### The prints in
openspec/changes/context-capture/design.md). HOME is the scratch folder of the test, so no print reads a file
of the owner.

Slice S1 (A message becomes a proposal and a card): the fixture log
maintainer/fixtures/context/batch/one-waiting-like.jsonl holds a `started` event of the step `build` and one
waiting proposal of that phase, of type `like`, with a summary and a quote (made-up text). In the Inbox form a
card is a question block, from the line `:::question` to the line `:::`, as the `cards` print writes it; its
first line is the line after `:::question`.

Slice S6 (The confirm and the whole batch): fixture logs under maintainer/fixtures/context/batch/, all made-up
text: confirmed-and-waiting.jsonl (a waiting `want` proposal and a `like` proposal that a confirm names, in the
phase `build`), two-phases.jsonl (a waiting proposal of the phase `idea` and one of the phase `build`),
all-confirmed.jsonl (two proposals, each named by a confirm), model-records.jsonl (a `want` and a `like` by
`model`, as `direct` mode writes them, and no proposal), two-waiting.jsonl (a waiting `like` and a waiting
`correction`), done-when.jsonl (a waiting proposal of `idea`, and in `build` one waiting and one confirmed
proposal) and home-in-quote.jsonl.in (a waiting proposal whose quote holds the token `{home}`, which the test
turns into the HOME of the print before it copies the log, since the core rewrites a home path at each write).
The expected card files one-waiting-like.expected.txt (the Inbox form) and two-waiting.chat.expected.txt (the
chat form) take the six choices in the words and the order of the spec, and the layout of the `cards` print:
the first line, a blank line, the quote as the background, a blank line, the choices (`- [ ] <choice>` in the
Inbox form, `<letter>. <choice>` from `a` in the chat form), cards apart by one blank line.
"""
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRINT = os.path.join(ROOT, "skills", "context", "context-print.py")
FIXTURES = os.path.join(ROOT, "maintainer", "fixtures", "context", "batch")
ONE_WAITING_LIKE = os.path.join(FIXTURES, "one-waiting-like.jsonl")
CONFIRMED_AND_WAITING = os.path.join(FIXTURES, "confirmed-and-waiting.jsonl")
TWO_PHASES = os.path.join(FIXTURES, "two-phases.jsonl")
ALL_CONFIRMED = os.path.join(FIXTURES, "all-confirmed.jsonl")
MODEL_RECORDS = os.path.join(FIXTURES, "model-records.jsonl")
TWO_WAITING = os.path.join(FIXTURES, "two-waiting.jsonl")
DONE_WHEN = os.path.join(FIXTURES, "done-when.jsonl")
HOME_IN_QUOTE = os.path.join(FIXTURES, "home-in-quote.jsonl.in")
ONE_WAITING_LIKE_EXPECTED = os.path.join(FIXTURES, "one-waiting-like.expected.txt")
TWO_WAITING_CHAT_EXPECTED = os.path.join(FIXTURES, "two-waiting.chat.expected.txt")
ONE_WAITING_UNSURE = os.path.join(FIXTURES, "one-waiting-unsure.jsonl")
RECORD = os.path.join(ROOT, "skills", "context", "context-record.py")
ID = re.compile(r"r-[a-z2-7]{12}")
KEY_LINE = re.compile(r"^idempotency_key: (\S+)$")
UNSET = ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW", "CONTEXT_MODEL", "PLANNOTATOR_DATA_DIR")

# The summary and the quote of the proposal in one-waiting-like.jsonl.
SUMMARY = "The owner likes a table more than a list in a report"
QUOTE = "In a report I like a table far more than a long list of bullets."

# The six choices of a batch card, in the words and the order of the spec (A batch card holds the six choices).
CHOICES = ["keep as it is", "keep, and make it a rule", "keep, and make it a check",
           "keep, and make it a decision record", "keep, and make it a glossary term", "drop"]

# The proposals of the S6 fixtures: (type, summary).
WANT = ("want", "The tally keeps one line for each sighting")
LIKE = ("like", "The owner likes the wombat notes in the margin")
CORRECTION = ("correction", "The burrow count is per night and not per week")


def first_line(proposal):
    return "Keep this as a %s: %s?" % proposal


def key_lines(stderr):
    """The idempotency keys that a print wrote on standard error, one per `idempotency_key: <key>` line."""
    return [m.group(1) for m in (KEY_LINE.match(line) for line in stderr.splitlines()) if m]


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



# Slice S6: The confirm and the whole batch.


class ConfirmedProposalTest(BatchCase):
    """Scenario "A confirmed proposal gets no card": the `like` proposal of confirmed-and-waiting.jsonl is named
    by a confirm, the `want` proposal waits."""

    def test_the_output_holds_no_card_for_the_confirmed_proposal(self):
        # Delivered early by S1 (the batch print). Break check: `for i in state.waiting` made `for i in by_id`
        # in batch() of skills/context/context-print.py turns it red on assertNotIn of the confirmed summary.
        done = self.batch(CONFIRMED_AND_WAITING)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn(LIKE[1], done.stdout)
        self.assertEqual([c[0] for c in cards_of(done.stdout) if c], [first_line(WANT)])


class PhaseTest(BatchCase):
    """Scenario "Only the phase asked for": a waiting proposal of `idea` and one of `build` (two-phases.jsonl)."""

    def test_phase_build_gives_the_card_of_the_build_proposal_only(self):
        # Delivered early by S1 (the batch print). Break check: `and by_id[i].get("phase") == phase` deleted
        # in batch() of skills/context/context-print.py turns it red on the list of first lines.
        done = self.batch(TWO_PHASES, "--phase", "build")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([c[0] for c in cards_of(done.stdout) if c], [first_line(WANT)])
        self.assertNotIn(CORRECTION[1], done.stdout)

    def test_phase_idea_gives_the_card_of_the_idea_proposal_only(self):
        # Delivered early by S1 (the batch print). Break check: `and by_id[i].get("phase") == phase` deleted
        # in batch() of skills/context/context-print.py turns it red on the list of first lines.
        # Requirement text: `--phase` picks the phase, also one that is not the default.
        done = self.batch(TWO_PHASES, "--phase", "idea")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([c[0] for c in cards_of(done.stdout) if c], [first_line(CORRECTION)])

    def test_the_default_phase_is_the_step_of_the_newest_started_event(self):
        # Delivered early by S1 (the batch print). Break check: `phase = phase or
        # context_core._newest_started_step(run)` made `phase = phase or "idea"` in batch() of
        # skills/context/context-print.py turns it red on the list of first lines.
        # Requirement text: the default is the step of the run's newest `started` event, here `build`.
        done = self.batch(TWO_PHASES)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([c[0] for c in cards_of(done.stdout) if c], [first_line(WANT)])


class ChoicesTest(BatchCase):
    """Scenario "The choices of a card": the batch printed for one waiting proposal (one-waiting-like.jsonl)."""

    def test_the_card_holds_the_six_choices_in_order(self):
        card = self.one_card(ONE_WAITING_LIKE)
        choices = [line[len("- [ ] "):] for line in card if line.startswith("- [ ] ")]
        self.assertEqual(choices, CHOICES, "\n".join(card))

    def test_the_card_holds_no_record_id(self):
        # Delivered early by S1 (the batch card). Break check: `proposal.get("id", "")` put before `":::"` in
        # render_batch_card() of skills/context/context-print.py turns it red on assertIsNone of the id.
        done = self.batch(ONE_WAITING_LIKE)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(cards_of(done.stdout)), 1, done.stdout)
        self.assertIsNone(ID.search(done.stdout), done.stdout)

    def test_the_inbox_form_equals_the_expected_card_file(self):
        done = self.batch(ONE_WAITING_LIKE)
        self.assertEqual(done.returncode, 0, done.stderr)
        with open(ONE_WAITING_LIKE_EXPECTED, encoding="utf-8") as f:
            self.assertEqual(done.stdout, f.read())


class NothingWaitsTest(BatchCase):
    """Requirement: The batch print prints nothing when nothing waits."""

    def test_every_proposal_confirmed_gives_empty_output_and_exit_0(self):
        # Delivered early by S1 (the batch print). Break check: `for i in state.waiting` made `for i in by_id`
        # in batch() of skills/context/context-print.py turns it red on the empty output.
        # Scenario "Nothing waits": every proposal of the phase has a confirm (all-confirmed.jsonl).
        done = self.batch(ALL_CONFIRMED)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(key_lines(done.stderr), [])

    def test_direct_mode_records_and_no_proposal_give_empty_output(self):
        # Delivered early by S1 (the batch print). Break check: the statement that picks `waiting` in batch()
        # of skills/context/context-print.py made one line, `waiting = [r for r in records if r.get("phase") == phase]`,
        # turns it red on the empty output.
        # Scenario "Direct mode leaves no batch": records by `model` and no proposal (model-records.jsonl).
        done = self.batch(MODEL_RECORDS)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")


class KeyTest(BatchCase):
    """Requirement: The batch print gives an idempotency key and a chat form (the Inbox form)."""

    def one_key(self, done):
        self.assertEqual(done.returncode, 0, done.stderr)
        keys = key_lines(done.stderr)
        self.assertEqual(len(keys), 1, done.stderr)
        return keys[0]

    def again(self, *args):
        return subprocess.run([sys.executable, PRINT, "batch", "--run", self.run_dir, *args], capture_output=True,
                              text=True, env=self.env(), cwd=self.tmp, timeout=60)

    def test_the_inbox_form_writes_the_key_on_standard_error_and_not_in_the_body(self):
        done = self.batch(TWO_WAITING)
        self.one_key(done)
        self.assertNotIn("idempotency_key", done.stdout)

    def test_the_same_key_for_the_same_batch(self):
        # Scenario "The same key for the same batch": two prints with no change of the log.
        first = self.one_key(self.batch(TWO_WAITING))
        second = self.one_key(self.again())
        self.assertEqual(first, second)

    def test_a_new_proposal_changes_the_key(self):
        # Scenario "A new proposal changes the key": a proposal is added between two prints.
        first = self.one_key(self.batch(TWO_WAITING))
        added = subprocess.run([sys.executable, RECORD, "add", "proposal", "--run", self.run_dir, "--by", "model",
                                "--type", "want", "--summary", WANT[1],
                                "--quote", "The tally must keep one line for each sighting."],
                               capture_output=True, text=True, env=self.env(), cwd=self.tmp, timeout=60)
        self.assertEqual(added.returncode, 0, added.stderr)
        second = self.one_key(self.again())
        self.assertNotEqual(first, second)


class ChatFormTest(BatchCase):
    """Scenario "The chat form": `--chat` for two waiting proposals (two-waiting.jsonl)."""

    def chat(self):
        done = self.batch(TWO_WAITING, "--chat")
        self.assertEqual(done.returncode, 0, done.stderr)
        return done

    def test_each_card_is_lettered(self):
        lines = self.chat().stdout.splitlines()
        for proposal in (LIKE, CORRECTION):
            self.assertIn(first_line(proposal), lines)
            start = lines.index(first_line(proposal))
            lettered = [line for line in lines[start:] if re.match(r"^[a-z]\. ", line)][:6]
            self.assertEqual(lettered, ["%s. %s" % (letter, choice) for letter, choice in zip("abcdef", CHOICES)],
                             "\n".join(lines))

    def test_the_output_holds_no_idempotency_key_line(self):
        done = self.chat()
        self.assertEqual(key_lines(done.stderr), [])
        self.assertNotIn("idempotency_key", done.stdout + done.stderr)

    def test_the_chat_form_equals_the_expected_card_file(self):
        with open(TWO_WAITING_CHAT_EXPECTED, encoding="utf-8") as f:
            self.assertEqual(self.chat().stdout, f.read())


class HomePathCase(BatchCase):
    def home_log(self):
        """home-in-quote.jsonl.in with `{home}` set to the HOME of the print."""
        with open(HOME_IN_QUOTE, encoding="utf-8") as f:
            text = f.read().replace("{home}", self.tmp)
        path = os.path.join(self.tmp, "home-in-quote.jsonl")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path


class HomePathTest(HomePathCase):
    """Scenario "A home path in a quote": the quote of a waiting proposal holds the home folder path."""

    def test_the_exit_code_is_1_and_the_output_is_empty(self):
        # Delivered early by S1 (the batch print). Break check: `if refuse_home_path(text):` made
        # `if False and refuse_home_path(text):` in batch() of skills/context/context-print.py turns it red on the
        # exit code (0 != 1).
        done = self.batch(self.home_log())
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(key_lines(done.stderr), [])

    def test_the_chat_form_also_exits_1_and_writes_nothing(self):
        # Requirement text: the batch print checks its output, in either form, before it writes.
        done = self.batch(self.home_log(), "--chat")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")


class ResumeProposalsTest(BatchCase):
    """Scenario "The resume print lists the proposals that wait": two proposals and a confirm that names one
    (confirmed-and-waiting.jsonl: the `want` waits, the `like` is confirmed). The spec gives no line form; the
    test takes a line that holds the type and the summary."""

    def resume(self):
        shutil.copy(CONFIRMED_AND_WAITING, os.path.join(self.run_dir, "log.jsonl"))
        done = subprocess.run([sys.executable, PRINT, "resume", "--run", self.run_dir], capture_output=True,
                              text=True, env=self.env(), cwd=self.tmp, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def test_resume_lists_the_waiting_proposal_with_its_type_and_summary(self):
        lines = self.resume().splitlines()
        self.assertTrue([line for line in lines if WANT[1] in line and re.search(r"\bwant\b", line)],
                        "\n".join(lines))

    def test_resume_lists_the_waiting_proposal_and_not_the_confirmed_one(self):
        # The waiting `want` must be listed first, so that the absence of the confirmed `like` says that resume
        # leaves it out, and not that resume lists no proposal at all.
        text = self.resume()
        self.assertIn(WANT[1], text)
        self.assertNotIn(LIKE[1], text)


class DoneWhenTest(HomePathCase):
    """Done when: `context-print batch` prints a card only for a proposal of the phase that no confirm names, with
    the six choices, and a record that holds a home path makes it exit 1. done-when.jsonl holds a waiting
    proposal of `idea`, and in `build` (the default phase) a waiting `want` and a confirmed `like`."""

    def test_one_card_for_the_waiting_proposal_of_the_phase_with_the_six_choices(self):
        done = self.batch(DONE_WHEN)
        self.assertEqual(done.returncode, 0, done.stderr)
        cards = cards_of(done.stdout)
        self.assertEqual([c[0] for c in cards if c], [first_line(WANT)], done.stdout)
        self.assertEqual([line[len("- [ ] "):] for line in cards[0] if line.startswith("- [ ] ")], CHOICES)

    def test_a_record_that_holds_a_home_path_makes_it_exit_1(self):
        # Delivered early by S1 (the batch print). Break check: `if refuse_home_path(text):` made
        # `if False and refuse_home_path(text):` in batch() of skills/context/context-print.py turns it red on the
        # exit code (0 != 1).
        done = self.batch(self.home_log())
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")



# Fix round 1 (after verify pass 1).

# The proposal of one-waiting-unsure.jsonl: (type, summary), and its quote.
UNSURE = ("unsure", "The wombat notes go in the margin")
UNSURE_QUOTE = "The wombat notes go in the margin, I think."


def type_lines(lines, choice_lines):
    """The lines of a card beyond its first line, its quote and its choices that say the owner's own words set the
    type: a line that holds `own words` and `type`, in any case."""
    rest = [line for line in lines[1:] if line.strip() and line != UNSURE_QUOTE and line not in choice_lines]
    return [line for line in rest if "own words" in line.lower() and "type" in line.lower()]


class UnsureCardTest(BatchCase):
    """Scenario "The card of an unsure proposal": the batch printed for one waiting proposal of type `unsure`."""

    def test_the_card_holds_the_six_choices_and_a_line_that_says_the_owners_own_words_set_the_type(self):
        card = self.one_card(ONE_WAITING_UNSURE)
        self.assertEqual(card[0], first_line(UNSURE), "\n".join(card))
        choices = [line[len("- [ ] "):] for line in card if line.startswith("- [ ] ")]
        self.assertEqual(choices, CHOICES, "\n".join(card))
        choice_lines = ["- [ ] %s" % choice for choice in CHOICES]
        self.assertTrue(type_lines(card, choice_lines), "\n".join(card))

    def test_the_chat_card_holds_a_line_that_says_the_owners_own_words_set_the_type(self):
        # Requirement text: the card of an `unsure` proposal says it; the chat form is a form of the same card.
        done = self.batch(ONE_WAITING_UNSURE, "--chat")
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = done.stdout.splitlines()
        self.assertEqual(lines[:1], [first_line(UNSURE)], done.stdout)
        choice_lines = ["%s. %s" % (letter, choice) for letter, choice in zip("abcdef", CHOICES)]
        self.assertEqual([line for line in lines if line in choice_lines], choice_lines, done.stdout)
        self.assertTrue(type_lines(lines, choice_lines), done.stdout)



# Change context-leads, slice S7 (The search in the batch card and the net).
#
# Expected values come from the requirement "The batch card shows a May repeat line" of the spec context-search
# of the change context-leads (openspec/changes/context-leads/specs/context-search/spec.md) and from the block
# "The prints" of its interface sheet (## Interface sheet in openspec/changes/context-leads/design.md): a card of
# a waiting proposal holds a `May repeat` line when the search, run at print time over the project, finds an
# earlier record, and none otherwise.
#
# The fixture project maintainer/fixtures/context/batch/may-repeat/ (made-up text) holds two run folders. The
# earlier run `otter-den` holds a `like` whose text is "use the writing-for-agents skill when writing skills"
# and a `want` that shares no word with the proposals. The run of the call, `heron-nest`, holds a `started`
# event of the step `build` and two waiting proposals of that phase: a `like` whose quote shares its key words
# with the earlier `like` ("Always load writing-for-agents before you edit skills."), and a `want` about wombats
# that shares no word with any other record, so the only record that matches it is the proposal itself. The
# project is copied to a scratch project folder `runs/acme`, so the run folders of the project are the folders
# next to the `--run` folder. CONTEXT_MODEL names the stub model command `model-fail`, which records its call
# and fails, so no print reaches a model whether it reranks or not.

MAY_REPEAT = os.path.join(FIXTURES, "may-repeat")
MODEL_FAIL = os.path.join(ROOT, "maintainer", "fixtures", "context", "propose", "model-fail")
NO_CANDIDATES = os.path.join(ROOT, "maintainer", "fixtures", "context", "propose", "no-candidates.json")
SEARCH = os.path.join(ROOT, "skills", "context", "context-search.py")
REPEAT_RUN, EARLIER_RUN = "heron-nest", "otter-den"
EARLIER_LIKE_TEXT = "use the writing-for-agents skill when writing skills"
REPEATING = ("like", "Load writing-for-agents before each skill edit")
REPEATING_QUOTE = "Always load writing-for-agents before you edit skills."
LONE = ("want", "Wombats graze beside ponds at dawn")
LONE_QUOTE = "wombats graze near ponds at dawn"
LONE_ID = "r-6sq5m4apwomb"


def may_repeat_lines(card):
    """The lines of a card that hold `May repeat`."""
    return [line for line in card if "May repeat" in line]


class MayRepeatCase(BatchCase):
    """A scratch project `acme` that holds the run folders of the fixture project may-repeat."""

    def setUp(self):
        super().setUp()
        self.project = os.path.join(self.tmp, "runs", "acme")
        shutil.copytree(MAY_REPEAT, self.project)
        self.repeat_run = os.path.join(self.project, REPEAT_RUN)
        self.work = os.path.join(self.tmp, "work")
        os.makedirs(self.work)

    def env(self):
        env = super().env()
        env["CONTEXT_MODEL"] = shlex.join([sys.executable, MODEL_FAIL, os.path.join(self.tmp, "model-calls.jsonl"),
                                         NO_CANDIDATES])
        return env

    def project_batch(self, *args):
        done = subprocess.run([sys.executable, PRINT, "batch", "--run", self.repeat_run, *args], capture_output=True,
                              text=True, env=self.env(), cwd=self.work, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done

    def card_of(self, done, proposal):
        """The card of the batch print whose first line names the proposal."""
        found = [card for card in cards_of(done.stdout) if card and card[0] == first_line(proposal)]
        self.assertEqual(len(found), 1, done.stdout)
        return found[0]


class RepeatingProposalTest(MayRepeatCase):
    """Scenario "A proposal that repeats an earlier record": a waiting proposal has a quote that shares its key
    words with a `like` of an earlier run."""

    def test_its_card_holds_a_may_repeat_line_that_names_that_like_and_its_run(self):
        card = self.card_of(self.project_batch(), REPEATING)
        lines = may_repeat_lines(card)
        self.assertTrue(lines, "\n".join(card))
        self.assertTrue([line for line in lines if EARLIER_LIKE_TEXT in line and EARLIER_RUN in line],
                        "\n".join(card))

    def test_the_card_with_a_may_repeat_line_still_shows_no_record_id_guard(self):
        # Guard, scenario "The choices of a card" of change context-capture: a card shows no record id, so the
        # May repeat line names the earlier record by what it says and not by its id.
        done = self.project_batch()
        self.card_of(done, REPEATING)
        self.assertIsNone(ID.search(done.stdout), done.stdout)


class NoEarlierRecordTest(MayRepeatCase):
    """Scenario "A proposal with no earlier record": the waiting `want` about wombats shares no word with any
    other record. The waiting `like` of the same print, which repeats an earlier `like`, is the control: its card
    holds the line, so the absence on the `want` says that the search found nothing, and not that the print
    searches at all."""

    def test_its_card_holds_no_may_repeat_line(self):
        done = self.project_batch()
        self.assertTrue(may_repeat_lines(self.card_of(done, REPEATING)), done.stdout)
        self.assertEqual(may_repeat_lines(self.card_of(done, LONE)), [], done.stdout)


class NotItselfTest(MayRepeatCase):
    """Scenario "A proposal does not repeat itself": the only record of the project that matches the waiting
    `want` about wombats is the proposal itself, as `context-search find --all` on its words shows."""

    def test_the_only_match_is_the_proposal_itself_and_its_card_holds_no_may_repeat_line(self):
        search = subprocess.run([sys.executable, SEARCH, "find", "--run", self.repeat_run, "--all",
                                 "%s %s" % (LONE[1], LONE_QUOTE)], capture_output=True, text=True, input="",
                                env=self.env(), cwd=self.work, timeout=60)
        self.assertEqual(search.returncode, 0, search.stderr)
        self.assertEqual([line.split()[0] for line in search.stdout.splitlines() if line.strip()], [LONE_ID],
                         search.stdout)
        done = self.project_batch()
        self.assertTrue(may_repeat_lines(self.card_of(done, REPEATING)), done.stdout)
        self.assertEqual(may_repeat_lines(self.card_of(done, LONE)), [], done.stdout)


# Fix round 1 of context-leads, verify findings 2 and 3.
#
# Expected values come from the requirement "An earlier record counts when it shares two words" of the spec
# context-search of the change context-leads: an earlier record counts for a `May repeat` line only when it shares
# at least two words with the proposal, after the common words of a fixed list (such as `the`, `this` and `and`)
# are set aside before any word is reduced to its stem; no `proposal` record counts as an earlier record.
#
# The fixture project maintainer/fixtures/context/batch/two-words/ (made-up text) holds two run folders. The earlier
# run `badger-sett` (2026-12-01) holds three likes: "keep this table", "the meadow tunnels flood" and "the burrow
# map legend stays readable". The run of the call, `fox-earth` (2026-12-08), holds a `started` event of the step
# `build` and five waiting proposals of that phase, each with a quote in the same words as its summary, written in
# this order:
#
# - TABLE "Remove this table": shares with "keep this table" only `table` and the common word `this`.
# - DIG "Badgers dig deep tunnels": shares one word, `tunnels`, with "the meadow tunnels flood".
# - MUDDY "Otters slide down muddy banks", then ICY "Otters slide on icy rivers": the two share `otters` and
#   `slide`, and share no word with any other record.
# - LEGEND "Keep the burrow map legend" (quote "the burrow map legend must stay"): shares `burrow`, `map` and
#   `legend` with "the burrow map legend stays readable". It is the control of each test: its card holds a
#   `May repeat` line, so a card with none says the rule held, and not that the print searches nothing.

TWO_WORDS = os.path.join(FIXTURES, "two-words")
TWO_WORDS_RUN, TWO_WORDS_EARLIER = "fox-earth", "badger-sett"
TABLE = ("like", "Remove this table")
DIG = ("want", "Badgers dig deep tunnels")
MUDDY = ("like", "Otters slide down muddy banks")
ICY = ("like", "Otters slide on icy rivers")
LEGEND = ("like", "Keep the burrow map legend")
LEGEND_LIKE_TEXT = "the burrow map legend stays readable"
TUNNELS_LIKE = "r-6sq3k2atunnl"
MUDDY_ID = "r-6sq5m4botter"


class TwoWordsCase(MayRepeatCase):
    """A scratch project `acme` that holds the run folders of the fixture project two-words."""

    def setUp(self):
        BatchCase.setUp(self)
        self.project = os.path.join(self.tmp, "runs", "acme")
        shutil.copytree(TWO_WORDS, self.project)
        self.repeat_run = os.path.join(self.project, TWO_WORDS_RUN)
        self.work = os.path.join(self.tmp, "work")
        os.makedirs(self.work)

    def search_hits(self, text):
        """The ids of the hits of `context-search find --all` on the text, from the run of the call."""
        done = subprocess.run([sys.executable, SEARCH, "find", "--run", self.repeat_run, "--all", text],
                              capture_output=True, text=True, input="", env=self.env(), cwd=self.work, timeout=60)
        self.assertEqual(done.returncode, 0, done.stderr)
        return [line.split()[0] for line in done.stdout.splitlines() if line.strip()]

    def assert_control_repeats(self, done):
        lines = may_repeat_lines(self.card_of(done, LEGEND))
        self.assertTrue([line for line in lines if LEGEND_LIKE_TEXT in line and TWO_WORDS_EARLIER in line],
                        done.stdout)


class CommonWordTest(TwoWordsCase):
    """Scenario "A common word is not counted": a waiting proposal "remove this table" and a `like` "keep this
    table" of an earlier run share only the word `table` and the common word `this`."""

    def test_this_is_set_aside_before_the_stem_so_one_shared_word_gives_no_may_repeat_line(self):
        """Fails when the common words are set aside after the stem, so that `this` (stem `thi`) counts as a second shared word and the card of "remove this table" names "keep this table"."""
        done = self.project_batch()
        self.assert_control_repeats(done)
        self.assertEqual(may_repeat_lines(self.card_of(done, TABLE)), [], done.stdout)


class OneSharedWordTest(TwoWordsCase):
    """Scenario "One shared word is no repeat": a waiting proposal shares only one word with a `like` of an earlier
    run. Guard: the code holds the rule already."""

    def test_a_like_that_the_search_finds_on_one_word_gives_no_may_repeat_line_guard(self):
        """Fails when one shared word is enough for a `May repeat` line, so the card of "Badgers dig deep tunnels" names "the meadow tunnels flood", which the search finds on `tunnels` alone."""
        self.assertIn(TUNNELS_LIKE, self.search_hits("%s %s" % (DIG[1], DIG[1].lower())))
        done = self.project_batch()
        self.assert_control_repeats(done)
        self.assertEqual(may_repeat_lines(self.card_of(done, DIG)), [], done.stdout)


class AnotherProposalTest(TwoWordsCase):
    """Scenario "Another proposal is never named": a waiting proposal shares two words with another waiting
    proposal and with no other record. The other proposal is written before it, so only the rule that no
    `proposal` counts keeps it off the card. Guard: the code holds the rule already."""

    def test_an_earlier_waiting_proposal_that_shares_two_words_gives_no_may_repeat_line_guard(self):
        """Fails when a `proposal` counts as an earlier record, so the card of "Otters slide on icy rivers" names "Otters slide down muddy banks", written before it in the same run."""
        self.assertIn(MUDDY_ID, self.search_hits("%s %s" % (ICY[1], ICY[1].lower())))
        done = self.project_batch()
        self.assert_control_repeats(done)
        self.assertEqual(may_repeat_lines(self.card_of(done, ICY)), [], done.stdout)
        self.assertEqual(may_repeat_lines(self.card_of(done, MUDDY)), [], done.stdout)


if __name__ == "__main__":
    unittest.main()
