"""Tests of the word `slice` of skills/context/context-send.py (slice S1 of build-verify-reports), run as a
subprocess.

The seam is The send command of the seam map of design.md: the command line of `context-send`, run on a
temporary run folder and change folder, with the stand-in program maintainer/fixtures/context/send/plannotator
named by CONTEXT_PLANNOTATOR. Expected values come from the delta spec context-send of the change (requirement
The word slice sends the summary of a finished slice) and from the block The send command of its interface
sheet. The text of each summary is made up.

The scratch checkout, the run folder, the fake `plannotator` of the search path and the stand-in come from the
helpers of maintainer/test_context_send.py, which this file imports so that its own tests run in seconds. The
run folder is named `my-run`, so its change folder is `openspec/changes/my-run/` of the scratch checkout.

Assumptions:
- The slices of a change are the headings `### S<n>: <title>` of the section `## Slices` of its `design.md`,
  and the section of slice S<n> in `tasks.md` is the section `## <n>. <title>`, as the checklist of the
  command reads them today (the helpers `design_text` and `tasks_text` of the imported file).
- The run is a build run with a thread: its Idea phase ended and its build started. The spec does not say
  whether the word needs either; a run of a build is where the word is used.
- The key of a message is the field `idempotency_key` of the JSON on standard input of the stand-in, as the
  word `ask` sends it today.
- The first line of the body is its first line that is not blank. "In bold" is a line that starts and ends
  with `**`. It names the slice by the word `S2`.
- "The text of the summary" is the text of `slices/S2.md` with its blank lines at the start and the end left
  out, found as one piece in the body.
- The progress line is the last line of the body that is not blank (the interface sheet gives the order: the
  first line, the slice diagram, the summary, the progress line; decisions.md: "the progress line of today as
  its last line").
- "The body of the message" on standard output, in the print mode, with the switch off and in a shell with no
  session, is a text that holds the summary and the progress line; the tests do not ask for the first line
  there, so that the switch off may print the chat form of it.
- Each summary holds a line `Departures: none` and fewer than 250 words of prose, so that the limits of slice
  S2 do not refuse it later.
- With `--print` the checks run all the same (the interface sheet: "The checks run all the same").

The tests of slice S2 (the classes from SummaryLimitsBase down) take their counts from the requirement A
summary that breaks a limit is refused and from the block The send command of the interface sheet: prose is
every line outside a fenced block, a word is a run of characters between spaces that holds a letter or a
digit, a diagram is a block fenced as `mermaid`, a snippet is any other fenced block, and its lines are those
between its fences. Each summary is built from sentences whose words are counted by hand in their comments.

Assumptions of slice S2:
- The fence lines of a block (```mermaid, ```) are part of the block and no prose: the scenario A diagram and
  a snippet are not counted sends 250 words of prose with two blocks, which four fence lines counted as
  prose would push over the limit.
- "Standard error holds one line" is one line that is not blank; a refusal for one cause writes no other line.
- The line of a cause names its limit and its count as numerals (`250` and `251`, `15` and `16`); the line of
  the diagrams and of the snippets names the limit as `1` or `one` and the count as `2` or `two`
  (decisions.md: "Each cause is one line on standard error with its count").
- The line that asks for the line on departures names it as `Departures:`.
- "Standard output holds no message" is a standard output that holds neither the text of the summary nor the
  progress line.
"""
import json
import os
import re
import unittest

from maintainer import test_context_send as base

SLICE_MESSAGE = "msg_01HXSLICESUMMARY000000000"
SUMMARY = ("The night report now reads every sighting of the camera trap and sorts them by the hour.\n"
           "\n"
           "A ranger opens the report and sees the wombats of the night in the order they came.\n"
           "\n"
           "Departures: none\n")
OTHER_SUMMARY = ("The night report now groups the sightings by the burrow they came from.\n"
                 "\n"
                 "Departures: none\n")
# Four slices and sixteen tasks, seven of them ticked, every box of the section of S2 ticked.
FOUR_SLICES_S2_DONE = [(3, 4), (4, 4), (0, 4), (0, 4)]
PROGRESS_S2 = "S2 of 4 done · 7/16 tasks"


def lines_of(text):
    return [ln for ln in text.splitlines() if ln.strip()]


class SliceBase(base.ChecklistBase):
    def slice_ready(self, sections=FOUR_SLICES_S2_DONE, summaries=None):
        """A build run with a thread, its change folder with one slice and one section for each
        `(ticked, total)` of `sections`, the summary file of each slice that `summaries` names, and the
        stand-in set to take one message as SLICE_MESSAGE."""
        self.start()
        self.link()
        self.event("ended", "idea")
        self.event("started", "build")
        self.change_folder(list(sections))
        for name, text in (summaries if summaries is not None else {"S2": SUMMARY}).items():
            self.summary_file(name, text)
        self.answer({"result": base.result([], message=SLICE_MESSAGE)})

    def summary_file(self, name, text):
        folder = os.path.join(self.repo, "openspec", "changes", "my-run", "slices")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, name + ".md"), "w", encoding="utf-8") as f:
            f.write(text)

    def slice(self, name, *extra, env=None):
        return self.send("slice", name, "--run", self.run_dir, *extra, env=env)

    def one_message(self, done):
        calls = self.message_calls()
        self.assertEqual(len(calls), 1, done.stdout + done.stderr)
        return self.sent_json(calls[0])

    def assert_body_printed(self, done, summary=SUMMARY, progress=PROGRESS_S2):
        self.assertIn(summary.strip(), done.stdout, done.stdout + done.stderr)
        self.assertIn(progress, done.stdout, done.stdout + done.stderr)

    def assert_refused(self, done, code=1):
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        self.assert_not_called()


