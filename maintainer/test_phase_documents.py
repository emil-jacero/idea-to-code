"""Tests for the form of a phase document under docs/reference/.

The tests run maintainer/check_tree.py on the real repo, and with `--tree` on copies of
the repo where one phase document is a minimal document in the form, with one planted
fault. The form (design.md, "The form of a phase document"): stage headings
`## Stage <n>: <name>` in the order of the stage table, a frame table with six rows in
order, a numbered list in each stage, and a `Runs` row that starts with `Always` or
`Only when`. The stages Product design, Architecture design,
Program design and Slices and tests of idea.md hold their words, whatever their case
(spec of idea-seams-and-program-design, "The reference of the Idea phase tells the test
work of each level").
Before its first stage section a phase document holds a stage list (spec, "Phase
documents list their stages"): a numbered list with one link per stage section, in
order, each with the text `Stage <n>: <name>` and the heading of that section as its
target, and a link to the list of the overview.

Slice S4 of build-stages-and-tests: build.md holds the six stages Intake, Set-up, Tests first,
Code, Whole suite and docs, Report and hand-off, each `Runs` row starts with `Always`, and
Trouble is a section `## Trouble` after the section of Report and hand-off, with no stage frame
and no item in the stage list. A copy whose build.md holds `## Stage 5: Trouble` fails
check_tree.py. Fix round of Verify is the only stage that runs only when.

Slice S9 of build-stages-and-tests removes the requirement "The stage Slices and tests marks the
missing test strategy": no Open note of idea.md holds the words `test strategy`, check_tree.py
asks for none, and the minimal idea.md of a copy holds none. The stage Architecture design of
idea.md names the test strategy document, what the seam map takes from it (its kinds of test and
its stand-ins) and the edit of it that the Idea phase proposes (spec, "The reference of the Idea
phase names the test strategy document"). The words are read in the text of the stage with each
run of white space one space, so a line may break inside a sentence; a sentence ends at a full
stop, a question or an exclamation mark before white space.
"""

import re
import subprocess
import sys
import unittest
from pathlib import Path

from maintainer.test_reference_docs import (
    PHASES,
    REFERENCE,
    REPO_ROOT,
    TreeCopy,
    fail_lines,
    run_check_tree,
)
from maintainer.test_reference_tree import github_slug

CHECK_PAGE = REPO_ROOT / "maintainer" / "check_page.py"

FRAME_ROWS = ("Runs", "Goes in", "Who acts", "Checks", "Comes out", "Stops for the owner")

# The stages that do not always run (spec, "A stage says when it runs"): no stage of the
# Idea phase is one of them, and since the change build-stages-and-tests no stage of Build:
# Fix round of Verify is the only one.
CONDITIONAL = {("Verify", "Fix round")}

# The stages of Build, in order (spec of build-stages-and-tests, "Each phase document holds its
# stages in order"), and the stages that it had before: Trouble was stage 5 and ran only when a
# part failed. Trouble is now a section `## Trouble` after the last stage section (spec, "Trouble
# is a section of the reference of the build and no stage").
BUILD_STAGES = ["Intake", "Set-up", "Tests first", "Code", "Whole suite and docs",
                "Report and hand-off"]
OLD_BUILD_STAGES = ["Intake", "Set-up", "Tests first", "Code", "Trouble", "Report and hand-off"]
TROUBLE_HEADING = re.compile(r"^## Trouble\s*$")

# The words of the Open note on the missing test strategy, which the change build-stages-and-tests
# removes from idea.md (spec, the removed requirement "The stage Slices and tests marks the missing
# test strategy").
OPEN_NOTE_WORDS = "test strategy"

# The words that a stage of idea.md holds (spec of idea-seams-and-program-design, "The
# reference of the Idea phase tells the test work of each level"; design.md, interface
# sheet "The tree check on a copy of the repo").
STAGE_WORDS = {
    ("Idea", "Product design"): "critical behaviour",
    ("Idea", "Architecture design"): "seam map",
    ("Idea", "Program design"): "interface sheet",
    ("Idea", "Slices and tests"): "seam map",
}

# The stages of the Idea phase, in order (spec, "Each phase document holds its stages in
# order"), and the old stages that idea.md no longer holds.
IDEA_STAGES = ["Intake", "Facts", "Product design", "Architecture design", "Program design",
               "Slices and tests", "Write", "Checks and gate"]
RETIRED_IDEA_STAGES = ("Test design", "Side work")

# The four phase documents (spec, "Eight reference documents under docs/reference").
DOCUMENTS = {
    "Idea": "idea.md",
    "Build": "build.md",
    "Verify": "verify.md",
    "Ship": "ship.md",
}

# What the Ship document says (spec, "The Ship phase document says what Ship does"): the
# opening text of a minimal ship.md, so that a fixture in the form breaks no rule of it.
SHIP_TEXT = ("Ship archives the change first, then pushes the branch, then marks the draft "
             "pull request ready for review. Ship opens no pull request: the draft was "
             "opened after the plan gate. No step command starts Ship.")

STAGE_HEADING = re.compile(r"^## Stage (\d+): (.+?)\s*$")

# The link that each phase document holds before its first stage section (spec, "Phase
# documents list their stages").
OVERVIEW_LIST = "README.md#the-phases-and-their-stages"

