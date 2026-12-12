"""Tests for the stage maps: one diagrams/<phase>-stages.svg under the stage list of each phase
document under docs/reference/. The stage names and the Runs rows come from the documents."""

import re
import shutil
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from maintainer.test_diagrams import (
    DARK_BLOCK_RE,
    LIGHT_ROOT_RE,
    STYLE_TAG,
    parse_svg,
    parse_tokens,
)
from maintainer.test_reference_docs import PHASES, TreeCopy, fail_lines, run_check_tree

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_ROOT / "docs" / "reference"
DIAGRAMS_DIR = REPO_ROOT / "diagrams"

# Spec (workflow-docs, "Each phase document shows its stage map"): the four phase documents
# under docs/reference/, each showing diagrams/<phase>-stages.svg.
PHASE_DOCUMENTS = ("idea", "build", "verify", "ship")

# Spec (build-stages-and-tests, "Only the conditional stages are dashed"): only these stages
# are dashed, as (phase, stage name): Fix round of Verify. No stage of Idea or of Build is
# dashed; Trouble is a branch of Build and no stage, so its map draws no box for it.
CONDITIONAL_STAGES = {
    ("verify", "Fix round"),
}

# The stage maps of the retired phases (design.md, The reference in four phases: the stage
# maps become idea-stages.svg and ship-stages.svg). None of them may stand in diagrams/.
RETIRED_STAGE_MAPS = (
    "explore-stages.svg",
    "propose-stages.svg",
    "pull-request-and-archive-stages.svg",
)

SVG_G = "{http://www.w3.org/2000/svg}g"
SVG_RECT = "{http://www.w3.org/2000/svg}rect"
SVG_TEXT = "{http://www.w3.org/2000/svg}text"
SVG_PATH = "{http://www.w3.org/2000/svg}path"

STAGE_HEADING_RE = re.compile(r"^## Stage (\d+): (.+?)\s*$")
RUNS_ROW_RE = re.compile(r"^\|\s*Runs\s*\|\s*(.*?)\s*\|\s*$")
IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
STAGE_LIST_ITEM_RE = re.compile(r"^\d+\.\s+\[Stage \d+:")


def doc_path(phase: str) -> Path:
    return DOCS_DIR / f"{phase}.md"


def map_path(phase: str) -> Path:
    return DIAGRAMS_DIR / f"{phase}-stages.svg"


def read_stage_sections(phase: str) -> list[tuple[str, str]]:
    """Return (name, runs row text) for each `## Stage <n>: <name>` section, in document order."""
    lines = doc_path(phase).read_text(encoding="utf-8").splitlines()
    sections: list[tuple[str, str]] = []
    for line in lines:
        heading = STAGE_HEADING_RE.match(line)
        if heading:
            sections.append((heading.group(2), ""))
            continue
        runs = RUNS_ROW_RE.match(line)
        if runs and sections and not sections[-1][1]:
            sections[-1] = (sections[-1][0], runs.group(1))
    return sections


def class_list(el: ET.Element) -> list[str]:
    return el.attrib.get("class", "").split()


def read_stage_boxes(root: ET.Element) -> list[dict]:
    """Return the stage boxes of a map, ordered top to bottom by the y of the box rect."""
    boxes = []
    for g in root.iter(SVG_G):
        if "d-stage" not in class_list(g):
            continue
        rects = list(g.iter(SVG_RECT))
        texts = list(g.iter(SVG_TEXT))
        boxes.append(
            {
                "y": float(rects[0].attrib.get("y", "0")) if rects else None,
                "rects": len(rects),
                "texts": len(texts),
                "label": " ".join("".join(texts[0].itertext()).split()) if texts else None,
                "dashed": "d-may" in class_list(g),
            }
        )
    return sorted(boxes, key=lambda b: (b["y"] is None, b["y"] or 0.0))


def load_map(test: unittest.TestCase, phase: str) -> ET.Element:
    path = map_path(phase)
    test.assertTrue(path.is_file(), f"stage map {path.relative_to(REPO_ROOT)} does not exist")
    return parse_svg(path)


def style_tokens(root: ET.Element) -> tuple[dict[str, str], dict[str, str]]:
    styles = list(root.findall(STYLE_TAG))
    if len(styles) != 1:
        return {}, {}
    css = re.sub(r"/\*.*?\*/", "", styles[0].text or "", flags=re.S)
    dark = DARK_BLOCK_RE.findall(css)
    light = LIGHT_ROOT_RE.findall(DARK_BLOCK_RE.sub("", css))
    return (
        parse_tokens(light[0]) if len(light) == 1 else {},
        parse_tokens(dark[0]) if len(dark) == 1 else {},
    )