class SecondOfFourSlicesTest(SliceBase):
    def setUp(self):
        super().setUp()
        self.slice_ready()
        self.done = self.slice("S2")

    def test_plannotator_receives_one_message_to_the_thread_of_the_run(self):
        # Scenario: The second of four slices is finished
        # Fails when: `slice S2` on a finished slice with its summary sends no message, more than one, or
        # one that is not a reply in the thread of the run, or exits other than 0.
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        calls = self.message_calls()
        self.assertEqual(len(calls), 1, self.done.stdout + self.done.stderr)
        self.assertEqual(calls[0]["argv"], ["inbox", "call", "--session", base.SESSION, "send_message", "-"])
        self.assertEqual(self.sent_json(calls[0]).get("reply_to"), base.THREAD)

    def test_the_first_line_of_the_body_is_in_bold_and_names_s2(self):
        # Scenario: The second of four slices is finished
        # Fails when: the first line of the body that goes out is not in bold, or does not name the slice S2.
        body = self.one_message(self.done)["body"]
        first = lines_of(body)[0]
        self.assertRegex(first, r"\A\*\*.+\*\*\s*\Z", body)
        self.assertRegex(first, r"\bS2\b", body)

    def test_the_body_holds_the_text_of_the_summary(self):
        # Scenario: The second of four slices is finished
        # Fails when: the body that goes out lacks the text of `slices/S2.md`, or holds it changed.
        body = self.one_message(self.done)["body"]
        self.assertIn(SUMMARY.strip(), body)

    def test_the_last_line_of_the_body_is_the_progress_line(self):
        # Scenario: The second of four slices is finished
        # Fails when: the body lacks the line `S2 of 4 done · 7/16 tasks` as its last line: a wrong count of
        # slices or of tasks, a count of the boxes of the section of S2 alone, or the line placed before the
        # summary.
        body = self.one_message(self.done)["body"]
        self.assertEqual(lines_of(body)[-1].strip(), PROGRESS_S2, body)

    def test_standard_output_holds_one_line_with_the_word_slice_and_the_message_id(self):
        # Scenario: The second of four slices is finished
        # Fails when: standard output after a send is not the one line `slice <message id>`, with the id that
        # Plannotator gave.
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        self.assertEqual(self.done.stdout.splitlines(), ["slice %s" % SLICE_MESSAGE])


class LastSliceOfTheChangeTest(SliceBase):
    def test_the_fourth_of_four_slices_is_sent(self):
        # Scenario: A name that is no slice of the change (the edge inside the rule: the last slice)
        # Fails when: `slice S4` in a change of four slices, with S4 finished and its summary written, is
        # refused as no slice of the change (an edge counted one short).
        self.slice_ready(sections=[(4, 4), (4, 4), (4, 4), (4, 4)], summaries={"S4": SUMMARY})
        done = self.slice("S4")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        body = self.one_message(done)["body"]
        self.assertEqual(lines_of(body)[-1].strip(), "S4 of 4 done · 16/16 tasks", body)


class SecondRunTest(SliceBase):
    def keys_of_two_runs(self, second_summary=SUMMARY, second_slice="S2"):
        self.slice_ready(sections=[(4, 4), (4, 4), (0, 4), (0, 4)], summaries={"S1": SUMMARY, "S2": SUMMARY})
        first = self.slice("S2")
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        self.summary_file(second_slice, second_summary)
        second = self.slice(second_slice)
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        calls = self.message_calls()
        self.assertEqual(len(calls), 2, first.stdout + first.stderr + second.stdout + second.stderr)
        keys = [self.sent_json(c).get("idempotency_key") for c in calls]
        for key in keys:
            self.assertIsInstance(key, str, "a send holds no idempotency_key: %s" % calls)
            self.assertTrue(key.strip(), calls)
        return keys

    def test_the_same_slice_with_the_same_summary_gives_the_same_key(self):
        # Scenario: A second run posts no second message
        # Fails when: the two runs of `slice S2` with the same summary give Plannotator no key, or two
        # different keys (a key made from the time or from a count), so that the second run posts again.
        first, second = self.keys_of_two_runs()
        self.assertEqual(first, second)

    def test_a_changed_summary_gives_another_key(self):
        # Scenario: A second run posts no second message (the rule: the key is made from the summary)
        # Fails when: a run of `slice S2` after its summary changed gives the same key as before, so that
        # Plannotator drops the new summary as a replay.
        first, second = self.keys_of_two_runs(second_summary=OTHER_SUMMARY)
        self.assertNotEqual(first, second)

    def test_another_slice_with_the_same_summary_gives_another_key(self):
        # Scenario: A second run posts no second message (the rule: the key is made from the slice)
        # Fails when: `slice S1` with the same text as the summary of S2 gives the same key as `slice S2`, so
        # that Plannotator drops the message of S1 as a replay.
        first, second = self.keys_of_two_runs(second_slice="S1")
        self.assertNotEqual(first, second)


class PrintModeTest(SliceBase):
    def test_print_prints_the_body_and_sends_nothing(self):
        # Scenario: The print mode sends nothing
        # Fails when: `slice S2 --print` calls Plannotator, or prints no body with the summary and the
        # progress line, or exits other than 0.
        self.slice_ready()
        done = self.slice("S2", "--print")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_body_printed(done)
        self.assert_not_called()

    def test_print_still_refuses_a_slice_with_an_open_task(self):
        # Scenario: The print mode sends nothing (the rule of the interface sheet: the checks run all the
        # same)
        # Fails when: `slice S2 --print` on a slice with an open box prints the body and exits 0, so that a
        # drafter that checks its file with the print mode is not told that the slice is not finished.
        self.slice_ready(sections=[(3, 4), (3, 4), (0, 4), (0, 4)])
        done = self.slice("S2", "--print")
        self.assert_refused(done)


class PlannotatorOffTest(SliceBase):
    def test_the_switch_off_prints_the_body_and_exits_0(self):
        # Scenario: A summary with Plannotator off
        # Fails when: `slice S2` with `global.plannotator: off` calls Plannotator, prints no body with the
        # summary and the progress line, or exits other than 0.
        self.slice_ready()
        self.switch_off()
        done = self.slice("S2")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_body_printed(done)
        self.assert_not_called()


class NoSessionTest(SliceBase):
    def test_a_shell_with_no_session_prints_the_body_and_sends_nothing(self):
        # Scenario: A shell that names no session
        # Fails when: `slice S2` in a shell with no CLAUDE_CODE_SESSION_ID calls Plannotator, prints no body
        # with the summary and the progress line, or exits other than 0.
        self.slice_ready()
        done = self.slice("S2", env=self.no_session_env())
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_body_printed(done)
        self.assert_not_called()


class NoSummaryFileTest(SliceBase):
    def test_a_missing_summary_file_is_named_and_nothing_is_sent(self):
        # Scenario: No summary file
        # Fails when: `slice S2` with no `slices/S2.md` in the change folder sends a message, exits other
        # than 1, or does not name the file `slices/S2.md` on standard error.
        self.slice_ready(summaries={})
        done = self.slice("S2")
        self.assert_refused(done)
        self.assertIn(os.path.join("slices", "S2.md"), done.stderr)

    def test_the_summary_of_another_slice_does_not_stand_in(self):
        # Scenario: No summary file
        # Fails when: `slice S2` reads the summary of another slice, or any file of `slices/`, when
        # `slices/S2.md` is missing, and sends it.
        self.slice_ready(sections=[(4, 4), (4, 4), (0, 4), (0, 4)], summaries={"S1": SUMMARY})
        done = self.slice("S2")
        self.assert_refused(done)
        self.assertIn(os.path.join("slices", "S2.md"), done.stderr)


