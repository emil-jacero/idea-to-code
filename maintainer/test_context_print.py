"""Tests of skills/context/context-print.py (slice S1 of context-core), run as a subprocess.

Expected values come from the spec context-print: `resume` exits 0 and its output holds the
words of the idea. The fixture log is maintainer/fixtures/context/resume-one-idea.jsonl.
"""
import json
import os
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
            "Program design", "Slices and tests", "Critical behaviours")


class DecisionsTest(unittest.TestCase):
    """Slice S10: `context-print decisions --run <run> [--out <file>]` on decisions-full.jsonl.

    The spec fixes the sections, the columns Decision, Decided, By and what each holds, not the
    layout. A test reads a section as the text from its heading to the next of the seven headings."""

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
        section = self.section(self.printed(), "Critical behaviours")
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


if __name__ == "__main__":
    unittest.main()
