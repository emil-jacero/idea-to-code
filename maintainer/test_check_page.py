"""Tests for maintainer/check_page.py against sample pages and the real repo tree.

The sample pages have the form of the walkthrough (the markup contract of the change
workflow-guide-redesign, with the four phases of merge-explore-propose): screens
`<section data-screen id>` in the order start, idea, build, verify, ship, try-it; in each phase screen a panel `<ol data-panel>` of steps
`<li data-step id="<phase>-<n>">`, one element with `data-owner`, a `<details data-what-if>`
and a `<details data-loop>` with one `<svg>`. Each failing sample differs from the valid one
in the one point its scenario names.
"""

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
REFERENCE_DIR = REPO_ROOT / "docs" / "reference"
ANCHOR_MAP = REPO_ROOT / "maintainer" / "designs" / "workflow-md-anchors.md"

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


# The phases of the walkthrough, in order: (screen id, heading, two step texts, owner note).
PHASES = (
    ("idea", "Idea: settle the idea and write the plan",
     ("The idea: refuse an empty file name, and the grill settles two questions.",
      "proposal.md, spec.md, design.md with two slices, and tasks.md."),
     "What you do: answer the grill, then say yes or no to the plan."),
    ("build", "Build: tests first, then code",
     ("The test writer adds a red test.",
      "The code writer makes it pass, and four commits stand."),
     "What you do: wait, or answer a stop."),
    ("verify", "Verify: check the whole change",
     ("The tests and the checks run.",
      "The code review and the verdict."),
     "What you do: read the verdict."),
    ("ship", "Ship: merge it",
     ("The archive commit, the push, and the draft marked ready for review.",
      "The squash merge on main."),
     "What you do: merge the pull request."),
)

# The screens of the phases that the four replace (design.md, The reference in four phases).
RETIRED_SCREENS = ("explore", "propose", "pull-request-and-archive")

LOOP_SVG = (
    '<svg viewBox="0 0 120 40" role="img" aria-label="The loop of the phase">'
    '<circle cx="10" cy="20" r="4"/><rect x="40" y="10" width="30" height="20"/></svg>'
)

# The popover of the idea screen (scenario: Valid interactive page passes check_page.py).
POPOVER = (
    '<p>Each change is cut into <button type="button" popovertarget="tip-slice">slices</button>.</p>\n'
    '<div id="tip-slice" popover>A thin working piece of a change.</div>\n'
)

# The base tree beside the page: the closing screen links to README.md#set-up and to
# docs/reference/README.md, so both files exist.
BASE_TREE = {
    "README.md": "# Sample kit\n\n## Set up\n\nInstall the plugin.\n",
    "docs/reference/README.md": "# Reference\n\nThe documents of the flow.\n",
}


def step(phase: str, n: int, text: str) -> str:
    return f'<li data-step id="{phase}-{n}">{text}</li>\n'


def panel(phase: str) -> str:
    texts = next(p[2] for p in PHASES if p[0] == phase)
    steps = "".join(step(phase, n, t) for n, t in enumerate(texts, 1))
    return f"<ol data-panel>\n{steps}</ol>\n"


def owner_note(phase: str) -> str:
    text = next(p[3] for p in PHASES if p[0] == phase)
    return f"<p data-owner>{text}</p>\n"


def what_if(phase: str) -> str:
    return (
        "<details data-what-if>\n"
        "<summary>What if</summary>\n"
        f"<p>A stop of {phase} goes back to the owner.</p>\n"
        "</details>\n"
    )


def loop(phase: str) -> str:
    return (
        "<details data-loop>\n"
        "<summary>How it loops</summary>\n"
        f"{LOOP_SVG}\n"
        "</details>\n"
    )