class NoSliceOfTheChangeTest(SliceBase):
    def assert_names_the_slices(self, name):
        self.slice_ready(summaries={name: SUMMARY})
        done = self.slice(name)
        self.assert_refused(done)
        for known in ("S1", "S2", "S3", "S4"):
            self.assertRegex(done.stderr, r"\b%s\b" % known, done.stderr)
        return done

    def test_s9_in_a_change_of_four_slices_names_the_four_slices(self):
        # Scenario: A name that is no slice of the change
        # Fails when: `slice S9` in a change of four slices, with a file `slices/S9.md`, sends a message,
        # exits other than 1, or does not name S1, S2, S3 and S4 on standard error.
        self.assert_names_the_slices("S9")

    def test_s5_the_first_name_past_the_last_slice_is_refused(self):
        # Scenario: A name that is no slice of the change (the edge outside the rule: one past the last)
        # Fails when: `slice S5` in a change of four slices is taken as a slice (an edge counted one long),
        # sends a message, or exits other than 1.
        self.assert_names_the_slices("S5")


class SliceWithAnOpenTaskTest(SliceBase):
    def test_a_slice_with_one_open_box_is_not_finished(self):
        # Scenario: A slice with an open task
        # Fails when: `slice S2` while the section of S2 in `tasks.md` holds one open box among four sends a
        # message, exits other than 1, or does not say on standard error that the slice is not finished.
        self.slice_ready(sections=[(4, 4), (3, 4), (0, 4), (0, 4)])
        done = self.slice("S2")
        self.assert_refused(done)
        self.assertRegex(done.stderr.lower(), r"not finished|unfinished|open (task|box)", done.stderr)

    def test_the_open_box_of_another_slice_does_not_count(self):
        # Scenario: A slice with an open task (the edge inside the rule: the boxes of S2 alone count)
        # Fails when: `slice S2`, with every box of S2 ticked and open boxes in the sections of S1 and S3, is
        # refused as not finished, because the boxes of the whole of `tasks.md` were counted.
        self.slice_ready(sections=[(3, 4), (4, 4), (0, 4), (0, 4)])
        done = self.slice("S2")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(len(self.message_calls()), 1, done.stdout + done.stderr)


class NameInAnotherFormTest(SliceBase):
    def assert_wrong_form(self, name):
        self.slice_ready()
        done = self.slice(name)
        self.assert_refused(done, code=2)
        self.assertIn("S<n>", done.stderr)

    def test_slice_two_names_the_form_and_exits_2(self):
        # Scenario: A name that has not the form of a slice
        # Fails when: `slice two` sends a message, exits other than 2, or does not name the form `S<n>` on
        # standard error.
        self.assert_wrong_form("two")

    def test_slice_s0_names_the_form_and_exits_2(self):
        # Scenario: A name that has not the form of a slice (the edge outside the rule: the number 0)
        # Fails when: `slice S0` is taken as a slice or refused as no slice of the change with exit 1, sends a
        # message, or does not name the form `S<n>` on standard error.
        self.assert_wrong_form("S0")

    def test_slice_s1_has_the_form_of_a_slice(self):
        # Scenario: A name that has not the form of a slice (the edge inside the rule: the number 1)
        # Fails when: `slice S1`, the first name of the form `S<n>`, on a finished slice with its summary, is
        # refused or exits other than 0.
        self.slice_ready(sections=[(4, 4), (0, 4), (0, 4), (0, 4)], summaries={"S1": SUMMARY})
        done = self.slice("S1")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), ["slice %s" % SLICE_MESSAGE])


class PlannotatorRefusesTest(SliceBase):
    def test_a_refused_send_writes_the_refusal_and_exits_1(self):
        # Scenario: Plannotator refuses the message of a slice
        # Fails when: a send of `slice S2` that Plannotator refuses exits other than 1, lacks the code or the
        # words of the refusal on standard error, or prints a line with the word `slice` on standard output.
        self.slice_ready()
        self.answer(base.SESSION_MISMATCH)
        done = self.slice("S2")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(base.SESSION_MISMATCH["code"], done.stderr)
        self.assertIn(base.SESSION_MISMATCH["message"], done.stderr)
        self.assertFalse([ln for ln in done.stdout.splitlines() if re.search(r"\bslice\b", ln)], done.stdout)
        self.assertTrue(self.message_calls(), "no send reached Plannotator: %s" % json.dumps(self.calls()))


# The sentences of the summaries of slice S2, each with its words counted by hand.
TEN = "The ranger counts the wombats that leave the burrow tonight."  # 10 words
NINE = "A camera trap marks each one with its hour."  # 9 words
EIGHT = "The report sorts them in that order now."  # 8 words
DEPARTURES = "Departures: none"  # 2 words
PROGRESS_S1 = "S1 of 4 done · 4/16 tasks"
S1_DONE = [(4, 4), (0, 4), (0, 4), (0, 4)]


def prose(tens, last=None, departures=True):
    """Prose of `tens` sentences TEN, four to a paragraph, then the sentence `last`, then the line
    DEPARTURES where `departures` holds. Its words are 10 * tens, plus those of `last`, plus 2."""
    lines = []
    for i in range(tens):
        lines.append(TEN)
        if i % 4 == 3:
            lines.append("")
    if last:
        lines += [last, ""]
    if departures:
        lines.append(DEPARTURES)
    return "\n".join(lines) + "\n"


PROSE_250 = prose(24, EIGHT)  # 240 + 8 + 2 = 250 words
PROSE_251 = prose(24, NINE)  # 240 + 9 + 2 = 251 words
PROSE_300_NO_DEPARTURES = prose(30, departures=False)  # 300 words, no line on departures
SHORT_PROSE = ("The night report now sorts the sightings by the hour.\n"
               "\n"
               "Departures: none\n")  # 12 words

# A diagram of six lines, and the words of each line of a snippet: had a block been counted as prose, each
# would push a summary of 250 words over the limit.
DIAGRAM = ("```mermaid\n"
           "flowchart LR\n"
           "  A[The camera trap writes a sighting] --> B[The report reads every sighting]\n"
           "  B --> C[The report sorts the sightings by the hour]\n"
           "  C --> D[The ranger reads the night in order]\n"
           "  D --> E[The ranger marks the burrow on the map]\n"
           "```\n")
