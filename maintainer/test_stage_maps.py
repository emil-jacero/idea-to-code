"""Tests for the stage maps: one diagrams/<phase>-stages.svg under the stage list of each phase
document under docs/reference/. The tests parse the SVG files: the loop, the colour tokens and
the set of the four maps."""

import re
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

REPO_ROOT = Path(__file__).resolve().parent.parent
DIAGRAMS_DIR = REPO_ROOT / "diagrams"

# Spec (workflow-docs, "Each phase document shows its stage map"): the four phase documents
# under docs/reference/, each showing diagrams/<phase>-stages.svg.
PHASE_DOCUMENTS = ("idea", "build", "verify", "ship")


SVG_PATH = "{http://www.w3.org/2000/svg}path"


def map_path(phase: str) -> Path:
    return DIAGRAMS_DIR / f"{phase}-stages.svg"


def class_list(el: ET.Element) -> list[str]:
    return el.attrib.get("class", "").split()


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


if __name__ == "__main__":
    unittest.main()
