"""Tests for the start of a step command and the stop that names the setup command, in
maintainer/check_tree.py.

The expected behaviour comes from the change project-config-and-setup. Its spec of the
project config says that build, verify and a method skill that runs alone stop at an old
place and name `/idea-to-code:setup`, and slice S5 says that a scratch copy of the tree with
the stop removed from one of them fails the tree check. Its design (The start of a step
command) says that each step command makes three checks before its first other write, in
this order: the old places, the file, the check script. Each test is a guard of the tree
check itself: it scrubs every copy of its phrases from the scratch copy first, so it passes
before and after the skills hold them.

The change config-form adds one rule to the start of the three step commands (project-config:
A step command shows the news of the check script): a line of the check script that starts with
`news:` is shown in the first answer, and the command goes on. The start of a step command is
its text after the frontmatter, up to its first `## ` heading or its first numbered step.
"""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from maintainer.test_inbox_skill import has_sentence, read

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"
STOP = "stop and name `/idea-to-code:setup`"
OTHER_WORDS = "halt and point at the setup command"
# The six files that hold the stop: two step commands that do not convert, and the four
# skills that read a rule of the project.
FILES = [Path("skills") / name / "SKILL.md"
         for name in ("build", "verify", "commit", "pr", "code-review", "domain-modeling")]


def scrub(text):
    """Replace each copy of the stop, with a small or a capital first letter."""
    for form in (STOP, STOP[:1].upper() + STOP[1:]):
        text = text.replace(form, OTHER_WORDS)
    return text


class TestStopNamesSetup(unittest.TestCase):
    """Slice S5, Done when: a scratch copy with the stop removed from one file fails."""

    def test_guard_a_file_without_the_stop_fails_the_tree_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / "tree"
            shutil.copytree(REPO_ROOT, tree,
                            ignore=shutil.ignore_patterns(".git", "__pycache__", ".i2c"))
            for rel in FILES:
                with self.subTest(file=str(rel)):
                    path = tree / rel
                    original = path.read_text(encoding="utf-8")
                    path.write_text(scrub(original), encoding="utf-8")
                    try:
                        res = subprocess.run(
                            [sys.executable, "-I", "-B", str(CHECK_TREE), "--tree", str(tree)],
                            cwd=REPO_ROOT, capture_output=True, text=True, check=False,
                        )
                    finally:
                        path.write_text(original, encoding="utf-8")
                    self.assertEqual(res.returncode, 1, res.stdout)
                    hits = [line for line in res.stdout.splitlines()
                            if line.startswith("FAIL") and str(rel) in line
                            and "STOP-SETUP is absent" in line]
                    self.assertTrue(hits, "no failure names STOP-SETUP in %s:\n%s"
                                    % (rel, res.stdout))


# The three checks of the start, in the order of the design, and the first write of a step
# command: the run folder.
OLD = "First, look for an old place."
FILE = "With no `i2c.yaml` at the root of the repo, stop."
CALL = "Then run `python3 <folder of the setup skill>/check_config.py --root <root of the repo>`."
START_PHRASES = {
    "look for an old place": "search the former homes",
    "no `i2c.yaml` at the root of the repo": "the config file missing",
    "python3 <folder of the setup skill>/check_config.py --root <root of the repo>":
        "the config checker",
}
COMMAND = Path("skills") / "build" / "SKILL.md"


def order_fails(lines_in, place):
    """Run the tree check on a scratch copy whose build command holds `lines_in`.

    Each phrase of START_PHRASES that the real command holds is first replaced by other
    words. `place` is "top" (right after the frontmatter, before the run folder) or "end"
    (the last lines, after the run folder). Returns the order failures of check 1 in the
    build command.
    """
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp) / "tree"
        shutil.copytree(REPO_ROOT, tree,
                        ignore=shutil.ignore_patterns(".git", "__pycache__", ".i2c"))
        path = tree / COMMAND
        text = path.read_text(encoding="utf-8")
        for phrase, other in START_PHRASES.items():
            for form in (phrase, phrase[:1].upper() + phrase[1:]):
                text = text.replace(form, other)
        lines = text.split("\n")
        block = "\n" + "\n\n".join(lines_in) + "\n"
        if place == "top":
            lines.insert(lines.index("---", 1) + 1, block)
        else:
            lines.append(block)
        path.write_text("\n".join(lines), encoding="utf-8")
        res = subprocess.run(
            [sys.executable, "-I", "-B", str(CHECK_TREE), "--tree", str(tree)],
            cwd=REPO_ROOT, capture_output=True, text=True, check=False,
        )
    return [line for line in res.stdout.splitlines()
            if line.startswith("FAIL  check 1 ") and str(COMMAND) in line
            and "stands here, before" in line]


class TestStartOrder(unittest.TestCase):
    """Slice S5, Done when: each step command holds the three checks of its start in their
    order, before its first other write."""

    def test_guard_the_three_checks_in_order_before_the_run_folder_pass(self):
        self.assertEqual(order_fails([OLD, FILE, CALL], "top"), [])

    def test_guard_the_file_before_the_old_places_fails(self):
        fails = order_fails([FILE, OLD, CALL], "top")
        self.assertTrue([line for line in fails if "START-FILE stands here, before START-OLD"
                         in line], fails)

    def test_guard_the_check_script_before_the_file_fails(self):
        fails = order_fails([OLD, CALL, FILE], "top")
        self.assertTrue([line for line in fails if "CHECK-CALL stands here, before START-FILE"
                         in line], fails)

    def test_guard_the_three_checks_after_the_run_folder_fail(self):
        fails = order_fails([OLD, FILE, CALL], "end")
        for name in ("START-OLD", "START-FILE", "CHECK-CALL"):
            self.assertTrue([line for line in fails if "RUN stands here, before %s" % name
                             in line], fails)


def start_of(rel):
    """The start of a step command: the text after the frontmatter, up to the first `## `
    heading or the first numbered step ('' when the file is missing)."""
    text = read(REPO_ROOT / rel)
    body = text.split("---", 2)[-1] if text.startswith("---") else text
    lines = []
    for line in body.splitlines():
        if line.startswith("## ") or line.startswith("1. "):
            break
        lines.append(line)
    return "\n".join(lines)


NEWS = (r"\bnews:", r"first answer", r"\bgo(es)? on\b|\bcontinues?\b")


class TestNewsInTheFirstAnswer(unittest.TestCase):
    """config-form S7, scenario A build in a repo that is behind: the first answer holds the
    line of news, and the command goes on."""

    def assertNews(self, rel):
        self.assertTrue(has_sentence(start_of(rel), *NEWS),
                        "no sentence of the start of %s holds all of %s" % (rel, NEWS))

    def test_the_idea_command_shows_the_news_in_its_first_answer_and_goes_on(self):
        self.assertNews("skills/idea/SKILL.md")

    def test_the_build_command_shows_the_news_in_its_first_answer_and_goes_on(self):
        self.assertNews("skills/build/SKILL.md")

    def test_the_verify_command_shows_the_news_in_its_first_answer_and_goes_on(self):
        self.assertNews("skills/verify/SKILL.md")

    def test_guard_the_start_of_each_step_command_holds_the_check_script(self):
        # The start that the tests above read holds the call of the check script, so a sentence
        # on its news stands in the right part of the file.
        for rel in ("skills/idea/SKILL.md", "skills/build/SKILL.md", "skills/verify/SKILL.md"):
            with self.subTest(file=rel):
                self.assertIn("check_config.py --root", start_of(rel))


if __name__ == "__main__":
    unittest.main()
