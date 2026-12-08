"""Tests for the writing review of merge-explore-propose: the router of the Idea command, the
load of the repo's `openspec-explore` skill on the design route only, the park message, and the
behaviour fixes of the review (group A of the findings).

The seam is the skill text under skills/, read by unit tests, as in
maintainer/test_idea_skill.py. No test runs a session.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence, as in maintainer/test_idea_skill.py: a sentence ends at a full
  stop, at a question or exclamation mark, or at the end of a line (a list item or a table row is
  a sentence of its own). A test looks for one sentence that holds every key pattern of its rule,
  case ignored. The front matter of a skill is not read, unless a test says so.
- The router of skills/idea/SKILL.md is a table or a list (a run of lines that start with `|`,
  `-`, `*` or `<n>.`) that stands before the checks of the start ("look for an old place"), before
  the first `## ` heading and before the first numbered step. It holds one row or item for each
  input: a new idea or a topic goes to the facts and the grill; a design question goes to the
  design-question step (a row that names "design question" and a step, a section, a stop or
  `openspec-explore`); the name of a run resumes; the name of a change refines; no input picks
  the run.
- The design route of skills/idea/SKILL.md is each `##`/`###`/`####` section whose heading names
  "design question", and each block of the body that names "design question": a line at the left
  margin (a numbered step, a paragraph, a list item or a table row) with the indented lines under
  it. Every load of `openspec-explore` (a sentence that names it and loads it, reads its
  `SKILL.md` or follows its text) stands in the design route, and at least one does. Outside the
  design route, the only sentence of the idea skill that names `openspec-explore` or
  "OpenSpec's explore skill" is the one that says the command takes the place of that skill
  (check_tree CHECK10 needs the name). The override for the capture offer of that skill (a
  capture of the talk as a change is the write stage) stands in the design route.
- The park message: one sentence of skills/inbox/SKILL.md names a park, the branch, the draft
  pull request and `/idea-to-code:build <change>`; one names the card of a parked run leaving
  In review.
"""

import re
import unittest

from maintainer.test_idea_skill import (IDEA, LEDGER_MD, OWNER_GATE, PR, REPO_ROOT, SKILLS,
                                        SLICE_BUILD, START_OLD, WRITE, first_sentence_pos,
                                        has_sentence, read, sentences)

INBOX = SKILLS / "inbox" / "SKILL.md"
LEDGER_SKILL = SKILLS / "ledger" / "SKILL.md"
GRILLING = SKILLS / "grilling" / "SKILL.md"

DESIGN = r"design[- ]question"
EXPLORE = r"openspec-explore|OpenSpec's explore skill|\bexplore skill\b"
LOADS = r"\bload|read_file|SKILL\.md|follow (that|its) text"
TAKES_THE_PLACE = r"takes? the place of|in (the )?place of"
CHANGE = r"<(change|name)>"


def body(text):
    """The text without its front matter."""
    return re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)


def subsection(text, heading):
    """The lines under a `##`/`###` heading that starts with `heading`, up to the next heading of
    the same or a higher level, or ''."""
    found = re.search(r"(?m)^(#{2,4}) " + re.escape(heading) + r".*$", text)
    if not found:
        return ""
    level = len(found.group(1))
    rest = text[found.end():]
    end = re.search(r"(?m)^#{2,%d} " % level, rest)
    return rest[:end.start()] if end else rest


# ---------------------------------------------------------------------------
# The router and the design route of skills/idea/SKILL.md
# ---------------------------------------------------------------------------


def blocks_before_the_steps(text):
    """The tables and lists of the body that end before the checks of the start, the first `## `
    heading and the first numbered step: each a list of lines."""
    limits = [len(text)]
    for pattern in (re.escape(START_OLD), r"(?m)^## ", r"(?m)^1\. "):
        found = re.search(pattern, text, re.I)
        if found:
            limits.append(found.start())
    head = text[:min(limits)]
    out, current = [], []
    for line in head.splitlines():
        if re.match(r"\s*(\||[-*] |\d+\. )", line):
            current.append(line)
        else:
            if current:
                out.append(current)
            current = []
    if current:
        out.append(current)
    return out