SNIPPET_LINE = "sightings.sort(key=lambda s: s.hour)  # sort the sightings of the night by the hour"


def snippet(lines, fence="```python"):
    """A fenced block that is no diagram, with `lines` lines between its fences."""
    return fence + "\n" + "".join("%s  # line %d\n" % (SNIPPET_LINE, i + 1) for i in range(lines)) + "```\n"


def stderr_lines(done):
    return [ln for ln in done.stderr.splitlines() if ln.strip()]


class SummaryLimitsBase(SliceBase):
    def slice_s1(self, summary, *extra):
        """`slice S1` on a finished S1 of four slices whose summary is `summary`."""
        self.slice_ready(sections=S1_DONE, summaries={"S1": summary})
        return self.slice("S1", *extra)

    def one_cause(self, done):
        """The one line on standard error of a refusal for one cause, after the exit 1 and no send."""
        self.assert_refused(done)
        lines = stderr_lines(done)
        self.assertEqual(len(lines), 1, done.stderr)
        return lines[0]

    def assert_sent(self, done, summary):
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), ["slice %s" % SLICE_MESSAGE])
        body = self.one_message(done)["body"]
        self.assertIn(summary.strip(), body)
        return body


class ProseOverTheLimitTest(SummaryLimitsBase):
    def test_251_words_of_prose_are_refused_with_the_limit_and_the_count(self):
        # Scenario: A summary of 251 words of prose
        # Fails when: `slice S1` on a summary of 251 words of prose sends a message, exits other than 1, or
        # writes no single line on standard error that names the limit 250 and the count 251.
        line = self.one_cause(self.slice_s1(PROSE_251))
        self.assertRegex(line, r"\b250\b", line)
        self.assertRegex(line, r"\b251\b", line)

    def test_250_words_of_prose_are_sent(self):
        # Scenario: A summary of 251 words of prose (the edge inside the rule: 250 words)
        # Fails when: a summary of exactly 250 words of prose is refused (a limit counted one short, or `<`
        # in place of `<=`).
        self.assert_sent(self.slice_s1(PROSE_250), PROSE_250)

    def test_a_run_of_marks_with_no_letter_or_digit_is_no_word(self):
        # Scenario: A summary of 251 words of prose (the rule of the interface sheet: a word holds a letter
        # or a digit)
        # Fails when: a summary of 250 words of prose and a line `— · — * —` is refused, because a run of
        # characters with no letter and no digit was counted as a word.
        summary = PROSE_250 + "\n— · — * —\n"
        self.assert_sent(self.slice_s1(summary), summary)

    def test_a_run_of_digits_is_a_word(self):
        # Scenario: A summary of 251 words of prose (the rule of the interface sheet: a run that holds a
        # digit is a word)
        # Fails when: a summary of 250 words of prose and a line `7/16` is sent, or refused with a count
        # other than 251, because a run of digits was not counted as a word.
        line = self.one_cause(self.slice_s1(PROSE_250 + "\n7/16\n"))
        self.assertRegex(line, r"\b250\b", line)
        self.assertRegex(line, r"\b251\b", line)


class BlocksAreNotCountedTest(SummaryLimitsBase):
    def test_250_words_with_one_diagram_and_one_snippet_of_15_lines_are_sent_whole(self):
        # Scenario: A diagram and a snippet are not counted
        # Fails when: `slice S1` on a summary of 250 words of prose, one block fenced as `mermaid` and one
        # other fenced block of 15 lines is refused (the words of a block or of its fence lines counted as
        # prose, or a snippet of 15 lines taken as over the limit), or the body that goes out lacks either
        # block whole.
        block = snippet(15)
        summary = PROSE_250 + "\n" + DIAGRAM + "\n" + block
        body = self.assert_sent(self.slice_s1(summary), summary)
        self.assertIn(DIAGRAM.strip(), body)
        self.assertIn(block.strip(), body)


class TwoDiagramsTest(SummaryLimitsBase):
    def test_two_mermaid_blocks_are_refused_with_the_limit_of_one_diagram(self):
        # Scenario: Two diagrams
        # Fails when: `slice S1` on a summary with two blocks fenced as `mermaid` sends a message, exits
        # other than 1, or writes no single line on standard error that names the diagrams, the limit of one
        # and the count of two.
        line = self.one_cause(self.slice_s1(SHORT_PROSE + "\n" + DIAGRAM + "\n" + DIAGRAM))
        self.assertRegex(line.lower(), r"diagram", line)
        self.assertRegex(line.lower(), r"\b(1|one)\b", line)
        self.assertRegex(line.lower(), r"\b(2|two)\b", line)

    def test_one_mermaid_block_and_one_snippet_are_no_two_diagrams(self):
        # Scenario: Two diagrams (the edge inside the rule: one diagram, and a snippet that is no diagram)
        # Fails when: a summary with one block fenced as `mermaid` and one fenced as `python` is refused as
        # two diagrams, because every fenced block was counted as a diagram.
        summary = SHORT_PROSE + "\n" + DIAGRAM + "\n" + snippet(3)
        self.assert_sent(self.slice_s1(summary), summary)


class TwoSnippetsTest(SummaryLimitsBase):
    def test_two_fenced_blocks_that_are_no_diagram_are_refused_with_the_limit_of_one_snippet(self):
        # Scenario: Two snippets
        # Fails when: `slice S1` on a summary with a block fenced as `python` and a block with a bare fence
        # sends a message, exits other than 1, or writes no single line on standard error that names the
        # snippets, the limit of one and the count of two (a bare fence not taken as a snippet included).
        line = self.one_cause(self.slice_s1(SHORT_PROSE + "\n" + snippet(3) + "\n" + snippet(3, fence="```")))
        self.assertRegex(line.lower(), r"snippet", line)
        self.assertRegex(line.lower(), r"\b(1|one)\b", line)
        self.assertRegex(line.lower(), r"\b(2|two)\b", line)

    def test_two_diagrams_are_no_two_snippets(self):
        # Scenario: Two snippets (the rule: a snippet is a fenced block that is no diagram)
        # Fails when: a summary with two blocks fenced as `mermaid` and no other block is refused with a line
        # on snippets, because a block fenced as `mermaid` was counted as a snippet too.
        done = self.slice_s1(SHORT_PROSE + "\n" + DIAGRAM + "\n" + DIAGRAM)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertNotRegex(done.stderr.lower(), r"snippet", done.stderr)


