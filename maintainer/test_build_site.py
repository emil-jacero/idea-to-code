"""Tests for the site build, `maintainer/build_site.py` (change docs-site, slice S1).

Every test runs the build as a subprocess (`--tree <tree> --out <folder>`) and reads the files it
writes. A small fixture tree is written to a scratch folder; one test class builds the repo tree.
Expected values come from `openspec/specs/docs-site/spec.md`, with the 12 pages of the change
merge-explore-propose (`openspec/changes/merge-explore-propose/specs/docs-site/spec.md`).

The build needs the package `markdown-it-py`. When it cannot be imported, this module prints one
SKIP line and its tests skip. When the environment variable `CI` is set, they fail instead.
"""

import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "maintainer" / "build_site.py"

try:
    import markdown_it  # noqa: F401
    HAVE_PACKAGE = True
except ImportError:
    HAVE_PACKAGE = False
    if not os.environ.get("CI"):
        print("SKIP maintainer/test_build_site.py: markdown_it is not installed "
              "(install maintainer/requirements-site.txt)")

PAGES = (["README.md"]
         + ["docs/reference/%s.md" % n for n in
            "README idea build verify ship other-roads optional-parts setup".split()]
         + ["examples/project-rules.md", "examples/verify.md", "profiles/TEMPLATE.md"])

# The reference documents of the retired phases (merge-explore-propose): no page of the site.
RETIRED_PAGES = ("docs/reference/explore.md", "docs/reference/propose.md",
                 "docs/reference/pull-request-and-archive.md")

REPO = "https://example.test/owner/kit"  # the `repository` of the fixture manifest


class NeedsPackage(unittest.TestCase):
    """Base class: skip without the package, fail with it missing under CI."""

    @classmethod
    def setUpClass(cls):
        if not HAVE_PACKAGE:
            if os.environ.get("CI"):
                raise AssertionError("markdown_it is missing under CI: install "
                                     "`python3 -m pip install --require-hashes -r maintainer/requirements-site.txt`")
            raise unittest.SkipTest("markdown_it is not installed")


def write(tree, rel, text):
    path = Path(tree) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


FIXTURE_FONT = "https://fonts.example.test/css2?family=Fixture+Sans&display=swap"
FIXTURE_LIGHT = {"--bg": "#fafafa", "--ink": "#111111"}
FIXTURE_DARK = {"--bg": "#101820", "--ink": "#eeeeee"}


def walkthrough(light=None, dark=None, font=FIXTURE_FONT):
    """A small `workflow.html`: a font link and the light and dark token blocks of the real page
    (`:root`, and `:root:not([data-theme="light"])` inside the dark-mode media block)."""
    block = lambda tokens: "".join("  %s: %s;\n" % kv for kv in tokens.items())
    return (
        '<!DOCTYPE html><html><head><title>Walk</title>\n'
        '<link rel="stylesheet" href="%s">\n<style>\n' % font
        + ':root {\n' + block(light or FIXTURE_LIGHT) + '}\n'
        + '@media (prefers-color-scheme: dark) {\n  :root:not([data-theme="light"]) {\n'
        + block(dark or FIXTURE_DARK) + '  }\n}\n'
        '</style></head><body>\n'
        '<section data-screen id="start"><h1>Start screen</h1>\n'
        '<a href="docs/reference/README.md">Reference</a>\n'
        '<a href="README.md#set-up">Set up</a></section>\n'
        '<section data-screen id="idea"><h1>Idea screen</h1></section>\n'
        '</body></html>\n')


def fixture_tree(tree, overrides=None):
    """Write a small tree: the 12 pages, a walkthrough, a diagram, a skill file and a manifest."""
    files = {
        ".claude-plugin/plugin.json": '{"name": "kit", "repository": "%s", "version": "0.0.1"}\n' % REPO,
        "workflow.html": walkthrough(),
        "diagrams/flow.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"></svg>\n',
        "skills/slice-build/CHECKS.md": "# Checks\n\n## Fresh base\n",
        "README.md": "# Kit\n\n## Set up\n\nSet up text.\n",
        "docs/reference/README.md": "# Reference\n\nSee [stage 3](build.md#stage-3-tests-first).\n",
        "docs/reference/idea.md": "# Phase 1: `idea` the *change*\n\n## Later heading\n",
        "docs/reference/ship.md": (
            "# Ship\n\n> [!IMPORTANT]\n> Ask the owner first.\n\nPlain http://plain.example/x address.\n"),
        "docs/reference/build.md": (
            "# Build\n\n## Stage 3: Tests first\n\n## Notes\n\ntext\n\n## Notes\n\nmore\n\n"
            "See [checks](../../skills/slice-build/CHECKS.md#fresh-base) "
            "and ![flow](../../diagrams/flow.svg) and [walk](../../workflow.html).\n"),
        "profiles/TEMPLATE.md": "# Template\n\nSee [idea](%s/blob/main/docs/reference/idea.md).\n" % REPO,
    }
    for name in PAGES:
        files.setdefault(name, "# %s\n" % name)
    files.update(overrides or {})
    for rel, text in files.items():
        write(tree, rel, text)


