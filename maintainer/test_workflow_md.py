"""Tests for S4 pure-Markdown WORKFLOW.md structure, skill links, and repo checks."""

from pathlib import Path
import re
import subprocess
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKFLOW_PATH = REPO_ROOT / "WORKFLOW.md"
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"
CHECK_PAGE = REPO_ROOT / "maintainer" / "check_page.py"

BASELINE_WORD_COUNT = 19166

CHAPTER_TWO_HEADING_RE = re.compile(
    r"(?m)^##\s+2\.\s+The path: five steps from an idea to main\s*$"
)
NEXT_H2_RE = re.compile(r"(?m)^##\s+")
SUBSECTION_OR_STEP_RE = re.compile(r"(?m)^#{2,4}\s+")

CHAPTER_TWO_STEPS = (
    "Step 1: Explore",
    "Step 2: Propose",
    "Step 3: Build",
    "Step 4: Verify",
    "Step 5: Pull request and archive",
)

LEGACY_PROSE_HEADER_RE = re.compile(
    r"(?m)^\*\*(?:Goes in|Who acts|Checks|Comes out):\*\*"
)
STOPS_HEADER_RE = re.compile(r"(?im)^\*\*Stops for the owner\b")
HAPPY_PATH_LIST_OR_LABEL_RE = re.compile(
    r"(?m)^(?:\*\*What happens:\*\*|\d+\.\s+\S)"
)

TABLE_SEP_RE = re.compile(
    r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$"
)

GITHUB_ALERT_RE = re.compile(r"^>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$")
LEGACY_CALLOUT_START_RE = re.compile(
    r"^>\s*\*\*(?:Note|Optional|Owner|Open|Status):\*\*",
    re.I,
)
DETAILS_TAG_RE = re.compile(r"<\s*/?\s*details\b", re.I)

INLINE_LINK_RE = re.compile(
    r"(?<!!)\[(?P<label>[^\]]+)\]\(\s*<?(?P<target>[^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)"
)
REF_LINK_RE = re.compile(r"(?<!!)\[(?P<label>[^\]]+)\]\[(?P<ref>[^\]]*)\]")
REF_DEF_RE = re.compile(
    r"(?m)^ {0,3}\[(?P<ref>[^\]]+)\]:\s*<?(?P<target>[^\s>]+)>?"
)


def mask_fenced_and_inline_code(text: str) -> str:
    """Mask fenced code blocks (including quoted fences) and inline code, preserving offsets and quote prefixes."""
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    inside_fence = False
    fence_char = ""
    fence_len = 0
    fence_quote_prefix = ""

    for line in lines:
        quote_match = re.match(r"^((?:\s*>\s?)*)", line)
        quote_prefix = quote_match.group(1) if quote_match else ""
        body = line[len(quote_prefix):]
        stripped = body.lstrip()
        fence_open = re.match(r"(`{3,}|~{3,})", stripped)

        if not inside_fence and fence_open:
            inside_fence = True
            fence_char = fence_open.group(1)[0]
            fence_len = len(fence_open.group(1))
            fence_quote_prefix = quote_prefix
            out.append(quote_prefix + re.sub(r"[^\r\n]", " ", body))
        elif inside_fence:
            if fence_quote_prefix and not quote_prefix.startswith(fence_quote_prefix.rstrip()):
                # Blockquote ended without closing fence; treat as normal line.
                inside_fence = False
                masked_line = re.sub(
                    r"(`+)(?:(?!\1).)*?\1",
                    lambda m: " " * len(m.group(0)),
                    line,
                )
                out.append(masked_line)
                continue
            out.append(quote_prefix + re.sub(r"[^\r\n]", " ", body))
            close = re.match(r"([`~]+)\s*$", stripped)
            if close and close.group(1)[0] == fence_char and len(close.group(1)) >= fence_len:
                inside_fence = False
        else:
            masked_line = re.sub(
                r"(`+)(?:(?!\1).)*?\1",
                lambda m: " " * len(m.group(0)),
                line,
            )
            out.append(masked_line)
    return "".join(out)


def normalize_target(target: str) -> str:
    """Normalize a relative Markdown target path without leading './' or fragment."""
    path = target.split("#", 1)[0].strip()
    if path.startswith("./"):
        path = path[2:]
    return path


def markdown_links(masked_text: str) -> list[str]:
    """Return normalized targets for all non-image Markdown links in masked text."""
    defs = {
        " ".join(match.group("ref").split()).lower(): match.group("target")
        for match in REF_DEF_RE.finditer(masked_text)
    }
    found: list[str] = []
    for match in INLINE_LINK_RE.finditer(masked_text):
        found.append(normalize_target(match.group("target")))
    for match in REF_LINK_RE.finditer(masked_text):
        key = " ".join((match.group("ref") or match.group("label")).split()).lower()
        if key in defs:
            found.append(normalize_target(defs[key]))
    return found


