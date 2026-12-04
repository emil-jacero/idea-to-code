"""Tests for S5 interactive workflow.html disclosure markup, popovers, script, and checks."""

from __future__ import annotations

from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_HTML = REPO_ROOT / "workflow.html"
DIAGRAMS_DIR = REPO_ROOT / "diagrams"
CHECK_PAGE = REPO_ROOT / "maintainer" / "check_page.py"
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"

VOID_TAGS = {
    "area",
    "base",
    "br",
    "col",
    "embed",
    "hr",
    "img",
    "input",
    "link",
    "meta",
    "param",
    "source",
    "track",
    "wbr",
}

FLOW_STEP_IDS = (
    "step-1-explore",
    "step-2-propose",
    "step-3-build",
    "step-4-verify",
    "step-5-pull-request-and-archive",
)

IF_BRANCH_IDS = (
    "p-side-step",
    "p-records",
    "a-disputed-test",
    "the-fix-round",
)

SVG_BRANCH_SPECS = (
    ("a-disputed-test", "disputed-test"),
    ("the-fix-round", "fix-round"),
)

STYLE_BLOCK_RE = re.compile(r"<style>.*?</style>", re.S)
CSS_COMMENT_RE = re.compile(r"/\*.*?\*/", re.S)
JS_BLOCK_COMMENT_RE = re.compile(r"/\*.*?\*/", re.S)
JS_LINE_COMMENT_RE = re.compile(r"(?m)(^|[^:\\])//[^\n]*")


@dataclass
class Node:
    """Lightweight HTML DOM node built with stdlib HTMLParser."""

    tag: str
    attrs: dict[str, str | None]
    parent: Node | None = None
    children: list[Node] = field(default_factory=list)
    text_parts: list[str] = field(default_factory=list)
    start_offset: int = 0
    end_offset: int = 0

    def iter_descendants(self):
        for child in self.children:
            yield child
            yield from child.iter_descendants()

    def direct_children(self, tag: str) -> list[Node]:
        return [child for child in self.children if child.tag == tag]

    def text_content(self, *, exclude_tags: set[str] | None = None) -> str:
        excluded = exclude_tags or set()
        parts: list[str] = []

        def walk(node: Node) -> None:
            if node.tag in excluded:
                return
            parts.extend(node.text_parts)
            for child in node.children:
                walk(child)

        walk(self)
        return " ".join(" ".join(parts).split())

    def body_text_outside_summary(self) -> str:
        """Return text inside a <details> element excluding its direct <summary> child."""
        parts: list[str] = list(self.text_parts)
        for child in self.children:
            if child.tag == "summary":
                continue
            parts.append(child.text_content())
        return " ".join(" ".join(parts).split())

    def classes(self) -> set[str]:
        raw = self.attrs.get("class") or ""
        return set(raw.split())

    def has_ancestor(self, tag: str) -> bool:
        cur = self.parent
        while cur is not None:
            if cur.tag == tag:
                return True
            cur = cur.parent
        return False

    def in_or_is_details(self) -> bool:
        return self.tag == "details" or self.has_ancestor("details")

    def view_name(self) -> str | None:
        cur: Node | None = self
        while cur is not None:
            view = cur.attrs.get("data-view")
            if view:
                return view
            cur = cur.parent
        return None


class DomBuilder(HTMLParser):
    """Parse an HTML document into a tree of Node instances with character offsets."""

    def __init__(self, source: str) -> None:
        super().__init__(convert_charrefs=True)
        self.source = source
        self.line_starts = [0]
        for line in source.splitlines(keepends=True):
            self.line_starts.append(self.line_starts[-1] + len(line))
        self.root = Node(tag="#document", attrs={}, start_offset=0, end_offset=len(source))
        self.stack: list[Node] = [self.root]
        self.by_id: dict[str, Node] = {}

    def _offset(self) -> int:
        lineno, col = self.getpos()
        if 1 <= lineno <= len(self.line_starts):
            return self.line_starts[lineno - 1] + col
        return len(self.source)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        start = self._offset()
        close_gt = self.source.find(">", start)
        end = close_gt + 1 if close_gt != -1 else start
        node = Node(tag=tag, attrs=attr_map, parent=self.stack[-1], start_offset=start, end_offset=end)
        self.stack[-1].children.append(node)
        node_id = attr_map.get("id")
        if node_id and node_id not in self.by_id:
            self.by_id[node_id] = node
        if tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        start = self._offset()
        close_gt = self.source.find(">", start)
        end = close_gt + 1 if close_gt != -1 else start
        node = Node(tag=tag, attrs=attr_map, parent=self.stack[-1], start_offset=start, end_offset=end)
        self.stack[-1].children.append(node)
        node_id = attr_map.get("id")
        if node_id and node_id not in self.by_id:
            self.by_id[node_id] = node

    def handle_endtag(self, tag: str) -> None:
        end_start = self._offset()
        close_gt = self.source.find(">", end_start)
        end = close_gt + 1 if close_gt != -1 else end_start
        for idx in range(len(self.stack) - 1, 0, -1):
            if self.stack[idx].tag == tag:
                while len(self.stack) - 1 >= idx:
                    popped = self.stack.pop()
                    popped.end_offset = end
                break

    def handle_data(self, data: str) -> None:
        self.stack[-1].text_parts.append(data)


