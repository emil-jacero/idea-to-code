"""Text tests of the routing from a workspace, for slice S4 of the change workspace.

The seam is the text of skills/grilling/WORKSPACE.md, skills/grilling/RUN.md and the idea,
build and verify skills (with the slice-build and code-review skills that the build and verify
load), read by the text tests. No test runs a session: a live session in a plain folder is what
this seam misses.

The expected values come from the delta specs workspace-routing and run-folder of the change:
A step command started in a workspace names where the work goes, The Idea phase sorts an idea
that starts in a workspace, A run of the workspace holds the Idea phase of work of several
repos, The flow writes nothing into a workspace repo, and A run of the workspace has its run
folder; and from the block "The routing from a workspace" of the interface sheet in design.md.
The rules stand in the skills and not only in the workspace guide, because a child repo in
`agy` never reads a guide above its git root (evidence/02-agy-parent-guide/).

The contract (the writer of the skill text follows it):

- A rule stands in one sentence, or, where a test says so, in one paragraph: the lines between
  two blank lines, so a list or a table is one paragraph. A sentence ends at a full stop, at a
  question or exclamation mark, or at the end of a line (a list item or a table row is a
  sentence of its own). A test looks for one sentence or one paragraph that holds every key
  pattern of its rule, case ignored. The words are not fixed.
- A missing skills/grilling/WORKSPACE.md reads as an empty text, so each test of it fails on an
  assertion.
- The name of the file is `WORKSPACE.md`. Each of the three step commands (skills/idea,
  skills/build, skills/verify, file SKILL.md) names it before the checks of its start: its
  first place stands before the first place of "look for an old place", of the check of the
  file and of the call of the check script, and, in the idea skill, before the first git
  command (a code span that starts with `git `). The front matter is not read. One sentence
  that names `WORKSPACE.md` also names the grilling skill and a workspace.
- The run of a workspace may stand in WORKSPACE.md or in RUN.md where a test says "either
  file"; its run folder by the path rule stands in RUN.md.
- A test whose name starts with `test_guard_` holds before the change by design.
"""

import re
import unittest

from maintainer.test_idea_skill import (BUILD, IDEA, REPO_ROOT, RUN_MD, SKILLS, SLICE_BUILD,
                                        START_FILE, START_OLD, CHECK_CALL, WRITE, read,
                                        read_or_empty, sentences)

WORKSPACE_REL = "skills/grilling/WORKSPACE.md"
WORKSPACE_MD = REPO_ROOT / WORKSPACE_REL
VERIFY = SKILLS / "verify" / "SKILL.md"
CODE_REVIEW = SKILLS / "code-review" / "SKILL.md"
STEP_SKILLS = {"idea": IDEA, "build": BUILD, "verify": VERIFY}

# The store of the scenario An enhancement, an example of the kit.
STORE_KEY = r"`workspace\.openspec_store`"
# The block `workspace` of an i2c.yaml.
WS_BLOCK = r"block `workspace`|`workspace` block"
# The word workspace, not the name of the file WORKSPACE.md.
WS_WORD = r"\bworkspace\b(?!\.md)"
# Where a command runs: the root of the repo of the work.
AT_ROOT = r"\broot\b|repo of the work"
# A write of a change folder that is denied.
NO_CHANGE = (r"\bno change folder\b|writes? no change\b|never (writes|makes) (a|any) change"
             r"|(not|never) write (a|any) change folder")
# A git command, as a rule names it.
GIT_COMMAND = r"\b(any|a|the first|every|each) `?git`? (command|call|line)|\bgit commands?\b"


def paragraphs(text):
    return [p for p in re.split(r"\n\s*\n", text) if p.strip()]


def has_paragraph(text, *patterns):
    pats = [re.compile(p, re.I | re.S) for p in patterns]
    return any(all(p.search(par) for p in pats) for par in paragraphs(text))


def matching(text, *patterns, unless=None):
    """The sentences of text that hold every pattern, and not the pattern `unless`."""
    pats = [re.compile(p, re.I) for p in patterns]
    skip = re.compile(unless, re.I) if unless else None
    return [s for s in sentences(text)
            if all(p.search(s) for p in pats) and not (skip and skip.search(s))]


def body(text):
    """The text without its front matter."""
    return re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)


