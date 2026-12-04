"""Tests for maintainer/check_page.py against synthetic fixtures and the real repo tree."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_PAGE = REPO_ROOT / "maintainer" / "check_page.py"
MAINTAINER_README = REPO_ROOT / "maintainer" / "README.md"

SAMPLE_WORKFLOW_MD = """\
# Sample Workflow

Intro text for the fixture workflow.

## Step One

![Sample diagram.](diagrams/sample.svg)

*Figure:* Sample caption.
"""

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
) -> str:
    """Build a minimal valid workflow.html fixture document."""
    script_body = "\n".join(script_lines if script_lines is not None else ["const ready = true;"])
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
        '<section id="step-one" data-src="step-one">\n'
        "<h2>Step One</h2>\n"
        '<figure class="figure">\n'
        f"{inline_svg}"
        "<figcaption>Sample caption.</figcaption>\n"
        "</figure>\n"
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
    extra_diagrams: dict[str, str] | None = None,
    readme_text: str | None = None,
    workflow_md: str = SAMPLE_WORKFLOW_MD,
) -> subprocess.CompletedProcess[str]:
    """Run maintainer/check_page.py inside a self-contained temporary repo."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        maint = root / "maintainer"
        diagrams = root / "diagrams"
        maint.mkdir()
        diagrams.mkdir()

        script_copy = maint / "check_page.py"
        shutil.copy2(CHECK_PAGE, script_copy)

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
        )
        (root / "workflow.html").write_text(html, encoding="utf-8")

        return subprocess.run(
            [sys.executable, "-I", str(script_copy)],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )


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


class TestCheckPageDiagramParity(unittest.TestCase):
    """Scenarios for Check 10 scoping to WORKFLOW.md figures."""

    def test_standalone_readme_overview_svg_does_not_fail_check_10(self):
        res = run_fixture(
            extra_diagrams={"the-path-overview.svg": OVERVIEW_SVG_FILE},
            readme_text="# Project\n\n![Overview](diagrams/the-path-overview.svg)\n",
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("ALL PASS", res.stdout)

    def test_out_of_sync_workflow_inline_svg_fails_check_10(self):
        drifted_svg = SAMPLE_SVG_INLINE.replace('width="100"', 'width="99"')
        res = run_fixture(inline_svg=drifted_svg)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout)
        self.assertIn("FAIL  inline figures", res.stdout)
        self.assertIn("sample", res.stdout)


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


class TestRealRepoAndMaintainerReadme(unittest.TestCase):
    """Real repo page check and maintainer/README.md documentation check."""

    def test_real_repo_workflow_html_passes_check_page(self):
        res = subprocess.run(
            [sys.executable, "-I", str(CHECK_PAGE)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("ALL PASS", res.stdout)

    def test_maintainer_readme_documents_updated_checks_and_unittest(self):
        text = MAINTAINER_README.read_text(encoding="utf-8")
        self.assertIn("python3 -m unittest", text)
        self.assertIn("details", text.lower())
        self.assertIn("popover", text.lower())


if __name__ == "__main__":
    unittest.main()