def extract_chapter_two(masked_text: str) -> str:
    """Return the masked text of Chapter 2 (from its H2 heading up to the next H2)."""
    match = CHAPTER_TWO_HEADING_RE.search(masked_text)
    if not match:
        raise AssertionError("Could not locate Chapter 2 heading in WORKFLOW.md")
    next_h2 = NEXT_H2_RE.search(masked_text, match.end())
    end = next_h2.start() if next_h2 else len(masked_text)
    return masked_text[match.start():end]


def extract_step_intro(chapter_two_masked: str, step_title: str) -> str:
    """Return the opening block of a chapter 2 step, before its first H4 subsection."""
    step_re = re.compile(rf"(?m)^###\s+{re.escape(step_title)}\s*$")
    match = step_re.search(chapter_two_masked)
    if not match:
        raise AssertionError(f"Missing chapter 2 step heading: `### {step_title}`")
    next_heading = SUBSECTION_OR_STEP_RE.search(chapter_two_masked, match.end())
    end = next_heading.start() if next_heading else len(chapter_two_masked)
    return chapter_two_masked[match.end():end]


def find_markdown_table(segment: str) -> tuple[int, int, int] | None:
    """Find the first GFM pipe table (header, separator, >=2 data rows).

    Returns (start_offset, end_offset, data_row_count) or None.
    """
    lines = segment.splitlines(keepends=True)
    offsets: list[int] = []
    pos = 0
    for line in lines:
        offsets.append(pos)
        pos += len(line)

    for idx in range(len(lines) - 2):
        header = lines[idx]
        sep = lines[idx + 1]
        if "|" not in header or header.lstrip().startswith(">"):
            continue
        if not TABLE_SEP_RE.match(sep):
            continue
        data_rows = 0
        end_idx = idx + 2
        while end_idx < len(lines):
            row = lines[end_idx]
            if not row.strip() or "|" not in row or row.lstrip().startswith(">"):
                break
            data_rows += 1
            end_idx += 1
        if data_rows >= 2:
            end_offset = offsets[end_idx] if end_idx < len(lines) else len(segment)
            return offsets[idx], end_offset, data_rows
    return None


def blockquote_blocks(masked_text: str) -> list[tuple[int, str]]:
    """Return (start_line_number, first_line) for each top-level blockquote block."""
    blocks: list[tuple[int, str]] = []
    in_quote = False
    for lineno, line in enumerate(masked_text.splitlines(), 1):
        is_quote = line.lstrip().startswith(">")
        if is_quote and not in_quote:
            blocks.append((lineno, line.lstrip()))
            in_quote = True
        elif not is_quote:
            in_quote = False
    return blocks


class TestWorkflowMdStructure(unittest.TestCase):
    """Scenario: WORKFLOW.md is pure Markdown with summary tables and GitHub alerts."""

    def setUp(self) -> None:
        self.raw = WORKFLOW_PATH.read_text(encoding="utf-8")
        self.masked = mask_fenced_and_inline_code(self.raw)
        self.chapter_two = extract_chapter_two(self.masked)

    def test_chapter_two_steps_open_with_summary_tables_replacing_prose_headers(self):
        for step_title in CHAPTER_TWO_STEPS:
            intro = extract_step_intro(self.chapter_two, step_title)
            table = find_markdown_table(intro)
            self.assertIsNotNone(
                table,
                f"Chapter 2 `{step_title}` must open with a Markdown summary table (>= 2 data rows) "
                "before its first subsection",
            )
            legacy_fields = LEGACY_PROSE_HEADER_RE.findall(intro)
            self.assertEqual(
                legacy_fields,
                [],
                f"Chapter 2 `{step_title}` still contains legacy bold-prose header fields {legacy_fields!r}; "
                "replace the six-field prose header with the compact summary table",
            )

    def test_chapter_two_steps_present_happy_path_before_stops_and_notes(self):
        for step_title in CHAPTER_TWO_STEPS:
            intro = extract_step_intro(self.chapter_two, step_title)
            table = find_markdown_table(intro)
            self.assertIsNotNone(
                table,
                f"Chapter 2 `{step_title}` must open with a summary table before stops and notes",
            )
            table_start, table_end, _ = table

            stop_or_alert_positions: list[int] = []
            for match in re.finditer(r"(?m)^>\s*", intro):
                stop_or_alert_positions.append(match.start())
            for match in STOPS_HEADER_RE.finditer(intro):
                stop_or_alert_positions.append(match.start())

            if stop_or_alert_positions:
                first_stop_or_note = min(stop_or_alert_positions)
                self.assertLess(
                    table_end,
                    first_stop_or_note + 1,
                    f"Chapter 2 `{step_title}` must place its summary table before edge-case stops and notes",
                )
                after_stops = intro[first_stop_or_note:]
                misplaced_happy_path = HAPPY_PATH_LIST_OR_LABEL_RE.search(after_stops)
                if misplaced_happy_path is not None:
                    self.fail(
                        f"Chapter 2 `{step_title}` places happy-path content "
                        f"({misplaced_happy_path.group(0)!r}) after stops or alert callouts"
                    )
            self.assertLessEqual(
                table_start,
                len(intro),
                f"Chapter 2 `{step_title}` summary table offset out of bounds",
            )

    def test_callouts_use_github_alert_syntax(self):
        blocks = blockquote_blocks(self.masked)
        alert_kinds: set[str] = set()
        legacy_callouts: list[str] = []

        for lineno, first_line in blocks:
            alert_match = GITHUB_ALERT_RE.match(first_line)
            if alert_match:
                alert_kinds.add(alert_match.group(1))
            elif LEGACY_CALLOUT_START_RE.match(first_line):
                legacy_callouts.append(f"L{lineno}: {first_line[:60]}")

        self.assertIn(
            "NOTE",
            alert_kinds,
            "WORKFLOW.md must use GitHub `> [!NOTE]` alert syntax for note/optional/open callouts",
        )
        self.assertIn(
            "IMPORTANT",
            alert_kinds,
            "WORKFLOW.md must use GitHub `> [!IMPORTANT]` alert syntax for owner/stop callouts",
        )
        self.assertEqual(
            legacy_callouts,
            [],
            "WORKFLOW.md still has legacy flat callout blockquotes instead of GitHub alerts: "
            + ", ".join(legacy_callouts[:10]),
        )


