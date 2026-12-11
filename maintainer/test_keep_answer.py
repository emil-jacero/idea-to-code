"""Tests of slice S6, An answer becomes a rule, at the seam The text of the skill files.

They read skills/grilling/KEEP.md, skills/idea/LEVELS.md and skills/idea/WRITE.md, and the
two texts of the ledger tool, skills/ledger/SKILL.md and skills/grilling/LEDGER.md.

idea-phase, requirement The agent offers to keep an answer as a rule:
  - Scenario: An answer on how errors are reported. The offer of KEEP.md comes once, after an
    answer of the owner on a point of a topic of Program design that a later change could meet
    again, as one question with two options (this change only, or a rule of the repo) that shows
    the sentence of the rule and the file that it would go into; with Plannotator on, in the
    message after the answer.
  - Scenario: An answer on one name. KEEP.md makes no offer for an answer that fits only this
    change, and no offer a second time for the same answer.

idea-phase, requirement A kept answer goes into a file of the written standards:
  - Scenario: A repo with no file of written standards. The capture of KEEP.md targets
    `CODING_STANDARDS.md` at the root of the repo where the list of written standards is empty,
    holds one sentence with the reason of the owner under the heading of its topic, and the
    session writes no key of the config file.
  - Scenario: A repo that lists a file. The capture targets the first file of the list.

idea-phase, requirement A kept answer waits as a capture:
  - Scenario: A kept rule writes no file of the checkout during the grill. The rule waits as a
    capture in the run folder, and the session writes no file of the checkout during the grill.
  - Scenario: The plan commit carries the rule. The step of the captures of WRITE.md writes a
    capture of a rule into its file under the heading of its topic, and the plan commit holds
    that file.

ledger-tool, requirement An answer writes its thoughts, evidence and outcome document:
  - Scenario: An answer that became a rule. The text of the ledger tool names `--leads-to rule`
    (the command line is tested in maintainer/test_ledger.py, TestLeadsToRule).
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
KEEP = SKILLS / "grilling" / "KEEP.md"
LEVELS = SKILLS / "idea" / "LEVELS.md"
WRITE = SKILLS / "idea" / "WRITE.md"
LEDGER_SKILL = SKILLS / "ledger" / "SKILL.md"
LEDGER_MD = SKILLS / "grilling" / "LEDGER.md"

OFFER = "The offer"
CAPTURE = "The capture"
KEEP_AN_ANSWER = "Keep an answer"

NEGATION = r"\bno\b|\bnot\b|\bnever\b|\bnothing\b|\bnone\b"
PROGRAM_DESIGN = r"\bProgram design\b"
LATER_CHANGE = r"\blater change\b"
THIS_CHANGE_ONLY = r"\bthis change only\b|\bonly (for )?this change\b|\bfor this change\b"
RULE_OF_THE_REPO = r"\brule of the repo\b"
WRITTEN_STANDARDS = r"\blist of (the )?written standards\b"
CODING_STANDARDS = r"`CODING_STANDARDS\.md`"
# A dotted key name starts with a top-level key of the config file.
DOTTED_KEY = r"`(?:(?:parts|commands|rules|agents)\.[\w.]+|gates\.(?!json`)[\w.]+)`"


def read_or_empty(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def sentences(text):
    out = []
    for line in text.splitlines():
        for part in re.split(r"(?<=[.!?])\s+", line.strip()):
            if part:
                out.append(part)
    return out


def has_sentence(text, *patterns):
    pats = [re.compile(p, re.I) for p in patterns]
    return any(all(p.search(s) for p in pats) for s in sentences(text))


def section_of(text, heading):
    """The `##` section of text whose heading is the given words, up to the next `##` heading."""
    m = re.search(r"(?ms)^## %s\s*\n(.*?)(?=^## |\Z)" % re.escape(heading), text)
    return m.group(1) if m else ""


def step_of(text, number):
    """The numbered step of text that starts with `<number>. `, up to the next numbered step."""
    m = re.search(r"(?ms)^%d\. (.*?)(?=^\d+\. |^\S|\Z)" % number, text)
    return m.group(1) if m else ""


class KeepCase(unittest.TestCase):
    def keep(self):
        return read_or_empty(KEEP)

    def offer(self):
        return section_of(self.keep(), OFFER)

    def capture(self):
        return section_of(self.keep(), CAPTURE)

    def assertSectionRule(self, text, name, *patterns):
        self.assertTrue(text.strip(), "%s is missing or empty" % name)
        self.assertTrue(has_sentence(text, *patterns),
                        "no sentence of %s holds all of %s" % (name, patterns))

    def assertOfferRule(self, *patterns):
        self.assertSectionRule(self.offer(), "## %s of skills/grilling/KEEP.md" % OFFER, *patterns)

    def assertCaptureRule(self, *patterns):
        self.assertSectionRule(self.capture(), "## %s of skills/grilling/KEEP.md" % CAPTURE,
                               *patterns)


class TheFileOfTheOffer(KeepCase):
    """KEEP.md and the pointer of LEVELS.md (design: the interface sheet, The text of the skill
    files)."""

    def test_keep_md_exists(self):
        self.assertTrue(KEEP.is_file(), "skills/grilling/KEEP.md does not exist")

    def test_keep_md_holds_the_offer_then_the_capture(self):
        lines = self.keep().splitlines()
        for heading in (OFFER, CAPTURE):
            self.assertIn("## " + heading, lines, "skills/grilling/KEEP.md holds no ## " + heading)
        self.assertLess(lines.index("## " + OFFER), lines.index("## " + CAPTURE))

    def test_levels_holds_the_section_keep_an_answer(self):
        self.assertTrue("## " + KEEP_AN_ANSWER in read_or_empty(LEVELS).splitlines(),
                        "skills/idea/LEVELS.md holds no section ## " + KEEP_AN_ANSWER)

    def test_the_section_keep_an_answer_points_at_keep_md(self):
        section = section_of(read_or_empty(LEVELS), KEEP_AN_ANSWER)
        self.assertSectionRule(section, "## %s of skills/idea/LEVELS.md" % KEEP_AN_ANSWER,
                               r"`KEEP\.md`", r"idea-to-code:grilling")

    def test_keep_md_names_no_key_of_the_config_file_by_its_dotted_name(self):
        keep = self.keep()
        self.assertTrue(keep.strip(), "skills/grilling/KEEP.md is missing or empty")
        bad = re.findall(DOTTED_KEY, keep)
        self.assertEqual(bad, [], "KEEP.md names a key of the config file by its dotted name: %s"
                         % bad)


class AnAnswerOnHowErrorsAreReported(KeepCase):
    """Scenario: An answer on how errors are reported (idea-phase, requirement The agent offers to
    keep an answer as a rule)."""

    def test_the_offer_comes_after_an_answer_of_the_owner_on_a_topic_of_program_design(self):
        self.assertOfferRule(r"\banswer\b", r"\bowner\b", PROGRAM_DESIGN, r"\bafter\b")

    def test_the_offer_is_for_a_point_that_a_later_change_could_meet_again(self):
        self.assertOfferRule(LATER_CHANGE, r"\bagain\b")

    def test_the_offer_comes_once(self):
        self.assertOfferRule(r"\boffer", r"\bonce\b")

    def test_the_offer_is_one_question_with_this_change_or_a_rule_of_the_repo(self):
        self.assertOfferRule(r"\bone question\b", THIS_CHANGE_ONLY, RULE_OF_THE_REPO)

    def test_the_question_shows_the_sentence_of_the_rule_and_its_file(self):
        self.assertOfferRule(r"\bquestion\b", r"\bshows?\b", r"\bsentence of the rule\b",
                             r"\bfile\b")

    def test_with_plannotator_on_the_offer_goes_in_the_message_after_the_answer(self):
        self.assertOfferRule(r"\bPlannotator\b", r"\bmessage\b", r"\bafter the answer\b")


class AnAnswerOnOneName(KeepCase):
    """Scenario: An answer on one name (idea-phase, requirement The agent offers to keep an answer
    as a rule)."""

    def test_an_answer_that_fits_only_this_change_gets_no_offer(self):
        self.assertOfferRule(r"\bonly this change\b|\bfits only\b", r"\boffer\b", NEGATION)

    def test_the_same_answer_gets_no_second_offer(self):
        self.assertOfferRule(r"\bsame answer\b",
                             r"\bsecond time\b|\bagain\b|\brepeat|\bsecond offer\b", NEGATION)


class ARepoWithNoFileOfWrittenStandards(KeepCase):
    """Scenario: A repo with no file of written standards (idea-phase, requirement A kept answer
    goes into a file of the written standards)."""

    def test_the_rule_goes_into_coding_standards_md_at_the_root_where_the_list_is_empty(self):
        self.assertCaptureRule(CODING_STANDARDS, r"\broot\b", r"\bempty\b", WRITTEN_STANDARDS)

    def test_the_rule_is_one_sentence_with_the_reason_of_the_owner(self):
        self.assertCaptureRule(r"\bone sentence\b", r"\breason of the owner\b|\bowner's reason\b")

    def test_the_rule_stands_under_the_heading_of_its_topic(self):
        self.assertCaptureRule(r"\bunder the heading of its topic\b")

    def test_the_session_writes_no_key_of_the_config_file(self):
        self.assertCaptureRule(r"\bkey\b", r"\bconfig file\b", NEGATION)

    def test_the_entry_of_the_answer_takes_leads_to_rule(self):
        self.assertCaptureRule(r"--leads-to rule", r"\bentry\b|\banswer\b")


class ARepoThatListsAFile(KeepCase):
    """Scenario: A repo that lists a file (idea-phase, requirement A kept answer goes into a file
    of the written standards)."""

    def test_the_target_is_the_first_file_of_the_list_of_written_standards(self):
        self.assertCaptureRule(r"\bfirst file\b", WRITTEN_STANDARDS)


class AKeptRuleWritesNoFileOfTheCheckoutDuringTheGrill(KeepCase):
    """Scenario: A kept rule writes no file of the checkout during the grill (idea-phase,
    requirement A kept answer waits as a capture)."""

    def test_a_kept_rule_is_a_capture_in_the_run_folder(self):
        self.assertCaptureRule(r"\bcapture\b", r"\brun folder\b")

    def test_the_session_writes_no_file_of_the_checkout_during_the_grill(self):
        self.assertCaptureRule(r"\bgrill\b", r"\bcheckout\b|\bfile of the repo\b", NEGATION)

    def test_the_write_stage_writes_the_capture_into_its_file(self):
        self.assertCaptureRule(r"\bwrite stage\b", r"\bfile\b")


class ThePlanCommitCarriesTheRule(KeepCase):
    """Scenario: The plan commit carries the rule (idea-phase, requirement A kept answer waits as a
    capture)."""

    def write_step(self, number):
        return step_of(read_or_empty(WRITE), number)

    def test_the_step_of_the_captures_writes_a_rule_under_the_heading_of_its_topic(self):
        self.assertSectionRule(self.write_step(8), "step 8 of skills/idea/WRITE.md",
                               r"\brule\b", r"\bcapture\b", r"\bheading of its topic\b")

    def test_the_plan_commit_holds_the_file_of_the_written_standards(self):
        # Task 6.4 puts the sentence in the step of the captures (step 8), which today never
        # names the plan commit; the step of the plan commit (step 10) may hold it instead, but
        # there it must name the rule or the written standards, since step 10 already says that
        # the plan commit holds each file written from the captures.
        step_8, step_10 = self.write_step(8), self.write_step(10)
        self.assertTrue(step_8.strip(), "step 8 of skills/idea/WRITE.md is missing or empty")
        self.assertTrue(
            has_sentence(step_8, r"\bplan commit\b")
            or has_sentence(step_10, r"\bplan commit\b", r"\b(rules?|written standards)\b"),
            "no sentence of step 8 of skills/idea/WRITE.md names the plan commit, and no sentence"
            " of step 10 names the plan commit with the rule or the written standards")

    def test_keep_md_says_that_the_plan_commit_carries_the_rule(self):
        self.assertCaptureRule(r"\bplan commit\b")


class TheLedgerTextNamesTheValueRule(unittest.TestCase):
    """Scenario: An answer that became a rule (ledger-tool), at the text of the ledger tool:
    task 6.4 adds the value `rule` to skills/ledger/SKILL.md and skills/grilling/LEDGER.md."""

    def test_each_text_names_the_value_rule_of_leads_to(self):
        for path in (LEDGER_SKILL, LEDGER_MD):
            with self.subTest(file=str(path.relative_to(REPO_ROOT))):
                # a line that names the option or the field also names the value rule
                lines = [line for line in read_or_empty(path).splitlines()
                         if re.search(r"--leads-to|leads_to", line)
                         and re.search(r"\brule\b", line)]
                self.assertTrue(lines, "no line of %s that names leads_to names the value rule"
                                % path.relative_to(REPO_ROOT))


if __name__ == "__main__":
    unittest.main()
