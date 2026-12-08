"""Tests for the tree rules on the reference documents, after WORKFLOW.md is gone.

The tests run maintainer/check_tree.py on the real repo, and with `--tree` on copies of
the repo with one planted fault each. A few tests read the real repo for the Done when
line of the slice: no file outside `openspec/` names the old file, and the links of
`profiles/TEMPLATE.md` into this repo's main branch name a reference document and a
heading in it.
"""

import json
import os
import re
import subprocess
import unittest
from pathlib import Path

from maintainer.test_reference_docs import (
    REFERENCE,
    REPO_ROOT,
    TreeCopy,
    fail_lines,
    run_check_tree,
)

OLD_NAME = "WORKFLOW.md"

# The eight documents of the requirement "Eight reference documents under docs/reference"
# (merge-explore-propose), and the documents of the retired phases.
EIGHT_DOCUMENTS = (
    "README.md", "idea.md", "build.md", "verify.md", "ship.md",
    "other-roads.md", "optional-parts.md", "setup.md",
)
RETIRED_DOCUMENTS = ("explore.md", "propose.md", "pull-request-and-archive.md")

# The sentence of setup.md before merge-explore-propose, which names four step commands.
FOUR_STEP_COMMANDS = (
    "The four step commands and the setup command ship in the plugin: "
    "`/idea-to-code:explore`, `/idea-to-code:propose`, `/idea-to-code:build`, "
    "`/idea-to-code:verify` and `/idea-to-code:setup`. A repo carries no command file. "
    "A step command is always written in full, because Claude Code has a command of its "
    "own named `verify`."
)

# The files that may still name the old file, by task 6.5: the anchor map, and the tests
# that plant a fault. Files under `openspec/` and `.git/` are not read.
MAY_NAME_OLD = {"maintainer/designs/workflow-md-anchors.md", "CHANGELOG.md"}
MAY_NAME_OLD_PATTERN = re.compile(r"maintainer/test_[^/]+\.py$")

# The sentence that names the three step commands and the setup command, word for word (one
# fixed phrase; the change project-config-and-setup added the setup command to it, and the
# change merge-explore-propose merged explore and propose into idea).
THREE_STEP_COMMANDS = (
    "The three step commands and the setup command ship in the plugin: "
    "`/idea-to-code:idea`, `/idea-to-code:build`, "
    "`/idea-to-code:verify` and `/idea-to-code:setup`. A repo carries no command file. "
    "A step command is always written in full, because Claude Code has a command of its "
    "own named `verify`."
)

# The sentence on routing commands, word for word (the fixed phrase of optional-parts.md).
ROUTING_COMMANDS = (
    "A project with many repos may keep routing commands of its own: such a command "
    "picks the repo, and then starts the plugin's step command there. Where only a "
    "person can start a step command, the routing command names it, and the owner "
    "types it."
)

# The three link targets that the reference documents must link to.
LINK_TARGETS = ("examples/project-rules.md", "examples/verify.md", "profiles/TEMPLATE.md")


def main_branch_base() -> str:
    """The address of this repo's main branch: `repository` of plugin.json plus /blob/main/."""
    manifest = json.loads((REPO_ROOT / ".claude-plugin" / "plugin.json").read_text("utf-8"))
    return manifest["repository"].rstrip("/") + "/blob/main/"


def parse_fail(line: str) -> tuple[str, str]:
    """(place, text) of a FAIL line: `FAIL  <check>  [<group>] <place>  <text>`."""
    match = re.match(r"FAIL\s+.*?\[[^\]]*\]\s+(\S+)\s+(.*)$", line)
    if not match:
        return "", line
    return match.group(1), match.group(2)


def squeezed(text: str) -> str:
    return " ".join(text.split())


def remove_squeezed(text: str, sentence: str) -> str:
    """Remove a sentence that may wrap over lines; the rest of the text keeps its lines."""
    words = sentence.split()
    pattern = r"\s+".join(re.escape(word) for word in words)
    new, count = re.subn(pattern, "", text, count=1)
    if count != 1:
        raise AssertionError("the sentence %r is not in the text" % sentence[:60])
    return new