class RoutingCase(unittest.TestCase):
    def setUp(self):
        self.ws = read_or_empty(WORKSPACE_MD)
        self.run = read(RUN_MD)

    def assertRule(self, *patterns, text=None, where=WORKSPACE_REL, unless=None):
        text = self.ws if text is None else text
        self.assertTrue(matching(text, *patterns, unless=unless),
                        "no sentence of %s holds all of %s" % (where, patterns))

    def assertParagraph(self, *patterns, text=None, where=WORKSPACE_REL):
        text = self.ws if text is None else text
        self.assertTrue(has_paragraph(text, *patterns),
                        "no paragraph of %s holds all of %s" % (where, patterns))

    def assertRuleInEither(self, *patterns):
        self.assertTrue(matching(self.ws, *patterns) or matching(self.run, *patterns),
                        "no sentence of %s or skills/grilling/RUN.md holds all of %s"
                        % (WORKSPACE_REL, patterns))

    def assertParagraphInEither(self, *patterns):
        self.assertTrue(has_paragraph(self.ws, *patterns) or has_paragraph(self.run, *patterns),
                        "no paragraph of %s or skills/grilling/RUN.md holds all of %s"
                        % (WORKSPACE_REL, patterns))


# ---------------------------------------------------------------------------
# workspace-routing: A step command started in a workspace names where the work goes
# ---------------------------------------------------------------------------


class TestTheRulesStandInOneFileOfTheGrillingSkill(RoutingCase):
    """Requirement: A step command started in a workspace names where the work goes (the rules
    stand in one file of the grilling skill)."""

    def test_the_grilling_skill_holds_workspace_md(self):
        self.assertTrue(WORKSPACE_MD.is_file(), "%s does not exist" % WORKSPACE_REL)

    def test_the_test_of_a_workspace_is_an_i2c_yaml_with_the_block_workspace(self):
        # Done when: the test of a workspace in WORKSPACE.md. A folder is a workspace when the
        # folder the session starts in holds an i2c.yaml with the block `workspace`.
        self.assertRule(r"i2c\.yaml", WS_BLOCK, r"\bfolder\b|\bstart")

    def test_guard_no_step_skill_holds_the_store_of_the_sort(self):
        # The rules stand in one file: the step skills point at WORKSPACE.md and do not repeat
        # the sort, so none of them names the key of the store of a workspace.
        for path in (IDEA, WRITE, BUILD, VERIFY):
            self.assertNotRegex(read(path), STORE_KEY,
                                "%s repeats the store of the sort" % path.relative_to(REPO_ROOT))


class TestTheStepCommandsNameWorkspaceMdFirst(unittest.TestCase):
    """Done when: the name of WORKSPACE.md in the starts of the idea, build and verify skills,
    before the checks of their start."""

    def first(self, text, pattern):
        m = re.search(pattern, text, re.I)
        return m.start() if m else -1

    def test_each_step_command_names_workspace_md_before_the_checks_of_its_start(self):
        for command, path in STEP_SKILLS.items():
            with self.subTest(command=command):
                text = body(read(path))
                pointer = text.find("WORKSPACE.md")
                self.assertNotEqual(pointer, -1,
                                    "skills/%s/SKILL.md does not name WORKSPACE.md" % command)
                for check in (START_OLD, START_FILE, CHECK_CALL):
                    at = self.first(text, re.escape(check))
                    self.assertNotEqual(at, -1, "skills/%s/SKILL.md lacks %r" % (command, check))
                    self.assertLess(pointer, at, "in skills/%s/SKILL.md, WORKSPACE.md stands "
                                    "after %r" % (command, check))

    def test_each_step_command_names_it_for_a_workspace_in_the_grilling_skill(self):
        # The pointer says where the file is and when it holds: in a workspace.
        for command, path in STEP_SKILLS.items():
            with self.subTest(command=command):
                self.assertTrue(matching(read(path), r"WORKSPACE\.md", r"grilling", WS_WORD),
                                "no sentence of skills/%s/SKILL.md names WORKSPACE.md, the "
                                "grilling skill and a workspace" % command)

    def test_the_idea_phase_names_workspace_md_before_its_first_git_command(self):
        # Scenario A plain folder: the Idea phase names the place of the work before it runs a
        # git command (in a plain folder, no git command works).
        text = body(read(IDEA))
        pointer = text.find("WORKSPACE.md")
        git = self.first(text, r"`git ")
        self.assertNotEqual(pointer, -1, "skills/idea/SKILL.md does not name WORKSPACE.md")
        self.assertNotEqual(git, -1, "skills/idea/SKILL.md names no git command")
        self.assertLess(pointer, git,
                        "in skills/idea/SKILL.md, WORKSPACE.md stands after the first git command")