def phase_screen(phase: str) -> str:
    number = [p[0] for p in PHASES].index(phase) + 1
    title = next(p[1] for p in PHASES if p[0] == phase)
    return (
        f'<section data-screen id="{phase}">\n'
        f"<p>Phase {number} of 4</p>\n"
        f"<h2>{title}</h2>\n"
        f"{panel(phase)}"
        f"{POPOVER if phase == 'idea' else ''}"
        f"{owner_note(phase)}"
        f"{what_if(phase)}"
        f"{loop(phase)}"
        "</section>\n"
    )


START_SCREEN = (
    '<section data-screen id="start">\n'
    "<h1>One change, from an idea to main</h1>\n"
    "<p>The kit takes an idea through four phases: Idea, Build, Verify, Ship.</p>\n"
    '<p><a href="#idea">Walk through a change</a></p>\n'
    "</section>\n"
)

INSTALL_LINK = '<p><a href="README.md#set-up">Install the kit</a></p>\n'
REFERENCE_LINK = '<p><a href="docs/reference/README.md">Read the reference</a></p>\n'

CLOSING_SCREEN = (
    '<section data-screen id="try-it">\n'
    "<h2>Try it</h2>\n"
    f"{INSTALL_LINK}"
    f"{REFERENCE_LINK}"
    "</section>\n"
)


def retired_screen(name: str) -> str:
    """A screen of a retired phase, `name`, in the form of a phase screen: a panel of steps
    `<name>-1`, `<name>-2`, an owner note, a What if and a loop diagram."""
    return (
        f'<section data-screen id="{name}">\n'
        f"<h2>The old phase {name}</h2>\n"
        "<ol data-panel>\n"
        f"{step(name, 1, 'A first step of the old phase.')}"
        f"{step(name, 2, 'A second step of the old phase.')}"
        "</ol>\n"
        "<p data-owner>What you do: read it.</p>\n"
        f"{what_if(name)}"
        f"{loop(name)}"
        "</section>\n"
    )


def walkthrough_screens() -> list[str]:
    return [START_SCREEN] + [phase_screen(p[0]) for p in PHASES] + [CLOSING_SCREEN]


def build_page(
    *,
    screens: list[str] | None = None,
    css_extra: str = "",
    script_lines: list[str] | None = None,
) -> str:
    """A valid walkthrough page, unless the arguments change it."""
    script_body = "\n".join(script_lines if script_lines is not None else ["const ready = true;"])
    return (
        "<!doctype html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>Sample walkthrough</title>\n"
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
        f"{''.join(walkthrough_screens() if screens is None else screens)}"
        "</main>\n"
        "<script>\n"
        f"{script_body}\n"
        "</script>\n"
        "</body>\n"
        "</html>\n"
    )


def vary(page: str, old: str, new: str) -> str:
    """The page with its one copy of `old` replaced by `new`."""
    assert page.count(old) == 1, f"the sample holds {page.count(old)} copies of {old!r}"
    return page.replace(old, new)


def add_to(page: str, screen: str, html: str) -> str:
    """The page with `html` added at the end of the screen `screen`."""
    opening = f'<section data-screen id="{screen}">\n'
    start = page.index(opening)
    end = page.index("</section>\n", start)
    return page[:end] + html + page[end:]


def run_page(
    page: str | None = None,
    *,
    tree: dict[str, str | bytes] | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run maintainer/check_page.py on `page` (the valid walkthrough by default) inside a
    temporary repo. The repo holds a copy of the script under maintainer/, the page as
    workflow.html, the files of BASE_TREE and the files of `tree` (which may override them)."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "maintainer").mkdir()
        script_copy = root / "maintainer" / "check_page.py"
        shutil.copy2(CHECK_PAGE, script_copy)
        for name, content in {**BASE_TREE, **(tree or {})}.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, bytes):
                path.write_bytes(content)
            else:
                path.write_text(content, encoding="utf-8")
        (root / "workflow.html").write_text(build_page() if page is None else page,
                                            encoding="utf-8")
        return subprocess.run(
            [sys.executable, "-I", str(script_copy)],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )


