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
        out = self.printed()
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


if __name__ == "__main__":
    unittest.main()
