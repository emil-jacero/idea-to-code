"""Tests for the checks that maintainer/check_tree.py keeps and drops (change testing-optimization, slice S3).

Requirements of the tree-check spec: "The tree check keeps only checks that a tool, a link or a
leak guard relies on", "The tree check fails on no wording" and "The tree check keeps its leak
guards". Each test runs `maintainer/check_tree.py --tree` as a command on a copy of the repo tree
(the files git would commit, less `maintainer/`) with one planted fault, and reads the exit code
and the `FAIL` lines: `FAIL  <check>  [<group>] <file>:<line>  <text>`.

A test of a kept check is a guard: the check fires before the change and must still fire after
it. A test of a dropped check is red until the check is gone.
"""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from maintainer.test_reference_docs import CHECK_TREE, REPO_ROOT, TreeCopy, run_check_tree

# A line with a local path to the home folder of a user (spec, "A local path in a skill").
LOCAL_PATH_LINE = "The notes stand in /home/someone/notes.txt on the laptop."

# A made-up word for the private list; no file of the repo holds it.
PRIVATE_WORD = "Zorblaxcorp"

# The sentence of docs/reference/setup.md that names the four step commands (spec, "A missing
# fixed phrase passes"; the change phases-review-ship made it four). Its first words are enough to
# find it; it wraps over lines.
STEP_COMMANDS_SENTENCE = re.compile(
    r"The\s+four\s+step\s+commands\s+and\s+the\s+setup\s+command\s+ship\s+in\s+the\s+plugin:"
    r".*?named\s+`verify`\.", re.S)

# A string of the retired list of the tree check before this change.
RETIRED_LINE = "Write the message to a file, then run git commit -F with it."


def parse_fail(line: str) -> tuple[str, str]:
    """(place, text) of a FAIL line; the place is `<file>:<line>`."""
    match = re.match(r"FAIL\s+.*?\[[^\]]*\]\s+(\S+)\s+(.*)$", line)
    if not match:
        return "", line
    return match.group(1), match.group(2)


def fails(res: subprocess.CompletedProcess[str]) -> list[tuple[str, str]]:
    return [parse_fail(line) for line in res.stdout.splitlines() if line.startswith("FAIL")]


def shown(res: subprocess.CompletedProcess[str]) -> str:
    return "\n".join(line for line in res.stdout.splitlines() if line.startswith("FAIL")) \
        or res.stdout + res.stderr


def append_line(path: Path, line: str) -> int:
    """Append one line after a blank line; return its line number."""
    text = path.read_text(encoding="utf-8")
    if not text.endswith("\n"):
        text += "\n"
    text += "\n"
    number = text.count("\n") + 1
    path.write_text(text + line + "\n", encoding="utf-8")
    return number


def remove_step_commands_sentence(copy: TreeCopy) -> None:
    path = copy.path("docs/reference/setup.md")
    text, count = STEP_COMMANDS_SENTENCE.subn("", path.read_text(encoding="utf-8"), count=1)
    if count != 1:
        raise AssertionError("docs/reference/setup.md holds no sentence that names the four "
                             "step commands: the fixture is wrong")
    path.write_text(text, encoding="utf-8")


def plant_retired_string(copy: TreeCopy) -> None:
    append_line(copy.path("skills/tdd/SKILL.md"), RETIRED_LINE)


def break_stage_list(copy: TreeCopy) -> None:
    """Take Stage 5 out of the stage list of docs/reference/build.md."""
    path = copy.path("docs/reference/build.md")
    lines = path.read_text(encoding="utf-8").splitlines()
    kept = [line for line in lines if not re.match(r"\d+\. \[Stage 5: ", line)]
    if len(kept) != len(lines) - 1:
        raise AssertionError("the stage list of build.md holds no item `Stage 5`: the fixture "
                             "is wrong")
    path.write_text("\n".join(kept) + "\n", encoding="utf-8")


class Case(unittest.TestCase):
    def assertFailsAt(self, res, place_prefix: str, *in_line: str) -> None:
        """Exit non-zero, and a FAIL line whose place starts with `place_prefix` and whose
        whole line holds each of `in_line`."""
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        hits = [(place, text) for place, text in fails(res)
                if place.startswith(place_prefix)
                and all(part in place + " " + text for part in in_line)]
        self.assertTrue(hits, "no FAIL line at %r holds %r; FAIL lines:\n%s"
                        % (place_prefix, in_line, shown(res)))

    def assertNoFailIn(self, res, rel: str) -> None:
        named = ["%s  %s" % pair for pair in fails(res) if pair[0].startswith(rel + ":")]
        self.assertEqual(named, [], "the tree check fails on %s:\n%s" % (rel, "\n".join(named)))


