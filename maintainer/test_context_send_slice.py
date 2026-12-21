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


if __name__ == "__main__":
    unittest.main()
