"""Tests of skills/context/context-print.py (slice S1 of context-core), run as a subprocess.

Expected values come from the spec context-print: `resume` exits 0 and its output holds the
words of the idea. The fixture log is maintainer/fixtures/context/resume-one-idea.jsonl.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRINT = os.path.join(ROOT, "skills", "context", "context-print.py")
RECORD = os.path.join(ROOT, "skills", "context", "context-record.py")
FIXTURE = os.path.join(ROOT, "maintainer", "fixtures", "context", "resume-one-idea.jsonl")
IDEA = "Let the log remember every owner wish about wombats"


class ResumeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "my-run")
        os.makedirs(self.run_dir)

    def env(self):
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_SESSION_ID"}
        env["HOME"] = self.tmp.name
        return env

    def script(self, path, *args):
        return subprocess.run([sys.executable, path, *args, "--run", self.run_dir],
                              capture_output=True, text=True, env=self.env(), cwd=self.tmp.name)

    def test_resume_print_shows_the_idea(self):
        shutil.copy(FIXTURE, os.path.join(self.run_dir, "log.jsonl"))
        done = self.script(PRINT, "resume")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(IDEA, done.stdout)

    def test_done_when_resume_prints_the_idea_added_by_the_command(self):
        added = self.script(RECORD, "add", "want", "--text", IDEA, "--idea")
        self.assertEqual(added.returncode, 0, added.stderr)
        done = self.script(PRINT, "resume")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn(IDEA, done.stdout)

    def test_resume_shows_the_autonomy_of_the_run(self):
        # Fix round after verify (S8): the resume print shows the autonomy. The spec gives the form
        # `<value> (<source>)` only for the autonomy print; this test takes that form.
        self.assertEqual(self.script(RECORD, "add", "want", "--text", IDEA, "--idea").returncode, 0)
        added = self.script(RECORD, "add", "event", "--kind", "autonomy", "--value", "chief")
        self.assertEqual(added.returncode, 0, added.stderr)
        done = self.script(PRINT, "resume")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("chief (run)", done.stdout)


FULL = os.path.join(ROOT, "maintainer", "fixtures", "context", "resume-full.jsonl")
EXPECTED = os.path.join(ROOT, "maintainer", "fixtures", "context", "resume-full.expected.txt")


class ResumeFullTest(unittest.TestCase):
    """Slice S8: the parts of `resume` beyond the idea, on the fixture log resume-full.jsonl.

    The spec fixes no layout. A test finds a record by a word of its ask or name and reads the
    line that holds it; the expected file lists the words the print must hold, in order."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "my-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")

    def env(self):
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_SESSION_ID"}
        env["HOME"] = self.tmp.name
        return env

    def run_script(self, path, *args):
        return subprocess.run([sys.executable, path, *args, "--run", self.run_dir],
                              capture_output=True, text=True, env=self.env(), cwd=self.tmp.name)

    def resume(self):
        shutil.copy(FULL, self.log)
        done = self.run_script(PRINT, "resume")
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def line_with(self, out, word):
        lines = [ln for ln in out.splitlines() if word in ln]
        self.assertTrue(lines, "no line holds %r in:\n%s" % (word, out))
        return lines[0]

    def test_later_wording_of_the_idea_replaces_the_earlier(self):
        out = self.resume()
        self.assertIn("Count the wombats with a camera trap", out)
        self.assertNotIn("Count the wombats by hand", out)

    def test_later_wording_can_be_added_by_the_command_with_about(self):
        first = self.run_script(RECORD, "add", "want", "--text", "Count the wombats by hand", "--idea")
        self.assertEqual(first.returncode, 0, first.stderr)
        second = self.run_script(RECORD, "add", "want", "--text", "Count the wombats with a camera trap",
                                 "--idea", "--about", first.stdout.strip())
        self.assertEqual(second.returncode, 0, second.stderr)
        done = self.run_script(PRINT, "resume")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Count the wombats with a camera trap", done.stdout)
        self.assertNotIn("Count the wombats by hand", done.stdout)

    def test_last_event_shows_kind_step_and_note(self):
        out = self.resume()
        line = self.line_with(out, "waiting for the owner's answer to the seam")
        self.assertIn("stopped", line)
        self.assertIn("build", line)

    def test_open_questions_show_where_each_was_sent(self):
        out = self.resume()
        sent = self.line_with(out, "Which store holds the sightings?")
        self.assertIn("inbox:msg-41", sent)
        self.assertNotIn("not sent", sent)
        unsent = self.line_with(out, "Which unit counts the weights?")
        self.assertIn("not sent", unsent)
        self.assertNotIn("inbox:msg-41", unsent)

    def test_open_questions_leave_out_settled_and_replaced_ones(self):
        out = self.resume()
        self.assertNotIn("Should photos be kept for a week?", out)
        self.assertNotIn("Should photos be kept?", out)

    def test_decisions_show_pick_and_reason_and_mark_the_second_look(self):
        out = self.resume()
        looked = self.line_with(out, "Where do photos live?")
        self.assertIn("On disk", looked)
        self.assertIn("Disk needs no account", looked)
        self.assertIn("second look", looked.lower())
        plain = self.line_with(out, "Which language writes the counter?")
        self.assertIn("Python", plain)
        self.assertIn("The repo already uses it", plain)
        self.assertNotIn("second look", plain.lower())

    def test_linked_thread_shows_id_and_name(self):
        out = self.resume()
        line = self.line_with(out, "th-7f3c2a")
        self.assertIn("Wombat camera design", line)

    def test_resume_of_an_empty_run_says_it_holds_no_record(self):
        done = self.run_script(PRINT, "resume")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("holds no record", done.stdout)
        self.assertFalse(os.path.exists(self.log))

    def test_resume_leaves_the_log_unchanged(self):
        # Guard: the print never wrote to the log, and must not once it grows.
        shutil.copy(FULL, self.log)
        with open(self.log, "rb") as handle:
            before = handle.read()
        done = self.run_script(PRINT, "resume")
        self.assertEqual(done.returncode, 0, done.stderr)
        with open(self.log, "rb") as handle:
            self.assertEqual(handle.read(), before)
        self.assertEqual(sorted(os.listdir(self.run_dir)), ["log.jsonl"])

    def test_done_when_resume_on_the_fixture_log_holds_the_expected_file(self):
        out = self.resume()
        with open(EXPECTED, encoding="utf-8") as handle:
            wanted = [ln.rstrip("\n") for ln in handle if ln.strip()]
        position = 0
        for word in wanted:
            found = out.find(word, position)
            self.assertNotEqual(found, -1, "%r missing, or out of order, in:\n%s" % (word, out))
            position = found + len(word)


INBOX_RUN = os.path.join(ROOT, "maintainer", "fixtures", "context", "resume-inbox")