LIST_ITEM = re.compile(r"^ {0,3}\d+[.)]\s+(.*)$")
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
STAGE_TEXT = re.compile(r"^Stage \d+: \S")


def stages_of(phase):
    return dict(PHASES)[phase]


def phase_number(phase):
    return [name for name, _ in PHASES].index(phase) + 1


def stage_section(phase, number, stage, *, runs=None, rows=FRAME_ROWS, steps=True,
                  open_note=None, words=None):
    """The lines of one stage section in the form of a phase document.

    `open_note`: None for no note (the form holds none since the change build-stages-and-tests),
    or the text of a note after `**Open:** `. `words`: None for a line that holds the words of
    the stage in STAGE_WORDS (none for a stage with no words), False for no such line, or the
    lines that stand in its place.
    """
    if runs is None:
        runs = ("Only when the stage is needed" if (phase, stage) in CONDITIONAL
                else "Always")
    if words is None:
        word = STAGE_WORDS.get((phase, stage))
        words = ["The stage works with the %s of the change." % word] if word else False
    values = {"Runs": runs, "Goes in": "The input.", "Who acts": "The agent.",
              "Checks": "None.", "Comes out": "The output.", "Stops for the owner": "None"}
    lines = ["## Stage %d: %s" % (number, stage), "", "| | |", "| --- | --- |"]
    lines += ["| %s | %s |" % (row, values[row]) for row in rows]
    lines.append("")
    if steps:
        lines += ["1. The agent does the first thing.", "2. The agent does the next thing."]
    else:
        lines += ["The agent does the work of the stage."]
    lines.append("")
    if words:
        lines += list(words) + [""]
    if open_note:
        lines += ["> [!NOTE]", "> **Open:** %s" % open_note, ""]
    return lines


def flat(text):
    """The text in lower case, each run of white space one space: words found whatever
    their case, also where a line breaks between them."""
    return " ".join(text.split()).lower()


def idea_stage_text(text, stage):
    """The text of the one stage section `stage` of an idea.md, from its heading to the
    next `## ` heading."""
    found = [lines for _, name, lines in sections_of(text) if name == stage]
    if len(found) != 1:
        raise AssertionError("idea.md holds %d stages `%s`, not one" % (len(found), stage))
    return "\n".join(found[0])


def stage_anchor(number, stage):
    """The target of a link to the heading `## Stage <n>: <name>` of the same document."""
    return "#" + github_slug("Stage %d: %s" % (number, stage))


def stage_link(number, stage):
    """The link of one item of the stage list."""
    return "[Stage %d: %s](%s)" % (number, stage, stage_anchor(number, stage))


def stage_links(phase):
    """The links of the stage list of a phase, one per stage, in order."""
    return [stage_link(number, stage) for number, stage in enumerate(stages_of(phase), 1)]


def stage_list(links):
    """The lines of a stage list: a numbered list with one link per item."""
    return ["%d. %s" % (place, link) for place, link in enumerate(links, 1)] + [""]


def overview_link():
    """The lines of a paragraph that links to the list of the overview."""
    return ["The stages are in [the list of the overview](%s)." % OVERVIEW_LIST, ""]


def phase_head(phase, *, links=None, overview=True):
    """The lines between the opening text and the first stage section: the link to the
    list of the overview, and the stage list (`links`: its links, in order)."""
    lines = overview_link() if overview else []
    return lines + stage_list(stage_links(phase) if links is None else links)


def phase_document(phase, sections=None, *, head=None, stages=None):
    """A minimal phase document in the form. `sections` maps a stage to its section lines;
    `head` holds the lines before the first stage section, in place of `phase_head`;
    `stages` holds the stage sections in order, in place of the stages of the phase (its
    stage list then follows them)."""
    sections = sections or {}
    opening = SHIP_TEXT if phase == "Ship" else "What the phase is for."
    lines = ["# Phase %d: %s" % (phase_number(phase), phase), "", opening, ""]
    if stages is None:
        stages = stages_of(phase)
        lines += phase_head(phase) if head is None else head
        for number, stage in enumerate(stages, 1):
            lines += sections.get(stage) or stage_section(phase, number, stage)
    else:
        links = [stage_link(number, stage) for number, stage in enumerate(stages, 1)]
        lines += phase_head(phase, links=links) if head is None else head
        for number, stage in enumerate(stages, 1):
            lines += stage_section(phase, number, stage)
    return "\n".join(lines) + "\n"


def sections_of(text):
    """The stage sections of a phase document: a list of (number, name, lines)."""
    found = []
    for line in text.splitlines():
        match = STAGE_HEADING.match(line)
        if match:
            found.append((int(match.group(1)), match.group(2), []))
        elif line.startswith("## "):
            found.append((None, None, []))
        elif found:
            found[-1][2].append(line)
    return [section for section in found if section[0] is not None]


def head_of(text):
    """The lines of a phase document before its first stage section."""
    lines = text.splitlines()
    first = next((index for index, line in enumerate(lines) if STAGE_HEADING.match(line)),
                 len(lines))
    return lines[:first]


def numbered_lists(lines):
    """The numbered lists in the lines: each a list of the texts of its items.

    An item runs over its indented lines. A blank line does not end a list; a line that
    is not blank, not indented and no item does.
    """
    lists, current = [], None
    for line in lines:
        match = LIST_ITEM.match(line)
        if match:
            if current is None:
                current = []
                lists.append(current)
            current.append(match.group(1).strip())
        elif current is not None and line.strip() and line[0] in " \t":
            current[-1] += " " + line.strip()
        elif line.strip():
            current = None
    return lists