class TestStageMaps(unittest.TestCase):
    def test_each_phase_document_shows_its_stage_map(self):
        for phase in PHASE_DOCUMENTS:
            with self.subTest(phase=phase):
                self.assertTrue(
                    doc_path(phase).is_file(),
                    f"phase document {doc_path(phase).relative_to(REPO_ROOT)} does not exist",
                )
                lines = doc_path(phase).read_text(encoding="utf-8").splitlines()
                first_stage = next(
                    (i for i, l in enumerate(lines) if STAGE_HEADING_RE.match(l)), None
                )
                self.assertIsNotNone(first_stage, "no '## Stage' heading found")
                items = [i for i, l in enumerate(lines[:first_stage]) if STAGE_LIST_ITEM_RE.match(l)]
                self.assertTrue(items, "no stage list found before '## Stage 1'")
                after_list = range(items[-1] + 1, first_stage)
                images = [
                    m for i in after_list for m in IMAGE_RE.finditer(lines[i])
                ]
                self.assertEqual(
                    len(images),
                    1,
                    f"expected one image after the stage list and before '## Stage 1', "
                    f"found {len(images)}",
                )
                alt, target = images[0].group(1), images[0].group(2)
                self.assertEqual(target, f"../../diagrams/{phase}-stages.svg")
                self.assertTrue(alt.strip(), "image alt text is empty")
                self.assertTrue(
                    map_path(phase).is_file(),
                    f"stage map {map_path(phase).relative_to(REPO_ROOT)} does not exist",
                )

    def test_a_stage_map_names_every_stage_in_order(self):
        """Scenario: A stage map names every stage in order. The stage sections of each
        document are the stages of its phase in the spec (idea.md: the eight stages; build.md:
        the six stages, with Whole suite and docs as stage 5)."""
        # Scenario: A stage map names every stage in order
        # Fails when: the box labels of a stage map differ from the stage sections of its document, such as a box Trouble in build-stages.svg
        spec_stages = {phase.lower(): list(stages) for phase, stages in PHASES}
        for phase in PHASE_DOCUMENTS:
            with self.subTest(phase=phase):
                root = load_map(self, phase)
                expected = [name for name, _ in read_stage_sections(phase)]
                self.assertTrue(expected, "no stage sections found in the document")
                self.assertEqual(expected, spec_stages[phase],
                                 "the stage sections of %s.md" % phase)
                boxes = read_stage_boxes(root)
                for box in boxes:
                    self.assertEqual(box["rects"], 1, "a stage box holds one rect")
                    self.assertEqual(box["texts"], 1, "a stage box holds one text")
                self.assertEqual([b["label"] for b in boxes], expected)
                ys = [b["y"] for b in boxes]
                self.assertEqual(len(set(ys)), len(ys), "two stage boxes share a y")

    def test_only_the_conditional_stages_are_dashed(self):
        """Scenario: Only the conditional stages are dashed (Fix round of Verify only)."""
        # Scenario: Only the conditional stages are dashed
        # Fails when: a box other than Fix round of Verify is dashed, or a Runs row of build.md still starts with `Only when`
        for phase in PHASE_DOCUMENTS:
            with self.subTest(phase=phase):
                root = load_map(self, phase)
                sections = read_stage_sections(phase)
                # The Runs rows of the document must agree with the spec's list.
                from_docs = {
                    (phase, name) for name, runs in sections if runs.startswith("Only when")
                }
                self.assertEqual(
                    from_docs, {c for c in CONDITIONAL_STAGES if c[0] == phase}
                )
                dashed = {(phase, b["label"]) for b in read_stage_boxes(root) if b["dashed"]}
                self.assertEqual(dashed, from_docs)

    def test_a_stage_map_draws_a_loop(self):
        for phase in PHASE_DOCUMENTS:
            with self.subTest(phase=phase):
                root = load_map(self, phase)
                loops = [p for p in root.iter(SVG_PATH) if "d-loop" in class_list(p)]
                self.assertGreaterEqual(len(loops), 1, "no <path> with class d-loop")

    def test_a_stage_map_uses_the_colour_tokens_of_the_diagrams(self):
        ref_light, ref_dark = style_tokens(parse_svg(DIAGRAMS_DIR / "per-slice.svg"))
        self.assertTrue(ref_light and ref_dark, "reference diagram has no token blocks")
        for phase in PHASE_DOCUMENTS:
            with self.subTest(phase=phase):
                root = load_map(self, phase)
                light, dark = style_tokens(root)
                self.assertEqual(light, ref_light)
                self.assertEqual(dark, ref_dark)



class TestFourStageMaps(unittest.TestCase):
    """S6 Done when: the checks pass on the repo with four stage maps, and fail on a copy that
    holds `propose-stages.svg`."""

    def test_the_diagrams_hold_the_four_stage_maps_and_no_other(self):
        """Done when: the repo holds four stage maps, one per phase document."""
        found = sorted(p.name for p in DIAGRAMS_DIR.glob("*-stages.svg"))
        self.assertEqual(found, sorted(f"{phase}-stages.svg" for phase in PHASE_DOCUMENTS))

    def test_a_stage_map_of_a_retired_phase_fails_check_tree(self):
        """Done when: check_tree.py fails on a copy of the tree that holds `propose-stages.svg`
        (and the other two retired stage maps), and names the file."""
        for name in RETIRED_STAGE_MAPS:
            with self.subTest(stage_map=name):
                copy = TreeCopy(self)
                shutil.copyfile(map_path("build"), copy.path(f"diagrams/{name}"))
                res = run_check_tree(copy.root)
                self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
                self.assertTrue(
                    any(f"diagrams/{name}" in line for line in fail_lines(res.stdout)),
                    "no FAIL line names diagrams/%s:\n%s" % (name, res.stdout),
                )


if __name__ == "__main__":
    unittest.main()
