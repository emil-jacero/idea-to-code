"""Tests for slice S2 of the change build-apply-lessons: the writers get the context of the CLI.

The expected values come from the slice-build delta spec of the change (requirement The
writers get the context of the CLI, scenario The brief of a writer), the design decision The
writers get the context of the CLI; the guidance stays with the session, and the Done when
line of S2: the text tests find `context` and `contextFiles` among the inputs of both briefs,
`operationGuidance` with the session, and no line addressed to OpenSpec's apply skill in the
example config.

The seam is the text of skills/slice-build/BRIEFS.md (the briefs `## Test writer` and
`## Code writer`, and the bullet list under "Inputs:" of each), skills/slice-build/SKILL.md
(The input), skills/build/SKILL.md (its numbered steps) and examples/openspec-config.yaml.
No test runs a session.

The contract (the writer of the skill text follows it):

- `context` and `contextFiles` are the keys that `openspec instructions apply --change <change>
  --json` returns; the text names each of them in a code span. An input of a brief may name the
  context as `context` or as the project context.
- A rule stands in one sentence. A sentence ends at a full stop, a question or exclamation mark,
  or at the end of a line. A test looks for one sentence that holds every key pattern of its
  rule, case ignored. A missing file reads as empty text, so each test fails on its assertion.
- A test whose name starts with `test_guard_` holds before the change by design.

Slice S8 of idea-stages-and-ledger adds the slice-build scenarios A slice with the field and A
slice without the field: the input of the slice block of the test-writer brief names `May affect`
beside Delivers, Seam and Done when, and says that the line goes in only where the block holds
it; The input of skills/slice-build/SKILL.md names `May affect` as a field that a block may hold.

Slice S9 of idea-stages-and-ledger adds the slice-build scenarios A change folder with a decisions
file and A change folder from before: an input of each brief names the path of `decisions.md`
beside the paths of `contextFiles`, only where the change folder holds the file, and one sentence
of skills/slice-build/SKILL.md names `decisions.md` for the briefs.

Slice S8 of build-stages-and-tests modifies the requirement The test writer gets the tests that a
slice may affect: the report of the test writer may name more tests that the slice may affect,
under `Added to the test list` (the interface sheet of design.md, block The text of the skills).
The class TheReportMayNameMoreTestsThatTheSliceMayAffect reads the input of the slice block and
the list under the line "Report:" of the test-writer brief; each of its tests names its scenario
and the wrong behaviour that makes it fail, in its two lines.
"""

import re
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
BRIEFS = REPO_ROOT / "skills" / "slice-build" / "BRIEFS.md"
SLICE_BUILD = REPO_ROOT / "skills" / "slice-build" / "SKILL.md"
BUILD = REPO_ROOT / "skills" / "build" / "SKILL.md"
EXAMPLE = REPO_ROOT / "examples" / "openspec-config.yaml"

CONTEXT = r"`context`|\bproject context\b"
CONTEXT_FILES = r"`contextFiles`"
GUIDANCE = r"`operationGuidance`"
# The fixed path of the change folder that the briefs named before this change.
CHANGE_FOLDER = r"openspec/changes/<(change|name)>"
APPLY_INSTRUCTIONS = r"openspec instructions apply|\bapply instructions\b"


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


def inputs(brief):
    """The bullets of the list under the line "Inputs:" of a brief, each with its continuation."""
    lines = brief.splitlines()
    start = next((i for i, line in enumerate(lines) if line.strip() == "Inputs:"), None)
    if start is None:
        return []
    bullets = []
    for line in lines[start + 1:]:
        if line.startswith("- "):
            bullets.append(line)
        elif line.startswith("  ") and bullets:
            bullets[-1] += " " + line.strip()
        elif line.strip() and bullets:
            break
    return bullets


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


def numbered_steps(text):
    """Each numbered step of a Markdown list, with its continuation lines."""
    return [m.group(0) for m in re.finditer(r"(?m)^\d+\. .*(?:\n(?!\d+\. |\n).*)*", text)]


class BriefCase(unittest.TestCase):
    BRIEF = None  # the heading of the brief

    def setUp(self):
        self.inputs = inputs(section(read(BRIEFS), r"^%s$" % self.BRIEF))

    def assertInput(self, pattern, what):
        self.assertTrue(any(re.search(pattern, b, re.I) for b in self.inputs),
                        "no input of the brief %s names %s" % (self.BRIEF, what))


