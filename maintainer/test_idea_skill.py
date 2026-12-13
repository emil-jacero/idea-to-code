"""Tests for slice S2 of merge-explore-propose: the Idea skill.

The seam is the skill text of skills/idea/ (SKILL.md and WRITE.md) and of the skills that name
the step commands, read by unit tests, plus maintainer/check_tree.py, run on the repo and on
scratch copies of the tree with one planted fault. No test runs a session. The trial in headless
sessions is slice S7.

The contract (the writer of the skill text and of check_tree.py follows it):

- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item or a table row is a sentence of its own). A test
  looks for one sentence that holds every key pattern of its rule, case ignored. Removing that
  sentence turns the test red. A missing skills/idea/SKILL.md or skills/idea/WRITE.md fails each
  test that reads it, on an assertion.
- skills/idea/SKILL.md holds the start, the run, the facts and claims, the design stop, the grill,
  a changed claim that opens a grill entry, and the read of `WRITE.md` when the grill ends.
  skills/idea/WRITE.md holds the write stage. "The idea skill" below means both files.
- An order rule compares the first place of two strings in the body of one file (the front
  matter is not read). So WRITE.md names `ledger.py settled` and `claims check` before the first
  place where it names the repo's `openspec-propose` skill.
- The old step names `explore` and `propose` may stand in RUN.md and LEDGER.md only in backticks
  or in a code block: a resumed run of the old steps is named that way.
- No file under skills/ names `idea-to-code:explore` or `idea-to-code:propose`, with or without
  the leading `/`. No file under skills/ holds the words `fast path`.
- check_tree.py: `COMMANDS` holds build, idea and verify, and the tree check passes on the repo.
  A copy of the tree fails with a new FAIL line when it holds `skills/explore/` or
  `skills/propose/`, when it lacks `skills/idea/`, when a file under skills/ names
  `/idea-to-code:explore` or `/idea-to-code:propose`, when skills/idea/SKILL.md lacks the stop
  that names the setup command, the pointer at `CONVERT.md` or the key of the OpenSpec store
  (`repo.openspec_store`), and when skills/idea/WRITE.md lacks the key of the slice check script
  (`repo.commands.slice_check`). Slice S8 of config-form replaced the two old switches here.
- Slice S3 adds the idea-phase scenarios The run starts on the default branch, The build picks
  up the branch, The plan gate waits and The plan gate has its outcome. WRITE.md creates or
  switches to the change's own branch before it loads `openspec-propose`, and commits the change
  folder as the plan commit before it loads `idea-to-code:owner-gate`. The working branch of
  skills/build/ and skills/slice-build/ is the change's own branch, and no sentence of
  skills/slice-build/SKILL.md says that the first commit of the build carries the change folder.
  The owner gate pushes the branch and opens a draft pull request after the plan gate's outcome;
  the `pr` skill opens it with `--draft`. The park question, the push check and Ship are tested
  in maintainer/test_owner_gate_skill.py and maintainer/test_autonomy_rule.py.
- Slice S4 adds the refine of a written change: the idea-phase scenario A parked change is
  refined, and the question-ledger scenarios of The idea command refines a written change.
  skills/idea/SKILL.md states the refine: `/idea-to-code:idea <change>` on a written change
  reads `openspec/changes/<change>/questions.yaml`, runs `claims check` on the change folder,
  reopens the grill only for what changed, and the change files are rewritten, committed on the
  change's own branch, and the plan gate applies again (these three may stand in SKILL.md or
  WRITE.md). `<name>` stands for `<change>` in each path. The claim check of the build is tested
  in maintainer/test_pick_up.py. Slice S4 of build-apply-lessons removes the end of the refine at
  the first tests commit (the scenario The build has started): the refine of a part-built change
  is tested in maintainer/test_design_flaw.py.
- The fix round after verify (the owner's answers at verify):
  - The plan commit holds the change folder and the files that the write stage wrote from
    captures (step 8 of WRITE.md: the glossary, a decision record). One sentence of WRITE.md names
    the plan commit, the change folder and the captures, after the first place of `captures/`.
    skills/pr/SKILL.md says in one sentence that the draft holds only the change folder and the
    files written from captures (the word `captures` stands in it); skills/owner-gate/SKILL.md
    points at it (the writing review, C4: the rule stands in the pr skill only). No sentence of
    these three files still says "only the change folder" or "the change folder and nothing else"
    without naming the captures, and no sentence says that a file of step 8, or a file written
    from a capture, stays out of the plan commit.
  - The grill of a refine writes the ledger of the change, `openspec/changes/<change>/questions.yaml`,
    and no other file of the checkout: one sentence of SKILL.md says so (a guard: the text holds it).
  - A run folder that exists already gets one question first, resume that run or take a new name,
    and that sentence stands before the one that appends the `started` event of `--step idea`
    (a guard: the text holds it).
- Slice S6 of idea-stages-and-ledger (the eight stages of the Idea phase). The seam is the text
  of skills/idea/SKILL.md, skills/idea/LEVELS.md, skills/idea/WRITE.md and skills/grilling/SEAM.md.
  A missing LEVELS.md reads as an empty text, so each test of it fails on an assertion.
  - SKILL.md names the eight stages in order in one sentence, one list or one table: Intake,
    Facts, Product design, Architecture design, Program design, Slices and tests, Write, Checks
    and gate (the long names of the levels). That place names no side work. No sentence of the
    Idea skill (SKILL.md, LEVELS.md, WRITE.md) says that the phase has two stages.
  - LEVELS.md names the four levels in order; asks the open decisions of a level only when no
    decision of a level above it is open; makes no stop and asks no approval between two levels
    when no decision is open, and settles the agent's own choices with `choice`; runs side work
    (research among it) as a branch from a level, in its own folder, asks the other open points
    of the level meanwhile and settles the point at that level with the finding; gives each
    entry the entry whose answer opened it (`--opened-by`), or `idea`, and the scope of the level
    that it is asked at, naming the four scopes `product`, `architecture`, `program-design` and
    `slices`.
  - SKILL.md checks the name of the run against the active change folders and the branches
    before `ledger.py init`, asks one question on a clash (refine that change or take a new name)
    before any write, and asks no question when the name is free.
  - WRITE.md asks no question on the name of a change (no case of a change of the same name).
  - No sentence of SEAM.md gives a seam `program-design` (slice S2 of idea-seams-and-program-design
    moves a seam to the scope `architecture`).
- Slice S7 of idea-stages-and-ledger (the second look, the doubts and the refine). The seam is
  the text of skills/idea/LEVELS.md, skills/idea/WRITE.md and skills/idea/SKILL.md (the slice-build
  scenarios of S7 are in maintainer/test_design_flaw.py).
  - LEVELS.md replaces a wrong decision of a level above at its own level, with the scope of
    that decision, and gives each decision that it opened a second look before it goes on at the
    lower level. A marked choice of the agent, of a rule or a delegated one is kept with one
    sentence why (`keep`), or replaced, and a kept choice asks the owner nothing. A marked answer
    of the owner goes back to the owner as a question that replaces it, with the same options and
    the earlier answer as the recommended choice; the session never keeps it by itself, and the
    write stage waits until the owner has answered it. The same answer given again leaves no
    entry waiting. At the end of Program design the agent marks with `doubt` the own choices it
    is least sure of, at least one and at most five, each doubt one sentence on what could make
    the choice wrong; with no choice of the agent it marks nothing.
  - WRITE.md: the step that runs `ledger.py settled` names an entry that waits for a second look,
    writes no change file on exit 1, and a marked choice is kept or replaced before the write.
  - The section `## A written change` of SKILL.md: the refine replaces the decision that the flaw
    names, its grill goes on at the level of that decision, asks no question of a level above it,
    and gives each marked decision its second look.
- Slice S8 of idea-stages-and-ledger (the cut and the tests that a slice may affect). The seam is
  the text of skills/grilling/CUT.md, skills/idea/LEVELS.md and skills/idea/WRITE.md (the config
  and the briefs are tested in maintainer/test_openspec_config_example.py and
  maintainer/test_writer_context.py). A missing CUT.md reads as an empty text, so each test of
  it fails on an assertion.
  - CUT.md: the first slice (or slice 1) is the tracer bullet; it is one scenario that crosses
    every layer that the change touches, with the least behaviour, on real code, and depends on
    no slice. Each later slice adds one capability and names a scenario that no earlier slice
    made true. A change of one slice, a slice that only adds tests and a refactor that changes no
    behaviour have no tracer bullet: the three kinds and the words "no tracer bullet" (or "the
    rule of the cut does not apply") stand in one passage, a sentence or a lead line with the
    list right under it. A change of one slice is cut nothing.
  - LEVELS.md: the stage Slices and tests reads CUT.md and records the cut as an entry of the
    scope `slices`. (Slice S2 of idea-seams-and-program-design removes the seams after the cut,
    the cut as their parent and the one question per distinct seam.)
  - WRITE.md writes a line `May affect:` after the `Seam` of each slice block where the rule of
    the repo names the field, with paths of existing test files or `none`, and writes none where
    the rule names no such field.
- Slice S9 of idea-stages-and-ledger (the write stage prints the decisions file). The seam is the
  text of skills/idea/WRITE.md, skills/grilling/LEDGER.md and skills/slice-build/SKILL.md (the
  plan gate is tested in maintainer/test_owner_gate_skill.py, the briefs in
  maintainer/test_writer_context.py).
  - WRITE.md runs the `decisions` command of the ledger tool on the change folder after the ledger
    is moved there, and one sentence puts `decisions.md` into the plan commit.
  - WRITE.md writes one line under the `## Decisions` heading of `design.md` that names
    `decisions.md`, says that the design holds no decision of its own, and no longer says that
    each decision in `design.md` stands under a `###` title.
  - After the plan in LEDGER.md and one sentence of skills/slice-build/SKILL.md let the commit
    that carries the ledger carry `decisions.md` too. A short form is enough: one sentence with
    the commit, the ledger (or `questions.yaml`) and `decisions.md`.
- Slice S2 of idea-seams-and-program-design (the seam map at Architecture design). The seam is the
  text of skills/grilling/SEAM.md, skills/idea/LEVELS.md (its section `## The seam map`),
  skills/idea/SKILL.md and skills/grilling/LEDGER.md. A missing section reads as an empty text,
  so each test of it fails on an assertion.
  - SEAM.md has the title `# The seam map` and the sections `## A row of the map`, `## A row with
    a real alternative` and `## The gap check`. A row: the part, the interface its tests go
    through, what they catch and miss, and what stands in for each outside system (the real
    thing, a fake or a contract test); a part inside another part has no seam of its own and
    names the row through which it is proven; a row is an entry of the scope `architecture`,
    with `ask` for a row with a real alternative and `choice` for every other row. No sentence
    says that a seam is always a question to the owner.
  - The gap check holds each critical behaviour and each answer of the owner at Product design
    and Architecture design against the rows; a gap is one entry (a new row, a new scenario, or
    the words "not proven by a test" with the reason); with no gap, no entry is written.
  - LEVELS.md `## The seam map`: the seams are settled at Architecture design, after the parts and
    before a choice of Program design; the stage Slices and tests asks no seam; a run that resumes
    keeps a settled seam entry of the scope `slices` and settles that seam no second time.
  - SKILL.md: the plan gate, or an owner decision that the write stage finds open, is the only
    stop after the grill, and a seam with a real alternative that no answer settled is such a
    decision; a small decided change still writes the claims and settles the seam of each part.
  - LEDGER.md: the scope `architecture` names a seam.
  - Done when: no sentence of a file under skills/ says that the stage Slices and tests asks a
    seam, or asks a seam with the cut as its parent.
- Slice S4 of tracking-item (a repo run joins a tracking item). The seams are the text of
  skills/idea/SKILL.md (with WRITE.md for the proposal) and of skills/pr/SKILL.md, from the
  blocks "The Idea phase in a repo" and "The pr skill" of the interface sheet; the section Join
  an item of skills/tracking/ITEM.md is tested in maintainer/test_tracking_skill.py.
  - SKILL.md, The track: with `repo.tracker`, one sentence asks whether the work is part of an
    open tracking item in the place of the tracker; one sentence says that the question offers no
    new item; the owner names the item or invokes `/idea-to-code:tracking`; the track question
    points at the `ITEM.md` of the tracking skill.
  - The Idea skill (SKILL.md or WRITE.md) gives a change whose idea names an item the line
    `Part of <item URL>`, as the last line of the Why section of `proposal.md`.
  - skills/pr/SKILL.md: a change that is part of an item ends its body with `Part of <item URL>`,
    before a squash footer; at the draft, the session adds the change name and the link of the
    pull request to the line of its repo in the item, by Join an item of `ITEM.md`.
"""

import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
IDEA = SKILLS / "idea" / "SKILL.md"
WRITE = SKILLS / "idea" / "WRITE.md"
RUN_MD = SKILLS / "grilling" / "RUN.md"
LEDGER_MD = SKILLS / "grilling" / "LEDGER.md"
BUILD = SKILLS / "build" / "SKILL.md"
SLICE_BUILD = SKILLS / "slice-build" / "SKILL.md"
OWNER_GATE = SKILLS / "owner-gate" / "SKILL.md"
PR = SKILLS / "pr" / "SKILL.md"
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"

OLD_COMMAND = re.compile(r"idea-to-code:(explore|propose)\b")
EXIT_1 = r"exits? 1\b|exit code 1|on exit 1"
EXIT_0 = r"exits? 0\b|exit code 0|on exit 0"

# The fixed phrases of the start of a step command, word for word from check_tree.py.
RUN_POINTER = ("Read the `RUN.md` of the `idea-to-code:grilling` skill, and find the run folder "
               "with the command it gives")
START_OLD = "look for an old place"
OLD_POINTER = "what an old place is, in the `CONVERT.md` of the `idea-to-code:setup` skill"
CONVERT_POINTER = "the `CONVERT.md` of the `idea-to-code:setup` skill"
START_FILE = "no `i2c.yaml` at the root of the repo"
CHECK_CALL = "python3 <folder of the setup skill>/check_config.py --root <root of the repo>"
CHECK_FAIL = "show the messages of the script and stop"
STOP_SETUP = "stop and name `/idea-to-code:setup`"
# The keys of the block `repo` that the Idea phase reads (config-form, slice S8): a key that
# names a place or a command is the switch of its part, and `repo.side_steps` is a switch.
STORE_KEY = "`repo.openspec_store`"
TRACKER_KEY = "`repo.tracker`"
SLICE_CHECK_KEY = "`repo.commands.slice_check`"
SWITCH_SIDE_STEPS = "`repo.side_steps` is `off`"
STORE_OFF = "no track question for a store"
TRACKER_OFF = "no track question for a tracker issue"
SIDE_KEPT_MOVE = "each folder of the run folder's `evidence/`"


def read(path):
    path = Path(path)
    assert path.is_file(), f"{path.relative_to(REPO_ROOT)} does not exist"
    return path.read_text(encoding="utf-8")