def run_build(out, tree=None):
    cmd = [sys.executable, str(BUILD)]
    if tree is not None:
        cmd += ["--tree", str(tree)]
    cmd += ["--out", str(out)]
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=300)


def hrefs(html):
    return re.findall(r'(?:href|src)="([^"]*)"', html)


def read(out, rel):
    return (Path(out) / rel).read_text(encoding="utf-8")


class FixtureBuildCase(NeedsPackage):
    """Builds the fixture tree once for the class."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.scratch = tempfile.mkdtemp()
        cls.tree = Path(cls.scratch) / "tree"
        cls.out = Path(cls.scratch) / "site"
        fixture_tree(cls.tree)
        cls.before = read(cls.tree, "profiles/TEMPLATE.md")
        cls.result = run_build(cls.out, cls.tree)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.scratch, ignore_errors=True)

    def built(self):
        self.assertEqual(self.result.returncode, 0,
                         "build failed:\n%s%s" % (self.result.stdout, self.result.stderr))


def resolve(page, link):
    """The site path that `link`, found on `page` (a path of the site), points to; `#anchor` kept."""
    path, _, anchor = link.partition("#")
    target = posixpath.normpath(posixpath.join(posixpath.dirname(page), path)) if path else page
    if path.endswith("/") or target == ".":
        target = posixpath.join(target, "index.html").lstrip("./") if target != "." else "index.html"
    return target + ("#" + anchor if anchor else "")


TOP_BAR = ["index.html", "docs/reference/README.html", "README.html#set-up"]


def top_bar_targets(html, page):
    """Resolved targets of the links before the page body: the top bar sits before `<main>`."""
    head = html.split("<main", 1)[0]
    found = re.findall(r'<a\b[^>]*\bhref="([^"]*)"', head)
    return [resolve(page, link) for link in found]


def page_title(html):
    match = re.search(r"<title>(.*?)</title>", html, re.S)
    return match.group(1).strip() if match else None


def stylesheet_links(html):
    return [l for l in re.findall(r'<link\b[^>]*\brel="stylesheet"[^>]*\bhref="([^"]*)"', html)
            if not l.startswith("http")]


def token_blocks(css):
    """(light, dark): the token declarations of the `:root` block and of the dark-mode media block."""
    decl = lambda text: {n: re.sub(r"\s+", " ", v.strip())
                         for n, v in re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", text)}
    light = re.search(r":root\s*\{([^}]*)\}", css)
    dark = re.search(r"prefers-color-scheme:\s*dark\)\s*\{\s*:root[^{]*\{([^}]*)\}", css)
    return (decl(light.group(1)) if light else {}), (decl(dark.group(1)) if dark else {})


def first_heading(source):
    return next(l[2:].strip() for l in source.splitlines() if l.startswith("# "))


class FixtureFrame(FixtureBuildCase):
    def test_every_page_carries_the_top_bar_in_order(self):
        """Scenario: A page carries the top bar (fixture, all 12 pages)."""
        self.built()
        for name in PAGES:
            page = name[:-3] + ".html"
            self.assertEqual(top_bar_targets(read(self.out, page), page), TOP_BAR, page)

    def test_title_is_the_text_of_the_first_heading(self):
        """Scenario: A page carries the top bar: its title is the first heading."""
        self.built()
        self.assertEqual(page_title(read(self.out, "docs/reference/build.html")), "Build")
        self.assertEqual(page_title(read(self.out, "docs/reference/README.html")), "Reference")

    def test_title_is_the_text_not_the_markup_of_the_heading(self):
        """Scenario: A page carries the top bar: title is text of the first heading, not a later one."""
        self.built()
        self.assertEqual(page_title(read(self.out, "docs/reference/idea.html")),
                         "Phase 1: idea the change")

    def test_every_page_loads_the_font_link_of_the_walkthrough(self):
        """Requirement: One stylesheet follows the walkthrough: the pages load its fonts."""
        self.built()
        for name in PAGES:
            html = read(self.out, name[:-3] + ".html")
            self.assertRegex(html, r'<link\b[^>]*\bhref="%s"' % re.escape(FIXTURE_FONT), name)

    def test_every_page_links_the_one_shared_stylesheet(self):
        """Guard for The stylesheet follows the walkthrough: each page links the one site.css."""
        self.built()
        for name in PAGES:
            page = name[:-3] + ".html"
            links = stylesheet_links(read(self.out, page))
            self.assertEqual([resolve(page, l) for l in links], ["site.css"], page)

    def test_site_css_holds_the_light_and_dark_tokens(self):
        """Scenario: The stylesheet follows the walkthrough (fixture walkthrough)."""
        self.built()
        light, dark = token_blocks(read(self.out, "site.css"))
        self.assertEqual({k: light.get(k) for k in FIXTURE_LIGHT}, FIXTURE_LIGHT)
        self.assertEqual({k: dark.get(k) for k in FIXTURE_DARK}, FIXTURE_DARK)


class TokenFollowsWalkthrough(NeedsPackage):
    def test_changed_token_value_reaches_the_stylesheet(self):
        """Scenario: The stylesheet follows the walkthrough (a token with a new value, plus a new token)."""
        light = {"--bg": "#abcdef", "--ink": "#123456", "--brand-new": "#0a0b0c"}
        dark = {"--bg": "#fedcba", "--ink": "#654321", "--brand-new": "#c0b0a0"}
        with tempfile.TemporaryDirectory() as scratch:
            tree, out = Path(scratch) / "tree", Path(scratch) / "site"
            fixture_tree(tree, {"workflow.html": walkthrough(light, dark)})
            result = run_build(out, tree)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            css = read(out, "site.css")
        got_light, got_dark = token_blocks(css)
        self.assertEqual({k: got_light.get(k) for k in light}, light)
        self.assertEqual({k: got_dark.get(k) for k in dark}, dark)
        for old in list(FIXTURE_LIGHT.values()) + list(FIXTURE_DARK.values()):
            self.assertNotIn(old, css)


class FixtureLinks(FixtureBuildCase):
    def test_link_between_reference_documents(self):
        """Scenario: A link between reference documents."""
        self.built()
        self.assertIn("build.html#stage-3-tests-first", hrefs(read(self.out, "docs/reference/README.html")))

    def test_template_github_link_stays_on_the_site(self):
        """Scenario: The template's GitHub links stay on the site."""
        self.built()
        links = hrefs(read(self.out, "profiles/TEMPLATE.html"))
        self.assertIn("../docs/reference/idea.html", links)
        self.assertFalse([l for l in links if "blob/main/docs/reference/idea" in l], links)

    def test_template_source_is_unchanged(self):
        """Guard for The template's GitHub links stay on the site: the source file is not touched."""
        self.assertEqual(read(self.tree, "profiles/TEMPLATE.md"), self.before)

    def test_link_into_a_skill_goes_to_github(self):
        """Scenario: A link into a skill."""
        self.built()
        self.assertIn(REPO + "/blob/main/skills/slice-build/CHECKS.md#fresh-base",
                      hrefs(read(self.out, "docs/reference/build.html")))

    def test_svg_link_stays_relative(self):
        """Requirement: a relative link to a diagram stays relative."""
        self.built()
        self.assertIn("../../diagrams/flow.svg", hrefs(read(self.out, "docs/reference/build.html")))

    def test_link_to_workflow_points_to_the_site_root(self):
        """Requirement: a link to workflow.html points to the site root (index.html)."""
        self.built()
        links = hrefs(read(self.out, "docs/reference/build.html"))
        self.assertFalse([l for l in links if "workflow.html" in l], links)
        self.assertTrue([l for l in links if re.fullmatch(r"(\.\./)+(index\.html)?", l)], links)

    def test_walkthrough_links_use_pages(self):
        """Scenario: The walkthrough links to the rendered reference (fixture walkthrough)."""
        self.built()
        links = hrefs(read(self.out, "index.html"))
        self.assertIn("docs/reference/README.html", links)
        self.assertIn("README.html#set-up", links)
        self.assertFalse([l for l in links if re.search(r"\.md(#|$)", l)], links)


