"""Tests for slice S5 of wider-research-rule: the evidence in the briefs.

The seam is The evidence in the briefs (design.md, Seam map): the text of the files, read by unit
tests. The tests read the briefs, skills/slice-build/BRIEFS.md; The input of the build,
skills/slice-build/SKILL.md; the code review, skills/code-review/SKILL.md; and the rule on the
brief of the verify sub-agent, skills/grilling/AUTONOMY.md (Verify after a build). No test runs a
session: whether a writer reads the named file is the live check at verify.

The contract (the writer of the skill text follows it), from the interface sheet of the design:

- The brief `## Code writer` of BRIEFS.md holds one input, a bullet of the list under "Inputs:",
  that names each file of the `Evidence:` field of the slice with what it settles. Its why line
  says that facts and exact values come from the file, and that no code of a prototype or of a
  check script goes into the product.
- The brief `## Test writer` of BRIEFS.md holds one input, a bullet of the list under "Inputs:",
  that names only the files of the field that carry the words `outside tool`. Its why line says
  that the stand-ins and the fixtures for that tool may follow these files, and that every
  expected value of the product comes from the spec.
- An input bullet on evidence is the bullet that names the field: `Evidence` with a capital E,
  in backticks or not, with or without its colon. The lower-case word `evidence` (the evidence of
  a failed red check, of a disputed test) does not count.
- The input of skills/slice-build/SKILL.md fills both inputs from the `Evidence:` field of the
  slice, with each path from the repo root, and leaves the input out of a brief when the field
  holds `none`, when the block has no field, or, for the test writer, when no file of it carries
  the words `outside tool`. A rule to leave the input out may stand in The input or in the input
  bullet itself.
- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line. A test looks for one sentence that holds every key pattern of
  its rule, case ignored, except the name of the field.
- A test whose name starts with `test_guard_` holds before the change by design: the code review,
  the docs writer and the verify sub-agent get no evidence today, and this change keeps it so.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
BRIEFS = SKILLS / "slice-build" / "BRIEFS.md"
SLICE_BUILD = SKILLS / "slice-build" / "SKILL.md"
CODE_REVIEW = SKILLS / "code-review" / "SKILL.md"
AUTONOMY = SKILLS / "grilling" / "AUTONOMY.md"

# The name of the field: a capital E, so that the lower-case word `evidence` does not count.
EVIDENCE = r"(?-i:`?Evidence\b:?`?)"
# The words that mark a file on a library or a tool outside the repo, in backticks or not.
OUTSIDE_TOOL = r"\boutside tools?\b"
# A path under the folder `evidence/` of a change.
EVIDENCE_PATH = r"evidence/"
# A name of an evidence file or folder in words.
EVIDENCE_WORDS = EVIDENCE + r"|\bevidence (files?|folders?)\b|" + EVIDENCE_PATH
# The words of a rule that leaves an input out of a brief.
LEAVE_OUT = (r"\bleave\b.*\bout\b|\bleaves?\b.*\bout\b|\bomit|\bput (it|this|the line) in only\b"
             r"|\bno (input|line)\b")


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


def inputs(brief):
    """The bullets of the list under the line "Inputs:" of a brief, each with its continuation."""
    lines = brief.splitlines()
    start = next((i for i, line in enumerate(lines) if line.strip() == "Inputs:"), None)
    if start is None:
        return []
    bullets = []
    for line in lines[start + 1:]:
        if line.startswith("- "):
            bullets.append(line)
        elif line.startswith("  ") and bullets:
            bullets[-1] += " " + line.strip()
        elif line.strip() and bullets:
            break
    return bullets


def bullets_after(text, marker):
    """The bullets of the list that follows the first line holding marker."""
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if marker in line), None)
    if start is None:
        return []
    bullets = []
    for line in lines[start + 1:]:
        if line.startswith("- "):
            bullets.append(line)
        elif line.startswith("  ") and bullets:
            bullets[-1] += " " + line.strip()
        elif line.strip() and bullets:
            break
    return bullets


class TextCase(unittest.TestCase):
    """A test case that reads the files lazily, so a missing file fails the test itself."""

    def briefs(self):
        return read(BRIEFS)

    def cw_brief(self):
        return section(self.briefs(), "Code writer")

    def tw_brief(self):
        return section(self.briefs(), "Test writer")

    def docs_writer(self):
        return section(self.briefs(), "Docs writer")

    def the_input(self):
        return section(read(SLICE_BUILD), "The input")

    def evidence_input(self, brief, name):
        hits = [b for b in inputs(brief) if re.search(EVIDENCE, b)]
        self.assertTrue(hits, f"no input of the brief {name} of {rel(BRIEFS)} names the "
                              f"`Evidence:` field")
        self.assertEqual(len(hits), 1,
                         f"more than one input of the brief {name} names the `Evidence:` field")
        return hits[0]

    def cw_input(self):
        return self.evidence_input(self.cw_brief(), "Code writer")

    def tw_input(self):
        return self.evidence_input(self.tw_brief(), "Test writer")

    def assertRule(self, text, name, *patterns):
        self.assertTrue(matching_sentences(text, *patterns),
                        f"no sentence of {name} holds all of {patterns}")

    def assertRuleInAny(self, texts, *patterns):
        """texts: a list of (text, name); one sentence of one of them holds every pattern."""
        found = any(matching_sentences(text, *patterns) for text, _ in texts)
        names = ", ".join(name for _, name in texts)
        self.assertTrue(found, f"no sentence of {names} holds all of {patterns}")


# ---------------------------------------------------------------------------
# evidence-for-writers: The code writer gets the evidence of its slice
# ---------------------------------------------------------------------------


class ASliceWithEvidence(TextCase):
    """Scenario: A slice with evidence. The brief names both files and what each settles."""

    def test_the_code_writer_brief_has_an_input_that_names_each_file_of_the_field(self):
        self.assertRule(self.cw_input(), "the evidence input of the code writer",
                        EVIDENCE, r"\b(each|every) (evidence )?file\b|\bfiles\b")

    def test_the_input_of_the_code_writer_says_what_each_file_settles(self):
        self.assertRule(self.cw_input(), "the evidence input of the code writer",
                        r"\bsettles?\b", r"\bfiles?\b|\bpaths?\b|<")

    def test_the_build_fills_the_input_of_the_code_writer_from_the_field(self):
        self.assertRule(self.the_input(), f"The input of {rel(SLICE_BUILD)}",
                        EVIDENCE, r"\bcode writer\b|\bcode-writer\b", r"\bbriefs?\b|\binputs?\b")

    def test_the_build_gives_each_path_from_the_repo_root(self):
        self.assertRuleInAny(
            [(self.the_input(), f"The input of {rel(SLICE_BUILD)}"),
             (self.cw_input(), "the evidence input of the code writer")],
            r"\bpaths?\b", r"\bfrom the repo root\b|\brelative to the repo root\b"
                           r"|\bfrom the root of the repo\b")


class ASliceWithNone(TextCase):
    """Scenario: A slice with none. The brief holds no line on evidence."""

    def places(self):
        return [(self.the_input(), f"The input of {rel(SLICE_BUILD)}"),
                (self.cw_input(), "the evidence input of the code writer")]

    def test_the_input_is_left_out_when_the_field_holds_none(self):
        self.assertRuleInAny(self.places(), LEAVE_OUT, r"`none`")

    def test_the_input_is_left_out_when_the_block_has_no_field(self):
        self.assertRuleInAny(self.places(), LEAVE_OUT,
                             r"\b(has|holds) no (such |`?Evidence`? )?field\b|\bno field\b"
                             r"|\bfive fields\b|\bwith no (?-i:`?Evidence)")


class TheLimitOnWhatTheCodeWriterTakes(TextCase):
    """Scenario: The limit on what the code writer takes."""

    def test_facts_and_exact_values_come_from_the_file(self):
        self.assertRule(self.cw_input(), "the evidence input of the code writer",
                        r"\bfacts?\b", r"\bexact values?\b")

    def test_no_code_of_a_prototype_or_of_a_check_script_goes_into_the_product(self):
        self.assertRule(self.cw_input(), "the evidence input of the code writer",
                        r"\bno code\b|\bnever\b|\bnot\b", r"\bprototypes?\b",
                        r"\bcheck scripts?\b")


# ---------------------------------------------------------------------------
# evidence-for-writers: The test writer gets only the evidence on outside tools
# ---------------------------------------------------------------------------


class ASliceWithAFileOnAnOutsideTool(TextCase):
    """Scenario: A slice with a file on an outside tool. The brief of the test writer names it."""

    def test_the_test_writer_brief_has_an_input_for_the_files_with_outside_tool(self):
        self.assertRule(self.tw_input(), "the evidence input of the test writer",
                        EVIDENCE, OUTSIDE_TOOL, r"\bfiles?\b|\bpaths?\b")

    def test_the_build_fills_the_input_of_the_test_writer_from_the_files_with_outside_tool(self):
        self.assertRule(self.the_input(), f"The input of {rel(SLICE_BUILD)}",
                        EVIDENCE, r"\btest writer\b|\btest-writer\b", OUTSIDE_TOOL)

    def test_the_stand_ins_and_fixtures_for_that_tool_may_follow_the_files(self):
        self.assertRule(self.tw_input(), "the evidence input of the test writer",
                        r"\bstand-ins?\b", r"\bfixtures?\b")


class ANoteOnTheDesign(TextCase):
    """Scenario: A note on the design. The test writer gets no note with no `outside tool`; the
    code writer does."""

    def test_the_input_of_the_test_writer_names_only_the_files_with_outside_tool(self):
        self.assertRule(self.tw_input(), "the evidence input of the test writer",
                        r"\bonly\b", OUTSIDE_TOOL)

    def test_the_input_of_the_code_writer_is_not_bound_to_outside_tool(self):
        cw = self.cw_input()
        self.assertFalse(re.search(r"\bonly\b[^.]*" + OUTSIDE_TOOL, cw, re.I),
                         "the evidence input of the code writer names only the files with "
                         "`outside tool`; it names each file of the field")

    def test_the_input_of_the_test_writer_is_left_out_when_no_file_carries_outside_tool(self):
        self.assertRuleInAny(
            [(self.the_input(), f"The input of {rel(SLICE_BUILD)}"),
             (self.tw_input(), "the evidence input of the test writer")],
            LEAVE_OUT + r"|\bonly where\b", OUTSIDE_TOOL, r"\bno file\b|\bnone\b|\bonly where\b")

    def test_guard_the_slice_block_input_of_the_test_writer_names_no_evidence_field(self):
        # Guard: the slice block that the test writer gets lists Delivers, Seam, May affect and
        # Done when, so the `Evidence:` line of the block, with a research note, does not reach
        # the test writer through it.
        block = [b for b in inputs(self.tw_brief()) if b.startswith("- The slice block")]
        self.assertTrue(block, "no input of the brief Test writer is the slice block")
        for bullet in block:
            self.assertRegex(bullet, r"Delivers, Seam")
            self.assertNotRegex(bullet, EVIDENCE)


class ExpectedValuesStayWithTheSpec(TextCase):
    """Scenario: Expected values stay with the spec."""

    def test_the_input_of_the_test_writer_says_every_expected_value_comes_from_the_spec(self):
        self.assertRule(self.tw_input(), "the evidence input of the test writer",
                        r"\bexpected values?\b", r"\bspec\b")

    def test_guard_step_2_still_takes_expected_values_from_the_spec_never_from_running_code(self):
        # Guard: step 2 of the brief of the test writer keeps its rule on expected values.
        self.assertRule(self.tw_brief(), "the brief Test writer",
                        r"\bexpected values\b", r"\bspec or its worked examples\b",
                        r"\bnever from running code\b")


# ---------------------------------------------------------------------------
# evidence-for-writers: The other sub-agents get no evidence
# ---------------------------------------------------------------------------


class TheCodeReviewOfAChangeWithEvidence(TextCase):
    """Scenario: The code review of a change with evidence. Guards: the code review does not
    change in this change."""

    def test_guard_the_code_review_skill_names_no_path_under_evidence(self):
        self.assertNotRegex(read(CODE_REVIEW), EVIDENCE_PATH)

    def test_guard_the_prompt_of_the_code_review_names_no_evidence_file_or_folder(self):
        prompt = bullets_after(read(CODE_REVIEW), "Standards sub-agent prompt")
        self.assertTrue(prompt, f"{rel(CODE_REVIEW)} holds no Standards sub-agent prompt")
        for bullet in prompt:
            self.assertNotRegex(bullet, re.compile(EVIDENCE_WORDS, re.I))


class TheDocsWriterAndTheVerifySubAgent(TextCase):
    """Scenario: The docs writer and the verify sub-agent. Guards: neither brief gets evidence."""

    def test_guard_the_brief_of_the_docs_writer_names_no_path_under_evidence(self):
        docs = self.docs_writer()
        self.assertTrue(docs, f"{rel(BRIEFS)} holds no brief Docs writer")
        self.assertNotRegex(docs, EVIDENCE_PATH)

    def test_guard_no_input_of_the_docs_writer_names_evidence(self):
        docs_inputs = inputs(self.docs_writer())
        self.assertTrue(docs_inputs, "the brief Docs writer has no inputs")
        for bullet in docs_inputs:
            self.assertNotRegex(bullet, re.compile(EVIDENCE_WORDS, re.I))

    def verify_after_a_build(self):
        return section(read(AUTONOMY), "Verify after a build")

    def test_guard_the_rule_on_the_verify_sub_agent_names_no_path_under_evidence(self):
        text = self.verify_after_a_build()
        self.assertTrue(text, f"{rel(AUTONOMY)} holds no section Verify after a build")
        self.assertNotRegex(text, re.compile(EVIDENCE_WORDS, re.I))

    def test_guard_the_brief_of_the_verify_sub_agent_names_nothing_of_the_build(self):
        self.assertRule(self.verify_after_a_build(), f"Verify after a build of {rel(AUTONOMY)}",
                        r"\bbrief\b", r"\bverify command\b", r"\bnothing of the build\b")


if __name__ == "__main__":
    unittest.main()