class SnippetOfSixteenLinesTest(SummaryLimitsBase):
    def test_a_snippet_of_16_lines_is_refused_with_the_limit_and_the_count(self):
        # Scenario: A snippet of 16 lines
        # Fails when: `slice S1` on a summary whose snippet holds 16 lines between its fences sends a message,
        # exits other than 1, or writes no single line on standard error that names the limit 15 and the
        # count 16 (the fence lines counted, giving 18, included).
        line = self.one_cause(self.slice_s1(SHORT_PROSE + "\n" + snippet(16)))
        self.assertRegex(line, r"\b15\b", line)
        self.assertRegex(line, r"\b16\b", line)

    def test_a_snippet_of_15_lines_is_sent(self):
        # Scenario: A snippet of 16 lines (the edge inside the rule: 15 lines)
        # Fails when: a snippet of exactly 15 lines between its fences is refused (the two fence lines
        # counted, or a limit counted one short).
        summary = SHORT_PROSE + "\n" + snippet(15)
        self.assert_sent(self.slice_s1(summary), summary)


class NoLineOnDeparturesTest(SummaryLimitsBase):
    def test_a_summary_with_no_line_on_departures_asks_for_it(self):
        # Scenario: No line on departures
        # Fails when: `slice S1` on a summary with no line that starts with `Departures:` sends a message,
        # exits other than 1, or writes no single line on standard error that asks for the line
        # `Departures:`.
        summary = "The night report now sorts the sightings by the hour.\n"
        line = self.one_cause(self.slice_s1(summary))
        self.assertIn("Departures:", line)

    def test_departures_inside_a_line_is_no_line_on_departures(self):
        # Scenario: No line on departures (the edge outside the rule: the word inside a line)
        # Fails when: a summary whose only `Departures:` stands inside a line, not at its start, is sent,
        # because the line was looked for anywhere in the text.
        summary = "The night report kept to the plan. Departures: none\n"
        line = self.one_cause(self.slice_s1(summary))
        self.assertIn("Departures:", line)


class TwoCausesAtOnceTest(SummaryLimitsBase):
    def test_print_on_300_words_and_no_departures_writes_two_lines_and_prints_no_message(self):
        # Scenario: Two causes at once
        # Fails when: `slice S1 --print` on a summary of 300 words of prose with no line on departures prints
        # the message, exits other than 1, stops at the first cause, or writes other than two lines on
        # standard error: one with the limit 250 and the count 300, one that asks for `Departures:`.
        done = self.slice_s1(PROSE_300_NO_DEPARTURES, "--print")
        self.assert_refused(done)
        lines = stderr_lines(done)
        self.assertEqual(len(lines), 2, done.stderr)
        words = [ln for ln in lines if re.search(r"\b250\b", ln) and re.search(r"\b300\b", ln)]
        departures = [ln for ln in lines if "Departures:" in ln]
        self.assertEqual(len(words), 1, done.stderr)
        self.assertEqual(len(departures), 1, done.stderr)
        self.assertNotEqual(words, departures, done.stderr)
        self.assertNotIn(TEN, done.stdout)
        self.assertNotIn(PROGRESS_S1, done.stdout)


# The tests of slice S3, the slice diagram. Their expected values come from the requirements The command
# draws the slices of a change and A stage opener goes out where the phase has one of the delta spec
# context-send, from the block The send command of the interface sheet of design.md, and from the decision
# "How does the send command draw the slices?" of decisions.md: one Mermaid flowchart from left to right, one
# box for each slice with its number and its name, in the form and the colours of the diagram of the stages.
# The colours of that diagram are the fills below: a stage done is green, the current stage yellow.
#
# Assumptions of slice S3:
# - "Marked as done" and "marked as current" are the fills of the diagram of the stages, by a class with a
#   `classDef` or by a `style` line; "no mark" is a box with no fill.
# - "Its number and its name" is a label that holds `S<n>` and the title of the heading `### S<n>: <title>`.
# - A change with no Slices section is a small change: each `## <n>.` section of its `tasks.md` is a slice
#   (the slice-build skill), so `slice S1` there is sent with the progress line `S1 of 2 done · 3/5 tasks`.
# - The opener of a build marks no slice as current (decisions.md: "the opener of a build marks only finished
#   slices").
DONE_FILL = "#d4edda"
NOW_FILL = "#fff3cd"
THREE_TITLES = base.SLICE_TITLES[:3]  # The first sighting, The night report, The second camera
CLASS_DEF = re.compile(r"^\s*classDef\s+([\w-]+)\s+(.+?)\s*;?\s*$", re.M)
FILL = re.compile(r"fill\s*:\s*(#[0-9A-Fa-f]{3,8})")


def mermaid_blocks(body):
    """The number of blocks of the body fenced as `mermaid`."""
    return len(re.findall(r"(?m)^```mermaid[ \t]*$", body))


def boxes_and_fills(diagram):
    """The labels of the boxes of a Mermaid flowchart in order, and the fills of each label: the fill of the
    `classDef` of each class it carries and of each `style` line of its box."""
    labels, marks = base.stages_and_marks(diagram)
    styles = {m.group(1): m.group(2) for m in CLASS_DEF.finditer(diagram)}
    fills = {}
    for label in labels:
        found = set()
        for mark in marks[label]:
            kind, _, value = mark.partition(":")
            text = styles.get(value, "") if kind == "class" else value
            found.update(f.lower() for f in FILL.findall(text))
        fills[label] = frozenset(found)
    return labels, fills


def write_small_change(repo, sections, design=True):
    """A change folder `my-run` whose `tasks.md` holds one section for each `(ticked, total)` of `sections`,
    and whose `design.md`, where `design` holds, has no `## Slices` section."""
    folder = os.path.join(repo, "openspec", "changes", "my-run")
    os.makedirs(folder)
    if design:
        with open(os.path.join(folder, "design.md"), "w", encoding="utf-8") as f:
            f.write("# Design: the camera trap\n\n## Context\n\nThe camera trap writes one sighting a night.\n\n"
                    "## Decisions\n\nThe report reads the sightings from one file.\n")
    with open(os.path.join(folder, "tasks.md"), "w", encoding="utf-8") as f:
        f.write(base.tasks_text(list(sections)))