ROUTES = {
    "a new idea or a topic: the facts and the grill": (r"\bidea\b|\btopic\b", r"\bfacts?\b", r"\bgrill\b"),
    "a design question: the design-question step": (DESIGN, r"\bstep\b|\bsection\b|\bstops?\b|\bbelow\b|openspec-explore"),
    "the name of a run: resume": (r"\brun\b", r"\bresumes?\b"),
    "the name of a change: refine": (r"\bchange\b", r"\brefines?\b|A written change"),
    "no input: pick the run": (r"\bno input\b|\bno (text|argument|idea)\b|\bempty\b|\bnothing\b", r"\brun\b"),
}


def missing_routes(block):
    return [name for name, pats in ROUTES.items()
            if not any(all(re.search(p, line, re.I) for p in pats) for line in block)]


def router(text):
    """The first block before the steps that names every input with its route, or None."""
    for block in blocks_before_the_steps(text):
        if not missing_routes(block):
            return block
    return None


def design_regions(text):
    """The spans (start, end) of the design route in the body."""
    spans = []
    for found in re.finditer(r"(?m)^(#{2,4}) .*$", text):
        if re.search(DESIGN, found.group(0), re.I):
            level = len(found.group(1))
            rest = text[found.end():]
            end = re.search(r"(?m)^#{2,%d} " % level, rest)
            spans.append((found.start(), found.end() + (end.start() if end else len(rest))))
    # A block: a line at the left margin with the indented or blank lines under it.
    starts = [m.start() for m in re.finditer(r"(?m)^\S", text)] + [len(text)]
    for start, end in zip(starts, starts[1:]):
        if re.search(DESIGN, text[start:end], re.I):
            spans.append((start, end))
    return spans


def mentions(text, pattern):
    """Each (offset, sentence) of the body whose sentence holds the pattern."""
    out = []
    offset = 0
    for line in text.splitlines(keepends=True):
        cursor = 0
        for part in re.split(r"(?<=[.!?])\s+", line.strip()):
            if not part:
                continue
            at = line.find(part, cursor)
            cursor = at + len(part)
            if re.search(pattern, part, re.I):
                out.append((offset + at, part))
        offset += len(line)
    return out


def inside(pos, spans):
    return any(start <= pos < end for start, end in spans)


class TheRouterOfTheIdeaCommand(unittest.TestCase):
    """B1 as the owner decided it: skills/idea/SKILL.md opens with a router that names each of the
    five inputs and its route."""

    def test_the_router_names_each_input_and_its_route_before_the_checks_of_the_start(self):
        text = body(read(IDEA))
        blocks = blocks_before_the_steps(text)
        best = min((missing_routes(b) for b in blocks), key=len, default=list(ROUTES))
        self.assertIsNotNone(router(text),
                             "skills/idea/SKILL.md has no router table or list before the checks of "
                             "the start that names every input and its route; the best block "
                             "misses: %s" % best)

    def test_the_body_names_that_the_command_takes_the_place_of_openspec_explore(self):
        # check_tree CHECK10 needs the name; the body keeps one line for it.
        self.assertTrue(has_sentence(body(read(IDEA)), r"openspec-explore", TAKES_THE_PLACE),
                        "no sentence of the body of skills/idea/SKILL.md says that the command "
                        "takes the place of the repo's `openspec-explore` skill")


class ADecidedIdeaSkipsOpenSpecsExploreSkill(unittest.TestCase):
    """Scenario: A decided idea skips OpenSpec's explore skill (idea-phase, A design question stops
    before the grill)."""

    def test_no_step_that_every_input_runs_loads_openspec_explore(self):
        text = body(read(IDEA))
        spans = design_regions(text)
        loads = [(pos, s) for pos, s in mentions(text, r"openspec-explore")
                 if re.search(LOADS, s, re.I)]
        outside = [s for pos, s in loads if not inside(pos, spans)]
        self.assertEqual(outside, [], "skills/idea/SKILL.md loads `openspec-explore` outside the "
                         "design-question route")

    def test_the_design_question_route_loads_openspec_explore(self):
        text = body(read(IDEA))
        spans = design_regions(text)
        loads = [s for pos, s in mentions(text, r"openspec-explore")
                 if re.search(LOADS, s, re.I) and inside(pos, spans)]
        self.assertTrue(loads, "the design-question route of skills/idea/SKILL.md loads no "
                        "`openspec-explore`")

    def test_no_override_of_openspec_explore_stands_outside_the_design_route(self):
        text = body(read(IDEA))
        spans = design_regions(text)
        bad = [s for pos, s in mentions(text, EXPLORE)
               if not inside(pos, spans) and not re.search(TAKES_THE_PLACE, s, re.I)]
        bad += ["WRITE.md: " + s for _, s in mentions(body(read(WRITE)), EXPLORE)]
        self.assertEqual(bad, [], "the idea skill names OpenSpec's explore skill outside the "
                         "design-question route")

    def test_the_override_of_the_capture_offer_stands_in_the_design_route(self):
        text = body(read(IDEA))
        spans = design_regions(text)
        hits = [s for pos, s in mentions(text, r"\bcapture")
                if inside(pos, spans) and re.search(r"write stage|change folder|change files", s, re.I)]
        self.assertTrue(hits, "the design-question route of skills/idea/SKILL.md does not say "
                        "that a capture of the talk as a change is the write stage")


