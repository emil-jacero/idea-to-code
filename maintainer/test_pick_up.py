"""Tests for slice S4 of merge-explore-propose: the claim check of the build at pick-up.

The seam is the skill text of skills/build/ and skills/slice-build/, read by unit tests. No test
runs a build. The requirement is "The build checks the claims of the change before its first
slice" of the question-ledger spec; the refine that a changed mark names is tested in
maintainer/test_idea_skill.py.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence, as in maintainer/test_idea_skill.py: a sentence ends at a full
  stop, at a question or exclamation mark, or at the end of a line. A test looks for one sentence
  that holds every key pattern of its rule, case ignored. Removing that sentence turns the test
  red. "The build text" is skills/build/SKILL.md and skills/slice-build/SKILL.md together.
- The build runs `ledger.py claims check` with `--run` on the change folder,
  `openspec/changes/<change>/` (after the write stage the ledger lives there), and the sentence
  that says so names `claims check`, `--run` and the change folder (the words `change folder` or
  the path `openspec/changes/<change>`; `<name>` stands for `<change>` too).
- Before the first slice: the claim check stands in the section `## Before the first slice` of
  skills/slice-build/SKILL.md, or in skills/build/SKILL.md before the sentence that loads
  `idea-to-code:slice-build` and follows it. Either way it comes before the test writer of the
  first slice.
- A claim that the check lists is looked up again with `claim update`. When the new lookup gives
  the same mark, the build goes on. When it gives another mark, the build writes no test, names
  the claim and `/idea-to-code:idea <change>`, and the change goes to a refine.
"""

import re
import unittest

from maintainer.test_idea_skill import (BUILD, EXIT_0, EXIT_1, REPO_ROOT, SLICE_BUILD,
                                        has_sentence, read, sentences)

CLAIMS_CHECK = r"claims check"
CHANGE_FOLDER = r"change folder|openspec/changes/<(change|name)>"
IDEA_CHANGE = r"/idea-to-code:idea <(change|name)>"
MARK_CHANGED = r"\bmark\b.*\bchang|\bchang\w*\b.*\bmark\b"


def body(text):
    """The text without its front matter."""
    return re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)


def section(text, heading):
    """The lines under a `## ` heading, up to the next `## ` heading, or ''."""
    found = re.search(r"(?ms)^## " + re.escape(heading) + r"\s*$(.*?)(?=^## |\Z)", text)
    return found.group(1) if found else ""


class BuildText(unittest.TestCase):

    def build_text(self):
        return read(BUILD) + "\n" + read(SLICE_BUILD)

    def assertRule(self, text, name, *patterns):
        self.assertTrue(has_sentence(text, *patterns),
                        f"no sentence of {name} holds all of {patterns}")


# ---------------------------------------------------------------------------
# question-ledger: The build checks the claims of the change before its first slice
# ---------------------------------------------------------------------------


class NoClaimChanged(BuildText):
    """Scenario: No claim changed (the check runs, and the build goes on to its first slice)."""

    def test_the_build_runs_claims_check_with_run_on_the_change_folder(self):
        self.assertRule(self.build_text(), "skills/build/ or skills/slice-build/ SKILL.md",
                        CLAIMS_CHECK, r"--run", CHANGE_FOLDER)

    def test_the_claim_check_stands_before_the_first_slice(self):
        # Done when: the text tests find the claim check before the first slice.
        before = section(read(SLICE_BUILD), "Before the first slice")
        in_slice_build = bool(re.search(CLAIMS_CHECK, before, re.I))
        build = body(read(BUILD))
        load = re.search(r"Load the `idea-to-code:slice-build` skill and follow it", build)
        check = re.search(CLAIMS_CHECK, build, re.I)
        in_build = bool(load and check and check.start() < load.start())
        self.assertTrue(in_slice_build or in_build,
                        "neither Before the first slice of skills/slice-build/SKILL.md nor "
                        "skills/build/SKILL.md before it loads skills/slice-build/ runs "
                        "`claims check`")

    def test_the_claim_check_comes_before_the_test_writer_of_the_first_slice(self):
        text = body(read(SLICE_BUILD))
        check = re.search(CLAIMS_CHECK, text, re.I)
        build_has_it = re.search(CLAIMS_CHECK, body(read(BUILD)), re.I)
        self.assertTrue(check or build_has_it, "the build text does not run `claims check`")
        if check:
            self.assertIn("### (b) Test writer", text)
            self.assertLess(check.start(), text.index("### (b) Test writer"),
                            "skills/slice-build/SKILL.md runs `claims check` after the test writer")

    def test_with_no_claim_listed_the_build_goes_on_to_its_first_slice(self):
        self.assertRule(self.build_text(), "skills/build/ or skills/slice-build/ SKILL.md",
                        EXIT_0 + r"|lists no claim|no claim", r"first slice|\bgo(es)? on\b",
                        CLAIMS_CHECK + r"|\bclaims?\b")


class AClaimHoldsAfterANewLookup(BuildText):
    """Scenario: A claim holds after a new lookup (the claim takes the commit of the checkout)."""

    def test_each_listed_claim_is_looked_up_again_with_claim_update(self):
        self.assertRule(self.build_text(), "skills/build/ or skills/slice-build/ SKILL.md",
                        r"\bclaims?\b", r"up again", r"`claim update`|claim update")

    def test_the_same_mark_lets_the_build_go_on(self):
        self.assertRule(self.build_text(), "skills/build/ or skills/slice-build/ SKILL.md",
                        r"same mark|mark (holds|stays)|mark is (the same|unchanged)",
                        r"\bgo(es)? on\b|first slice")


class AMarkChangedBeforeTheFirstSlice(BuildText):
    """Scenario: A mark changed before the first slice."""

    def test_a_changed_mark_writes_no_test(self):
        self.assertRule(self.build_text(), "skills/build/ or skills/slice-build/ SKILL.md",
                        MARK_CHANGED, r"no test|no test writer")

    def test_a_changed_mark_names_the_claim_and_the_idea_command_of_the_change(self):
        self.assertRule(self.build_text(), "skills/build/ or skills/slice-build/ SKILL.md",
                        r"\bclaim\b", IDEA_CHANGE)

    def test_a_changed_mark_sends_the_change_to_a_refine(self):
        # Done when: the refine that a changed mark names.
        self.assertRule(self.build_text(), "skills/build/ or skills/slice-build/ SKILL.md",
                        MARK_CHANGED, r"\brefine")

    def test_the_idea_command_named_for_a_changed_mark_is_the_one_of_the_change(self):
        # The build names the command with the change, not the bare `/idea-to-code:idea` of a
        # build with no active change.
        hits = [s for s in sentences(self.build_text())
                if re.search(MARK_CHANGED, s, re.I) or re.search(r"\brefine", s, re.I)]
        self.assertTrue(any(re.search(IDEA_CHANGE, s, re.I) for s in hits),
                        "no sentence of the build text on a changed mark or a refine names "
                        "`/idea-to-code:idea <change>`")

    def test_guard_claims_check_exits_1_when_it_lists_a_claim(self):
        # Guard of "A mark changed before the first slice": the ledger skill says that
        # `claims check` exits 1 on a listed claim and that `claim update` looks it up again.
        text = read(REPO_ROOT / "skills" / "ledger" / "SKILL.md")
        self.assertTrue(has_sentence(text, EXIT_1, r"\blookup\b|up again", r"`claim update`"),
                        "skills/ledger/SKILL.md no longer says how `claims check` exits")


if __name__ == "__main__":
    unittest.main()