class TestTheBriefOfTheTestWriter(BriefCase):
    """Scenario The brief of a writer: when the session starts a test writer for a slice, the
    brief holds the project context of `openspec/config.yaml` and each path of
    `contextFiles`."""

    BRIEF = "Test writer"

    def test_an_input_holds_the_project_context(self):
        self.assertInput(CONTEXT, "the project context (`context`)")

    def test_an_input_holds_the_paths_of_context_files(self):
        self.assertInput(CONTEXT_FILES, "`contextFiles`")

    def test_no_input_names_the_fixed_path_of_the_change_folder(self):
        # Requirement: the context of the CLI comes in place of fixed paths of the change folder.
        fixed = [b for b in self.inputs if re.search(CHANGE_FOLDER, b)]
        self.assertEqual(fixed, [], "an input of the test-writer brief still names the fixed "
                                    "path of the change folder")

    def test_guard_no_input_holds_the_operation_guidance(self):
        # Guard (requirement: the `operationGuidance` stays with the session). No brief holds
        # it before the change, and none may after.
        self.assertTrue(self.inputs, "the test-writer brief has no inputs")
        self.assertFalse(any(re.search(r"operationGuidance", b) for b in self.inputs),
                         "an input of the test-writer brief holds the operation guidance")


class TestTheBriefOfTheCodeWriter(BriefCase):
    """Requirement The writers get the context of the CLI: each writer, the code writer too,
    gets the `context` text and the `contextFiles` paths."""

    BRIEF = "Code writer"

    def test_an_input_holds_the_project_context(self):
        self.assertInput(CONTEXT, "the project context (`context`)")

    def test_an_input_holds_the_paths_of_context_files(self):
        self.assertInput(CONTEXT_FILES, "`contextFiles`")

    def test_no_input_names_the_fixed_path_of_the_change_folder(self):
        fixed = [b for b in self.inputs if re.search(CHANGE_FOLDER, b)]
        self.assertEqual(fixed, [], "an input of the code-writer brief still names the fixed "
                                    "path of the change folder")

    def test_guard_no_input_holds_the_operation_guidance(self):
        # Guard (requirement: the `operationGuidance` stays with the session).
        self.assertTrue(self.inputs, "the code-writer brief has no inputs")
        self.assertFalse(any(re.search(r"operationGuidance", b) for b in self.inputs),
                         "an input of the code-writer brief holds the operation guidance")


class TestTheSessionKeepsTheApplyInstructions(unittest.TestCase):
    """Done when: `context` and `contextFiles` go to the writers, `operationGuidance` stays
    with the session (skills/slice-build/SKILL.md, The input; skills/build/SKILL.md)."""

    def setUp(self):
        self.input = section(read(SLICE_BUILD), r"^The input$")

    def test_the_input_names_the_apply_instructions_of_the_cli(self):
        self.assertTrue(has_sentence(self.input, APPLY_INSTRUCTIONS, CONTEXT_FILES),
                        "no sentence of The input names `contextFiles` of the apply "
                        "instructions of the CLI")

    def test_the_input_gives_context_and_context_files_to_the_writers(self):
        self.assertTrue(has_sentence(self.input, r"`context`", CONTEXT_FILES,
                                     r"\bbriefs?\b|\bwriters?\b"),
                        "no sentence of The input gives `context` and `contextFiles` to the "
                        "writers")

    def test_the_input_keeps_the_operation_guidance_with_the_session(self):
        self.assertTrue(has_sentence(self.input, GUIDANCE,
                                     r"\bkeeps?\b|\bkept\b|\bstays?\b|\bsession\b|\byou\b"),
                        "no sentence of The input keeps `operationGuidance` with the session")

    def test_a_step_of_the_build_command_keeps_the_three_keys(self):
        steps = numbered_steps(read(BUILD))
        hits = [s for s in steps
                if re.search(r"`context`", s) and re.search(CONTEXT_FILES, s)
                and re.search(GUIDANCE, s)]
        self.assertTrue(hits, "no step of skills/build/SKILL.md keeps `context`, "
                              "`contextFiles` and `operationGuidance`")


class TestTheExampleConfigSpeaksToTheBuild(unittest.TestCase):
    """Done when: no line addressed to OpenSpec's apply skill in the example config."""

    def setUp(self):
        self.text = read(EXAMPLE)

    def test_no_line_is_addressed_to_the_apply_skill_of_openspec(self):
        flat = re.sub(r"\s+", " ", self.text)
        hits = re.findall(r"[^.\"]*\bapply skill\b[^.\"]*", flat, re.I)
        self.assertTrue(self.text, "examples/openspec-config.yaml is missing")
        self.assertEqual(hits, [], "examples/openspec-config.yaml still speaks to OpenSpec's "
                                   "apply skill")

    def test_guard_the_build_line_stays_in_the_apply_guidance(self):
        # Guard: the line that sends a request in words to the build command stays, as the
        # owner's backup; the design keeps the guard line of the build.
        guidance = (yaml.safe_load(self.text) or {}).get("operations", {}) \
            .get("apply", {}).get("guidance", [])
        hits = [g for g in guidance
                if "idea-to-code:build" in g and "openspec-apply-change" in g]
        self.assertTrue(hits, "the apply guidance of examples/openspec-config.yaml lost the "
                              "build line")


