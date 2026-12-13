"""Tests for the start of a step command.

The tree check no longer holds the start of a step command to its fixed phrases (change
testing-optimization, "The tree check fails on no wording"), so no test runs it on a scratch
copy without the stop or with the checks of the start out of order.

The change config-form adds one rule to the start of the three step commands (project-config:
A step command shows the news of the check script): a line of the check script that starts with
`news:` is shown in the first answer, and the command goes on. The start of a step command is
its text after the frontmatter, up to its first `## ` heading or its first numbered step.
"""

import unittest
from pathlib import Path

from maintainer.test_inbox_skill import has_sentence, read

REPO_ROOT = Path(__file__).resolve().parent.parent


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