class FixtureRendering(FixtureBuildCase):
    def test_root_is_the_walkthrough(self):
        """Scenario: The root serves the walkthrough (fixture walkthrough)."""
        self.built()
        index = read(self.out, "index.html")
        self.assertIn("Start screen", index)
        self.assertIn("Idea screen", index)
        self.assertEqual(index.count("data-screen"), 2)

    def test_alert_renders_as_callout(self):
        """Scenario: An alert renders as a callout."""
        self.built()
        html = read(self.out, "docs/reference/ship.html")
        self.assertRegex(html, r'class="[^"]*markdown-alert-important[^"]*"')
        self.assertRegex(html, r">\s*Important\s*<")
        self.assertIn("Ask the owner first.", html)
        self.assertNotIn("[!IMPORTANT]", html)

    def test_headings_match_github_ids(self):
        """Scenario: Heading ids match GitHub."""
        self.built()
        html = read(self.out, "docs/reference/build.html")
        self.assertRegex(html, r'<h2[^>]*\bid="stage-3-tests-first"[^>]*>\s*Stage 3: Tests first')
        self.assertRegex(html, r'<h2[^>]*\bid="notes"[^>]*>\s*Notes')
        self.assertRegex(html, r'<h2[^>]*\bid="notes-1"[^>]*>\s*Notes')

    def test_plain_web_address_stays_plain_text(self):
        """Requirement: a web address in plain text stays plain text."""
        self.built()
        html = read(self.out, "docs/reference/ship.html")
        self.assertIn("http://plain.example/x", html)
        self.assertNotIn('href="http://plain.example/x"', html)

    def test_fixture_site_holds_pages_svg_stylesheet_and_no_skill(self):
        """Scenarios: The real tree builds into the site, A skill file gets no page (on the fixture)."""
        self.built()
        for name in PAGES:
            self.assertTrue((self.out / (name[:-3] + ".html")).is_file(), name)
        self.assertTrue((self.out / "diagrams/flow.svg").is_file())
        self.assertTrue((self.out / "site.css").is_file())
        self.assertFalse((self.out / "skills").exists())
        self.assertFalse(list(self.out.rglob("*.md")))


