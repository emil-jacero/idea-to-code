"""Tests for maintainer/check_page.py against synthetic fixtures and the real repo tree."""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_PAGE = REPO_ROOT / "maintainer" / "check_page.py"
MAINTAINER_README = REPO_ROOT / "maintainer" / "README.md"
WORKFLOW_HTML = REPO_ROOT / "workflow.html"
REFERENCE_DIR = REPO_ROOT / "docs" / "reference"
ANCHOR_MAP = REPO_ROOT / "maintainer" / "designs" / "workflow-md-anchors.md"

# The nine reference documents, by file name without `.md` (the form of a pointer).
NINE_DOCUMENTS = ("README", "explore", "propose", "build", "verify",
                  "pull-request-and-archive", "other-roads", "optional-parts", "setup")

# The 58 heading anchors of the old WORKFLOW.md, which check_page.py reported before this
# change (tasks.md 5.2); each was an id of workflow.html once.
OLD_ANCHORS = (
    "idea-to-code", "1-start-here", "2-the-path-five-steps-from-an-idea-to-main",
    "step-1-explore", "the-explore-command", "the-grill", "the-ledger", "the-run-folder",
    "the-track-question", "step-2-propose", "the-change-folder", "the-slices-section",
    "the-task-sections", "step-3-build", "before-the-first-slice", "per-slice",
    "when-a-part-fails", "a-disputed-test", "a-bug-found-during-the-build", "the-final-report",
    "step-4-verify", "the-verify-rules-file", "the-fix-round", "step-5-pull-request-and-archive",
    "the-pull-request", "the-archive", "the-merge", "after-main", "3-other-roads",
    "a-small-change", "the-fast-path", "no-slices-section", "a-bug", "work-outside-a-change",
    "4-optional-parts", "an-enhancement-store", "an-entry", "from-draft-to-delivered",
    "corrections", "a-tracker-issue-for-several-repos", "opening-the-issue",
    "while-the-changes-run", "closing-the-issue", "many-repos-in-one-workspace",
    "the-kit-in-every-repo", "release-rules-tied-to-commit-types", "a-repo-without-specs",
    "owner-gates", "5-setting-up-a-project", "what-a-repo-needs-before-its-first-change",
    "openspec", "steering-verify", "steering-the-build", "the-repos-own-files", "the-kit",
    "the-skills", "credit-and-licence-duties", "the-projects-profile",
)

# Two reference documents of the fixture repo. build.md holds the figure and its caption,
# and a heading `The grill` whose anchor is `the-grill`.
SAMPLE_BUILD_MD = """\
# Phase 3: Build

Intro text for the fixture build phase.

## Stage 1: Intake

Text of the first stage.

## The grill

Text of the grill.

![Sample diagram.](../../diagrams/sample.svg)

*Figure:* Sample caption.
"""

SAMPLE_SETUP_MD = """\
# Setting up a project

## What a repo needs

Text of the setup.
"""

SAMPLE_REFERENCE = {"build.md": SAMPLE_BUILD_MD, "setup.md": SAMPLE_SETUP_MD}

# One pointer per fixture document, in the form `<document>#<anchor>`.
SAMPLE_POINTERS = ("build#stage-1-intake", "setup#what-a-repo-needs")

SAMPLE_SVG_FILE = """\
<svg xmlns="http://www.w3.org/2000/svg" class="dg" viewBox="0 0 100 40" width="100" height="40" role="img" aria-labelledby="sample-title sample-desc">
<title id="sample-title">Sample diagram</title>
<desc id="sample-desc">A sample diagram for fixture testing.</desc>
<style>
.dg { font-size: 13px; }
</style>
<rect x="0" y="0" width="100" height="40"/>
</svg>
"""

SAMPLE_SVG_INLINE = """\
<svg xmlns="http://www.w3.org/2000/svg" class="dg" viewBox="0 0 100 40" width="100" height="40" role="img" aria-labelledby="sample-title sample-desc">
<title id="sample-title">Sample diagram</title>
<desc id="sample-desc">A sample diagram for fixture testing.</desc>

<rect x="0" y="0" width="100" height="40"/>
</svg>
"""

OVERVIEW_SVG_FILE = """\
<svg xmlns="http://www.w3.org/2000/svg" class="dg" viewBox="0 0 600 120" width="600" height="120" role="img" aria-labelledby="the-path-overview-title the-path-overview-desc">
<title id="the-path-overview-title">The path overview</title>
<desc id="the-path-overview-desc">Horizontal overview for README.</desc>
<style>
.dg { font-size: 13px; }
</style>
<rect x="0" y="0" width="600" height="120"/>
</svg>
"""