# ---------------------------------------------------------------------------
# idea-stages-and-ledger, slice S8: the test writer gets the tests that a slice may affect
# ---------------------------------------------------------------------------

MAY_AFFECT = r"`?May affect:?`?"
SLICE_BLOCK_INPUT = r"\bslice block\b"


class TheTestWriterGetsTheTestsThatASliceMayAffect(BriefCase):
    """Scenarios A slice with the field and A slice without the field (slice-build, requirement
    The test writer gets the tests that a slice may affect). The input of the slice block of the
    test-writer brief holds `May affect` beside the Delivers, Seam and Done when of the slice,
    only where the block holds that field."""

    BRIEF = "Test writer"

    def slice_block_inputs(self):
        return [b for b in self.inputs if re.search(SLICE_BLOCK_INPUT, b, re.I)]

    def test_the_slice_block_input_holds_may_affect_with_delivers_seam_and_done_when(self):
        # Scenario: A slice with the field.
        hits = [b for b in self.slice_block_inputs()
                if all(re.search(p, b) for p in (r"\bDelivers\b", r"\bSeam\b", r"\bDone when\b",
                                                 MAY_AFFECT))]
        self.assertTrue(hits, "no input of the test-writer brief hands on the `May affect` line "
                              "with the Delivers, Seam and Done when of the slice")

    def test_the_may_affect_line_is_handed_on_only_where_the_block_holds_it(self):
        # Scenario: A slice without the field: a block of four fields gives no `May affect:` line.
        hits = [b for b in self.inputs
                if re.search(MAY_AFFECT, b)
                and re.search(r"\b(where|when|if)\b.*\b(holds?|has|names?)\b|\bonly\b"
                              r"|\bfour fields\b|\bleave (it )?out\b|\bno line\b", b, re.I)]
        self.assertTrue(hits, "no input of the test-writer brief says that the `May affect` line "
                              "goes in only where the slice block holds it")

    def test_guard_the_slice_block_input_holds_delivers_seam_and_done_when(self):
        # Guard (scenario A slice without the field): the brief keeps the Delivers, Seam and
        # Done when of the slice.
        hits = [b for b in self.slice_block_inputs()
                if all(re.search(p, b) for p in (r"\bDelivers\b", r"\bSeam\b", r"\bDone when\b"))]
        self.assertTrue(hits, "no input of the test-writer brief holds the Delivers, Seam and "
                              "Done when of the slice")


class TheInputNamesTheMayAffectField(unittest.TestCase):
    """Task 8.3 for scenario A slice with the field: The input of skills/slice-build/SKILL.md
    names `May affect` as a field that a slice block may hold."""

    def test_the_input_names_may_affect_as_a_field_a_block_may_hold(self):
        text = section(read(SLICE_BUILD), r"^The input$")
        self.assertTrue(has_sentence(text, MAY_AFFECT, r"\bmay (also )?hold\b|\bmay have\b"
                                     r"|\boptional\b|\bwhere\b|\bwhen\b|\bfifth\b"),
                        "no sentence of The input of skills/slice-build/SKILL.md names `May "
                        "affect` as a field that a slice block may hold")


# ---------------------------------------------------------------------------
# build-stages-and-tests, slice S8: the report of the test writer may name more tests that the
# slice may affect (modified requirement The test writer gets the tests that a slice may affect)
# ---------------------------------------------------------------------------

ADDED_TO_THE_LIST = r"Added to the test list"
# A report item that the brief keeps only for a slice whose block holds the `May affect` field.
ONLY_WITH_THE_FIELD = (r"\bonly (where|when|if)\b[^.]*" + MAY_AFFECT
                       + r"|" + MAY_AFFECT + r"[^.]*\bonly\b")


def report_items(brief):
    """The bullets of the list under the line "Report:" of a brief, each with its continuation."""
    lines = brief.splitlines()
    start = next((i for i, line in enumerate(lines) if line.strip() == "Report:"), None)
    if start is None:
        return []
    bullets = []
    for line in lines[start + 1:]:
        if line.startswith("- "):
            bullets.append(line)
        elif line.startswith("  ") and bullets:
            bullets[-1] += " " + line.strip()
        elif line.strip() and bullets:
            break
    return bullets


