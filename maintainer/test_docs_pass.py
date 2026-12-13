"""Tests for slice S11 of run-ladder: the docs pass of the build and the docs check of verify.

The seam is the text of skills/slice-build/SKILL.md (After the last slice), skills/slice-build/BRIEFS.md
(the brief of the docs writer), skills/verify/SKILL.md, and the stages Report and hand-off of
docs/reference/build.md and Review of docs/reference/verify.md. No test runs a session. The live
check by hand (task 11.5) belongs to verify.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item or a table row is a sentence of its own). A test
  looks for one sentence that holds every key pattern of its rule, case ignored. Removing that
  sentence turns the test red. A missing file reads as empty text, so each test fails on its
  assertion.
- The brief of the docs writer is a section of BRIEFS.md whose heading holds "Docs writer". Its
  rules are tested in that section only; the rules of the build are tested in the section
  "After the last slice" of SKILL.md; the rules of verify in SKILL.md of verify.
- The reference docs name the docs pass and the docs check, and add no stage.
- The tests are in the order of the scenarios of the docs-pass delta spec.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BUILD_SKILL = REPO_ROOT / "skills" / "slice-build" / "SKILL.md"
BRIEFS = REPO_ROOT / "skills" / "slice-build" / "BRIEFS.md"
VERIFY_SKILL = REPO_ROOT / "skills" / "verify" / "SKILL.md"
BUILD_DOC = REPO_ROOT / "docs" / "reference" / "build.md"
VERIFY_DOC = REPO_ROOT / "docs" / "reference" / "verify.md"


def read(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def section(text, heading_pattern):
    """The text from the first heading that matches to the next heading of the same or higher level."""
    lines = text.splitlines()
    start = level = None
    for i, line in enumerate(lines):
        m = re.match(r"(#+)\s+(.*)", line)
        if start is None:
            if m and re.search(heading_pattern, m.group(2), re.I):
                start, level = i, len(m.group(1))
        elif m and len(m.group(1)) <= level:
            return "\n".join(lines[start:i])
    return "\n".join(lines[start:]) if start is not None else ""


def sentences(text):
    out = []
    for line in text.splitlines():
        for part in re.split(r"(?<=[.!?])\s+", line.strip()):
            if part:
                out.append(part)
    return out


def has_sentence(text, *patterns):
    pats = [re.compile(p, re.I) for p in patterns]
    return any(all(p.search(s) for p in pats) for s in sentences(text))


class RuleCase(unittest.TestCase):
    def assertRule(self, text, label, *patterns):
        self.assertTrue(
            has_sentence(text, *patterns),
            f"no sentence of {label} holds all of {patterns}",
        )


class BuildDocsPassCase(RuleCase):
    def setUp(self):
        self.after = section(read(BUILD_SKILL), r"^After the last slice")
        self.brief = section(read(BRIEFS), r"docs writer")

    def rule(self, *patterns):
        self.assertRule(self.after, "After the last slice of slice-build/SKILL.md", *patterns)

    def brief_rule(self, *patterns):
        self.assertRule(self.brief, "the Docs writer section of slice-build/BRIEFS.md", *patterns)

    # A change that alters documented behaviour
    def test_the_build_starts_one_fresh_docs_writer_after_the_last_code_commit(self):
        self.rule(r"docs writer", r"fresh sub-agent", r"last (slice|code commit)")

    def test_the_docs_writer_reads_the_diff_and_the_change_folder(self):
        self.brief_rule(r"\bdiff\b", r"change folder")

    def test_the_docs_writer_corrects_each_doc_that_the_change_made_false_or_incomplete(self):
        self.brief_rule(r"correct", r"\bdoc", r"false", r"incomplete")

    def test_the_brief_says_what_a_doc_is(self):
        self.brief_rule(r"\bdoc\b", r"README", r"docs folder", r"not run")

    def test_a_changelog_that_a_release_tool_writes_is_no_doc(self):
        self.brief_rule(r"changelog", r"release tool", r"no doc|not a doc|is not")

    def test_the_docs_writer_changes_no_code_and_no_test_file(self):
        self.brief_rule(r"change no code", r"no test file")

    def test_the_build_makes_one_docs_commit(self):
        self.rule(r"one docs commit")

    def test_the_docs_commit_comes_before_the_commit_of_the_build_report(self):
        self.rule(r"docs commit", r"before", r"build[- ]report")

    def test_the_docs_commit_comes_after_the_last_code_commit(self):
        self.rule(r"docs commit", r"after", r"last code commit")

    def test_the_build_report_names_the_docs_commit(self):
        self.rule(r"build report|report", r"names? the docs commit")

    # No doc is touched by the change
    def test_the_build_makes_no_docs_commit_when_no_doc_changed(self):
        self.rule(r"no docs commit|make[s]? no (docs )?commit", r"no doc changed|when no doc")

    def test_the_build_report_says_that_no_doc_changed(self):
        self.rule(r"report", r"says? that no doc changed")

    # A doc that the plan forgot
    def test_the_docs_writer_corrects_a_doc_that_no_task_names(self):
        self.brief_rule(r"no task", r"names? (a|the) doc", r"still")

    # A docs test fails after the docs pass
    def test_after_the_docs_commit_the_build_runs_the_test_command_and_the_check_command(self):
        self.rule(r"after the docs", r"test command", r"check command")

    def test_when_one_fails_a_fresh_docs_writer_corrects_the_docs_once_more(self):
        self.rule(r"fails?", r"fresh docs writer", r"once more|one more|once")

    # The failure stays
    def test_a_failure_that_stays_goes_to_the_owner_as_one_question(self):
        self.rule(r"failure", r"stays?|remains?", r"owner", r"one question")

    def test_no_build_report_is_written_before_the_answer(self):
        self.rule(r"no build report", r"before the answer")


class VerifyDocsCheckCase(RuleCase):
    def setUp(self):
        self.text = read(VERIFY_SKILL)

    def rule(self, *patterns):
        self.assertRule(self.text, "verify/SKILL.md", *patterns)

    # A doc still names a removed flag
    def test_verify_reads_each_doc_that_the_diff_touched(self):
        self.rule(r"docs check|\bdocs?\b", r"each doc", r"diff", r"touched")

    def test_verify_reads_each_doc_that_names_a_thing_that_the_diff_changed(self):
        self.rule(r"\bdoc", r"names? a thing", r"command", r"flag", r"key", r"file", r"behaviour")

    def test_a_sentence_that_the_change_made_false_is_a_finding_that_names_the_doc_and_the_line(self):
        self.rule(r"sentence", r"made false", r"finding", r"names? the doc", r"\bline\b")

    def test_the_report_lists_the_docs_check_findings_under_a_source_of_their_own(self):
        self.rule(r"report", r"docs check", r"source of (its|their) own")

    # The docs are true
    def test_the_report_lists_the_docs_check_with_no_finding_when_the_docs_are_true(self):
        self.rule(r"docs check", r"no finding")

    def test_the_docs_check_is_one_of_the_fixed_checks_of_step_4(self):
        step4 = section_of_step(self.text, 4)
        self.assertTrue(
            has_sentence(step4, r"docs check"),
            "step 4 of verify/SKILL.md names no docs check",
        )


def section_of_step(text, n):
    """The block from the line `n. ` to the line `n+1. ` of a numbered list."""
    lines = text.splitlines()
    out, on = [], False
    for line in lines:
        if re.match(rf"{n}\.\s", line):
            on = True
        elif on and re.match(rf"{n + 1}\.\s", line):
            break
        if on:
            out.append(line)
    return "\n".join(out)


class ReferenceDocsCase(RuleCase):
    def test_the_build_reference_names_the_docs_pass_in_whole_suite_and_docs(self):
        # The docs pass stays as it is, inside the stage Whole suite and docs (design.md of
        # build-stages-and-tests, Non-Goals; decision "What happens to the docs pass of the build
        # in this change?").
        # Scenario: Each phase document holds its stages in order
        # Fails when: the stage Whole suite and docs of build.md is missing, or names no docs pass and no docs commit
        stage = section(read(BUILD_DOC), r"^Stage \d+: Whole suite and docs\s*$")
        self.assertRule(stage, "stage Whole suite and docs of docs/reference/build.md",
                        r"docs pass|docs writer", r"docs commit")

    def test_the_verify_reference_names_the_docs_check_in_review(self):
        stage = section(read(VERIFY_DOC), r"^Stage 3: Review|Review")
        self.assertRule(stage, "stage Review of docs/reference/verify.md", r"docs check")

    def test_the_references_add_no_stage(self):
        build = re.findall(r"^## Stage \d+", read(BUILD_DOC), re.M)
        verify = re.findall(r"^## Stage \d+", read(VERIFY_DOC), re.M)
        self.assertEqual((len(build), len(verify)), (6, 6))
        self.assertNotRegex(read(BUILD_DOC), r"(?im)^## Stage \d+: (the )?docs")
        self.assertNotRegex(read(VERIFY_DOC), r"(?im)^## Stage \d+: (the )?docs")


if __name__ == "__main__":
    unittest.main()
