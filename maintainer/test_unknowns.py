"""Tests for slice S1 of wider-research-rule: the rule of the unknowns.

The seam is The rule of the unknowns (design.md, Seam map): the text of the skill files, read by
unit tests. The tests read skills/grilling/UNKNOWNS.md, the three texts that settle a fact and
point at it (skills/idea/SKILL.md, skills/idea/WRITE.md, skills/grilling/SKILL.md) and the Claims
section of skills/grilling/LEDGER.md. No test runs a session: what a real session does with the
text is the live check at verify.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item or a table row is a sentence of its own). A test
  looks for one sentence that holds every key pattern of its rule, case ignored. A missing
  UNKNOWNS.md fails each test that reads it, on an assertion.
- skills/grilling/UNKNOWNS.md holds the whole rule: what an unknown is (a fact that the work rests
  on and that the session cannot state with a source yet: each written assumption, and each topic
  on which the session can state no claim); the `Unknowns:` list of the first answer of the Idea
  phase, made before the first question, one line per unknown, the one word `none` when nothing
  is unknown, and the list also for a decided small change; each line written as a guess, a
  claim with the mark `open`, with `claim add` before its lookup, and after the lookup the same
  claim with the mark `true` or `false` and its source, recorded with `claim update`; the three
  ways to settle a line (read the repo, the tools or the docs, with the file and the line as the
  source and no side step; a research run where reading gives no source, in a folder of the run;
  an experiment, a prototype or a runnable check, where one can run and reading does not make
  the answer clear), with the folder of a side step as the source of the claim it settles; the
  switch `repo.side_steps`; the rule in the write stage; and the stop rule (a line is settled
  when its claim has a source, sources that conflict get one more pass, and after that pass the
  claim keeps the mark `open`, no further pass starts, and the grill asks the owner).
- skills/idea/SKILL.md, skills/idea/WRITE.md and skills/grilling/SKILL.md each name
  `UNKNOWNS.md` in a sentence on a fact, an unknown or its settling. The two files of the Idea
  skill name it as a file of the `idea-to-code:grilling` skill, in the same sentence.
  skills/idea/SKILL.md writes the `Unknowns:` list beside the `Checked claims:` list.
- The stop rule stands in UNKNOWNS.md only. Its marks: a sentence that holds a conflict (or
  sources that disagree) and one more (or a second) pass or run; a sentence that says no third or
  no further pass starts. No other text file under skills/ holds a sentence with either mark.
- skills/grilling/LEDGER.md (Claims) says that a line of the `Unknowns:` list is a claim with the
  mark `open`, worded as a guess.
- Guards: the write stage still goes on with the finding of a side step, still writes a new entry
  with `replaces` when a finding contradicts or overturns a settled entry, and still asks an owner
  decision before it writes the change. These pass before the change by design.
- Fix round after verify (the live check found a first answer with "Unknowns: none still open",
  and lookups of the facts step that came before the open guess):
  - UNKNOWNS.md says that the `Unknowns:` list keeps a line for an unknown that a lookup settled
    before the first answer; that each line of the list holds its mark and its source; that the
    list is not (only) a list of what is still open; and that `none` stands only when the session
    found no unknown.
  - UNKNOWNS.md says that the guess is written the moment the unknown is found, before the file,
    doc or tool that settles it is read, and that this holds for the lookups of the facts step too.
  - Step 2 of skills/idea/SKILL.md says, in one sentence, that each unknown is written as an open
    guess (or as UNKNOWNS.md says) before it is looked up.
  - UNKNOWNS.md says that a fact the session learned by a read, with no guess on it before that
    read, is not an unknown; that its claim holds its mark and its source from the start, never the
    mark `open`; and that the `Unknowns:` list holds no line for it (the second live check wrote
    `open` guesses with the source "not looked up yet" for facts it had already read).
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
UNKNOWNS = SKILLS / "grilling" / "UNKNOWNS.md"
IDEA = SKILLS / "idea" / "SKILL.md"
WRITE = SKILLS / "idea" / "WRITE.md"
GRILL = SKILLS / "grilling" / "SKILL.md"
LEDGER_MD = SKILLS / "grilling" / "LEDGER.md"

# The three texts that settle a fact (spec unknowns, One file holds the rule of the unknowns).
SETTLING_TEXTS = (IDEA, WRITE, GRILL)

# The two marks of the stop rule (spec unknowns, The research on one unknown stops at a source).
STOP_CONFLICT = (r"\bconflict|\bdisagree", r"\bone more\b|\bsecond\b", r"\bpass\b|\brun\b|\bresearch\b")
STOP_NO_FURTHER = (r"\bno (third|further) (research )?pass",)

# Text files under skills/ where a rule could stand.
TEXT_SUFFIXES = (".md", ".yaml")


def rel(path):
    return Path(path).relative_to(REPO_ROOT).as_posix()


def read(path):
    path = Path(path)
    assert path.is_file(), f"{rel(path)} does not exist"
    return path.read_text(encoding="utf-8")


def sentences(text):
    out = []
    for line in text.splitlines():
        for part in re.split(r"(?<=[.!?])\s+", line.strip()):
            if part:
                out.append(part)
    return out


def matching_sentences(text, *patterns):
    pats = [re.compile(p, re.I) for p in patterns]
    return [s for s in sentences(text) if all(p.search(s) for p in pats)]


def section(text, heading):
    """The body of the `## <heading>` section of text, up to the next heading of level 2."""
    match = re.search(r"(?ms)^## " + re.escape(heading) + r"\s*$(.*?)(?=^## |\Z)", text)
    return match.group(1) if match else ""


class TextCase(unittest.TestCase):
    """A test case that reads the files lazily, so a missing file fails the test itself."""

    def unknowns(self):
        return read(UNKNOWNS)

    def assertRule(self, text, name, *patterns):
        self.assertTrue(matching_sentences(text, *patterns),
                        f"no sentence of {name} holds all of {patterns}")

    def assertUnknownsRule(self, *patterns):
        self.assertRule(self.unknowns(), rel(UNKNOWNS), *patterns)


# ---------------------------------------------------------------------------
# unknowns: The Idea phase lists the unknowns
# ---------------------------------------------------------------------------


class AnIdeaWithAWrittenAssumption(TextCase):
    """Scenario: An idea with a written assumption."""

    def test_an_unknown_is_a_fact_the_work_rests_on_with_no_source_yet(self):
        self.assertUnknownsRule(r"\bunknown\b", r"\brests? on\b", r"\bsource\b")

    def test_each_written_assumption_is_an_unknown(self):
        self.assertUnknownsRule(r"\bunknown", r"\bwritten assumptions?\b|\bassumptions? (that )?the idea (writes|states|holds)")

    def test_the_list_holds_one_line_for_each_unknown(self):
        self.assertUnknownsRule(r"`Unknowns:`", r"\bline\b", r"\beach\b|\bone\b|\bper\b")


class ATopicWithNoClaim(TextCase):
    """Scenario: A topic with no claim."""

    def test_a_topic_with_no_claim_is_an_unknown(self):
        self.assertUnknownsRule(r"\bunknown", r"\btopics?\b", r"\bno claim\b|\bcannot state\b")


class NothingIsUnknown(TextCase):
    """Scenario: Nothing is unknown."""

    def test_the_list_holds_none_when_nothing_is_unknown(self):
        self.assertUnknownsRule(r"`Unknowns:`|\blist\b", r"`none`")

    def test_the_list_stands_in_the_first_answer(self):
        self.assertUnknownsRule(r"`Unknowns:`", r"\bfirst answer\b")

    def test_the_unknowns_are_looked_for_before_the_first_question(self):
        self.assertUnknownsRule(r"\bunknowns?\b", r"\bbefore\b", r"\bfirst question\b")

    def test_the_idea_skill_writes_the_unknowns_list_beside_the_checked_claims(self):
        self.assertRule(read(IDEA), rel(IDEA), r"`Unknowns:`", r"`Checked claims:`")


class ADecidedSmallChange(TextCase):
    """Scenario: A decided small change. The ledger half is the guess, in TheGuessComesFirst."""

    def test_a_decided_small_change_also_writes_the_list(self):
        self.assertUnknownsRule(r"`Unknowns:`|\blist\b", r"\bsmall change\b|\bdecided\b")


# ---------------------------------------------------------------------------
# unknowns: An unknown is written as a guess before its lookup
# question-ledger: The ledger holds the checked claims (An unknown before its lookup)
# ---------------------------------------------------------------------------


class TheGuessComesFirst(TextCase):
    """Scenarios: The guess comes first; A decided small change (the ledger holds each line);
    An unknown before its lookup (question-ledger, the first half)."""

    def test_each_line_is_a_guess_with_the_mark_open_before_its_lookup(self):
        self.assertUnknownsRule(r"\bguess", r"`open`", r"\bbefore\b",
                                r"\blook\w* (\w+ ){0,2}up\b|\blookup\b")

    def test_each_line_is_written_with_claim_add_and_the_mark_open(self):
        self.assertUnknownsRule(r"`(ledger\.py )?claim add\b", r"\bopen\b")

    def test_ledger_md_says_a_line_of_the_list_is_an_open_claim_worded_as_a_guess(self):
        claims = section(read(LEDGER_MD), "Claims")
        self.assertRule(claims, f"the Claims section of {rel(LEDGER_MD)}",
                        r"`Unknowns:`", r"\bclaim\b", r"`open`", r"\bguess")


class TheLookupSettlesTheGuess(TextCase):
    """Scenarios: The lookup settles the guess; An unknown before its lookup (question-ledger,
    the second half)."""

    def test_after_the_lookup_the_claim_holds_true_or_false_and_its_source(self):
        self.assertUnknownsRule(r"\bafter\b", r"`true`", r"`false`", r"\bsource\b")

    def test_the_same_claim_is_updated_with_claim_update(self):
        self.assertUnknownsRule(r"`(ledger\.py )?claim update\b", r"\bclaim\b",
                                r"`true`|`false`|\bmark\b")


# ---------------------------------------------------------------------------
# unknowns: Each unknown is settled by a read, a research run or an experiment
# ---------------------------------------------------------------------------


class ReadingSettlesIt(TextCase):
    """Scenario: Reading settles it."""

    def test_the_session_reads_the_repo_the_tools_and_the_docs_first(self):
        self.assertUnknownsRule(r"\bread", r"\brepo\b", r"\btools?\b", r"\bdocs?\b")

    def test_a_read_names_the_file_and_the_line_as_the_source(self):
        self.assertUnknownsRule(r"\bfile\b", r"\bline\b", r"\bsource\b")

    def test_a_line_that_reading_settles_starts_no_side_step(self):
        self.assertUnknownsRule(r"\bread", r"\bno side step\b|\bstarts? no side step\b")


class ReadingDoesNotSettleIt(TextCase):
    """Scenario: Reading does not settle it."""

    def test_a_line_that_reading_does_not_settle_gets_a_research_run(self):
        self.assertUnknownsRule(r"\bread", r"\bresearch run\b", r"\bno source\b|\bnone\b|\bnot settle|\bcannot\b|\bdoes not\b")

    def test_the_side_step_runs_in_a_folder_of_the_run(self):
        self.assertUnknownsRule(r"\bresearch run\b|\bside steps?\b", r"\bfolder\b",
                                r"`RUN\.md`|RUN\.md|\bthe run\b|\brun folder\b")


class AnExperimentCanRun(TextCase):
    """Scenario: An experiment can run."""

    def test_an_experiment_runs_where_one_can_run_and_reading_is_not_clear(self):
        self.assertUnknownsRule(r"\bexperiment", r"\bcan run\b", r"\bnot clear\b|\bunclear\b")

    def test_an_experiment_is_a_prototype_or_a_runnable_check(self):
        self.assertUnknownsRule(r"\bexperiment", r"\bprototype\b", r"\brunnable check\b")

    def test_the_claim_names_the_folder_of_the_check_as_its_source(self):
        self.assertUnknownsRule(r"\bfolder\b", r"\bsource\b",
                                r"\bside step\b|\brunnable check\b|\bexperiment\b")


class SideStepsAreOff(TextCase):
    """Scenario: Side steps are off."""

    def test_with_the_switch_off_no_research_run_and_no_experiment_starts(self):
        self.assertUnknownsRule(r"`repo\.side_steps`", r"`off`",
                                r"\bno research run\b|\bno side step\b")

    def test_with_the_switch_off_the_grill_asks_the_owner(self):
        self.assertUnknownsRule(r"`repo\.side_steps`", r"`off`", r"\bowner\b", r"\bquestion\b|\basks?\b")


# ---------------------------------------------------------------------------
# unknowns: The research on one unknown stops at a source
# ---------------------------------------------------------------------------


class ASourceIsFound(TextCase):
    """Scenario: A source is found."""

    def test_a_line_is_settled_when_its_claim_has_a_source(self):
        self.assertUnknownsRule(r"\bsettled\b", r"\bclaim\b", r"\bsource\b")

    def test_the_folder_of_the_note_is_the_source_of_the_claim(self):
        self.assertUnknownsRule(r"\bfolder\b", r"\bsource\b",
                                r"\bside step\b|\bresearch run\b|\bnote\b")

    def test_no_further_research_starts_on_a_settled_line(self):
        self.assertUnknownsRule(r"\bresearch\b", r"\bstops?\b|\bno further\b|\bno more\b",
                                r"\bsource\b|\bsettled\b")


class TheSourcesConflict(TextCase):
    """Scenario: The sources conflict."""

    def test_sources_that_conflict_get_one_more_pass(self):
        self.assertUnknownsRule(*STOP_CONFLICT)


class TheSecondPassDoesNotSettleIt(TextCase):
    """Scenario: The second pass does not settle it."""

    def test_the_claim_keeps_the_mark_open_after_that_pass(self):
        self.assertUnknownsRule(r"\bpass\b", r"\bkeeps?\b|\bstays?\b", r"`open`")

    def test_no_third_pass_starts(self):
        self.assertUnknownsRule(*STOP_NO_FURTHER)

    def test_the_grill_puts_the_line_to_the_owner(self):
        self.assertUnknownsRule(r"\bpass\b", r"\bgrill\b|\bowner\b", r"\basks?\b|\bputs?\b|\bquestion\b")


# ---------------------------------------------------------------------------
# unknowns: The write stage settles each unknown that it meets
# side-steps: The Idea phase runs side steps
# ---------------------------------------------------------------------------


class ANewUnknownInTheWriteStage(TextCase):
    """Scenario: A new unknown in the write stage."""

    def test_the_rule_holds_in_the_write_stage(self):
        self.assertUnknownsRule(r"\bwrite stage\b", r"\bunknowns?\b")

    def test_the_write_stage_settles_each_unknown_before_it_writes_the_change(self):
        text = read(WRITE) + "\n" + self.unknowns()
        self.assertRule(text, "the write stage or UNKNOWNS.md",
                        r"\bunknowns?\b", r"\bsettle", r"\bbefore\b",
                        r"\bwrites? the change\b|\bthe change is written\b")

    def test_the_write_stage_names_the_rule_where_it_settles_a_fact(self):
        self.assertRule(read(WRITE), rel(WRITE), r"`?UNKNOWNS\.md`?", r"idea-to-code:grilling")


class AnAssumptionShowsUpInTheWriteStage(TextCase):
    """Scenario: An assumption shows up in the write stage (side-steps). The condition of a side
    step is the rule of UNKNOWNS.md: no source after a read of the repo, the tools and the docs;
    ReadingSettlesIt and ReadingDoesNotSettleIt test it there."""

    def test_the_write_stage_settles_its_unknowns_by_the_rule_of_unknowns_md(self):
        self.assertRule(read(WRITE), rel(WRITE), r"UNKNOWNS\.md",
                        r"\bunknowns?\b|\bfacts?\b|\bsettle|\bassumptions?\b")

    def test_guard_the_write_stage_goes_on_with_the_finding(self):
        # Guard: the write stage goes on with the finding of a side step today; it stays so.
        self.assertRule(read(WRITE), rel(WRITE), r"\bgo(es)? on with its finding\b")


class AFindingOverturnsASettledEntry(TextCase):
    """Scenario: A finding overturns a settled entry (side-steps). Both tests are guards: the
    write stage holds the rule today, and it stays."""

    def test_guard_a_finding_that_contradicts_a_settled_entry_writes_a_replacing_entry(self):
        self.assertRule(read(WRITE), rel(WRITE),
                        r"\bfinding\b", r"\bcontradicts|\boverturns", r"`replaces`|\breplaces?\b")

    def test_guard_a_new_owner_decision_is_asked_before_the_change_is_written(self):
        self.assertRule(read(WRITE), rel(WRITE),
                        r"\bowner decision\b", r"\bask", r"\bbefore you write the change\b")


# ---------------------------------------------------------------------------
# unknowns: One file holds the rule of the unknowns
# ---------------------------------------------------------------------------


class ATextOfTheFlowSettlesAFact(TextCase):
    """Scenario: A text of the flow settles a fact."""

    def test_each_text_that_settles_a_fact_names_unknowns_md(self):
        for path in SETTLING_TEXTS:
            with self.subTest(file=rel(path)):
                self.assertRule(read(path), rel(path), r"UNKNOWNS\.md",
                                r"\bunknowns?\b|\bfacts?\b|\bsettle")

    def test_the_idea_skill_names_unknowns_md_as_a_file_of_the_grilling_skill(self):
        for path in (IDEA, WRITE):
            with self.subTest(file=rel(path)):
                self.assertRule(read(path), rel(path), r"UNKNOWNS\.md", r"idea-to-code:grilling")

    def test_the_stop_rule_stands_in_unknowns_md_only(self):
        self.assertUnknownsRule(*STOP_CONFLICT)
        self.assertUnknownsRule(*STOP_NO_FURTHER)
        found = []
        for path in sorted(SKILLS.rglob("*")):
            if not path.is_file() or path.suffix not in TEXT_SUFFIXES or path == UNKNOWNS:
                continue
            text = path.read_text(encoding="utf-8")
            for marks in (STOP_CONFLICT, STOP_NO_FURTHER):
                found += [f"{rel(path)}: {s}" for s in matching_sentences(text, *marks)]
        self.assertEqual(found, [], "the stop rule stands outside UNKNOWNS.md")


# ---------------------------------------------------------------------------
# Fix round after verify: the live check of the Idea phase
# unknowns: The Idea phase lists the unknowns; An unknown is written as a guess before its lookup
# ---------------------------------------------------------------------------


def idea_step_2(text):
    """Step 2 of the Idea skill (the facts step): from the line `2. ` up to the line `3. `."""
    match = re.search(r"(?ms)^2\. (.*?)(?=^3\. |\Z)", text)
    return match.group(1) if match else ""


class TheListKeepsASettledUnknown(TextCase):
    """Scenarios: An idea with a written assumption; A topic with no claim. The list of the first
    answer holds one line for the assumption or the topic, also when a lookup settled it before
    the first answer (the live check wrote "Unknowns: none still open")."""

    def test_the_list_keeps_a_line_for_an_unknown_that_a_lookup_settled(self):
        self.assertUnknownsRule(r"`Unknowns:`|\blist\b", r"\blines?\b",
                                r"\bsettled\b|\bsettles\b|\blookups?\b|\blooked up\b",
                                r"\balso\b|\beven\b|\bstill\b|\bkeeps?\b|\bevery\b")

    def test_each_line_of_the_list_holds_its_mark_and_its_source(self):
        self.assertUnknownsRule(r"`Unknowns:`|\blist\b", r"\bmarks?\b", r"\bsources?\b")

    def test_the_list_is_not_a_list_of_what_is_still_open(self):
        self.assertUnknownsRule(r"`Unknowns:`|\blist\b", r"\bnot\b|\bnever\b|\bno\b",
                                r"\bstill open\b|\bonly\b.*\bopen\b|\bopen ones?\b")


class NothingIsUnknownMeansNoneFound(TextCase):
    """Scenario: Nothing is unknown. `none` stands only when the Idea phase found no unknown, not
    when it found unknowns and settled them."""

    def test_none_stands_only_when_no_unknown_was_found(self):
        self.assertUnknownsRule(r"`none`", r"\bonly\b|\bnever\b|\bnot\b",
                                r"\bfound\b|\bfinds?\b")


class TheGuessComesBeforeEveryLookup(TextCase):
    """Scenario: The guess comes first. The ledger holds the claim with the mark `open` before any
    lookup of it: the guess is written the moment the unknown is found, before the read that
    settles it, the reads of the facts step (step 2 of the Idea skill) included."""

    def test_the_guess_is_written_the_moment_the_unknown_is_found_before_the_read(self):
        self.assertUnknownsRule(r"\bguess|`open`",
                                r"\bfound\b|\bfinds?\b|\bmoment\b|\bas soon as\b|\bwhen\b.*\bmeets?\b",
                                r"\bbefore\b",
                                r"\bread\b|\breads\b|\bopens?\b")

    def test_the_guess_comes_first_also_for_the_lookups_of_the_facts_step(self):
        self.assertUnknownsRule(r"\bguess|`open`", r"\bfacts\b|\bstep 2\b",
                                r"\bbefore\b|\bincluded\b|\balso\b|\beven\b|\bfirst\b")

    def test_step_2_of_the_idea_skill_writes_the_open_guess_before_the_lookup(self):
        step = idea_step_2(read(IDEA))
        self.assertTrue(step, f"{rel(IDEA)} has no step 2")
        self.assertRule(step, f"step 2 of {rel(IDEA)}",
                        r"\bunknowns?\b",
                        r"\bguess|`open`|UNKNOWNS\.md",
                        r"\bbefore\b",
                        r"\blook\w* (\w+ ){0,2}up\b|\blookups?\b|\breads?\b")



class AFactLearnedByARead(TextCase):
    """Scenario: A fact learned by a read. The session learns a fact, such as the test command of
    the repo, by reading a file, and held no guess on it before that read: the fact is not an
    unknown, its claim holds its mark and that file as its source from the start, never the mark
    `open`, and the `Unknowns:` list holds no line for it (the second live check wrote such facts
    as `open` with the source "not looked up yet")."""

    LEARNED = r"\blearn\w*\b|\bread\b|\breads\b|\bknows?\b"
    NO_GUESS = r"\bno guess\b|\bwithout a guess\b|\bnot guessed\b|\bguessed nothing\b"
    FACT = r"\bfacts?\b|\bno guess\b|\blearn\w*\b"

    def test_a_fact_learned_by_a_read_with_no_guess_is_not_an_unknown(self):
        self.assertUnknownsRule(self.LEARNED, self.NO_GUESS,
                                r"\bnot an unknown\b|\bis no unknown\b|\bnot one of the unknowns\b")

    def test_its_claim_holds_its_mark_and_its_source_from_the_start_never_open(self):
        self.assertUnknownsRule(r"\bclaims?\b|\bledger\b", r"\bmark\b", r"\bsource\b",
                                r"\bfrom the start\b|\bat once\b|\bright away\b|\bstraight away\b",
                                r"\bnever\b|\bnot\b|\bno\b", r"`open`")

    def test_the_unknowns_list_holds_no_line_for_it(self):
        self.assertUnknownsRule(r"`Unknowns:`|\blist\b",
                                r"\bno line\b|\bnot (on|in) the list\b|\bleaves? (it|them) out\b"
                                r"|\bnot listed\b|\bstays? off\b",
                                self.FACT)

if __name__ == "__main__":
    unittest.main()