# ---------------------------------------------------------------------------
# plannotator-inbox: The owner parks the change (A9)
# ---------------------------------------------------------------------------


class TheOwnerParksTheChange(unittest.TestCase):
    """Scenario: The owner parks the change."""

    def test_the_park_message_names_the_branch_the_draft_and_the_build_command(self):
        self.assertTrue(has_sentence(body(read(INBOX)), r"\bpark", r"\bbranch\b", r"draft pull request",
                                     r"/idea-to-code:build " + CHANGE),
                        "no sentence of skills/inbox/SKILL.md names the park with the branch, the "
                        "draft pull request and `/idea-to-code:build <change>`")

    def test_the_card_of_a_parked_run_leaves_in_review(self):
        self.assertTrue(has_sentence(body(read(INBOX)), r"\bpark", r"\bcard\b", r"In review",
                                     r"\bleaves?\b|\bout of\b|\bmoves?\b|no longer|\bleft\b"),
                        "no sentence of skills/inbox/SKILL.md takes the card of a parked run out "
                        "of In review")


# ---------------------------------------------------------------------------
# Group A of the findings
# ---------------------------------------------------------------------------


class TheOwnerGate(unittest.TestCase):

    def test_a1_the_done_when_names_the_draft_pull_request_at_the_plan_gate(self):
        self.assertTrue(has_sentence(body(read(OWNER_GATE)), r"\bDone when\b", r"plan gate",
                                     r"draft pull request"),
                        "no Done when of skills/owner-gate/SKILL.md waits for the draft pull "
                        "request at the plan gate")

    def test_a2_at_step_the_plan_gate_hands_on_by_naming_the_build_command(self):
        self.assertTrue(has_sentence(body(read(OWNER_GATE)), r"`step`", r"/idea-to-code:build " + CHANGE),
                        "no sentence of skills/owner-gate/SKILL.md says that at `step` the Idea "
                        "phase names `/idea-to-code:build <change>`")


CLAIM_UPDATE = r"`?claim update`?"
STEP_DECIDES = r"calling step|step that calls|\bsays when\b|as the (calling )?step says|\bunless\b|same mark"


class TheLedger(unittest.TestCase):

    def test_a3_no_sentence_runs_claim_update_on_every_listed_claim(self):
        bad = []
        for path in (LEDGER_SKILL, LEDGER_MD):
            for s in sentences(body(read(path))):
                if (re.search(CLAIM_UPDATE, s, re.I) and re.search(r"up again", s, re.I)
                        and not re.search(STEP_DECIDES, s, re.I)):
                    bad.append("%s: %s" % (path.relative_to(REPO_ROOT), s))
        self.assertEqual(bad, [], "a sentence runs `claim update` on each claim that is looked up "
                         "again, whatever the calling step says")

    def test_a4_run_names_the_change_folder_for_the_ledger_after_the_write_stage(self):
        self.assertTrue(has_sentence(body(read(LEDGER_SKILL)), r"--run", r"write stage",
                                     r"change folder|openspec/changes/" + CHANGE),
                        "no sentence of skills/ledger/SKILL.md says that `--run` names the change "
                        "folder for the ledger after the write stage")

    def test_a12_ledger_md_names_claim_update_at_the_claim_check_as_a_build_write(self):
        self.assertTrue(has_sentence(body(read(LEDGER_MD)), r"\bbuild\b", CLAIM_UPDATE,
                                     r"claims? check|first slice"),
                        "no sentence of skills/grilling/LEDGER.md names `claim update` at the claim "
                        "check as a write of the build")