class SliceDiagramAssertions:
    def slice_diagram(self, body):
        """The labels and the fills of the one Mermaid block of the body, after checking that the body holds
        exactly one, that it is a flowchart from left to right, and that it has one box for each of the three
        slices in order, each with its number and its name."""
        self.assertEqual(mermaid_blocks(body), 1, "the body holds no one Mermaid diagram:\n%s" % body)
        diagram = base.mermaid_of(body)
        self.assertRegex(diagram, r"(?m)^\s*(flowchart|graph)\s+LR\b", diagram)
        labels, fills = boxes_and_fills(diagram)
        self.assertEqual(len(labels), 3, diagram)
        for number, (label, title) in enumerate(zip(labels, THREE_TITLES), 1):
            self.assertRegex(label, r"\bS%d\b" % number, diagram)
            self.assertIn(title, label, diagram)
        return labels, fills, diagram

    def assert_fills(self, body, expected):
        """The slice diagram of the body gives slice S<n> the fills `expected[n - 1]`."""
        labels, fills, diagram = self.slice_diagram(body)
        self.assertEqual([fills[label] for label in labels], [frozenset(e) for e in expected], diagram)


class SecondOfThreeSlicesTest(SliceBase, SliceDiagramAssertions):
    def setUp(self):
        super().setUp()
        self.slice_ready(sections=[(4, 4), (4, 4), (0, 4)])
        self.done = self.slice("S2")

    def test_the_body_holds_one_diagram_of_the_three_slices_s1_done_s2_current_s3_unmarked(self):
        # Scenario: The second of three slices is finished
        # Fails when: the message of `slice S2` holds no Mermaid diagram or more than one, a diagram that is
        # no flowchart from left to right, a box short or over, a box without the number or the name of its
        # slice, the slices out of order, S1 not marked as done, S2 marked as done or not as current, or S3
        # with a mark.
        self.assertEqual(self.done.returncode, 0, self.done.stdout + self.done.stderr)
        self.assert_fills(self.one_message(self.done)["body"], [{DONE_FILL}, {NOW_FILL}, set()])

    def test_the_diagram_stands_after_the_first_line_and_before_the_summary(self):
        # Scenario: The second of three slices is finished
        # Fails when: the slice diagram of the message is not placed between the first line in bold and the
        # text of the summary (the order of the interface sheet: the first line, the slice diagram, the
        # summary, the progress line).
        body = self.one_message(self.done)["body"]
        fence = re.search(r"(?ms)^```mermaid[ \t]*\n.*?^```[ \t]*$", body)
        self.assertIsNotNone(fence, body)
        first = lines_of(body)[0]
        self.assertLess(body.index(first) + len(first), fence.start(), body)
        self.assertLess(fence.end(), body.index(SUMMARY.strip()), body)


class SliceWithOneOpenBoxIsNotDoneTest(SliceBase, SliceDiagramAssertions):
    def test_s1_and_s3_with_one_open_box_each_carry_no_mark(self):
        # Scenario: The second of three slices is finished (the edge of every box: one box open is first out
        # of the rule, so the slice is not done)
        # Fails when: in the message of `slice S2`, S1 or S3 with three of its four boxes ticked is marked
        # as done or as current, or S2 is not marked as current.
        self.slice_ready(sections=[(3, 4), (4, 4), (3, 4)])
        done = self.slice("S2")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_fills(self.one_message(done)["body"], [set(), {NOW_FILL}, set()])


class ChangeWithNoSlicesSectionTest(SliceBase):
    def small_change_s1(self, design=True):
        """`slice S1` in a build run whose change has a `tasks.md` of two sections, the first finished, and
        a design with no `## Slices` section (or no design where `design` is false)."""
        self.start()
        self.link()
        self.event("ended", "idea")
        self.event("started", "build")
        write_small_change(self.repo, [(3, 3), (0, 2)], design=design)
        self.summary_file("S1", SUMMARY)
        self.answer({"result": base.result([], message=SLICE_MESSAGE)})
        return self.slice("S1")

    def assert_sent_with_no_diagram(self, done):
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.splitlines(), ["slice %s" % SLICE_MESSAGE])
        body = self.one_message(done)["body"]
        self.assertIn(SUMMARY.strip(), body)
        self.assertEqual(lines_of(body)[-1].strip(), "S1 of 2 done · 3/5 tasks", body)
        self.assertEqual(mermaid_blocks(body), 0, body)

    def test_a_design_with_no_slices_section_sends_the_summary_and_the_progress_line_and_no_diagram(self):
        # Scenario: A change with no Slices section
        # Fails when: `slice S1` in a change whose design.md holds no `## Slices` section, with a tasks.md of
        # two sections, is refused or sends no message, or sends one that lacks the summary or the progress
        # line `S1 of 2 done · 3/5 tasks`, or holds a Mermaid diagram.
        self.assert_sent_with_no_diagram(self.small_change_s1())

    def test_a_change_with_no_design_sends_the_summary_and_the_progress_line_and_no_diagram(self):
        # Scenario: A change with no Slices section (a small change with no design.md at all)
        # Fails when: `slice S1` in a change with no design.md and a tasks.md of two sections is refused or
        # sends no message, or sends one that lacks the summary or the progress line, or holds a diagram.
        self.assert_sent_with_no_diagram(self.small_change_s1(design=False))


class BuildOpenerBase(base.OpenerOfAPhaseBase, SliceDiagramAssertions):
    def intake(self, sections, *extra):
        """`stage Intake` in a build run whose change has one slice for each `(ticked, total)` of
        `sections`; the body of the one opener that Plannotator received."""
        self.phase_started("build")
        self.change_folder(list(sections))
        done = self.stage("Intake", *extra)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return self.opener_body(done)


class BuildOfThreeSlicesOpensTest(BuildOpenerBase):
    def test_the_opener_draws_the_three_slices_with_no_mark(self):
        # Scenario: The build opens
        # Fails when: the opener of `stage Intake` in the build of a change of three slices with no ticked
        # box draws the six stages of the build, or a diagram that is not one flowchart from left to right
        # of the three slices in order with the number and the name of each, or marks any slice.
        self.assert_fills(self.intake([(0, 4)] * 3), [set(), set(), set()])

    def test_the_text_of_file_follows_the_slice_diagram(self):
        # Scenario: The build opens (the requirement: the slice diagram, then the text of `--file`)
        # Fails when: the opener of `stage Intake --file words.md` in a build of three slices lacks the
        # slice diagram or the text of words.md, or holds the text before the diagram.
        body = self.intake([(0, 4)] * 3, "--file", self.note_file(base.WORDS, name="words.md"))
        self.slice_diagram(body)
        words = base.WORDS.strip()
        self.assertIn(words, body)
        fence = re.search(r"(?ms)^```mermaid[ \t]*\n.*?^```[ \t]*$", body)
        self.assertLess(fence.end(), body.index(words), body)