def github_slug(heading: str) -> str:
    """The anchor that GitHub gives a Markdown heading."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    text = text.replace("`", "").replace("*", "").strip().lower()
    text = re.sub(r"[^a-z0-9_\- ]", "", text)
    return text.replace(" ", "-")


def heading_anchors(path: Path) -> set[str]:
    found, seen, fenced = set(), {}, False
    for line in path.read_text(encoding="utf-8").splitlines():
        if re.match(r"\s*(```|~~~)", line):
            fenced = not fenced
            continue
        match = re.match(r" {0,3}#{1,6}\s+(.*?)\s*#*\s*$", line)
        if fenced or not match:
            continue
        base = github_slug(match.group(1))
        count = seen.get(base, 0)
        seen[base] = count + 1
        found.add(base if count == 0 else "%s-%d" % (base, count))
    return found


class FaultCase(unittest.TestCase):
    def assertFailAt(self, res, place_prefix: str, *in_text: str) -> None:
        """A FAIL line has a place that starts with place_prefix and a text with each part."""
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        fails = [parse_fail(line) for line in fail_lines(res.stdout)]
        self.assertTrue(
            any(place.startswith(place_prefix) and all(part in text for part in in_text)
                for place, text in fails),
            "no FAIL line at %r names all of %r; FAIL lines:\n%s"
            % (place_prefix, in_text, "\n".join(fail_lines(res.stdout))),
        )

    def assertNoFailAt(self, res, place_prefix: str) -> None:
        fails = [line for line in fail_lines(res.stdout)
                 if parse_fail(line)[0].startswith(place_prefix)]
        self.assertEqual(fails, [], "FAIL lines at %r:\n%s" % (place_prefix, "\n".join(fails)))


class TestTheFullSet(FaultCase):
    """Requirement: Eight reference documents under docs/reference."""

    def test_missing_reference_document_fails(self):
        """Scenario: A missing reference document fails check_tree.py."""
        copy = TreeCopy(self)
        copy.path(REFERENCE / "verify.md").unlink()
        res = run_check_tree(copy.root)
        self.assertFailAt(res, "docs/reference/verify.md:")

    def test_missing_new_phase_document_fails(self):
        """Scenario: A missing reference document fails check_tree.py (idea.md and ship.md
        are two of the eight)."""
        for name in ("idea.md", "ship.md"):
            with self.subTest(document=name):
                copy = TreeCopy(self)
                path = copy.path(REFERENCE / name)
                if path.exists():
                    path.unlink()
                res = run_check_tree(copy.root)
                self.assertFailAt(res, "docs/reference/%s:" % name)

    def test_document_of_a_retired_phase_fails(self):
        """Scenario: A document of a retired phase fails check_tree.py; and the Done when
        of S5: a copy that holds `propose.md` fails."""
        for name in RETIRED_DOCUMENTS:
            with self.subTest(document=name):
                copy = TreeCopy(self)
                path = copy.path(REFERENCE / name)
                # A planted file only where the tree has none: the real document of the
                # old flow, while it stands, is in the form of its phase.
                if not path.exists():
                    path.write_text("# A retired phase\n\nSome text.\n", encoding="utf-8")
                res = run_check_tree(copy.root)
                self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
                rel = "docs/reference/%s" % name
                fails = fail_lines(res.stdout)
                self.assertTrue(any(rel in line for line in fails),
                                "no FAIL line names %s; FAIL lines:\n%s"
                                % (rel, "\n".join(fails)))

    def test_workflow_md_at_the_root_fails(self):
        """Scenario: A WORKFLOW.md at the root fails check_tree.py."""
        copy = TreeCopy(self)
        copy.path(OLD_NAME).write_text("# The flow\n\nSome text.\n", encoding="utf-8")
        res = run_check_tree(copy.root)
        # Line 0 marks a failure of the whole file, not of a line in it (as for a missing
        # file); a check that reads the planted file's text cannot pass this test.
        self.assertFailAt(res, OLD_NAME + ":0")

    def test_readme_that_names_workflow_md_fails(self):
        """Scenario: A file that names WORKFLOW.md fails check_tree.py."""
        copy = TreeCopy(self)
        line = copy.append("README.md", "README", ["Read WORKFLOW.md for the rules."])
        res = run_check_tree(copy.root)
        self.assertFailAt(res, "README.md:%d" % line)

    def test_change_folder_may_name_workflow_md(self):
        """Guard. Scenario: A change folder may name WORKFLOW.md."""
        copy = TreeCopy(self)
        rel = "openspec/changes/sample-change/proposal.md"
        copy.append(rel, "Proposal", ["The change removes `WORKFLOW.md`."])
        res = run_check_tree(copy.root)
        self.assertNoFailAt(res, rel)
        self.assertNoFailAt(res, "openspec/")

    def test_changelog_may_name_workflow_md(self):
        """Guard. Scenario: The changelog may name WORKFLOW.md."""
        copy = TreeCopy(self)
        copy.path("CHANGELOG.md").write_text(
            "# Changelog\n\n* replace WORKFLOW.md with the reference documents\n",
            encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertNoFailAt(res, "CHANGELOG.md")


class TestFixedPhrasesAndLinkTargets(FaultCase):
    """Requirement: Tree checker reads the reference documents."""

    def test_setup_without_the_three_step_commands_sentence_fails(self):
        """Guard (built by S2). Scenario: A reference document without its fixed phrase
        fails check_tree.py."""
        copy = TreeCopy(self)
        path = copy.path(REFERENCE / "setup.md")
        path.write_text(remove_squeezed(path.read_text("utf-8"), THREE_STEP_COMMANDS), "utf-8")
        res = run_check_tree(copy.root)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        fails = [parse_fail(line) for line in fail_lines(res.stdout)]
        # The phrase is named by its name in the checker (CMD-NAMES) or by its first words.
        self.assertTrue(
            any(place.startswith("docs/reference/setup.md:")
                and ("CMD-NAMES" in text
                     or "The three step commands and the setup command ship in the plugin" in text)
                for place, text in fails),
            "no FAIL line at docs/reference/setup.md names the phrase; FAIL lines:\n%s"
            % "\n".join(fail_lines(res.stdout)),
        )

    def test_setup_that_names_four_step_commands_fails(self):
        """Guard (built by S2). Scenario: A setup document that still names four step
        commands fails check_tree.py."""
        copy = TreeCopy(self)
        path = copy.path(REFERENCE / "setup.md")
        text = path.read_text("utf-8")
        words = THREE_STEP_COMMANDS.split()
        pattern = r"\s+".join(re.escape(word) for word in words)
        new, count = re.subn(pattern, lambda _: FOUR_STEP_COMMANDS, text, count=1)
        self.assertEqual(count, 1, "setup.md does not hold the sentence of the commands")
        path.write_text(new, "utf-8")
        res = run_check_tree(copy.root)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        fails = [parse_fail(line) for line in fail_lines(res.stdout)]
        self.assertTrue(
            any(place.startswith("docs/reference/setup.md:")
                and ("CMD-NAMES" in text or "step commands" in text)
                for place, text in fails),
            "no FAIL line at docs/reference/setup.md names the phrase; FAIL lines:\n%s"
            % "\n".join(fail_lines(res.stdout)),
        )

    def test_optional_parts_without_the_routing_sentence_fails(self):
        """Done when: check_tree.py holds the rule on the fixed phrases (ROUTING)."""
        copy = TreeCopy(self)
        path = copy.path(REFERENCE / "optional-parts.md")
        path.write_text(remove_squeezed(path.read_text("utf-8"), ROUTING_COMMANDS), "utf-8")
        res = run_check_tree(copy.root)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        fails = [parse_fail(line) for line in fail_lines(res.stdout)]
        self.assertTrue(
            any(place.startswith("docs/reference/optional-parts.md:")
                and ("ROUTING" in text or "routing commands of its own" in text)
                for place, text in fails),
            "no FAIL line at docs/reference/optional-parts.md names the phrase; FAIL lines:\n%s"
            % "\n".join(fail_lines(res.stdout)),
        )

    def test_no_link_to_a_link_target_fails(self):
        """Scenario: No link to the profile template fails check_tree.py; and the Done when
        rule on the other two link targets."""
        for target in LINK_TARGETS:
            with self.subTest(target=target):
                copy = TreeCopy(self)
                link = re.compile(r"\[([^\]]*)\]\((?:\.\./)+%s(?:#[^)]*)?\)" % re.escape(target))
                removed = 0
                for path in sorted(copy.path(REFERENCE).glob("*.md")):
                    text, count = link.subn(r"\1", path.read_text("utf-8"))
                    removed += count
                    path.write_text(text, "utf-8")
                self.assertGreater(removed, 0, "no reference document links to %s" % target)
                res = run_check_tree(copy.root)
                self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
                fails = [parse_fail(line) for line in fail_lines(res.stdout)]
                self.assertTrue(
                    any(target in text for _, text in fails),
                    "no FAIL line names %s; FAIL lines:\n%s"
                    % (target, "\n".join(fail_lines(res.stdout))),
                )


class TestLinksIntoMain(FaultCase):
    """Requirement: Links into this repo's main branch resolve."""

    def test_template_link_to_a_missing_heading_fails(self):
        """Scenario: A template link to a missing heading fails check_tree.py."""
        copy = TreeCopy(self)
        url = main_branch_base() + "docs/reference/idea.md#no-such-heading"
        line = copy.append("profiles/TEMPLATE.md", "Template", ["See [idea](%s)." % url])
        res = run_check_tree(copy.root)
        self.assertFailAt(res, "profiles/TEMPLATE.md:%d" % line, url)

    def test_readme_link_to_a_missing_file_fails(self):
        """Done when: check_tree.py holds the rule on the links into the main branch (path)."""
        copy = TreeCopy(self)
        url = main_branch_base() + "docs/reference/no-such-document.md"
        line = copy.append("README.md", "README", ["See [the missing one](%s)." % url])
        res = run_check_tree(copy.root)
        self.assertFailAt(res, "README.md:%d" % line, url)

    def test_reference_link_to_a_missing_heading_fails(self):
        """Done when: the rule on the links into the main branch holds for docs/reference/."""
        copy = TreeCopy(self)
        url = main_branch_base() + "docs/reference/build.md#no-such-heading"
        line = copy.append(REFERENCE / "other-roads.md", "Other roads",
                           ["See [the build](%s)." % url])
        res = run_check_tree(copy.root)
        self.assertFailAt(res, "docs/reference/other-roads.md:%d" % line, url)

    def test_links_into_main_that_resolve_pass(self):
        """Guard. Requirement: Links into this repo's main branch resolve (no false failure)."""
        copy = TreeCopy(self)
        base = main_branch_base()
        line = copy.append("profiles/TEMPLATE.md", "Template", [
            "See [intake](%sdocs/reference/idea.md#stage-1-intake)." % base,
            "See [the setup](%sdocs/reference/setup.md)." % base,
        ])
        res = run_check_tree(copy.root)
        for number in (line, line + 1):
            self.assertNoFailAt(res, "profiles/TEMPLATE.md:%d" % number)