class TestTheBuildStartedInAWorkspace(RoutingCase):
    """Scenario: The build started in a workspace."""

    def test_build_and_verify_name_the_repo_that_holds_the_change(self):
        self.assertRule(r"\bbuild\b", r"\bverify\b", r"\bchange\b", r"\brepo\b")

    def test_the_place_is_named_before_the_checks_of_the_start(self):
        self.assertRule(r"\bnam", r"\bbefore\b", r"checks? of (the|its|their) start")

    def test_the_place_is_named_before_any_other_write(self):
        self.assertRule(r"\bnam", r"before any (other )?write")

    def test_the_check_script_runs_on_the_repo_of_the_work(self):
        self.assertRule(r"check script|check_config|checks of (the|its|their) start", AT_ROOT)

    def test_every_git_and_file_command_runs_in_the_repo_of_the_work(self):
        self.assertRule(r"\bgit\b", r"\bfile\b", AT_ROOT)

    def test_the_commits_are_made_from_the_root_of_that_repo(self):
        self.assertRule(r"\bcommits?\b", AT_ROOT)

    def test_the_slice_build_and_code_review_skills_point_at_workspace_md(self):
        # Task 4.3: the step that resolves the repo of the work in the slice-build skill (it
        # runs the commands and the commits of the build) and in the code-review skill points
        # at WORKSPACE.md.
        for path in (SLICE_BUILD, CODE_REVIEW):
            with self.subTest(path=str(path.relative_to(REPO_ROOT))):
                self.assertTrue("WORKSPACE.md" in read(path),
                                "%s does not name WORKSPACE.md" % path.relative_to(REPO_ROOT))


class TestAPlainFolder(RoutingCase):
    """Scenario: A plain folder (workspace-routing). The order in the idea skill is tested in
    TestTheStepCommandsNameWorkspaceMdFirst."""

    def test_the_place_is_named_before_any_git_command(self):
        self.assertRule(r"\bbefore\b", GIT_COMMAND, r"\bnam|\bplace\b|repo of the work")


class TestThePlaceIsUnclear(RoutingCase):
    """Scenario: The place is unclear."""

    UNCLEAR = r"unclear|not clear|equally|fits (two|both|several|more than one)"

    def test_an_unclear_place_gets_one_question_before_any_write(self):
        self.assertParagraph(self.UNCLEAR, r"\bone question\b", r"before any (other )?write")

    def test_the_question_names_both_repos(self):
        self.assertParagraph(self.UNCLEAR, r"\bone question\b",
                             r"\bboth\b|each (child )?(repo|place)|the two (child )?(repos|places)"
                             r"|every (child )?(repo|place) that fits")


# ---------------------------------------------------------------------------
# workspace-routing: The Idea phase sorts an idea that starts in a workspace
# ---------------------------------------------------------------------------


class TestOneChangeInOneRepo(RoutingCase):
    """Scenario: One change in one repo."""

    ONE = r"\bone change\b|\bone (child )?repo\b|\ba single (child )?repo\b"

    def test_one_change_goes_to_its_repo_with_the_repo_s_own_config(self):
        self.assertRule(self.ONE, r"own `?i2c\.yaml|own config|its config")

    def test_the_run_is_a_run_of_that_repo_with_its_run_folder(self):
        self.assertRule(r"run folder",
                        r"\b(that|the child|its|this) repo\b|\brepo's\b",
                        unless=r"run of the workspace")

    def test_the_change_folder_is_written_in_that_repo(self):
        self.assertRule(r"change folder",
                        r"\bin (that|the|its|this) (child )?repo\b|repo of the work|\bthere\b",
                        unless=NO_CHANGE)


