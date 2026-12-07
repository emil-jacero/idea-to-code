"""Tests for S3 README.md high-level overview, setup folding, and repo checks."""

from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import sys
import unittest

REPO_ROOT = Path(__file__).resolve().parent.parent
README_PATH = REPO_ROOT / "README.md"
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"

SETUP_HEADING_RE = re.compile(
    r"(?im)^(?:#{2,3}\s+.*(?:set\s*up|setup|start a new project|get(?:ting)?\s+started|install)\b"
    r"|\*\*Start a new project\.\*\*)"
)
SETUP_COMMAND_RE = re.compile(
    r"(?:npm install -g @fission-ai/openspec|openspec init\b|"
    r"plugin install idea-to-code@idea-to-code|agy plugin install\b)"
)
EDIT_HEADING_RE = re.compile(r"(?m)^##\s+Edit this repo\s*$")
NEXT_H2_RE = re.compile(r"(?m)^##\s+")

INLINE_IMAGE_RE = re.compile(
    r"!\[(?P<alt>[^\]]*)\]\(\s*<?(?P<target>[^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)"
)
REF_IMAGE_RE = re.compile(r"!\[(?P<alt>[^\]]*)\]\[(?P<ref>[^\]]*)\]")
INLINE_LINK_RE = re.compile(
    r"(?<!!)\[(?P<label>[^\]]+)\]\(\s*<?(?P<target>[^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)"
)
REF_LINK_RE = re.compile(r"(?<!!)\[(?P<label>[^\]]+)\]\[(?P<ref>[^\]]*)\]")
REF_DEF_RE = re.compile(
    r"(?m)^ {0,3}\[(?P<ref>[^\]]+)\]:\s*<?(?P<target>[^\s>]+)>?"
)


def mask_fenced_and_inline_code(text: str) -> str:
    """Replace fenced code blocks and inline code spans with spaces, preserving offsets."""
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    inside_fence = False
    fence_char = ""
    fence_len = 0
    for line in lines:
        stripped = line.lstrip()
        match = re.match(r"(`{3,}|~{3,})", stripped)
        if not inside_fence and match:
            inside_fence = True
            fence_char = match.group(1)[0]
            fence_len = len(match.group(1))
            out.append(re.sub(r"[^\r\n]", " ", line))
        elif inside_fence:
            out.append(re.sub(r"[^\r\n]", " ", line))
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