def parse_workflow_html() -> tuple[str, Node, dict[str, Node]]:
    raw = WORKFLOW_HTML.read_text(encoding="utf-8")
    builder = DomBuilder(raw)
    builder.feed(raw)
    builder.close()
    return raw, builder.root, builder.by_id


def strip_js_comments(code: str) -> str:
    without_block = JS_BLOCK_COMMENT_RE.sub(" ", code)
    return JS_LINE_COMMENT_RE.sub(r"\1", without_block)


def has_owner_stop_mark(node: Node) -> bool:
    for desc in node.iter_descendants():
        if desc.attrs.get("aria-label") == "Stop for the owner":
            return True
        classes = desc.classes()
        if "d-owner-mark" in classes or "os" in classes:
            return True
    return False


class TestWorkflowHtmlPopovers(unittest.TestCase):
    """Scenario: workflow.html uses native popovers and collapsible details and passes checks."""

    def setUp(self) -> None:
        self.raw, self.root, self.by_id = parse_workflow_html()

    def test_native_popover_tooltips_exist_and_resolve(self):
        triggers = [
            node
            for node in self.root.iter_descendants()
            if node.tag == "button" and "popovertarget" in node.attrs
        ]
        self.assertGreaterEqual(
            len(triggers),
            3,
            "workflow.html must provide native <button popovertarget> tooltips for inline terms/rules "
            f"(found {len(triggers)})",
        )

        flow_triggers = [btn for btn in triggers if btn.view_name() == "flow"]
        self.assertGreaterEqual(
            len(flow_triggers),
            1,
            "Flow view (data-view='flow') must contain at least one native <button popovertarget> tooltip",
        )

        distinct_targets: set[str] = set()
        for btn in triggers:
            target_id = (btn.attrs.get("popovertarget") or "").strip()
            self.assertNotEqual(
                target_id,
                "",
                "Every <button popovertarget> must name a non-empty target id",
            )
            label = btn.text_content() or (btn.attrs.get("aria-label") or "").strip()
            self.assertNotEqual(
                label,
                "",
                f"Popover trigger for #{target_id} must have visible text or aria-label",
            )
            target = self.by_id.get(target_id)
            self.assertIsNotNone(
                target,
                f"popovertarget={target_id!r} must resolve to an element with id={target_id!r}",
            )
            assert target is not None
            self.assertIn(
                "popover",
                target.attrs,
                f"Target #{target_id} referenced by popovertarget must carry the native popover attribute",
            )
            popover_val = target.attrs.get("popover")
            self.assertIn(
                popover_val,
                (None, "", "auto", "manual", "hint"),
                f"Target #{target_id} has invalid popover attribute value {popover_val!r}",
            )
            self.assertNotEqual(
                target.text_content(),
                "",
                f"Popover element #{target_id} must contain readable tooltip text",
            )
            distinct_targets.add(target_id)

        self.assertGreaterEqual(
            len(distinct_targets),
            3,
            "workflow.html must define at least 3 distinct native popover tooltip targets "
            f"(found {len(distinct_targets)}: {sorted(distinct_targets)})",
        )