class TestAnEnhancement(RoutingCase):
    """Scenario: An enhancement."""

    def test_an_enhancement_goes_to_the_store_of_the_key(self):
        self.assertRule(r"enhancement", STORE_KEY)

    def test_an_enhancement_is_a_major_feature_of_several_repos(self):
        self.assertRule(r"enhancement",
                        r"major feature|several (child )?repos|more than one repo|many repos")

    def test_the_session_names_the_store_of_the_key_as_the_place(self):
        # The store `platform-enhancements` of the scenario is the value of the key: the skill
        # names the store that the key names.
        self.assertRule(STORE_KEY, r"\bnam", r"\bstore\b")


class TestNoStoreNamed(RoutingCase):
    """Scenario: No store named."""

    def test_with_no_key_the_sort_names_no_store(self):
        self.assertRule(r"\b(no|without|lacks)\b.*openspec_store|names no (openspec )?store"
                        r"|openspec_store`? is (absent|missing|not set)",
                        r"\bno store\b|(not|never) (offers?|names?) (a|the|any) store")


class TestWorkOfSeveralReposGoesToARunOfTheWorkspace(RoutingCase):
    """Requirement: The Idea phase sorts an idea that starts in a workspace (work of several
    repos that is no enhancement becomes one run of the workspace)."""

    def test_work_of_several_repos_that_is_no_enhancement_is_a_run_of_the_workspace(self):
        self.assertRule(r"\brepos\b",
                        r"\bno enhancement\b|not an enhancement|is not an? enhancement",
                        r"run of the workspace")


# ---------------------------------------------------------------------------
# workspace-routing: A run of the workspace holds the Idea phase of work of several repos
# ---------------------------------------------------------------------------


class TestWorkOfTwoRepos(RoutingCase):
    """Scenario: Work of two repos."""

    def test_the_run_of_the_workspace_has_its_own_run_folder_ledger_and_thread(self):
        # Either file.
        self.assertParagraphInEither(r"run of the workspace", r"run folder",
                                     r"ledger|questions\.yaml", r"\bthread\b")

    def test_the_grill_asks_only_what_spans_the_repos(self):
        self.assertRule(r"\bgrill", r"\bonly\b", r"\bintent\b", r"\border\b", r"\bbetween\b")

    def test_the_run_writes_no_change_folder(self):
        self.assertRule(NO_CHANGE)

    def test_the_run_writes_no_file_of_a_repo(self):
        self.assertRule(r"no (other )?file (of|in|into) (a|any|the) (child )?repo"
                        r"|nothing (in|into) (a|any|the) (child )?repo|no file of a repo"
                        r"|no repo file")

    def test_the_run_ends_with_one_idea_line_for_each_repo_in_merge_order(self):
        self.assertRule(r"merge order", r"\blines?\b", r"\bidea\b", r"\brepos?\b")

    def test_each_line_starts_the_idea_phase_of_one_change_in_its_repo(self):
        self.assertRule(r"\blines?\b", r"idea phase|idea-to-code:idea", r"\brepo\b",
                        r"\bstarts?\b")


class TestTheReposRunOneAtATime(RoutingCase):
    """Scenario: The repos run one at a time."""

    def test_one_run_of_a_repo_at_a_time(self):
        self.assertRule(r"\bat a time\b|\bone by one\b", r"\brun|\brepo")

    def test_the_first_line_is_named_as_the_next_run(self):
        self.assertRule(r"\bfirst\b", r"\blines?\b", r"\bnext\b")

    def test_no_run_of_the_next_repo_before_the_change_before_it_has_ended(self):
        self.assertRule(r"\b(second|next|later)\b", r"\bend(ed|s)?\b|\bmerged?\b|\bdone\b",
                        r"\bbefore\b|\bafter\b|\buntil\b|\bonly when\b", r"\bchange\b")


# ---------------------------------------------------------------------------
# workspace-routing: The flow writes nothing into a workspace repo
# ---------------------------------------------------------------------------


