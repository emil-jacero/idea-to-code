"""Tests for the rules of a project in i2c.yaml: the list of keys and the tree check.

The expected values come from the change project-config-and-setup: its spec of the
project config, its design (The keys of the rules block) and examples/i2c.yaml, which
shows every key with its default. The change config-form gave the file its new form, with
the rules under `repo.rules`.
"""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

from maintainer.test_inbox_skill import has_sentence

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"
EXAMPLE = REPO_ROOT / "examples" / "i2c.yaml"
CONFIG_DOC = REPO_ROOT / "skills" / "setup" / "CONFIG.md"

# The old lookup sentence of the four skills that read a rule, word for word from the
# Project rules part before this change.
OLD_LOOKUP = (
    "A section is a heading of that exact name in the repo guide (`AGENTS.md`, else "
    "`CLAUDE.md`), or in the file that the guide names on its `Rules file:` line."
)


def key_paths(block, prefix=""):
    """The dotted path of each key of the example file.

    A list is a value, not a block. The lists `added` and `read` of a section and the
    keys under `repo.rules.own` are not listed: CONFIG.md names `added`, `read` and
    `repo.rules.own` once (the fixed phrases of check 1 cover them).
    """
    paths = []
    for key, value in block.items():
        if key in ("added", "read"):
            continue
        path = prefix + key
        paths.append(path)
        if isinstance(value, dict) and path != "repo.rules.own":
            paths.extend(key_paths(value, path + "."))
    return paths


class TestConfigDocListsEveryKey(unittest.TestCase):
    """Task 2.2: skills/setup/CONFIG.md lists every key of i2c.yaml."""

    def test_each_key_of_the_example_stands_as_a_dotted_code_span(self):
        self.assertTrue(CONFIG_DOC.is_file(), "skills/setup/CONFIG.md is missing")
        text = CONFIG_DOC.read_text(encoding="utf-8")
        example = yaml.safe_load(EXAMPLE.read_text(encoding="utf-8"))
        paths = key_paths(example)
        # The example holds the version, the required switches, the commands and the rules
        # sections of the design of config-form.
        for must in ("version", "global.plannotator", "repo.specs", "repo.side_steps",
                     "repo.gates.plan", "repo.gates.result", "repo.commands.test_files",
                     "repo.rules.pull_request.word_cap", "repo.rules.merge",
                     "repo.rules.written_standards", "repo.rules.own"):
            self.assertIn(must, paths)
        missing = [path for path in paths if "`%s`" % path not in text]
        self.assertEqual(missing, [], "CONFIG.md names no code span for these keys")


# The keys whose presence turns a part on. The seven keys of the requirement "A key that names
# a place or a command is the switch of its part", and the decision home of the requirement
# "The offers to write a term or a decision follow the places" (project-config of config-form).
SWITCH_KEYS = [
    "repo.glossary", "repo.adr_folder", "repo.openspec_store", "repo.tracker",
    "repo.commands.slice_check", "repo.commands.test_check", "repo.rules.release.releases",
    "repo.rules.decision_records.decision_home",
]

# A text that says that the repo has no such part: the two texts that the example of the old
# form wrote as the default of `releases` and `decision_home`, "Types carry no release
# meaning, ..." and "No decision home.", and any text that starts with "No".
SAYS_NONE = re.compile(r"(?i)^\s*no\b|\bno release meaning\b")

MISSING = object()


def value_at(block, dotted):
    """The value at the dotted path of the block, or `MISSING` when a key of the path is absent."""
    for key in dotted.split("."):
        if not isinstance(block, dict) or key not in block:
            return MISSING
        block = block[key]
    return block


class TestTheExampleShowsNoSwitchThatSaysNone(unittest.TestCase):
    """Verify finding 1 of config-form. Requirements (project-config): A key that names a place
    or a command is the switch of its part; The offers to write a term or a decision follow
    the places. A present key means that the repo has the part, so the example holds no such
    key with a text that says the part is absent. The example may show such a key in a
    comment, or with a placeholder value, as it shows the places."""

    def test_no_switch_key_of_the_example_holds_a_text_that_says_none(self):
        example = yaml.safe_load(EXAMPLE.read_text(encoding="utf-8"))
        for key in SWITCH_KEYS:
            with self.subTest(key=key):
                value = value_at(example, key)
                if value is MISSING or not isinstance(value, str):
                    continue
                self.assertNotRegex(
                    value, SAYS_NONE,
                    "examples/i2c.yaml holds `%s`, and a present key turns its part on, but "
                    "its value says the repo has none" % key)

    def test_guard_the_header_names_the_switch_of_a_part(self):
        # Guard: the comments of the example say that a key that names a place or a command is
        # the switch of its part, and that a deleted key means no such part.
        # The comment lines of the file that start at its first column, joined, so that a
        # sentence may run over two lines.
        header = " ".join(line.lstrip("# ") for line in
                          EXAMPLE.read_text(encoding="utf-8").splitlines()
                          if line.startswith("#"))
        self.assertTrue(has_sentence(header, r"switch of its part"),
                        "the comments of examples/i2c.yaml do not name the switch of a part")
        self.assertTrue(has_sentence(header, r"\bdelete\b", r"no such part"),
                        "the comments of examples/i2c.yaml do not say that a deleted switch key "
                        "means no such part")


class TestOldLookupFailsTheTreeCheck(unittest.TestCase):
    """Slice S2, Done when: a scratch copy of the tree with the old lookup in one skill
    fails the tree check, and the failure names that skill."""

    def test_old_lookup_in_the_commit_skill_fails(self):
        # Guard: RETIRED in check_tree.py catches the old sentence, so this test can pass
        # before the skills change.
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / "tree"
            shutil.copytree(REPO_ROOT, tree,
                            ignore=shutil.ignore_patterns(".git", "__pycache__", ".i2c"))
            skill = tree / "skills" / "commit" / "SKILL.md"
            lines = skill.read_text(encoding="utf-8").split("\n")
            heading = lines.index("## Project rules")
            lines.insert(heading + 1, "\n" + OLD_LOOKUP)
            skill.write_text("\n".join(lines), encoding="utf-8")
            res = subprocess.run(
                [sys.executable, "-I", "-B", str(CHECK_TREE), "--tree", str(tree)],
                cwd=REPO_ROOT, capture_output=True, text=True, check=False,
            )
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        hits = [line for line in res.stdout.splitlines()
                if line.startswith("FAIL  check 4")
                and "skills/commit/SKILL.md" in line
                and "the file that the guide names on its `Rules file:` line" in line]
        self.assertTrue(hits, res.stdout)


if __name__ == "__main__":
    unittest.main()