class TestWorkflowHtmlCollapsibleCalloutsAndStops(unittest.TestCase):
    """Scenario: workflow.html folds NOTE/Optional/Open callouts and exception stops into <details>."""

    def setUp(self) -> None:
        self.raw, self.root, self.by_id = parse_workflow_html()

    def _flow_non_branch_details(self) -> list[Node]:
        return [
            node
            for node in self.root.iter_descendants()
            if node.tag == "details"
            and node.view_name() == "flow"
            and node.attrs.get("id") not in IF_BRANCH_IDS
        ]

    def test_note_optional_and_open_callouts_fold_into_details_blocks(self):
        details_nodes = self._flow_non_branch_details()
        callout_details: list[tuple[Node, str]] = []
        has_optional = False
        has_open = False

        for det in details_nodes:
            summaries = det.direct_children("summary")
            if not summaries:
                continue
            summary_text = summaries[0].text_content().lower()
            if re.search(r"\b(note|notes|optional|open|default)\b", summary_text):
                callout_details.append((det, summary_text))
                if re.search(r"\boptional\b", summary_text):
                    has_optional = True
                if re.search(r"\bopen\b", summary_text):
                    has_open = True

        self.assertGreaterEqual(
            len(callout_details),
            3,
            "Flow view must fold NOTE/Optional/Open callouts into at least 3 collapsible <details> blocks "
            f"(found {len(callout_details)})",
        )
        self.assertTrue(
            has_optional,
            "Flow view must fold at least one Optional callout into a <details> block with 'Optional' in <summary>",
        )
        self.assertTrue(
            has_open,
            "Flow view must fold at least one Open callout into a <details> block with 'Open' in <summary>",
        )

        for det, summary_text in callout_details:
            self.assertNotIn(
                "open",
                det.attrs,
                f"Callout <details> ({summary_text!r}) must be collapsed at rest (no open attribute)",
            )
            self.assertNotEqual(
                det.body_text_outside_summary(),
                "",
                f"Callout <details> ({summary_text!r}) must hold body content outside <summary>",
            )

        unfolded_open_callouts = [
            node
            for node in self.root.iter_descendants()
            if "openl" in node.classes()
            and node.view_name() == "flow"
            and not node.in_or_is_details()
        ]
        self.assertEqual(
            unfolded_open_callouts,
            [],
            f"Flow view still has {len(unfolded_open_callouts)} unfolded .openl callout(s) outside <details>",
        )

    def test_exception_stop_bars_fold_into_details_blocks(self):
        steps_with_stop_details: list[str] = []

        for step_id in FLOW_STEP_IDS:
            section = self.by_id.get(step_id)
            self.assertIsNotNone(section, f"Missing Flow step section #{step_id}")
            assert section is not None
            step_stop_details: list[Node] = []
            for node in section.iter_descendants():
                if node.tag != "details" or node.attrs.get("id") in IF_BRANCH_IDS:
                    continue
                summaries = node.direct_children("summary")
                if not summaries:
                    continue
                summary_text = summaries[0].text_content().lower()
                if re.search(r"\b(stop|stops|exception)\b", summary_text) or has_owner_stop_mark(node):
                    self.assertNotIn(
                        "open",
                        node.attrs,
                        f"Exception-stop <details> in #{step_id} ({summary_text!r}) must be collapsed at rest",
                    )
                    self.assertNotEqual(
                        node.body_text_outside_summary(),
                        "",
                        f"Exception-stop <details> in #{step_id} ({summary_text!r}) must have content outside <summary>",
                    )
                    step_stop_details.append(node)
            if step_stop_details:
                steps_with_stop_details.append(step_id)

        self.assertGreaterEqual(
            len(steps_with_stop_details),
            3,
            "At least 3 Flow step sections must fold exception-stop bars into collapsed <details> blocks "
            f"(found in {steps_with_stop_details})",
        )


