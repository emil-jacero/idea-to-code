"""Tests for the site build, `maintainer/build_site.py` (change docs-site, slice S1).

Every test runs the build as a subprocess (`--tree <tree> --out <folder>`) and reads the files it
writes. A small fixture tree is written to a scratch folder; one test class builds the repo tree.
Expected values come from `openspec/changes/docs-site/specs/docs-site/spec.md`.

The build needs the package `markdown-it-py`. When it cannot be imported, this module prints one
SKIP line and its tests skip. When the environment variable `CI` is set, they fail instead.
"""

import os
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
            "README explore propose build verify pull-request-and-archive other-roads optional-parts setup".split()]
         + ["examples/project-rules.md", "examples/verify.md", "profiles/TEMPLATE.md"])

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


def fixture_tree(tree, overrides=None):
    """Write a small tree: the 13 pages, a walkthrough, a diagram, a skill file and a manifest."""
    files = {
        ".claude-plugin/plugin.json": '{"name": "kit", "repository": "%s", "version": "0.0.1"}\n' % REPO,
        "workflow.html": (
            '<!DOCTYPE html><html><head><title>Walk</title><style>\n'
            ':root {\n  --bg: #fafafa;\n  --ink: #111111;\n}\n'
            '</style></head><body>\n'
            '<section data-screen id="start"><h1>Start screen</h1>\n'
            '<a href="docs/reference/README.md">Reference</a>\n'
            '<a href="README.md#set-up">Set up</a></section>\n'
            '<section data-screen id="explore"><h1>Explore screen</h1></section>\n'
            '</body></html>\n'),
        "diagrams/flow.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"></svg>\n',
        "skills/slice-build/CHECKS.md": "# Checks\n\n## Fresh base\n",
        "README.md": "# Kit\n\n## Set up\n\nSet up text.\n",
        "docs/reference/README.md": "# Reference\n\nSee [stage 3](build.md#stage-3-tests-first).\n",
        "docs/reference/explore.md": (
            "# Explore\n\n> [!IMPORTANT]\n> Ask the owner first.\n\nPlain http://plain.example/x address.\n"),
        "docs/reference/build.md": (
            "# Build\n\n## Stage 3: Tests first\n\n## Notes\n\ntext\n\n## Notes\n\nmore\n\n"
            "See [checks](../../skills/slice-build/CHECKS.md#fresh-base) "
            "and ![flow](../../diagrams/flow.svg) and [walk](../../workflow.html).\n"),
        "profiles/TEMPLATE.md": "# Template\n\nSee [explore](%s/blob/main/docs/reference/explore.md).\n" % REPO,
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


class FixtureLinks(FixtureBuildCase):
    def test_link_between_reference_documents(self):
        """Scenario: A link between reference documents."""
        self.built()
        self.assertIn("build.html#stage-3-tests-first", hrefs(read(self.out, "docs/reference/README.html")))

    def test_template_github_link_stays_on_the_site(self):
        """Scenario: The template's GitHub links stay on the site."""
        self.built()
        links = hrefs(read(self.out, "profiles/TEMPLATE.html"))
        self.assertIn("../docs/reference/explore.html", links)
        self.assertFalse([l for l in links if "blob/main/docs/reference/explore" in l], links)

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
        self.assertIn("Explore screen", index)
        self.assertEqual(index.count("data-screen"), 2)

    def test_alert_renders_as_callout(self):
        """Scenario: An alert renders as a callout."""
        self.built()
        html = read(self.out, "docs/reference/explore.html")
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
        html = read(self.out, "docs/reference/explore.html")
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

    def test_site_holds_13_pages_svgs_and_stylesheet(self):
        """Scenario: The real tree builds into the site."""
        self.built()
        self.assertEqual(len(PAGES), 13)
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


if __name__ == "__main__":
    unittest.main()