def stage_lists(text):
    """The stage lists before the first stage section of a phase document.

    A stage list is a numbered list with a link whose text has the form
    `Stage <n>: <name>`. Each is the list of the (text, target) of every link in it.
    """
    found = []
    for items in numbered_lists(head_of(text)):
        links = [link for item in items for link in LINK.findall(item)]
        if any(STAGE_TEXT.match(link_text) for link_text, _ in links):
            found.append(links)
    return found


def frame_rows(lines):
    """The first cells of the first table of a section, without the header and rule."""
    rows, started = [], False
    for line in lines:
        if line.startswith("|"):
            started = True
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if cells and cells[0] and not set(cells[0]) <= set("-: "):
                rows.append((cells[0], cells[1] if len(cells) > 1 else ""))
        elif started:
            break
    return rows


def open_note_blocks(lines):
    """The notes that start with `**Open:**` in the lines: each the list of its lines, a
    blockquote line without its `>`, up to the end of the blockquote or paragraph."""
    notes, note = [], None
    for line in lines:
        body = re.sub(r"^>\s?", "", line.strip()).strip()
        if body.startswith("**Open:**"):
            note = [body]
            notes.append(note)
        elif note is not None and body:
            note.append(body)
        else:
            note = None
    return notes


class PhaseDocCopy(TreeCopy):
    def write_phase(self, phase, text):
        path = self.path(REFERENCE / DOCUMENTS[phase])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