def build_html(
    *,
    body_extra: str = "",
    css_extra: str = "",
    script_lines: list[str] | None = None,
    inline_svg: str = SAMPLE_SVG_INLINE,
    caption: str = "Sample caption.",
    figure: bool = True,
    pointers: tuple[str, ...] = SAMPLE_POINTERS,
) -> str:
    """Build a minimal valid workflow.html fixture document.

    The first pointer goes on the section, each further pointer on a paragraph of its own.
    """
    script_body = "\n".join(script_lines if script_lines is not None else ["const ready = true;"])
    first = f' data-src="{pointers[0]}"' if pointers else ""
    more = "".join(f'<p data-src="{p}">Pointer {i}.</p>\n' for i, p in enumerate(pointers[1:], 1))
    fig = (
        '<figure class="figure">\n'
        f"{inline_svg}"
        f"<figcaption>{caption}</figcaption>\n"
        "</figure>\n"
    ) if figure else ""
    return (
        "<!doctype html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>Sample Workflow</title>\n"
        "<style>\n"
        ":root {\n"
        "  --bg: #f3f5f7;\n"
        "  --ink: #15202b;\n"
        "}\n"
        "@media (prefers-color-scheme: dark) {\n"
        '  :root:not([data-theme="light"]) {\n'
        "    --bg: #0f151b;\n"
        "    --ink: #e4eaf0;\n"
        "  }\n"
        "}\n"
        ':root[data-theme="dark"] {\n'
        "  --bg: #0f151b;\n"
        "  --ink: #e4eaf0;\n"
        "}\n"
        "body { background: var(--bg); color: var(--ink); }\n"
        f"{css_extra}"
        "</style>\n"
        "</head>\n"
        "<body>\n"
        "<main>\n"
        '<h1 id="sample-workflow">Sample Workflow</h1>\n'
        '<p><a href="#step-one">Jump to step one</a></p>\n'
        f'<section id="step-one"{first}>\n'
        "<h2>Step One</h2>\n"
        f"{fig}"
        f"{more}"
        f"{body_extra}\n"
        "</section>\n"
        "</main>\n"
        "<script>\n"
        f"{script_body}\n"
        "</script>\n"
        "</body>\n"
        "</html>\n"
    )