class TestTheFlowWritesNothingIntoAWorkspace(RoutingCase):
    """Requirement: The flow writes nothing into a workspace repo."""

    def test_a_workspace_stores_no_term_and_no_decision(self):
        self.assertRule(r"\bno term\b", r"\bno decision\b")

    def test_no_skill_of_a_run_writes_or_commits_into_a_workspace(self):
        self.assertRule(WS_WORD, r"\b(writes?|commits?)\b",
                        r"\bno skill\b|\bnothing\b|\bno file\b|\bnever\b")

    def test_the_run_folder_of_a_run_of_the_workspace_stands_outside_it(self):
        self.assertRule(r"run folder", r"\boutside\b")

    def test_setup_is_the_only_writer_of_the_files_of_a_workspace(self):
        self.assertRule(r"\bsetup\b", r"\bonly\b|\balone\b|\bsole\b", r"\bwrit")

    def test_the_owner_commits_the_files_of_a_workspace(self):
        self.assertRule(r"\bowner\b", r"\bcommits?\b", r"\bworkspace\b(?!\.md)|\bsetup\b|\bthem\b")


class TestATermSettledInARunOfTheWorkspace(RoutingCase):
    """Scenario: A term settled in a run of the workspace."""

    def test_the_term_is_named_for_the_glossary_of_each_repo_that_uses_it(self):
        self.assertRule(r"\bterm\b", r"glossary",
                        r"\beach (child )?repo\b|\bevery (child )?repo\b|repos? that uses?")


# ---------------------------------------------------------------------------
# run-folder: A run of the workspace has its run folder
# ---------------------------------------------------------------------------


class TestTheRunFolderOfAWorkspaceInAPlainFolder(RoutingCase):
    """Scenario: A plain folder (run-folder). Done when: the run folder of a workspace in
    RUN.md."""

    WHERE = "skills/grilling/RUN.md"
    PROJECT = r"<project>|\bproject\b|`[MP]`"

    def test_the_project_is_the_path_of_the_workspace_folder(self):
        self.assertRule(r"workspace folder|folder of the workspace|path of the workspace",
                        self.PROJECT, text=self.run, where=self.WHERE)

    def test_the_rule_holds_also_with_no_git(self):
        self.assertRule(r"\bworkspace\b",
                        r"\bno git\b|not a git|plain folder|without (a )?git|no `\.git`",
                        self.PROJECT + r"|run folder|\bpath\b", text=self.run, where=self.WHERE)

    def test_the_run_folder_holds_run_yaml_and_the_ledger(self):
        self.assertParagraph(r"\bworkspace\b", r"run\.yaml", r"ledger|questions\.yaml",
                             text=self.run, where=self.WHERE)


class TestTheRunOfTheWorkspaceEnds(RoutingCase):
    """Scenario: The run ends (run-folder)."""

    def test_its_ledger_stays_in_the_run_folder_with_no_change_folder(self):
        self.assertParagraph(r"\bworkspace\b", r"ledger|questions\.yaml",
                             r"\bstays?\b|\bremains?\b|\bkeeps?\b|(not|never) mov|no move",
                             r"run folder", NO_CHANGE, text=self.run,
                             where="skills/grilling/RUN.md")


class TestTheThreadOfARunOfTheWorkspace(RoutingCase):
    """Requirement: A run of the workspace has its run folder (its thread name)."""

    def test_the_thread_is_named_workspace_slash_name(self):
        self.assertRuleInEither(r"\bthread\b", r"<workspace>/<name>")

    def test_workspace_is_the_folder_name_of_the_workspace(self):
        self.assertParagraphInEither(r"<workspace>", r"folder name")


# ---------------------------------------------------------------------------
# workspace-routing: A run of the workspace writes a tracking item when the workspace names a
# tracker (change tracking-item, slice S2)
#
# The expected values come from the delta spec workspace-routing of the change tracking-item and
# from the block "The routing from a workspace" of its interface sheet: with `workspace.tracker`,
# the list of repos to the owner, the item written by Write an item of `ITEM.md` only after the
# owner approves the list, and idea lines of the form `<repo>: <idea> · Part of <item URL>`; with
# no `workspace.tracker`, the ending of today. The test of the ending of today with the repos in
# merge order is test_the_run_ends_with_one_idea_line_for_each_repo_in_merge_order above.
# ---------------------------------------------------------------------------

GUIDE_REL = "examples/workspace-guide.md"
GUIDE = REPO_ROOT / GUIDE_REL
TRACKER_KEY = r"`workspace\.tracker`"
ITEM = r"tracking item|\bthe item\b|\ban item\b|\bone item\b"
NO_TRACKER = (r"\b(no|without)\b `workspace\.tracker`|`workspace\.tracker`(`)? is (absent|missing|not"
              r" set)|names no `workspace\.tracker`|names no tracker")
