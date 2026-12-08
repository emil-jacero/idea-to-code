"""Tests for the workflow SVG diagrams under diagrams/."""

import re
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DIAGRAMS_DIR = REPO_ROOT / "diagrams"
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"

SVG_NS = "http://www.w3.org/2000/svg"
SVG_TAG = f"{{{SVG_NS}}}svg"
STYLE_TAG = f"{{{SVG_NS}}}style"
TEXT_TAG = f"{{{SVG_NS}}}text"

# Spec (workflow-docs, "Horizontal overview diagram for README"): the four phases, in order.
FOUR_PHASES = (
    "Idea",
    "Build",
    "Verify",
    "Ship",
)

# The phases that the four replace (design.md, The reference in four phases: the path
# diagrams show four phases). No path diagram labels them.
RETIRED_PHASES = (
    "Explore",
    "Propose",
    "Pull request and archive",
)

REPO_LIGHT_TOKENS = {
    "--bg": "#f3f5f7",
    "--surface": "#ffffff",
    "--ink": "#15202b",
    "--ink-soft": "#364250",
    "--muted": "#5a6673",
    "--owner": "#a23468",
    "--owner-tint": "#f8e4ed",
}

REPO_DARK_TOKENS = {
    "--bg": "#0f151b",
    "--surface": "#17202a",
    "--ink": "#e4eaf0",
    "--ink-soft": "#c3cdd7",
    "--muted": "#97a4b1",
    "--owner": "#e687b5",
    "--owner-tint": "#3b1c2c",
}

CORE_COLOUR_TOKENS = ("--bg", "--surface", "--ink", "--ink-soft", "--muted")

