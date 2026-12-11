"""Tests for slice S4 of wider-research-rule: the check of a research note.

The seam is The check of a research note (design.md, Seam map): the text of the files, read by
unit tests. The tests read the research skill, skills/research/SKILL.md, and the write stage,
skills/idea/WRITE.md. The size in the table of the models, skills/grilling/MODELS.md, is tested in
maintainer/test_models_table.py. No test runs a session: whether the sub-agent opens the sources
is the live check at verify.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item or a table row is a sentence of its own). A test
  looks for one sentence that holds every key pattern of its rule, case ignored, except the name
  of the field: `Evidence` with a capital E, in backticks or not, with or without its colon.
- The check is named as the check of a note: "the check of a research note", "the check of the
  note", "checks the note", "checks a research note" (CHECK below). A sentence on what the
  sub-agent writes or leaves may name the check by its file `CHECK.md`, or as "the check" or
  "the checker" (CHECK_ANY below).
- skills/research/SKILL.md holds the check of a note: a fresh sub-agent of the size `large`; its
  brief, which names the full path of the note and the claims of the ledger that cite the note
  and that the plan rests on; the sources of each such claim that it opens; the marks
  `confirmed` and `not confirmed`, in backticks; its one file `CHECK.md` beside the `README.md` of
  the note, which lists each checked claim, the source that was opened and its mark; that it
  changes no word of the note and writes no ledger entry; and that it covers research notes only,
  not the files of a prototype, of a runnable check or of a library check.
- skills/idea/WRITE.md runs the check before an `Evidence:` field names a research note, as the
  `idea-to-code:research` skill says, and only for a note that a field names; sets a claim that
  is `not confirmed` to the mark `open` with `claim update`; makes one more research pass on it
  (or points at `UNKNOWNS.md` of the grilling skill for that pass); asks the owner when that pass
  does not settle the claim, before the change is written; and names no note in an `Evidence:`
  field for a claim that the check did not confirm.
- The stop rule of the unknowns stands in skills/grilling/UNKNOWNS.md only
  (maintainer/test_unknowns.py): no test here asks for a sentence on sources that conflict or on
  no third or further pass.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
RESEARCH = SKILLS / "research" / "SKILL.md"
WRITE = SKILLS / "idea" / "WRITE.md"

# The name of the field: a capital E, so that the lower-case word `evidence` (the folder, an
# evidence file) does not count as the field.
EVIDENCE = r"(?-i:`?Evidence\b:?`?)"

# The check of a note, by its name.
CHECK = r"\bcheck(s|ed)? (of )?(a |the |each |that )?(research )?notes?\b"
# The check of a note, by its name, its file or as "the check" or "the checker".
CHECK_ANY = CHECK + r"|`?CHECK\.md`?|\bthe check\b|\bchecker\b"

NOT_CONFIRMED = r"\bnot confirmed\b|\bdoes not confirm\b|\bdid not confirm\b|\bunconfirmed\b"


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


class TextCase(unittest.TestCase):
    """A test case that reads the files lazily, so a missing file fails the test itself."""

    def assertRule(self, text, name, *patterns):
        self.assertTrue(matching_sentences(text, *patterns),
                        f"no sentence of {name} holds all of {patterns}")

    def assertResearchRule(self, *patterns):
        self.assertRule(read(RESEARCH), rel(RESEARCH), *patterns)

    def assertWriteRule(self, *patterns):
        self.assertRule(read(WRITE), rel(WRITE), *patterns)


# ---------------------------------------------------------------------------
# evidence-for-writers: A research note is checked before a writer reads it
# ---------------------------------------------------------------------------


class ANoteThatASliceRestsOn(TextCase):
    """Scenario: A note that a slice rests on."""

    # The write stage runs the check before a field names the note.
    def test_the_write_stage_checks_a_note_before_an_evidence_field_names_it(self):
        self.assertWriteRule(CHECK, r"\bbefore\b", EVIDENCE)

    def test_the_write_stage_runs_the_check_as_the_research_skill_says(self):
        self.assertWriteRule(CHECK, r"`?idea-to-code:research`?|\bresearch skill\b")

    # A fresh sub-agent checks the note.
    def test_a_fresh_sub_agent_checks_the_note(self):
        self.assertResearchRule(CHECK, r"\bfresh\b", r"\bsub-agent\b|\bagent\b")

    # Its brief.
    def test_the_brief_of_the_check_names_the_full_path_of_the_note(self):
        self.assertResearchRule(r"\bbrief", r"\bfull path\b", r"\bnote\b")

    def test_the_brief_names_the_claims_of_the_ledger_that_cite_the_note(self):
        self.assertResearchRule(r"\bbrief|\bnames?\b", r"\bclaims?\b", r"\bledger\b",
                                r"\bcites?\b|\bciting\b")

    def test_the_brief_names_only_the_claims_that_the_plan_rests_on(self):
        self.assertResearchRule(r"\bclaims?\b", r"\bplan\b", r"\brests? on\b")

    # The sources and the marks.
    def test_the_sub_agent_opens_the_sources_of_each_claim(self):
        self.assertResearchRule(r"\bopens?\b", r"\bsources?\b", r"\bclaims?\b")

    def test_the_sub_agent_marks_each_claim_confirmed_or_not_confirmed(self):
        self.assertResearchRule(r"\bclaims?\b", r"`confirmed`", r"`not confirmed`")

    # The file CHECK.md.
    def test_the_check_writes_check_md_beside_the_readme_of_the_note(self):
        self.assertResearchRule(r"`CHECK\.md`", r"\bbeside\b|\bnext to\b|\bsame folder\b"
                                r"|\bfolder of the note\b", r"`?README\.md`?|\bnote\b")

    def test_check_md_lists_each_checked_claim_its_opened_source_and_its_mark(self):
        self.assertResearchRule(r"`?CHECK\.md`?", r"\bclaims?\b", r"\bsources?\b",
                                r"\bconfirmed\b")


class ANoteThatNoSliceNames(TextCase):
    """Scenario: A note that no slice names."""

    def test_the_check_runs_only_for_a_note_that_an_evidence_field_names(self):
        # The rule may stand in the write stage or in the research skill.
        text = read(WRITE) + "\n" + read(RESEARCH)
        self.assertRule(text, f"{rel(WRITE)} or {rel(RESEARCH)}", CHECK,
                        r"\bonly\b|\bno check\b",
                        EVIDENCE + r"|\bslices?\b",
                        r"\bnames?\b|\brests? on\b")


class TheFilesOfARunnableCheck(TextCase):
    """Scenario: The files of a runnable check."""

    def test_the_check_covers_research_notes_only(self):
        self.assertResearchRule(CHECK_ANY, r"\bresearch notes? only\b|\bonly research notes?\b")

    def test_the_check_covers_no_runnable_check(self):
        self.assertResearchRule(CHECK_ANY + r"|\bresearch notes? only\b", r"\brunnable check\b",
                                r"\bnot\b|\bno\b|\bnone\b|\bnever\b")

    def test_the_check_covers_no_prototype(self):
        self.assertResearchRule(CHECK_ANY + r"|\bresearch notes? only\b", r"\bprototype\b",
                                r"\bnot\b|\bno\b|\bnone\b|\bnever\b")


class TheFolderOfALibraryCheck(TextCase):
    """Scenario: The folder of a library check."""

    def test_the_check_covers_no_library_check(self):
        self.assertResearchRule(CHECK_ANY + r"|\bresearch notes? only\b", r"\blibrary check\b",
                                r"\bnot\b|\bno\b|\bnone\b|\bnever\b")


# ---------------------------------------------------------------------------
# evidence-for-writers: The check writes one file of its own
# ---------------------------------------------------------------------------


class TheNoteStaysAsItWasWritten(TextCase):
    """Scenario: The note stays as it was written."""

    def test_the_check_changes_no_word_of_the_note(self):
        self.assertResearchRule(CHECK_ANY,
                                r"\bno word\b|\bnot (change|edit)|\bnever (changes?|edits?)\b"
                                r"|\bleaves? the note\b|\bunchanged\b",
                                r"\bnote\b")

    def test_the_check_writes_no_ledger_entry(self):
        self.assertResearchRule(CHECK_ANY, r"\bno ledger entr(y|ies)\b|\bnot (write|writes) "
                                r"(to )?the ledger\b|\bnever writes? (to )?the ledger\b")


# ---------------------------------------------------------------------------
# evidence-for-writers: A claim that the check does not confirm is open again
# ---------------------------------------------------------------------------


class OneClaimIsNotConfirmed(TextCase):
    """Scenario: One claim is not confirmed."""

    def test_a_claim_that_is_not_confirmed_goes_back_to_the_mark_open(self):
        self.assertWriteRule(NOT_CONFIRMED, r"`open`", r"\bclaim update\b|\bledger\b")

    def test_a_claim_that_is_not_confirmed_gets_one_more_research_pass(self):
        # The pass may be said in words, or by a pointer at the stop rule in UNKNOWNS.md.
        self.assertWriteRule(NOT_CONFIRMED,
                             r"\bone more (research )?(pass|run)\b|\bsecond (research )?(pass|run)\b"
                             r"|\banother research (pass|run)\b|`?UNKNOWNS\.md`?")


class TheFieldLeavesTheClaimOut(TextCase):
    """Scenario: The field leaves the claim out."""

    def test_no_evidence_field_names_a_note_for_a_claim_that_the_check_did_not_confirm(self):
        self.assertWriteRule(EVIDENCE, r"\bnotes?\b", NOT_CONFIRMED,
                             r"\bno\b|\bnever\b|\bonly\b|\bleaves? out\b")


class TheSecondPassOnAClaimThatWasNotConfirmed(TextCase):
    """Scenario: The second pass on a claim that was not confirmed."""

    def test_the_owner_is_asked_when_that_pass_does_not_settle_the_claim(self):
        self.assertWriteRule(r"\bowner\b",
                             NOT_CONFIRMED + r"|\bthat pass\b|\bsecond (research )?pass\b"
                             r"|\bone more (research )?pass\b",
                             r"\bnot settle|\bno source\b|\bunsettled\b|`?UNKNOWNS\.md`?")

    def test_the_owner_is_asked_before_the_change_is_written(self):
        self.assertWriteRule(r"\bowner\b", r"\bbefore\b", r"\bwrit",
                             NOT_CONFIRMED + r"|\bthat pass\b|\bsecond (research )?pass\b"
                             r"|\bone more (research )?pass\b")


if __name__ == "__main__":
    unittest.main()
