"""Tests for the rules of a project in i2c.yaml: the list of keys and the tree check.

The expected values come from the change project-config-and-setup: its spec of the
project config, its design (The keys of the rules block) and examples/i2c.yaml, which
shows every key with its default. The change config-form gave the file its new form, with
the rules under `repo.rules`.
"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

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
