"""Tests for the install lines of README.md and docs/reference/setup.md: people install from the
branch `stable`, testers from `main`, and a person who installed before is told how to move.

The expected values come from design.md, "The stable branch and the install lines", and the
scenarios Install in Claude Code and Install in Antigravity of the `harness-support` delta spec.
The live installs from `stable` are checked in Release acceptance, after the merge.
"""

import json
import re
import unittest

from maintainer.test_readme import (README_PATH, REPO_ROOT, extract_edit_section,
                                    find_setup_start, mask_fenced_and_inline_code)

SETUP_MD = REPO_ROOT / "docs" / "reference" / "setup.md"
REPO = "emil-jacero/idea-to-code"
URL = "https://github.com/%s" % REPO
STABLE_ADD = "marketplace add %s#stable" % REPO
STABLE_URL = "%s/tree/stable" % URL
MARKETPLACE = "idea-to-code"
AGY_VERSION = "1.5.24"
OLD_AGY_VERSION = "1.5.21"
FENCE = re.compile(r"(?ms)^ *(`{3,}|~{3,})[^\n]*\n(.*?)^ *\1[ \t]*$")


def readme() -> str:
    return README_PATH.read_text(encoding="utf-8")


def setup_area(text: str) -> str:
    """The setup part of README.md: from the setup start to `## Edit this repo`."""
    masked = mask_fenced_and_inline_code(text)
    start = find_setup_start(text, masked)
    end, _ = extract_edit_section(text, masked)
    return text[start:end]


def code_blocks(text: str) -> list[str]:
    return [match.group(2) for match in FENCE.finditer(text)]


def skill_names() -> list[str]:
    return sorted(path.parent.name for path in (REPO_ROOT / "skills").glob("*/SKILL.md"))


def setup_md_section() -> str:
    """The section `### Install, repo setup and update` of docs/reference/setup.md."""
    lines = SETUP_MD.read_text(encoding="utf-8").splitlines()
    start = next((index for index, line in enumerate(lines)
                  if re.match(r"^#{2,4}\s+Install, repo setup and update\s*$", line)), None)
    if start is None:
        raise AssertionError("docs/reference/setup.md has no section "
                             "`Install, repo setup and update`")
    level = len(lines[start]) - len(lines[start].lstrip("#"))
    end = next((index for index in range(start + 1, len(lines))
                if re.match(r"^#{1,%d}\s" % level, lines[index])), len(lines))
    return "\n".join(lines[start:end])


def table_rows(section: str) -> dict[str, list[str]]:
    """The rows of the Markdown table of the section: the first cell, then the other cells."""
    rows = {}
    for line in section.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and cells[0]:
            rows[cells[0]] = cells[1:]
    return rows


class InstallInClaudeCode(unittest.TestCase):
    """Scenario Install in Claude Code (the docs): the marketplace `emil-jacero/idea-to-code#stable`,
    the `ref` of `stable` in `.claude/settings.json`, `#main` for testers, the move for a person
    who added the marketplace before, and the skills as `/idea-to-code:<skill>`."""

    def test_adds_the_marketplace_from_stable(self):
        self.assertTrue(STABLE_ADD in setup_area(readme()),
                      "README.md does not add the marketplace `%s#stable`" % REPO)

    def test_no_marketplace_add_names_the_default_branch(self):
        # A `marketplace add` with no ref installs from the default branch, `main`.
        bare = re.findall(r"marketplace add %s(?![#\w/-])[^\n]*" % re.escape(REPO), readme())
        self.assertEqual(bare, [], "README.md adds the marketplace with no branch")

    def test_the_repo_settings_name_the_stable_ref(self):
        sources = []
        for block in code_blocks(readme()):
            if "extraKnownMarketplaces" not in block:
                continue
            try:
                data = json.loads(block)
            except ValueError as error:
                self.fail("the `.claude/settings.json` example does not parse: %s" % error)
            sources.append(data["extraKnownMarketplaces"][MARKETPLACE]["source"])
        self.assertTrue(sources, "README.md has no `.claude/settings.json` example")
        for source in sources:
            self.assertEqual(source, {"source": "github", "repo": REPO, "ref": "stable"})

    def test_a_tester_installs_from_main_by_name(self):
        self.assertTrue("%s#main" % REPO in setup_area(readme()),
                      "README.md does not name `%s#main` for testers" % REPO)

    def test_an_earlier_marketplace_moves_to_stable(self):
        moves = [block for block in code_blocks(setup_area(readme()))
                 if re.search(r"marketplace remove %s\b" % MARKETPLACE, block)
                 and STABLE_ADD in block]
        self.assertTrue(moves, "README.md has no code block that removes the marketplace "
                        "`%s` and adds it again with `#stable`" % MARKETPLACE)

    def test_guard_every_skill_is_named_with_the_plugin_prefix(self):
        """Guard, scenario Install in Claude Code: README.md names each skill of skills/ as
        `idea-to-code:<skill>`, and the form `/idea-to-code:<skill>`."""
        text = readme()
        self.assertIn("/idea-to-code:<skill>", text)
        missing = [name for name in skill_names()
                   if not re.search(r"idea-to-code:%s(?![\w-])" % re.escape(name), text)]
        self.assertEqual(missing, [], "README.md does not name these skills")