class ResumeInboxTest(unittest.TestCase):
    """Slice S12 of context-inbox: the part of `resume` that the Inbox brought.

    The fixture run folder resume-inbox holds a log and an `inbox-cursor.json` whose `seq` is 41.
    Before the newest `event` (a `stopped`), the Inbox brought an answer to "Which battery powers
    the trap?" and a reaction "Thanks". After it, the Inbox brought an answer "A steel clamp" to
    "Which camera mounts on the fence post?" and a reaction "Looks good", and the chat brought an
    answer to "Which colour is the trap case?". Every question is settled, so no other part of
    `resume` names one. The spec fixes no layout: a test finds a record by a word of it and reads
    the line that holds it."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "my-run")

    def env(self):
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_SESSION_ID"}
        env["HOME"] = self.tmp.name
        return env

    def resume(self):
        done = subprocess.run([sys.executable, PRINT, "resume", "--run", self.run_dir],
                              capture_output=True, text=True, env=self.env(), cwd=self.tmp.name)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def inbox_run(self):
        shutil.copytree(INBOX_RUN, self.run_dir)
        return self.resume()

    def line_with(self, out, word):
        lines = [ln for ln in out.splitlines() if word in ln]
        self.assertTrue(lines, "no line holds %r in:\n%s" % (word, out))
        return lines[0]

    def test_the_inbox_answer_is_listed_with_its_question(self):
        out = self.inbox_run()
        line = self.line_with(out, "Which camera mounts on the fence post?")
        self.assertIn("A steel clamp", line)
        self.assertIn("answer", line.lower())

    def test_the_inbox_reaction_is_listed(self):
        out = self.inbox_run()
        line = self.line_with(out, "Looks good")
        self.assertIn("reaction", line)

    def test_the_last_seq_of_the_cursor_file_is_shown(self):
        out = self.inbox_run()
        lines = [ln for ln in out.splitlines() if "seq" in ln.lower() and re.search(r"\b41\b", ln)]
        self.assertTrue(lines, "no line shows the seq 41 in:\n%s" % out)

    def test_only_what_the_inbox_brought_after_the_newest_event_is_listed(self):
        out = self.inbox_run()
        self.line_with(out, "Which camera mounts on the fence post?")
        self.line_with(out, "Looks good")
        self.assertNotIn("Which battery powers the trap?", out)
        self.assertNotIn("Thanks", out)

    def test_an_answer_from_the_chat_after_the_newest_event_is_not_listed(self):
        out = self.inbox_run()
        self.line_with(out, "Which camera mounts on the fence post?")
        self.assertNotIn("Which colour is the trap case?", out)

    def test_a_run_with_a_cursor_file_does_not_say_the_inbox_was_not_read(self):
        out = self.inbox_run()
        self.assertIn("Looks good", out)
        self.assertNotIn("inbox was not read", out.lower())

    def test_the_inbox_was_not_read_when_the_run_holds_no_cursor_file(self):
        os.makedirs(self.run_dir)
        shutil.copy(FIXTURE, os.path.join(self.run_dir, "log.jsonl"))
        out = self.resume()
        self.assertIn(IDEA, out)
        self.assertIn("inbox was not read", out.lower())


INBOX_STATUS_RUN = os.path.join(ROOT, "maintainer", "fixtures", "context", "resume-inbox-status")
FAULT_WHY = "answered card msg-c2/k-fence matches no question of the run"


class ResumeInboxStatusTest(unittest.TestCase):
    """Fix round after verify pass 2 of context-inbox, finding 2, slice S12: a `status` from the
    Inbox shows its state.

    The fixture run folder resume-inbox-status holds a log and an `inbox-cursor.json` whose `seq` is
    41. After the newest `event` (a `stopped`), the Inbox brought a `status` `sent` for the card of
    "Which gate does the trap face?" and a `status` `fault` with part `inbox` and the `why`
    FAULT_WHY; then the chat answered that question, so no other part of `resume` names it and no
    other word of the output is `sent` or `fault`. The spec fixes no layout: a test finds a record by
    a word of it and reads the line that holds it."""

    setUp = ResumeInboxTest.setUp
    env = ResumeInboxTest.env
    resume = ResumeInboxTest.resume
    line_with = ResumeInboxTest.line_with

    def status_run(self):
        shutil.copytree(INBOX_STATUS_RUN, self.run_dir)
        return self.resume()

    def test_a_sent_status_from_the_inbox_shows_its_state(self):
        """Fails when `resume` lists a `status` from the Inbox by its type alone (`status status`), so the state `sent` is not shown."""
        # Scenario "A status from the Inbox shows its state": `resume` lists the `status` `sent` with
        # its state.
        out = self.status_run()
        self.assertRegex(out, r"(?m)^.*\bsent\b.*$")

    def test_a_fault_from_the_inbox_shows_its_state_and_its_why(self):
        """Fails when `resume` lists a `status` fault from the Inbox without its state `fault` or without its `why`."""
        # Scenario "A status from the Inbox shows its state": `resume` lists the `status` `fault` with
        # its state and its `why`.
        out = self.status_run()
        line = self.line_with(out, FAULT_WHY)
        self.assertRegex(line, r"\bfault\b")


REPO_TEXT = "version: 1\nglobal:\n  plannotator: on\n%srepo:\n  specs: on\n  side_steps: on\n  gates:\n    plan: on\n    result: on\n"
WORKSPACE_TEXT = "version: 1\nglobal:\n  plannotator: on\n%sworkspace: {}\n"


def autonomy_line(value):
    return "  autonomy: %s\n" % value


class AutonomyTest(unittest.TestCase):
    """Slice S9: `context-print autonomy --run <run> [--repo <folder>]` prints `<value> (<source>)`.

    Layout: <tmp>/above is the folder above the repo and holds the workspace file; <tmp>/above/repo
    is the repo folder, given by `--repo`; <tmp>/my-run is the run folder. The log lines are written
    by the test, in the envelope of the fixtures."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.above = os.path.join(self.tmp.name, "above")
        self.repo = os.path.join(self.above, "repo")
        self.run_dir = os.path.join(self.tmp.name, "my-run")
        os.makedirs(self.repo)
        os.makedirs(self.run_dir)
        self.count = 0

    def event(self, kind, value=None, step="build"):
        self.count += 1
        body = {"kind": kind, "step": step}
        if value is not None:
            body["value"] = value
        line = {"v": 1, "id": "r-%012x" % self.count, "at": "2026-12-12T10:00:%02dZ" % self.count,
                "run": "my-run", "phase": step, "type": "event", "type_v": 1, "by": "agent",
                "source": "tool:context-record", "about": [], "body": body}
        with open(os.path.join(self.run_dir, "log.jsonl"), "a", encoding="utf-8") as handle:
            handle.write(json.dumps(line) + "\n")

    def write(self, folder, text):
        with open(os.path.join(folder, "i2c.yaml"), "w", encoding="utf-8") as handle:
            handle.write(text)

    def repo_file(self, value=None):
        self.write(self.repo, REPO_TEXT % (autonomy_line(value) if value else ""))

    def workspace_file(self, value=None):
        self.write(self.above, WORKSPACE_TEXT % (autonomy_line(value) if value else ""))

    def autonomy(self, *extra):
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_SESSION_ID"}
        env["HOME"] = self.tmp.name
        return subprocess.run([sys.executable, PRINT, "autonomy", "--run", self.run_dir,
                               "--repo", self.repo, *extra],
                              capture_output=True, text=True, env=env, cwd=self.tmp.name)

    def printed(self):
        done = self.autonomy()
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def test_the_run_wins(self):
        self.event("started")
        self.event("autonomy", "step")
        self.event("autonomy", "run")
        self.workspace_file("chief")
        self.repo_file("step")
        self.assertEqual(self.printed(), "run (run)")

    def test_the_newest_autonomy_event_of_the_run_wins(self):
        self.event("autonomy", "run")
        self.event("autonomy", "chief")
        self.repo_file("step")
        self.assertEqual(self.printed(), "chief (run)")

    def test_the_workspace_file_wins_over_the_repo_file(self):
        self.event("started")
        self.workspace_file("chief")
        self.repo_file("run")
        self.assertEqual(self.printed(), "chief (workspace)")

    def test_the_repo_file(self):
        self.repo_file("run")
        self.assertEqual(self.printed(), "run (repo)")

    def test_a_repo_file_with_no_repo_block(self):
        """Fails when the repo `i2c.yaml` counts only when it holds the block `repo`."""
        # Fix round 2 after verify (S9): the repo file counts whatever blocks it holds.
        self.write(self.repo, "version: 1\nglobal:\n  plannotator: on\n" + autonomy_line("run"))
        self.assertEqual(self.printed(), "run (repo)")

    def test_the_default(self):
        self.assertEqual(self.printed(), "step (default)")

    def test_the_default_when_the_files_give_no_autonomy(self):
        self.workspace_file()
        self.repo_file()
        self.assertEqual(self.printed(), "step (default)")

    def test_a_file_above_that_is_another_repo_does_not_count(self):
        self.write(self.above, REPO_TEXT % autonomy_line("chief"))
        self.assertEqual(self.printed(), "step (default)")

    def test_a_file_above_that_is_another_repo_leaves_the_repo_file_to_count(self):
        self.write(self.above, REPO_TEXT % autonomy_line("chief"))
        self.repo_file("run")
        self.assertEqual(self.printed(), "run (repo)")

    def test_the_print_writes_nothing_to_the_run(self):
        self.event("autonomy", "run")
        log = os.path.join(self.run_dir, "log.jsonl")
        with open(log, "rb") as handle:
            before = handle.read()
        self.printed()
        with open(log, "rb") as handle:
            self.assertEqual(handle.read(), before)
        self.assertEqual(sorted(os.listdir(self.run_dir)), ["log.jsonl"])

    def test_done_when_the_order_is_run_workspace_repo_default(self):
        self.assertEqual(self.printed(), "step (default)")
        self.repo_file("run")
        self.assertEqual(self.printed(), "run (repo)")
        self.workspace_file("chief")
        self.assertEqual(self.printed(), "chief (workspace)")
        self.event("autonomy", "step")
        self.assertEqual(self.printed(), "step (run)")


import re  # noqa: E402

DECISIONS_LOG = os.path.join(ROOT, "maintainer", "fixtures", "context", "decisions-full.jsonl")
DECISIONS_NO_DOUBT = os.path.join(ROOT, "maintainer", "fixtures", "context", "decisions-no-doubt.jsonl")
DECISIONS_EXPECTED = os.path.join(ROOT, "maintainer", "fixtures", "context", "decisions-full.expected.txt")
SECTIONS = ("Least confident", "Changed in the build", "Product design", "Architecture design",
            "Program design", "Slices and tests")