def run_fixture(
    *,
    body_extra: str = "",
    css_extra: str = "",
    script_lines: list[str] | None = None,
    inline_svg: str = SAMPLE_SVG_INLINE,
    caption: str = "Sample caption.",
    figure: bool = True,
    pointers: tuple[str, ...] = SAMPLE_POINTERS,
    reference: dict[str, str] | None = None,
    extra_diagrams: dict[str, str] | None = None,
    readme_text: str | None = None,
    workflow_md: str | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run maintainer/check_page.py inside a self-contained temporary repo.

    The repo holds `docs/reference/` (SAMPLE_REFERENCE by default) and no `WORKFLOW.md`,
    unless `workflow_md` plants one.
    """
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        maint = root / "maintainer"
        diagrams = root / "diagrams"
        docs = root / "docs" / "reference"
        maint.mkdir()
        diagrams.mkdir()
        docs.mkdir(parents=True)

        script_copy = maint / "check_page.py"
        shutil.copy2(CHECK_PAGE, script_copy)

        for name, content in (SAMPLE_REFERENCE if reference is None else reference).items():
            (docs / name).write_text(content, encoding="utf-8")
        if workflow_md is not None:
            (root / "WORKFLOW.md").write_text(workflow_md, encoding="utf-8")
        (diagrams / "sample.svg").write_text(SAMPLE_SVG_FILE, encoding="utf-8")
        for name, content in (extra_diagrams or {}).items():
            (diagrams / name).write_text(content, encoding="utf-8")
        if readme_text is not None:
            (root / "README.md").write_text(readme_text, encoding="utf-8")

        html = build_html(
            body_extra=body_extra,
            css_extra=css_extra,
            script_lines=script_lines,
            inline_svg=inline_svg,
            caption=caption,
            figure=figure,
            pointers=pointers,
        )
        (root / "workflow.html").write_text(html, encoding="utf-8")

        return subprocess.run(
            [sys.executable, "-I", str(script_copy)],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )


def problem_lines(output: str) -> list[str]:
    """The FAIL lines of check_page.py and the detail lines under them."""
    out, in_fail = [], False
    for line in output.splitlines():
        if line.startswith("FAIL"):
            in_fail = True
            out.append(line)
        elif line.startswith("      -") and in_fail:
            out.append(line)
        else:
            in_fail = False
    return out


class TestCheckPageInteractiveDisclosure(unittest.TestCase):
    """Scenarios for <details>/<summary> and popovertarget validation."""

    def test_valid_interactive_page_passes(self):
        body = (
            '<button type="button" popovertarget="tip-1">Slice</button>\n'
            '<div id="tip-1" popover>A thin working piece of a change.</div>\n'
            "<details>\n"
            "  <summary>Optional note</summary>\n"
            "  <p>Extra detail folded at rest.</p>\n"
            "</details>\n"
            "<details>\n"
            "  <summary>Outer branch</summary>\n"
            "  <details>\n"
            "    <summary>Inner note</summary>\n"
            "    <p>Nested note body.</p>\n"
            "  </details>\n"
            "</details>\n"
        )
        res = run_fixture(body_extra=body)
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("ALL PASS", res.stdout)

    def test_details_without_summary_fails(self):
        body = (
            "<details><summary>Valid block</summary><p>Has summary.</p></details>\n"
            "<details><p>No summary child here.</p></details>\n"
        )
        res = run_fixture(body_extra=body)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout)
        self.assertNotIn("FAIL  no details element", res.stdout)
        self.assertIn("summary", res.stdout.lower())

    def test_nested_details_outer_without_summary_fails(self):
        body = (
            "<details>\n"
            "  <details><summary>Inner only</summary><p>Nested body.</p></details>\n"
            "</details>\n"
        )
        res = run_fixture(body_extra=body)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout)
        self.assertNotIn("FAIL  no details element", res.stdout)
        self.assertIn("summary", res.stdout.lower())

    def test_popovertarget_missing_id_fails(self):
        body = '<button type="button" popovertarget="tip-missing">Missing target</button>\n'
        res = run_fixture(body_extra=body)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout)
        self.assertIn("popover", res.stdout.lower())

    def test_popovertarget_without_popover_attribute_fails(self):
        body = (
            '<button type="button" popovertarget="plain-box">Not a popover</button>\n'
            '<div id="plain-box">Plain element without popover attribute.</div>\n'
        )
        res = run_fixture(body_extra=body)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout)
        self.assertIn("popover", res.stdout.lower())


class CheckPageFixtureCase(unittest.TestCase):
    def assertFailMentions(self, res: subprocess.CompletedProcess[str], text: str) -> None:
        """check_page.py exits non-zero, and a FAIL line or a detail under it names `text`."""
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        lines = problem_lines(res.stdout)
        self.assertTrue(
            any(text in line for line in lines),
            "no FAIL line or detail names %r; problem lines:\n%s\n--- output:\n%s"
            % (text, "\n".join(lines), res.stdout + res.stderr),
        )


class TestCheckPageReadsReferenceDocuments(CheckPageFixtureCase):
    """Scenarios of the requirement: Page pointers name reference documents."""

    def test_valid_page_passes_on_a_repo_without_workflow_md(self):
        """Done when: check_page.py reads docs/reference/ (the repo has no WORKFLOW.md)."""
        res = run_fixture()
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("ALL PASS", res.stdout)

    def test_a_workflow_md_beside_the_reference_documents_is_not_read(self):
        """Done when: check_page.py no longer reads WORKFLOW.md."""
        stale = (
            "# Stale workflow\n\n## Step 1: Explore\n\n"
            "![Ghost.](diagrams/ghost.svg)\n\n*Figure:* Ghost caption.\n"
        )
        res = run_fixture(workflow_md=stale)
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("ALL PASS", res.stdout)

    def test_pointer_to_a_missing_heading_fails(self):
        """Scenario: A pointer to a missing heading fails check_page.py."""
        res = run_fixture(pointers=SAMPLE_POINTERS + ("build#no-such-heading",))
        self.assertFailMentions(res, "build#no-such-heading")

    def test_pointer_to_a_missing_document_fails(self):
        """Scenario: A pointer to a missing document fails check_page.py."""
        res = run_fixture(pointers=SAMPLE_POINTERS + ("no-such-document#intake",))
        self.assertFailMentions(res, "no-such-document#intake")

    def test_pointer_without_a_document_fails(self):
        """Scenario: A pointer without a document fails check_page.py.

        `the-grill` is the anchor of a heading of build.md, so only the missing document
        makes the pointer wrong.
        """
        res = run_fixture(pointers=SAMPLE_POINTERS + ("the-grill",))
        self.assertFailMentions(res, "the-grill")

    def test_reference_document_that_no_pointer_names_fails(self):
        """Scenario: A reference document that no pointer names fails check_page.py."""
        res = run_fixture(pointers=("build#stage-1-intake",))
        self.assertFailMentions(res, "setup")


class TestCheckPageDiagramParity(CheckPageFixtureCase):
    """Scenarios of the requirement: Page checker scopes inline SVG parity to reference
    document figures."""

    def test_standalone_readme_overview_svg_does_not_fail_check_10(self):
        """Scenario: Standalone README overview SVG does not fail Check 10."""
        res = run_fixture(
            extra_diagrams={"the-path-overview.svg": OVERVIEW_SVG_FILE},
            readme_text="# Project\n\n![Overview](diagrams/the-path-overview.svg)\n",
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("PASS  inline figures", res.stdout)
        self.assertIn("ALL PASS", res.stdout)

    def test_out_of_sync_inline_svg_fails_check_10(self):
        """Scenario: Out-of-sync inline SVG fails Check 10."""
        drifted_svg = SAMPLE_SVG_INLINE.replace('width="100"', 'width="99"')
        res = run_fixture(inline_svg=drifted_svg)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout)
        self.assertIn("FAIL  inline figures", res.stdout)
        self.assertIn("sample", res.stdout)

    def test_figure_of_a_reference_document_that_the_page_lacks_fails_check_10(self):
        """Scenario: A figure of a reference document that the page lacks fails Check 10."""
        res = run_fixture(figure=False)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("FAIL  inline figures", res.stdout)
        self.assertFailMentions(res, "sample")

    def test_caption_that_differs_by_one_word_fails(self):
        """Scenario: A caption that differs from the reference document fails check_page.py."""
        res = run_fixture(caption="Simple caption.")
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        fails = [line for line in res.stdout.splitlines() if line.startswith("FAIL")]
        self.assertTrue(
            any("caption" in line.lower() for line in fails),
            "no FAIL line of the caption check; output:\n%s" % (res.stdout + res.stderr),
        )


class TestCheckPageScriptCapAndGuardrails(unittest.TestCase):
    """Script line cap (< 120) and preserved page-checker guardrails."""

    def test_script_under_120_lines_passes(self):
        lines = [f"const line_{i} = {i};" for i in range(119)]
        res = run_fixture(script_lines=lines)
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("ALL PASS", res.stdout)

    def test_script_at_120_lines_fails(self):
        lines = [f"const line_{i} = {i};" for i in range(120)]
        res = run_fixture(script_lines=lines)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout)
        self.assertIn("script", res.stdout.lower())

    def test_word_limit_over_4900_fails(self):
        extra = "<p>" + " ".join(["word"] * 4950) + "</p>"
        res = run_fixture(body_extra=extra)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout)
        self.assertIn("FAIL  words outside SVG", res.stdout)

    def test_colour_outside_token_blocks_fails(self):
        res = run_fixture(css_extra=".bad { color: #ff0000; }\n")
        self.assertNotEqual(res.returncode, 0, msg=res.stdout)
        self.assertIn("FAIL  no colour outside the token blocks", res.stdout)

    def test_em_dash_fails(self):
        res = run_fixture(body_extra="<p>Avoid em\u2014dashes.</p>")
        self.assertNotEqual(res.returncode, 0, msg=res.stdout)
        self.assertIn("FAIL  no em-dash or en-dash", res.stdout)

    def test_private_word_leak_fails(self):
        res = run_fixture(body_extra="<p>Path /home/alice/repo leaked.</p>")
        self.assertNotEqual(res.returncode, 0, msg=res.stdout)
        self.assertIn("FAIL  no private word", res.stdout)

    def test_script_network_call_fails(self):
        res = run_fixture(script_lines=['fetch("https://example.invalid");'])
        self.assertNotEqual(res.returncode, 0, msg=res.stdout)
        self.assertIn("fetch(", res.stdout)

    def test_script_storage_call_fails(self):
        res = run_fixture(script_lines=['localStorage.getItem("theme");'])
        self.assertNotEqual(res.returncode, 0, msg=res.stdout)
        self.assertIn("localStorage", res.stdout)


def github_anchor(title: str) -> str:
    """GitHub's anchor of a heading: lower case, spaces to hyphens, other punctuation dropped."""
    return re.sub(r"[^\w-]", "", title.strip().lower().replace(" ", "-"))


def heading_anchors(text: str) -> set[str]:
    """The anchors of the headings of a Markdown text, outside code fences, with GitHub's
    `-1`, `-2` suffixes for repeated headings."""
    out, seen, fence = set(), {}, False
    for line in text.splitlines():
        if line.startswith("```"):
            fence = not fence
            continue
        m = None if fence else re.match(r"^#{1,6} (.+?)\s*$", line)
        if not m:
            continue
        a = github_anchor(m.group(1))
        if a in seen:
            seen[a] += 1
            a = f"{a}-{seen[a]}"
        else:
            seen[a] = 0
        out.add(a)
    return out


class PageScan(HTMLParser):
    """The ids and the data-src pointers of a page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.pointers: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.append(a["id"])
        if "data-src" in a:
            self.pointers.extend((a["data-src"] or "").split())

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def scan_real_page() -> PageScan:
    scan = PageScan()
    scan.feed(WORKFLOW_HTML.read_text(encoding="utf-8"))
    scan.close()
    return scan


def reference_anchors() -> dict[str, set[str]]:
    """Each reference document by its file name without `.md`, with its heading anchors."""
    return {
        path.stem: heading_anchors(path.read_text(encoding="utf-8"))
        for path in sorted(REFERENCE_DIR.glob("*.md"))
    }


def map_rows(text: str) -> list[list[str]]:
    """The body rows of the Markdown tables of a file, as lists of cells."""
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
            continue
        rows.append(cells)
    return rows


def run_real_check_page() -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-I", str(CHECK_PAGE)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


class TestRealRepoAndMaintainerReadme(unittest.TestCase):
    """Real repo page check and maintainer/README.md documentation check."""

    def test_real_page_passes_with_pointers_into_the_reference_documents(self):
        """Scenario: The real page passes with pointers into the reference documents."""
        res = run_real_check_page()
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("ALL PASS", res.stdout)

        docs = reference_anchors()
        self.assertEqual(sorted(docs), sorted(NINE_DOCUMENTS))
        pointers = scan_real_page().pointers
        self.assertTrue(pointers, "workflow.html has no data-src")
        wrong = []
        for pointer in sorted(set(pointers)):
            document, sep, anchor = pointer.partition("#")
            if not sep or document not in docs or anchor not in docs[document]:
                wrong.append(pointer)
        self.assertEqual(wrong, [], "pointers that name no reference document and heading in it")
        named = {p.partition("#")[0] for p in pointers}
        self.assertEqual(sorted(set(NINE_DOCUMENTS) - named), [],
                         "reference documents that no pointer names")

    def test_page_keeps_the_ids_of_the_old_anchors(self):
        """Guard for Done when "the page keeps its ids": the 58 ids that the page held for the
        old WORKFLOW.md anchors stay, each once."""
        ids = scan_real_page().ids
        problems = [f"{a}: {ids.count(a)} times" for a in OLD_ANCHORS if ids.count(a) != 1]
        self.assertEqual(problems, [])

    def test_anchor_map_moves_each_old_anchor_to_a_reference_heading(self):
        """Done when: maintainer/designs/workflow-md-anchors.md holds the map of the old
        anchors, one row per old anchor with the document and anchor that hold its text now."""
        self.assertTrue(ANCHOR_MAP.is_file(), f"{ANCHOR_MAP.relative_to(REPO_ROOT)} is absent")
        docs = reference_anchors()
        target = re.compile(r"\b([A-Za-z][\w-]*?)(?:\.md)?#([\w-]+)")
        found: dict[str, list[str]] = {}
        for cells in map_rows(ANCHOR_MAP.read_text(encoding="utf-8")):
            old = re.sub(r"^(?:WORKFLOW\.md)?#", "", cells[0].strip("`").strip())
            if old not in OLD_ANCHORS:
                continue
            rest = " ".join(cells[1:])
            hits = [m for m in target.finditer(rest) if m.group(1) in docs]
            found.setdefault(old, []).extend(f"{m.group(1)}#{m.group(2)}" for m in hits)
        missing = [a for a in OLD_ANCHORS if a not in found]
        self.assertEqual(missing, [], "old anchors without a row in the map")
        unresolved = []
        for old, targets in found.items():
            if not targets or not any(t.partition("#")[2] in docs[t.partition("#")[0]]
                                      for t in targets):
                unresolved.append(f"{old} -> {targets}")
        self.assertEqual(unresolved, [], "rows whose new place is no heading of a reference document")

    def test_maintainer_readme_documents_updated_checks_and_unittest(self):
        text = MAINTAINER_README.read_text(encoding="utf-8")
        self.assertIn("python3 -m unittest", text)
        self.assertIn("details", text.lower())
        self.assertIn("popover", text.lower())


if __name__ == "__main__":
    unittest.main()