class TestPhaseDocumentFaultsFailCheckTree(unittest.TestCase):
    """Copies of the repo tree with one phase document that breaks the form."""

    def fails_in(self, res, phase):
        rel = (REFERENCE / DOCUMENTS[phase]).as_posix()
        place = re.compile(r"\] %s:\d+ " % re.escape(rel))
        return [line for line in fail_lines(res.stdout) if place.search(line)]

    def assertCleanFixture(self, copy, phase):
        """The fixture in the form, before the fault, gives no failure in its file."""
        copy.ensure_overview()
        copy.write_phase(phase, phase_document(phase))
        res = run_check_tree(copy.root)
        self.assertEqual(self.fails_in(res, phase), [],
                         "the clean fixture of `%s` fails:\n%s" % (phase, res.stdout))

    def assertFailNames(self, res, phase, *alternatives):
        """A FAIL line in the phase document names every part of one alternative."""
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        fails = self.fails_in(res, phase)
        self.assertTrue(
            any(all(part in line for part in parts) for line in fails
                for parts in alternatives),
            "no FAIL line in `%s` names all of one of %r; FAIL lines:\n%s"
            % (DOCUMENTS[phase], alternatives, "\n".join(fail_lines(res.stdout))),
        )

    def test_stage_out_of_order_fails(self):
        """Scenario: A stage out of order fails check_tree.py."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Build")
        stages = stages_of("Build")
        tests_first = stages.index("Tests first") + 1
        code = stages.index("Code") + 1
        swapped = {
            "Tests first": stage_section("Build", code, "Code"),
            "Code": stage_section("Build", tests_first, "Tests first"),
        }
        copy.write_phase("Build", phase_document("Build", swapped))
        text = copy.path(REFERENCE / "build.md").read_text(encoding="utf-8")
        self.assertLess(text.index("## Stage %d: Code" % code),
                        text.index("## Stage %d: Tests first" % tests_first))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Build", ("Tests first",), ("Code",))

    def test_trouble_written_as_a_stage_fails(self):
        """Scenario: Trouble written as a stage fails check_tree.py (and the Done when line of
        S4 of build-stages-and-tests).

        The copy's build.md is a minimal document in the old form: Trouble is stage 5, with a
        `Runs` row that starts with `Only when`, as the stage was written before the change.
        """
        # Scenario: Trouble written as a stage fails check_tree.py
        # Fails when: check_tree.py passes a build.md whose stage 5 is `## Stage 5: Trouble`, or fails it with no FAIL line in build.md that names Trouble
        copy = PhaseDocCopy(self)
        copy.ensure_overview()
        links = [stage_link(number, stage) for number, stage in enumerate(OLD_BUILD_STAGES, 1)]
        lines = ["# Phase 2: Build", "", "What the phase is for.", ""]
        lines += phase_head("Build", links=links)
        for number, stage in enumerate(OLD_BUILD_STAGES, 1):
            runs = "Only when a part fails" if stage == "Trouble" else "Always"
            lines += stage_section("Build", number, stage, runs=runs)
        copy.write_phase("Build", "\n".join(lines) + "\n")
        text = copy.path(REFERENCE / "build.md").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"^## Stage 5: Trouble$", text, re.M)), 1)
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Build", ("Trouble",))
        # The same copy in the form of the six stages gives no failure in build.md, so the
        # failure comes from Trouble written as a stage.
        self.assertCleanFixture(copy, "Build")

    def test_stage_without_a_frame_row_fails(self):
        """Scenario: A stage without a frame row fails check_tree.py."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Verify")
        number = stages_of("Verify").index("Review") + 1
        rows = tuple(row for row in FRAME_ROWS if row != "Stops for the owner")
        copy.write_phase("Verify", phase_document(
            "Verify", {"Review": stage_section("Verify", number, "Review", rows=rows)}))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Verify", ("Review", "Stops for the owner"))

    def test_stage_without_a_numbered_step_fails(self):
        """Scenario: A stage without a numbered step fails check_tree.py."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Idea")
        number = stages_of("Idea").index("Facts") + 1
        copy.write_phase("Idea", phase_document(
            "Idea", {"Facts": stage_section("Idea", number, "Facts", steps=False)}))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Idea", ("Facts",))

    def test_conditional_stage_marked_as_always_fails(self):
        """Scenario: A conditional stage marked as always fails check_tree.py."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Verify")
        number = stages_of("Verify").index("Fix round") + 1
        copy.write_phase("Verify", phase_document(
            "Verify", {"Fix round": stage_section("Verify", number, "Fix round",
                                                  runs="Always")}))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Verify", ("Fix round",))

    def test_a_slices_and_tests_stage_without_the_open_note_passes(self):
        """Done when of S9 of build-stages-and-tests: no Open note on the test strategy in
        idea.md, and its rule goes from check_tree.py (the removed requirement "The stage Slices
        and tests marks the missing test strategy")."""
        # Scenario: Done when of S9, no Open note in idea.md (the removed requirement The stage Slices and tests marks the missing test strategy)
        # Fails when: check_tree.py still fails an idea.md whose stage Slices and tests holds no `**Open:**` note on the test strategy document
        copy = PhaseDocCopy(self)
        copy.ensure_overview()
        copy.write_phase("Idea", phase_document("Idea"))
        text = copy.path(REFERENCE / "idea.md").read_text(encoding="utf-8")
        self.assertNotIn("**Open:**", text)
        res = run_check_tree(copy.root)
        self.assertNoFailIn(res, "Idea")

    # The words of the stages of idea.md (spec of idea-seams-and-program-design, "The
    # reference of the Idea phase tells the test work of each level").

    def write_idea_stage(self, copy, stage, **form):
        """Write a minimal idea.md to the copy whose stage `stage` takes the `form` of
        `stage_section`; return the text of that stage."""
        number = stages_of("Idea").index(stage) + 1
        copy.write_phase("Idea", phase_document(
            "Idea", {stage: stage_section("Idea", number, stage, **form)}))
        text = copy.path(REFERENCE / "idea.md").read_text(encoding="utf-8")
        return idea_stage_text(text, stage)

    def assertNoFailIn(self, res, phase):
        self.assertEqual(self.fails_in(res, phase), [],
                         "check_tree.py fails in `%s`:\n%s" % (DOCUMENTS[phase], res.stdout))

    def assertStageWithoutWordsFails(self, stage):
        """A copy whose stage `stage` of idea.md does not hold its words fails, and the
        FAIL line names idea.md and the stage."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Idea")
        text = self.write_idea_stage(copy, stage, words=False)
        self.assertNotIn(STAGE_WORDS[("Idea", stage)], flat(text))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Idea", (stage,))

    def test_architecture_design_stage_without_the_seam_map_fails(self):
        """Scenario: A stage Architecture design without the seam map fails check_tree.py."""
        self.assertStageWithoutWordsFails("Architecture design")

    def test_program_design_stage_without_the_interface_sheet_fails(self):
        """Scenario: A stage Program design without the interface sheet fails check_tree.py."""
        self.assertStageWithoutWordsFails("Program design")

    def test_product_design_and_slices_and_tests_without_their_words_fail(self):
        """Requirement: The reference of the Idea phase tells the test work of each level
        (`critical behaviour` in Product design, `seam map` in Slices and tests)."""
        for stage in ("Product design", "Slices and tests"):
            with self.subTest(stage=stage):
                self.assertStageWithoutWordsFails(stage)

    def test_words_with_a_capital_letter_count(self):
        """Scenario: Words with a capital letter count.

        The stage Architecture design holds `Seam map`, and `seam map` in no other form:
        no FAIL line in idea.md. The same copy with no words in that stage fails, so the
        pass comes from the words with a capital letter.
        """
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Idea")
        text = self.write_idea_stage(copy, "Architecture design",
                                     words=["Seam map: the stage writes it for the change."])
        self.assertIn("Seam map", text)
        self.assertNotIn("seam map", text)
        self.assertNotIn("SEAM MAP", text)
        res = run_check_tree(copy.root)
        self.assertNoFailIn(res, "Idea")
        self.assertStageWithoutWordsFails("Architecture design")

    def test_words_over_a_line_break_count(self):
        """Interface sheet, "The tree check on a copy of the repo": the words are found also
        where a line of the document breaks between them.

        The stage Program design holds `interface` at the end of one line and `sheet` at
        the start of the next: no FAIL line in idea.md. The same copy with no words in that
        stage fails.
        """
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Idea")
        text = self.write_idea_stage(copy, "Program design",
                                     words=["The stage writes the interface",
                                            "sheet of the change."])
        self.assertNotIn("interface sheet", text)
        self.assertIn("interface sheet", flat(text))
        res = run_check_tree(copy.root)
        self.assertNoFailIn(res, "Idea")
        self.assertStageWithoutWordsFails("Program design")

    def test_idea_with_a_retired_stage_fails(self):
        """Scenario: Each phase document holds its stages in order (idea.md holds no stage
        `Test design` and no stage `Side work`)."""
        for retired in RETIRED_IDEA_STAGES:
            with self.subTest(stage=retired):
                copy = PhaseDocCopy(self)
                self.assertCleanFixture(copy, "Idea")
                stages = list(stages_of("Idea"))
                stages.insert(stages.index("Slices and tests"), retired)
                copy.write_phase("Idea", phase_document("Idea", stages=stages))
                text = copy.path(REFERENCE / "idea.md").read_text(encoding="utf-8")
                self.assertEqual(
                    len(re.findall(r"^## Stage \d+: %s$" % retired, text, re.M)), 1)
                res = run_check_tree(copy.root)
                self.assertFailNames(res, "Idea", (retired,))

    def test_stage_of_idea_marked_only_when_fails(self):
        """Requirement: A stage says when it runs (every stage of idea.md starts with
        `Always`; the old stage Side work ran only when, and no stage of Idea does now)."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Idea")
        number = stages_of("Idea").index("Architecture design") + 1
        copy.write_phase("Idea", phase_document(
            "Idea", {"Architecture design": stage_section(
                "Idea", number, "Architecture design",
                runs="Only when an open assumption needs a side step")}))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Idea", ("Architecture design", "Always"))

    def test_idea_with_a_second_intake_fails(self):
        """Scenario: Each phase document holds its stages in order (idea.md holds no second
        `Intake`, as the old propose stages would bring)."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Idea")
        stages = list(stages_of("Idea"))
        stages.insert(stages.index("Write"), "Intake")
        copy.write_phase("Idea", phase_document("Idea", stages=stages))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Idea", ("Intake",))

    def test_phase_document_without_a_stage_list_fails(self):
        """Scenario: A phase document without a stage list fails check_tree.py."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Build")
        copy.write_phase("Build", phase_document("Build", head=overview_link()))
        text = copy.path(REFERENCE / "build.md").read_text(encoding="utf-8")
        self.assertEqual(stage_lists(text), [])
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Build", ("stage list",))

    def test_stage_list_after_the_first_stage_section_fails(self):
        """Scenario: A phase document without a stage list fails check_tree.py (the list
        stands in the first stage section, not before it)."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Build")
        intake = (stage_section("Build", 1, "Intake") + ["The stages of the phase:", ""]
                  + stage_list(stage_links("Build")))
        copy.write_phase("Build", phase_document("Build", {"Intake": intake},
                                                 head=overview_link()))
        text = copy.path(REFERENCE / "build.md").read_text(encoding="utf-8")
        self.assertLess(text.index("## Stage 1: Intake"), text.index("1. [Stage 1: Intake]"))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Build", ("stage list",))

    def test_stage_list_that_leaves_out_a_stage_fails(self):
        """Scenario: A stage list that leaves out a stage fails check_tree.py."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Verify")
        links = [link for link in stage_links("Verify") if "Fix round" not in link]
        self.assertEqual(len(links), 5)
        copy.write_phase("Verify", phase_document(
            "Verify", head=phase_head("Verify", links=links)))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Verify", ("Fix round",))

    def test_stage_list_out_of_order_fails(self):
        """Scenario: A stage list out of order fails check_tree.py."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Idea")
        links = stage_links("Idea")
        facts = stages_of("Idea").index("Facts")
        product = stages_of("Idea").index("Product design")
        links[facts], links[product] = links[product], links[facts]
        copy.write_phase("Idea", phase_document(
            "Idea", head=phase_head("Idea", links=links)))
        text = copy.path(REFERENCE / "idea.md").read_text(encoding="utf-8")
        self.assertLess(text.index("[Stage 3: Product design]"),
                        text.index("[Stage 2: Facts]"))
        self.assertLess(text.index("## Stage 2: Facts"),
                        text.index("## Stage 3: Product design"))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Idea", ("stage list",))

    def test_stage_list_link_with_another_text_fails(self):
        """Requirement: Phase documents list their stages (each link has the text
        `Stage <n>: <name>`)."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Idea")
        links = stage_links("Idea")
        number = stages_of("Idea").index("Facts") + 1
        links[number - 1] = "[Facts](%s)" % stage_anchor(number, "Facts")
        copy.write_phase("Idea", phase_document(
            "Idea", head=phase_head("Idea", links=links)))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Idea", ("stage list",), ("Facts",))

    def test_stage_list_link_to_another_heading_fails(self):
        """Requirement: Phase documents list their stages (each link has the heading of
        its stage section as its target)."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Verify")
        links = stage_links("Verify")
        review = stages_of("Verify").index("Review") + 1
        checks = stages_of("Verify").index("Repo checks") + 1
        links[review - 1] = "[Stage %d: Review](%s)" % (
            review, stage_anchor(checks, "Repo checks"))
        copy.write_phase("Verify", phase_document(
            "Verify", head=phase_head("Verify", links=links)))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Verify", ("stage list",), ("Review",))

    def test_phase_document_without_the_link_to_the_overview_list_fails(self):
        """Scenario: A phase document without the link to the overview list fails
        check_tree.py."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Ship")
        copy.write_phase("Ship", phase_document(
            "Ship", head=phase_head("Ship", overview=False)))
        text = copy.path(REFERENCE / "ship.md").read_text(encoding="utf-8")
        self.assertNotIn(OVERVIEW_LIST, text)
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Ship", (OVERVIEW_LIST,))

    def test_link_to_the_overview_list_after_the_first_stage_section_fails(self):
        """Scenario: A phase document without the link to the overview list fails
        check_tree.py (the link stands in the first stage section, not before it)."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Ship")
        archive = stage_section("Ship", 1, "Archive") + overview_link()
        copy.write_phase("Ship", phase_document(
            "Ship", {"Archive": archive}, head=phase_head("Ship", overview=False)))
        text = copy.path(REFERENCE / "ship.md").read_text(encoding="utf-8")
        self.assertLess(text.index("## Stage 1: Archive"), text.index(OVERVIEW_LIST))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Ship", (OVERVIEW_LIST,))


class PhaseDocumentOnRealRepo:
    """Reads a real phase document and checks its form (design.md, "The form of a phase
    document")."""

    def read(self, phase):
        path = REPO_ROOT / REFERENCE / DOCUMENTS[phase]
        self.assertTrue(path.is_file(), "%s is absent" % path.relative_to(REPO_ROOT))
        return path.read_text(encoding="utf-8")

    def assertPhaseInForm(self, phase):
        """The document holds the stages of the phase in order, each in the form."""
        sections = sections_of(self.read(phase))
        expected = [(number, stage) for number, stage in enumerate(stages_of(phase), 1)]
        self.assertEqual([(number, name) for number, name, _ in sections], expected)
        for _, stage, lines in sections:
            rows = frame_rows(lines)
            self.assertEqual(tuple(row for row, _ in rows), FRAME_ROWS,
                             "%s, stage `%s`: the frame rows" % (phase, stage))
            runs = rows[0][1]
            start = "Only when" if (phase, stage) in CONDITIONAL else "Always"
            self.assertTrue(runs.startswith(start),
                            "%s, stage `%s`: Runs is %r, not %s..."
                            % (phase, stage, runs, start))
            self.assertTrue(any(re.match(r"^\d+\.\s", line) for line in lines),
                            "%s, stage `%s`: no numbered list" % (phase, stage))

    def assertStageListInForm(self, phase):
        """Before its first stage section the document holds one stage list, with one
        link per stage section in order, and a link to the list of the overview."""
        text = self.read(phase)
        document = DOCUMENTS[phase]
        sections = sections_of(text)
        self.assertTrue(sections, "%s holds no stage section" % document)
        expected = [("Stage %d: %s" % (number, name), stage_anchor(number, name))
                    for number, name, _ in sections]
        found = stage_lists(text)
        self.assertEqual(len(found), 1,
                         "%s holds %d stage lists before `## Stage 1`, not one"
                         % (document, len(found)))
        # A link to a heading of the same document may name the document.
        links = [(link_text, target[len(document):] if target.startswith(document + "#")
                  else target) for link_text, target in found[0]]
        self.assertEqual(links, expected, "%s: the links of the stage list" % document)
        targets = [target for _, target in LINK.findall(" ".join(head_of(text)))]
        self.assertIn(OVERVIEW_LIST, targets,
                      "%s holds no link to `%s` before `## Stage 1`"
                      % (document, OVERVIEW_LIST))

    def assertNoFailIn(self, res, phase):
        rel = (REFERENCE / DOCUMENTS[phase]).as_posix()
        fails = [line for line in fail_lines(res.stdout) if rel in line]
        self.assertEqual(fails, [], "check_tree.py fails in `%s`" % rel)


class TestIdeaOnRealRepo(PhaseDocumentOnRealRepo, unittest.TestCase):
    """The real idea.md; check_tree.py passes on the real repo."""

    def test_idea_holds_no_open_note_on_the_test_strategy(self):
        """Done when of S9 of build-stages-and-tests: no Open note in idea.md on the test
        strategy, and the check passes (the removed requirement "The stage Slices and tests marks
        the missing test strategy")."""
        # Scenario: Done when of S9, no Open note in idea.md (the removed requirement The stage Slices and tests marks the missing test strategy)
        # Fails when: idea.md still holds an `**Open:**` note that says a repo has no test strategy document yet
        notes = [" ".join(note) for note in open_note_blocks(self.read("Idea").splitlines())]
        on_strategy = [note for note in notes if OPEN_NOTE_WORDS in flat(note)]
        self.assertEqual(on_strategy, [], "Open notes of idea.md on the test strategy")
        res = run_check_tree()
        self.assertNoFailIn(res, "Idea")
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def architecture_sentences(self):
        """The sentences of the stage Architecture design of idea.md, in lower case."""
        text = flat(idea_stage_text(self.read("Idea"), "Architecture design"))
        return re.split(r"(?<=[.!?])\s+", text)

    def assertArchitectureSentence(self, what, *patterns):
        found = [s for s in self.architecture_sentences()
                 if all(re.search(pattern, s) for pattern in patterns)]
        self.assertTrue(found, "no sentence of the stage Architecture design of idea.md %s; "
                               "patterns: %s" % (what, patterns))

    def test_the_architecture_design_stage_names_the_test_strategy_document(self):
        """Scenario: The stage names the document (workflow-docs, requirement The reference of
        the Idea phase names the test strategy document)."""
        # Scenario: The stage names the document
        # Fails when: the stage Architecture design of idea.md never names the test strategy document of a repo
        self.assertArchitectureSentence("names the test strategy document",
                                        r"\btest strategy document\b")

    def test_the_stage_says_what_the_seam_map_takes_from_the_document(self):
        """Scenario: The stage names the document: what the seam map takes from it."""
        # Scenario: The stage names the document
        # Fails when: the stage names the test strategy document, but not that the seam map takes the kinds of test and the stand-ins from it
        self.assertArchitectureSentence("says that the seam map takes the kinds of test and the "
                                        "stand-ins of the document",
                                        r"\bseam map\b|\brows?\b", r"\bkinds? of tests?\b",
                                        r"\bstand-ins?\b")

    def test_the_stage_names_the_edits_that_the_idea_phase_proposes(self):
        """Scenario: The stage names the document: the edits that the Idea phase proposes."""
        # Scenario: The stage names the document
        # Fails when: the stage names the test strategy document, but not the edit of it that the Idea phase proposes when a change brings something new
        self.assertArchitectureSentence("names the edit of the document that the Idea phase "
                                        "proposes", r"\bpropos", r"\bedits?\b",
                                        r"\bdocument\b")

    def test_each_stage_holds_its_words(self):
        """Scenario: Each stage holds its words (and the Done when line of S9: the tree
        check passes on the repo)."""
        text = self.read("Idea")
        for (_, stage), word in STAGE_WORDS.items():
            with self.subTest(stage=stage):
                self.assertIn(word, flat(idea_stage_text(text, stage)),
                              "idea.md: the stage `%s` does not hold `%s`" % (stage, word))
        res = run_check_tree()
        self.assertNoFailIn(res, "Idea")
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_idea_holds_the_eight_stages_in_the_form(self):
        """Scenario: Each phase document holds its stages in order (the idea.md line: the
        eight stages, no stage `Test design`, no stage `Side work` and no second `Intake`);
        the check passes."""
        names = [name for _, name, _ in sections_of(self.read("Idea"))]
        self.assertEqual(names, IDEA_STAGES)
        for retired in RETIRED_IDEA_STAGES:
            self.assertNotIn(retired, names)
        self.assertEqual(names.count("Intake"), 1)
        self.assertPhaseInForm("Idea")
        res = run_check_tree()
        self.assertNoFailIn(res, "Idea")
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_each_runs_row_of_idea_starts_with_always(self):
        """Scenario: The conditional stages name their condition (each `Runs` row of
        idea.md starts with `Always`); the check passes."""
        runs = {name: dict(frame_rows(lines)).get("Runs", "")
                for _, name, lines in sections_of(self.read("Idea"))}
        self.assertEqual(list(runs), IDEA_STAGES)
        not_always = {name: value for name, value in runs.items()
                      if not value.startswith("Always")}
        self.assertEqual(not_always, {}, "Runs rows of idea.md that do not start with `Always`")
        res = run_check_tree()
        self.assertNoFailIn(res, "Idea")
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)