def read_or_empty(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def flat(text):
    return re.sub(r"\s+", " ", text)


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


def first_sentence_pos(text, *patterns):
    """The place in text of the first sentence that holds every pattern, or -1."""
    pats = [re.compile(p, re.I) for p in patterns]
    for s in sentences(text):
        if all(p.search(s) for p in pats):
            return text.find(s)
    return -1


def without_code(text):
    """The text with its fenced code blocks and its code spans taken out."""
    text = re.sub(r"(?ms)^```.*?^```", "", text)
    return re.sub(r"`[^`\n]*`", "", text)


class TextCase(unittest.TestCase):
    """A test case that reads the idea skill lazily, so a missing file fails the test itself."""

    def idea(self):
        return read(IDEA)

    def write(self):
        return read(WRITE)

    def both(self):
        return read(IDEA) + "\n" + read(WRITE)

    def assertRule(self, text, name, *patterns):
        self.assertTrue(has_sentence(text, *patterns),
                        f"no sentence of {name} holds all of {patterns}")

    def assertBefore(self, text, name, first, later):
        text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
        self.assertIn(first, text, f"{name} does not hold {first!r}")
        self.assertIn(later, text, f"{name} does not hold {later!r}")
        self.assertLess(text.index(first), text.index(later),
                        f"in {name}, {first!r} does not stand before {later!r}")


# ---------------------------------------------------------------------------
# idea-phase: One step command takes an idea to a reviewed change
# ---------------------------------------------------------------------------


class TheOwnerStartsWithAnIdea(TextCase):
    """Scenario: The owner starts with an idea."""

    def test_front_matter_names_the_command_idea(self):
        text = self.idea()
        self.assertRegex(text, r"\A---\n(?:(?!---).*\n)*?name: idea\n")
        self.assertRegex(text, r"\A---\n(?:(?!---).*\n)*?description: ")
        self.assertRegex(text, r"\A---\n(?:(?!---).*\n)*?argument-hint: ")

    def test_the_input_is_an_idea_a_topic_or_the_name_of_a_run(self):
        # The writing review (B1, C13) moves the inputs into a router table or list: one block of
        # that form that names an idea, a topic and a run holds the rule as well as one sentence.
        text = self.idea()
        pats = (r"\bidea\b", r"\btopic\b", r"\brun\b")
        head = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
        ends = [m.start() for m in (re.search(re.escape(START_OLD), head, re.I),
                                    re.search(r"(?m)^## |^1\. ", head)) if m]
        head = head[:min(ends, default=len(head))]
        blocks = re.findall(r"(?m)(?:^[ \t]*(?:\||[-*] |\d+\. ).*\n?)+", head)
        in_block = any(all(re.search(p, block, re.I) for p in pats) for block in blocks)
        self.assertTrue(in_block or has_sentence(text, r"\binput\b", *pats),
                        "neither one sentence nor the router of skills/idea/SKILL.md names an "
                        "idea, a topic and a run as the input")

    def test_the_session_starts_a_run_in_the_run_folder(self):
        self.assertIn(RUN_POINTER, flat(self.idea()))

    def test_the_run_starts_with_a_started_event_of_the_step_idea(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"ledger\.py event", r"`started`", r"--step idea")

    def test_the_session_runs_the_grill(self):
        self.assertIn("idea-to-code:grilling", self.idea())
        self.assertRule(self.idea(), "skills/idea/SKILL.md", r"run the grill")


class NoOldCommandIsLeft(unittest.TestCase):
    """Scenario: No old command is left (read directly; the tree check is tested below)."""

    def test_no_folder_explore_or_propose_under_skills(self):
        for name in ("explore", "propose"):
            with self.subTest(folder=name):
                self.assertFalse((SKILLS / name).exists(), f"skills/{name}/ still exists")

    def test_no_file_under_skills_names_an_old_command(self):
        hits = []
        for path in sorted(SKILLS.rglob("*")):
            if not path.is_file():
                continue
            try:
                lines = path.read_text(encoding="utf-8").splitlines()
            except UnicodeDecodeError:
                continue
            for number, line in enumerate(lines, 1):
                if OLD_COMMAND.search(line):
                    hits.append(f"{path.relative_to(REPO_ROOT)}:{number}")
        self.assertEqual(hits, [], "files under skills/ name an old command:\n" + "\n".join(hits))


# ---------------------------------------------------------------------------
# idea-phase: The grill comes before the write
# ---------------------------------------------------------------------------


class TheGrillWritesNoFileOfTheCheckout(TextCase):
    """Scenario: The grill writes no file of the checkout (run-folder: A grill in a checkout)."""

    def test_while_the_grill_runs_the_session_writes_only_the_run_folder(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"\bgrill\b", r"run folder",
                        r"\bonly\b|no file of the checkout|nothing in the checkout")


class ADesignQuestionStopsBeforeTheGrill(TextCase):
    """Scenario: A design question stops before the grill."""

    def test_a_design_question_is_named(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md", r"design question")

    def test_the_session_shows_the_design_its_recommendation_and_one_next_step(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"recommendation", r"open questions", r"next step")

    def test_no_change_folder_before_the_owner_approves_the_design(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"approves? the design", r"no change folder")

    def test_no_grill_question_before_the_owner_approves_the_design(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"grill question", r"approves? the design")


# ---------------------------------------------------------------------------
# idea-phase: The write stage waits for a settled ledger
# question-ledger: The write stage starts only when no entry is open
# ---------------------------------------------------------------------------


class AnOpenEntryHoldsTheWriteBack(TextCase):
    """Scenarios: An open entry holds the write back; An open entry holds the write stage back."""

    def test_the_write_stage_runs_settled_on_the_run_folder(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", r"ledger\.py settled", r"--run")

    def test_settled_runs_before_the_openspec_propose_skill(self):
        self.assertBefore(self.write(), "skills/idea/WRITE.md", "ledger.py settled", "openspec-propose")

    def test_on_exit_1_the_write_stage_writes_no_change_file(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        EXIT_1, r"no change file|writes? nothing|no file of the change")

    def test_on_exit_1_the_session_goes_back_to_the_grill(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", EXIT_1, r"\bgrill\b")


class ASettledLedgerStartsTheWrite(TextCase):
    """Scenarios: A settled ledger starts the write; All entries are settled."""

    def test_the_skill_reads_write_md_when_the_grill_ends(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"WRITE\.md", r"\bgrill\b", r"\bends?\b|\bended\b|stop rule")

    def test_the_write_stage_runs_in_the_same_session(self):
        self.assertRule(self.both(), "the idea skill",
                        r"same session", r"WRITE\.md|write stage")

    def test_on_exit_0_the_write_starts_with_no_question_to_the_owner(self):
        self.assertRule(self.both(), "the idea skill", EXIT_0, r"no question")


# ---------------------------------------------------------------------------
# idea-phase: The plan gate is the only stop after the grill
# ---------------------------------------------------------------------------


class TheGrillEndsAtStep(TextCase):
    """Scenario: The grill ends at step."""

    def test_the_plan_gate_is_the_only_stop_after_the_grill(self):
        self.assertRule(self.both(), "the idea skill", r"plan gate", r"only stop")

    def test_the_write_stage_applies_the_plan_gate(self):
        self.assertIn("idea-to-code:owner-gate", self.write())
        self.assertRule(self.write(), "skills/idea/WRITE.md", r"plan gate")

    def test_no_question_on_whether_to_write_the_change(self):
        text = self.both()
        bad = [s for s in sentences(text)
               if re.search(r"\bask", s, re.I) and re.search(r"\bwhether\b", s, re.I)
               and re.search(r"write (the )?change|to write", s, re.I)]
        self.assertEqual(bad, [], "the idea skill asks whether to write the change")


# ---------------------------------------------------------------------------
# idea-phase: A decided change has a grill with no question
# ---------------------------------------------------------------------------


class ASmallDecidedChange(TextCase):
    """Scenario: A small decided change (run-folder: A decided change starts a run)."""

    def test_a_decided_change_gets_a_grill_with_no_question(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"\bgrill\b", r"no question", r"decided|no open decision|small change")

    def test_the_session_still_writes_the_claims_and_settles_the_seam_of_each_part(self):
        # idea-seams-and-program-design, slice S2: the small decided change settles the seam of
        # each part, and no longer asks each open seam.
        self.assertRule(self.both(), "the idea skill", r"\bstill\b", r"\bclaims?\b",
                        r"\bsettles?\b", r"\bseams? of each part\b")

    def test_no_file_under_skills_holds_a_fast_path(self):
        hits = [str(path.relative_to(REPO_ROOT)) for path in sorted(SKILLS.rglob("*.md"))
                if "fast path" in path.read_text(encoding="utf-8").lower()]
        self.assertEqual(hits, [], "files under skills/ still hold a fast path: %s" % hits)

    def test_the_run_folder_comes_before_the_first_ledger_entry(self):
        self.assertBefore(flat(self.idea()), "skills/idea/SKILL.md", RUN_POINTER, "ledger.py init")


# ---------------------------------------------------------------------------
# idea-phase: The write stage works on the change's own branch (slice S3)
# ---------------------------------------------------------------------------

OWN_BRANCH = r"change's own branch|branch named after the change|branch of the change|change's branch"


class TheRunStartsOnTheDefaultBranch(TextCase):
    """Scenario: The run starts on the default branch."""

    def test_the_write_stage_creates_or_switches_to_the_branch_named_after_the_change(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        r"create or switch", r"\bbranch\b", r"named after the change|change's own branch")

    def test_the_apply_guidance_may_name_another_form_of_the_branch(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        r"apply guidance", r"another form|other form", r"\bbranch\b|\bunless\b")

    def test_the_branch_comes_before_the_change_folder_is_written(self):
        text = self.write()
        pos = first_sentence_pos(text, r"create or switch", r"\bbranch\b")
        self.assertGreaterEqual(pos, 0, "skills/idea/WRITE.md creates no branch")
        self.assertIn("openspec-propose", text)
        self.assertLess(pos, text.index("openspec-propose"),
                        "skills/idea/WRITE.md creates the branch after it loads openspec-propose")

    def test_the_write_stage_never_commits_on_the_default_branch(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        r"\b(never|no|not)\b", r"\bcommit", r"default branch")


class TheBuildPicksUpTheBranch(TextCase):
    """Scenario: The build picks up the branch (skills/build/ and skills/slice-build/)."""

    def build_text(self):
        return read(BUILD) + "\n" + read(SLICE_BUILD)

    def test_the_working_branch_of_the_build_is_the_change_s_own_branch(self):
        self.assertRule(self.build_text(), "skills/build/ or skills/slice-build/ SKILL.md",
                        r"working branch", OWN_BRANCH)

    def test_the_build_creates_no_other_branch(self):
        self.assertRule(self.build_text(), "skills/build/ or skills/slice-build/ SKILL.md",
                        r"no other branch|creates? no (new |other )?branch")

    def test_the_first_build_commit_no_longer_carries_the_change_folder(self):
        bad = [s for s in sentences(read(SLICE_BUILD))
               if re.search(r"first commit", s, re.I) and re.search(r"\bcarr", s, re.I)
               and re.search(r"change folder", s, re.I)]
        self.assertEqual(bad, [], "skills/slice-build/SKILL.md still says that the first commit "
                         "of the build carries the change folder")


# ---------------------------------------------------------------------------
# idea-phase: The plan commit and the draft pull request (slice S3)
# ---------------------------------------------------------------------------


class ThePlanGateWaits(TextCase):
    """Scenario: The plan gate waits (the branch holds the plan commit, nothing is pushed)."""

    def test_the_write_stage_commits_the_change_folder_as_the_plan_commit(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        r"plan commit", r"change folder", r"\bcommit")

    def test_the_plan_commit_comes_before_the_plan_gate(self):
        text = self.write()
        pos = first_sentence_pos(text, r"plan commit", r"change folder")
        self.assertGreaterEqual(pos, 0, "skills/idea/WRITE.md makes no plan commit")
        self.assertIn("idea-to-code:owner-gate", text)
        self.assertLess(pos, text.index("idea-to-code:owner-gate"),
                        "skills/idea/WRITE.md makes the plan commit after it loads the owner gate")

    def test_the_write_stage_no_longer_leaves_the_change_folder_uncommitted(self):
        bad = [s for s in sentences(self.write())
               if re.search(r"uncommitted", s, re.I) and re.search(r"change folder", s, re.I)]
        bad += [s for s in sentences(self.write())
                if re.search(r"make no commit", s, re.I) and not re.search(r"default branch", s, re.I)]
        self.assertEqual(bad, [], "skills/idea/WRITE.md still makes no commit of the change folder")

    def test_nothing_is_pushed_while_the_plan_gate_waits(self):
        text = read(OWNER_GATE) + "\n" + self.write()
        self.assertRule(text, "skills/owner-gate/SKILL.md or skills/idea/WRITE.md",
                        r"\bpush", r"\b(nothing|no|not|never)\b", r"plan gate",
                        r"\bwaits?\b|before (the plan gate|it|the gate) has")


CAPTURES = r"\bcaptures?\b"
ONLY_CHANGE_FOLDER = r"\bonly the change folder\b|change folder and nothing else"


def stale_only_change_folder(text):
    """The sentences that still keep the plan commit or the draft to the change folder alone."""
    bad = [s for s in sentences(text)
           if re.search(ONLY_CHANGE_FOLDER, s, re.I) and not re.search(CAPTURES, s, re.I)]
    bad += [s for s in sentences(text)
            if re.search(r"\bstays? out\b|\bkept out\b|\bleft out\b", s, re.I)
            and re.search(r"step 8|" + CAPTURES, s, re.I)]
    return bad


class AParkedChangeKeepsItsCaptures(TextCase):
    """Scenario: A parked change keeps its captures (the plan commit holds the files that the
    write stage wrote from captures, so the pushed branch of a parked change carries them)."""

    def test_the_plan_commit_holds_the_change_folder_and_the_files_written_from_captures(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        r"plan commit", r"change folder", CAPTURES)

    def test_no_file_written_from_a_capture_stays_out_of_the_plan_commit(self):
        self.assertEqual(stale_only_change_folder(self.write()), [],
                         "skills/idea/WRITE.md still keeps the files written from captures out of "
                         "the plan commit")

    def test_the_plan_commit_comes_after_the_captures_are_written(self):
        text = self.write()
        captures = text.find("`captures/`")
        commit = first_sentence_pos(text, r"plan commit", r"change folder", CAPTURES)
        self.assertGreaterEqual(captures, 0, "skills/idea/WRITE.md names no `captures/`")
        self.assertGreaterEqual(commit, 0,
                                "skills/idea/WRITE.md puts no file written from captures in the "
                                "plan commit")
        self.assertLess(captures, commit,
                        "skills/idea/WRITE.md makes the plan commit before it writes the captures")


class ThePlanGateHasItsOutcome(TextCase):
    """Scenario: The plan gate has its outcome (push, then a draft whose diff holds only the
    change folder and the files that the write stage wrote from captures)."""

    def test_after_the_outcome_the_session_pushes_the_branch_and_opens_a_draft(self):
        self.assertRule(read(OWNER_GATE), "skills/owner-gate/SKILL.md",
                        r"plan gate", r"outcome", r"\bpush", r"draft pull request")

    def test_the_pr_draft_holds_the_change_folder_and_the_files_written_from_captures(self):
        self.assertRule(read(PR), "skills/pr/SKILL.md",
                        r"\bdraft\b", r"\bonly\b", r"change folder", CAPTURES)

    def test_no_sentence_keeps_the_draft_to_the_change_folder_alone(self):
        for path in (OWNER_GATE, PR):
            with self.subTest(path=path.relative_to(REPO_ROOT)):
                self.assertEqual(stale_only_change_folder(read(path)), [],
                                 f"{path.relative_to(REPO_ROOT)} still says the draft holds only "
                                 "the change folder")

    def test_the_pr_skill_opens_the_draft_after_the_plan_gate(self):
        self.assertRule(read(PR), "skills/pr/SKILL.md",
                        r"\bdraft\b", r"plan gate", r"\b(open|create)s?\b")

    def test_the_pr_skill_creates_the_pull_request_as_a_draft(self):
        self.assertRegex(read(PR), r"--draft", "skills/pr/SKILL.md names no `--draft`")


# ---------------------------------------------------------------------------
# idea-phase: Runs from before the merge resume in the Idea phase
# run-folder: A run of the two old phases resumes in the Idea phase
# ---------------------------------------------------------------------------


class ARunThatStoppedInExplore(TextCase):
    """Scenarios: A run that stopped in explore; An old run is resumed."""

    def test_a_run_with_explore_or_propose_events_resumes_from_its_ledger(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"`explore`", r"`propose`", r"\bledger\b")

    def test_a_resume_asks_no_settled_entry_again(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"\bsettled\b", r"\bagain\b", r"\bno question\b|asks? no\b")

    def test_guard_an_existing_run_folder_gets_the_resume_question_first(self):
        # The owner picks resume when the session asks to resume that run or take a new name.
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"run folder exists|exists already", r"\bask", r"\bfirst\b",
                        r"\bresume\b", r"new name")

    def test_guard_the_resume_question_comes_before_the_started_event_of_idea(self):
        text = self.idea()
        ask = first_sentence_pos(text, r"run folder exists|exists already", r"\bask",
                                 r"\bresume\b", r"new name")
        started = first_sentence_pos(text, r"`started`", r"--step idea")
        self.assertGreaterEqual(ask, 0, "skills/idea/SKILL.md asks no resume question first")
        self.assertGreaterEqual(started, 0,
                                "skills/idea/SKILL.md appends no `started` event of `--step idea`")
        self.assertLess(ask, started, "skills/idea/SKILL.md appends the `started` event before "
                        "it asks to resume the run or take a new name")


# ---------------------------------------------------------------------------
# idea-phase: A written change can be refined (slice S4)
# question-ledger: The idea command refines a written change
# ---------------------------------------------------------------------------

CHANGE_LEDGER = r"openspec/changes/<(change|name)>/questions\.yaml"
REFINE = r"\brefine"


class AParkedChangeIsRefined(TextCase):
    """Scenario: A parked change is refined (idea-phase); A refine after a changed claim
    (question-ledger)."""

    def test_the_idea_command_on_a_written_change_refines_it(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"/idea-to-code:idea <(change|name)>|written change", REFINE)

    def test_the_refine_reads_the_ledger_in_the_change_folder(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md", CHANGE_LEDGER)

    def test_guard_the_grill_of_a_refine_writes_the_ledger_of_the_change_and_no_other_file(self):
        # Scenario: The grill of a refine writes the ledger of the change (idea-phase, The grill
        # comes before the write).
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"\bgrill\b", REFINE, CHANGE_LEDGER, r"\bwrites?\b",
                        r"\bone file of the checkout\b|no other file|only file of the checkout")

    def test_the_refine_checks_the_claims_of_the_ledger_in_the_change_folder(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"claims check", r"change folder|openspec/changes/<(change|name)>")

    def test_the_refine_asks_only_what_changed(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"\breopen|\bonly\b", r"\bgrill\b", r"what changed")

    def test_a_claim_whose_mark_changed_is_an_open_entry_of_the_refine(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"\brefine|change folder", r"\bclaim\b", r"\bmark\b", r"\bentry\b")

    def test_the_refine_rewrites_the_change_files(self):
        self.assertRule(self.both(), "the idea skill",
                        r"\brewrit\w*\b", r"change files|change folder")

    def test_the_refine_commits_on_the_change_s_own_branch(self):
        self.assertRule(self.both(), "the idea skill",
                        REFINE + r"|\brewrit", r"\bcommit", OWN_BRANCH)

    def test_the_refine_applies_the_plan_gate_again(self):
        self.assertRule(self.both(), "the idea skill", r"plan gate", r"\bagain\b")


# ---------------------------------------------------------------------------
# question-ledger
# ---------------------------------------------------------------------------


class TheLedgerHoldsTheCheckedClaims(TextCase):
    """Scenarios: A claim checked in the code; A claim settled by a side step."""

    def test_the_first_answer_starts_with_the_checked_claims(self):
        self.assertIn("`Checked claims:`", self.idea())

    def test_each_claim_goes_into_the_ledger_before_the_first_question(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"\bclaims?\b", r"\bledger\b", r"before the first question")

    def test_ledger_md_says_the_idea_phase_writes_the_claims(self):
        self.assertRule(read(LEDGER_MD), "skills/grilling/LEDGER.md",
                        r"Idea phase", r"`Checked claims:`", r"`claim add`", r"before the first question")

    def test_guard_a_claim_names_a_file_and_a_line_or_the_folder_of_a_side_step(self):
        # Guard: LEDGER.md holds the form of the source; it stays as it is.
        self.assertIn("# a file and a line, or the folder of a side step", flat(read(LEDGER_MD)))


class ThePathHoldsAfterTheMove(TextCase):
    """Scenario: The path holds after the move."""

    def test_ledger_md_says_the_path_stays_true_after_the_write_stage_moves_the_ledger(self):
        self.assertRule(read(LEDGER_MD), "skills/grilling/LEDGER.md",
                        r"\bpath\b", r"stays true|resolves", r"write stage")

    def test_the_write_stage_moves_the_evidence_under_its_own_name(self):
        self.assertIn(SIDE_KEPT_MOVE, flat(self.write()))


class AClaimWhoseSourceChanged(TextCase):
    """Scenarios: The source did not change; The source changed and the claim holds; The mark
    changed (in the Idea phase)."""

    def test_a_resume_runs_claims_check(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md", r"claims check", r"resume")

    def test_the_write_stage_runs_claims_check_before_it_writes(self):
        self.assertBefore(self.write(), "skills/idea/WRITE.md", "claims check", "openspec-propose")

    def test_a_changed_mark_opens_one_entry_in_the_grill(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"\bmark\b", r"\bchanged?\b", r"\bone (new )?(open )?entry\b", r"\bgrill\b")

    def test_a_changed_mark_at_the_write_stage_goes_back_to_the_grill(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        r"\bmark\b", r"\bchanged?\b", r"\bgrill\b")

    def test_a_changed_mark_does_not_stop_the_step(self):
        text = self.both()
        bad = [s for s in sentences(text)
               if re.search(r"\bmark\b.*\bchang|\bchang\w*\b.*\bmark\b", s, re.I)
               and re.search(r"`stopped`|\band stop\b|, stop\b|\bthen stop\b", s, re.I)]
        self.assertEqual(bad, [], "a changed mark still stops the idea skill")

    def test_guard_ledger_md_says_how_a_claim_is_looked_up_again(self):
        # Guard: Check the claims again in LEDGER.md stays as it is.
        self.assertRule(read(LEDGER_MD), "skills/grilling/LEDGER.md",
                        r"look a claim up again", r"`claim update`")


class AQuestionHoldsItsBackground(unittest.TestCase):
    """Scenarios: A question with its background; An entry from before the fields."""

    def test_guard_ask_refuses_a_question_with_no_background(self):
        self.assertTrue(has_sentence(read(LEDGER_MD), r"refuses a question with no background",
                                     r"no pro or no con"))

    def test_guard_an_entry_from_before_the_fields_holds_none_of_them(self):
        self.assertIn("An entry from before these fields holds none of them.", read(LEDGER_MD))


class TheLedgerStartsInTheRunFolderOfTheGrill(TextCase):
    """Scenarios: The first question of the grill; The write stage moves the ledger; No skill
    names the old path (see also the tree check below)."""

    def test_every_question_of_the_grill_goes_through_ask(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md", r"ledger\.py ask", r"every question")

    def test_ledger_md_says_the_write_stage_moves_the_ledger(self):
        self.assertRule(read(LEDGER_MD), "skills/grilling/LEDGER.md",
                        r"write stage", r"\bmoves?\b", r"change folder")

    def test_ledger_md_form_takes_the_phase_idea(self):
        self.assertRegex(read(LEDGER_MD), r"phase: idea\b")

    def test_the_write_stage_moves_the_hash_file_with_the_ledger(self):
        self.assertIn("questions.yaml.sha256", self.write())

    def test_the_move_comes_before_the_check_of_the_change_folder(self):
        # `ledger.py lint` runs in the check of the change folder, after `openspec validate`.
        self.assertBefore(self.write(), "skills/idea/WRITE.md", "questions.yaml.sha256", "ledger.py lint")

    def test_the_run_folder_holds_no_ledger_after_the_move(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", r"run folder holds no `questions\.yaml`")

    def test_guard_no_skill_names_the_old_path(self):
        hits = [str(path.relative_to(REPO_ROOT)) for path in sorted(SKILLS.rglob("*.md"))
                if "openspec/explore/" in path.read_text(encoding="utf-8")]
        self.assertEqual(hits, [])


class TheWriteStageReadsTheLedgerInAnySession(TextCase):
    """Scenarios: The write stage in a new session; Several runs wait for the write stage."""

    def test_the_write_stage_reads_the_decisions_from_the_ledger_in_any_session(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        r"\bdecisions\b", r"(another|any|a new|other) session")

    def test_several_runs_get_one_question_that_lists_them(self):
        self.assertRule(self.both(), "the idea skill", r"\bseveral\b", r"which one|which run")


class TheIdeaCommandOnAnExistingRun(TextCase):
    """Scenarios: The owner resumes; The owner takes a new name."""

    def test_one_question_resume_or_a_new_name(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md", r"\bresume\b", r"new name")

    def test_a_new_name_changes_no_file_of_the_other_run(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"new name", r"no file|changes? no\b")

    def test_a_resume_goes_on_from_the_open_entries(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md", r"`open`", r"\bentr(y|ies)\b")


class OnlyTheLedgerToolWritesTheLedger(TextCase):
    """Scenarios: The grill asks a question; A hand edit."""

    def test_the_idea_skill_names_the_ledger_tool(self):
        for path in (IDEA, WRITE):
            with self.subTest(file=path.name):
                text = read(path)
                self.assertTrue("ledger.py" in text or "idea-to-code:ledger" in text,
                                f"{path.relative_to(REPO_ROOT)} does not name the ledger tool")

    def test_guard_no_one_edits_the_ledger_by_hand(self):
        self.assertIn("No one edits the file by hand.", read(LEDGER_MD))


class AClaimForEachModifiedRequirement(TextCase):
    """Scenario: A claim for a modified requirement."""

    def test_the_write_stage_adds_one_claim_per_modified_requirement_with_its_spec_file(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        r"\bclaim\b", r"\bmodif", r"\brequirement\b", r"spec file|`openspec/specs/")


# ---------------------------------------------------------------------------
# run-folder
# ---------------------------------------------------------------------------


class TheRunFolderCarriesTheNameOfTheChange(TextCase):
    """Scenario: The change gets another name than the idea."""

    def test_the_write_stage_renames_the_run_folder(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", r"\brenames?\b", r"run folder")

    def test_run_md_says_the_write_stage_renames_the_run_folder(self):
        self.assertRule(read(RUN_MD), "skills/grilling/RUN.md",
                        r"write stage", r"\brenames?\b", r"run folder", r"change name")


class ARunKeepsItsStateAsStepEvents(TextCase):
    """Scenarios: The Idea phase ends; The Idea phase waits at the plan gate (the park is S3)."""

    def test_the_idea_phase_ends_with_an_ended_event_of_idea(self):
        self.assertIn("--step idea --event ended", self.write())

    def test_the_idea_phase_waits_at_the_plan_gate_with_a_stopped_event(self):
        self.assertRegex(self.write(), r'--step idea --event stopped --note "plan gate"')

    def test_run_md_names_the_three_step_commands(self):
        self.assertRule(read(RUN_MD), "skills/grilling/RUN.md",
                        r"three step commands", r"\bidea\b", r"\bbuild\b", r"\bverify\b")

    def test_run_yaml_form_takes_the_step_idea(self):
        text = read(RUN_MD)
        self.assertRegex(text, r"step: idea\b")
        self.assertRegex(text, r"#\s*idea \| build \| verify")

    def test_run_md_and_ledger_md_name_the_old_steps_only_as_values(self):
        for path in (RUN_MD, LEDGER_MD):
            with self.subTest(file=path.name):
                hits = [s for s in sentences(without_code(read(path)))
                        if re.search(r"\b(explore|propose)\b", s, re.I)]
                self.assertEqual(hits, [], f"{path.relative_to(REPO_ROOT)} names an old step "
                                 "outside a code span")


class CapturesOfTheIdeaPhase(TextCase):
    """Scenarios: A term is captured in the grill; The write stage writes the captures; A change is
    parked before it is built; A term is captured in build or verify; A term is captured outside
    a run."""

    def test_domain_modeling_says_a_capture_waits_until_the_write_stage_writes_it(self):
        self.assertRule(read(SKILLS / "domain-modeling" / "SKILL.md"),
                        "skills/domain-modeling/SKILL.md",
                        r"write stage", r"\bcaptures?\b", r"\bwaits?\b")

    def test_the_write_stage_writes_a_decision_record_under_the_next_free_number(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", r"ADR folder", r"next free number")

    def test_the_write_stage_empties_captures(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        r"`captures/`", r"holds no file|\bempty\b")

    def test_the_captures_are_written_before_the_plan_gate(self):
        self.assertBefore(self.write(), "skills/idea/WRITE.md", "`captures/`", "idea-to-code:owner-gate")

    def test_guard_a_capture_in_build_or_verify_or_outside_a_run_goes_into_the_repo_at_once(self):
        self.assertIn("in build and in verify, and outside a run",
                      flat(read(SKILLS / "domain-modeling" / "SKILL.md")))


# ---------------------------------------------------------------------------
# side-steps
# ---------------------------------------------------------------------------


class TheIdeaPhaseRunsSideSteps(TextCase):
    """Scenarios: An assumption shows up in the write stage; A finding overturns a settled
    entry."""

    def test_the_write_stage_settles_an_assumption_with_a_side_step_and_goes_on(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        r"idea-to-code:prototype", r"idea-to-code:research", r"\bfinding\b")

    def test_the_write_stage_reads_the_switch_of_the_side_steps(self):
        # config-form S8: the switch is `repo.side_steps`.
        self.assertTrue(SWITCH_SIDE_STEPS in self.write(),
                        "skills/idea/WRITE.md does not name %s" % SWITCH_SIDE_STEPS)

    def test_a_finding_that_contradicts_a_settled_entry_writes_a_replacing_entry(self):
        self.assertRule(self.both(), "the idea skill",
                        r"\bfinding\b", r"contradicts|overturns", r"\breplaces?\b|`replace`")

    def test_an_owner_decision_is_asked_before_the_change_is_written(self):
        self.assertRule(self.both(), "the idea skill",
                        r"owner decision", r"\bbefore\b", r"write the change|writes the change")

    def test_the_prototype_skill_runs_when_the_idea_phase_meets_an_open_assumption(self):
        self.assertRule(read(SKILLS / "prototype" / "SKILL.md"), "skills/prototype/SKILL.md",
                        r"Idea phase", r"open assumption")


class ASideStepThatIsCitedIsKept(TextCase):
    """Scenarios: A side step of the grill; A side step before the write stage has moved the
    ledger; A side step after the write stage has moved the ledger."""

    def test_run_md_keeps_the_evidence_in_the_run_folder_until_the_write_stage_moved_the_ledger(self):
        self.assertRule(read(RUN_MD), "skills/grilling/RUN.md",
                        r"evidence/<nn>-<name>/",
                        r"the run folder until the write stage has moved the ledger",
                        r"the change folder after that")


class ASideStepThatNothingCitesIsTemporary(TextCase):
    """Scenarios: Background reading in the grill; A temporary note is cited later; Research with
    no run."""

    def test_guard_a_temporary_side_step_writes_into_scratch(self):
        self.assertTrue(has_sentence(read(RUN_MD), r"Temporary", r"`scratch/<name>/`"))

    def test_guard_a_scratch_folder_that_is_cited_later_moves_into_evidence(self):
        self.assertTrue(has_sentence(read(RUN_MD), r"cites a folder under `scratch/`",
                                     r"`evidence/`", r"next free number"))

    def test_guard_research_with_no_run_stands_in_the_research_folder(self):
        self.assertIn(".i2c/research/", read(SKILLS / "research" / "SKILL.md"))

    def test_run_md_says_the_write_stage_moves_only_evidence(self):
        self.assertRule(read(RUN_MD), "skills/grilling/RUN.md",
                        r"`scratch/`", r"write stage", r"only `evidence/`")


class TheWriteStageMovesTheEvidence(TextCase):
    """Scenario: Evidence of the grill reaches the change."""

    def test_scratch_stays_in_the_run_folder(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        r"`scratch/`", r"run folder", r"\bleave\b|\bstays?\b")

    def test_design_md_points_at_each_evidence_folder(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", r"design\.md", r"\bpoint")


# ---------------------------------------------------------------------------
# project-config
# ---------------------------------------------------------------------------


class IdeaAndSetupConvertTheOldPlaces(TextCase):
    """Scenarios: Idea finds a rules file; Idea in a repo with no config file; A step command
    meets a broken file."""

    def test_the_start_looks_for_an_old_place_and_points_at_convert_md(self):
        text = flat(self.idea()).lower()
        for phrase in (START_OLD, OLD_POINTER, CONVERT_POINTER):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase.lower(), text)

    def test_with_no_config_file_the_start_stops_and_names_setup(self):
        text = flat(self.idea()).lower()
        for phrase in (START_FILE, STOP_SETUP):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase.lower(), text)

    def test_a_broken_config_file_stops_the_start(self):
        text = flat(self.idea())
        self.assertIn(CHECK_CALL, text)
        self.assertIn(CHECK_FAIL, text)

    def test_the_three_checks_of_the_start_come_in_order_before_the_run_folder(self):
        low = flat(self.idea()).lower()
        order = [START_OLD, START_FILE, CHECK_CALL, RUN_POINTER]
        for first, later in zip(order, order[1:]):
            with self.subTest(first=first):
                self.assertBefore(low, "skills/idea/SKILL.md", first.lower(), later.lower())

    def test_convert_md_says_idea_and_setup_load_it(self):
        self.assertRule(read(SKILLS / "setup" / "CONVERT.md"), "skills/setup/CONVERT.md",
                        r"\bIdea\b", r"\bsetup\b", r"\bload")


class AMethodSkillRunsAlone(unittest.TestCase):
    """Scenario: A method skill runs alone."""

    FILES = ("commit", "pr", "code-review", "domain-modeling")

    def test_each_method_skill_that_reads_a_rule_names_the_three_step_commands(self):
        for name in self.FILES:
            with self.subTest(skill=name):
                text = flat(read(SKILLS / name / "SKILL.md")).lower()
                self.assertIn("outside the three step commands", text)
                self.assertNotIn("four step commands", text)


class ThePlacesOfTheIdeaPhase(TextCase):
    """config-form S8, requirement: A key that names a place or a command is the switch of its
    part. Scenarios: The repo names no store; The repo names a store; A check script is named;
    No check script is named."""

    def test_with_no_store_key_the_grill_asks_no_track_question_for_a_store(self):
        # Scenario: The repo names no store.
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        re.escape(STORE_KEY), re.escape(STORE_OFF))

    def test_with_a_store_key_the_grill_asks_one_track_question_by_its_id(self):
        # Scenario: The repo names a store.
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        re.escape(STORE_KEY), r"\bone track question\b", r"\bid\b")

    def test_with_no_tracker_key_the_grill_asks_no_track_question_for_a_tracker_issue(self):
        # The requirement names `repo.tracker` as the switch of its part, as the store.
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        re.escape(TRACKER_KEY), re.escape(TRACKER_OFF))

    def test_the_track_question_reads_no_switch_and_no_old_words_of_tracking(self):
        # The old switches of tracking and `rules.tracking` are gone (design.md, What the first
        # step does with each key: `rules.tracking` moves to `repo.rules.own.tracking`).
        text = self.idea()
        for old in ("parts.enhancement_store", "parts.tracker_issues", "`rules.tracking`"):
            with self.subTest(old=old):
                self.assertFalse(old in text, "skills/idea/SKILL.md still names %s" % old)

    def test_the_write_stage_runs_the_slice_check_script_of_the_key(self):
        # Scenario: A check script is named.
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        re.escape(SLICE_CHECK_KEY), r"\brun")

    def test_the_write_stage_reads_no_switch_of_the_check_scripts(self):
        # Scenario: No check script is named. The key is its own switch: no second switch.
        text = self.write()
        self.assertFalse("parts.check_scripts" in text,
                         "skills/idea/WRITE.md still names parts.check_scripts")
        self.assertFalse(re.search(r"(?i)check scripts? (are|is) (on|off)", text),
                         "skills/idea/WRITE.md still names a switch of the check scripts")


# ---------------------------------------------------------------------------
# tracking-item S4: a repo run joins a tracking item
# ---------------------------------------------------------------------------

PART_OF_LINE = "Part of <item URL>"
# The line in a code span: `Part of <item URL>` or `Part of`, so the words "part of" of
# a plain sentence do not count.
PART_OF = r"`Part of\b"
TRACKING_SKILL = "/idea-to-code:tracking"
NEW_ITEM_NONE = (r"\bno new (tracking )?item\b|\bnever (offers|creates|opens|writes) (a )?new\b"
                 r"|\b(creates|opens|writes) no (new )?(tracking )?item\b")


def track_text(text):
    """The item of the track in the steps of skills/idea/SKILL.md: the line of `**The track:**`
    with its indented lines below; '' when there is none."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if "**The track:**" in line:
            indent = len(line) - len(line.lstrip())
            out = [line]
            for later in lines[i + 1:]:
                if later.strip() and len(later) - len(later.lstrip()) <= indent:
                    break
                out.append(later)
            return "\n".join(out)
    return ""


class TheRepoNamesATracker(TextCase):
    """project-config, requirement A key that names a place or a command is the switch of its
    part. Scenario: The repo names a tracker. With `repo.tracker`, the grill asks whether the work
    is part of an open tracking item in that place, and offers no new item. Interface sheet, The
    Idea phase in a repo: the owner names the item, or invokes `/idea-to-code:tracking`."""

    def track(self):
        return track_text(self.idea())

    def test_the_track_question_asks_whether_the_work_is_part_of_an_open_item_of_the_tracker(self):
        # Fails when: no sentence of The track in skills/idea/SKILL.md asks, for the tracker,
        # whether the work is part of an open item in its place.
        self.assertRule(self.track(), "The track of skills/idea/SKILL.md",
                        r"\btracker\b|repo\.tracker", r"\bpart of\b", r"\bopen\b",
                        r"\bitems?\b", r"\bplace\b")

    def test_the_track_question_offers_no_new_item(self):
        # Fails when: no sentence of The track says that the question offers no new item.
        self.assertRule(self.track(), "The track of skills/idea/SKILL.md", NEW_ITEM_NONE)

    def test_the_owner_names_the_item_or_invokes_the_tracking_skill(self):
        # Fails when: no sentence of The track names the owner, the item and
        # `/idea-to-code:tracking`.
        self.assertRule(self.track(), "The track of skills/idea/SKILL.md",
                        r"\bowner\b", r"\bitem\b", re.escape(TRACKING_SKILL))

    def test_the_track_question_points_at_the_item_text_of_the_tracking_skill(self):
        # Interface sheet: the track question of the Idea phase in a repo reads `ITEM.md`.
        # Fails when: The track does not name the `ITEM.md` of the tracking skill.
        self.assertRule(self.track(), "The track of skills/idea/SKILL.md",
                        r"`ITEM\.md`", r"tracking")


class TheProposalOfAChangeOfAnItem(TextCase):
    """tracking-item, requirement A change of an item names it. Scenario: The proposal of a change
    of an item. When the Idea phase writes a change whose idea names a tracking item, the Why
    section of its proposal ends with `Part of <item URL>`."""

    def test_the_idea_skill_gives_the_part_of_line(self):
        # Fails when: neither skills/idea/SKILL.md nor WRITE.md gives `Part of <item URL>`.
        self.assertTrue(PART_OF_LINE in self.both(),
                        "neither skills/idea/SKILL.md nor WRITE.md gives `%s`" % PART_OF_LINE)

    def test_the_part_of_line_is_the_last_line_of_the_why_section_of_the_proposal(self):
        # Fails when: no sentence of the Idea skill puts `Part of` last in the Why section of the
        # proposal.
        self.assertRule(self.both(), "skills/idea/SKILL.md or WRITE.md",
                        PART_OF, r"\bWhy\b", r"proposal", r"\blast line\b|\bends? with\b")

    def test_an_idea_that_names_an_item_gives_the_change_its_part_of_line(self):
        # Fails when: no sentence of the Idea skill ties the `Part of` line to an idea, or a
        # change, that names an item.
        self.assertRule(self.both(), "skills/idea/SKILL.md or WRITE.md",
                        PART_OF, r"\bidea\b|\bchange\b", r"\bitem\b",
                        r"\bnames?\b|\bpart of an\b|\bjoins?\b")


class TheDraftOfAChangeOfAnItem(TextCase):
    """tracking-item, requirement A change of an item names it. Scenario: The draft of a change of
    an item. The body of the pull request holds the `Part of` line, the last line before a squash
    footer; at the draft, the session adds the change name and the link of the pull request to
    the line of its repo in the item, by Join an item of `ITEM.md` (which reads the body first)."""

    def pr(self):
        return read(PR)

    def test_the_pr_skill_gives_the_part_of_line(self):
        # Fails when: skills/pr/SKILL.md does not give `Part of <item URL>`.
        self.assertTrue(PART_OF_LINE in self.pr(),
                        "skills/pr/SKILL.md does not give `%s`" % PART_OF_LINE)

    def test_a_change_of_an_item_ends_its_body_with_the_part_of_line_before_a_squash_footer(self):
        # Fails when: no sentence of skills/pr/SKILL.md says that a change of an item ends the
        # body with `Part of`, as its last line, before a squash footer.
        self.assertRule(self.pr(), "skills/pr/SKILL.md",
                        PART_OF, r"\bitem\b", r"\bbody\b", r"\blast line\b|\bends?\b",
                        r"squash footer", r"\bbefore\b|\babove\b")

    def test_at_the_draft_the_session_adds_the_link_to_the_line_of_its_repo(self):
        # Fails when: no sentence of skills/pr/SKILL.md says that at the draft the change name and
        # the link of the pull request go on the line of its repo in the item.
        self.assertRule(self.pr(), "skills/pr/SKILL.md",
                        r"\bdraft\b", r"change name|name of the change|change <name>",
                        r"\blink\b", r"\bline\b", r"\brepo\b", r"\bitem\b")

    def test_the_draft_adds_the_link_by_join_an_item_of_item_md(self):
        # Done when: the pr skill adds the link to the item at the draft after a read of the
        # body; the read is a step of Join an item (maintainer/test_tracking_skill.py).
        # Fails when: no sentence of skills/pr/SKILL.md names the draft, Join an item and
        # `ITEM.md`.
        self.assertRule(self.pr(), "skills/pr/SKILL.md",
                        r"\bdraft\b", r"Join an item", r"`ITEM\.md`")


class GuardsOfTheProjectConfig(unittest.TestCase):
    """Scenarios of the project config: Verify runs the test command; A gate is off; Build finds
    old places. config-form S8 moved the first two to the keys of the block `repo`."""

    def test_verify_runs_the_test_command_of_the_repo_block_once(self):
        # Scenario: Verify runs the test command.
        self.assertTrue(has_sentence(read(SKILLS / "verify" / "SKILL.md"),
                                     r"`repo\.commands\.test`", r"\bonce\b"),
                        "no sentence of skills/verify/SKILL.md runs `repo.commands.test` once")

    def test_guard_a_gate_that_is_off_has_the_outcome_off_and_names_the_config_file(self):
        # Scenario: A gate is off. The two phrases stay as they are.
        text = flat(read(SKILLS / "owner-gate" / "SKILL.md"))
        self.assertIn("A gate whose key is `off` has the outcome `off`", text)
        self.assertIn("the source is `i2c.yaml`", text)

    def test_the_owner_gate_reads_the_gates_of_the_repo_block(self):
        # Scenario: A gate is off. The gate reads `repo.gates.plan` and `repo.gates.result`.
        text = read(SKILLS / "owner-gate" / "SKILL.md")
        for key in ("`repo.gates.plan`", "`repo.gates.result`"):
            with self.subTest(key=key):
                self.assertTrue(key in text, "skills/owner-gate/SKILL.md does not name %s" % key)
        self.assertFalse("`gates` block" in text,
                         "skills/owner-gate/SKILL.md still reads the `gates` block")

    def test_guard_build_does_not_convert_and_names_setup(self):
        text = flat(read(SKILLS / "build" / "SKILL.md"))
        self.assertIn("do not convert", text)
        self.assertIn(STOP_SETUP, text)


# ---------------------------------------------------------------------------
# setup-command and harness-support
# ---------------------------------------------------------------------------


class TheCommandThatStartsARun(unittest.TestCase):
    """Scenarios: A fresh repo (setup-command); A person on agy follows the README
    (harness-support)."""

    def test_setup_names_the_idea_command_as_the_start_of_a_run(self):
        self.assertIn("`/idea-to-code:idea`", read(SKILLS / "setup" / "SKILL.md"))

    def test_the_readme_and_the_setup_reference_name_the_idea_command_and_no_old_one(self):
        for rel in ("README.md", "docs/reference/setup.md"):
            with self.subTest(file=rel):
                text = read(REPO_ROOT / rel)
                self.assertIn("/idea-to-code:idea", text)
                self.assertIsNone(OLD_COMMAND.search(text), f"{rel} names an old command")


# ---------------------------------------------------------------------------
# The tree check (Done when, and No old command is left)
# ---------------------------------------------------------------------------


def load_check_tree():
    spec = importlib.util.spec_from_file_location("check_tree_of_s2", CHECK_TREE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def copy_tree(dest):
    tree = Path(dest) / "tree"
    shutil.copytree(REPO_ROOT, tree, symlinks=True,
                    ignore=shutil.ignore_patterns(".git", "__pycache__", ".i2c", "maintainer"))
    return tree


def run_check_tree(tree=None):
    args = [sys.executable, "-I", "-B", str(CHECK_TREE)]
    if tree is not None:
        args += ["--tree", str(tree)]
    return subprocess.run(args, cwd=REPO_ROOT, capture_output=True, text=True, check=False)


def fail_lines(output):
    return {line for line in output.splitlines() if line.startswith("FAIL")}


def scrub(path, phrase, other="words that are no fixed phrase"):
    """Replace each copy of a phrase in a file, in any letter case and line wrap."""
    if not path.is_file():
        return
    pattern = r"\s+".join(re.escape(word) for word in phrase.split(" "))
    path.write_text(re.sub(pattern, other, path.read_text(encoding="utf-8"), flags=re.I),
                    encoding="utf-8")


def append(path, line):
    path.write_text(path.read_text(encoding="utf-8") + "\n" + line + "\n", encoding="utf-8")


def plant_folder(tree, name):
    """Plant a step command folder of an old name, when the copy holds none."""
    folder = tree / "skills" / name
    if folder.exists():
        return
    folder.mkdir()
    build = (tree / "skills" / "build" / "SKILL.md").read_text(encoding="utf-8")
    (folder / "SKILL.md").write_text(build.replace("name: build", "name: %s" % name, 1),
                                     encoding="utf-8")


class TheTreeCheck(unittest.TestCase):
    """Done when: the tree check passes with `COMMANDS` holding build, idea and verify."""

    def test_commands_hold_build_idea_and_verify(self):
        self.assertEqual(sorted(load_check_tree().COMMANDS), ["build", "idea", "verify"])

    def test_guard_the_tree_check_passes_on_the_repo(self):
        res = run_check_tree()
        self.assertEqual(sorted(fail_lines(res.stdout)), [])
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)


class TheTreeCheckOnAPlantedFault(unittest.TestCase):
    """Scenario No old command is left, and the start and the switches of the idea skill, as the
    tree check reads them: each planted fault gives a FAIL line that the clean copy does not
    give."""

    clean = None

    def setUp(self):
        # The FAIL lines of a clean copy, read once for the class.
        if TheTreeCheckOnAPlantedFault.clean is None:
            with tempfile.TemporaryDirectory() as tmp:
                TheTreeCheckOnAPlantedFault.clean = fail_lines(run_check_tree(copy_tree(tmp)).stdout)

    def new_failures(self, plant):
        with tempfile.TemporaryDirectory() as tmp:
            tree = copy_tree(tmp)
            plant(tree)
            return sorted(fail_lines(run_check_tree(tree).stdout) - self.clean)

    def assertNewFailure(self, plant, words):
        new = self.new_failures(plant)
        self.assertTrue([line for line in new if words in line],
                        "no new FAIL line holds %r; new FAIL lines:\n%s" % (words, "\n".join(new)))

    def test_a_skill_that_names_the_explore_command_fails(self):
        self.assertNewFailure(
            lambda tree: append(tree / "skills" / "tdd" / "SKILL.md",
                                "Start with `/idea-to-code:explore`."),
            "skills/tdd/SKILL.md")

    def test_a_skill_that_names_the_propose_command_fails(self):
        self.assertNewFailure(
            lambda tree: append(tree / "skills" / "grilling" / "SEAM.md",
                                "Then run `/idea-to-code:propose`."),
            "skills/grilling/SEAM.md")

    def test_a_folder_skills_explore_fails(self):
        self.assertNewFailure(lambda tree: plant_folder(tree, "explore"), "explore")

    def test_a_folder_skills_propose_fails(self):
        self.assertNewFailure(lambda tree: plant_folder(tree, "propose"), "propose")

    def test_a_tree_without_skills_idea_fails(self):
        self.assertNewFailure(
            lambda tree: shutil.rmtree(tree / "skills" / "idea", ignore_errors=True), "idea")

    def test_guard_a_skill_that_names_the_old_path_fails(self):
        # Guard of the scenario No skill names the old path: check 4 already retires the string.
        self.assertNewFailure(
            lambda tree: append(tree / "skills" / "tdd" / "SKILL.md",
                                "The ledger lives in `openspec/explore/`."),
            "skills/tdd/SKILL.md")

    def test_idea_without_the_stop_that_names_setup_fails(self):
        # Scenario: Idea in a repo with no config file.
        self.assertNewFailure(
            lambda tree: scrub(tree / "skills" / "idea" / "SKILL.md", STOP_SETUP),
            "skills/idea/SKILL.md")

    def test_idea_without_the_pointer_at_convert_md_fails(self):
        # Scenario: Idea finds a rules file.
        self.assertNewFailure(
            lambda tree: scrub(tree / "skills" / "idea" / "SKILL.md", CONVERT_POINTER),
            "skills/idea/SKILL.md")

    def test_idea_without_the_key_of_the_openspec_store_fails(self):
        # config-form S8, scenario: The repo names no store.
        self.assertNewFailure(
            lambda tree: scrub(tree / "skills" / "idea" / "SKILL.md", STORE_KEY),
            "skills/idea/SKILL.md")

    def test_the_write_stage_without_the_key_of_the_slice_check_script_fails(self):
        # config-form S8, scenario: A check script is named.
        self.assertNewFailure(
            lambda tree: scrub(tree / "skills" / "idea" / "WRITE.md", SLICE_CHECK_KEY),
            "skills/idea/WRITE.md")


# ---------------------------------------------------------------------------
# idea-stages-and-ledger, slice S6: the eight stages of the Idea phase
# ---------------------------------------------------------------------------

LEVELS = SKILLS / "idea" / "LEVELS.md"
SEAM_MD = SKILLS / "grilling" / "SEAM.md"

# The eight stages, in order. `Write` is a whole word with a capital, so "Rewrite" or "write"
# in a sentence does not count for it.
EIGHT_STAGES = re.compile(
    r"\bIntake\b.*?\bFacts\b.*?\bProduct design\b.*?\bArchitecture design\b.*?\bProgram design\b"
    r".*?\bSlices and tests\b.*?\bWrite\b.*?\bChecks and gate\b", re.S)
SIDE_WORK = re.compile(r"\bside (work|steps?)\b", re.I)


def body(text):
    """The text without its front matter."""
    return re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)


def blocks(text):
    """The lists and tables of text: each run of lines that start with `|`, `-`, `*` or `1.`."""
    return re.findall(r"(?m)(?:^[ \t]*(?:\||[-*] |\d+\. ).*\n?)+", text)


def stage_places(text):
    """Each sentence, list or table of text that names the eight stages in order."""
    return [part for part in sentences(text) + blocks(text) if EIGHT_STAGES.search(part)]


class TheSkillNamesTheEightStages(TextCase):
    """Scenario: The skill names the eight stages."""

    def levels(self):
        return read_or_empty(LEVELS)

    def test_the_skill_names_the_eight_stages_in_order(self):
        self.assertTrue(stage_places(body(self.idea())),
                        "no sentence, list or table of skills/idea/SKILL.md names the eight stages "
                        "in order: Intake, Facts, Product design, Architecture design, Program "
                        "design, Slices and tests, Write, Checks and gate")

    def test_the_list_of_the_stages_names_no_side_work(self):
        places = stage_places(body(self.idea()))
        self.assertTrue(places, "skills/idea/SKILL.md names the eight stages nowhere")
        bad = [p for p in places if SIDE_WORK.search(p)]
        self.assertEqual(bad, [], "the list of the stages of skills/idea/SKILL.md names side work")

    def test_no_sentence_says_that_the_phase_has_two_stages(self):
        bad = []
        for name, text in (("skills/idea/SKILL.md", self.idea()), ("skills/idea/WRITE.md", self.write()),
                           ("skills/idea/LEVELS.md", self.levels())):
            bad += ["%s: %s" % (name, s) for s in sentences(text)
                    if re.search(r"\btwo stages\b", s, re.I)]
        self.assertEqual(bad, [], "the Idea skill still says that the phase has two stages")

    def test_the_skill_points_at_levels_md(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md", r"LEVELS\.md", r"\blevels?\b")


class TheLevelsInOrder(TextCase):
    """Scenario: The levels in order."""

    def test_levels_md_names_the_four_levels_in_order(self):
        text = read_or_empty(LEVELS)
        names = ("Product design", "Architecture design", "Program design", "Slices and tests")
        places = [text.find(n) for n in names]
        self.assertNotIn(-1, places, "skills/idea/LEVELS.md does not name each of %s" % (names,))
        self.assertEqual(places, sorted(places),
                         "skills/idea/LEVELS.md does not name the four levels in order")

    def test_a_level_is_asked_only_when_no_decision_above_it_is_open(self):
        self.assertRule(read_or_empty(LEVELS), "skills/idea/LEVELS.md",
                        r"\bask", r"\bopen\b", r"\bonly\b|\bno\b",
                        r"levels? above|above it|upper level|higher level")


class ALevelWithNoOpenDecisionMakesNoStop(TextCase):
    """Scenario: A level with no open decision makes no stop."""

    def test_no_stop_and_no_question_between_two_levels_with_no_open_decision(self):
        self.assertRule(read_or_empty(LEVELS), "skills/idea/LEVELS.md",
                        r"\blevels?\b", r"no (open )?decision|no decision is open|nothing is open",
                        r"no stop|not stop|does not stop|no question|asks? nothing")

    def test_no_request_for_approval_after_a_level(self):
        self.assertRule(read_or_empty(LEVELS), "skills/idea/LEVELS.md",
                        r"\blevels?\b", r"\bapprov", r"\b(no|not|never)\b")

    def test_the_session_settles_its_own_choices_of_a_level(self):
        self.assertRule(read_or_empty(LEVELS), "skills/idea/LEVELS.md",
                        r"`choice`|ledger\.py choice", r"\bown\b|yourself|itself")


class ResearchFromTheLevelArchitectureDesign(TextCase):
    """Scenario: Research from the level Architecture design (requirement Side work is a branch
    from a level)."""

    def levels(self):
        return read_or_empty(LEVELS)

    def test_side_work_is_a_branch_from_a_level(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        SIDE_WORK.pattern, r"\bbranch\b|from the level")

    def test_research_runs_in_its_own_folder(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        r"\bresearch\b", r"own folder|folder of a side step|in a folder")

    def test_the_other_open_points_of_the_level_are_asked_meanwhile(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        r"\bmeanwhile\b|in the meantime|\bwhile\b", r"\bask",
                        r"\bopen\b", r"\bother\b")

    def test_the_finding_settles_the_point_at_its_level(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        r"\bfinding\b", r"\blevel\b", r"\bsettles?\b|go(es)? on")


class TheNameIsTakenByAnActiveChange(TextCase):
    """Scenario: The name is taken by an active change."""

    CHECK = (r"\bname\b", r"active change|change folder", r"\bbranch(es)?\b")
    QUESTION = (r"\brefine\b", r"new name", r"\bask|\bquestion\b")

    def test_the_name_is_checked_against_the_active_changes_and_the_branches(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md", *self.CHECK)

    def test_the_check_of_the_name_comes_before_the_run_folder_is_made(self):
        text = self.idea()
        pos = first_sentence_pos(text, *self.CHECK)
        self.assertGreaterEqual(pos, 0, "skills/idea/SKILL.md checks the name of the run nowhere")
        self.assertIn("ledger.py init", text)
        self.assertLess(pos, text.index("ledger.py init"),
                        "skills/idea/SKILL.md checks the name after the run folder is made")

    def test_a_clash_asks_one_question_refine_that_change_or_take_a_new_name(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md", *self.QUESTION)

    def test_the_question_on_the_name_comes_before_any_write_of_the_run(self):
        # The writes of a run start with the `started` event (run.yaml) and `ledger.py init`.
        text = self.idea()
        ask = first_sentence_pos(text, *self.QUESTION)
        self.assertGreaterEqual(ask, 0, "skills/idea/SKILL.md asks no question on a name that "
                                "an active change holds")
        started = first_sentence_pos(text, r"ledger\.py event", r"`started`", r"--step idea")
        self.assertGreaterEqual(started, 0, "skills/idea/SKILL.md appends no `started` event")
        self.assertIn("ledger.py init", text)
        self.assertLess(ask, min(started, text.index("ledger.py init")),
                        "skills/idea/SKILL.md asks on the name after the first write of the run")


class TheNameIsFree(TextCase):
    """Scenario: The name is free."""

    def test_a_free_name_makes_the_run_folder_with_no_question(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"\bno (active )?change( folder)?\b|\bfree\b|\bneither\b|\bno clash\b",
                        r"\bname\b", r"no question|asks? nothing|with no question|without a question")


class TheWriteStageAsksNoNameQuestion(TextCase):
    """Scenario: The write stage asks no name question."""

    def test_the_write_stage_asks_no_question_on_the_name_of_the_change(self):
        bad = [s for s in sentences(self.write())
               if re.search(r"\bask|\bquestion\b", s, re.I)
               and re.search(r"same name|of (that|the) name exists|name (is )?taken|new name", s, re.I)]
        self.assertEqual(bad, [], "skills/idea/WRITE.md still asks the owner on the name of the change")


class AQuestionThatAnAnswerOpened(TextCase):
    """Scenario: A question that an answer opened (question-ledger: Each entry of the grill names
    its parent)."""

    def levels(self):
        return read_or_empty(LEVELS)

    def test_each_entry_names_the_entry_whose_answer_opened_it(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        r"--opened-by|\bparent\b", r"\banswer\b", r"\bopened\b")

    def test_an_entry_that_no_answer_opened_names_the_idea(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        r"--opened-by|\bparent\b", r"`idea`")

    def test_an_entry_takes_the_scope_of_its_level(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        r"\bscope\b", r"\blevel\b", r"asked at|its level|of the level|that level")

    def test_levels_md_names_the_scope_of_each_level(self):
        text = self.levels()
        missing = [s for s in ("`product`", "`architecture`", "`program-design`", "`slices`")
                   if s not in text]
        self.assertEqual(missing, [], "skills/idea/LEVELS.md names no scope %s" % missing)


class NoSeamHasTheScopeProgramDesign(TextCase):
    """What stays of the scenario A seam has the scope of the slices (idea-stages-and-ledger),
    which idea-seams-and-program-design removes: a seam never takes `program-design`. The scope
    `architecture` of a seam is tested in ASeamHasTheScopeOfArchitectureDesign."""

    def test_no_sentence_gives_a_seam_the_scope_program_design(self):
        bad = [s for s in sentences(read(SEAM_MD))
               if re.search(r"\bscope\b", s, re.I) and "`program-design`" in s]
        self.assertEqual(bad, [], "skills/grilling/SEAM.md still gives a seam the scope "
                         "`program-design`")


# ---------------------------------------------------------------------------
# idea-stages-and-ledger, slice S7: the second look, the doubts and the refine
# ---------------------------------------------------------------------------

SECOND_LOOK = r"\bsecond look\b"
LOOK_AGAIN = SECOND_LOOK + r"|\blooks? again\b"
REPLACE = r"\breplac\w*|`replace`"
KEEP_CMD = r"`keep`|ledger\.py keep|\bkeeps?\b|\bkept\b"
DOUBT = r"`doubt`|ledger\.py doubt|\bdoubts?\b"
ABOVE = r"\babove\b|upper level|higher level"
NO_CHANGE_FILE = r"no change file|writes? nothing|no file of the change"


def section_of(text, heading):
    """The `##` section of text whose heading is the given words, up to the next `##` heading."""
    m = re.search(r"(?ms)^## %s\s*\n(.*?)(?=^## |\Z)" % re.escape(heading), text)
    return m.group(1) if m else ""


class ALowerLevelFindsAnUpperDecisionWrong(TextCase):
    """Scenario: A lower level finds an upper decision wrong (idea-phase, requirement A wrong
    decision is replaced at its own level)."""

    def levels(self):
        return read_or_empty(LEVELS)

    def test_a_wrong_decision_of_a_level_above_is_replaced_at_its_own_level(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        REPLACE, ABOVE + r"|upper decision",
                        r"\bown level\b|\bat its level\b|\bat the level of (that|the) decision\b")

    def test_the_replacing_entry_takes_the_scope_of_the_replaced_decision(self):
        # The spec: Program design replaces a decision of Architecture design with an entry of
        # the scope `architecture`, not of the level where the flaw was found.
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        REPLACE, r"\bscope\b",
                        r"replaced (decision|entry)|of that decision|its own level|the level of "
                        r"(that|the) decision|level (that|where) it (was|is) (asked|settled)")

    def test_each_decision_that_the_replaced_one_opened_gets_a_second_look(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        LOOK_AGAIN, r"\bopened\b|`second_look`|\bmarked\b|\bmarks?\b")

    def test_the_second_look_comes_before_another_choice_of_the_lower_level(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        LOOK_AGAIN, r"\bbefore\b",
                        r"lower level|level below|another (choice|question)|next (choice|question)"
                        r"|go(es)? on")


class AMarkedEntryHoldsTheWriteBack(TextCase):
    """Scenario: A marked entry holds the write back (idea-phase, requirement The write stage
    waits for a settled ledger)."""

    def test_settled_lists_each_entry_that_waits_for_a_second_look(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        r"ledger\.py settled|\blists?\b", SECOND_LOOK)

    def test_on_exit_1_with_a_marked_entry_the_write_stage_writes_no_change_file(self):
        text = self.write()
        step = first_sentence_pos(text, r"ledger\.py settled", r"--run")
        self.assertGreaterEqual(step, 0, "skills/idea/WRITE.md runs no `ledger.py settled`")
        # Step 1 of WRITE.md: the run of `settled`, up to the next numbered step.
        rest = text[step:]
        end = re.search(r"(?m)^\d+\. ", rest[1:])
        step_text = rest[:end.start() + 1] if end else rest
        self.assertRegex(step_text, re.compile(EXIT_1, re.I))
        self.assertRegex(step_text, re.compile(NO_CHANGE_FILE, re.I))
        self.assertRegex(step_text, re.compile(SECOND_LOOK, re.I),
                         "the step of WRITE.md that runs `ledger.py settled` names no entry that "
                         "waits for a second look")

    def test_the_write_starts_only_when_no_entry_is_open_and_none_waits(self):
        self.assertRule(self.both(), "the idea skill",
                        r"\bopen\b", SECOND_LOOK, r"\b(no|none|nothing)\b")


class AMarkedChoiceHoldsTheWriteBack(TextCase):
    """Scenario: A marked choice holds the write back (question-ledger, requirement A marked
    decision gets a second look before the write)."""

    def test_a_marked_choice_is_kept_or_replaced_before_the_change_is_written(self):
        text = self.write() + "\n" + read_or_empty(LEVELS)
        self.assertRule(text, "skills/idea/WRITE.md or skills/idea/LEVELS.md",
                        SECOND_LOOK + r"|\bmarked\b", KEEP_CMD, REPLACE,
                        NO_CHANGE_FILE + r"|write stage|\bbefore (the|you) write|\bthe write\b")


class AChoiceOfTheAgentIsKept(TextCase):
    """Scenario: A choice of the agent is kept (question-ledger)."""

    def levels(self):
        return read_or_empty(LEVELS)

    def test_a_marked_choice_is_kept_with_one_sentence_why_or_replaced(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        KEEP_CMD, r"one sentence|--why|\bwhy\b", REPLACE)

    def test_a_kept_choice_asks_the_owner_nothing(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        KEEP_CMD, r"\bchoices?\b|\bmarked\b|" + SECOND_LOOK,
                        r"asks? (the owner )?nothing|no question|without a question|asks? no\b")

    def test_a_marked_choice_of_a_rule_or_a_delegated_one_is_kept_the_same_way(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        KEEP_CMD, r"\brule\b", r"\bdelegated\b")


class AnAnswerOfTheOwnerGoesBackToTheOwner(TextCase):
    """Scenario: An answer of the owner goes back to the owner (question-ledger, requirement A
    marked answer of the owner goes back to the owner)."""

    OWNER = r"answer of the owner|owner's (earlier )?answer|answered by the owner"

    def levels(self):
        return read_or_empty(LEVELS)

    def test_a_marked_answer_of_the_owner_is_asked_again_as_a_replacing_question(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        self.OWNER, r"\bquestion\b|\basks?\b|\bagain\b", REPLACE)

    def test_the_question_has_the_same_options_and_the_earlier_answer_recommended(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        r"same options", r"earlier answer|answer (it|that) (held|had)|"
                        r"previous answer|first answer", r"\brecommend")

    def test_the_session_never_keeps_an_answer_of_the_owner_by_itself(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        self.OWNER + r"|\bowner\b", r"\b(never|not|no)\b", KEEP_CMD)

    def test_the_write_stage_starts_only_when_the_owner_has_answered_it(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        r"\bowner\b", r"\banswer", r"write stage|\bthe write\b|change file",
                        r"\bonly\b|\buntil\b|\bbefore\b|\bwaits?\b|\bholds?\b")


class TheSameAnswerEndsTheSecondLook(TextCase):
    """Scenario: The same answer ends the second look (question-ledger)."""

    def test_the_earlier_answer_given_again_leaves_no_entry_waiting(self):
        self.assertRule(read_or_empty(LEVELS), "skills/idea/LEVELS.md",
                        r"same answer|earlier answer again|answer again|same choice",
                        r"no (entry|mark|second look)|marks? nothing|nothing (below )?waits|"
                        r"none waits|waits? no\b")


class TheAgentMadeChoicesOfItsOwn(TextCase):
    """Scenario: The agent made choices of its own (idea-phase, requirement The agent marks its
    least-confident choices)."""

    def levels(self):
        return read_or_empty(LEVELS)

    def test_at_the_end_of_program_design_the_agent_marks_its_least_sure_choices(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        DOUBT, r"end of (the level )?Program design|Program design ends|"
                        r"close of Program design")

    def test_the_doubts_fall_on_the_agent_s_own_choices_it_is_least_sure_of(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        DOUBT, r"own choices?|choices? of the agent|its own|your own",
                        r"least (sure|confident)")

    def test_at_least_one_and_at_most_five(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        DOUBT, r"at least one|one or more|between one",
                        r"at most five|up to five|no more than five|and five\b")

    def test_a_doubt_says_in_one_sentence_what_could_make_the_choice_wrong(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md",
                        DOUBT, r"one sentence", r"\bwrong\b")


class EveryDecisionWasTheOwners(TextCase):
    """Scenario: Every decision was the owner's (idea-phase)."""

    def test_with_no_choice_of_the_agent_the_session_marks_nothing(self):
        self.assertRule(read_or_empty(LEVELS), "skills/idea/LEVELS.md",
                        r"no choice of (its|your|the agent's) own|no choice of the agent|"
                        r"made no choice|every decision (was|is) the owner",
                        r"marks? nothing|no doubt|marks? no\b|writes? no doubt")


class ADesignFlawAtTheLevelArchitectureDesign(TextCase):
    """Scenario: A design flaw at the level Architecture design (idea-phase, requirement A refine
    goes on at the level of the replaced decision). The rule stands in the section
    `## A written change` of skills/idea/SKILL.md."""

    def refine(self):
        return section_of(self.idea(), "A written change")

    def test_the_refine_replaces_the_decision_that_the_flaw_names(self):
        self.assertRule(self.refine(), "## A written change of skills/idea/SKILL.md",
                        REPLACE, r"\bdecision\b", r"\bflaw\b|\brefine\b")

    def test_the_grill_of_the_refine_goes_on_at_the_level_of_that_decision(self):
        self.assertRule(self.refine(), "## A written change of skills/idea/SKILL.md",
                        r"\blevel\b", r"replaced decision|that decision|the decision (that|which) "
                        r"(the flaw|it) (names|replaces|puts)|level of the (replaced )?decision",
                        r"go(es)? on|\bgrill\b|\bstarts?\b")

    def test_the_refine_asks_no_question_of_a_level_above_it(self):
        self.assertRule(self.refine(), "## A written change of skills/idea/SKILL.md",
                        r"no (product )?question|asks? nothing|asks? no\b", ABOVE)

    def test_the_refine_gives_each_marked_decision_its_second_look(self):
        self.assertRule(self.refine(), "## A written change of skills/idea/SKILL.md",
                        LOOK_AGAIN)


# ---------------------------------------------------------------------------
# idea-stages-and-ledger, slice S8: the cut and the tests that a slice may affect
# ---------------------------------------------------------------------------

CUT_MD = SKILLS / "grilling" / "CUT.md"
FIRST_SLICE = r"\bfirst slice\b|\bslice 1\b|\bS1\b"
LATER_SLICE = (r"\b(each|every) later slice\b|\b(each|every) slice after the first\b"
               r"|\blater slices?\b")
TRACER = r"\btracer bullet\b"
NO_TRACER = r"\bno tracer bullet\b|rule of the cut (does not|doesn't|never) appl"
CUT = r"\bcut\b"
MAY_AFFECT = r"`?May affect:?`?"


def passages(text):
    """Each sentence of text, and each list together with the lead line right above it (one
    blank line may stand between them)."""
    out = list(sentences(text))
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if re.match(r"[ \t]*(?:[-*] |\d+\. )", lines[i]):
            j = i
            while j < len(lines) and (re.match(r"[ \t]*(?:[-*] |\d+\. )", lines[j])
                                      or (lines[j].startswith("  ") and lines[j].strip())):
                j += 1
            k = i - 1
            if k >= 0 and not lines[k].strip():
                k -= 1
            lead = lines[k] if k >= 0 and not re.match(r"[ \t]*(?:[-*] |\d+\. |#)", lines[k]) else ""
            out.append(lead + "\n" + "\n".join(lines[i:j]))
            i = j
        else:
            i += 1
    return out


def has_passage(text, *patterns):
    pats = [re.compile(p, re.I) for p in patterns]
    return any(all(p.search(s) for p in pats) for s in passages(text))


class CutCase(TextCase):
    def cut(self):
        return read_or_empty(CUT_MD)

    def levels(self):
        return read_or_empty(LEVELS)


class TheFirstSliceCrossesEveryLayer(CutCase):
    """Scenario: The first slice crosses every layer (idea-phase, requirement The cut starts with
    a tracer bullet)."""

    def test_the_first_slice_is_the_tracer_bullet(self):
        self.assertRule(self.cut(), "skills/grilling/CUT.md", FIRST_SLICE, TRACER)

    def test_the_tracer_bullet_crosses_every_layer_that_the_change_touches(self):
        self.assertRule(self.cut(), "skills/grilling/CUT.md",
                        r"\b(every|each|all( the)?) layers?\b", r"\btouch")

    def test_the_tracer_bullet_is_one_scenario_with_the_least_behaviour(self):
        self.assertRule(self.cut(), "skills/grilling/CUT.md",
                        r"\bone scenario\b|\ba single scenario\b|\bleast behaviou?r\b"
                        r"|\bthinnest\b", FIRST_SLICE + "|" + TRACER)

    def test_the_tracer_bullet_runs_on_real_code(self):
        self.assertRule(self.cut(), "skills/grilling/CUT.md", r"\breal code\b")

    def test_the_first_slice_depends_on_no_slice(self):
        self.assertRule(self.cut(), "skills/grilling/CUT.md",
                        FIRST_SLICE + "|" + TRACER, r"\bdepends?\b|`Depends on`|Depends on:",
                        r"\bno (other )?slice\b|\bnothing\b|`none`|\bnone\b")


class ASliceMakesANewScenarioTrue(CutCase):
    """Scenario: A slice makes a new scenario true (idea-phase, requirement The cut starts with a
    tracer bullet)."""

    def test_each_later_slice_adds_one_capability(self):
        self.assertRule(self.cut(), "skills/grilling/CUT.md",
                        LATER_SLICE, r"\bone capability\b")

    def test_each_later_slice_names_a_scenario_that_no_earlier_slice_made_true(self):
        self.assertRule(self.cut(), "skills/grilling/CUT.md",
                        LATER_SLICE + r"|\b(each|every) slice\b", r"\bscenario\b",
                        r"\bno (earlier )?slice before it\b|\bno earlier slice\b")


class AChangeOfOneSlice(CutCase):
    """Scenario: A change of one slice (idea-phase, requirement Some changes have no tracer
    bullet)."""

    def test_a_change_of_one_slice_has_no_tracer_bullet(self):
        self.assertTrue(has_passage(self.cut(), r"\b(one|a single) slice\b", NO_TRACER),
                        "no passage of skills/grilling/CUT.md says that a change of one slice "
                        "has no tracer bullet")

    def test_a_change_of_one_slice_is_cut_nothing(self):
        self.assertTrue(has_passage(self.cut(), r"\b(one|a single) slice\b",
                                    r"\bcuts? nothing\b|\bno cut\b|\bnothing (is|to) cut\b"
                                    r"|\bnot cut\b|" + NO_TRACER),
                        "no passage of skills/grilling/CUT.md says that a change of one slice is "
                        "cut nothing")

    def test_the_three_kinds_with_no_tracer_bullet_stand_together(self):
        self.assertTrue(has_passage(self.cut(), NO_TRACER, r"\b(one|a single) slice\b",
                                    r"only adds tests|`Tests only:`|tests only",
                                    r"\brefactor"),
                        "no passage of skills/grilling/CUT.md names the change of one slice, the "
                        "slice that only adds tests and the refactor as the kinds with no tracer "
                        "bullet")


class TheCutIsAnEntryOfTheSlices(CutCase):
    """What stays of the scenario The cut, then the seams (idea-stages-and-ledger), whose
    requirement idea-seams-and-program-design removes: the stage Slices and tests reads CUT.md and
    records the cut with the scope `slices`. That the stage asks no seam is tested in
    NoSeamQuestionAfterTheCut."""

    RECORD_CUT = (CUT, r"\bscope\b|--scope", r"`slices`")

    def test_the_stage_slices_and_tests_reads_cut_md(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md", r"CUT\.md")

    def test_the_cut_is_an_entry_of_the_scope_slices(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md", *self.RECORD_CUT)


class ARepoWhoseRuleNamesTheField(TextCase):
    """Scenario: A repo whose rule names the field (idea-phase, requirement A slice names the
    tests it may affect)."""

    def test_the_write_stage_writes_may_affect_where_the_rule_names_it(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        MAY_AFFECT, r"\brules?\b", r"\bnames?\b|\bholds?\b")

    def test_may_affect_holds_paths_of_existing_test_files_or_none(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        MAY_AFFECT, r"\btest files?\b", r"\bexists?\b|\bexisting\b")
        self.assertRule(self.write(), "skills/idea/WRITE.md", MAY_AFFECT, r"`none`")

    def test_may_affect_stands_after_the_seam(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        MAY_AFFECT, r"\bafter\b", r"`?Seam:?`?")


class ARepoWithTheOlderRule(TextCase):
    """Scenario: A repo with the older rule (idea-phase, requirement A slice names the tests it
    may affect)."""

    def test_the_write_stage_writes_no_may_affect_where_the_rule_names_no_such_field(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        MAY_AFFECT,
                        r"names? no\b|does not name|no such field|four fields|older rule"
                        r"|nowhere else|only where|no line|writes? none|leaves? (it )?out")


# ---------------------------------------------------------------------------
# idea-stages-and-ledger, slice S9: the write stage prints the decisions file
# ---------------------------------------------------------------------------

DECISIONS_FILE = r"decisions\.md"
DECISIONS_RUN = r"ledger\.py decisions\b|`decisions`"
CHANGE_FOLDER_RE = r"change folder|openspec/changes/<(name|change)>"
LEDGER_RE = r"\bledger\b|questions\.yaml"


class ThePlanCommitHoldsTheDecisionsFile(TextCase):
    """Scenario: The plan commit holds the decisions file (question-ledger, requirement The write
    stage prints the decisions file)."""

    def test_the_write_stage_runs_decisions_on_the_change_folder(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", DECISIONS_RUN, CHANGE_FOLDER_RE)

    def test_decisions_runs_after_the_ledger_is_moved_into_the_change_folder(self):
        text = self.write()
        move = re.compile(r"\bmove\b", re.I)
        run = re.compile(DECISIONS_RUN, re.I)
        moved = first_sentence_pos(text, r"\bmove\b", r"questions\.yaml", r"change folder")
        self.assertGreaterEqual(moved, 0, "skills/idea/WRITE.md moves no ledger into the change "
                                          "folder")
        after = False
        for s in sentences(text):
            if not (run.search(s) and re.search(CHANGE_FOLDER_RE, s, re.I)):
                continue
            pos = text.find(s)
            if pos > moved:
                after = True
            elif pos == moved and run.search(s).start() > move.search(s).start():
                after = True
        self.assertTrue(after, "skills/idea/WRITE.md runs `decisions` on the change folder in no "
                               "sentence after the move of the ledger")

    def test_the_plan_commit_holds_the_decisions_file(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", r"plan commit", DECISIONS_FILE)


class TheDesignNamesTheDecisionsFile(TextCase):
    """Scenario: The design names the decisions file (question-ledger, requirement The design
    file holds no decision of its own)."""

    def test_the_decisions_heading_of_the_design_holds_one_line_that_names_the_file(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        r"## Decisions", r"design\.md", DECISIONS_FILE, r"\bline\b")

    def test_the_design_holds_no_decision_of_its_own(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md",
                        r"design\.md", DECISIONS_FILE,
                        r"\bno decisions?\b|\bno `?###`?|\bof its own\b|\bnothing else\b"
                        r"|\bno other\b")

    def test_no_sentence_keeps_each_decision_under_a_title_in_the_design(self):
        bad = [s for s in sentences(self.write())
               if re.search(r"\beach decision\b", s, re.I) and "###" in s]
        self.assertEqual(bad, [], "skills/idea/WRITE.md still says that each decision in "
                                  "`design.md` stands under a `###` title")


class AnAnswerInTheBuildChangesTheFile(TextCase):
    """Scenario: An answer in the build changes the file (question-ledger, requirement The write
    stage prints the decisions file): the commit that carries the ledger after the plan carries
    `decisions.md` too, and the file holds `## Changed in the build`."""

    def test_after_the_plan_the_commit_of_the_ledger_carries_the_decisions_file(self):
        text = section_of(read(LEDGER_MD), "After the plan")
        self.assertTrue(text, "skills/grilling/LEDGER.md has no section `## After the plan`")
        self.assertRule(text, "the section After the plan of skills/grilling/LEDGER.md",
                        r"\bcommit", LEDGER_RE, DECISIONS_FILE)

    def test_the_slice_build_commits_the_decisions_file_with_questions_yaml(self):
        self.assertRule(read(SLICE_BUILD), "skills/slice-build/SKILL.md",
                        r"\bcommit", r"questions\.yaml", DECISIONS_FILE)

    def test_guard_the_file_holds_changed_in_the_build_after_a_replacement_in_the_build(self):
        # Guard (S6): the section stands when an entry of the build or verify replaces an entry.
        self.assertRule(read(LEDGER_MD), "skills/grilling/LEDGER.md",
                        r"## Changed in the build", r"`build`|\bbuild\b", r"\breplaces?\b")


def numbered_steps(text):
    """The top-level numbered steps of a file, each with its sub-items, up to the next step."""
    steps, current = [], None
    for line in body(text).splitlines():
        if re.match(r"\d+\. ", line):
            current = [line]
            steps.append(current)
        elif current is not None and (line.startswith(" ") or not line.strip()):
            current.append(line)
        else:
            current = None
    return ["\n".join(s) for s in steps]


class AnEntryOfTheWriteStageNamesItsParent(TextCase):
    """Scenario: An entry of the write stage names its parent (question-ledger: Each entry of the
    grill names its parent), fix round 2 after verify of idea-stages-and-ledger. The step of WRITE.md
    that asks an open owner decision with `ledger.py ask` and records each other open choice with
    `ledger.py choice` is found by its content, not by its number."""

    def step(self):
        steps = [s for s in numbered_steps(self.write()) if "ledger.py ask" in s and "ledger.py choice" in s]
        self.assertEqual(len(steps), 1, "no single step of skills/idea/WRITE.md names both "
                                        "`ledger.py ask` and `ledger.py choice`")
        return steps[0]

    def test_the_step_names_opened_by_for_ask_and_for_choice(self):
        step = self.step()
        for command in ("ledger.py ask", "ledger.py choice"):
            with self.subTest(command=command):
                self.assertRule(step, "the step of %s in skills/idea/WRITE.md" % command,
                                re.escape(command), r"--opened-by")

    def test_the_step_names_the_idea_as_the_parent_when_no_entry_opened_it(self):
        self.assertRule(self.step(), "the step of ledger.py ask and choice in skills/idea/WRITE.md",
                        r"--opened-by|\bparent\b", r"`idea`|--opened-by idea\b|\bthe idea\b")


# ---------------------------------------------------------------------------
# idea-phase: The agent marks the critical behaviours of a change; A behaviour is critical by one
# of four criteria (slice S1 of idea-seams-and-program-design). The seam is the text of
# skills/idea/LEVELS.md, its section `## Critical behaviours`. A missing section reads as an
# empty text, so each test fails on an assertion.
# ---------------------------------------------------------------------------

CRITICAL_HEADING = "Critical behaviours"
CRITICAL_ADD = r"ledger\.py critical add|`critical add`"
MONEY = r"\bmoney\b"
LOST_DATA = r"\blost data\b|`lost-data`"
SECURITY = r"\bsecurity\b"
PUBLIC_CONTRACT = r"\bpublic contract\b|`public-contract`"


class CriticalCase(TextCase):
    def critical(self):
        return section_of(read_or_empty(LEVELS), CRITICAL_HEADING)

    def assertCriterion(self, criterion, *patterns):
        self.assertRule(self.critical(), "## Critical behaviours of skills/idea/LEVELS.md", criterion, *patterns)


class ABehaviourThatDecidesWhoMayReadAFile(CriticalCase):
    """Scenario: A behaviour that decides who may read a file (idea-phase, requirement The agent
    marks the critical behaviours of a change)."""

    def test_the_section_stands_in_levels(self):
        self.assertTrue("## %s" % CRITICAL_HEADING in read_or_empty(LEVELS).splitlines(),
                        "skills/idea/LEVELS.md holds no section ## Critical behaviours")

    def test_a_mark_names_one_requirement_one_criterion_and_one_sentence_why(self):
        self.assertRule(self.critical(), "## Critical behaviours of skills/idea/LEVELS.md",
                        r"\bmark\b", r"\brequirement\b", r"\bcriterion\b", r"\bwhy\b", r"\bone sentence\b")

    def test_the_mark_is_written_to_the_ledger_with_critical_add(self):
        self.assertRule(self.critical(), "## Critical behaviours of skills/idea/LEVELS.md",
                        CRITICAL_ADD, r"--behaviour|\brequirement\b")

    def test_who_may_read_or_see_a_thing_is_security(self):
        self.assertCriterion(SECURITY, r"\bwho may (see|read)\b")

    def test_the_session_marks_at_product_design(self):
        self.assertRule(self.critical(), "## Critical behaviours of skills/idea/LEVELS.md",
                        r"\bProduct design\b", r"\bmarks?\b")

    def test_the_session_asks_the_owner_nothing_for_a_mark(self):
        self.assertRule(self.critical(), "## Critical behaviours of skills/idea/LEVELS.md",
                        r"\bowner\b", r"\basks?\b.*\bnothing\b|\bno question\b|\bnever asks?\b",
                        r"\bmarks?\b")


class AChangeWithNoCriticalBehaviour(CriticalCase):
    """Scenario: A change with no critical behaviour."""

    def test_no_behaviour_that_meets_a_criterion_gets_no_mark(self):
        self.assertRule(self.critical(), "## Critical behaviours of skills/idea/LEVELS.md",
                        r"\bno behaviour\b|\bnone\b|\bnothing\b", r"\bcriterion\b",
                        r"\bno mark\b|\bwrites? none\b|\bmarks? nothing\b|\bwrites? no\b")


class Money(CriticalCase):
    """Scenario: Money (idea-phase, requirement A behaviour is critical by one of four criteria)."""

    def test_a_behaviour_that_moves_charges_refunds_or_computes_money_is_critical(self):
        for verb in ("moves", "charges", "refunds", "computes"):
            with self.subTest(verb=verb):
                self.assertCriterion(MONEY, r"\b%s\b" % verb)


class LostData(CriticalCase):
    """Scenario: Lost data."""

    def test_a_fault_that_destroys_corrupts_or_loses_a_write_is_critical(self):
        for words in (r"\bdestroys\b", r"\bcorrupts\b", r"\bloses a write\b|\blost write\b"):
            with self.subTest(words=words):
                self.assertCriterion(LOST_DATA, r"\bfault\b", words)


class Security(CriticalCase):
    """Scenario: Security."""

    def test_access_secrets_and_outside_input_are_critical(self):
        for words in (r"\bwho may (see|read) or do\b|\bwho may see\b",
                      r"\bsecret\b",
                      r"\binput from outside\b|\boutside input\b",
                      r"\bcommand\b", r"\bquery\b", r"\bfile path\b"):
            with self.subTest(words=words):
                self.assertCriterion(SECURITY, words)


class APublicContract(CriticalCase):
    """Scenario: A public contract."""

    def test_a_form_that_outside_code_or_people_rely_on_is_critical(self):
        for words in (r"\boutside the repo\b", r"\brel(y|ies)\b", r"\bpublic API\b",
                      r"\bexit codes?\b", r"\bfile format\b", r"\bconfig(uration)? key\b"):
            with self.subTest(words=words):
                self.assertCriterion(PUBLIC_CONTRACT, words)


# ---------------------------------------------------------------------------
# idea-phase and question-ledger: the seam map at Architecture design (slice S2 of
# idea-seams-and-program-design). The seam is the text of skills/grilling/SEAM.md,
# skills/idea/LEVELS.md (its section `## The seam map`), skills/idea/SKILL.md and
# skills/grilling/LEDGER.md. A missing file or section reads as an empty text.
# ---------------------------------------------------------------------------

SEAM_MAP_HEADING = "The seam map"
A_ROW = "A row of the map"
REAL_ALT = "A row with a real alternative"
GAP_CHECK = "The gap check"
SEAMISH = r"\bseams?\b|\brows?\b"
NEGATION = r"\bno\b|\bnot\b|\bnever\b|\bnothing\b|\bnone\b"
FROM_BEFORE = r"\bfrom before\b|\bresum|\bearlier\b|\bolder\b|\bkeeps?\b|\bkept\b"
NOT_PROVEN = r"\bnot proven by a test\b"


class SeamMapCase(TextCase):
    def seam(self):
        return read_or_empty(SEAM_MD)

    def seam_section(self, heading):
        return section_of(self.seam(), heading)

    def levels_map(self):
        return section_of(read_or_empty(LEVELS), SEAM_MAP_HEADING)

    def assertSeamRule(self, heading, *patterns):
        self.assertRule(self.seam_section(heading),
                        "## %s of skills/grilling/SEAM.md" % heading, *patterns)

    def assertLevelsRule(self, *patterns):
        self.assertRule(self.levels_map(), "## The seam map of skills/idea/LEVELS.md", *patterns)


class AChangeOfThreeParts(SeamMapCase):
    """Scenario: A change of three parts (idea-phase, requirement The seams are settled at
    Architecture design, as a seam map)."""

    def test_seam_md_has_the_title_the_seam_map_and_its_three_sections(self):
        lines = self.seam().splitlines()
        self.assertTrue(lines and lines[0] == "# The seam map",
                        "skills/grilling/SEAM.md does not open with the title # The seam map")
        for heading in (A_ROW, REAL_ALT, GAP_CHECK):
            with self.subTest(heading=heading):
                self.assertIn("## %s" % heading, lines,
                              "skills/grilling/SEAM.md holds no section ## %s" % heading)

    def test_levels_md_holds_the_section_the_seam_map(self):
        self.assertIn("## %s" % SEAM_MAP_HEADING, read_or_empty(LEVELS).splitlines(),
                      "skills/idea/LEVELS.md holds no section ## The seam map")

    def test_the_seams_are_settled_at_architecture_design(self):
        self.assertLevelsRule(r"\bseams?\b", r"\bArchitecture design\b", r"\bsettle")

    def test_the_seams_come_after_the_parts_and_before_a_choice_of_program_design(self):
        self.assertLevelsRule(r"\bseams?\b", r"\bafter\b", r"\bparts\b", r"\bbefore\b",
                              r"\bProgram design\b")

    def test_each_part_gets_one_row(self):
        self.assertSeamRule(A_ROW, r"\b(each|every) part\b|\bone row\b|\ba row for each\b",
                            r"\brows?\b|\bseams?\b")

    def test_each_row_is_an_entry_of_the_scope_architecture(self):
        self.assertSeamRule(A_ROW, SEAMISH, r"\bentry\b", r"\bscope\b", r"`architecture`")

    def test_the_idea_skill_settles_the_seams_at_architecture_design(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md",
                        r"\bseams?\b", r"\bArchitecture design\b")


class NoSeamQuestionAfterTheCut(SeamMapCase):
    """Scenario: No seam question after the cut (idea-phase, requirement The seams are settled at
    Architecture design, as a seam map). Also the Done when line of slice S2: no skill file says
    that the stage Slices and tests asks a seam."""

    def test_levels_says_that_the_stage_slices_and_tests_asks_no_seam(self):
        self.assertLevelsRule(r"\bSlices and tests\b", r"\bseams?\b", r"\basks? no\b|\bno seam")

    def test_each_slice_takes_a_seam_that_architecture_design_settled(self):
        self.assertRule(read_or_empty(LEVELS), "skills/idea/LEVELS.md",
                        r"\bslices?\b", r"\bseams?\b", r"\btakes?\b|\bfrom\b",
                        r"\bseam map\b|\bArchitecture design\b")

    def test_the_row_of_slices_and_tests_in_the_table_of_levels_settles_no_seam(self):
        rows = [l for l in read_or_empty(LEVELS).splitlines()
                if l.startswith("| Slices and tests |")]
        self.assertEqual(len(rows), 1, "skills/idea/LEVELS.md holds no single table row of "
                                       "Slices and tests")
        if re.search(r"\bseams?\b", rows[0], re.I):
            self.assertRegex(rows[0], r"(?i)\bseam map\b",
                             "the row of Slices and tests still settles the seams: " + rows[0])

    def test_no_skill_file_says_that_the_stage_slices_and_tests_asks_a_seam(self):
        bad = []
        for path in sorted(SKILLS.rglob("*.md")):
            for s in sentences(path.read_text(encoding="utf-8")):
                if (re.search(r"\bSlices and tests\b", s) and re.search(r"\bseams?\b", s, re.I)
                        and re.search(r"\bask", s, re.I) and not re.search(NEGATION, s, re.I)):
                    bad.append("%s: %s" % (path.relative_to(REPO_ROOT), s))
        self.assertEqual(bad, [], "a skill file still says that Slices and tests asks a seam:\n"
                         + "\n".join(bad))

    def test_no_skill_file_asks_a_seam_with_the_cut_as_its_parent(self):
        bad = []
        for path in sorted(SKILLS.rglob("*.md")):
            for s in sentences(path.read_text(encoding="utf-8")):
                if (re.search(r"\bseams?\b", s, re.I) and re.search(CUT, s, re.I)
                        and re.search(r"--opened-by|\bparent\b", s, re.I)
                        and not re.search(NEGATION, s, re.I)):
                    bad.append("%s: %s" % (path.relative_to(REPO_ROOT), s))
        self.assertEqual(bad, [], "a skill file still asks a seam with the cut as its parent:\n"
                         + "\n".join(bad))


class AnOutsideSystem(SeamMapCase):
    """Scenario: An outside system (idea-phase, requirement A seam names what stands in for each
    outside system)."""

    def test_a_row_says_what_stands_in_for_each_outside_system(self):
        self.assertSeamRule(A_ROW, r"\boutside systems?\b", r"\bstands? in\b|\bstand-in\b")

    def test_the_stand_in_is_the_real_thing_a_fake_or_a_contract_test(self):
        self.assertSeamRule(A_ROW, r"\boutside systems?\b", r"\breal thing\b", r"\bfake\b",
                            r"\bcontract test\b")

    def test_a_row_names_the_interface_and_what_its_tests_catch_and_miss(self):
        self.assertSeamRule(A_ROW, r"\binterface\b", r"\bcatch", r"\bmiss")


class APartInsideAnotherPart(SeamMapCase):
    """Scenario: A part inside another part (idea-phase, requirement A seam names what stands in
    for each outside system)."""

    def test_a_part_inside_another_part_has_no_seam_of_its_own(self):
        self.assertSeamRule(A_ROW, r"\binside another part\b|\bonly through another part\b",
                            r"\bno seam of its own\b")

    def test_it_names_the_row_through_which_it_is_proven(self):
        self.assertSeamRule(A_ROW, r"\brow\b", r"\bproven\b", r"\bnames?\b")


class TwoRealOptions(SeamMapCase):
    """Scenario: Two real options (idea-phase, requirement Only a row with a real alternative is a
    question to the owner)."""

    def test_a_row_with_a_real_alternative_is_written_with_ask(self):
        self.assertSeamRule(A_ROW, r"\breal alternative\b", r"`ask`|ledger\.py ask")

    def test_a_row_with_a_real_alternative_is_one_question_to_the_owner(self):
        self.assertSeamRule(REAL_ALT, r"\bone question\b|\ba question\b", r"\bowner\b")

    def test_each_option_says_what_its_tests_catch_and_miss(self):
        self.assertSeamRule(REAL_ALT, r"\b(each|every) option\b", r"\bcatch", r"\bmiss")

    def test_the_worked_example_has_two_options_each_with_catches_and_misses(self):
        text = self.seam_section(REAL_ALT)
        self.assertGreaterEqual(len(re.findall(r"(?m)^- Catches: ", text)), 2,
                                "## A row with a real alternative holds no worked example with "
                                "a Catches: line for two options")
        self.assertGreaterEqual(len(re.findall(r"(?m)^- Misses: ", text)), 2,
                                "## A row with a real alternative holds no worked example with "
                                "a Misses: line for two options")

    def test_you_decide_records_the_seam_as_delegated(self):
        self.assertSeamRule(REAL_ALT, r"\byou decide\b", r"\bdelegated\b")


class OneSensibleOption(SeamMapCase):
    """Scenario: One sensible option (idea-phase, requirement Only a row with a real alternative
    is a question to the owner)."""

    def test_every_other_row_is_written_with_choice(self):
        self.assertSeamRule(A_ROW, r"`choice`|ledger\.py choice",
                            r"\bevery other row\b|\bone sensible option\b|\bno real alternative\b")

    def test_no_sentence_says_that_a_seam_is_always_a_question_to_the_owner(self):
        bad = [s for s in sentences(read(SEAM_MD))
               if re.search(r"\bseams?\b", s, re.I) and re.search(r"\balways\b", s, re.I)
               and re.search(r"\bquestion\b", s, re.I)]
        bad += [s for s in sentences(read(SEAM_MD))
                if re.search(r"\bnever a choice\b", s, re.I)]
        self.assertEqual(bad, [], "skills/grilling/SEAM.md still makes every seam a question to "
                                  "the owner: %s" % bad)


class ADecisionThatNoTestCanSee(SeamMapCase):
    """Scenario: A decision that no test can see (idea-phase, requirement A behaviour that no seam
    catches is closed or written down)."""

    def test_the_gap_check_holds_each_critical_behaviour_against_the_rows(self):
        self.assertSeamRule(GAP_CHECK, r"\bcritical behaviours?\b", SEAMISH)

    def test_the_gap_check_holds_each_answer_of_the_owner_at_product_and_architecture_design(self):
        self.assertSeamRule(GAP_CHECK, r"\banswers? of the owner\b|\bowner's answers?\b",
                            r"\bProduct design\b", r"\bArchitecture design\b")

    def test_the_answer_says_what_the_code_must_do_or_hold(self):
        self.assertSeamRule(GAP_CHECK, r"\bmust do or hold\b|\bmust do\b.*\bhold\b")

    def test_each_gap_is_one_entry(self):
        self.assertSeamRule(GAP_CHECK, r"\bgaps?\b", r"\bentry\b")

    def test_a_gap_is_a_new_row_a_new_scenario_or_not_proven_by_a_test(self):
        self.assertSeamRule(GAP_CHECK, r"\bnew (row|seam)\b", r"\bnew scenario\b", NOT_PROVEN)

    def test_not_proven_by_a_test_comes_with_the_reason(self):
        self.assertSeamRule(GAP_CHECK, NOT_PROVEN, r"\breason\b")

    def test_levels_names_the_gap_check(self):
        self.assertLevelsRule(r"\bgap check\b|\bgaps?\b")


class EveryBehaviourIsCaught(SeamMapCase):
    """Scenario: Every behaviour is caught (idea-phase, requirement A behaviour that no seam catches
    is closed or written down)."""

    def test_no_entry_for_a_gap_when_every_behaviour_is_caught(self):
        self.assertSeamRule(GAP_CHECK, r"\bcatch|\bcaught\b",
                            r"\bno entry\b|\bno gap\b|\bwrites? nothing\b|\bnothing to write\b")


class TheGrillEndsAtStepWithTheSeamMap(TextCase):
    """Scenario: The grill ends at step (idea-phase, requirement The plan gate is the only stop
    after the grill, as idea-seams-and-program-design modifies it). The rest of the scenario is
    tested in TheGrillEndsAtStep."""

    def test_the_only_stops_are_the_plan_gate_and_an_open_owner_decision(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md", r"\bonly stop\b", r"\bplan gate\b",
                        r"\bowner decision\b", r"\bwrite stage finds open\b")

    def test_a_seam_with_a_real_alternative_that_no_answer_settled_is_such_a_decision(self):
        self.assertRule(self.idea(), "skills/idea/SKILL.md", r"\bseams?\b",
                        r"\breal alternative\b", r"\bno answer\b|\bnot settled\b|\bunsettled\b",
                        r"\bsuch a decision\b|\bowner decision\b")

    def test_no_seam_that_is_still_open_stands_beside_the_only_stop(self):
        bad = [s for s in sentences(self.idea())
               if re.search(r"\bonly stop\b", s, re.I)
               and re.search(r"\bseam that is still open\b", s, re.I)]
        self.assertEqual(bad, [], "skills/idea/SKILL.md still names a seam that is still open as a "
                                  "stop of its own: %s" % bad)


class ASmallDecidedChangeWithItsSeam(TextCase):
    """Scenario: A small decided change (idea-phase, requirement A decided change has a grill with
    no question, as idea-seams-and-program-design modifies it). The claims and the seam of each
    part are tested in ASmallDecidedChange."""

    def test_no_sentence_says_that_the_small_change_asks_each_open_seam(self):
        bad = [s for s in sentences(self.both())
               if re.search(r"\bstill\b", s, re.I) and re.search(r"\basks? each open seam\b", s, re.I)]
        self.assertEqual(bad, [], "the idea skill still asks each open seam of a decided change: %s"
                         % bad)

    def test_a_seam_that_the_owner_gave_is_written_to_the_ledger(self):
        text = "\n".join((self.idea(), read_or_empty(LEVELS), read_or_empty(SEAM_MD)))
        self.assertRule(text, "skills/idea/SKILL.md, skills/idea/LEVELS.md or "
                              "skills/grilling/SEAM.md",
                        r"\bseams?\b", r"\bowner\b", r"\bgave\b|\bgives\b|\bgiven\b",
                        r"\bentry\b|\bledger\b|\brecord|`choice`|`ask`")


class ASeamHasTheScopeOfArchitectureDesign(SeamMapCase):
    """Scenario: A seam has the scope of Architecture design (question-ledger, requirement Each
    entry of the grill names its parent and its level). That the tool prints an entry of the
    scope `architecture` under `## Architecture design` is tested at the command line in
    maintainer/test_ledger.py (test_each_write_command_prints_the_file_again)."""

    def test_levels_gives_a_seam_entry_the_scope_architecture(self):
        self.assertLevelsRule(r"\bseams?\b", r"\bscope\b", r"`architecture`")

    def test_the_scope_architecture_of_ledger_md_names_a_seam(self):
        section = section_of(read(LEDGER_MD), "The scopes")
        items = {m.group(1): m.group(2) for m in re.finditer(r"(?m)^- `([\w-]+)`:(.*)$", section)}
        self.assertIn("architecture", items, section)
        self.assertRegex(items["architecture"], r"(?i)\bseams?\b",
                         "the scope architecture of skills/grilling/LEDGER.md names no seam")

    def test_no_sentence_gives_a_new_seam_the_scope_slices(self):
        bad = []
        for name, text in (("skills/grilling/SEAM.md", read_or_empty(SEAM_MD)),
                           ("skills/idea/LEVELS.md", read_or_empty(LEVELS)),
                           ("skills/idea/SKILL.md", self.idea())):
            bad += ["%s: %s" % (name, s) for s in sentences(text)
                    if re.search(r"\bseams?\b", s, re.I) and re.search(r"\bscope\b", s, re.I)
                    and "`slices`" in s and not re.search(FROM_BEFORE, s, re.I)]
        self.assertEqual(bad, [], "a sentence still gives a seam the scope `slices`:\n"
                         + "\n".join(bad))


class ASeamEntryFromBefore(SeamMapCase):
    """Scenario: A seam entry from before (question-ledger, requirement Each entry of the grill
    names its parent and its level)."""

    def test_a_run_that_resumes_keeps_a_settled_seam_entry_of_the_scope_slices(self):
        self.assertLevelsRule(r"\bresum", r"\bseam\b", r"`slices`", r"\bkeeps?\b|\bkept\b")

    def test_that_seam_is_settled_no_second_time(self):
        self.assertLevelsRule(r"\bseams?\b", r"\bsecond time\b|\bagain\b",
                              r"\bno\b|\bnot\b|\bnever\b")


class TheTextNamesTheFourCriteria(CriticalCase):
    """Scenario: The text names the four criteria."""

    def test_one_sentence_for_each_criterion(self):
        """Each criterion stands in a sentence with one word of its scenario."""
        text = self.critical()
        scenario_words = {
            MONEY: r"\b(moves|charges|refunds|computes)\b",
            LOST_DATA: r"\b(destroys|corrupts|loses)\b",
            SECURITY: r"\bwho may\b|\bsecret\b|\binput\b",
            PUBLIC_CONTRACT: r"\brel(y|ies)\b|\boutside the repo\b",
        }
        for criterion, words in scenario_words.items():
            with self.subTest(criterion=criterion):
                defining = [s for s in sentences(text)
                            if re.search(criterion, s, re.I) and re.search(words, s, re.I)]
                self.assertTrue(defining, "no sentence of ## Critical behaviours defines %s" % criterion)

    def test_the_four_criteria_are_named_together(self):
        self.assertRule(self.critical(), "## Critical behaviours of skills/idea/LEVELS.md",
                        MONEY, LOST_DATA, SECURITY, PUBLIC_CONTRACT)

    def test_a_behaviour_is_marked_for_no_other_reason(self):
        self.assertRule(self.critical(), "## Critical behaviours of skills/idea/LEVELS.md",
                        r"\bno other reason\b", r"\bmark")

    def test_the_test_strategy_document_may_add_criteria_of_the_project(self):
        # Scenario: The text names the four criteria
        # Fails when: the section Critical behaviours of the levels names the four criteria as the only ones, and never says that the test strategy document of a repo may add criteria of the project
        self.assertRule(self.critical(), "## Critical behaviours of skills/idea/LEVELS.md",
                        STRATEGY_DOCUMENT, r"\bcriteri(on|a)\b",
                        r"\bprojects?\b|\badds?\b|\bown\b")


# idea-phase, requirement A behaviour is critical by one of four criteria, as slice S9 of
# build-stages-and-tests modifies it: a criterion of the project that the test strategy document
# names under `## Criteria of a critical behaviour` counts beside the four. The seam is the section
# `## Critical behaviours` of skills/idea/LEVELS.md; the ledger tool's side is tested in
# maintainer/test_ledger.py.
STRATEGY_DOCUMENT = r"\btest strategy document\b|`repo\.test_strategy`"


class ACriterionOfTheProject(CriticalCase):
    """Scenario: A criterion of the project. The test strategy document of a repo names
    `destructive operation`, and a requirement deletes resources outside the repo: the session may
    mark it with that criterion."""

    def test_a_mark_may_take_a_criterion_from_the_section_of_the_document(self):
        # Scenario: A criterion of the project
        # Fails when: the levels never name the section `## Criteria of a critical behaviour` of the test strategy document as a place that a criterion of a mark may come from
        self.assertRule(self.critical(), "## Critical behaviours of skills/idea/LEVELS.md",
                        r"\bCriteria of a critical behaviour\b",
                        STRATEGY_DOCUMENT + r"|\bdocument\b")

    def test_the_line_of_critical_add_takes_a_criterion_of_the_project(self):
        # Scenario: A criterion of the project
        # Fails when: the `critical add` line of the levels gives `--criterion` only the four criteria, so a session never passes `destructive operation` that the document names
        self.assertRule(self.critical(), "## Critical behaviours of skills/idea/LEVELS.md",
                        CRITICAL_ADD, r"--criterion", r"\bprojects?\b|\btest strategy\b")


# ---------------------------------------------------------------------------
# idea-phase: the four topics of Program design and the interface sheet (slice S3 of
# idea-seams-and-program-design). The seam is the text of skills/idea/LEVELS.md (its sections
# `## The topics of Program design` and `## The doubts`) and of skills/idea/SECTIONS.md (its
# section `## Interface sheet`). A missing file or section reads as an empty text.
# ---------------------------------------------------------------------------

SECTIONS_MD = SKILLS / "idea" / "SECTIONS.md"
TOPICS_HEADING = "The topics of Program design"
DOUBTS_HEADING = "The doubts"
INTERFACE_SHEET_HEADING = "Interface sheet"
INTERFACE_SHEET = r"\binterface sheet\b"
WRITTEN_STANDARDS = r"\bwritten standards?\b"
BY_THAT_RULE = r"\bchoice by (that|the|a|its|this) rule\b|--by rule"
CODEBASE_DESIGN = r"idea-to-code:codebase-design"


class TopicsCase(TextCase):
    def levels(self):
        return read_or_empty(LEVELS)

    def topics(self):
        return section_of(self.levels(), TOPICS_HEADING)

    def doubts(self):
        return section_of(self.levels(), DOUBTS_HEADING)

    def sheet(self):
        return section_of(read_or_empty(SECTIONS_MD), INTERFACE_SHEET_HEADING)

    def assertTopicsRule(self, *patterns):
        self.assertRule(self.topics(), "## %s of skills/idea/LEVELS.md" % TOPICS_HEADING, *patterns)

    def assertDoubtsRule(self, *patterns):
        self.assertRule(self.doubts(), "## %s of skills/idea/LEVELS.md" % DOUBTS_HEADING, *patterns)

    def assertSheetRule(self, *patterns):
        self.assertRule(self.sheet(), "## %s of skills/idea/SECTIONS.md" % INTERFACE_SHEET_HEADING,
                        *patterns)


class TheTextNamesTheFourTopicsAndTheirResults(TopicsCase):
    """Scenario: The text names the four topics and their results (idea-phase, requirement
    Program design works through four topics)."""

    def test_levels_holds_the_section_the_topics_of_program_design(self):
        self.assertIn("## %s" % TOPICS_HEADING, self.levels().splitlines(),
                      "skills/idea/LEVELS.md holds no section ## %s" % TOPICS_HEADING)

    def test_one_sentence_names_the_four_topics(self):
        self.assertTopicsRule(r"\bfour topics\b", r"\binterfaces\b", r"\blibraries\b",
                              r"\berrors\b", r"\blayout and names\b")

    def test_the_result_of_interfaces_is_the_interface_sheet(self):
        self.assertTopicsRule(r"\binterfaces\b", INTERFACE_SHEET)

    def test_the_result_of_libraries_is_the_libraries_section_of_the_design(self):
        self.assertTopicsRule(r"\blibraries\b",
                              r"\bLibraries section\b|`## Libraries`|\bsection Libraries\b",
                              r"\bdesign\b|`design\.md`")

    def test_the_result_of_errors_is_the_errors_on_the_interface_sheet(self):
        self.assertTopicsRule(r"\berrors\b", INTERFACE_SHEET + r"|\bthe sheet\b",
                              r"\bon\b|\bin\b")

    def test_the_result_of_layout_and_names_is_choices_in_the_ledger(self):
        self.assertTopicsRule(r"\blayout and names\b", r"\bchoices?\b", r"\bledger\b")

    # Slice S11 of build-stages-and-tests removed the two tests of the old rule that no key of the
    # config file switches a topic: TheTextNamesTheSwitches below tests the switches in its place.

    def test_levels_points_at_sections_md(self):
        self.assertRule(self.levels(), "skills/idea/LEVELS.md", r"`SECTIONS\.md`|SECTIONS\.md")


# ---------------------------------------------------------------------------
# idea-phase, requirement Program design works through four topics, as slice S11 of
# build-stages-and-tests modifies it (the refine of plan commit dfbc24a): each topic has a switch
# under `repo.program_design`. A topic that is off is decided by the session alone, each choice in
# the ledger and the result of the topic in the plan, except a point of the five kinds of decision
# of the owner (scope, a public contract, a breaking change, a security trade-off, a new
# dependency), which still goes to the owner: a library new to the repo stays a question with its
# sheet. The seam is the text of the section `## The topics of Program design` of
# skills/idea/LEVELS.md, its `### The topic libraries` included. The switches in the config file
# and its check script are tested in maintainer/test_check_config.py (slice S2).
#
# The contract (the writer of the skill text follows it):
# - A rule stands in one sentence of the section, or in one list item read together with the last
#   sentence of the lead line right above its list (one blank line may stand between them).
# - A switch is named by its dotted name, `repo.program_design.<key>`, or by its key in backticks
#   in a rule that names `repo.program_design`. The keys are `interfaces`, `libraries`, `errors`
#   and `layout_and_names`.
# - A rule of a topic that is off holds the word `off`.
# - The exception names the five kinds of decision of the owner as the five kinds, or names each
#   of the five.
# - No sentence of skills/idea/LEVELS.md still says that no key switches a topic, or that each
#   topic runs in each change.
# ---------------------------------------------------------------------------

SWITCH_KEYS = ["interfaces", "libraries", "errors", "layout_and_names"]
OFF = r"\boff\b"
OWNER = r"\bowner\b"
ALONE = r"\balone\b|\bby (itself|yourself)\b|\bon (its|your) own\b|\bof (its|your) own\b"
EACH_POINT = r"\b(each|every|any|all)( of its)? points?\b|\btwo real options\b"
CHOICE_OF_ITS_OWN = (r"ledger\.py choice|`choice`|\bchoices? of (its|your|the session's) own\b"
                     r"|\bchoices?\b[^.]*\bledger\b|\bledger\b[^.]*\bchoices?\b")
ASKS_NOTHING = (r"\bnothing\b|\bno question\b|\bnever asks?\b|\bnot ask\b|\basks? no\b"
                r"|\bwithout (a )?question\b")
STILL = (r"\bstill\b|\bstays?\b|\bremains?\b|\bexcept\b|\bapart from\b"
         r"|\bas (it does )?with (the|its) topic on\b")
FIVE_KINDS = r"\bfive (owner |owner's )?kinds\b"
EACH_KIND = [r"\bscope\b", r"\bpublic contracts?\b", r"\bbreaking changes?\b",
             r"\bsecurity trade-offs?\b", r"\bnew dependenc(y|ies)\b"]
NEW_LIBRARY = (r"\bnew to the repo\b|\bnew librar(y|ies)\b|\bnew dependenc(y|ies)\b"
               r"|\brepo (does not have|lacks)\b")
OLD_SWITCH_RULE = [r"\bno key\b[^.]*\bswitch(es)?\b[^.]*\btopics?\b",
                   r"\b(each|every) topic runs in (each|every) change\b"]
LIST_ITEM = re.compile(r"[ \t]*(?:[-*] |\d+\. )")


def rule_units(text):
    """Each sentence of text, and each list item joined to the last sentence of the lead line
    right above its list (one blank line may stand between them; a heading is no lead line)."""
    out = list(sentences(text))
    lead = ""
    for line in text.splitlines():
        if LIST_ITEM.match(line):
            if lead:
                out.append(lead + " " + line.strip())
        elif line.lstrip().startswith("#"):
            lead = ""
        elif line.strip():
            lead = sentences(line)[-1]
    return out


def unit_holds(unit, *patterns):
    return all(re.search(p, unit, re.I) for p in patterns)


class SwitchesCase(TopicsCase):
    def units(self):
        return rule_units(self.topics())

    def assertTopicsUnit(self, *patterns):
        self.assertTrue(any(unit_holds(u, *patterns) for u in self.units()),
                        "no sentence, nor list item with its lead line, of ## %s of "
                        "skills/idea/LEVELS.md holds all of %s" % (TOPICS_HEADING, patterns))


class ATopicThatIsOff(SwitchesCase):
    """Scenario: A topic that is off (idea-phase, requirement Program design works through four
    topics). `repo.program_design.layout_and_names` is `off`, and a point of layout has two real
    options: the session records the point as a choice of its own and asks the owner nothing on
    it."""

    def test_each_point_of_a_topic_that_is_off_is_a_choice_of_the_session_s_own(self):
        # Scenario: A topic that is off
        # Fails when: the topics of Program design never say that the session records each point of a topic whose switch is off, two real options or not, as a choice of its own in the ledger
        self.assertTopicsUnit(OFF, EACH_POINT, CHOICE_OF_ITS_OWN)

    def test_the_session_asks_the_owner_nothing_on_a_topic_that_is_off(self):
        # Scenario: A topic that is off
        # Fails when: a point of layout with two real options stays a question to the owner while `repo.program_design.layout_and_names` is off, because no rule of the topics says that an off topic asks the owner nothing
        self.assertTopicsUnit(OFF, OWNER, ASKS_NOTHING)

    def test_a_topic_that_is_off_still_leaves_its_result_in_the_plan(self):
        # Scenario: A topic that is off
        # Fails when: the rule of a topic that is off never says that the result of that topic still stands in the plan, so the session may leave an off topic out of the design
        self.assertTopicsUnit(OFF, r"\bresults?\b", r"\bplan\b")


class ALibraryNewToTheRepoWithLibrariesOff(SwitchesCase):
    """Scenario: A library new to the repo with libraries off (idea-phase, requirement Program
    design works through four topics). `repo.program_design.libraries` is `off`, and the change
    needs a library for dates that the repo does not have: the session asks the owner one question
    on that library, with its library sheet, as it does with the topic on."""

    def test_a_library_new_to_the_repo_stays_a_question_with_its_sheet_with_libraries_off(self):
        # Scenario: A library new to the repo with libraries off
        # Fails when: no rule of the topics says that a library new to the repo still goes to the owner as a question with its library sheet while the topic libraries is off, so the session picks a date library alone
        self.assertTopicsUnit(OFF, r"\blibrar(y|ies)\b", NEW_LIBRARY, r"\bquestion\b|\bowner\b",
                              r"\bsheet\b", STILL)


class TheTextNamesTheSwitches(SwitchesCase):
    """Scenario: The text names the switches (idea-phase, requirement Program design works through
    four topics). The text of the levels names the switch of each topic under
    `repo.program_design`, says that a topic that is off is decided by the session alone, and says
    that a point of the five kinds of decision of the owner still goes to the owner."""

    def names_switch(self, key):
        topics = self.topics()
        if re.search(r"repo\.program_design\.%s\b" % key, topics):
            return True
        return any(re.search(r"repo\.program_design\b", u) and re.search(r"`%s`" % key, u)
                   for u in self.units())

    def test_the_section_names_the_switch_of_each_topic_under_repo_program_design(self):
        # Scenario: The text names the switches
        # Fails when: the topics of Program design name the switch of one topic, or of none, under `repo.program_design`, and not the switch of each of the four topics
        for key in SWITCH_KEYS:
            with self.subTest(switch=key):
                self.assertTrue(self.names_switch(key),
                                "## %s of skills/idea/LEVELS.md does not name the switch "
                                "`repo.program_design.%s`" % (TOPICS_HEADING, key))

    def test_the_section_says_that_a_topic_that_is_off_is_decided_by_the_session_alone(self):
        # Scenario: The text names the switches
        # Fails when: the topics name the switches, but no rule says that the session decides a topic that is off alone
        self.assertTopicsUnit(OFF, r"\btopics?\b|\bswitch(es)?\b|repo\.program_design", ALONE)

    def test_a_point_of_the_five_kinds_of_decision_of_the_owner_still_goes_to_the_owner(self):
        # Scenario: The text names the switches
        # Fails when: the rule of a topic that is off makes no exception for the five kinds of decision of the owner, or names only one kind, such as a new dependency, as a point that still goes to the owner
        found = [u for u in self.units()
                 if unit_holds(u, OFF, OWNER, STILL)
                 and (unit_holds(u, FIVE_KINDS) or unit_holds(u, *EACH_KIND))]
        self.assertTrue(found, "no sentence, nor list item with its lead line, of ## %s of "
                               "skills/idea/LEVELS.md says that a point of the five kinds of "
                               "decision of the owner still goes to the owner with its topic off"
                        % TOPICS_HEADING)

    def test_no_sentence_still_says_that_no_key_switches_a_topic(self):
        # Scenario: The text names the switches
        # Fails when: the levels keep the old sentence that no key of the config file switches a topic and each topic runs in each change, beside the new switches
        levels = self.levels()
        self.assertTrue(levels.strip(), "skills/idea/LEVELS.md is missing or empty")
        bad = [s for s in sentences(levels) if any(re.search(p, s, re.I) for p in OLD_SWITCH_RULE)]
        self.assertEqual(bad, [], "skills/idea/LEVELS.md still says that no key switches a topic: "
                                  "%s" % bad)


class APointThatAWrittenStandardSettles(TopicsCase):
    """Scenario: A point that a written standard settles (idea-phase, requirement A point of a
    topic is asked only with two real options)."""

    def test_the_files_of_the_written_standards_count_as_written_rules(self):
        self.assertTopicsRule(WRITTEN_STANDARDS, r"\bwritten rules?\b", r"\bcounts?\b|\bare\b")

    def test_a_point_that_such_a_file_settles_is_a_choice_by_that_rule(self):
        self.assertTopicsRule(r"\bsettles?\b", BY_THAT_RULE)

    def test_a_point_is_a_question_to_the_owner_only_with_two_real_options_and_no_written_rule(self):
        self.assertTopicsRule(r"\bquestion\b|\basks?\b", r"\bowner\b", r"\bonly\b",
                              r"\btwo real options\b", r"\bwritten rule\b")


class APointWithOneSensibleOption(TopicsCase):
    """Scenario: A point with one sensible option (idea-phase, requirement A point of a topic is
    asked only with two real options)."""

    def test_a_point_with_no_two_real_options_is_a_choice_of_the_session_s_own(self):
        self.assertTopicsRule(r"\bchoice of (its|your) own\b|`choice`|ledger\.py choice|"
                              r"\bdecide it yourself\b",
                              r"\botherwise\b|\bone sensible option\b|\bonly one\b|\bone option\b")


class APartBehindACommandLine(TopicsCase):
    """Scenario: A part behind a command line (idea-phase, requirement Program design writes an
    interface sheet). The form of the sheet stands in skills/idea/SECTIONS.md."""

    def test_sections_md_opens_with_a_title(self):
        lines = read_or_empty(SECTIONS_MD).splitlines()
        self.assertTrue(lines and lines[0].startswith("# "),
                        "skills/idea/SECTIONS.md does not open with a title")

    def test_sections_md_holds_the_section_interface_sheet(self):
        self.assertIn("## %s" % INTERFACE_SHEET_HEADING, read_or_empty(SECTIONS_MD).splitlines(),
                      "skills/idea/SECTIONS.md holds no section ## %s" % INTERFACE_SHEET_HEADING)

    def test_one_block_for_each_row_that_is_an_interface(self):
        self.assertSheetRule(r"\bblock\b", r"\b(each|every) row\b", r"\binterface\b")

    def test_the_block_stands_under_the_name_of_the_row(self):
        self.assertSheetRule(r"\bblock\b", r"\bunder\b", r"\bname of the row\b|\brow's name\b")

    def test_the_block_names_the_exact_names_that_a_caller_uses(self):
        self.assertSheetRule(r"\bexact names\b", r"\bcaller\b", r"\broutes\b", r"\bfunctions\b",
                             r"\bcommands\b", r"\boptions\b", r"\bfiles\b")

    def test_the_block_says_what_a_caller_must_know(self):
        self.assertSheetRule(r"\bcaller must know\b", r"\binputs\b", r"\bresults\b", r"\berrors\b",
                             r"\border\b")

    def test_the_block_says_what_the_part_hides(self):
        self.assertSheetRule(r"\bhides?\b", r"\bpart\b")

    def test_the_sheet_holds_nothing_of_the_inside_of_a_part(self):
        self.assertSheetRule(r"\binside\b", NEGATION)

    def test_a_command_line_block_names_the_command_each_option_and_each_exit_code(self):
        self.assertSheetRule(r"\bcommand line\b", r"\bcommand\b", r"\b(each|every) option\b",
                             r"\b(each|every) exit code\b", r"\bmeans?\b|\bmeaning\b")

    def test_a_command_line_block_names_no_function_inside_the_script(self):
        self.assertSheetRule(r"\bfunctions?\b", r"\binside\b", r"\bscript\b", NEGATION)


class ThePhaseLoadsTheDesignVocabulary(TopicsCase):
    """Scenario: The phase loads the design vocabulary (idea-phase, requirement Program design
    writes an interface sheet)."""

    def test_the_session_loads_codebase_design_before_the_interface_sheet(self):
        self.assertTopicsRule(CODEBASE_DESIGN, r"\bloads?\b", r"\bbefore\b",
                              INTERFACE_SHEET + r"|\bfirst block\b")


class TheAgentMadeChoicesOfItsOwnInTheDoubts(TopicsCase):
    """Scenario: The agent made choices of its own (idea-phase, requirement The agent marks its
    least-confident choices). Guard tests: the rule stands in `## The doubts` before the change;
    TheAgentMadeChoicesOfItsOwn reads the whole file."""

    def test_guard_the_doubts_hold_at_least_one_and_at_most_five(self):
        self.assertDoubtsRule(DOUBT, r"\bat least one\b|\bone or more\b|\bbetween one\b",
                              r"\bat most five\b|\bup to five\b|\bno more than five\b|\band five\b")

    def test_guard_the_doubts_fall_at_the_end_of_program_design(self):
        self.assertDoubtsRule(DOUBT, r"\bend of (the level )?Program design\b|"
                                     r"\bProgram design ends\b")


class EveryDecisionWasTheOwnersInTheDoubts(TopicsCase):
    """Scenario: Every decision was the owner's (idea-phase). Guard test: the rule stands in
    `## The doubts` before the change."""

    def test_guard_with_no_choice_of_the_agent_the_doubts_mark_nothing(self):
        self.assertDoubtsRule(r"\bno choice of the agent\b|\bevery decision (was|is) the owner",
                              r"\bmarks? nothing\b|\bno doubt\b|\bwrites? no doubt\b")


class TheTextNamesEveryChoiceOfTheAgent(TopicsCase):
    """Scenario: The text names every choice of the agent (idea-phase, requirement The agent marks
    its least-confident choices)."""

    def test_every_settled_entry_that_the_agent_answered_can_take_a_doubt(self):
        self.assertDoubtsRule(r"\b(every|each|any) settled entry\b", r"\banswered\b",
                              r"\bagent\b", DOUBT, r"\bcan\b|\bmay\b")

    def test_no_sentence_names_only_a_replacing_entry_as_one_that_takes_a_doubt(self):
        bad = [s for s in sentences(self.levels())
               if re.search(DOUBT, s, re.I)
               and re.search(r"\breplacing entry\b|\breplaces another\b", s, re.I)
               and not re.search(r"\b(every|each|any|also|too|as well|whichever)\b", s, re.I)]
        self.assertEqual(bad, [], "skills/idea/LEVELS.md still names only a replacing entry as "
                                  "one that takes a doubt: %s" % bad)


class TheTreeCheckWithSectionsMd(unittest.TestCase):
    """Done when of slice S3: the tree check passes on the repo with the new file
    skills/idea/SECTIONS.md. TheTreeCheck.test_guard_the_tree_check_passes_on_the_repo runs it on
    the repo itself."""

    def test_the_idea_folder_holds_sections_md(self):
        self.assertTrue(SECTIONS_MD.is_file(), "skills/idea/SECTIONS.md does not exist")

    def test_the_tree_check_takes_sections_md_as_a_file_of_the_idea_folder(self):
        self.assertIn("SECTIONS.md", load_check_tree().STEP_FILES.get("idea", []))

    def test_a_copy_with_sections_md_gives_no_fail_line_on_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = copy_tree(tmp)
            target = tree / "skills" / "idea" / "SECTIONS.md"
            if not target.is_file():
                target.write_text("# The sections of a design\n\n## Interface sheet\n\n"
                                  "One block for each row of the seam map that is an interface.\n",
                                  encoding="utf-8")
            bad = [line for line in fail_lines(run_check_tree(tree).stdout)
                   if "SECTIONS.md" in line]
        self.assertEqual(bad, [], "the tree check fails on skills/idea/SECTIONS.md:\n"
                         + "\n".join(bad))


# ---------------------------------------------------------------------------
# idea-phase: a slice names rows of the seam map, and the write stage writes the four sections
# (slice S7 of idea-seams-and-program-design). The seam is the text of skills/idea/SECTIONS.md
# (the form of the four sections and of a small change), skills/idea/WRITE.md (the step that
# writes the design and the step of the open seams) and skills/grilling/CUT.md. The two configs
# are tested in maintainer/test_openspec_config_example.py. A missing file or section reads as an
# empty text, so each test of it fails on an assertion.
#
# The contract (the writer of the skill text follows it):
# - SECTIONS.md holds the sections `## Seam map`, `## Interface sheet`, `## Libraries`, `## Docs`
#   and `## A small change`, the four sections of a design in that order, then `## A small change`.
# - One sentence, or one list with its lead line, of SECTIONS.md names the four sections of a
#   design in order (Seam map, Interface sheet, Libraries, Docs) and says that they stand before
#   the Slices section. For each of the four, one sentence (or one table row) names the section,
#   its level and the words `first line` (or the line itself, `Settled at <level>.`).
# - `## Seam map` of SECTIONS.md: the map is one table with a row for each part; one sentence or
#   one row names the five columns in order; a behaviour that no test proves is a row that says
#   so.
# - `## Docs` of SECTIONS.md: one passage names `### New`, `### Changed`, `### Retired` and
#   `### Removed` in order; a list with no item holds `none`; one sentence for each list says what
#   its item holds.
# - `## A small change` of SECTIONS.md: a small change has no design and none of the four
#   sections, and its seam stands on the `Seam:` line under the heading of each task section; a
#   change that adds a library or changes a version is written with a design.
# - WRITE.md: one sentence says that the four sections are written in every repo (also where the
#   rule of the repo does not name them), before the Slices section; one sentence says that the
#   `Seam` field (or line) of a slice holds the name of each row of the seam map that its tests go
#   through, word for word; one sentence puts a semicolon between two names; one sentence sends
#   the session back to Architecture design for a slice that no row can test. WRITE.md names
#   `SECTIONS.md`.
# - CUT.md: one sentence says that a slice that no row can test is settled at Architecture design
#   before the cut is recorded. (That a slice takes its seam from the seam map stands already.)
# ---------------------------------------------------------------------------

SEAM_MAP_SECTION = "Seam map"
DOCS_SECTION = "Docs"
LIBRARIES_SECTION = "Libraries"
SMALL_CHANGE_SECTION = "A small change"
FOUR_SECTIONS = ("Seam map", "Interface sheet", "Libraries", "Docs")
MAP_COLUMNS = ("Part", "Its tests go through", "Catches", "Misses", "Outside systems")
DOC_LISTS = ("### New", "### Changed", "### Retired", "### Removed")
SEAM_FIELD = r"`Seam:?`|\bSeam (field|line)\b"
SLICES_SECTION = r"`## Slices`|\bSlices section\b|\bsection Slices\b"
NO_ROW = r"\bno row\b"
FIRST_LINE = r"\bfirst line\b|Settled at\b"


def in_order(text, names):
    """True when each name stands in text, each after the one before it (case ignored)."""
    low, pos = text.lower(), -1
    for name in names:
        pos = low.find(name.lower(), pos + 1)
        if pos < 0:
            return False
    return True


class FourSectionsCase(TextCase):
    def sections(self):
        return read_or_empty(SECTIONS_MD)

    def section(self, heading):
        return section_of(self.sections(), heading)

    def cut(self):
        return read_or_empty(CUT_MD)

    def assertSectionRule(self, heading, *patterns):
        self.assertRule(self.section(heading), "## %s of skills/idea/SECTIONS.md" % heading,
                        *patterns)


class ASliceNamesARow(FourSectionsCase):
    """Scenario: A slice names a row (idea-phase, requirement The cut names the seams of the seam
    map)."""

    def test_the_seam_field_holds_the_name_of_each_row_that_its_tests_go_through(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", SEAM_FIELD,
                        r"\bnames? of (each|every|the) rows?\b|\brow names?\b",
                        r"\btests go through\b")

    def test_the_names_stand_word_for_word(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", SEAM_FIELD,
                        r"\brows?\b", r"\bword for word\b|\bexactly\b|\bexact\b")

    def test_the_rows_are_rows_of_the_seam_map(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", SEAM_FIELD, r"\brows?\b",
                        r"\bseam map\b")


class ASliceWithTestsAtTwoInterfaces(FourSectionsCase):
    """Scenario: A slice with tests at two interfaces (idea-phase, requirement The cut names the
    seams of the seam map)."""

    def test_a_semicolon_stands_between_two_names_on_the_seam_line(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", SEAM_FIELD + r"|\bnames\b",
                        r"\bsemicolon\b")


class ASliceWithNoRow(FourSectionsCase):
    """Scenario: A slice with no row (idea-phase, requirement The cut names the seams of the seam
    map)."""

    def test_the_write_stage_sends_a_slice_with_no_row_back_to_architecture_design(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", r"\bslice\b", NO_ROW,
                        r"\bArchitecture design\b", r"\bback\b|\breturns?\b")

    def test_cut_md_settles_a_slice_with_no_row_at_architecture_design_before_the_cut(self):
        self.assertRule(self.cut(), "skills/grilling/CUT.md", r"\bslice\b", NO_ROW,
                        r"\bArchitecture design\b", r"\bbefore\b", r"\bcut\b",
                        r"\brecord")


class AChangeWithADesign(FourSectionsCase):
    """Scenario: A change with a design (idea-phase, requirement The design holds four sections
    before its slices)."""

    def test_sections_md_holds_the_four_sections_and_a_small_change_in_order(self):
        headings = [l for l in self.sections().splitlines() if l.startswith("## ")]
        want = ["## %s" % name for name in FOUR_SECTIONS] + ["## %s" % SMALL_CHANGE_SECTION]
        self.assertEqual([h for h in headings if h in want], want,
                         "the ## sections of skills/idea/SECTIONS.md are not %s" % want)

    def test_one_passage_names_the_four_sections_in_order_before_the_slices(self):
        hits = [p for p in passages(self.sections())
                if in_order(p, FOUR_SECTIONS) and re.search(r"\bbefore\b", p, re.I)
                and re.search(SLICES_SECTION + r"|\bSlices\b", p)]
        self.assertTrue(hits, "no passage of skills/idea/SECTIONS.md names the sections Seam map, "
                              "Interface sheet, Libraries and Docs in order, before the Slices")

    def test_the_write_stage_writes_the_four_sections_before_the_slices_in_every_repo(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", r"\bfour sections\b",
                        r"\b(every|each|any) repo\b", r"\bbefore\b", SLICES_SECTION)

    def test_also_where_the_rule_of_the_repo_does_not_name_them(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", r"\bfour sections\b",
                        r"\brule\b", r"\bdoes not name\b|\bnames? (them )?not\b|\bnames? none\b"
                        r"|\beven where\b|\balso where\b")

    def test_the_write_stage_points_at_sections_md(self):
        self.assertRule(self.write(), "skills/idea/WRITE.md", r"SECTIONS\.md")


class EachSectionNamesItsLevel(FourSectionsCase):
    """Scenario: Each section names its level (idea-phase, requirement The design holds four
    sections before its slices)."""

    LEVEL_OF = {"Seam map": "Architecture design", "Interface sheet": "Program design",
                "Libraries": "Program design", "Docs": "Slices and tests"}

    def test_the_first_line_of_each_section_names_its_level(self):
        self.assertRule(self.sections(), "skills/idea/SECTIONS.md", r"\bfirst line\b",
                        r"\blevel\b")

    def test_each_section_names_its_own_level(self):
        for name, level in self.LEVEL_OF.items():
            with self.subTest(section=name):
                self.assertRule(self.sections(), "skills/idea/SECTIONS.md",
                                r"\b%s\b" % re.escape(name), r"\b%s\b" % re.escape(level),
                                FIRST_LINE)


class ARowForEachPart(FourSectionsCase):
    """Scenario: A row for each part (idea-phase, requirement The seam map is one table). The one
    block of the interface sheet for each row that is an interface is tested in
    APartBehindACommandLine (test_one_block_for_each_row_that_is_an_interface and
    test_the_block_stands_under_the_name_of_the_row)."""

    def test_the_seam_map_is_one_table_with_a_row_for_each_part(self):
        self.assertSectionRule(SEAM_MAP_SECTION, r"\bone table\b", r"\brow for (each|every) part\b")

    def test_the_seam_map_names_the_five_columns_in_order(self):
        hits = [s for s in sentences(self.section(SEAM_MAP_SECTION)) if in_order(s, MAP_COLUMNS)]
        self.assertTrue(hits, "no sentence or row of ## Seam map of skills/idea/SECTIONS.md names "
                              "the columns %s in order" % (MAP_COLUMNS,))


class ABehaviourThatNoTestProves(FourSectionsCase):
    """Scenario: A behaviour that no test proves (idea-phase, requirement The seam map is one
    table)."""

    def test_a_behaviour_that_no_test_proves_is_a_row_that_says_so(self):
        self.assertSectionRule(SEAM_MAP_SECTION, r"\bbehaviou?r\b", r"\bno test\b", r"\brow\b",
                               r"\bsays so\b|" + NOT_PROVEN)


class ASmallChange(FourSectionsCase):
    """Scenario: A small change (idea-phase, requirement A small change holds none of the four
    sections)."""

    def test_a_small_change_holds_none_of_the_four_sections(self):
        self.assertSectionRule(SMALL_CHANGE_SECTION, r"\bnone of the four sections\b|"
                               r"\bno(ne)? (of )?the four sections\b")

    def test_a_small_change_has_no_design(self):
        self.assertSectionRule(SMALL_CHANGE_SECTION, r"\bno `?design\b|\bwithout a design\b")

    def test_its_seam_stands_on_the_seam_line_under_the_heading_of_each_task_section(self):
        self.assertSectionRule(SMALL_CHANGE_SECTION, r"`Seam:`", r"\btask sections?\b",
                               r"\bheading\b|\bunder\b")


class ASmallChangeThatAddsALibrary(FourSectionsCase):
    """Scenario: A small change that adds a library (idea-phase, requirement A small change holds
    none of the four sections)."""

    def test_a_change_that_adds_a_library_or_changes_a_version_is_written_with_a_design(self):
        self.assertSectionRule(SMALL_CHANGE_SECTION, r"\badds? a library\b",
                               r"\bchanges? a version\b", r"\bwith a design\b|`design\.md`")


class AChangeThatTouchesNoDoc(FourSectionsCase):
    """Scenario: A change that touches no doc (idea-phase, requirement The plan holds four lists
    for docs)."""

    def test_the_docs_section_names_the_four_lists_in_order(self):
        docs = self.section(DOCS_SECTION)
        hits = [p for p in passages(docs) if in_order(p, DOC_LISTS)]
        self.assertTrue(hits, "no passage of ## Docs of skills/idea/SECTIONS.md names %s in order"
                        % (DOC_LISTS,))

    def test_a_list_with_no_item_holds_the_word_none(self):
        self.assertSectionRule(DOCS_SECTION, r"\blist\b", r"\bno item\b|\bempty\b|\bnothing\b",
                               r"`none`")


class AChangeThatRenamesACommand(FourSectionsCase):
    """Scenario: A change that renames a command (idea-phase, requirement Each list for docs holds
    one kind of item)."""

    def test_an_item_of_retired_is_a_name_that_must_be_gone_from_the_docs(self):
        self.assertSectionRule(DOCS_SECTION, r"\bRetired\b", r"\bname\b",
                               r"\bgone\b|\bno longer\b|\bmust not\b")

    def test_an_item_of_changed_names_a_behaviour_and_the_words_to_search_for(self):
        self.assertSectionRule(DOCS_SECTION, r"\bChanged\b", r"\bbehaviou?r\b",
                               r"\bwords\b", r"\bsearch")

    def test_an_item_of_new_says_what_a_reader_must_learn_and_names_the_doc(self):
        self.assertSectionRule(DOCS_SECTION, r"\bNew\b", r"\breader\b", r"\blearn\b",
                               r"\bdoc\b")


class AChangeThatRemovesAFeatureWithAPageOfItsOwn(FourSectionsCase):
    """Scenario: A change that removes a feature with a page of its own (idea-phase, requirement
    Each list for docs holds one kind of item)."""

    def test_an_item_of_removed_is_a_doc_or_a_section_with_no_subject_left(self):
        self.assertSectionRule(DOCS_SECTION, r"\bRemoved\b", r"\bdoc\b", r"\bsection\b",
                               r"\bno subject\b|\bnothing left\b")


# ---------------------------------------------------------------------------
# idea-phase: The interface sheet is checked against the scenarios (slice S8 of
# idea-seams-and-program-design). The seam is the text of skills/idea/WRITE.md: the step that
# checks the change folder (the one that runs `openspec validate`) holds the two checks, so they
# run in the stage Checks and gate, before the step of the plan commit. The steps keep their
# numbers: the check is step 9 and the plan commit step 10.
# ---------------------------------------------------------------------------

SHEET = r"\binterface sheet\b|\bsheet\b"


class SheetCheckCase(TextCase):
    def check_step(self):
        steps = [s for s in numbered_steps(self.write()) if "Run `openspec validate" in s]
        self.assertEqual(len(steps), 1, "no single step of skills/idea/WRITE.md runs "
                                        "`openspec validate`")
        return steps[0]

    def assertStepRule(self, *patterns):
        self.assertRule(self.check_step(), "the check step of skills/idea/WRITE.md", *patterns)


class TheChecksOfTheSheetStandInTheCheckStep(SheetCheckCase):
    """Requirement The interface sheet is checked against the scenarios: in the stage Checks and
    gate, before the plan commit."""

    def test_the_check_step_names_the_interface_sheet(self):
        self.assertStepRule(r"\binterface sheet\b", r"\bscenarios?\b")

    def test_the_check_step_is_step_9_and_the_plan_commit_is_step_10(self):
        # Interface sheet of the change: the steps keep their numbers.
        self.assertTrue(re.match(r"9\. ", self.check_step()), self.check_step()[:80])
        commit = [s for s in numbered_steps(self.write()) if "That commit is the plan commit" in s]
        self.assertEqual(len(commit), 1, "no single step of skills/idea/WRITE.md makes the plan "
                                         "commit")
        self.assertTrue(re.match(r"10\. ", commit[0]), commit[0][:80])


class AScenarioThatTheInterfaceCannotShow(SheetCheckCase):
    """Scenario: A scenario that the interface cannot show (idea-phase, requirement The interface
    sheet is checked against the scenarios)."""

    def test_each_scenario_of_a_part_is_checked_through_the_block_of_that_part(self):
        self.assertStepRule(r"\b(each|every) scenario\b", r"\bpart\b", r"\bblock\b",
                            r"\bthrough\b|\bchecked\b")

    def test_where_one_cannot_the_session_adds_to_the_block_or_corrects_the_scenario(self):
        self.assertStepRule(r"\badds?\b", r"\bblock\b", r"\bcorrects?\b", r"\bscenario\b")

    def test_the_scenario_to_correct_is_one_about_the_inside(self):
        self.assertStepRule(r"\bcorrects?\b", r"\bscenario\b", r"\binside\b|\bhides?\b")


class AnErrorWithNoScenario(SheetCheckCase):
    """Scenario: An error with no scenario (idea-phase, requirement The interface sheet is checked
    against the scenarios)."""

    def test_each_error_and_each_result_on_the_sheet_has_a_scenario(self):
        self.assertStepRule(r"\b(each|every) error\b", r"\bresult\b", r"\bscenario\b", SHEET)

    def test_where_one_has_none_the_session_adds_the_scenario(self):
        self.assertStepRule(r"\b(adds?|writes?) (a|the) scenario\b",
                            r"\bnone\b|\bno scenario\b|\bmissing\b|\bwithout\b|\blacks?\b")


if __name__ == "__main__":
    unittest.main()