DARK_BLOCK_RE = re.compile(
    r"@media\s*\(\s*prefers-color-scheme\s*:\s*dark\s*\)\s*\{\s*:root\s*\{([^}]*)\}\s*\}",
    re.S,
)
LIGHT_ROOT_RE = re.compile(r":root\s*\{([^}]*)\}", re.S)
TOKEN_DECL_RE = re.compile(r"(--[a-z0-9-]+)\s*:\s*([^;]+);", re.I)
VAR_REF_RE = re.compile(r"var\(\s*(--[a-z0-9-]+)\s*\)", re.I)
HARDCODED_COLOUR_RE = re.compile(
    r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\(",
    re.I,
)
COLOUR_ATTRS = ("fill", "stroke", "color", "stop-color")


def parse_svg(path: Path) -> ET.Element:
    """Parse an SVG file as XML and verify its root element."""
    if not path.is_file():
        raise AssertionError(f"Expected SVG file does not exist: {path.relative_to(REPO_ROOT)}")
    try:
        tree = ET.parse(path)
    except ET.ParseError as exc:
        raise AssertionError(f"{path.relative_to(REPO_ROOT)} is not valid XML: {exc}") from exc
    root = tree.getroot()
    if root.tag != SVG_TAG:
        raise AssertionError(
            f"{path.relative_to(REPO_ROOT)} root tag is {root.tag!r}, expected {SVG_TAG!r}"
        )
    return root


def parse_viewbox(root: ET.Element, path: Path) -> tuple[float, float, float, float]:
    """Parse the four numeric components of an SVG viewBox."""
    raw = root.attrib.get("viewBox")
    if not raw:
        raise AssertionError(f"{path.relative_to(REPO_ROOT)} is missing a viewBox attribute")
    parts = re.split(r"[\s,]+", raw.strip())
    if len(parts) != 4:
        raise AssertionError(
            f"{path.relative_to(REPO_ROOT)} viewBox {raw!r} must have 4 numeric values"
        )
    try:
        x, y, w, h = (float(p) for p in parts)
    except ValueError as exc:
        raise AssertionError(
            f"{path.relative_to(REPO_ROOT)} viewBox {raw!r} has non-numeric values"
        ) from exc
    return x, y, w, h


def parse_px_attr(root: ET.Element, attr: str, path: Path) -> float:
    """Parse a numeric pixel dimension attribute (optional 'px' suffix)."""
    raw = root.attrib.get(attr)
    if not raw:
        raise AssertionError(f"{path.relative_to(REPO_ROOT)} is missing a {attr!r} attribute")
    cleaned = raw.strip()
    if cleaned.endswith("px"):
        cleaned = cleaned[:-2].strip()
    try:
        return float(cleaned)
    except ValueError as exc:
        raise AssertionError(
            f"{path.relative_to(REPO_ROOT)} attribute {attr}={raw!r} is not a pixel number"
        ) from exc


def extract_text_labels(root: ET.Element) -> str:
    """Return all <text> content joined and whitespace-normalized."""
    chunks = ["".join(el.itertext()) for el in root.iter(TEXT_TAG)]
    return " ".join(" ".join(chunks).split())


def parse_tokens(block_body: str) -> dict[str, str]:
    """Extract CSS custom property declarations from a :root block body."""
    return {
        name.lower(): " ".join(val.strip().lower().split())
        for name, val in TOKEN_DECL_RE.findall(block_body)
    }


def check_svg_colour_tokens(root: ET.Element, path: Path) -> list[str]:
    """Validate light/dark CSS colour tokens and absence of hardcoded colours."""
    rel = path.relative_to(REPO_ROOT)
    problems: list[str] = []

    styles = list(root.findall(STYLE_TAG))
    if len(styles) != 1:
        return [f"{rel}: expected 1 <style> element, found {len(styles)}"]

    css = re.sub(r"/\*.*?\*/", "", styles[0].text or "", flags=re.S)

    dark_matches = DARK_BLOCK_RE.findall(css)
    if len(dark_matches) != 1:
        problems.append(
            f"{rel}: expected 1 @media (prefers-color-scheme: dark) :root block, found {len(dark_matches)}"
        )
        dark_tokens: dict[str, str] = {}
    else:
        dark_tokens = parse_tokens(dark_matches[0])
    css_without_dark = DARK_BLOCK_RE.sub("", css)

    light_matches = LIGHT_ROOT_RE.findall(css_without_dark)
    if len(light_matches) != 1:
        problems.append(f"{rel}: expected 1 light :root block, found {len(light_matches)}")
        light_tokens: dict[str, str] = {}
    else:
        light_tokens = parse_tokens(light_matches[0])
    rest_css = LIGHT_ROOT_RE.sub("", css_without_dark)

    for token in CORE_COLOUR_TOKENS:
        if token not in light_tokens:
            problems.append(f"{rel}: missing light token {token}")
        if token not in dark_tokens:
            problems.append(f"{rel}: missing dark token {token}")

    for token, expected in REPO_LIGHT_TOKENS.items():
        if token in light_tokens and light_tokens[token] != expected:
            problems.append(
                f"{rel}: light token {token} is {light_tokens[token]!r}, expected {expected!r}"
            )
    for token, expected in REPO_DARK_TOKENS.items():
        if token in dark_tokens and dark_tokens[token] != expected:
            problems.append(
                f"{rel}: dark token {token} is {dark_tokens[token]!r}, expected {expected!r}"
            )

    for ref in sorted(set(VAR_REF_RE.findall(rest_css))):
        ref_lower = ref.lower()
        if ref_lower not in light_tokens:
            problems.append(f"{rel}: CSS references undefined token {ref}")
        if ref_lower in REPO_DARK_TOKENS and ref_lower not in dark_tokens:
            problems.append(f"{rel}: CSS references colour token {ref} missing from dark mode")

    for match in HARDCODED_COLOUR_RE.finditer(rest_css):
        problems.append(f"{rel}: hardcoded colour {match.group(0)!r} outside token blocks")

    for el in root.iter():
        for attr in COLOUR_ATTRS:
            if attr in el.attrib and el.attrib[attr] not in ("none", "currentColor"):
                problems.append(f"{rel}: hardcoded {attr}={el.attrib[attr]!r} on <{el.tag}>")
        if "style" in el.attrib:
            problems.append(f"{rel}: inline style attribute on <{el.tag}>")

    return problems


class TestOverviewSvg(unittest.TestCase):
    """Requirement: Horizontal overview diagram for README (it shows the four phases)."""

    OVERVIEW_PATH = DIAGRAMS_DIR / "the-path-overview.svg"

    def test_overview_svg_exists_valid_xml_and_compact_horizontal_geometry(self):
        root = parse_svg(self.OVERVIEW_PATH)
        _, _, vb_w, vb_h = parse_viewbox(root, self.OVERVIEW_PATH)
        width = parse_px_attr(root, "width", self.OVERVIEW_PATH)
        height = parse_px_attr(root, "height", self.OVERVIEW_PATH)

        self.assertGreater(vb_h, 0, "viewBox height must be positive")
        self.assertGreater(vb_w, vb_h, f"viewBox must be horizontal (got {vb_w}x{vb_h})")
        self.assertGreater(height, 0, "rendered height must be positive")
        self.assertGreater(width, height, f"rendered size must be horizontal (got {width}x{height})")
        self.assertLessEqual(height, 300, f"rendered height {height}px exceeds 300px limit")

    def test_overview_svg_labels_all_four_phases(self):
        """Scenario: Overview SVG has compact horizontal geometry and valid tokens: it labels
        all four phases, in order, and no retired phase."""
        root = parse_svg(self.OVERVIEW_PATH)
        text = extract_text_labels(root)

        last_pos = -1
        for phase in FOUR_PHASES:
            pos = text.find(phase)
            self.assertNotEqual(
                pos,
                -1,
                f"diagrams/the-path-overview.svg missing phase label {phase!r} in <text>: {text!r}",
            )
            self.assertGreater(
                pos,
                last_pos,
                f"phase label {phase!r} appears out of order in diagrams/the-path-overview.svg",
            )
            last_pos = pos
        retired = [phase for phase in RETIRED_PHASES if phase in text]
        self.assertEqual(retired, [], "diagrams/the-path-overview.svg labels a retired phase")

    def test_overview_svg_uses_repo_light_and_dark_colour_tokens(self):
        root = parse_svg(self.OVERVIEW_PATH)
        problems = check_svg_colour_tokens(root, self.OVERVIEW_PATH)
        self.assertEqual(problems, [], "\n".join(problems))


class TestSimplifiedVerticalSvgs(unittest.TestCase):
    """Requirement: Short labels in the vertical diagrams (the vertical SVGs that the documents
    under docs/reference/ reference)."""

    def test_disputed_test_svg_viewbox_height_under_560(self):
        """Guard for the scenario The branch SVGs stay short."""
        path = DIAGRAMS_DIR / "disputed-test.svg"
        root = parse_svg(path)
        _, _, _, vb_h = parse_viewbox(root, path)
        self.assertGreater(vb_h, 0)
        self.assertLess(vb_h, 560, f"disputed-test.svg viewBox height {vb_h} is not under 560")

    def test_fix_round_svg_viewbox_height_under_640(self):
        """Guard for the scenario The branch SVGs stay short."""
        path = DIAGRAMS_DIR / "fix-round.svg"
        root = parse_svg(path)
        _, _, _, vb_h = parse_viewbox(root, path)
        self.assertGreater(vb_h, 0)
        self.assertLess(vb_h, 640, f"fix-round.svg viewBox height {vb_h} is not under 640")

    def test_the_path_svg_shortened_from_900px_baseline(self):
        """Design (The reference in four phases): the path diagram shows the four phases."""
        path = DIAGRAMS_DIR / "the-path.svg"
        root = parse_svg(path)
        height = parse_px_attr(root, "height", path)
        self.assertGreater(height, 0)
        self.assertLess(
            height,
            900,
            f"the-path.svg rendered height {height}px is not shortened from the 900px baseline",
        )
        text = extract_text_labels(root)
        for phase in FOUR_PHASES:
            self.assertIn(
                phase,
                text,
                f"diagrams/the-path.svg missing phase label {phase!r} after simplification",
            )
        retired = [phase for phase in RETIRED_PHASES if phase in text]
        self.assertEqual(retired, [], "diagrams/the-path.svg labels a retired phase")


class TestDiagramGuards(unittest.TestCase):
    """Guard tests preserving XML validity, colour token rules, and repo checks across S2."""

    def test_guard_all_diagrams_valid_xml_with_token_only_colours(self):
        """Guard for both S2 scenarios: every diagrams/*.svg is valid XML with repo colour tokens."""
        svg_files = sorted(DIAGRAMS_DIR.glob("*.svg"))
        self.assertGreater(len(svg_files), 0, "Expected SVG files in diagrams/")
        all_problems: list[str] = []
        for path in svg_files:
            root = parse_svg(path)
            _, _, vb_w, vb_h = parse_viewbox(root, path)
            if vb_w <= 0 or vb_h <= 0:
                all_problems.append(f"{path.name}: non-positive viewBox {vb_w}x{vb_h}")
            all_problems.extend(check_svg_colour_tokens(root, path))
        self.assertEqual(all_problems, [], "\n".join(all_problems))

    def test_guard_check_tree_passes(self):
        """Guard for S2 Done when: maintainer/check_tree.py passes on the repo tree."""
        res = subprocess.run(
            [sys.executable, "-I", "-B", str(CHECK_TREE)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("0 failed, 0 failures", res.stdout)


if __name__ == "__main__":
    unittest.main()