class TestShipOnRealRepo(PhaseDocumentOnRealRepo, unittest.TestCase):
    """The real ship.md (spec, "The Ship phase document says what Ship does")."""

    def test_ship_holds_its_stages_in_order(self):
        """Scenario: Each phase document holds its stages in order (the ship.md line)."""
        names = [name for _, name, _ in sections_of(self.read("Ship"))]
        self.assertEqual(names, ["Archive", "Pull request", "Merge"])
        self.assertPhaseInForm("Ship")
        res = run_check_tree()
        self.assertNoFailIn(res, "Ship")
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_ship_names_the_draft_and_the_ready_mark(self):
        """Scenario: The Ship document names the draft and the ready mark."""
        text = " ".join(self.read("Ship").split())
        self.assertIn("ready for review", text)
        # One sentence names the order: archive, then push, then ready for review.
        sentences = re.split(r"(?<=[.!?])\s+", text)
        self.assertTrue(
            any(re.search(r"archiv.*\bpush.*\bready for review", sentence, re.I)
                for sentence in sentences),
            "no sentence of ship.md names archive, push and `ready for review` in that order")
        self.assertRegex(text, r"(?i)opens no pull request",
                         "ship.md does not say that Ship opens no pull request")
        self.assertRegex(text, r"(?i)\bno step command\b",
                         "ship.md does not say that no step command starts Ship")
        res = run_check_tree()
        self.assertNoFailIn(res, "Ship")
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)