class TestWorkflowMdLengthAndSkillLinks(unittest.TestCase):
    """Scenario: WORKFLOW.md is noticeably shorter and links to skills."""

    def setUp(self) -> None:
        self.raw = WORKFLOW_PATH.read_text(encoding="utf-8")
        self.masked = mask_fenced_and_inline_code(self.raw)

    def test_workflow_md_links_to_owning_skill_files(self):
        links = markdown_links(self.masked)
        skill_files = sorted(
            {
                target
                for target in links
                if target.startswith("skills/") and not target.endswith("/")
            }
        )
        missing = [rel for rel in skill_files if not (REPO_ROOT / rel).is_file()]
        self.assertEqual(
            missing,
            [],
            f"WORKFLOW.md links to missing skill files: {missing}",
        )

        skill_dirs = sorted(
            {
                Path(rel).parts[1]
                for rel in skill_files
                if len(Path(rel).parts) >= 3
            }
        )
        self.assertGreaterEqual(
            len(skill_files),
            4,
            "WORKFLOW.md must link trimmed mechanics to at least 4 distinct owning files under skills/ "
            f"(found {len(skill_files)}: {skill_files})",
        )
        self.assertGreaterEqual(
            len(skill_dirs),
            3,
            "WORKFLOW.md must link across at least 3 distinct skill directories under skills/ "
            f"(found {len(skill_dirs)}: {skill_dirs})",
        )

    def test_workflow_md_is_shorter_than_baseline_word_count(self):
        word_count = len(self.raw.split())
        self.assertLess(
            word_count,
            BASELINE_WORD_COUNT,
            f"WORKFLOW.md word count ({word_count}) must be strictly below the {BASELINE_WORD_COUNT}-word baseline",
        )


class TestWorkflowMdGuards(unittest.TestCase):
    """Guard tests preserving pure Markdown, heading anchors, captions, and repo checks across S4."""

    def test_guard_no_details_tags_in_workflow_md(self):
        """Guard for S4 scenario and Done when: WORKFLOW.md contains zero <details> tags."""
        raw = WORKFLOW_PATH.read_text(encoding="utf-8")
        masked = mask_fenced_and_inline_code(raw)
        matches = DETAILS_TAG_RE.findall(masked)
        self.assertEqual(
            matches,
            [],
            f"WORKFLOW.md must stay pure Markdown with zero <details> tags; found {matches!r}",
        )

    def test_guard_check_tree_passes(self):
        """Guard for S4 scenarios and Done when: maintainer/check_tree.py passes (including Check c)."""
        res = subprocess.run(
            [sys.executable, "-I", "-B", str(CHECK_TREE)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("PASS  check c", res.stdout)
        self.assertIn("0 failed, 0 failures", res.stdout)

    def test_guard_check_page_passes_preserving_anchors_and_captions(self):
        """Guard for S4 Done when: maintainer/check_page.py passes (anchors and *Figure:* captions intact)."""
        res = subprocess.run(
            [sys.executable, "-I", str(CHECK_PAGE)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("PASS  heading anchors as ids, once each", res.stdout)
        self.assertIn("PASS  every data-src names a heading", res.stdout)
        self.assertIn("PASS  captions word for word", res.stdout)
        self.assertIn("ALL PASS", res.stdout)


if __name__ == "__main__":
    unittest.main()