class TheKeptChecksStillFail(Case):
    """Requirement: The tree check keeps only checks that a tool, a link or a leak guard relies
    on. Each test is a guard: the check fires before the change too."""

    def test_a_manifest_that_does_not_parse(self):
        """Guard. Scenario: A manifest that does not parse.

        Fails when: the manifest check is dropped or reads no JSON, so a broken
        `.claude-plugin/plugin.json` gives no FAIL line that names it.
        """
        copy = TreeCopy(self)
        copy.path(".claude-plugin/plugin.json").write_text('{ "name": "idea-to-code",\n',
                                                           encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertFailsAt(res, ".claude-plugin/plugin.json:")

    def test_a_dead_link_fails(self):
        """Guard. Scenario: A dead link fails.

        Fails when: the link check is dropped, or its FAIL line names no file, line or link.
        """
        copy = TreeCopy(self)
        target = "../../skills/slice-build/MISSING.md"
        line = append_line(copy.path("docs/reference/build.md"),
                           "See [the missing file](%s)." % target)
        res = run_check_tree(copy.root)
        self.assertFailsAt(res, "docs/reference/build.md:%d" % line, target)

    def test_a_step_command_whose_name_differs_from_its_folder(self):
        """Guard. Scenario: A step command whose name differs from its folder.

        Fails when: the front-matter check of the step commands goes with their wording
        checks, so `name: builds` in `skills/build/SKILL.md` passes.
        """
        copy = TreeCopy(self)
        path = copy.path("skills/build/SKILL.md")
        text, count = re.subn(r"(?m)^name: build$", "name: builds", path.read_text("utf-8"),
                              count=1)
        self.assertEqual(count, 1, "skills/build/SKILL.md holds no line `name: build`")
        path.write_text(text, encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertFailsAt(res, "skills/build/SKILL.md:")

    def test_a_version_that_differs_between_its_places(self):
        """Guard. Scenario: A version that differs between its places.

        Fails when: the version check is dropped, or its FAIL line does not name both
        `skills/setup/check_config.py` and `examples/i2c.yaml`.
        """
        copy = TreeCopy(self)
        path = copy.path("skills/setup/check_config.py")
        text = path.read_text(encoding="utf-8")
        match = re.search(r"(?m)^CURRENT_VERSION = (\d+)$", text)
        self.assertIsNotNone(match, "skills/setup/check_config.py holds no CURRENT_VERSION")
        changed = int(match.group(1)) + 40
        path.write_text(text[:match.start()] + "CURRENT_VERSION = %d" % changed
                        + text[match.end():], encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        both = [pair for pair in fails(res)
                if "examples/i2c.yaml" in " ".join(pair)
                and "skills/setup/check_config.py" in " ".join(pair)]
        self.assertTrue(both, "no FAIL line names both places; FAIL lines:\n%s" % shown(res))

    def test_a_skill_folder_is_missing(self):
        """Guard. Scenario: A skill folder is missing.

        Fails when: the check of the skill folders is dropped, so a tree without
        `skills/verify/` gives no FAIL line that names `skills/verify`.
        """
        copy = TreeCopy(self)
        shutil.rmtree(copy.path("skills/verify"))
        res = run_check_tree(copy.root)
        self.assertNotEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        named = [pair for pair in fails(res) if "skills/verify" in " ".join(pair)]
        self.assertTrue(named, "no FAIL line names skills/verify; FAIL lines:\n%s" % shown(res))


class TheLeakGuardsStillFail(Case):
    """Requirement: The tree check keeps its leak guards. Each test is a guard."""

    def test_a_local_path_in_a_skill(self):
        """Guard. Scenario: A local path in a skill.

        Fails when: the leak guard of local paths is weakened, so `skills/idea/SKILL.md`
        with a home folder gives no FAIL line at that file and line.
        """
        copy = TreeCopy(self)
        line = append_line(copy.path("skills/idea/SKILL.md"), LOCAL_PATH_LINE)
        res = run_check_tree(copy.root)
        self.assertFailsAt(res, "skills/idea/SKILL.md:%d" % line)

    def test_a_local_path_in_a_document_outside_skills(self):
        """Guard. Scenario: A local path in a document outside skills.

        Fails when: the leak guard reads only `skills/`, so `docs/reference/setup.md` with a
        home folder passes.
        """
        copy = TreeCopy(self)
        append_line(copy.path("docs/reference/setup.md"), LOCAL_PATH_LINE)
        res = run_check_tree(copy.root)
        self.assertFailsAt(res, "docs/reference/setup.md:")

    def test_a_private_word(self):
        """Guard. Scenario: A private word.

        The private list stands beside the script, so the test runs a copy of the script
        with a private list of one word. Fails when: the guard of the private list is
        dropped, so `README.md` with that word passes.
        """
        copy = TreeCopy(self)
        line = append_line(copy.path("README.md"), "The plugin was tried at %s." % PRIVATE_WORD)
        # Without the list the word is no leak: the failure below comes from the list.
        self.assertNoFailIn(run_check_tree(copy.root), "README.md")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        script_dir = Path(tmp.name) / "maintainer"
        script_dir.mkdir()
        shutil.copy2(CHECK_TREE, script_dir / "check_tree.py")
        (script_dir / "private-words.txt").write_text("client\t%s\n" % PRIVATE_WORD,
                                                       encoding="utf-8")
        res = subprocess.run(
            [sys.executable, "-I", "-B", str(script_dir / "check_tree.py"),
             "--tree", str(copy.root)],
            cwd=REPO_ROOT, capture_output=True, text=True, check=False)
        self.assertFailsAt(res, "README.md:%d" % line, PRIVATE_WORD)


class TheTreeCheckFailsOnNoWording(Case):
    """Requirement: The tree check fails on no wording. Red until the dropped checks are gone."""

    def test_a_missing_fixed_phrase_passes(self):
        """Scenario: A missing fixed phrase passes.

        Fails when: the check of fixed phrases stays, so `docs/reference/setup.md` without
        the sentence that names the four step commands gives a FAIL line at that file.
        """
        copy = TreeCopy(self)
        remove_step_commands_sentence(copy)
        res = run_check_tree(copy.root)
        self.assertNoFailIn(res, "docs/reference/setup.md")

    def test_a_retired_string_passes(self):
        """Requirement: The tree check fails on no wording (a retired string).

        Fails when: the check of retired strings stays, so `git commit -F` in a skill gives a
        FAIL line at that file.
        """
        copy = TreeCopy(self)
        plant_retired_string(copy)
        res = run_check_tree(copy.root)
        self.assertNoFailIn(res, "skills/tdd/SKILL.md")

    def test_a_broken_stage_list_passes(self):
        """Requirement: The tree check fails on no wording (a list of stages).

        Fails when: the stage-list check of the phase documents stays, so a `build.md` whose
        list leaves out Stage 5 gives a FAIL line at that file.
        """
        copy = TreeCopy(self)
        break_stage_list(copy)
        res = run_check_tree(copy.root)
        self.assertNoFailIn(res, "docs/reference/build.md")

    def test_a_dash_passes(self):
        """Requirement: The tree check fails on no wording (a dash).

        Fails when: a check of names and dashes stays, or a leak check still counts a dash
        as a leak, so an em dash in `README.md` gives a FAIL line at that file.
        """
        copy = TreeCopy(self)
        append_line(copy.path("README.md"), "The flow has four phases \u2014 and no more.")
        res = run_check_tree(copy.root)
        self.assertNoFailIn(res, "README.md")

    def test_a_glossary_without_a_term_passes(self):
        """Requirement: The tree check fails on no wording (a glossary term).

        Fails when: the glossary check stays, so a `GLOSSARY.md` without the entry `Refine`
        gives a FAIL line at that file.
        """
        copy = TreeCopy(self)
        path = copy.path("GLOSSARY.md")
        text, count = re.subn(r"(?m)^\*\*Refine\*\*:[^\n]*\n(?:[^\n]+\n)*\n*", "",
                              path.read_text(encoding="utf-8"), count=1)
        self.assertEqual(count, 1, "GLOSSARY.md holds no entry `**Refine**:`")
        path.write_text(text, encoding="utf-8")
        res = run_check_tree(copy.root)
        self.assertNoFailIn(res, "GLOSSARY.md")


class TheDoneWhenOfTheSlice(Case):
    """Done when of S3: on a copy with no fixed phrase, a retired string and a broken stage list
    the tree check reports no failure. (The dead link, the bad manifest and the local path are
    the guards above.)"""

    def test_a_copy_with_three_wording_faults_reports_no_failure(self):
        """Fails when: any of the checks of fixed phrases, retired strings or stage lists
        stays, so the copy gives a FAIL line or exits non-zero."""
        copy = TreeCopy(self)
        remove_step_commands_sentence(copy)
        plant_retired_string(copy)
        break_stage_list(copy)
        res = run_check_tree(copy.root)
        self.assertEqual(fails(res), [], "FAIL lines:\n%s" % shown(res))
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)


if __name__ == "__main__":
    unittest.main()