class TheReportMayNameMoreTestsThatTheSliceMayAffect(BriefCase):

    BRIEF = "Test writer"

    def test_the_input_of_the_may_affect_line_points_to_the_report_for_more_tests(self):
        # Scenario: A slice with the field
        # Fails when: the test-writer brief hands on the `May affect` line as the whole list of the tests that the slice may break, with no word that the report may name more of them
        hits = [b for b in self.inputs
                if re.search(MAY_AFFECT, b) and re.search(r"\bDelivers\b", b)
                and re.search(ADDED_TO_THE_LIST + r"|\b(your|the|its) report\b", b, re.I)]
        self.assertTrue(hits, "no input of the test-writer brief that hands on the `May affect` "
                              "line says that the report may name more tests that the slice may "
                              "affect")

    def test_a_slice_without_the_field_keeps_the_report_item_of_the_added_tests(self):
        # Scenario: A slice without the field
        # Fails when: the report of the test writer lacks the item `Added to the test list`, or keeps it only for a slice whose block holds a `May affect` line, so the test writer of a slice of four fields names no test that the slice may break
        brief = section(read(BRIEFS), r"^%s$" % self.BRIEF)
        items = [b for b in report_items(brief) if re.search(ADDED_TO_THE_LIST, b)]
        self.assertTrue(items, "the report of the test-writer brief holds no item `Added to the "
                               "test list`")
        self.assertEqual([b for b in items if re.search(ONLY_WITH_THE_FIELD, b, re.I)], [],
                         "the item `Added to the test list` of the report stands only where the "
                         "slice block holds `May affect`")


# ---------------------------------------------------------------------------
# idea-stages-and-ledger, slice S9: the briefs of the writers name the decisions file
# ---------------------------------------------------------------------------

DECISIONS_FILE = r"decisions\.md"
ONLY_WHERE = (r"\b(where|when|if)\b.*\b(holds?|has|exists?)\b|\bonly\b|\bleave (it )?out\b"
              r"|\bno such file\b|\bnames? none\b")


class BriefNamesTheDecisionsFile:
    """Scenarios A change folder with a decisions file and A change folder from before
    (slice-build, requirement The briefs of the writers name the decisions file). An input of the
    brief names the path of `decisions.md`, in the bullet of `contextFiles` or in the bullet next
    to it, and says that the path goes in only where the change folder holds the file."""

    def decisions_inputs(self):
        return [b for b in self.inputs if re.search(DECISIONS_FILE, b)]

    def test_an_input_names_the_path_of_the_decisions_file(self):
        # Scenario: A change folder with a decisions file.
        self.assertInput(DECISIONS_FILE, "the path of `decisions.md`")

    def test_the_decisions_file_stands_beside_the_paths_of_context_files(self):
        # Scenario: A change folder with a decisions file: beside the paths of `contextFiles`.
        files = [i for i, b in enumerate(self.inputs) if re.search(CONTEXT_FILES, b)]
        decisions = [i for i, b in enumerate(self.inputs) if re.search(DECISIONS_FILE, b)]
        self.assertTrue(files, "no input of the brief %s names `contextFiles`" % self.BRIEF)
        self.assertTrue(any(abs(i - j) <= 1 for i in files for j in decisions),
                        "the brief %s names `decisions.md` in no input beside the paths of "
                        "`contextFiles`" % self.BRIEF)

    def test_the_path_goes_in_only_where_the_change_folder_holds_the_file(self):
        # Scenario: A change folder from before: the brief names no decisions file.
        hits = [b for b in self.decisions_inputs() if re.search(ONLY_WHERE, b, re.I)]
        self.assertTrue(hits, "no input of the brief %s says that the path of `decisions.md` goes "
                              "in only where the change folder holds the file" % self.BRIEF)


class TheTestWriterBriefNamesTheDecisionsFile(BriefNamesTheDecisionsFile, BriefCase):
    BRIEF = "Test writer"


class TheCodeWriterBriefNamesTheDecisionsFile(BriefNamesTheDecisionsFile, BriefCase):
    BRIEF = "Code writer"


class TheSliceBuildNamesTheDecisionsFileForTheBriefs(unittest.TestCase):
    """Task 9.3 for scenario A change folder with a decisions file: one sentence of
    skills/slice-build/SKILL.md names `decisions.md` beside the briefs or their placeholders. A
    short form is enough, since the body of that file stands near the size limit of check d."""

    def test_a_sentence_names_the_decisions_file_for_the_briefs(self):
        self.assertTrue(has_sentence(read(SLICE_BUILD), DECISIONS_FILE,
                                     r"\bbriefs?\b|\bplaceholders?\b|\bwriters?\b"),
                        "no sentence of skills/slice-build/SKILL.md names `decisions.md` for the "
                        "briefs of the writers")