class BuildThatResumesOpensTest(BuildOpenerBase):
    def test_s1_with_every_box_ticked_is_done_and_s2_and_s3_carry_no_mark(self):
        # Scenario: A build that resumes opens
        # Fails when: the opener of `stage Intake` in a build of three slices with every box of S1 ticked
        # does not mark S1 as done, marks S2 or S3, or marks a slice as current.
        self.assert_fills(self.intake([(4, 4), (0, 4), (0, 4)]), [{DONE_FILL}, set(), set()])

    def test_s1_with_one_open_box_carries_no_mark(self):
        # Scenario: A build that resumes opens (the edge of every box: one box open is first out of the
        # rule)
        # Fails when: the opener of a build whose S1 has three of its four boxes ticked marks S1 as done or
        # as current.
        self.assert_fills(self.intake([(3, 4), (0, 4), (0, 4)]), [set(), set(), set()])


class BuildOfAChangeWithNoSlicesSectionOpensTest(base.OpenerOfAPhaseBase):
    def test_a_design_with_no_slices_section_keeps_the_six_stages_with_intake_current(self):
        # Scenario: The build of a change with no Slices section opens (guard: the opener of today stays)
        # Fails when: the opener of `stage Intake` in the build of a change whose design.md holds no
        # `## Slices` section does not draw the six stages of the build in order with Intake marked as
        # current, for instance draws the sections of tasks.md as slices.
        self.phase_started("build")
        write_small_change(self.repo, [(0, 3), (0, 2)])
        done = self.stage("Intake")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_marked(self.opener_body(done), base.BUILD_STAGES, "Intake")

    def test_a_change_with_no_design_keeps_the_six_stages_with_intake_current(self):
        # Scenario: The build of a change with no Slices section opens (guard: a small change with no
        # design.md at all)
        # Fails when: the opener of `stage Intake` in the build of a change with no design.md does not draw
        # the six stages of the build in order with Intake marked as current.
        self.phase_started("build")
        write_small_change(self.repo, [(0, 3), (0, 2)], design=False)
        done = self.stage("Intake")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_marked(self.opener_body(done), base.BUILD_STAGES, "Intake")


# A section of tasks.md that is no slice of design.md: one of its two boxes ticked.
DOCS_SECTION = ("## 3. Write the docs\n"
                "\n"
                "- [x] 3.1 Write the page of the night report\n"
                "- [ ] 3.2 Write the page of the second camera\n")
# Boxes under no numbered section: one ticked and one open under the title of the file, before `## 1.`.
BOXES_UNDER_THE_TITLE = ("- [x] 0.1 Read the notes of the ranger\n"
                         "- [ ] 0.2 Ask the ranger about the burrow\n"
                         "\n")


class ProgressCountsTheWholeTaskFileTest(SliceBase):
    """The counts `<done>/<all>` of the progress line are those of the whole of `tasks.md`: every ticked box and
    every box of the file, as `openspec instructions apply` counts them (`progress.complete` and
    `progress.total`, every checkbox line of the file), also the boxes of a section that is no slice of
    `design.md` and the boxes under no numbered section. Sources: the delta spec slice-build (requirement The
    progress of the build: "the counts of the ticked boxes of the task file"), decisions.md (What does the
    message of a finished slice hold?: "the progress line of today", whose counts are progress.complete and
    progress.total of the CLI) and skills/context/REFERENCE.md of this change ("the ticked and all boxes of the
    whole of `tasks.md`"). The edge inside the rule, a tasks.md whose every box lies in the section of a slice,
    is the test SecondOfFourSlicesTest.test_the_last_line_of_the_body_is_the_progress_line (7/16).

    Assumptions:
    - `<total>` stays the number of slices of design.md: a section `## <n>.` of tasks.md that design.md does not
      hold as a slice adds no slice (REFERENCE.md: "the number of slices of the change").
    - An open box outside the section of the slice sent does not make that slice unfinished: the refusal names
      an open box "in its section of tasks.md" only.
    - The counts of the expected lines were checked against `openspec instructions apply` on a copy of each
      tasks.md: it counts every checkbox line of the file.
    """

    def ready_with_tasks(self, tasks, design=True):
        """A build run with a thread, its change folder with the two slices of `base.design_text(2)` in
        `design.md` (no `design.md` where `design` is false) and `tasks` as its `tasks.md`, the summary file of
        S2, and the stand-in set to take one message."""
        self.start()
        self.link()
        self.event("ended", "idea")
        self.event("started", "build")
        folder = os.path.join(self.repo, "openspec", "changes", "my-run")
        os.makedirs(folder)
        if design:
            with open(os.path.join(folder, "design.md"), "w", encoding="utf-8") as f:
                f.write(base.design_text(2))
        with open(os.path.join(folder, "tasks.md"), "w", encoding="utf-8") as f:
            f.write(tasks)
        self.summary_file("S2", SUMMARY)
        self.answer({"result": base.result([], message=SLICE_MESSAGE)})

    def progress_of_s2(self):
        done = self.slice("S2")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        body = self.one_message(done)["body"]
        return lines_of(body)[-1].strip(), body

    def test_the_boxes_of_a_section_that_is_no_slice_are_counted(self):
        # Scenario: The second of four slices is finished (finding F12: the counts of the whole of tasks.md)
        # Fails when: the progress line counts only the boxes of the sections that match a slice of
        # design.md, and leaves out the ticked and the open box of the section `## 3. Write the docs` that is
        # no slice (it then says 4/4 tasks), or counts that section as a third slice.
        self.ready_with_tasks(base.tasks_text([(2, 2), (2, 2)]) + "\n" + DOCS_SECTION)
        progress, body = self.progress_of_s2()
        self.assertEqual(progress, "S2 of 2 done · 5/6 tasks", body)

    def test_the_boxes_under_no_numbered_section_are_counted(self):
        # Scenario: The second of four slices is finished (finding F12: the counts of the whole of tasks.md)
        # Fails when: the progress line leaves out a box that stands under no section `## <n>.`: the ticked
        # or the open box under the title of tasks.md, before its first section (it then says 4/4 tasks).
        self.ready_with_tasks(base.tasks_text([(2, 2), (2, 2)]).replace(
            "# Tasks\n\n", "# Tasks\n\n" + BOXES_UNDER_THE_TITLE, 1))
        progress, body = self.progress_of_s2()
        self.assertEqual(progress, "S2 of 2 done · 5/6 tasks", body)

    def test_a_change_with_no_design_counts_the_boxes_under_no_numbered_section(self):
        # Scenario: A change with no Slices section (finding F12: the counts of the whole of tasks.md)
        # Fails when: in a change with no design.md, whose sections `## <n>.` are its slices, the progress
        # line leaves out the ticked or the open box under the title of tasks.md, before its first section
        # (it then says 4/4 tasks).
        self.ready_with_tasks(base.tasks_text([(2, 2), (2, 2)]).replace(
            "# Tasks\n\n", "# Tasks\n\n" + BOXES_UNDER_THE_TITLE, 1), design=False)
        progress, body = self.progress_of_s2()
        self.assertEqual(progress, "S2 of 2 done · 5/6 tasks", body)