class InstallInAntigravity(unittest.TestCase):
    """Scenario Install in Antigravity (the docs): `agy plugin install` of the `/tree/stable`
    URL, the move from an earlier install, and `agy` 1.5.24 as the checked version."""

    def test_installs_from_the_stable_url(self):
        self.assertTrue("agy plugin install %s" % STABLE_URL in setup_area(readme()),
                        "README.md does not install from %s" % STABLE_URL)

    def test_no_install_names_the_default_branch(self):
        urls = re.findall(r"agy plugin install\s+(\S+)", readme())
        self.assertTrue(urls, "README.md has no `agy plugin install`")
        wrong = [url for url in urls if url not in (STABLE_URL, "%s/tree/main" % URL)]
        self.assertEqual(wrong, [], "README.md installs from a URL with no branch")

    def test_an_earlier_install_moves_to_stable(self):
        moves = [block for block in code_blocks(setup_area(readme()))
                 if re.search(r"agy plugin uninstall %s\b[^\n]*\n(?:.*\n)*?.*agy plugin install "
                              "%s\\b" % (MARKETPLACE, re.escape(STABLE_URL)), block + "\n")]
        self.assertTrue(moves, "README.md has no code block that uninstalls `%s` and installs "
                        "it from %s" % (MARKETPLACE, STABLE_URL))

    def test_the_checked_agy_version_is_1_5_24(self):
        text = readme()
        self.assertTrue(AGY_VERSION in text, "README.md does not name `agy` %s" % AGY_VERSION)
        self.assertFalse(OLD_AGY_VERSION in text, "README.md still names `agy` %s"
                         % OLD_AGY_VERSION)

    def test_guard_names_agy_plugin_list(self):
        """Guard, scenario Install in Antigravity: the setup says `agy plugin list` shows the
        plugin."""
        self.assertTrue("agy plugin list" in setup_area(readme()),
                        "README.md does not name `agy plugin list`")


SETUP_SKILL = REPO_ROOT / "skills" / "setup" / "SKILL.md"


def marketplace_sources(text: str) -> list[dict]:
    """The `source` of the marketplace `idea-to-code` in each parsed JSON block of the text that
    holds `extraKnownMarketplaces`."""
    sources = []
    for block in code_blocks(text):
        if "extraKnownMarketplaces" not in block:
            continue
        try:
            data = json.loads(block)
        except ValueError as error:
            raise AssertionError("a `.claude/settings.json` example does not parse: %s" % error)
        sources.append(data["extraKnownMarketplaces"][MARKETPLACE]["source"])
    return sources


class TheSetupSkillNamesTheStableRef(unittest.TestCase):
    """Finding of verify, slice The setup command: the `.claude/settings.json` that the setup
    skill writes names the marketplace with the `ref` `stable`, as the README section Name the
    plugin in a repo does (spec plugin-release, The stable branch)."""

    def test_the_skill_settings_name_the_stable_ref(self):
        sources = marketplace_sources(SETUP_SKILL.read_text(encoding="utf-8"))
        self.assertTrue(sources, "skills/setup/SKILL.md has no `.claude/settings.json` example")
        for source in sources:
            self.assertEqual(source, {"source": "github", "repo": REPO, "ref": "stable"})

    def test_the_skill_source_equals_the_readme_source(self):
        skill = marketplace_sources(SETUP_SKILL.read_text(encoding="utf-8"))
        named = marketplace_sources(readme())
        self.assertTrue(skill and named, "a `.claude/settings.json` example is missing")
        self.assertEqual(skill, named)


class TheStatusLine(unittest.TestCase):
    """Task 3.3: the Status line of README.md names `CHANGELOG.md` and the releases."""

    def test_status_names_the_changelog_and_the_releases(self):
        match = re.search(r"(?ms)^\*\*Status:\*\*(.*?)(?:\n\s*\n|\Z)", readme())
        self.assertIsNotNone(match, "README.md has no `**Status:**` paragraph")
        status = match.group(1)
        self.assertIn("CHANGELOG.md", status, "the Status line does not name CHANGELOG.md")
        self.assertRegex(status, r"\breleases\b", "the Status line does not name the releases")


class TheSetupTable(unittest.TestCase):
    """Task 3.4 and Done when: docs/reference/setup.md names `stable` in its table of install,
    repo setup and update for both harnesses, and the way to move."""

    def rows(self) -> dict[str, list[str]]:
        rows = table_rows(setup_md_section())
        for name in ("Install", "Repo setup", "Update"):
            self.assertIn(name, rows, "the table of setup.md has no row %r" % name)
            self.assertEqual(len(rows[name]), 2, "the row %r has no cell per harness" % name)
        return rows

    def test_install_names_stable_for_both_harnesses(self):
        claude, agy = self.rows()["Install"]
        self.assertIn("stable", claude, "the Install cell of Claude Code does not name `stable`")
        self.assertIn("stable", agy, "the Install cell of `agy` does not name `stable`")

    def test_repo_setup_names_the_stable_ref_for_claude_code(self):
        claude, _ = self.rows()["Repo setup"]
        self.assertIn("stable", claude,
                      "the Repo setup cell of Claude Code does not name `stable`")

    def test_update_names_stable_for_both_harnesses(self):
        claude, agy = self.rows()["Update"]
        self.assertIn("stable", claude, "the Update cell of Claude Code does not name `stable`")
        self.assertIn("stable", agy, "the Update cell of `agy` does not name `stable`")

    def test_names_the_move_for_both_harnesses(self):
        section = setup_md_section()
        self.assertRegex(section, r"(?i)remov\w*[^|\n]*marketplace|marketplace[^|\n]*remov",
                         "setup.md does not say to remove the marketplace and add it again")
        self.assertRegex(section, r"(?i)uninstall[^|\n]*stable",
                         "setup.md does not say to uninstall and install from `stable` in agy")


if __name__ == "__main__":
    unittest.main()