class TestRealRepo(unittest.TestCase):
    """The real repo after WORKFLOW.md is gone."""

    def test_repo_holds_the_eight_documents_and_no_workflow_md(self):
        """Scenario: The repo holds the eight documents and no WORKFLOW.md; and the Done
        when of S5: the tree check passes with eight reference documents."""
        missing = [name for name in EIGHT_DOCUMENTS
                   if not (REPO_ROOT / REFERENCE / name).is_file()]
        self.assertEqual(missing, [], "docs/reference/ lacks %s" % missing)
        present = sorted(path.name for path in (REPO_ROOT / REFERENCE).glob("*.md"))
        self.assertEqual(present, sorted(EIGHT_DOCUMENTS),
                         "docs/reference/ holds other documents than the eight")
        self.assertFalse((REPO_ROOT / OLD_NAME).exists(), "WORKFLOW.md still exists")
        res = run_check_tree()
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        self.assertIn("0 failed, 0 failures", res.stdout)

    def test_test_workflow_md_is_gone(self):
        """Done when: maintainer/test_workflow_md.py is gone."""
        self.assertFalse((REPO_ROOT / "maintainer" / "test_workflow_md.py").exists())

    def test_no_file_outside_openspec_names_workflow_md(self):
        """Done when: no file outside openspec/ names WORKFLOW.md (README.md, profiles/,
        examples/ and maintainer/ point at the reference documents)."""
        hits = []
        for folder, dirs, files in os.walk(REPO_ROOT):
            rel_folder = Path(folder).relative_to(REPO_ROOT)
            if rel_folder == Path("."):
                dirs[:] = [d for d in dirs if d not in (".git", "openspec")]
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for name in files:
                rel = (rel_folder / name).as_posix()
                if rel in MAY_NAME_OLD or MAY_NAME_OLD_PATTERN.match(rel):
                    continue
                try:
                    text = (REPO_ROOT / rel).read_text(encoding="utf-8")
                except (UnicodeDecodeError, OSError):
                    continue
                for number, line in enumerate(text.splitlines(), 1):
                    if OLD_NAME in line:
                        hits.append("%s:%d" % (rel, number))
        self.assertEqual(hits, [], "files outside openspec/ name WORKFLOW.md:\n%s"
                         % "\n".join(hits))

    def test_template_links_into_the_reference_documents(self):
        """Scenario: The template links into the reference documents."""
        base = main_branch_base()
        text = (REPO_ROOT / "profiles" / "TEMPLATE.md").read_text(encoding="utf-8")
        links = re.findall(r"\]\((%s[^)\s]*)\)" % re.escape(base), text)
        self.assertTrue(links, "profiles/TEMPLATE.md has no link into this repo's main branch")
        wrong, cache = [], {}
        for url in links:
            path, _, anchor = url[len(base):].partition("#")
            if not (path.startswith("docs/reference/")
                    and path[len("docs/reference/"):] in EIGHT_DOCUMENTS):
                wrong.append("%s: not a reference document" % url)
                continue
            if anchor:
                if path not in cache:
                    cache[path] = heading_anchors(REPO_ROOT / path)
                if anchor not in cache[path]:
                    wrong.append("%s: no such heading" % url)
        self.assertEqual(wrong, [], "\n".join(wrong))
        res = run_check_tree()
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)