NO_ITEM = (r"\bno (tracking )?item\b|writes? no (tracking )?item|(not|never) (write|writes) (a|an|any)"
           r" (tracking )?item")


class TestAWorkspaceWithATracker(RoutingCase):
    """Scenario: A workspace with a tracker."""

    def test_with_the_tracker_the_run_writes_one_tracking_item(self):
        # A paragraph: the key, the list to the owner and the write may stand in several
        # sentences of one paragraph.
        # Fails when: no paragraph of WORKSPACE.md names `workspace.tracker` and the write of one
        # tracking item.
        self.assertParagraph(TRACKER_KEY, r"\bone tracking item\b", r"\bwrit")

    def test_the_item_goes_to_the_place_of_the_tracker(self):
        # Fails when: no sentence names the item and the place of the tracker.
        self.assertRule(ITEM, r"\bplace\b", r"\btracker\b")

    def test_the_item_is_written_by_write_an_item_of_item_md(self):
        # Interface sheet: the item written by Write an item of `ITEM.md`.
        # Fails when: no sentence of WORKSPACE.md names `ITEM.md` and the write of an item.
        self.assertRule(r"ITEM\.md", r"write an item|\bwrit", ITEM + r"|tracking")

    def test_the_run_shows_the_owner_the_list_of_repos_in_merge_order(self):
        # Fails when: no sentence says the owner gets the list of repos in merge order.
        self.assertRule(r"\bowner\b", r"\blist\b", r"merge order",
                        r"\bshow|\bpresent|\bputs?\b|\bgives?\b|\bsends?\b|\basks?\b")

    def test_each_idea_line_ends_with_part_of_the_item(self):
        # Fails when: no sentence says that each idea line ends with `Part of` and the item.
        self.assertRule(r"idea lines?", r"\bends?\b|\blast\b", r"Part of")

    def test_the_idea_line_has_the_form_with_part_of_the_item_url(self):
        # Interface sheet: idea lines of the form `<repo>: <idea> · Part of <item URL>`.
        # Fails when: WORKSPACE.md gives no idea line that ends with `Part of <item URL>`.
        self.assertTrue(re.search(r"<repo>: <idea>[^\n`]*Part of <item URL>", self.ws),
                        "%s gives no idea line `<repo>: <idea> · Part of <item URL>`"
                        % WORKSPACE_REL)


class TestNoApprovalOfTheList(RoutingCase):
    """Scenario: No approval of the list. The session writes no tracking item before the owner
    approves the list of repos."""

    def test_the_item_is_written_only_after_the_owner_approves_the_list(self):
        # Fails when: no sentence ties the write of the item to the owner's approval of the list,
        # with only after, once, until or not before.
        self.assertRule(ITEM, r"\bowner\b", r"approv", r"\blist\b",
                        r"\bonly (after|when|once)\b|\buntil\b|\bnot before\b|\bnever before\b"
                        r"|\bno (tracking )?item before\b")


class TestAWorkspaceWithNoTracker(RoutingCase):
    """Scenario: A workspace with no tracker. The run ends with the idea lines in the thread and
    writes no item."""

    def test_with_no_tracker_the_run_writes_no_item(self):
        # Fails when: no sentence says that with no `workspace.tracker` the run writes no item.
        self.assertRule(NO_TRACKER, NO_ITEM)

    def test_with_no_tracker_the_run_ends_with_the_idea_lines_in_the_thread(self):
        # Fails when: no paragraph names no `workspace.tracker`, the idea lines and the thread.
        self.assertParagraph(NO_TRACKER, r"idea lines?", r"\bthread\b")


class TestTheWorkspaceGuideNamesTheTrackingItem(RoutingCase):
    """Task 2.5 and the interface sheet: the third place of the work in
    examples/workspace-guide.md names the tracking item."""

    def test_the_third_place_names_the_tracking_item(self):
        # Fails when: no sentence of the guide names the run of the workspace and the tracking
        # item.
        self.assertRule(r"run of the workspace", r"tracking item", text=read_or_empty(GUIDE),
                        where=GUIDE_REL)


if __name__ == "__main__":
    unittest.main()