class DecisionsTest(unittest.TestCase):
    """Slice S10: `context-print decisions --run <run> [--out <file>]` on decisions-full.jsonl.

    The spec fixes the sections, the columns Decision, Decided, By and what each holds, not the
    layout. A test reads a section as the text from its heading to the next of the six headings; the
    block `### Critical behaviours` stands inside the section Product design."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "my-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")

    def decisions(self, *extra, log=DECISIONS_LOG):
        shutil.copy(log, self.log)
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_SESSION_ID"}
        env["HOME"] = self.tmp.name
        return subprocess.run([sys.executable, PRINT, "decisions", "--run", self.run_dir, *extra],
                              capture_output=True, text=True, env=env, cwd=self.tmp.name)

    def printed(self):
        done = self.decisions()
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout

    def section(self, out, title):
        body, inside = [], False
        for line in out.splitlines():
            if line.startswith("#"):
                name = line.lstrip("#").strip()
                if name in SECTIONS:
                    inside = name == title
                    continue
            if inside:
                body.append(line)
        self.assertTrue(body, "no section %r in:\n%s" % (title, out))
        return "\n".join(body)

    def row(self, text, word):
        lines = [ln for ln in text.splitlines() if word in ln and ln.lstrip().startswith("|")]
        self.assertTrue(lines, "no table row holds %r in:\n%s" % (word, text))
        return lines[0]

    def test_a_settled_question_stands_under_its_scope_with_label_why_and_by(self):
        section = self.section(self.printed(), "Architecture design")
        self.assertIn("Which store holds the sightings?", section)
        self.assertIn("A database", section)
        self.assertIn("Queries need an index", section)
        row = self.row(section, "Which store holds the sightings?")
        self.assertIn("A database", row)
        self.assertIn("owner", row)

    def test_a_settled_question_stands_under_no_other_scope(self):
        out = self.printed()
        for title in ("Product design", "Program design", "Slices and tests"):
            self.assertNotIn("Which store holds the sightings?", self.section(out, title))

    def test_a_decision_of_the_agent_stands_under_its_scope_with_by_agent(self):
        section = self.section(self.printed(), "Program design")
        self.assertIn("Which language writes the counter?", section)
        self.assertIn("Python", section)
        self.assertIn("The repo already uses it", section)
        self.assertIn("agent", self.row(section, "Which language writes the counter?"))

    def test_least_confident_lists_the_decision_with_its_doubt(self):
        section = self.section(self.printed(), "Least confident")
        self.assertIn("Which language writes the counter?", section)
        self.assertIn("Python may be too slow for video", section)

    def test_least_confident_holds_no_answer_of_the_owner(self):
        section = self.section(self.printed(), "Least confident")
        self.assertNotIn("Which store holds the sightings?", section)

    def test_critical_behaviours_hold_only_the_mark_that_was_not_dropped(self):
        # Spec changed by the owner: the block `### Critical behaviours` ends the section Product design.
        lines = self.section(self.printed(), "Product design").splitlines()
        self.assertIn("### Critical behaviours", lines, "\n".join(lines))
        block = lines[lines.index("### Critical behaviours") + 1:]
        self.assertEqual([ln for ln in block if ln.startswith("#")], [], "\n".join(lines))
        section = "\n".join(block)
        row = self.row(section, "Never lose a sighting")
        self.assertIn("lost-data", row)
        self.assertIn("A lost sighting cannot be counted again", row)
        self.assertNotIn("Keep the camera key secret", section)
        self.assertNotIn("Keep the camera key secret", self.printed())

    def test_a_replaced_question_is_not_printed_but_the_later_answer_is(self):
        out = self.printed()
        self.assertNotIn("Should photos be kept?", out)
        section = self.section(out, "Program design")
        self.assertIn("Should photos be kept for a week?", section)
        self.assertIn("Drop", self.row(section, "Should photos be kept for a week?"))
        self.assertIn("Space is scarce", section)

    def test_agent_decisions_with_no_doubt_exit_1_and_say_a_doubt_is_missing(self):
        done = self.decisions(log=DECISIONS_NO_DOUBT)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("doubt", done.stderr)
        self.assertEqual(done.stdout, "")

    def test_agent_decisions_with_no_doubt_write_no_file(self):
        target = os.path.join(self.tmp.name, "decisions.md")
        done = self.decisions("--out", target, log=DECISIONS_NO_DOUBT)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("doubt", done.stderr)
        self.assertFalse(os.path.exists(target))

    def test_the_print_shows_no_record_id(self):
        out = self.printed()
        self.assertIn("Which store holds the sightings?", out)
        self.assertIsNone(re.search(r"\br-[0-9a-z]{12}\b", out), out)

    def test_out_writes_the_print_to_the_file_and_leaves_standard_output_empty(self):
        expected = self.printed()
        target = os.path.join(self.tmp.name, "decisions.md")
        done = self.decisions("--out", target)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")
        with open(target, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), expected)

    def test_out_in_a_folder_that_does_not_exist_exits_2(self):
        done = self.decisions("--out", os.path.join(self.tmp.name, "nowhere", "decisions.md"))
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertNotIn("unknown subcommand", done.stderr)
        self.assertFalse(os.path.exists(os.path.join(self.tmp.name, "nowhere")))

    def test_the_print_holds_the_why_but_no_quote_and_no_text_of_a_want(self):
        """Scenario: No message text beyond the quotes
        Fails when: the decisions print leaves out the why or the note of an owner answer, or holds
        the quote of the answer or a text or quote of the `want`.
        """
        # Slice S17 of context-reconcile: the answer of `Which store holds the sightings?` also holds
        # a note, in a copy of the fixture, so the print must show the note beside the why.
        note = "Owner note about the store index"
        with open(DECISIONS_LOG, encoding="utf-8") as handle:
            records = [json.loads(line) for line in handle if line.strip()]
        for record in records:
            if record["id"] == "r-ansarchaaaaa":
                record["body"]["note"] = note
        noted = os.path.join(self.tmp.name, "decisions-noted.jsonl")
        with open(noted, "w", encoding="utf-8") as handle:
            handle.write("".join(json.dumps(record) + "\n" for record in records))
        done = self.decisions(log=noted)
        self.assertEqual(done.returncode, 0, done.stderr)
        out = done.stdout
        self.assertIn(note, out)
        self.assertIn("Queries need an index", out)
        self.assertNotIn("Owner quote about the store", out)
        self.assertNotIn("Owner quote about cameras", out)
        self.assertNotIn("Wombat wish text for the idea", out)
        self.assertNotIn("Wombat wish quote from the owner", out)

    def test_done_when_the_print_holds_the_sections_and_columns_of_the_expected_file(self):
        out = self.printed()
        with open(DECISIONS_EXPECTED, encoding="utf-8") as handle:
            wanted = [ln.rstrip("\n") for ln in handle if ln.strip()]
        position = 0
        for word in wanted:
            found = out.find(word, position)
            self.assertNotEqual(found, -1, "%r missing, or out of order, in:\n%s" % (word, out))
            position = found + len(word)


class DecisionsFromRecordsTest(unittest.TestCase):
    """Fix round after verify (S10): `context-print decisions` on logs written here, by hand.

    The decision `Where does the cache live?` was opened by a question that a later question
    replaced and the owner settled with another answer, so it waits for a second look."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "my-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")
        self.records = []

    def add(self, ident, type_, body, about=(), by="agent"):
        self.records.append({"v": 1, "id": "r-" + ident, "at": "2026-12-12T09:%02d:00Z" % len(self.records),
                             "run": "my-run", "phase": "build", "type": type_, "type_v": 1, "by": by,
                             "source": "tool:context-record", "about": ["r-" + a for a in about], "body": body})
        with open(self.log, "w", encoding="utf-8") as handle:
            for r in self.records:
                handle.write(json.dumps(r) + "\n")

    def decisions(self):
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_SESSION_ID"}
        env["HOME"] = self.tmp.name
        return subprocess.run([sys.executable, PRINT, "decisions", "--run", self.run_dir],
                              capture_output=True, text=True, env=env, cwd=self.tmp.name)

    def question(self, ident, ask, about=(), **more):
        body = {"ask": ask, "background": "Background of " + ask,
                "choice": [{"label": "Alpha"}, {"label": "Beta"}], "recommended": "Alpha",
                "scope": "program-design"}
        body.update(more)
        self.add(ident, "question", body, about=about)

    def second_look_log(self):
        self.question("qoldaaaaaaaa", "Which file holds the key?")
        self.add("aoldaaaaaaaa", "answer", {"choice": "Alpha", "why": "One file", "quote": "q"},
                 about=["qoldaaaaaaaa"], by="owner")
        self.add("dcacheaaaaaa", "decision", {"ask": "Where does the cache live?",
                                             "choice": [{"label": "In memory"}, {"label": "On disk"}],
                                             "pick": "In memory", "reason": "Memory is fast",
                                             "doubt": "Memory may run out", "scope": "program-design",
                                             "opened_by": "r-qoldaaaaaaaa"}, about=["qoldaaaaaaaa"])
        self.question("qnewaaaaaaaa", "Which file holds the key now?", about=["qoldaaaaaaaa"],
                      replaces="r-qoldaaaaaaaa")
        self.add("anewaaaaaaaa", "answer", {"choice": "Beta", "why": "Two files now", "quote": "q"},
                 about=["qnewaaaaaaaa"], by="owner")
        self.add("dlangaaaaaaa", "decision", {"ask": "Which language writes the counter?",
                                             "choice": [{"label": "Python"}, {"label": "Go"}],
                                             "pick": "Python", "reason": "The repo already uses it",
                                             "doubt": "Go may run faster", "scope": "program-design"})

    def block_of(self, out, ask):
        lines = out.splitlines()
        heading = "### " + ask
        self.assertIn(heading, lines, out)
        # The last block of the ask: a decision with a doubt also heads a block in Least confident.
        start = len(lines) - lines[::-1].index(heading)
        end = next((i for i in range(start, len(lines)) if lines[i].startswith("#")), len(lines))
        return lines[start:end]

    def test_a_delegated_answer_is_no_decision_of_the_agent(self):
        # The refusal counts `decision` records by the agent; a delegated answer is an answer.
        self.question("qdelegaaaaaa", "Which unit counts the weights?", scope="product")
        self.add("adelegaaaaaa", "answer", {"choice": "Alpha", "why": "Grams are enough", "delegated": True},
                 about=["qdelegaaaaaa"], by="agent")
        done = self.decisions()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Which unit counts the weights?", done.stdout)

    def test_least_confident_when_the_agent_made_no_decision(self):
        """Fails when Least confident is empty because a delegated answer counts as a decision of the agent."""
        # Fix round 2 after verify (S10). The section runs from its heading to the next `## ` heading.
        self.question("qdelegaaaaaa", "Which unit counts the weights?", scope="product")
        self.add("adelegaaaaaa", "answer", {"choice": "Alpha", "why": "Grams are enough", "delegated": True},
                 about=["qdelegaaaaaa"], by="agent")
        done = self.decisions()
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = done.stdout.splitlines()
        self.assertIn("## Least confident", lines, done.stdout)
        start = lines.index("## Least confident") + 1
        end = next((i for i in range(start, len(lines)) if lines[i].startswith("## ")), len(lines))
        self.assertIn("The agent made no decision of its own.", lines[start:end], done.stdout)

    def test_a_question_that_replaces_a_decision_stands_alone(self):
        """Scenario: A question that replaces a decision
        Fails when: the decisions print shows a decision of the agent beside the question that
        replaced it, so two decided labels stand for one choice."""
        self.add("dmarkaaaaaaa", "decision", {"ask": "Which mark keeps the tally?",
                                             "choice": [{"label": "A stone"}, {"label": "A reed"}],
                                             "pick": "A stone", "reason": "A stone lasts",
                                             "doubt": "A flood may cover it", "scope": "product"})
        self.question("qmarkaaaaaaa", "Which mark keeps the tally, in your view?", scope="product",
                      replaces="r-dmarkaaaaaaa", about=["dmarkaaaaaaa"])
        self.add("amarkaaaaaaa", "answer", {"choice": "Beta", "why": "Light to carry", "quote": "q"},
                 about=["qmarkaaaaaaa"], by="owner")
        done = self.decisions()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("### Which mark keeps the tally?", done.stdout.splitlines(), done.stdout)
        self.assertNotIn("A stone lasts", done.stdout)
        block = self.block_of(done.stdout, "Which mark keeps the tally, in your view?")
        self.assertIn("> Beta", block, done.stdout)

    def test_the_kept_line(self):
        self.second_look_log()
        self.add("skeptaaaaaaa", "status", {"state": "kept", "why": "still right"}, about=["dcacheaaaaaa"])
        done = self.decisions()
        self.assertEqual(done.returncode, 0, done.stderr)
        block = self.block_of(done.stdout, "Where does the cache live?")
        why = [n for n, ln in enumerate(block) if ln.startswith("**Why:**")]
        kept = [n for n, ln in enumerate(block) if ln.startswith("**Kept:**")]
        self.assertEqual(len(why), 1, "\n".join(block))
        self.assertEqual([block[n] for n in kept], ["**Kept:** still right"], "\n".join(block))
        self.assertGreater(kept[0], why[0], "\n".join(block))
        other = self.block_of(done.stdout, "Which language writes the counter?")
        self.assertEqual([ln for ln in other if "**Kept:**" in ln], [], "\n".join(other))

    def test_the_kept_line_of_a_question(self):
        """Scenario: The Kept line of a question
        Fails when: a question that a status `kept` with a why names does not carry one line
        `**Kept:** <why>` after its `**Why:**` line in the decisions print."""
        self.question("qkeptaaaaaaa", "Which unit counts the weights?", scope="product")
        self.add("akeptaaaaaaa", "answer", {"choice": "Alpha", "why": "Grams are enough"},
                 about=["qkeptaaaaaaa"], by="agent")
        self.add("skeptqaaaaaa", "status", {"state": "kept", "why": "still right"}, about=["qkeptaaaaaaa"])
        done = self.decisions()
        self.assertEqual(done.returncode, 0, done.stderr)
        block = self.block_of(done.stdout, "Which unit counts the weights?")
        why = [n for n, ln in enumerate(block) if ln.startswith("**Why:**")]
        kept = [n for n, ln in enumerate(block) if ln.startswith("**Kept:**")]
        self.assertEqual(len(why), 1, "\n".join(block))
        self.assertEqual([block[n] for n in kept], ["**Kept:** still right"], "\n".join(block))
        self.assertGreater(kept[0], why[0], "\n".join(block))

    def test_the_kept_line_holds_the_why_of_the_newest_kept_status(self):
        self.second_look_log()
        self.add("skept1aaaaaa", "status", {"state": "kept", "why": "first look"}, about=["dcacheaaaaaa"])
        self.add("skept2aaaaaa", "status", {"state": "kept", "why": "still right"}, about=["dcacheaaaaaa"])
        done = self.decisions()
        self.assertEqual(done.returncode, 0, done.stderr)
        block = self.block_of(done.stdout, "Where does the cache live?")
        self.assertEqual([ln for ln in block if ln.startswith("**Kept:**")], ["**Kept:** still right"],
                         "\n".join(block))


