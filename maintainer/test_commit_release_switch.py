"""Tests for the rule on releases in the section `### Release impact` of the commit skill.

Slice S8 of the change config-form. The expected behaviour comes from the spec of the project
config, the requirement "A key that names a place or a command is the switch of its part":
`repo.rules.release.releases` is the switch of the releases from commit types. Its scenario
"No rule on releases from commit types" says that with no such key the commit skill takes the
type from the kind of the edit. design.md (A key that names a place or a command is its own
switch) says that this is what the old switch did when it was off.

So the paragraph that names the absent key may skip only what gives a type its release
meaning: `Typing:` and `Title check:`. The breaking-change rule and the points `Scope:`,
`Subject:`, `Body:` and `Tests commit:` still hold.

The tests check the scope of the skip by structure, not by exact words. The paragraph of the
absent key is the first paragraph of the section that names `repo.rules.release.releases`
together with words of absence: "is absent", "holds no", "names no", "states no", "without",
"does not hold", "does not name", "does not state", or "no" right before the key.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL = REPO_ROOT / "skills" / "commit" / "SKILL.md"
KEY = "`repo.rules.release.releases`"
ABSENT = re.compile(r"\babsent\b|\b(holds|names|states) no\b|\bwithout\b"
                    r"|\bdoes not (hold|name|state)\b|\bno `repo\.rules\.release\.releases`", re.I)
KIND_OF_EDIT = re.compile(r"\bkind of (the )?edit\b", re.I)
KEEP = ["Squash commit:", "Breaking footer:", "Scope:", "Subject:", "Body:", "Tests commit:"]
SKIPPED = ["Typing:", "Title check:"]
WIDE_SKIP = re.compile(r"rest of (this|the) section|remainder|the whole section|everything (below|after)"
                       r"|the sections? (below|after)|skip (this|the) section", re.I)


def release_impact():
    text = SKILL.read_text(encoding="utf-8")
    start = text.index("### Release impact")
    end = text.index("\n### ", start + 1)
    return text[start:end]


def paragraphs():
    return [p for p in release_impact().split("\n\n") if p.strip()]


def absent_paragraph():
    found = [p for p in paragraphs() if KEY in p and ABSENT.search(p)]
    assert found, "no paragraph of Release impact says what holds when %s is absent" % KEY
    return found[0]


class TestNoRuleOnReleasesFromCommitTypes(unittest.TestCase):
    """Scenario: No rule on releases from commit types."""

    def test_with_no_key_the_type_follows_the_kind_of_the_edit(self):
        self.assertRegex(absent_paragraph(), KIND_OF_EDIT)

    def test_the_section_names_no_switch_of_the_old_form(self):
        sec = release_impact()
        self.assertFalse("parts.commit_type_releases" in sec,
                         "Release impact still names parts.commit_type_releases")
        self.assertFalse("`parts` block" in sec, "Release impact still reads the `parts` block")

    def test_skip_does_not_reach_the_end_of_the_section(self):
        self.assertNotRegex(absent_paragraph(), WIDE_SKIP,
                            "the absent key skips the whole rest of the section")

    def test_the_absent_paragraph_does_not_skip_the_rules_that_stay(self):
        para = absent_paragraph()
        named = [k for k in KEEP if k in para]
        self.assertEqual(named, [], "the paragraph of the absent key names rules that still hold")

    def test_skip_names_what_it_skips(self):
        para = absent_paragraph()
        missing = [k for k in SKIPPED if k not in para]
        self.assertEqual(missing, [], "the paragraph of the absent key must name what is skipped")

    def test_breaking_rule_and_points_stay_unconditional(self):
        sec = release_impact()
        for key in KEEP:
            self.assertIn(key, sec)
        absent = absent_paragraph()
        keep_paras = [p for p in paragraphs() if p is not absent and any(k in p for k in KEEP)]
        self.assertTrue(keep_paras)
        for p in keep_paras:
            self.assertNotIn(KEY, p)
            self.assertNotRegex(p, r"(?i)^\s*otherwise\b",
                                "a rule that stays sits under an Otherwise branch")


if __name__ == "__main__":
    unittest.main()