class RetiredPhaseDocuments(NeedsPackage):
    def test_a_document_of_a_retired_phase_gets_no_page(self):
        """Requirement: The site holds the reader documents (no page for any other Markdown
        file): a tree that still holds the documents of the retired phases builds 12 pages and
        no page for them."""
        with tempfile.TemporaryDirectory() as scratch:
            tree, out = Path(scratch) / "tree", Path(scratch) / "site"
            fixture_tree(tree, {name: "# Retired %s\n" % name for name in RETIRED_PAGES})
            result = run_build(out, tree)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            for name in RETIRED_PAGES:
                self.assertFalse((out / (name[:-3] + ".html")).exists(), name)
            pages = sorted(p.relative_to(out).as_posix() for p in out.rglob("*.html"))
        self.assertEqual(pages, sorted(["index.html"] + [n[:-3] + ".html" for n in PAGES]))


class BrokenAnchor(NeedsPackage):
    def test_link_to_missing_heading_fails_the_build(self):
        """Scenario: A link to a missing heading fails the build."""
        with tempfile.TemporaryDirectory() as scratch:
            tree, out = Path(scratch) / "tree", Path(scratch) / "site"
            fixture_tree(tree, {"docs/reference/README.md":
                                "# Reference\n\nSee [bad](build.md#no-such-heading).\n"})
            result = run_build(out, tree)
        output = result.stdout + result.stderr
        self.assertNotEqual(result.returncode, 0, output)
        self.assertIn("docs/reference/README.html", output)
        self.assertRegex(output, r"build\.html#no-such-heading|build\.md#no-such-heading")
        self.assertNotIn("not implemented", output.lower())