class TestShipDocument(FaultCase):
    """Requirement: The Ship phase document says what Ship does."""

    SHIP = REFERENCE / "ship.md"

    def test_ship_document_that_opens_a_pull_request_fails(self):
        """Scenario: A Ship document that opens a pull request fails check_tree.py."""
        for sentence in ("Ship opens the pull request.", "Ship opens a pull request."):
            with self.subTest(sentence=sentence):
                copy = TreeCopy(self)
                line = copy.append(self.SHIP, "Phase 4: Ship", [sentence])
                res = run_check_tree(copy.root)
                self.assertFailAt(res, "docs/reference/ship.md:%d" % line)

    def test_ship_document_without_the_ready_mark_fails(self):
        """Scenario: A Ship document without the ready mark fails check_tree.py."""
        copy = TreeCopy(self)
        path = copy.path(self.SHIP)
        if path.exists():
            text = re.sub(r"ready\s+for\s+review", "ready", path.read_text("utf-8"))
        else:
            text = ("# Phase 4: Ship\n\nShip archives the change, pushes the branch and "
                    "marks the draft pull request ready.\n")
        path.write_text(text, "utf-8")
        self.assertNotIn("ready for review", " ".join(text.split()))
        res = run_check_tree(copy.root)
        self.assertFailAt(res, "docs/reference/ship.md", "ready for review")


if __name__ == "__main__":
    unittest.main()
