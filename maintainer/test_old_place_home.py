"""Tests for the one home of the list of the old places, in maintainer/check_tree.py.

The expected behaviour comes from the change project-config-and-setup and from
maintainer/designs/writing-pass.md, One home: one meaning stands in one place. The spec of
the project config says what an old place is: a rules section of the six, the `Rules file:`
line, or a command line or a gate line outside `i2c.yaml`. The home of that list is the
section What an old place is of skills/setup/CONVERT.md. Each of the three step commands
(idea, build and verify, since merge-explore-propose S2) and of the four skills that read a
rule looks for an old place and points at that section, and
holds no item of the list. A skill other than the home that restates an item fails the tree
check.

`test_no_skill_but_the_home_restates_the_list` reads the real repo. Each other test is a
guard of the tree check itself: it works on a scratch copy and first scrubs every copy of
its phrases there, so it passes before and after the skills hold their final text.
"""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"

HOME = "skills/setup/CONVERT.md"
# The seven files that look for an old place: the three step commands, and the four skills
# that read a rule of the project.
POINTING = ["skills/%s/SKILL.md" % name
            for name in ("idea", "build", "verify",
                         "commit", "pr", "code-review", "domain-modeling")]
# Two more files under skills/ that are not the home: the command that loads the home, and
# a file that is no SKILL.md.
OTHER = ["skills/setup/SKILL.md", "skills/slice-build/CHECKS.md"]

# The three items of the list, each with its name in the tree check.
ITEMS = {
    "OLD-SECTIONS": "a rules section of the six",
    "the `Rules file:` line": "the `Rules file:` line",
    "OLD-LINES": "a command line or a gate line",
}
HEADING = "## What an old place is"
LOOK = "look for an old place"
POINTER = "what an old place is, in the `CONVERT.md` of the `idea-to-code:setup` skill"
# The sentence of the spec (Idea and setup convert the old places), word for
# word: a skill that holds it restates the list.
RESTATED = ("An old place is a rules section of the six in the repo guide or in a rules "
            "file, the `Rules file:` line, or a command line or a gate line outside "
            "`i2c.yaml`.")
ONE_HOME_FAILURE = "only %s holds it" % HOME


@contextmanager
def scratch_tree():
    """A scratch copy of the repo tree."""
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp) / "tree"
        shutil.copytree(REPO_ROOT, tree,
                        ignore=shutil.ignore_patterns(".git", "__pycache__", ".i2c"))
        yield tree