def drop_sections(repo, numbers):
    """Rewrite the `tasks.md` of the change folder `my-run` with the sections `## <n>.` of `numbers` left out,
    each up to the next heading `## ` or the end of the file."""
    path = os.path.join(repo, "openspec", "changes", "my-run", "tasks.md")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    for number in numbers:
        text = re.sub(r"(?ms)^## %d\. .*?(?=^## |\Z)" % number, "", text)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class SliceWithNoTaskBoxTest(SliceBase):
    """Guard tests of the scenario A slice with no task box (the owner's answer of fix round 2: a slice with no
    task box counts as not finished). The edge inside the rule is a section of one box, ticked; the edge first
    out of it is a section of no box, or no section at all.

    Assumptions:
    - "No section for S2" is a `tasks.md` that holds the sections `## 1.`, `## 3.` and `## 4.` and no `## 2.`,
      while `design.md` holds S2 as a slice: the refusal is then that the slice is not finished, not that S2
      is no slice of the change.
    - The words on standard error are `not finished` or `unfinished`, as the test of an open box reads them.
    """

    def assert_not_finished(self, done):
        self.assert_refused(done)
        self.assertRegex(done.stderr.lower(), r"not finished|unfinished", done.stderr)
        self.assertNotIn("no slice", done.stderr.lower(), done.stderr)

    def test_a_section_of_s2_with_no_box_is_not_finished(self):
        # Scenario: A slice with no task box
        # Fails when: `slice S2` while the section `## 2.` of `tasks.md` holds no box (zero of zero ticked
        # read as every box ticked) sends a message, exits other than 1, or does not say on standard error
        # that the slice is not finished.
        self.slice_ready(sections=[(4, 4), (0, 0), (0, 4), (0, 4)])
        self.assert_not_finished(self.slice("S2"))

    def test_a_tasks_file_with_no_section_for_s2_is_not_finished(self):
        # Scenario: A slice with no task box (the case of `tasks.md` with no section for S2)
        # Fails when: `slice S2` while `tasks.md` has no section `## 2.` (a slice of design.md with no
        # section read as finished, or as no slice of the change) sends a message, exits other than 1, or
        # does not say on standard error that the slice is not finished.
        self.slice_ready(sections=[(4, 4), (4, 4), (0, 4), (0, 4)])
        drop_sections(self.repo, [2])
        self.assert_not_finished(self.slice("S2"))

    def test_a_section_of_s2_with_one_ticked_box_is_finished(self):
        # Scenario: A slice with no task box (the edge inside the rule: one box, ticked)
        # Fails when: `slice S2` while the section of S2 holds one box and it is ticked is refused as not
        # finished (a rule that asks for more than one box), or sends no message.
        self.slice_ready(sections=[(4, 4), (1, 1), (0, 4), (0, 4)])
        done = self.slice("S2")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(len(self.message_calls()), 1, done.stdout + done.stderr)


class SliceWithNoTaskBoxIsNotDoneTest(SliceBase, SliceDiagramAssertions):
    """Guard tests of the requirement The command draws the slices of a change, in the message of a finished
    slice: "A slice whose section of `tasks.md` has a box and every box ticked SHALL be marked as done"."""

    def test_s1_and_s3_with_no_box_carry_no_mark(self):
        # Scenario: The second of three slices is finished (the edge first out of the rule: a section with
        # no box, so the slice is not done)
        # Fails when: in the message of `slice S2`, S1 or S3 whose section of tasks.md holds no box is marked
        # as done or as current, or S2 is not marked as current.
        self.slice_ready(sections=[(0, 0), (4, 4), (0, 0)])
        done = self.slice("S2")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_fills(self.one_message(done)["body"], [set(), {NOW_FILL}, set()])

    def test_s1_and_s3_with_no_section_carry_no_mark(self):
        # Scenario: The second of three slices is finished (the edge first out of the rule: tasks.md has no
        # section for the slice)
        # Fails when: in the message of `slice S2`, S1 or S3 with no section in tasks.md is marked as done or
        # as current, the command fails on the missing section, or S2 is not marked as current.
        self.slice_ready(sections=[(4, 4), (4, 4), (4, 4)])
        drop_sections(self.repo, [1, 3])
        done = self.slice("S2")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_fills(self.one_message(done)["body"], [set(), {NOW_FILL}, set()])

    def test_s1_and_s3_with_one_ticked_box_are_done(self):
        # Scenario: The second of three slices is finished (the edge inside the rule: one box, ticked)
        # Fails when: in the message of `slice S2`, S1 or S3 whose section holds one box, ticked, is not
        # marked as done (a rule that asks for more than one box).
        self.slice_ready(sections=[(1, 1), (4, 4), (1, 1)])
        done = self.slice("S2")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assert_fills(self.one_message(done)["body"], [{DONE_FILL}, {NOW_FILL}, {DONE_FILL}])


class BuildWithASliceOfNoTaskBoxOpensTest(BuildOpenerBase):
    """Guard tests of the requirement The command draws the slices of a change, in the opener of a build: a
    slice whose section of tasks.md holds no box is not marked as done."""

    def test_s1_with_no_box_carries_no_mark(self):
        # Scenario: A build that resumes opens (the edge first out of the rule: a section with no box)
        # Fails when: the opener of `stage Intake` in a build of three slices whose S1 section holds no box
        # marks S1 as done or as current, or marks S2 or S3.
        self.assert_fills(self.intake([(0, 0), (0, 4), (0, 4)]), [set(), set(), set()])

    def test_s1_with_one_ticked_box_is_done(self):
        # Scenario: A build that resumes opens (the edge inside the rule: one box, ticked)
        # Fails when: the opener of a build whose S1 section holds one box, ticked, does not mark S1 as done
        # (a rule that asks for more than one box), or marks S2 or S3.
        self.assert_fills(self.intake([(1, 1), (0, 4), (0, 4)]), [{DONE_FILL}, set(), set()])


if __name__ == "__main__":
    unittest.main()