class RepoTree(NeedsPackage):
    """Builds the repo tree once into a scratch folder."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.scratch = tempfile.mkdtemp()
        cls.out = Path(cls.scratch) / "site"
        cls.status_before = cls.status()
        cls.result = run_build(cls.out)
        cls.status_after = cls.status()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.scratch, ignore_errors=True)

    @staticmethod
    def status():
        return subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True,
                              text=True).stdout

    def built(self):
        self.assertEqual(self.result.returncode, 0,
                         "build failed:\n%s%s" % (self.result.stdout, self.result.stderr))

    def test_build_exits_zero(self):
        """Done when: the build exits 0 on the repo tree."""
        self.built()

    def test_root_serves_the_walkthrough(self):
        """Scenario: The root serves the walkthrough."""
        self.built()
        index = read(self.out, "index.html")
        screens = len(re.findall(r"<section[^>]*\bdata-screen", (ROOT / "workflow.html").read_text()))
        self.assertGreater(screens, 0)
        self.assertEqual(len(re.findall(r"<section[^>]*\bdata-screen", index)), screens)

    def test_repo_is_unchanged_by_the_build(self):
        """Guard for The root serves the walkthrough: git status is the same after the build."""
        self.built()
        self.assertEqual(self.status_after, self.status_before)

    def test_site_holds_12_pages_svgs_and_stylesheet(self):
        """Scenario: The real tree builds into the site (12 pages)."""
        self.built()
        self.assertEqual(len(PAGES), 12)
        for name in PAGES:
            self.assertTrue((self.out / (name[:-3] + ".html")).is_file(), name)
        for svg in (ROOT / "diagrams").glob("*.svg"):
            self.assertTrue((self.out / "diagrams" / svg.name).is_file(), svg.name)
        self.assertTrue((self.out / "index.html").is_file())
        self.assertTrue((self.out / "site.css").is_file())
        pages = sorted(str(p.relative_to(self.out)) for p in self.out.rglob("*.html"))
        self.assertEqual(pages, sorted(["index.html"] + [n[:-3] + ".html" for n in PAGES]))

    def test_skill_files_get_no_page(self):
        """Scenario: A skill file gets no page."""
        self.built()
        self.assertFalse((self.out / "skills").exists())
        self.assertEqual(list(self.out.rglob("*.md")), [])

    def test_walkthrough_links_to_the_rendered_reference(self):
        """Scenario: The walkthrough links to the rendered reference."""
        self.built()
        links = hrefs(read(self.out, "index.html"))
        self.assertIn("docs/reference/README.html", links)
        self.assertIn("README.html#set-up", links)
        self.assertEqual([l for l in links if re.search(r"\.md(#|$)", l)], [])

    def test_no_page_links_to_a_markdown_file_on_the_site(self):
        """Scenarios: A link between reference documents, The template's GitHub links (real tree)."""
        self.built()
        bad = {}
        for page in self.out.rglob("*.html"):
            found = [l for l in hrefs(page.read_text(encoding="utf-8"))
                     if re.search(r"\.md(#|$)", l) and not l.startswith("http")]
            if found:
                bad[str(page.relative_to(self.out))] = found
        self.assertEqual(bad, {})

    def test_template_links_stay_on_the_site(self):
        """Scenario: The template's GitHub links stay on the site (real template)."""
        self.built()
        links = hrefs(read(self.out, "profiles/TEMPLATE.html"))
        self.assertEqual([l for l in links if "/blob/main/docs/reference/" in l], [])
        self.assertTrue([l for l in links if l.startswith("../docs/reference/") and ".html" in l], links)

    def test_verify_page_carries_the_top_bar_and_its_title(self):
        """Scenario: A page carries the top bar (docs/reference/verify.html)."""
        self.built()
        html = read(self.out, "docs/reference/verify.html")
        self.assertEqual(top_bar_targets(html, "docs/reference/verify.html"), TOP_BAR)
        self.assertEqual(page_title(html), first_heading((ROOT / "docs/reference/verify.md").read_text()))

    def test_every_page_has_the_bar_and_a_heading_title(self):
        """Scenario: A page carries the top bar (all 12 real pages)."""
        self.built()
        for name in PAGES:
            page = name[:-3] + ".html"
            html = read(self.out, page)
            self.assertEqual(top_bar_targets(html, page), TOP_BAR, page)
            self.assertEqual(page_title(html), first_heading((ROOT / name).read_text()), page)

    def test_pages_load_the_walkthrough_font_and_one_stylesheet(self):
        """Scenario: The stylesheet follows the walkthrough (fonts and shared stylesheet, real tree)."""
        self.built()
        source = (ROOT / "workflow.html").read_text()
        font = re.search(r'<link\b[^>]*\bhref="(https://fonts\.googleapis\.com[^"]*)"', source).group(1)
        for name in PAGES:
            page = name[:-3] + ".html"
            html = read(self.out, page)
            self.assertRegex(html, r'<link\b[^>]*\bhref="%s"' % re.escape(font), page)
            self.assertEqual([resolve(page, l) for l in stylesheet_links(html)], ["site.css"], page)

    def test_site_css_holds_every_token_of_the_walkthrough(self):
        """Scenario: The stylesheet follows the walkthrough (real workflow.html, light and dark)."""
        self.built()
        want_light, want_dark = token_blocks((ROOT / "workflow.html").read_text())
        self.assertGreater(len(want_light), 10)
        self.assertGreater(len(want_dark), 10)
        got_light, got_dark = token_blocks(read(self.out, "site.css"))
        self.assertEqual({k: got_light.get(k) for k in want_light}, want_light)
        self.assertEqual({k: got_dark.get(k) for k in want_dark}, want_dark)


if __name__ == "__main__":
    unittest.main()