class CardsTest(unittest.TestCase):
    """Slice S11: `context-print cards` and the refusal of a home path, from the spec context-print.

    The spec fixes no layout beyond the words of the inbox skill: a block opens with `:::question`,
    holds the ask first, the background, `Pros:` and `Cons:` under each label, `Recommended:` and `Why:`.
    The logs are written here, by hand, as records of the envelope."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "my-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")
        self.records = []

    def env(self):
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_CODE_SESSION_ID"}
        env["HOME"] = self.tmp.name
        return env

    def add(self, ident, type_, body, about=(), by="agent"):
        self.records.append({"v": 1, "id": "r-" + ident, "at": "2026-12-12T09:%02d:00Z" % len(self.records),
                             "run": "my-run", "phase": "build", "type": type_, "type_v": 1, "by": by,
                             "source": "tool:context-record", "about": ["r-" + a for a in about], "body": body})
        self.write()

    def write(self):
        with open(self.log, "w", encoding="utf-8") as handle:
            for r in self.records:
                handle.write(json.dumps(r) + "\n")

    def question(self, ident, ask, **more):
        body = {"ask": ask, "background": "Background of " + ask,
                "choice": [{"label": "Alpha", "pro": "Alpha is fast", "con": "Alpha is dear"},
                           {"label": "Beta", "pro": "Beta is cheap", "con": "Beta is slow"}],
                "recommended": "Alpha", "why": "Alpha wins on speed"}
        body.update(more)
        self.add(ident, "question", body)

    def sent(self, ident, about):
        self.add(ident, "status", {"state": "sent", "ref": "inbox:msg-1"}, about=[about])

    def cards(self, *args):
        return subprocess.run([sys.executable, PRINT, "cards", "--run", self.run_dir, *args],
                              capture_output=True, text=True, env=self.env(), cwd=self.tmp.name)

    def blocks(self, out):
        parts = re.split(r"(?m)^:::question.*$", out)
        return parts[1:]

    def key(self, done):
        lines = [ln for ln in done.stderr.splitlines() if ln.startswith("idempotency_key:")]
        self.assertEqual(len(lines), 1, done.stderr)
        return lines[0]

    def three(self):
        self.question("qaaaaaaaaaaa", "Which store holds the sightings?")
        self.question("qbbbbbbbbbbb", "Which unit counts the weights?")
        self.question("qccccccccccc", "Should photos be kept?")
        self.sent("scccccccccccc", "qccccccccccc")

    def test_one_block_for_each_open_question_not_yet_sent(self):
        self.three()
        done = self.cards()
        self.assertEqual(done.returncode, 0, done.stderr)
        blocks = self.blocks(done.stdout)
        self.assertEqual(len(blocks), 2, done.stdout)
        firsts = [[ln for ln in b.splitlines() if ln.strip()][0] for b in blocks]
        self.assertIn("Which store holds the sightings?", firsts[0])
        self.assertIn("Which unit counts the weights?", firsts[1])
        self.assertNotIn("Should photos be kept?", done.stdout)

    def test_the_block_holds_the_form_of_the_inbox_skill(self):
        self.question("qaaaaaaaaaaa", "Which store holds the sightings?")
        done = self.cards()
        self.assertEqual(done.returncode, 0, done.stderr)
        out = done.stdout
        for word in ("Background of Which store holds the sightings?", "Alpha", "Pros: Alpha is fast",
                     "Cons: Alpha is dear", "Beta", "Pros: Beta is cheap", "Cons: Beta is slow",
                     "Recommended: Alpha", "Why: Alpha wins on speed"):
            self.assertIn(word, out)
        position = 0
        for word in ("Background of", "Alpha", "Pros: Alpha is fast", "Beta", "Cons: Beta is slow",
                     "Recommended: Alpha", "Why: Alpha wins on speed"):
            found = out.find(word, position)
            self.assertNotEqual(found, -1, "%r missing, or out of order, in:\n%s" % (word, out))
            position = found
        self.assertNotIn("(recommended)", out)

    def test_the_block_holds_the_stakes_lines_when_the_question_holds_them(self):
        # Fix round after verify (S11): the form of the inbox skill has a `Stakes:` line, then one
        # `Stopped:` line and one `Holds up:` line, after `Why:`.
        self.question("qaaaaaaaaaaa", "Which store holds the sightings?", stakes="Two slices wait on this",
                      stopped="The seam of S3", holds_up="S4 and S5")
        self.question("qbbbbbbbbbbb", "Which unit counts the weights?")
        done = self.cards()
        self.assertEqual(done.returncode, 0, done.stderr)
        first, second = self.blocks(done.stdout)
        position = first.find("Why: Alpha wins on speed")
        self.assertNotEqual(position, -1, first)
        for line in ("Stakes: Two slices wait on this", "Stopped: The seam of S3", "Holds up: S4 and S5"):
            found = first.find(line, position)
            self.assertNotEqual(found, -1, "%r missing, or out of order, in:\n%s" % (line, first))
            position = found
        for word in ("Stakes:", "Stopped:", "Holds up:"):
            self.assertNotIn(word, second)

    def test_the_idempotency_key_is_on_standard_error_and_stable(self):
        self.three()
        first, second = self.cards(), self.cards()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(self.key(first), self.key(second))
        self.assertNotIn("idempotency_key", first.stdout)

    def test_a_new_question_gives_another_idempotency_key(self):
        self.three()
        before = self.key(self.cards())
        self.question("qdddddddddd1", "Where do photos live?")
        self.assertNotEqual(before, self.key(self.cards()))

    def test_the_chat_form_has_lettered_choices_and_no_key(self):
        self.question("qaaaaaaaaaaa", "Which store holds the sightings?")
        done = self.cards("--chat")
        self.assertEqual(done.returncode, 0, done.stderr)
        out = done.stdout
        self.assertIn("Which store holds the sightings?", out)
        self.assertRegex(out, r"(?m)^[\s\-*(]*a[.)]\s*\**Alpha")
        self.assertRegex(out, r"(?m)^[\s\-*(]*b[.)]\s*\**Beta")
        self.assertNotIn("idempotency_key", done.stderr)
        self.assertNotIn("idempotency_key", out)
        self.assertNotIn(":::question", out)

    def test_nothing_waits_when_every_question_is_sent_or_answered(self):
        self.question("qaaaaaaaaaaa", "Which store holds the sightings?")
        self.sent("saaaaaaaaaaa", "qaaaaaaaaaaa")
        self.question("qbbbbbbbbbbb", "Which unit counts the weights?")
        self.add("abbbbbbbbbbb", "answer", {"choice": "Alpha", "why": "Speed"}, about=["qbbbbbbbbbbb"], by="owner")
        for args in ((), ("--chat",)):
            done = self.cards(*args)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(done.stdout, "")
            self.assertNotIn("unknown subcommand", done.stderr)

    def test_a_text_question_has_the_ask_and_background_and_no_choices(self):
        self.add("qtextaaaaaaa", "question", {"ask": "What name should the camera get?",
                                              "background": "The camera needs a name for the report.",
                                              "kind": "text"})
        done = self.cards()
        self.assertEqual(done.returncode, 0, done.stderr)
        blocks = self.blocks(done.stdout)
        self.assertEqual(len(blocks), 1, done.stdout)
        self.assertIn("What name should the camera get?", blocks[0])
        self.assertIn("The camera needs a name for the report.", blocks[0])
        for word in ("Pros:", "Cons:", "Recommended:"):
            self.assertNotIn(word, blocks[0])

    def test_done_when_cards_prints_a_block_for_each_unsent_question_with_a_key_on_stderr(self):
        self.three()
        done = self.cards()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.blocks(done.stdout)), 2)
        self.key(done)

    # A print that would hold a home path

    def path(self):
        return self.tmp.name + "/private/notes.txt"

    def run_print(self, *args):
        return subprocess.run([sys.executable, PRINT, args[0], "--run", self.run_dir, *args[1:]],
                              capture_output=True, text=True, env=self.env(), cwd=self.tmp.name)

    def test_resume_with_a_home_path_exits_1_and_prints_nothing(self):
        self.add("wantaaaaaaaa", "want", {"text": "Read " + self.path(), "idea": True}, by="owner")
        done = self.run_print("resume")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(done.stdout, "")

    def test_decisions_with_a_home_path_exits_1_and_writes_nothing(self):
        self.question("qaaaaaaaaaaa", "Which store holds the sightings?", scope="product")
        self.add("aaaaaaaaaaaa", "answer", {"choice": "Alpha", "why": "See " + self.path()},
                 about=["qaaaaaaaaaaa"], by="owner")
        done = self.run_print("decisions")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(done.stdout, "")
        target = os.path.join(self.tmp.name, "decisions.md")
        done = self.run_print("decisions", "--out", target)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertFalse(os.path.exists(target))

    def test_decisions_with_a_home_path_leaves_an_existing_file_as_it_was(self):
        self.question("qaaaaaaaaaaa", "Which store holds the sightings?", scope="product")
        self.add("aaaaaaaaaaaa", "answer", {"choice": "Alpha", "why": "See " + self.path()},
                 about=["qaaaaaaaaaaa"], by="owner")
        target = os.path.join(self.tmp.name, "decisions.md")
        with open(target, "w", encoding="utf-8") as handle:
            handle.write("old text\n")
        done = self.run_print("decisions", "--out", target)
        self.assertEqual(done.returncode, 1, done.stderr)
        with open(target, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "old text\n")

    def test_cards_with_a_home_path_exits_1_and_prints_nothing(self):
        self.question("qaaaaaaaaaaa", "Which store at " + self.path() + " holds the sightings?")
        for args in ((), ("--chat",)):
            done = self.cards(*args)
            self.assertEqual(done.returncode, 1, done.stderr)
            self.assertEqual(done.stdout, "")
            self.assertNotIn("idempotency_key", done.stderr)

    def test_cards_with_a_home_path_in_a_question_that_was_sent_still_prints(self):
        self.question("qaaaaaaaaaaa", "Which store at " + self.path() + " holds the sightings?")
        self.sent("saaaaaaaaaaa", "qaaaaaaaaaaa")
        self.question("qbbbbbbbbbbb", "Which unit counts the weights?")
        done = self.cards()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len(self.blocks(done.stdout)), 1)


# Slice S15 of context-reconcile: the prints `name` and `block`, run as commands (seam: The context
# commands of the interface sheet of design.md). Expected values come from the delta spec
# context-print of the change and the interface sheet.
#
# Assumptions:
# - A refusal of `name` may stand on standard output or standard error: a test reads both for the
#   limit or the place, and wants no line of standard output that is the kebab form.
# - The project of a run folder is `<home>/.i2c/runs/<primary checkout, each slash a dash>/`, as the
#   compaction hook and `context-capture` find it; the print names it from `<home>/`.
# - `block` on a folder that does not exist names that folder on standard error, as every other
#   print of `context-print` does for a missing run folder (`no run folder: <path>`).
# - The scratch log of a `block` test is written with `context-record add event`, as a session
#   writes it.

def _scratch_env(home):
    env = {k: v for k, v in os.environ.items()
           if not k.startswith("GIT_") and k not in ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW")}
    env["HOME"] = home
    return env


class NameCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = os.path.realpath(tmp.name)
        self.home = os.path.join(self.tmp, "home")
        os.makedirs(self.home)
        self.repo = None

    def name(self, title, *extra, cwd=None):
        return subprocess.run([sys.executable, PRINT, "name", "--title", title, *extra],
                              capture_output=True, text=True, env=_scratch_env(self.home),
                              cwd=cwd or self.tmp)

    def out(self, done):
        return done.stdout + done.stderr

    def assertKebab(self, done, form):
        self.assertEqual((done.returncode, done.stdout.strip()), (0, form), self.out(done))

    def assertRefused(self, done, *parts, form=None):
        self.assertEqual(done.returncode, 1, self.out(done))
        for part in parts:
            self.assertIn(part, self.out(done))
        if form is not None:
            self.assertNotIn(form, [ln.strip() for ln in done.stdout.splitlines()],
                             "a refusal prints the kebab form:\n" + self.out(done))

    def git(self, *args):
        done = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
                               "-c", "commit.gpgsign=false", "-c", "init.defaultBranch=trunk", *args],
                              capture_output=True, text=True, cwd=self.repo, env=_scratch_env(self.home))
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def make_repo(self):
        """A scratch git repo with one commit on the branch `trunk`."""
        self.repo = os.path.join(self.tmp, "repo")
        os.makedirs(self.repo)
        self.git("init", "-q")
        with open(os.path.join(self.repo, "README.md"), "w", encoding="utf-8") as handle:
            handle.write("A heron counter.\n")
        self.git("add", "README.md")
        self.git("commit", "-q", "-m", "first")
        return self.git("rev-parse", "HEAD")

    def project_runs(self):
        """The folder of the run folders of the project, and its form from `<home>/`."""
        project = os.path.realpath(self.repo).replace("/", "-")
        return (os.path.join(self.home, ".i2c", "runs", project),
                "<home>/.i2c/runs/%s" % project)


class NameFormTest(NameCase):
    """Requirement: The name print checks a run name and gives its kebab form."""

    def test_a_short_run_name(self):
        """Scenario: A short run name
        Fails when: `context-print name --title "PR Rewrite"` does not print `pr-rewrite` alone, or
        exits other than 0 (the print has no `name` yet).
        """
        self.assertKebab(self.name("PR Rewrite"), "pr-rewrite")

    def test_a_run_name_with_other_characters(self):
        """Scenario: A run name with other characters
        Fails when: the slash of `Ledger/Capture system` does not become one dash, so the print is
        not `ledger-capture-system`, or the exit is other than 0.
        """
        self.assertKebab(self.name("Ledger/Capture system"), "ledger-capture-system")

    def test_a_run_of_other_characters_is_one_dash_with_none_at_either_end(self):
        """Scenario: A run name with other characters (the rule of the kebab form: each run of other
        characters one dash, no dash at either end, folded to ASCII)
        Fails when: `--title "(Café) -- Ölscan!"` prints other than `cafe-olscan`: two dashes for a
        run, a dash at an end, or a letter that is not folded to ASCII.
        """
        self.assertKebab(self.name("(Café) -- Ölscan!"), "cafe-olscan")

    def test_a_run_name_of_four_words(self):
        """Scenario: A run name of four words
        Fails when: `Upload retries with backoff` exits other than 1, its output does not name the
        limit of 3 words, or the print holds the kebab form.
        """
        self.assertRefused(self.name("Upload retries with backoff"), "3 words",
                           form="upload-retries-with-backoff")

    def test_three_words_pass(self):
        """Scenario: A run name of four words (the rule "at most 3 words", the side that passes)
        Fails when: a title of exactly 3 words, `Heron count fix`, is refused.
        """
        self.assertKebab(self.name("Heron count fix"), "heron-count-fix")

    def test_a_run_name_too_long(self):
        """Scenario: A run name too long
        Fails when: `Verification passes everywhere` (30 characters) exits other than 1, its output
        does not name the limit of 24 characters, or the print holds the kebab form.
        """
        title = "Verification passes everywhere"
        self.assertEqual(len(title), 30)
        self.assertRefused(self.name(title), "24 characters", form="verification-passes-everywhere")

    def test_the_edge_of_24_characters(self):
        """Scenario: A run name too long (the rule "at most 24 characters after trimming", at each
        side of the edge)
        Fails when: a title of 24 characters is refused, a title of 25 characters passes, or the
        white space around a title counts toward the limit.
        """
        at_limit, over = "Sighting counter rebuild", "Sighting counters rebuild"
        self.assertEqual((len(at_limit), len(over)), (24, 25))
        self.assertKebab(self.name(at_limit), "sighting-counter-rebuild")
        self.assertKebab(self.name("   %s   " % at_limit), "sighting-counter-rebuild")
        self.assertRefused(self.name(over), "24 characters", form="sighting-counters-rebuild")

    def test_a_run_name_with_no_letter_or_digit(self):
        """Scenario: A run name with no letter or digit
        Fails when: `!!!` exits other than 1, or the output does not say that the title gives no
        name.
        """
        done = self.name("!!!")
        self.assertRefused(done)
        self.assertRegex(self.out(done), r"(?i)gives no name")


class NameNewTest(NameCase):
    """Requirement: A new name is checked against the names taken."""

    def test_the_name_of_a_branch(self):
        """Scenario: The name of a branch
        Fails when: with `--new` in a repo with a local branch `pr-rewrite`, the print exits other
        than 1, does not name the branch `pr-rewrite`, or prints the kebab form alone.
        """
        self.make_repo()
        self.git("branch", "pr-rewrite")
        done = self.name("PR Rewrite", "--new", cwd=self.repo)
        self.assertRefused(done, "branch", "pr-rewrite", form="pr-rewrite")

    def test_a_remote_branch_holds_the_name(self):
        """Scenario: The name of a branch (a remote branch counts as the requirement says)
        Fails when: a remote branch `origin/pr-rewrite`, with no local branch of that name, leaves
        the name free under `--new`.
        """
        head = self.make_repo()
        self.git("update-ref", "refs/remotes/origin/pr-rewrite", head)
        done = self.name("PR Rewrite", "--new", cwd=self.repo)
        self.assertRefused(done, "pr-rewrite", form="pr-rewrite")

    def test_the_root_names_the_checkout(self):
        """Scenario: The name of a branch (`--root` names the checkout, by default the current folder)
        Fails when: `--root <repo>` run from another folder does not find the branch `pr-rewrite`
        of that repo.
        """
        self.make_repo()
        self.git("branch", "pr-rewrite")
        done = self.name("PR Rewrite", "--new", "--root", self.repo, cwd=self.tmp)
        self.assertRefused(done, "branch", "pr-rewrite", form="pr-rewrite")

    def test_the_name_of_a_run_folder(self):
        """Scenario: The name of a run folder
        Fails when: a run folder `pr-rewrite` of the project leaves the name free under `--new`, or
        the output names that folder by its full path in place of `<home>/`.
        """
        self.make_repo()
        runs, shown = self.project_runs()
        os.makedirs(os.path.join(runs, "pr-rewrite"))
        done = self.name("PR Rewrite", "--new", cwd=self.repo)
        self.assertRefused(done, shown + "/pr-rewrite", form="pr-rewrite")
        self.assertNotIn(self.home, self.out(done))

    def test_an_active_change_folder_holds_the_name(self):
        """Scenario: An archived change folder (the other side: an active change folder counts)
        Fails when: a change folder `openspec/changes/pr-rewrite` leaves the name free under `--new`,
        or the output does not name that folder.
        """
        self.make_repo()
        os.makedirs(os.path.join(self.repo, "openspec", "changes", "pr-rewrite"))
        done = self.name("PR Rewrite", "--new", cwd=self.repo)
        self.assertRefused(done, "openspec/changes/pr-rewrite", form="pr-rewrite")

    def test_a_free_name(self):
        """Scenario: A free name
        Fails when: with `--new` in a repo where no branch, no change folder and no run folder holds
        `pr-rewrite`, the print is not `pr-rewrite` or the exit is other than 0.
        """
        self.make_repo()
        runs, _shown = self.project_runs()
        os.makedirs(os.path.join(runs, "upload-retries"))
        self.git("branch", "upload-retries")
        self.assertKebab(self.name("PR Rewrite", "--new", cwd=self.repo), "pr-rewrite")

    def test_the_form_only(self):
        """Scenario: The form only
        Fails when: without `--new`, a branch `pr-rewrite` makes the print refuse the name, or the
        print is not `pr-rewrite` with exit 0.
        """
        self.make_repo()
        self.git("branch", "pr-rewrite")
        self.assertKebab(self.name("PR Rewrite", cwd=self.repo), "pr-rewrite")

    def test_an_archived_change_folder(self):
        """Scenario: An archived change folder
        Fails when: a change folder under `openspec/changes/archive/` counts as taken, so `--new`
        refuses `pr-rewrite` or exits other than 0.
        """
        self.make_repo()
        os.makedirs(os.path.join(self.repo, "openspec", "changes", "archive", "pr-rewrite"))
        self.assertKebab(self.name("PR Rewrite", "--new", cwd=self.repo), "pr-rewrite")

    def test_the_limits_hold_with_new(self):
        """Scenario: A run name of four words (the limits hold under `--new` too)
        Fails when: with `--new`, a title of four words is not refused by the limit of 3 words.
        """
        self.make_repo()
        self.assertRefused(self.name("Upload retries with backoff", "--new", cwd=self.repo), "3 words",
                           form="upload-retries-with-backoff")


class BlockTest(unittest.TestCase):
    """Requirement: The block print gives the box of a pull request."""

    NOTE = "> [!NOTE]"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name
        self.run_dir = os.path.join(self.tmp, "runs", "pr-rewrite")
        os.makedirs(self.run_dir)

    def record(self, *args, run=None):
        done = subprocess.run([sys.executable, RECORD, "add", "event", "--run", run or self.run_dir, *args],
                              capture_output=True, text=True, env=_scratch_env(self.tmp), cwd=self.tmp)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def thread(self, name=None, ident=None, run=None):
        args = ["--kind", "thread"]
        if name is not None:
            args += ["--name", name]
        if ident is not None:
            args += ["--thread", ident]
        self.record(*args, run=run)

    def part(self, number, total, after=None):
        args = ["--kind", "part", "--number", str(number), "--of", str(total)]
        if after is not None:
            args += ["--after", after]
        self.record(*args)

    def block(self, *extra, run=None):
        return subprocess.run([sys.executable, PRINT, "block", "--run", run or self.run_dir, *extra],
                              capture_output=True, text=True, env=_scratch_env(self.tmp), cwd=self.tmp)

    def box(self, *extra, run=None):
        done = self.block(*extra, run=run)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout.splitlines()

    def test_a_run_with_a_thread(self):
        """Scenario: A run with a thread
        Fails when: the box of a run whose log holds a `thread` event named `PR Rewrite` and no
        `part` event is not the two lines `> [!NOTE]` and `> **Thread:** PR Rewrite`.
        """
        self.record("--kind", "started", "--step", "idea")
        self.thread("PR Rewrite", "msg_01")
        self.assertEqual(self.box(), [self.NOTE, "> **Thread:** PR Rewrite"])

    def test_a_part_after_the_first(self):
        """Scenario: A part after the first
        Fails when: with `--after-pr 58` on a run whose thread is `Ledger/Capture system` and whose
        part is 4 of 6, the second line is not `> **Thread:** Ledger/Capture system · **Part:** 4 of
        6, after #58`.
        """
        self.thread("Ledger/Capture system")
        self.part(4, 6, "context-artifacts")
        self.assertEqual(self.box("--after-pr", "58"),
                         [self.NOTE, "> **Thread:** Ledger/Capture system \u00b7 **Part:** 4 of 6, after #58"])

    def test_the_first_part(self):
        """Scenario: The first part
        Fails when: on a run whose part is 1 of 6, the second line does not end with `**Part:** 1 of
        6`, or it holds an `after`.
        """
        self.thread("PR Rewrite")
        self.part(1, 6)
        lines = self.box()
        self.assertEqual(lines[0], self.NOTE)
        self.assertTrue(lines[1].endswith("**Part:** 1 of 6"), lines)
        self.assertNotIn("after", lines[1])

    def test_the_first_part_takes_no_number_before_it(self):
        """Scenario: The first part (the rule "after #<number> for a part above 1", at part 1 with
        `--after-pr`)
        Fails when: `--after-pr 58` on a run whose part is 1 of 6 adds an `after` to the line.
        """
        self.thread("PR Rewrite")
        self.part(1, 6)
        self.assertEqual(self.box("--after-pr", "58"),
                         [self.NOTE, "> **Thread:** PR Rewrite \u00b7 **Part:** 1 of 6"])

    def test_no_thread(self):
        """Scenario: No thread
        Fails when: on the run folder `upload-retries`, whose log holds no `thread` event, the
        second line is not `> **Run:** upload-retries`.
        """
        run = os.path.join(self.tmp, "runs", "upload-retries")
        os.makedirs(run)
        self.record("--kind", "started", "--step", "idea", run=run)
        self.assertEqual(self.box(run=run), [self.NOTE, "> **Run:** upload-retries"])

    def test_a_thread_with_no_name(self):
        """Scenario: A thread with no name
        Fails when: the newest `thread` event holds an id and no name, an older one holds the name
        `PR Rewrite`, and the second line is not `> **Thread:** PR Rewrite`.
        """
        self.thread("PR Rewrite", "msg_01")
        self.thread(ident="msg_02")
        self.assertEqual(self.box(), [self.NOTE, "> **Thread:** PR Rewrite"])

    def test_the_newest_named_thread_holds(self):
        """Scenario: A thread with no name (the newest `thread` event that holds a name holds)
        Fails when: of two `thread` events with a name, the box takes the older name.
        """
        self.thread("Old Heron")
        self.thread("PR Rewrite")
        self.assertEqual(self.box(), [self.NOTE, "> **Thread:** PR Rewrite"])

    def test_the_newest_part_holds(self):
        """Scenario: A part after the first (the newest `part` event holds)
        Fails when: of a `part` event 1 of 6 and a newer one 4 of 6, the box takes the older part.
        """
        self.thread("PR Rewrite")
        self.part(1, 6)
        self.part(4, 6, "context-artifacts")
        self.assertEqual(self.box("--after-pr", "58"),
                         [self.NOTE, "> **Thread:** PR Rewrite \u00b7 **Part:** 4 of 6, after #58"])

    def test_a_part_with_no_number_before_it(self):
        """Scenario: A part with no number before it
        Fails when: without `--after-pr` on a run whose part is 4 of 6, the print exits other than 1
        or prints anything on standard output.
        """
        self.thread("PR Rewrite")
        self.part(4, 6, "context-artifacts")
        done = self.block()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")

    def test_no_run_folder_for_the_box(self):
        """Scenario: No run folder for the box
        Fails when: `block` on a folder that does not exist exits other than 2, prints anything on
        standard output, or does not name that folder on standard error (a print with no `block`
        exits 2 too, as an unknown subcommand, and names no folder).
        """
        gone = os.path.join(self.tmp, "runs", "no-such-run")
        done = self.block(run=gone)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertIn(gone, done.stderr)



# Slice S4 of message-tool (appended): the line of the stage in `context-print resume`. Expected values come
# from the delta spec context-print of the change (The resume print shows the stage of the run).
# Assumptions:
# - The log is written by hand in the envelope of `append`, so that the test reads the print and not the
#   write of the record. A stage record names the slice in the field `slice` (the interface sheet).
# - The line of a stage is a line that holds the name of the stage; a run with no `stage` record prints no
#   line that holds the word `stage` in any case (the spec gives no form of the line).
def stage_envelope(ident, at, phase, type_name, body):
    return {"v": 1, "id": ident, "at": at, "run": "my-run", "phase": phase, "type": type_name, "type_v": 1,
            "by": "agent", "source": "tool:context-record", "about": [], "body": body}


class ResumeStageTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "my-run")
        os.makedirs(self.run_dir)
        self.records = [
            stage_envelope("r-aaaaaaaaaaab", "2026-03-01T10:00:00Z", "none", "want",
                           {"text": "Count the wombats with a camera trap", "idea": True}),
            stage_envelope("r-aaaaaaaaaaac", "2026-03-01T10:01:00Z", "none", "event",
                           {"kind": "started", "step": "build"}),
        ]

    def resume(self):
        with open(os.path.join(self.run_dir, "log.jsonl"), "w", encoding="utf-8") as f:
            for record in self.records:
                f.write(json.dumps(record) + "\n")
        env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW")}
        env["HOME"] = self.tmp.name
        return subprocess.run([sys.executable, PRINT, "resume", "--run", self.run_dir], capture_output=True,
                              text=True, env=env, cwd=self.tmp.name)

    def test_the_stage_of_the_run_is_shown_with_its_slice(self):
        # Scenario: The stage of the run
        # Fails when: the resume print of a run whose newest `stage` record holds the name `Tests first`
        # and the slice `S2` holds no line with both, or more than one.
        self.records.append(stage_envelope("r-aaaaaaaaaaad", "2026-03-01T10:02:00Z", "build", "stage",
                                           {"name": "Tests first", "slice": "S2"}))
        done = self.resume()
        self.assertEqual(done.returncode, 0, done.stderr)
        lines = [ln for ln in done.stdout.splitlines() if "Tests first" in ln and "S2" in ln]
        self.assertEqual(len(lines), 1, done.stdout)

    def test_a_run_with_no_stage_prints_no_line_of_a_stage_guard(self):
        # Scenario: A run with no stage
        # Guard: the resume print of today prints no line of a stage, and a log from before the record type
        # `stage` must keep that print once the line of a stage exists.
        # Fails when: the resume print of a run with no `stage` record exits other than 0, or prints a line
        # of a stage (a line that holds the word `stage`), such as a stage of none.
        done = self.resume()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Count the wombats with a camera trap", done.stdout)
        self.assertEqual([ln for ln in done.stdout.splitlines() if re.search(r"(?i)\bstage\b", ln)], [],
                         done.stdout)



# writing-for-owner S2 tests (appended): the cards print of an explained question and of the quick questions.
# The seam is The round of the seam map: the command line of `context-print cards --run <run folder> [--chat]`,
# on a log written here by hand in the envelope of `append`, so that the test reads the print and not the write
# of the record. Expected values come from the delta spec context-print of the change and from the block The
# round of its interface sheet: a section is `### <first line of the question>`, then
# `**What this is about.** <topic>`, the fenced block of `shows`, `**What a wrong pick costs.** <cost>`, and
# `**What each choice leads to.**` with one line `- **<label>:** <leads>` for each choice, each part only when
# its test is yes, then the `:::question` block; the quick questions stand after the sections under the heading
# `### Quick questions`.
# Assumptions: one blank line or more may stand between the parts of a section, and the lines of the list of
# what each choice leads to stand on lines of their own; a question of the type version 3 holds `tests`, and a
# question with no answer of a test is a record of the type version 2 with no `tests`.
EXPLAINED_ASK = "Which store holds the sightings?"
QUICK_ONE_ASK = "Which unit counts the weights?"
QUICK_TWO_ASK = "Should photos be kept?"
EXPLAINED_TOPIC = "The sightings store is where the camera trap leaves each night's photos before the report reads them."
LEADS_ALPHA = "The report reads one file each night, and two traps wait on each other."
LEADS_BETA = "The report queries a table, and the trap needs a database server."
SHOWN_BLOCK = "```mermaid\nflowchart LR\n  Trap --> Store[sightings store] --> Report\n```"
NO_TESTS = {"new": "no", "shape": "no", "weight": "no", "fork": "no"}


def explained_tests(**yes):
    return dict(NO_TESTS, **{key: "yes" for key in yes})


class ExplainedQuestionCardsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.run_dir = os.path.join(self.tmp.name, "my-run")
        os.makedirs(self.run_dir)
        self.log = os.path.join(self.run_dir, "log.jsonl")
        self.records = []

    def env(self):
        env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SESSION_ID", "CONTEXT_NOW")}
        env["HOME"] = self.tmp.name
        return env

    def question(self, ident, ask, version=3, **more):
        body = {"ask": ask, "background": "Background of " + ask,
                "choice": [{"label": "Alpha", "pro": "Alpha is fast", "con": "Alpha is dear"},
                           {"label": "Beta", "pro": "Beta is cheap", "con": "Beta is slow"}],
                "recommended": "Alpha", "why": "Alpha wins on speed"}
        choice_more = more.pop("leads", None)
        if choice_more:
            body["choice"] = [dict(c, leads=leads) for c, leads in zip(body["choice"], choice_more)]
        body.update(more)
        self.records.append({"v": 1, "id": "r-" + ident, "at": "2026-12-19T09:%02d:00Z" % len(self.records),
                             "run": "my-run", "phase": "idea", "type": "question", "type_v": version,
                             "by": "agent", "source": "tool:context-record", "about": [], "body": body})
        with open(self.log, "w", encoding="utf-8") as handle:
            for r in self.records:
                handle.write(json.dumps(r) + "\n")

    def cards(self, *args):
        done = subprocess.run([sys.executable, PRINT, "cards", "--run", self.run_dir, *args],
                              capture_output=True, text=True, env=self.env(), cwd=self.tmp.name)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        return done.stdout

    def block_count(self, out):
        return len(re.findall(r"(?m)^:::question$", out))

    def test_the_section_of_an_explained_question(self):
        # Scenario: The cards print gives the section of an explained question
        # Fails when: the print of a question with `new` and `fork` as yes lacks the heading with its first
        # line, the paragraph that opens with `**What this is about.**`, the list under the bold line
        # `**What each choice leads to.**` with one line for each of its two choices, or the `:::question`
        # block, or holds them in another order.
        self.question("qaaaaaaaaaaa", EXPLAINED_ASK, tests=explained_tests(new=1, fork=1), topic=EXPLAINED_TOPIC,
                      leads=[LEADS_ALPHA, LEADS_BETA])
        out = self.cards()
        section = (r"(?m)^### %s\n\n+\*\*What this is about\.\*\* %s\n\n+\*\*What each choice leads to\.\*\*\n\n+"
                   r"- \*\*Alpha:\*\* %s\n+- \*\*Beta:\*\* %s\n\n+:::question\n%s\n") % (
            re.escape(EXPLAINED_ASK), re.escape(EXPLAINED_TOPIC), re.escape(LEADS_ALPHA), re.escape(LEADS_BETA),
            re.escape(EXPLAINED_ASK))
        self.assertRegex(out, section)

    def test_the_section_holds_no_part_of_a_test_that_is_no(self):
        # Scenario: The cards print gives the section of an explained question
        # Fails when: the section of a question with `shape` and `weight` as no holds a paragraph on what a
        # wrong pick costs or a fenced block.
        self.question("qaaaaaaaaaaa", EXPLAINED_ASK, tests=explained_tests(new=1, fork=1), topic=EXPLAINED_TOPIC,
                      leads=[LEADS_ALPHA, LEADS_BETA])
        out = self.cards()
        self.assertIn("**What each choice leads to.**", out)
        self.assertNotIn("What a wrong pick costs", out)
        self.assertNotIn("```", out)

    def test_quick_questions_stand_together_under_one_heading_after_the_section(self):
        # Scenario: Quick questions stand together under one heading
        # Fails when: the print of three open questions, the second with a yes, does not start with the section
        # of the second question, holds no heading `### Quick questions` after that section, or does not hold
        # the blocks of the first and the third question under that heading in the order of the log.
        self.question("qaaaaaaaaaaa", QUICK_ONE_ASK, tests=NO_TESTS)
        self.question("qbbbbbbbbbbb", EXPLAINED_ASK, tests=explained_tests(new=1), topic=EXPLAINED_TOPIC)
        self.question("qccccccccccc", QUICK_TWO_ASK, tests=NO_TESTS)
        out = self.cards()
        self.assertTrue(out.lstrip().startswith("### %s\n" % EXPLAINED_ASK), out)
        order = (r"(?ms)^### %s\n.*?^:::question\n%s\n.*?^:::\n+### Quick questions\n\n*"
                 r":::question\n%s\n.*?^:::question\n%s\n") % (
            re.escape(EXPLAINED_ASK), re.escape(EXPLAINED_ASK), re.escape(QUICK_ONE_ASK), re.escape(QUICK_TWO_ASK))
        self.assertRegex(out, order)

    def test_the_quick_questions_get_no_section_of_their_own(self):
        # Scenario: Quick questions stand together under one heading
        # Fails when: a quick question of a round that holds a section gets a heading of its own, or the heading
        # `### Quick questions` stands more than once.
        self.question("qaaaaaaaaaaa", QUICK_ONE_ASK, tests=NO_TESTS)
        self.question("qbbbbbbbbbbb", EXPLAINED_ASK, tests=explained_tests(new=1), topic=EXPLAINED_TOPIC)
        self.question("qccccccccccc", QUICK_TWO_ASK, tests=NO_TESTS)
        out = self.cards()
        self.assertEqual(re.findall(r"(?m)^### .*$", out), ["### %s" % EXPLAINED_ASK, "### Quick questions"], out)
        self.assertEqual(self.block_count(out), 3, out)

    def test_a_round_of_four_answers_of_no_has_no_heading(self):
        # Scenario: A round of quick questions alone has no heading
        # Fails when: a round whose open questions each hold four answers of no holds the heading
        # `Quick questions`, a heading or a section of a question, or other than one block for each question.
        self.question("qaaaaaaaaaaa", QUICK_ONE_ASK, tests=NO_TESTS)
        self.question("qccccccccccc", QUICK_TWO_ASK, tests=NO_TESTS)
        out = self.cards()
        self.assertNotIn("Quick questions", out)
        self.assertEqual(re.findall(r"(?m)^#.*$", out), [], out)
        self.assertNotIn("**What", out)
        self.assertTrue(out.startswith(":::question\n%s\n" % QUICK_ONE_ASK), out)
        self.assertEqual(self.block_count(out), 2, out)

    def test_a_round_of_no_and_of_no_answer_has_no_heading(self):
        # Scenario: A round of quick questions alone has no heading
        # The other edge of the scenario: a question with no answer of a test (from before the change) beside a
        # question with four answers of no.
        # Fails when: a round of a question with four answers of no and a question with no answer of a test
        # holds the heading `Quick questions`, a heading or a section of a question, or other than two blocks.
        self.question("qaaaaaaaaaaa", QUICK_ONE_ASK, version=2)
        self.question("qccccccccccc", QUICK_TWO_ASK, tests=NO_TESTS)
        out = self.cards()
        self.assertNotIn("Quick questions", out)
        self.assertEqual(re.findall(r"(?m)^#.*$", out), [], out)
        self.assertNotIn("**What", out)
        self.assertEqual(self.block_count(out), 2, out)

    def test_the_chat_form_of_an_explained_question(self):
        # Scenario: The chat form of an explained question
        # Fails when: `cards --chat` on a question with `shape` as yes lacks the heading with its first line,
        # the fenced block of `shows`, or the question in the lettered chat form after them, in that order.
        self.question("qaaaaaaaaaaa", EXPLAINED_ASK, tests=explained_tests(shape=1), shows=SHOWN_BLOCK)
        out = self.cards("--chat")
        form = r"(?ms)^### %s\n\n+%s\n\n+%s\n.*?^a\. Alpha$.*?^b\. Beta$" % (
            re.escape(EXPLAINED_ASK), re.escape(SHOWN_BLOCK), re.escape(EXPLAINED_ASK))
        self.assertRegex(out, form)
        self.assertNotIn(":::question", out)


if __name__ == "__main__":
    unittest.main()