class TheBuild(unittest.TestCase):

    def test_a4_a_change_with_no_ledger_has_no_claim_to_check(self):
        self.assertTrue(has_sentence(body(read(SLICE_BUILD)), r"\bexits? 2\b|\bexit code 2\b",
                                     r"no ledger|no `questions\.yaml`",
                                     r"no claim|\bgo(es)? on\b"),
                        "no sentence of skills/slice-build/SKILL.md says that exit 2 of the claim "
                        "check (no ledger) lets the build go on")

    def test_a5_the_tests_commit_rule_carries_the_ledger_and_its_hash_after_claim_update(self):
        rule = subsection(read(SLICE_BUILD), "(d)")
        self.assertTrue(rule, "skills/slice-build/SKILL.md has no section (d)")
        self.assertTrue(has_sentence(rule, r"questions\.yaml\.sha256", r"first commit",
                                     CLAIM_UPDATE),
                        "no sentence of (d) of skills/slice-build/SKILL.md lets the first commit "
                        "carry `questions.yaml` and `questions.yaml.sha256` after `claim update`")

    def test_a5_no_sentence_names_the_tests_commit_of_s1_as_the_carrier(self):
        bad = [s for s in sentences(body(read(SLICE_BUILD))) if re.search(r"tests commit of S1", s, re.I)]
        self.assertEqual(bad, [], "skills/slice-build/SKILL.md still lets the tests commit of S1 "
                         "carry the ledger edit")

    def test_a6_the_first_mention_of_the_apply_guidance_names_openspec_config_yaml(self):
        text = body(read(SLICE_BUILD))
        first = next((s for s in sentences(text) if re.search(r"apply guidance", s, re.I)), None)
        self.assertIsNotNone(first, "skills/slice-build/SKILL.md names no apply guidance")
        self.assertRegex(first, r"openspec/config\.yaml",
                         "the first sentence of skills/slice-build/SKILL.md that names the apply "
                         "guidance does not say where it stands")


class TheIdeaSkill(unittest.TestCase):

    def test_a7_the_bug_and_track_rules_stand_inside_the_grill_step(self):
        text = body(read(IDEA))
        grill = first_sentence_pos(text, r"idea-to-code:grilling", r"run the grill")
        done = first_sentence_pos(text, r"\bDone when\b", r"stop rule")
        self.assertGreaterEqual(grill, 0, "skills/idea/SKILL.md loads no grill")
        self.assertGreaterEqual(done, 0, "the grill of skills/idea/SKILL.md has no Done when")
        for name, pats in (("the bug rule", (r"idea-to-code:diagnosing-bugs",)),
                           ("the track rule", (r"track question",))):
            with self.subTest(rule=name):
                pos = first_sentence_pos(text, *pats)
                self.assertGreaterEqual(pos, 0, "skills/idea/SKILL.md holds no %s" % name)
                self.assertTrue(grill < pos < done,
                                "%s of skills/idea/SKILL.md stands outside the grill step, after "
                                "its Done when" % name)

    def test_a8_a_refine_appends_a_started_event(self):
        text = body(read(IDEA)) + "\n" + body(read(WRITE))
        self.assertTrue(has_sentence(text, r"\brefine", r"\bevent\b", r"`started`"),
                        "no sentence of the idea skill appends the `started` event of a refine")


class ThePrSkill(unittest.TestCase):

    def test_a10_the_draft_takes_the_title_of_the_change_as_it_will_merge(self):
        self.assertTrue(has_sentence(body(read(PR)), r"\bdraft\b", r"\btitle\b", r"\bmerge"),
                        "no sentence of skills/pr/SKILL.md gives the draft the title of the change "
                        "as it will merge")

    def test_a10_ship_checks_the_title_against_the_built_change(self):
        self.assertTrue(has_sentence(body(read(PR)), r"\bShip\b", r"\btitle\b"),
                        "no sentence of skills/pr/SKILL.md checks the title at Ship")


class TheGrill(unittest.TestCase):

    def test_a11_no_sentence_keeps_research_or_a_prototype_out_of_the_grill(self):
        bad = []
        for path in sorted(SKILLS.rglob("*.md")):
            if path.name == "CREDITS.md":
                continue
            for s in sentences(body(read(path))):
                if (re.search(r"\bnever (runs? )?(inside|in) the grill", s, re.I)
                        and re.search(r"research|prototype|side step", s, re.I)):
                    bad.append("%s: %s" % (path.relative_to(REPO_ROOT), s))
        self.assertEqual(bad, [], "a sentence still keeps research or a prototype out of the "
                         "grill, though research runs beside it")


if __name__ == "__main__":
    unittest.main()