class TestWorkflowHtmlIfBranchCards(unittest.TestCase):
    """Scenario: If branch cards are collapsible details holding synced SVGs."""

    def setUp(self) -> None:
        self.raw, self.root, self.by_id = parse_workflow_html()

    def test_if_branch_cards_are_collapsible_details_with_summary_headings(self):
        for branch_id in IF_BRANCH_IDS:
            card = self.by_id.get(branch_id)
            self.assertIsNotNone(
                card,
                f"Missing required If branch card #{branch_id} in workflow.html",
            )
            assert card is not None
            self.assertEqual(
                card.tag,
                "details",
                f"#{branch_id} must be a <details> element, found <{card.tag}>",
            )
            self.assertEqual(
                card.view_name(),
                "flow",
                f"#{branch_id} must sit on the Flow spine (data-view='flow')",
            )
            self.assertNotIn(
                "open",
                card.attrs,
                f"#{branch_id} <details> card must be collapsed at rest (no open attribute)",
            )
            summaries = card.direct_children("summary")
            self.assertEqual(
                len(summaries),
                1,
                f"#{branch_id} must have exactly one direct <summary> heading child (found {len(summaries)})",
            )
            self.assertNotEqual(
                summaries[0].text_content(),
                "",
                f"#{branch_id} <summary> heading must not be empty",
            )
            self.assertNotEqual(
                card.body_text_outside_summary(),
                "",
                f"#{branch_id} must hold expandable body content outside <summary>",
            )

    def test_disputed_test_and_fix_round_details_hold_synced_inline_svgs_and_disclosure(self):
        for branch_id, diagram_stem in SVG_BRANCH_SPECS:
            card = self.by_id.get(branch_id)
            self.assertIsNotNone(card, f"Missing #{branch_id} in workflow.html")
            assert card is not None
            self.assertEqual(
                card.tag,
                "details",
                f"#{branch_id} must be a <details> element before checking its expanded SVG",
            )

            svgs_outside_summary = [
                node
                for node in card.iter_descendants()
                if node.tag == "svg"
                and not node.has_ancestor("summary")
                and f"{diagram_stem}-title" in (node.attrs.get("aria-labelledby") or "")
            ]
            self.assertEqual(
                len(svgs_outside_summary),
                1,
                f"#{branch_id} must hold exactly one inline <svg> for diagrams/{diagram_stem}.svg "
                f"outside <summary> (found {len(svgs_outside_summary)})",
            )

            want_svg = STYLE_BLOCK_RE.sub(
                "",
                (DIAGRAMS_DIR / f"{diagram_stem}.svg").read_text(encoding="utf-8"),
            )
            card_raw = self.raw[card.start_offset:card.end_offset]
            self.assertIn(
                want_svg,
                card_raw,
                f"Inline SVG inside #{branch_id} must match diagrams/{diagram_stem}.svg (minus <style>) 1:1",
            )

            interactive_beside_svg = [
                node
                for node in card.iter_descendants()
                if not node.has_ancestor("summary")
                and (
                    node.tag == "details"
                    or (node.tag == "button" and "popovertarget" in node.attrs)
                )
            ]
            self.assertGreaterEqual(
                len(interactive_beside_svg),
                1,
                f"#{branch_id} must include at least one interactive popover trigger or nested <details> "
                "NOTE/stop block beside its inline SVG",
            )


class TestWorkflowHtmlScriptAndNoJsFallback(unittest.TestCase):
    """Inline script adds Expand/Collapse all and #hash ancestor <details> auto-open; readable without JS."""

    def setUp(self) -> None:
        self.raw, self.root, self.by_id = parse_workflow_html()
        self.scripts = [node for node in self.root.iter_descendants() if node.tag == "script"]
        self.styles = [node for node in self.root.iter_descendants() if node.tag == "style"]

    def _single_script_text(self) -> str:
        self.assertEqual(
            len(self.scripts),
            1,
            f"workflow.html must contain exactly one inline <script> (found {len(self.scripts)})",
        )
        return "".join(self.scripts[0].text_parts)

    def test_expand_all_collapse_all_control_present_and_wired_in_script(self):
        script_raw = self._single_script_text()
        script_lines = script_raw.strip().splitlines()
        self.assertLess(
            len(script_lines),
            120,
            f"Inline <script> must stay under 120 lines (found {len(script_lines)})",
        )

        script_code = strip_js_comments(script_raw)
        non_style_html = STYLE_BLOCK_RE.sub("", self.raw)
        self.assertTrue(
            bool(re.search(r"expand\s+all", non_style_html, re.I)),
            "workflow.html must provide an 'Expand all' control label in markup or its inline script",
        )
        self.assertTrue(
            bool(re.search(r"collapse\s+all", non_style_html, re.I)),
            "workflow.html must provide a 'Collapse all' control label in markup or its inline script",
        )
        self.assertTrue(
            bool(re.search(r"details", script_code, re.I)),
            "Inline <script> must target <details> elements for expand/collapse control",
        )
        self.assertTrue(
            bool(re.search(r"\.open\s*=", script_code)),
            "Inline <script> must toggle <details> .open state",
        )
        self.assertTrue(
            bool(re.search(r"expand|collapse", script_code, re.I)),
            "Inline <script> must wire the Expand all / Collapse all control",
        )

    def test_script_auto_opens_ancestor_details_on_hash_navigation(self):
        script_code = strip_js_comments(self._single_script_text())
        self.assertIn(
            "hashchange",
            script_code,
            "Inline <script> must listen to hashchange for #anchor navigation",
        )
        self.assertIn(
            "location.hash",
            script_code,
            "Inline <script> must read location.hash for #anchor navigation",
        )
        self.assertTrue(
            bool(re.search(r"details", script_code, re.I)),
            "Inline <script> must check for <details> elements during #hash navigation",
        )
        self.assertTrue(
            bool(re.search(r"""(?:\.open\s*=\s*(?:true|!0)\b|setAttribute\(\s*["']open["'])""", script_code)),
            "Inline <script> must open ancestor <details> elements on #hash navigation",
        )
        self.assertTrue(
            bool(re.search(r"""(?:closest\(\s*["'`]details["'`]\s*\)|parentElement|parentNode)""", script_code, re.I)),
            "Inline <script> must walk ancestor <details> elements (not only a single target) on #hash navigation",
        )

    def test_css_styles_disclosure_controls_and_preserves_print_readability(self):
        self.assertEqual(
            len(self.styles),
            1,
            f"workflow.html must contain exactly one <style> block (found {len(self.styles)})",
        )
        css = CSS_COMMENT_RE.sub("", "".join(self.styles[0].text_parts))
        self.assertTrue(
            bool(re.search(r"(?<![-\w])details(?![-\w])", css)),
            "<style> must style native <details> disclosure blocks",
        )
        self.assertTrue(
            bool(re.search(r"(?<![-\w])summary(?![-\w])", css)),
            "<style> must style <summary> triggers",
        )
        self.assertTrue(
            bool(re.search(r"\[popover\]|:popover-open", css)),
            "<style> must style native [popover] tooltip cards",
        )
        self.assertIn(
            "@media print",
            css,
            "<style> must preserve @media print rules for print readability",
        )

        hidden_flow_details = [
            node
            for node in self.root.iter_descendants()
            if node.tag == "details" and node.view_name() == "flow" and "hidden" in node.attrs
        ]
        self.assertEqual(
            hidden_flow_details,
            [],
            "Flow-view <details> elements must not carry the hidden attribute so they remain usable without JS",
        )


