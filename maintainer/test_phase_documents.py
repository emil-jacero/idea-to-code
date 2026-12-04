"""Tests for the form of a phase document under docs/reference/.

The tests run maintainer/check_tree.py on the real repo, and with `--tree` on copies of
the repo where one phase document is a minimal document in the form, with one planted
fault. The form (design.md, "The form of a phase document"): stage headings
`## Stage <n>: <name>` in the order of the stage table, a frame table with six rows in
order, a numbered list in each stage, a `Runs` row that starts with `Always` or
`Only when`, and an Open note on the test strategy in both `Test design` stages.
"""

import re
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

FRAME_ROWS = ("Runs", "Goes in", "Who acts", "Checks", "Comes out", "Stops for the owner")

# The stages that do not always run (spec, "A stage says when it runs").
CONDITIONAL = {("Explore", "Side work"), ("Build", "Trouble"), ("Verify", "Fix round")}

# The two stages that hold the Open note on the test strategy.
TEST_DESIGN = {("Explore", "Test design"), ("Propose", "Test design")}

DOCUMENTS = {
    "Explore": "explore.md",
    "Propose": "propose.md",
    "Build": "build.md",
    "Verify": "verify.md",
    "Pull request and archive": "pull-request-and-archive.md",
}

STAGE_HEADING = re.compile(r"^## Stage (\d+): (.+?)\s*$")


def stages_of(phase):
    return dict(PHASES)[phase]


def phase_number(phase):
    return [name for name, _ in PHASES].index(phase) + 1


def stage_section(phase, number, stage, *, runs=None, rows=FRAME_ROWS, steps=True,
                  open_note=None):
    """The lines of one stage section in the form of a phase document."""
    if runs is None:
        runs = ("Only when the stage is needed" if (phase, stage) in CONDITIONAL
                else "Always")
    if open_note is None:
        open_note = (phase, stage) in TEST_DESIGN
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
    if open_note:
        lines += ["> [!NOTE]", "> **Open:** The flow has no test strategy yet.", ""]
    return lines


def phase_document(phase, sections=None):
    """A minimal phase document in the form. `sections` maps a stage to its section lines."""
    sections = sections or {}
    stages = stages_of(phase)
    lines = ["# Phase %d: %s" % (phase_number(phase), phase), "",
             "What the phase is for.", ""]
    for number, stage in enumerate(stages, 1):
        lines += sections.get(stage) or stage_section(phase, number, stage)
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
        self.assertLess(text.index("Stage %d: Code" % code),
                        text.index("Stage %d: Tests first" % tests_first))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Build", ("Tests first",), ("Code",))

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
        self.assertCleanFixture(copy, "Explore")
        number = stages_of("Explore").index("Facts") + 1
        copy.write_phase("Explore", phase_document(
            "Explore", {"Facts": stage_section("Explore", number, "Facts", steps=False)}))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Explore", ("Facts",))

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

    def test_test_design_stage_without_the_open_note_fails(self):
        """Scenario: A Test design stage without the Open note fails check_tree.py."""
        copy = PhaseDocCopy(self)
        self.assertCleanFixture(copy, "Propose")
        number = stages_of("Propose").index("Test design") + 1
        copy.write_phase("Propose", phase_document(
            "Propose", {"Test design": stage_section("Propose", number, "Test design",
                                                     open_note=False)}))
        res = run_check_tree(copy.root)
        self.assertFailNames(res, "Propose", ("Test design",))


class TestExploreAndProposeOnRealRepo(unittest.TestCase):
    """The real explore.md and propose.md; check_tree.py passes on the real repo."""

    def read(self, phase):
        path = REPO_ROOT / REFERENCE / DOCUMENTS[phase]
        self.assertTrue(path.is_file(), "%s is absent" % path.relative_to(REPO_ROOT))
        return path.read_text(encoding="utf-8")

    def test_both_test_design_stages_hold_the_open_note(self):
        """Scenario: Both Test design stages hold the Open note."""
        for phase in ("Explore", "Propose"):
            with self.subTest(phase=phase):
                sections = {name: lines for _, name, lines in sections_of(self.read(phase))}
                self.assertIn("Test design", sections)
                notes = [line for line in sections["Test design"]
                         if re.match(r"^(?:>\s*)?\*\*Open:\*\*", line.strip())]
                self.assertEqual(len(notes), 1,
                                 "%s: the stage `Test design` holds %d Open notes, not one"
                                 % (DOCUMENTS[phase], len(notes)))
                self.assertIn("test strategy", notes[0])
        res = run_check_tree()
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_explore_and_propose_hold_their_stages_in_the_form(self):
        """Done when of S2: explore.md and propose.md hold their stages in the form."""
        for phase in ("Explore", "Propose"):
            with self.subTest(phase=phase):
                text = self.read(phase)
                sections = sections_of(text)
                expected = [(number, stage)
                            for number, stage in enumerate(stages_of(phase), 1)]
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


if __name__ == "__main__":
    unittest.main()
