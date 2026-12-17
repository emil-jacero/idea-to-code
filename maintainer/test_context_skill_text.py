"""Tests of the text of skills/context/SKILL.md, the skill idea-to-code:context (slice S1 of
context-reconcile).

Expected values come from the delta spec context-skills of the change ("The skill names each
rule") and from the eight rules of the section The skill text of docs/design/context-system.md,
with the command names of the interface sheet of the change (design.md, "The skill text").

A rule counts as named when one block of the text (a paragraph, or an item of a list) holds the
words of the rule and the command that follows it: a command named in one place and the rule
in another does not count.

Assumptions: the words and the command that stand for each rule are those of RULES below; the
command of a thread link is `context-record add event` with `--kind thread`, the one way the
record command writes an event of that kind.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "context" / "SKILL.md"

# Each rule: its name in the spec, the commands that must stand in its block, the words that must.
RULES = (
    ("a question before it is shown",
     ("context-record add question", "context-print cards"), ("question", "before")),
    ("a decision for every choice",
     ("context-record add decision",), ("decision", "choice", "doubt")),
    ("an owner answer typed in the chat",
     ("context-record answer",), ("owner", "chat")),
    ("a want, like or correction said plainly",
     ("context-record add",), ("want", "like", "correction", "owner")),
    ("a lead for every finding that Verify does not act on",
     ("context-record add lead",), ("verify",)),
    ("the start and the end of a step",
     ("context-print resume", "context-record add event"), ("started", "ended", "stopped")),
    ("the link of the thread",
     ("context-record add event", "--kind thread"), ("thread", "inbox")),
    ("the read of the Inbox before it acts on a reply",
     ("context-inbox read",), ("reply",)),
)


def blocks(text):
    """The paragraphs of a text, each item of a list as a block of its own."""
    found = []
    current = []
    for line in text.splitlines():
        if not line.strip():
            if current:
                found.append("\n".join(current))
            current = []
            continue
        if re.match(r"\s*(?:[-*]|\d+\.)\s", line) and current:
            found.append("\n".join(current))
            current = []
        current.append(line)
    if current:
        found.append("\n".join(current))
    return found


def names_rule(text, commands, words):
    """True when one block of `text` holds each command and each word of a rule."""
    for block in blocks(text):
        if all(command in block for command in commands) and all(
                re.search(r"\b%s\b" % re.escape(word), block, re.IGNORECASE) for word in words):
            return True
    return False


class SkillNamesEachRuleTest(unittest.TestCase):
    """Requirement The skill idea-to-code:context is the one home of the rules."""

    def test_the_skill_names_each_rule(self):
        """Scenario: The skill names each rule
        Fails when: skills/context/SKILL.md is missing, or one of the eight rules has no block of
        the text that holds its words and the command that follows it.
        """
        self.assertTrue(SKILL.is_file(), "no file skills/context/SKILL.md")
        text = SKILL.read_text(encoding="utf-8")
        self.assertEqual(len(RULES), 8)
        for name, commands, words in RULES:
            with self.subTest(rule=name):
                self.assertTrue(names_rule(text, commands, words),
                                "no block names the rule %r with %s" % (name, " and ".join(commands)))


if __name__ == "__main__":
    unittest.main()