class TestWorkflowHtmlGuards(unittest.TestCase):
    """Guard tests keeping the happy path visible at rest and repo checks green across S5."""

    def test_guard_happy_path_remains_visible_at_rest_outside_details(self):
        """Guard for S5 requirement: Flow spine keeps the happy path visible at rest outside <details>."""
        _, _, by_id = parse_workflow_html()
        start_here = by_id.get("1-start-here")
        self.assertIsNotNone(start_here, "Missing #1-start-here section in workflow.html")
        assert start_here is not None
        self.assertFalse(
            start_here.in_or_is_details(),
            "#1-start-here must remain visible at rest outside <details>",
        )

        for step_id in FLOW_STEP_IDS:
            section = by_id.get(step_id)
            self.assertIsNotNone(section, f"Missing Flow step section #{step_id}")
            assert section is not None
            self.assertFalse(
                section.in_or_is_details(),
                f"#{step_id} must remain visible at rest outside <details>",
            )
            visible_h3s = [
                node
                for node in section.iter_descendants()
                if node.tag == "h3" and not node.has_ancestor("details")
            ]
            self.assertGreaterEqual(
                len(visible_h3s),
                2,
                f"#{step_id} must keep at least 2 happy-path step headings (<h3>) visible outside <details> "
                f"(found {len(visible_h3s)})",
            )

    def test_setup_of_a_project_names_the_setup_command_and_its_file(self):
        """Change project-config-and-setup, task 6.4: the page names the setup command and `i2c.yaml`."""
        page = WORKFLOW_HTML.read_text(encoding="utf-8")
        for needle in ("/idea-to-code:setup", "i2c.yaml"):
            self.assertIn(needle, page, f"workflow.html must name {needle!r}")

    def test_guard_check_page_passes_all_checks(self):
        """Guard for S5 scenarios and Done when: maintainer/check_page.py passes every check (< 4,900 words)."""
        res = subprocess.run(
            [sys.executable, "-I", str(CHECK_PAGE)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        for expected in (
            "PASS  words outside SVG",
            "PASS  heading anchors as ids, once each",
            "PASS  no id used twice",
            'PASS  every href="#..." resolves',
            "PASS  every <details> has a <summary>",
            "PASS  every popovertarget resolves to a popover",
            "PASS  page frame:",
            "PASS  inline figures equal their files",
            "PASS  captions word for word",
            "ALL PASS",
        ):
            self.assertIn(expected, res.stdout)

    def test_guard_check_tree_passes(self):
        """Guard for S5 Done when: maintainer/check_tree.py passes."""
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
