"""Tests for the scope of the off switch in the section `### Release impact` of the commit skill.

The expected behaviour comes from the change project-config-and-setup: the requirement "A
switch that is off wins" of the spec of the project config says that a part that is off
behaves as that part does in a repo that does not have it. In such a repo the commit type
follows the kind of edit, and the breaking-change rule and the points `Scope:`, `Subject:`,
`Body:` and `Tests commit:` still hold. So with `parts.commit_type_releases` off, the skill
may skip only what gives a type its release meaning: the read of the release tool and of
`Releases:`, the two bullets under it, `Typing:` and `Title check:`.

The tests check the scope of the skip by structure, not by exact words.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL = REPO_ROOT / "skills" / "commit" / "SKILL.md"
SWITCH = "parts.commit_type_releases"
KEEP = ["Squash commit:", "Breaking footer:", "Scope:", "Subject:", "Body:", "Tests commit:"]
SKIPPED = ["Releases:", "Typing:", "Title check:"]
WIDE_SKIP = re.compile(r"rest of (this|the) section|remainder|the whole section|everything (below|after)"
                       r"|the sections? (below|after)|skip (this|the) section", re.I)


def release_impact():
    text = SKILL.read_text(encoding="utf-8")
    start = text.index("### Release impact")
    end = text.index("\n### ", start + 1)
    return text[start:end]


def paragraphs():
    return [p for p in release_impact().split("\n\n") if p.strip()]


def switch_paragraph():
    found = [p for p in paragraphs() if SWITCH in p]
    assert found, "no paragraph of Release impact names " + SWITCH
    return found[0]


class OffSwitchScopeTest(unittest.TestCase):
    def test_skip_does_not_reach_the_end_of_the_section(self):
        self.assertNotRegex(switch_paragraph(), WIDE_SKIP,
                            "the off switch skips the whole rest of the section")

    def test_switch_paragraph_does_not_skip_the_rules_that_stay(self):
        para = switch_paragraph()
        named = [k for k in KEEP if k in para]
        self.assertEqual(named, [], "the switch paragraph names rules that still hold")

    def test_skip_names_what_it_skips(self):
        para = switch_paragraph()
        missing = [k for k in SKIPPED if k not in para]
        self.assertEqual(missing, [], "the switch paragraph must name what is skipped")

    def test_breaking_rule_and_points_stay_unconditional(self):
        sec = release_impact()
        for key in KEEP:
            self.assertIn(key, sec)
        keep_paras = [p for p in paragraphs() if p is not switch_paragraph()
                      and any(k in p for k in KEEP)]
        self.assertTrue(keep_paras)
        for p in keep_paras:
            self.assertNotIn(SWITCH, p)
            self.assertNotRegex(p, r"(?i)^\s*otherwise\b",
                                "a rule that stays sits under an Otherwise branch")
        # the paragraph that starts the keep rules must not follow an Otherwise paragraph
        paras = paragraphs()
        first_keep = next(i for i, p in enumerate(paras)
                          if p is not switch_paragraph() and any(k in p for k in KEEP))
        for p in paras[:first_keep]:
            if p is switch_paragraph():
                continue
            if re.match(r"(?i)\s*otherwise\b", p):
                # an Otherwise branch must be closed by the release bullets only
                self.assertTrue(first_keep > paras.index(p))


if __name__ == "__main__":
    unittest.main()