def tree_failures(tree=None):
    """Run the tree check, on the real repo or on a scratch copy; return its FAIL lines."""
    args = [sys.executable, "-I", "-B", str(CHECK_TREE)]
    if tree is not None:
        args += ["--tree", str(tree)]
    res = subprocess.run(args, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    return [line for line in res.stdout.splitlines() if line.startswith("FAIL")]


def failures_in(fails, rel, words):
    """The FAIL lines whose place is the file `rel` and whose text holds `words`.

    A line is `FAIL  <check> [<group>] <file>:<line>  <text>`.
    """
    hits = []
    for line in fails:
        match = re.search(r"\] (\S+):\d+  (.*)$", line)
        if match and match.group(1) == rel and words in match.group(2):
            hits.append(line)
    return hits


def scrub(path, phrases, other_words="words that are no fixed phrase"):
    """Replace each copy of each phrase in a file, in any letter case and line wrap."""
    text = path.read_text(encoding="utf-8")
    for phrase in phrases:
        pattern = r"\s+".join(re.escape(word) for word in phrase.split(" "))
        text = re.sub(pattern, other_words, text, flags=re.IGNORECASE)
    path.write_text(text, encoding="utf-8")


def skill_files(tree):
    return sorted(path for path in (tree / "skills").rglob("*.md"))


def need_pointing(test):
    """A test that writes into the files of POINTING fails on an assertion when one is missing."""
    for rel in POINTING:
        test.assertTrue((REPO_ROOT / rel).is_file(), "%s does not exist" % rel)


class TestTheRealSkills(unittest.TestCase):
    """The owner's decision on the restated list: each of the seven skills holds the pointer
    only, and the list stands in the home alone."""

    def test_no_skill_but_the_home_restates_the_list(self):
        hits = [line for line in tree_failures() if ONE_HOME_FAILURE in line]
        self.assertEqual(hits, [], "a skill other than %s holds an item of the list of the "
                         "old places:\n%s" % (HOME, "\n".join(hits)))


class TestOneHomeOfTheList(unittest.TestCase):
    """Guards of the tree check: the list of the old places has one home."""

    def test_guard_a_skill_that_restates_the_list_fails_the_tree_check(self):
        need_pointing(self)
        with scratch_tree() as tree:
            for path in skill_files(tree):
                if path != tree / HOME:
                    scrub(path, ITEMS.values())
            # Only the home holds the list now, and the home may hold it.
            hits = [line for line in tree_failures(tree) if ONE_HOME_FAILURE in line]
            self.assertEqual(hits, [], "\n".join(hits))
            for rel in POINTING + OTHER:
                path = tree / rel
                path.write_text(path.read_text(encoding="utf-8") + "\n" + RESTATED + "\n",
                                encoding="utf-8")
            fails = tree_failures(tree)
        for rel in POINTING + OTHER:
            for name in ITEMS:
                with self.subTest(file=rel, item=name):
                    want = "%s stands here, and %s" % (name, ONE_HOME_FAILURE)
                    self.assertTrue(failures_in(fails, rel, want),
                                    "no failure names %s in %s:\n%s"
                                    % (name, rel, "\n".join(fails)))
        # The home holds the list, and no failure of this rule names the home.
        self.assertEqual(failures_in(fails, HOME, ONE_HOME_FAILURE), [])

    def test_guard_the_home_without_its_list_fails_the_tree_check(self):
        with scratch_tree() as tree:
            scrub(tree / HOME, [HEADING] + list(ITEMS.values()))
            fails = tree_failures(tree)
        for name in ["OLD-HOME"] + list(ITEMS):
            with self.subTest(phrase=name):
                self.assertTrue(failures_in(fails, HOME, "%s is absent" % name),
                                "no failure names %s in %s:\n%s"
                                % (name, HOME, "\n".join(fails)))

    def test_guard_a_list_before_its_heading_fails_the_tree_check(self):
        # The pointer of a skill names the section, so the list stands under its heading.
        with scratch_tree() as tree:
            path = tree / HOME
            text = path.read_text(encoding="utf-8")
            self.assertIn(HEADING + "\n", text)
            text = text.replace(HEADING + "\n", "## The old lines\n")
            path.write_text(text + "\n" + HEADING + "\n\nSee the list above.\n",
                            encoding="utf-8")
            fails = tree_failures(tree)
        for name in ITEMS:
            with self.subTest(item=name):
                want = "%s stands here, before OLD-HOME" % name
                self.assertTrue(failures_in(fails, HOME, want),
                                "no failure names %s before the heading:\n%s"
                                % (name, "\n".join(fails)))


class TestThePointer(unittest.TestCase):
    """Guards of the tree check: each of the seven files looks for an old place and points
    at the section What an old place is of `CONVERT.md` of the setup skill."""

    def test_guard_a_file_without_the_look_or_the_pointer_fails_the_tree_check(self):
        need_pointing(self)
        with scratch_tree() as tree:
            for rel in POINTING:
                scrub(tree / rel, [LOOK, POINTER])
            fails = tree_failures(tree)
        for rel in POINTING:
            for name in ("START-OLD", "OLD-POINTER"):
                with self.subTest(file=rel, phrase=name):
                    self.assertTrue(failures_in(fails, rel, "%s is absent" % name),
                                    "no failure names %s in %s:\n%s"
                                    % (name, rel, "\n".join(fails)))


if __name__ == "__main__":
    unittest.main()