def mask_code_for_html(text: str) -> str:
    """Mask fenced code blocks and angle brackets inside inline code, preserving offsets."""
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    inside_fence = False
    fence_char = ""
    fence_len = 0
    for line in lines:
        stripped = line.lstrip()
        match = re.match(r"(`{3,}|~{3,})", stripped)
        if not inside_fence and match:
            inside_fence = True
            fence_char = match.group(1)[0]
            fence_len = len(match.group(1))
            out.append(re.sub(r"[^\r\n]", " ", line))
        elif inside_fence:
            out.append(re.sub(r"[^\r\n]", " ", line))
            close = re.match(r"([`~]+)\s*$", stripped)
            if close and close.group(1)[0] == fence_char and len(close.group(1)) >= fence_len:
                inside_fence = False
        else:
            masked_line = re.sub(
                r"(`+)(?:(?!\1).)*?\1",
                lambda m: m.group(0).replace("<", " ").replace(">", " "),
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


def reference_definitions(masked_text: str) -> dict[str, str]:
    """Collect normalized Markdown link reference definitions from masked text."""
    return {
        " ".join(match.group("ref").split()).lower(): match.group("target")
        for match in REF_DEF_RE.finditer(masked_text)
    }


def find_setup_start(raw_text: str, masked_text: str) -> int:
    """Return the character offset where setup/install instructions start."""
    candidates: list[int] = []
    heading_match = SETUP_HEADING_RE.search(masked_text)
    if heading_match:
        candidates.append(heading_match.start())
    command_match = SETUP_COMMAND_RE.search(raw_text)
    if command_match:
        candidates.append(command_match.start())
    if not candidates:
        raise AssertionError("Could not locate setup or install instructions in README.md")
    return min(candidates)


def extract_edit_section(raw_text: str, masked_text: str) -> tuple[int, str]:
    """Return (start_offset, section_text) for `## Edit this repo`."""
    match = EDIT_HEADING_RE.search(masked_text)
    if not match:
        raise AssertionError("README.md is missing a `## Edit this repo` section")
    start = match.start()
    next_h2 = NEXT_H2_RE.search(masked_text, match.end())
    end = next_h2.start() if next_h2 else len(raw_text)
    return start, raw_text[start:end]


def markdown_images_in(segment: str, defs: dict[str, str]) -> list[tuple[int, str]]:
    """Return (offset, normalized_target) pairs for Markdown images in segment."""
    found: list[tuple[int, str]] = []
    for match in INLINE_IMAGE_RE.finditer(segment):
        found.append((match.start(), normalize_target(match.group("target"))))
    for match in REF_IMAGE_RE.finditer(segment):
        key = " ".join((match.group("ref") or match.group("alt")).split()).lower()
        if key in defs:
            found.append((match.start(), normalize_target(defs[key])))
    return sorted(found)


def markdown_links_in(segment: str, defs: dict[str, str]) -> set[str]:
    """Return normalized targets for non-image Markdown links in segment."""
    found: set[str] = set()
    for match in INLINE_LINK_RE.finditer(segment):
        found.add(normalize_target(match.group("target")))
    for match in REF_LINK_RE.finditer(segment):
        key = " ".join((match.group("ref") or match.group("label")).split()).lower()
        if key in defs:
            found.add(normalize_target(defs[key]))
    return found


class DetailsParser(HTMLParser):
    """Collect <details> elements and verify each has a direct non-empty <summary> child."""

    def __init__(self, text: str) -> None:
        super().__init__(convert_charrefs=True)
        self._line_starts = [0]
        for line in text.splitlines(keepends=True):
            self._line_starts.append(self._line_starts[-1] + len(line))
        self.stack: list[dict] = []
        self.blocks: list[dict] = []
        self.summary_target: dict | None = None
        self.extra_close_lines: list[int] = []

    def _offset(self) -> int:
        lineno, col = self.getpos()
        idx = max(0, min(lineno - 1, len(self._line_starts) - 1))
        return self._line_starts[idx] + col

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag == "details":
            self.stack.append(
                {
                    "line": self.getpos()[0],
                    "offset": self._offset(),
                    "has_summary": False,
                    "summary_text": [],
                }
            )
        elif tag == "summary" and self.stack and self.summary_target is None:
            owner = self.stack[-1]
            owner["has_summary"] = True
            self.summary_target = owner

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "summary":
            self.summary_target = None
        elif tag == "details":
            if self.stack:
                entry = self.stack.pop()
                if self.summary_target is entry:
                    self.summary_target = None
                entry["summary"] = " ".join("".join(entry["summary_text"]).split())
                self.blocks.append(entry)
            else:
                self.extra_close_lines.append(self.getpos()[0])

    def handle_data(self, data: str) -> None:
        if self.summary_target is not None:
            self.summary_target["summary_text"].append(data)


class TestReadmeOverviewBeforeSetup(unittest.TestCase):
    """Scenario: New reader sees the overview before setup in README.md."""

    def setUp(self) -> None:
        self.raw = README_PATH.read_text(encoding="utf-8")
        self.masked = mask_fenced_and_inline_code(self.raw)
        self.defs = reference_definitions(self.masked)
        self.setup_pos = find_setup_start(self.raw, self.masked)
        self.overview_raw = self.raw[: self.setup_pos]
        self.overview_masked = self.masked[: self.setup_pos]

    def test_overview_opens_with_pitch_and_embeds_path_overview_svg_before_setup(self):
        images = markdown_images_in(self.overview_masked, self.defs)
        overview_imgs = [pos for pos, target in images if target == "diagrams/the-path-overview.svg"]
        self.assertTrue(
            overview_imgs,
            "README.md must embed diagrams/the-path-overview.svg as a Markdown image before setup",
        )
        before_image = self.overview_raw[: overview_imgs[0]]
        pitch_lines = [
            line.strip()
            for line in before_image.splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
        self.assertTrue(
            pitch_lines,
            "README.md must open with a short pitch paragraph before diagrams/the-path-overview.svg",
        )

    def test_overview_links_to_workflow_html_and_reference_overview_before_setup(self):
        links = markdown_links_in(self.overview_masked, self.defs)
        self.assertIn(
            "workflow.html",
            links,
            "README.md must link to workflow.html before the setup instructions",
        )
        self.assertIn(
            "docs/reference/README.md",
            links,
            "README.md must link to docs/reference/README.md before the setup instructions",
        )

    def test_overview_states_core_rules_at_a_glance_before_setup(self):
        lower = self.overview_raw.lower()
        self.assertRegex(
            lower,
            r"\bowner\b",
            "Overview before setup should state the owner's role in the core rules",
        )
        self.assertRegex(
            lower,
            r"\btests?\b",
            "Overview before setup should state the testing rule in the core rules",
        )
        has_flow_core_rule = any(
            re.search(pattern, lower)
            for pattern in (
                r"\bslices?\b",
                r"\btests?[^.\n]{0,30}\bfirst\b",
                r"\bfresh session\b",
                r"\bclean context\b",
            )
        )
        self.assertTrue(
            has_flow_core_rule,
            "Overview before setup must state core workflow rules (such as thin slices, tests first, or fresh-session verify)",
        )


class TestReadmeVerifyCleanContext(unittest.TestCase):
    """Done when (S9 of run-ladder): README says how verify keeps a clean context at each
    value, with no exception for a worker."""

    def setUp(self):
        self.raw = README_PATH.read_text(encoding="utf-8")
        self.sentences = [
            part
            for line in self.raw.splitlines()
            for part in re.split(r"(?<=[.!?])\s+", line.strip())
            if part
        ]

    def test_readme_states_a_clean_context_for_verify_at_each_value(self):
        self.assertTrue(
            any(
                re.search(r"\bverify\b", s, re.I)
                and re.search(r"fresh sub-?agent", s, re.I)
                and re.search(r"`run`", s)
                and re.search(r"`step`", s)
                for s in self.sentences
            ),
            "README must say that verify runs in a fresh sub-agent at `run` and in a fresh session at `step`",
        )

    def test_readme_names_no_worker_exception_for_verify(self):
        for s in self.sentences:
            if re.search(r"\bverify\b", s, re.I):
                self.assertNotRegex(s, r"(?i)worker session (aside|is the one exception)|one exception")


class TestReadmeSetupAndDetails(unittest.TestCase):
    """Done when: secondary setup notes are folded in valid <details>/<summary> blocks."""

    def test_setup_uses_valid_details_blocks_for_secondary_notes(self):
        raw = README_PATH.read_text(encoding="utf-8")
        masked = mask_fenced_and_inline_code(raw)
        setup_pos = find_setup_start(raw, masked)
        edit_pos, _ = extract_edit_section(raw, masked)
        self.assertGreater(edit_pos, setup_pos, "`## Edit this repo` must follow setup")

        html_masked = mask_code_for_html(raw)
        parser = DetailsParser(html_masked)
        parser.feed(html_masked)
        parser.close()

        self.assertEqual(
            parser.stack,
            [],
            f"Unclosed <details> tags in README.md at lines {[e['line'] for e in parser.stack]}",
        )
        self.assertEqual(
            parser.extra_close_lines,
            [],
            f"Stray </details> tags in README.md at lines {parser.extra_close_lines}",
        )
        for block in parser.blocks:
            self.assertTrue(
                block["has_summary"],
                f"<details> at line {block['line']} in README.md is missing a <summary> child",
            )
            self.assertTrue(
                block["summary"],
                f"<details> at line {block['line']} in README.md has an empty <summary>",
            )

        setup_details = [
            block for block in parser.blocks if setup_pos <= block["offset"] < edit_pos
        ]
        self.assertGreater(
            len(setup_details),
            0,
            "README.md setup section must fold secondary notes into at least one <details>/<summary> block",
        )


class TestReadmePageMaySimplifyTheReference(unittest.TestCase):
    """Requirement (workflow-docs): The page may simplify the reference. workflow.html is not
    kept in step with docs/reference/ by hand; it may leave out and simplify, and it must not
    contradict the reference. design.md, The docs that follow, names the README.md parts."""

    def edit_section(self) -> str:
        raw = README_PATH.read_text(encoding="utf-8")
        _, section = extract_edit_section(raw, mask_fenced_and_inline_code(raw))
        return section

    def test_reading_table_calls_the_page_a_walkthrough_of_one_change(self):
        """design.md: the line of workflow.html in the reading table says "a walkthrough of
        one change"."""
        raw = README_PATH.read_text(encoding="utf-8")
        masked = mask_fenced_and_inline_code(raw)
        overview = raw[: find_setup_start(raw, masked)]
        rows = [line for line in overview.splitlines()
                if re.match(r"\|\s*\[workflow\.html\]\(workflow\.html\)\s*\|", line)]
        self.assertEqual(len(rows), 1, "README.md needs one row of workflow.html in the reading "
                         "table before setup")
        self.assertIn("walkthrough of one change", " ".join(rows[0].lower().split()),
                      "the reading-table row of workflow.html does not call it a walkthrough "
                      "of one change")

    def test_reading_table_names_the_site_in_place_of_the_source_note(self):
        """change docs-site, S3: the row of workflow.html names the site and no longer says that
        GitHub shows the page as source."""
        raw = README_PATH.read_text(encoding="utf-8")
        masked = mask_fenced_and_inline_code(raw)
        overview = raw[: find_setup_start(raw, masked)]
        rows = [line for line in overview.splitlines()
                if re.match(r"\|\s*\[workflow\.html\]\(workflow\.html\)\s*\|", line)]
        self.assertEqual(len(rows), 1, "README.md needs one row of workflow.html")
        self.assertIn("https://emil-jacero.github.io/idea-to-code/", rows[0],
                      "the row of workflow.html does not name the site")
        self.assertNotRegex(" ".join(rows[0].lower().split()), r"shows it as source",
                            "the row of workflow.html still says GitHub shows the page as source")

    def test_edit_this_repo_holds_no_hand_sync_rule_for_the_page(self):
        """The page is not kept in step with docs/reference/ by hand: `## Edit this repo` drops
        the rule to make the same change in workflow.html, the five page rules (the 4,900-word
        limit and the pointers among them) and the rule to copy each figure into the page."""
        section = " ".join(self.edit_section().split())
        stale = [name for name, pattern in (
            ("make the same change in workflow.html", r"(?i)same change[^.]*workflow\.html"),
            ("the page follows five rules", r"(?i)page follows (?:five|\d+) rules"),
            ("the page says nothing the reference does not say",
             r"(?i)says nothing that the documents"),
            ("the 4,900-word limit", r"4,?900"),
            ("a pointer for each document", r"(?i)<document>#<anchor>"),
            ("copy a figure into the page", r"(?i)cop(?:y|ies)[^.]*into the page"),
            ("inline figure parity", r"(?i)inline figure parity"),
        ) if re.search(pattern, section)]
        self.assertEqual(stale, [], "`## Edit this repo` still keeps workflow.html in step with "
                         "docs/reference/ by hand")

    def test_edit_this_repo_says_the_page_may_simplify_but_not_contradict(self):
        """`## Edit this repo` says that workflow.html may simplify the reference and must not
        contradict it."""
        section = self.edit_section()
        self.assertIn("workflow.html", section, "`## Edit this repo` does not name workflow.html")
        self.assertRegex(section, r"(?i)\bsimplif",
                         "`## Edit this repo` does not say the page may simplify the reference")
        self.assertRegex(section, r"(?i)\bcontradict",
                         "`## Edit this repo` does not say the page must not contradict the "
                         "reference")


class TestReadmeGuards(unittest.TestCase):
    """Guard tests preserving harness-support coverage and check_tree.py across S3."""

    def test_guard_setup_keeps_install_repo_setup_and_update_for_both_harnesses(self):
        """Guard for harness-support/spec.md and S3 Done when: setup below overview covers Claude Code and agy."""
        raw = README_PATH.read_text(encoding="utf-8")
        masked = mask_fenced_and_inline_code(raw)
        setup_pos = find_setup_start(raw, masked)
        edit_pos, _ = extract_edit_section(raw, masked)
        self.assertGreater(edit_pos, setup_pos, "`## Edit this repo` must follow setup")
        setup_area = raw[setup_pos:edit_pos]

        # The change project-config-and-setup (task 6.4) replaces the steps by hand of the
        # setup of a repo with the setup command, the same in both harnesses: the README names
        # the command, the file it writes, and `python3` with a YAML parser as a need.
        required_markers = {
            "the setup command": "/idea-to-code:setup",
            "the project config file": "i2c.yaml",
            "python3 as a need of the flow": "python3",
            "a YAML parser as a need of the flow": "YAML parser",
            "Claude Code repo settings": ".claude/settings.json",
            "Claude Code plugin install": "plugin install idea-to-code@idea-to-code",
            "agy plugin install": "agy plugin install https://github.com/emil-jacero/idea-to-code",
            "Claude Code plugin update": "plugin update idea-to-code@idea-to-code",
            "agy plugin update (uninstall/reinstall)": "agy plugin uninstall idea-to-code",
        }
        for label, needle in required_markers.items():
            self.assertIn(
                needle,
                setup_area,
                f"README.md setup section (below overview) is missing {label}: {needle!r}",
            )

    def test_agy_setup_links_lead_into_the_reference_documents(self):
        """Scenario (harness-support): A person on agy follows the README. Each link of the
        setup section resolves to a file of the tree and a heading in it, and a link into the
        flow names a document under docs/reference/."""
        raw = README_PATH.read_text(encoding="utf-8")
        masked = mask_fenced_and_inline_code(raw)
        setup_pos = find_setup_start(raw, masked)
        edit_pos, _ = extract_edit_section(raw, masked)
        setup_masked = masked[setup_pos:edit_pos]
        defs = reference_definitions(masked)
        targets = []
        for match in INLINE_LINK_RE.finditer(setup_masked):
            targets.append(match.group("target"))
        for match in REF_LINK_RE.finditer(setup_masked):
            key = " ".join((match.group("ref") or match.group("label")).split()).lower()
            if key in defs:
                targets.append(defs[key])
        wrong = []
        for target in targets:
            if re.match(r"[a-z][a-z0-9+.-]*:", target, re.IGNORECASE) or target.startswith("#"):
                continue
            path, _, anchor = target.partition("#")
            path = path[2:] if path.startswith("./") else path
            if path.endswith(".md") and path != "README.md" and not (
                    path.startswith("docs/reference/") or path.startswith("examples/")
                    or path.startswith("profiles/") or path.startswith("skills/")):
                wrong.append("%s: a flow document outside docs/reference/" % target)
                continue
            full = REPO_ROOT / path
            if not full.exists():
                wrong.append("%s: no such file" % target)
                continue
            if anchor and path.endswith(".md"):
                slugs = set()
                for line in full.read_text(encoding="utf-8").splitlines():
                    heading = re.match(r" {0,3}#{1,6}\s+(.*?)\s*#*\s*$", line)
                    if heading:
                        text = heading.group(1).replace("`", "").replace("*", "").lower()
                        slugs.add(re.sub(r"[^a-z0-9_\- ]", "", text).strip().replace(" ", "-"))
                if anchor not in slugs:
                    wrong.append("%s: no such heading" % target)
        self.assertEqual(wrong, [], "README.md setup links that an agy reader cannot follow:\n"
                         + "\n".join(wrong))

    def test_guard_setup_md_covers_each_harness(self):
        """Guard. Requirement (harness-support) Setup docs cover each harness: docs/reference/
        setup.md names the install, the repo setup and the update for Claude Code and agy."""
        text = (REPO_ROOT / "docs" / "reference" / "setup.md").read_text(encoding="utf-8")
        for needle in ("Claude Code", "`agy`", "agy plugin install", "claude plugin update",
                       "| Install |", "| Repo setup |", "| Update |"):
            self.assertIn(needle, text, "docs/reference/setup.md lacks %r" % needle)

    def test_guard_check_tree_passes(self):
        """Guard for S3 scenario and Done when: maintainer/check_tree.py passes on the repo tree."""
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
