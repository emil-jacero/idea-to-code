"""Tests for slice S3 of wider-research-rule: the field in the write stage and the build.

The seam is The Evidence field (design.md, Seam map): the text of the files, read by unit tests.
The tests read the write stage, skills/idea/WRITE.md, and The input of the build,
skills/slice-build/SKILL.md. The two OpenSpec configs are tested in
maintainer/test_openspec_config_example.py (slice S2). No test runs a session: whether a session
fills the field right is the live check at verify.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item or a table row is a sentence of its own). A test
  looks for one sentence that holds every key pattern of its rule, case ignored, except the name
  of the field: `Evidence` with a capital E, in backticks or not, with or without its colon.
- skills/idea/WRITE.md (step 5, the form of the flow) writes the `Evidence:` field as the last
  line of each slice block, after `Done when:`; the field names each evidence file the slice
  rests on, as a path inside the change folder with a few words on what the file settles, or
  holds the one word `none`; a research note is named by the path of its `README.md`; a file
  that shows how a library or a tool outside the repo behaves carries the words `outside tool`;
  the field names no file of a library check; and in a small change with no `## Slices` section,
  the `Evidence:` line stands directly under the heading of the task section.
- skills/idea/WRITE.md, step 9 (Check the change folder, the numbered item `9.`), checks that
  each path of an `Evidence:` field is a file of the change folder, and corrects the field
  where it is not. Step 9 comes before the plan commit of step 10.
- skills/slice-build/SKILL.md, The input, names `Evidence` as a field of a slice block, reads a
  block with no `Evidence` field as a slice with no evidence, and reads the `Evidence:` line
  under the heading of a task section in a change with no `## Slices` section.
- Guard: skills/idea/SECTIONS.md still says that the Libraries section gives the version of each
  library. It passes before the change by design.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
WRITE = SKILLS / "idea" / "WRITE.md"
SECTIONS = SKILLS / "idea" / "SECTIONS.md"
SLICE_BUILD = SKILLS / "slice-build" / "SKILL.md"

# The name of the field: a capital E, so that the lower-case word `evidence` (the folder, an
# evidence file) does not count as the field.
EVIDENCE = r"(?-i:`?Evidence\b:?`?)"


def rel(path):
    return Path(path).relative_to(REPO_ROOT).as_posix()


def read(path):
    path = Path(path)
    assert path.is_file(), f"{rel(path)} does not exist"
    return path.read_text(encoding="utf-8")


def sentences(text):
    out = []
    for line in text.splitlines():
        for part in re.split(r"(?<=[.!?])\s+", line.strip()):
            if part:
                out.append(part)
    return out


def matching_sentences(text, *patterns):
    pats = [re.compile(p, re.I) for p in patterns]
    return [s for s in sentences(text) if all(p.search(s) for p in pats)]


def section(text, heading):
    """The body of the `## <heading>` section of text, up to the next heading of level 2."""
    match = re.search(r"(?ms)^## " + re.escape(heading) + r"\s*$(.*?)(?=^## |\Z)", text)
    return match.group(1) if match else ""


def numbered_item(text, n):
    """The text of the numbered item `<n>.` of text, up to the item `<n+1>.`."""
    match = re.search(r"(?ms)^" + str(n) + r"\. (.*?)(?=^" + str(n + 1) + r"\. |\Z)", text)
    return match.group(1) if match else ""


class TextCase(unittest.TestCase):
    """A test case that reads the files lazily, so a missing file fails the test itself."""

    def write(self):
        return read(WRITE)

    def step_9(self):
        return numbered_item(self.write(), 9)

    def the_input(self):
        return section(read(SLICE_BUILD), "The input")

    def assertRule(self, text, name, *patterns):
        self.assertTrue(matching_sentences(text, *patterns),
                        f"no sentence of {name} holds all of {patterns}")

    def assertWriteRule(self, *patterns):
        self.assertRule(self.write(), rel(WRITE), *patterns)

    def assertInputRule(self, *patterns):
        self.assertRule(self.the_input(), f"The input of {rel(SLICE_BUILD)}", *patterns)


# ---------------------------------------------------------------------------
# evidence-for-writers: A slice names the evidence it rests on
# ---------------------------------------------------------------------------


class ASliceThatRestsOnAResearchNote(TextCase):
    """Scenario: A slice that rests on a research note."""

    def test_the_write_stage_writes_the_field_as_the_last_line_of_each_slice_block(self):
        self.assertWriteRule(EVIDENCE, r"\blast\b|\bsixth\b|\bafter (the )?`?Done when:?`?",
                             r"\bslice block\b|\bblock\b|\bline\b")

    def test_the_field_names_each_file_as_a_path_inside_the_change_folder(self):
        self.assertWriteRule(EVIDENCE, r"\bpaths?\b", r"\bchange folder\b",
                             r"\bevidence files?\b|\bfiles?\b")

    def test_the_field_says_what_each_file_settles(self):
        self.assertWriteRule(EVIDENCE, r"\bsettles?\b", r"\bfiles?\b|\bpaths?\b")

    def test_a_research_note_is_named_by_its_readme(self):
        self.assertWriteRule(EVIDENCE, r"\bnotes?\b", r"`?README\.md`?")


class ASliceWithNoEvidence(TextCase):
    """Scenario: A slice with no evidence."""

    def test_the_field_holds_none_when_the_slice_rests_on_no_evidence_file(self):
        self.assertWriteRule(EVIDENCE, r"`none`")


class AFileOnAnOutsideTool(TextCase):
    """Scenario: A file on an outside tool."""

    def test_a_file_on_a_library_or_a_tool_outside_the_repo_carries_outside_tool(self):
        self.assertWriteRule(r"`outside tool`", r"\blibrar(y|ies)\b",
                             r"\boutside the repo\b|\bbehaves?\b|\bshows?\b")

    def test_the_words_outside_tool_stand_in_the_field(self):
        self.assertWriteRule(r"`outside tool`", EVIDENCE + r"|\bfield\b|\bentry\b")


class ANamedFileIsMissing(TextCase):
    """Scenario: A named file is missing. The check stands in step 9, before the plan commit of
    step 10."""

    def test_step_9_checks_that_each_named_path_is_a_file_of_the_change_folder(self):
        self.assertRule(self.step_9(), f"step 9 of {rel(WRITE)}", EVIDENCE, r"\bpaths?\b",
                        r"\bfiles?\b|\bexists?\b", r"\bchange folder\b")

    def test_step_9_corrects_a_field_that_names_no_file_of_the_change_folder(self):
        self.assertRule(self.step_9(), f"step 9 of {rel(WRITE)}", r"\bcorrect",
                        EVIDENCE + r"|\bfield\b|\bpaths?\b")

    def test_guard_step_9_comes_before_the_plan_commit(self):
        # Guard: the check of the change folder stands before the step of the plan commit.
        self.assertTrue(self.step_9(), f"{rel(WRITE)} has no step 9")
        self.assertRule(numbered_item(self.write(), 10), f"step 10 of {rel(WRITE)}",
                        r"\bplan commit\b")


# ---------------------------------------------------------------------------
# evidence-for-writers: A slice names no library check
# ---------------------------------------------------------------------------


class ASliceThatUsesACheckedLibrary(TextCase):
    """Scenario: A slice that uses a checked library."""

    def test_the_field_names_no_file_of_a_library_check(self):
        self.assertWriteRule(EVIDENCE, r"\blibrary checks?\b",
                             r"\bnames? no\b|\bnever\b|\bno file\b|\bnot\b")

    def test_guard_the_libraries_section_gives_the_version_of_each_library(self):
        # Guard: the form of the Libraries section names the version of each library.
        self.assertRule(read(SECTIONS), rel(SECTIONS), r"\b(each|one line for each) librar",
                        r"\bversion\b")


# ---------------------------------------------------------------------------
# evidence-for-writers: A change with no Slices section holds the line in its tasks
# ---------------------------------------------------------------------------


class ASmallChange(TextCase):
    """Scenario: A small change."""

    def test_the_write_stage_writes_the_line_directly_under_the_heading_of_the_task_section(self):
        self.assertWriteRule(EVIDENCE, r"\bdirectly under\b", r"\bheading\b")

    def test_the_line_is_written_in_a_change_with_no_slices_section(self):
        self.assertWriteRule(EVIDENCE, r"\bdirectly under\b",
                             r"\bsmall change\b|\bno `?## Slices`?|\bwithout (the )?`?## Slices`?")

    def test_the_build_reads_the_line_under_the_heading_of_a_task_section(self):
        self.assertInputRule(EVIDENCE, r"\bdirectly under\b|\bunder (its|the) heading\b",
                             r"\bheading\b")


# ---------------------------------------------------------------------------
# evidence-for-writers: The build reads a plan from before the field
# ---------------------------------------------------------------------------


class APlanWithFiveFields(TextCase):
    """Scenario: A plan with five fields."""

    def test_the_input_names_evidence_as_a_field_of_a_slice_block(self):
        self.assertInputRule(EVIDENCE, r"\bfields?\b", r"\bblock\b")

    def test_a_block_with_no_evidence_field_reads_as_a_slice_with_no_evidence(self):
        self.assertInputRule(EVIDENCE,
                             r"\b(no|without( an?| the)?) (?-i:`?Evidence\b)|\bfive fields\b"
                             r"|\b(has|holds|lacks) no (such )?field\b|\black",
                             r"\bno evidence\b|`none`")


if __name__ == "__main__":
    unittest.main()