def fail_blocks(output: str) -> list[str]:
    """Each FAIL line of check_page.py with the detail lines under it, as one text."""
    blocks, current = [], None
    for line in output.splitlines():
        if line.startswith("FAIL"):
            current = [line]
            blocks.append(current)
        elif line.startswith("      -") and current is not None:
            current.append(line)
        else:
            current = None
    return ["\n".join(b) for b in blocks]


class WordCounter(HTMLParser):
    """The words of the page text inside <main>, outside SVG, style, script and title."""

    SKIP = {"svg", "style", "script", "title"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.in_main = 0
        self.text: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        if tag == "main":
            self.in_main += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        if tag == "main" and self.in_main:
            self.in_main -= 1

    def handle_data(self, data):
        if self.in_main and not self.skip:
            self.text.append(data)


def page_with_words(total: int) -> str:
    """The valid page with a paragraph of filler on the closing screen, so that the page
    holds `total` words outside SVG."""
    counter = WordCounter()
    counter.feed(build_page())
    base = len(" ".join(counter.text).split())
    assert base < total, f"the base sample holds {base} words already"
    filler = "<p>" + " ".join(["word"] * (total - base)) + "</p>\n"
    return add_to(build_page(), "try-it", filler)


class CheckPageCase(unittest.TestCase):
    def assertPasses(self, res: subprocess.CompletedProcess[str]) -> None:
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("ALL PASS", res.stdout)

    def assertFailNames(self, res: subprocess.CompletedProcess[str], *texts: str) -> None:
        """check_page.py exits non-zero, and one FAIL line with its details names every
        text of `texts` (case ignored)."""
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        blocks = fail_blocks(res.stdout)
        self.assertTrue(
            any(all(t.lower() in b.lower() for t in texts) for b in blocks),
            "no FAIL line with its details names %r; FAIL blocks:\n%s\n--- output:\n%s"
            % (texts, "\n".join(blocks), res.stdout + res.stderr),
        )


class TestCheckPageScreens(CheckPageCase):
    """Requirements: workflow.html walks through one change; The first and the closing screen."""

    def test_page_without_a_phase_screen_fails(self):
        """Scenario: A page without a phase screen fails check_page.py."""
        page = vary(build_page(), phase_screen("build"), "")
        self.assertFailNames(run_page(page), "build")

    def test_phase_screens_out_of_order_fail(self):
        """Scenario: Phase screens out of order fail check_page.py."""
        page = vary(build_page(), phase_screen("build") + phase_screen("verify"),
                    phase_screen("verify") + phase_screen("build"))
        self.assertFailNames(run_page(page), "verify")

    def test_page_with_a_screen_of_a_retired_phase_fails(self):
        """S6 Done when: check_page.py passes on the page with the four phase screens, and
        fails on a copy that holds a `propose` screen (and the other two retired screens),
        naming the screen."""
        self.assertPasses(run_page())
        for name in RETIRED_SCREENS:
            with self.subTest(screen=name):
                page = vary(build_page(), phase_screen("build"),
                            retired_screen(name) + phase_screen("build"))
                self.assertFailNames(run_page(page), name)

    def test_closing_screen_without_the_install_link_fails(self):
        """Scenario: A closing screen without the install link fails check_page.py.

        The closing screen keeps its link to docs/reference/README.md: only the link to the
        install steps of README.md is gone."""
        page = vary(build_page(), INSTALL_LINK, "")
        self.assertFailNames(run_page(page), "try-it")


class TestCheckPagePanels(CheckPageCase):
    """Requirement: Each phase screen holds a live repo panel."""

    def test_phase_screen_without_a_panel_fails(self):
        """Scenario: A phase screen without a panel fails check_page.py."""
        page = vary(build_page(), panel("idea"), "")
        self.assertFailNames(run_page(page), "idea", "panel")

    def test_step_id_out_of_form_fails(self):
        """Scenario: A step id out of form fails check_page.py (steps build-1, build-3)."""
        page = vary(build_page(), 'id="build-2"', 'id="build-3"')
        self.assertFailNames(run_page(page), "build-3")

    def test_empty_step_fails(self):
        """Scenario: An empty step fails check_page.py."""
        text = next(p[2] for p in PHASES if p[0] == "verify")[1]
        page = vary(build_page(), step("verify", 2, text), step("verify", 2, ""))
        self.assertFailNames(run_page(page), "verify-2")


class TestCheckPageOwnerNoteAndLoop(CheckPageCase):
    """Requirement: Each phase screen holds the owner note, a What if and its loop diagram."""

    def test_phase_screen_without_its_loop_diagram_fails(self):
        """Scenario: A phase screen without its loop diagram fails check_page.py."""
        page = vary(build_page(), phase_screen("idea"),
                    phase_screen("idea").replace(loop("idea"), ""))
        self.assertFailNames(run_page(page), "idea", "loop")

    def test_phase_screen_without_the_owner_note_fails(self):
        """Scenario: A phase screen without the owner note fails check_page.py."""
        page = vary(build_page(), owner_note("verify"), "")
        self.assertFailNames(run_page(page), "verify", "owner")


class TestCheckPageMaySimplifyTheReference(CheckPageCase):
    """Requirement: The page may simplify the reference."""

    # A reference document that the old checker held the page to: a heading (a pointer was
    # due), and a figure with its caption (an inline copy and the caption were due).
    DEMANDING_BUILD_MD = (
        "# Phase 3: Build\n\n"
        "## Stage 1: Intake\n\n"
        "Text of the first stage.\n\n"
        "![Sample diagram.](../../diagrams/sample.svg)\n\n"
        "*Figure:* Sample caption.\n"
    )
    SAMPLE_SVG = (
        '<svg xmlns="http://www.w3.org/2000/svg" class="dg" viewBox="0 0 100 40" width="100" '
        'height="40" role="img" aria-labelledby="sample-title">\n'
        '<title id="sample-title">Sample diagram</title>\n'
        '<rect x="0" y="0" width="100" height="40"/>\n'
        "</svg>\n"
    )

    def test_page_without_pointers_and_figure_copies_passes(self):
        """Scenario: A page without pointers and figure copies passes check_page.py.

        The tree's docs/reference/ holds a document with a heading and a figure, and
        diagrams/ holds the figure; the page has no data-src and no copy of it."""
        page = build_page()
        self.assertNotIn("data-src", page)
        res = run_page(page, tree={
            "docs/reference/build.md": self.DEMANDING_BUILD_MD,
            "diagrams/sample.svg": self.SAMPLE_SVG,
        })
        self.assertPasses(res)

    def test_relative_link_to_a_missing_file_fails(self):
        """Scenario: A relative link to a missing file fails check_page.py."""
        page = add_to(build_page(), "try-it",
                      '<p><a href="docs/reference/missing.md">A missing document</a></p>\n')
        self.assertFailNames(run_page(page), "docs/reference/missing.md")

    def test_check_page_reads_no_file_of_docs_reference(self):
        """Done when: check_page.py reads no file of docs/reference/.

        The files of docs/reference/ are not UTF-8, so a read of one of them fails; the
        page's link to docs/reference/README.md needs only that the file exists."""
        not_text = b"\xff\xfe\xfa not a text file\n"
        res = run_page(tree={
            "docs/reference/README.md": not_text,
            "docs/reference/build.md": not_text,
        })
        self.assertPasses(res)

    def test_a_workflow_md_beside_the_page_is_not_read(self):
        """A WORKFLOW.md in the tree does not change the result."""
        stale = (
            "# Stale workflow\n\n## Step 1: Explore\n\n"
            "![Ghost.](diagrams/ghost.svg)\n\n*Figure:* Ghost caption.\n"
        )
        self.assertPasses(run_page(tree={"WORKFLOW.md": stale}))


class TestCheckPageInteractiveDisclosure(CheckPageCase):
    """Requirement: Page checker validates interactive disclosure."""

    def test_valid_interactive_page_passes(self):
        """Scenario: Valid interactive page passes check_page.py.

        The walkthrough holds a What if and a loop diagram per phase screen, and the
        popover of the idea screen."""
        page = build_page()
        self.assertIn('popovertarget="tip-slice"', page)
        res = run_page(page)
        self.assertPasses(res)
        passes = [line for line in res.stdout.splitlines() if line.startswith("PASS")]
        self.assertTrue(any("summary" in line for line in passes), res.stdout)
        self.assertTrue(any("popover" in line for line in passes), res.stdout)

    def test_details_without_summary_fails(self):
        """Scenario: Details element without summary fails check_page.py."""
        page = add_to(build_page(), "build",
                      "<details><p>No summary child here.</p></details>\n")
        self.assertFailNames(run_page(page), "summary")

    def test_nested_details_outer_without_summary_fails(self):
        page = add_to(build_page(), "build",
                      "<details>\n"
                      "<details><summary>Inner only</summary><p>Nested body.</p></details>\n"
                      "</details>\n")
        self.assertFailNames(run_page(page), "summary")

    def test_popovertarget_missing_id_fails(self):
        """Scenario: Broken popovertarget fails check_page.py (no element with the id)."""
        page = add_to(build_page(), "build",
                      '<button type="button" popovertarget="tip-missing">Missing</button>\n')
        self.assertFailNames(run_page(page), "tip-missing")

    def test_popovertarget_without_popover_attribute_fails(self):
        """Scenario: Broken popovertarget fails check_page.py (the target is no popover)."""
        page = add_to(build_page(), "build",
                      '<button type="button" popovertarget="plain-box">Not a popover</button>\n'
                      '<div id="plain-box">A plain element.</div>\n')
        self.assertFailNames(run_page(page), "plain-box")


class TestCheckPageGuardrails(CheckPageCase):
    """Requirement: The page checker keeps its guardrails."""

    def test_page_of_2500_words_fails(self):
        """Scenario: A page over 2,500 words fails check_page.py (2,500 words outside SVG)."""
        self.assertFailNames(run_page(page_with_words(2500)), "words")

    def test_page_over_the_limit_names_its_word_count(self):
        """Scenario: A page over 2,500 words fails check_page.py, and names the word count."""
        res = run_page(page_with_words(2600))
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        blocks = [b for b in fail_blocks(res.stdout) if "words" in b.lower()]
        self.assertTrue(any(re.search(r"\b2,?600\b", b) for b in blocks),
                        "no FAIL line of the words names 2600:\n" + res.stdout)

    def test_script_under_120_lines_passes(self):
        lines = [f"const line_{i} = {i};" for i in range(119)]
        self.assertPasses(run_page(build_page(script_lines=lines)))

    def test_script_at_120_lines_fails(self):
        lines = [f"const line_{i} = {i};" for i in range(120)]
        self.assertFailNames(run_page(build_page(script_lines=lines)), "script", "120")

    def test_colour_outside_token_blocks_fails(self):
        res = run_page(build_page(css_extra=".bad { color: #ff0000; }\n"))
        self.assertFailNames(res, "no colour outside the token blocks")

    def test_em_dash_fails(self):
        page = add_to(build_page(), "build", "<p>Avoid em\u2014dashes.</p>\n")
        self.assertFailNames(run_page(page), "no em-dash or en-dash")

    def test_private_word_leak_fails(self):
        page = add_to(build_page(), "build", "<p>Path /home/alice/repo leaked.</p>\n")
        self.assertFailNames(run_page(page), "no private word")

    def test_script_network_call_fails(self):
        res = run_page(build_page(script_lines=['fetch("https://example.invalid");']))
        self.assertFailNames(res, "fetch(")

    def test_script_storage_call_fails(self):
        res = run_page(build_page(script_lines=['localStorage.getItem("theme");']))
        self.assertFailNames(res, "localStorage")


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


# The screens of the walkthrough, in the order of the spec (workflow.html walks through one
# change): the first screen, the four phase screens, the closing screen.
WALKTHROUGH_SCREENS = ("start", "idea", "build", "verify", "ship", "try-it")


class ScreenLister(HTMLParser):
    """The ids of the `<section data-screen>` elements of a page, in document order."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str | None] = []

    def handle_starttag(self, tag, attrs):
        names = dict(attrs)
        if tag == "section" and "data-screen" in names:
            self.ids.append(names.get("id"))


class StartScreenLinks(HTMLParser):
    """The in-page link targets (`#<id>`) inside the screen `start`, in document order."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.targets: list[str] = []

    def handle_starttag(self, tag, attrs):
        names = dict(attrs)
        if self.depth:
            if tag == "section":
                self.depth += 1
            href = names.get("href") or ""
            if tag == "a" and href.startswith("#"):
                self.targets.append(href[1:])
        elif tag == "section" and "data-screen" in names and names.get("id") == "start":
            self.depth = 1

    def handle_endtag(self, tag):
        if self.depth and tag == "section":
            self.depth -= 1


class TestRealPage(CheckPageCase):
    """Requirement: workflow.html walks through one change."""

    def test_real_page_passes_as_a_walkthrough(self):
        """Scenario: The real page passes as a walkthrough."""
        res = subprocess.run(
            [sys.executable, "-I", str(CHECK_PAGE)],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertPasses(res)
        lister = ScreenLister()
        lister.feed((REPO_ROOT / "workflow.html").read_text(encoding="utf-8"))
        self.assertEqual(tuple(lister.ids), WALKTHROUGH_SCREENS,
                         "the screens <section data-screen> of workflow.html, in order")

    def test_real_first_screen_shows_the_four_phases_and_links_to_the_first(self):
        """Requirement: The first and the closing screen. The first screen shows the four
        phases and links to the first phase: its links to phase screens are, in order, the
        four phase screens, and the first of them is `idea`."""
        links = StartScreenLinks()
        links.feed((REPO_ROOT / "workflow.html").read_text(encoding="utf-8"))
        phase_ids = set(WALKTHROUGH_SCREENS[1:-1]) | set(RETIRED_SCREENS)
        shown = [t for t in dict.fromkeys(links.targets) if t in phase_ids]
        self.assertEqual(tuple(shown), WALKTHROUGH_SCREENS[1:-1],
                         "the phase screens that the first screen of workflow.html links to")


class TestRealRepoAndMaintainerReadme(unittest.TestCase):
    """Real repo page check and maintainer/README.md documentation check."""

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

    def test_anchor_map_does_not_say_the_page_keeps_the_old_ids(self):
        """Requirement: The page may simplify the reference (design, The tests that follow):
        the page drops the ids of the old WORKFLOW.md anchors, so the prose of
        maintainer/designs/workflow-md-anchors.md no longer says that the page keeps them."""
        prose = [line for line in ANCHOR_MAP.read_text(encoding="utf-8").splitlines()
                 if not line.lstrip().startswith("|")]
        sentences = re.split(r"(?<=\.)\s+", " ".join(prose))
        kept = [s for s in sentences
                if re.search(r"(?i)\b(?:the page|workflow\.html)\b", s)
                and re.search(r"(?i)\bkeeps?\b", s)
                and re.search(r"(?i)\b(?:ids?|anchors?)\b", s)]
        self.assertEqual(kept, [], "sentences of the anchor map that say the page keeps the old ids")

    def test_maintainer_readme_documents_updated_checks_and_unittest(self):
        """Guard: maintainer/README.md keeps the test command and the kept checks of
        <details> and popovers (requirement: Page checker validates interactive disclosure)."""
        text = MAINTAINER_README.read_text(encoding="utf-8")
        self.assertIn("python3 -m unittest", text)
        self.assertIn("details", text.lower())
        self.assertIn("popover", text.lower())

    def check_page_paragraph(self) -> str:
        """The list item of maintainer/README.md that tells what check_page.py checks."""
        text = MAINTAINER_README.read_text(encoding="utf-8")
        match = re.search(r"(?ms)^- `check_page\.py`.*?(?=^- |^\S|\Z)", text)
        self.assertIsNotNone(match, "maintainer/README.md has no list item on `check_page.py`")
        return match.group(0)

    def test_maintainer_readme_describes_the_site_build_and_its_packages(self):
        """change docs-site, S3 (design.md, Assumptions for the plan gate): maintainer/README.md
        describes build_site.py, the packages in requirements-site.txt, and how to install them
        in a venv."""
        text = MAINTAINER_README.read_text(encoding="utf-8")
        self.assertIn("build_site.py", text)
        self.assertIn("requirements-site.txt", text)
        self.assertRegex(text, r"venv", "maintainer/README.md does not say how to use a venv")
        self.assertIn("--require-hashes", text)

    def test_maintainer_readme_no_longer_says_the_scripts_never_write(self):
        """The build writes the site folder, so `They read and never write.` is false."""
        text = " ".join(MAINTAINER_README.read_text(encoding="utf-8").split())
        self.assertNotIn("Two scripts check this repo. They read and never write.", text)
        self.assertNotRegex(text, r"(?i)\bthey read and never write\b")

    def test_maintainer_readme_names_the_word_limit_of_2500(self):
        """Done when (S2): maintainer/README.md names the limit of 2,500; requirement The page
        checker keeps its guardrails sets the limit at 2,500 words outside SVG."""
        paragraph = self.check_page_paragraph()
        self.assertRegex(paragraph, r"2,?500",
                         "the paragraph on check_page.py does not name the word limit of 2,500")
        self.assertNotRegex(paragraph, r"4,?900",
                            "the paragraph on check_page.py still names the old limit of 4,900")

    def test_maintainer_readme_names_no_data_src_pointer_rule(self):
        """Done when (S2): maintainer/README.md names no `data-src` pointer. Requirement The
        page may simplify the reference: check_page.py requires no pointer into the reference,
        no inline copy of a file of diagrams/ and no caption of the reference."""
        text = " ".join(MAINTAINER_README.read_text(encoding="utf-8").split())
        pointer_rules = [s for s in re.split(r"(?<=\.)\s+", text)
                         if "data-src" in s and re.search(r"(?i)\bpointers?\b", s)]
        self.assertEqual(pointer_rules, [],
                         "sentences of maintainer/README.md that name a `data-src` pointer")
        paragraph = self.check_page_paragraph()
        self.assertNotIn("<document>#<anchor>", paragraph,
                         "the paragraph on check_page.py still names the pointer form")
        self.assertNotIn("figcaption", paragraph,
                         "the paragraph on check_page.py still names the caption check")
        self.assertNotRegex(paragraph, r"(?i)equals its file",
                            "the paragraph on check_page.py still names the inline figure copies")

    def test_maintainer_readme_names_the_walkthrough_checks(self):
        """design.md, The docs that follow: the paragraph on check_page.py names the new checks
        (the screens, the panel and its steps, the owner note, the What if, the loop diagram and
        the relative links)."""
        paragraph = " ".join(self.check_page_paragraph().lower().split())
        missing = [name for name, pattern in (
            ("screens", r"\bscreens?\b"),
            ("panel", r"\bpanels?\b"),
            ("steps", r"\bsteps?\b"),
            ("owner note", r"\bowner\b"),
            ("What if", r"\bwhat if\b"),
            ("loop diagram", r"\bloop\b"),
            ("relative links", r"\brelative links?\b"),
        ) if not re.search(pattern, paragraph)]
        self.assertEqual(missing, [], "checks of the walkthrough that the paragraph on "
                         "check_page.py does not name")


if __name__ == "__main__":
    unittest.main()