# ---------------------------------------------------------------------------
# idea-seams-and-program-design, slice S8: the writers build from the seam map and the interface
# sheet. The seam is the text of the briefs `## Test writer` and `## Code writer` of
# skills/slice-build/BRIEFS.md, read whole (inputs and steps).
# ---------------------------------------------------------------------------

SEAM_MAP = r"\bseam map\b"
INTERFACE_SHEET = r"\binterface sheet\b"
SEAM_LINE = r"`Seam:?`|\bSeam (line|field)\b"
WHERE_HOLDS = r"\b(where|when|if)\b|\bonly\b"
NO_SEAM_MAP = (r"\bno seam map\b|\bwithout (a )?seam map\b|\bholds? no\b.*\bseam map\b"
               r"|\bseam map\b.*\b(absent|missing)\b")


class BriefTextCase(unittest.TestCase):
    BRIEF = None

    def brief(self):
        text = section(read(BRIEFS), r"^%s$" % self.BRIEF)
        self.assertTrue(text, "skills/slice-build/BRIEFS.md has no brief %s" % self.BRIEF)
        return text

    def assertBriefRule(self, *patterns):
        self.assertTrue(has_sentence(self.brief(), *patterns),
                        "no sentence of the brief %s holds all of %s" % (self.BRIEF, patterns))


class AChangeWithASeamMap(BriefTextCase):
    """Scenario: A change with a seam map (slice-build, requirement The writers build from the seam
    map and the interface sheet)."""

    BRIEF = "Test writer"

    def test_the_seam_line_names_one_or_more_rows_of_the_seam_map(self):
        self.assertBriefRule(SEAM_LINE, r"\brows?\b", SEAM_MAP)

    def test_the_tests_are_built_from_the_block_of_each_row_in_the_interface_sheet(self):
        self.assertBriefRule(r"\btests?\b", r"\bblock\b", r"\brows?\b", INTERFACE_SHEET)

    def test_the_sentence_holds_only_where_the_design_holds_a_seam_map(self):
        self.assertBriefRule(SEAM_MAP, r"\bdesign\b", WHERE_HOLDS)


class TheCodeWriterKeepsTheNamesOfTheSheet(BriefTextCase):
    """Scenario: The code writer keeps the names of the sheet (slice-build, requirement The writers
    build from the seam map and the interface sheet)."""

    BRIEF = "Code writer"

    def test_the_names_on_the_sheet_are_the_names_of_the_code(self):
        self.assertBriefRule(r"\bnames\b", INTERFACE_SHEET + r"|\bsheet\b", r"\bcode\b")

    def test_the_sentence_holds_only_where_the_design_holds_a_sheet_or_a_seam_map(self):
        self.assertBriefRule(INTERFACE_SHEET + "|" + SEAM_MAP, r"\bdesign\b", WHERE_HOLDS)


class ADesignWithNoSeamMap(unittest.TestCase):
    """Scenario: A design with no seam map (slice-build, requirement The writers build from the seam
    map and the interface sheet): the briefs say neither sentence, and the `Seam` line of the slice
    stays an interface in words."""

    def test_the_briefs_leave_out_the_sentences_for_a_design_with_no_seam_map(self):
        text = read(BRIEFS)
        self.assertTrue(has_sentence(text, NO_SEAM_MAP), "no sentence of skills/slice-build/BRIEFS.md "
                        "says what a brief holds for a design with no seam map")

    def test_the_sentences_of_the_seam_map_stand_in_the_two_briefs(self):
        for brief in ("Test writer", "Code writer"):
            with self.subTest(brief=brief):
                self.assertTrue(re.search(SEAM_MAP + "|" + INTERFACE_SHEET,
                                          section(read(BRIEFS), r"^%s$" % brief), re.I),
                                "the brief %s names neither the seam map nor the interface sheet"
                                % brief)

    def test_guard_the_slice_block_input_keeps_the_seam_line(self):
        # Guard (scenario A design with no seam map): the brief of the test writer still holds the
        # Seam of the slice block, the interface in words of a design with no seam map.
        brief_inputs = inputs(section(read(BRIEFS), r"^Test writer$"))
        hits = [b for b in brief_inputs if re.match(r"- The slice block\b", b, re.I)
                and re.search(r"\bSeam\b", b)]
        self.assertTrue(hits, "no input of the test-writer brief holds the Seam of the slice block")


if __name__ == "__main__":
    unittest.main()