# The figures of Step 3 and Step 4, linked from the reference documents (tasks 3.2, 3.3).
FIGURES = {"Build": ("per-slice", "disputed-test"), "Verify": ("fix-round",)}


class TestBuildAndVerifyOnRealRepo(PhaseDocumentOnRealRepo, unittest.TestCase):
    """The real build.md and verify.md; check_tree.py and check_page.py pass."""

    def test_build_holds_its_stages_in_order(self):
        """Scenario: Each phase document holds its stages in order (the build.md line: the six
        stages, and no stage `Trouble`)."""
        # Scenario: Each phase document holds its stages in order
        # Fails when: build.md holds Trouble as a stage section, or stage sections other than the six of Build in their order
        names = [name for _, name, _ in sections_of(self.read("Build"))]
        self.assertEqual(names, BUILD_STAGES)
        self.assertNotIn("Trouble", names)
        self.assertPhaseInForm("Build")
        res = run_check_tree()
        self.assertNoFailIn(res, "Build")
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_each_runs_row_of_build_starts_with_always(self):
        """Scenario: The conditional stages name their condition (each `Runs` row of build.md
        starts with `Always`); the check passes."""
        # Scenario: The conditional stages name their condition
        # Fails when: a `Runs` row of build.md starts with `Only when`, as the row of the old stage Trouble did
        runs = {name: dict(frame_rows(lines)).get("Runs", "")
                for _, name, lines in sections_of(self.read("Build"))}
        self.assertEqual(list(runs), BUILD_STAGES)
        not_always = {name: value for name, value in runs.items()
                      if not value.startswith("Always")}
        self.assertEqual(not_always, {}, "Runs rows of build.md that do not start with `Always`")
        res = run_check_tree()
        self.assertNoFailIn(res, "Build")
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def trouble_section(self):
        """The line of `## Trouble` in build.md and the lines of its section, up to the next
        `## ` heading; the test fails when build.md does not hold the heading once."""
        lines = self.read("Build").splitlines()
        found = [index for index, line in enumerate(lines) if TROUBLE_HEADING.match(line)]
        self.assertEqual(len(found), 1, "build.md holds %d headings `## Trouble`, not one"
                         % len(found))
        start = found[0]
        end = next((index for index in range(start + 1, len(lines))
                    if lines[index].startswith("## ")), len(lines))
        return start, lines[start + 1:end]

    def test_trouble_is_a_section_after_the_stages(self):
        """Scenario: Trouble after the stages: build.md holds `## Trouble` after the section of
        the stage Report and hand-off, its stage list holds no item for Trouble, and the check
        passes."""
        # Scenario: Trouble after the stages
        # Fails when: build.md holds no section `## Trouble`, holds it before the section of Report and hand-off, or its stage list links Trouble
        start, _ = self.trouble_section()
        lines = self.read("Build").splitlines()
        stages = [(index, STAGE_HEADING.match(line).group(2)) for index, line in enumerate(lines)
                  if STAGE_HEADING.match(line)]
        self.assertTrue(stages, "build.md holds no stage section")
        self.assertEqual(stages[-1][1], "Report and hand-off",
                         "the last stage section of build.md is not Report and hand-off")
        self.assertGreater(start, stages[-1][0],
                           "`## Trouble` stands before the section of Report and hand-off")
        found = stage_lists(self.read("Build"))
        self.assertEqual(len(found), 1, "build.md holds %d stage lists, not one" % len(found))
        trouble = [(text, target) for text, target in found[0]
                   if "trouble" in text.lower() or "trouble" in target.lower()]
        self.assertEqual(trouble, [], "the stage list of build.md links Trouble")
        res = run_check_tree()
        self.assertNoFailIn(res, "Build")
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_the_trouble_section_holds_no_stage_frame(self):
        """Requirement: Trouble is a section of the reference of the build and no stage (no
        stage frame is written for it)."""
        # Scenario: Trouble after the stages
        # Fails when: the section `## Trouble` of build.md holds a stage frame, a table with a row `Runs`
        _, body = self.trouble_section()
        rows = [line for line in body
                if re.match(r"^\|\s*Runs\s*\|", line)]
        self.assertEqual(rows, [], "the section `## Trouble` of build.md holds a frame row "
                                   "`Runs`")

    def test_verify_holds_its_stages_in_order(self):
        """Scenario: Each phase document holds its stages in order (the verify.md line)."""
        self.assertPhaseInForm("Verify")
        res = run_check_tree()
        self.assertNoFailIn(res, "Verify")
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_build_and_verify_hold_their_figures(self):
        """Done when of S3: the three figures of Step 3 and Step 4, as `../../diagrams/`."""
        for phase, names in FIGURES.items():
            text = self.read(phase)
            for name in names:
                with self.subTest(phase=phase, figure=name):
                    self.assertRegex(
                        text, r"!\[[^\]]+\]\(\.\./\.\./diagrams/%s\.svg\)" % re.escape(name),
                        "%s has no figure `../../diagrams/%s.svg` with a caption"
                        % (DOCUMENTS[phase], name))

    def test_verify_holds_the_open_note_on_the_code_review(self):
        """Done when of S3 (a rule of Step 4): the Open note on the code review."""
        notes, note = [], None
        for line in self.read("Verify").splitlines():
            body = re.sub(r"^>\s?", "", line.strip()) if line.startswith(">") else None
            if body is not None and body.startswith("**Open:**"):
                note = [body]
                notes.append(note)
            elif body is not None and note is not None and body:
                note.append(body)
            else:
                note = None
        self.assertTrue(any("code review" in " ".join(n) for n in notes),
                        "verify.md holds no note `**Open:**` on the code review; notes: %r"
                        % notes)

    def test_unittest_check_tree_and_check_page_pass(self):
        """Done when of S3: both documents exist, and check_tree.py and check_page.py pass."""
        for phase in ("Build", "Verify"):
            self.assertTrue((REPO_ROOT / REFERENCE / DOCUMENTS[phase]).is_file(),
                            "%s is absent" % DOCUMENTS[phase])
        res = run_check_tree()
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        page = subprocess.run([sys.executable, "-I", str(CHECK_PAGE)], cwd=REPO_ROOT,
                              capture_output=True, text=True, check=False)
        self.assertEqual(page.returncode, 0, msg=page.stdout + page.stderr)

if __name__ == "__main__":
    unittest.main()
