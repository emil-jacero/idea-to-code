"""Text tests of setup in a workspace, for slice S3 of the change workspace.

The seam is the text of skills/setup/SKILL.md and of examples/workspace-guide.md, the file of
the plugin that setup fills and writes into the guide of a workspace. No test runs a session.
One guard test runs the check script on a workspace file of the form that setup writes.

The expected values come from the delta spec setup-command of the change: Setup names the kind
of a folder first, Setup asks the kind of a repo with a workspace file, Setup asks three
choices in a workspace, Setup writes only the files of a workspace, Setup names the child repos
that are not set up, Setup converts a folder of the wrong kind, Setup leaves a workspace that is
set up, Setup leaves a section of the owner in the guide of a workspace, and Setup recommends
the store of the workspace in a repo below; and from the block "The setup skill" of the
interface sheet in design.md. The fix round after verify pass 1 added the requirement on a repo
with a workspace file (the owner's answer on W1) and the two requirements that keep what setup
does in a workspace that is set up and with a section of the owner (U1 and U2). The fix round
after verify pass 2 made the rule of the block `workspace` name its exception (lead 1) and added
the scenario A repo with a workspace file that is set up (lead 2). The fix round after verify
pass 3 removed that scenario again (O3): such a folder gets the question on its kind too.

Slice S3 of the change tracking-item moved the requirement Setup asks three choices in a
workspace to Setup asks four choices in a workspace (the fourth on `workspace.tracker`), and
added the requirement Setup recommends the tracker of the workspace in a repo below, from the
delta spec setup-command of that change and the block "The setup skill" of its interface sheet.
The reader column of `workspace.tracker` in skills/setup/CONFIG.md names the question of setup
in a repo below, as the row of `workspace.openspec_store` does.

The contract (the writer of the skill follows it):

- A rule stands in one sentence, or, where a test says so, in one line (one bullet of a list)
  or in one paragraph: the lines between two blank lines, so a list is one paragraph. A sentence ends at a full stop, at a question or
  exclamation mark, or at the end of a line. A test looks for one sentence or one paragraph
  that holds every key pattern of its rule, case ignored. The words are not fixed.
- The kind of the folder stands before the first numbered step of `## The steps`.
- The guide template holds the two sections that setup writes, each from its `## ` heading up
  to the next `## ` heading or the end of the file; text above the first `## ` heading is no
  part of a section. One section is `## Workspace`; the other is the section on shared terms
  and decisions, under a heading that the writer picks. Their order is free.
- A test whose name starts with `test_guard_` holds before the change by design.
- The question of a workspace on `workspace.tracker` stands in one line (one bullet of the list
  of the questions), which may hold more than one sentence. The questions of a workspace stand
  in the section The path of a workspace, and the questions of a repo in the section The steps.
"""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from maintainer.test_inbox_skill import has_sentence, read, section, sentences

REPO_ROOT = Path(__file__).resolve().parent.parent
SETUP_SKILL = REPO_ROOT / "skills" / "setup" / "SKILL.md"
CHECK_CONFIG = REPO_ROOT / "skills" / "setup" / "check_config.py"
CONFIG = REPO_ROOT / "skills" / "setup" / "CONFIG.md"
GUIDE_REL = "examples/workspace-guide.md"
GUIDE = REPO_ROOT / GUIDE_REL

# The store of the scenarios A workspace with a store and A repo below a workspace with a store.
STORE = "platform-enhancements"

# The four keys of the questions of a workspace, in the order of the requirement Setup asks
# four choices in a workspace.
WORKSPACE_KEYS = ("global.plannotator", "global.autonomy", "workspace.openspec_store",
                  "workspace.tracker")

# A table row of Markdown, and its separator row.
TABLE_LINE = re.compile(r"^\s*\|.*\|\s*$")
SEPARATOR = re.compile(r"^\s*\|(\s*:?-{3,}:?\s*\|)+\s*$")


def paragraphs(text):
    return [p for p in re.split(r"\n\s*\n", text) if p.strip()]


def has_paragraph(text, *patterns):
    pats = [re.compile(p, re.I | re.S) for p in patterns]
    return any(all(p.search(par) for p in pats) for par in paragraphs(text))


def has_line(text, *patterns):
    pats = [re.compile(p, re.I) for p in patterns]
    return any(all(p.search(line) for p in pats) for line in text.splitlines())


def first_step_at(text):
    """The offset of the first numbered step of `## The steps` (len(text) when missing)."""
    m = re.search(r"^1\. ", text, re.M)
    return m.start() if m else len(text)


def guide_sections(text):
    """The `## ` sections of the guide template: a list of (heading line, body)."""
    parts = re.split(r"^(## .*)$", text, flags=re.M)
    return [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


class SetupSkillCase(unittest.TestCase):
    def setUp(self):
        self.text = read(SETUP_SKILL)
        self.end = section(self.text, "The end")

    def assertRule(self, *patterns, text=None, where="skills/setup/SKILL.md"):
        self.assertTrue(has_sentence(self.text if text is None else text, *patterns),
                        "no sentence of %s holds all of %s" % (where, patterns))

    def assertParagraph(self, *patterns):
        self.assertTrue(has_paragraph(self.text, *patterns),
                        "no paragraph of skills/setup/SKILL.md holds all of %s" % (patterns,))


class TestSetupNamesTheKindOfAFolderFirst(SetupSkillCase):
    """Requirement: Setup names the kind of a folder first."""

    KIND = (r"\bkind\b", r"\bfolder\b")

    def kind_sentences(self):
        pats = [re.compile(p, re.I) for p in self.KIND]
        return [s for s in sentences(self.text) if all(p.search(s) for p in pats)]

    def test_the_kind_comes_before_any_other_question_and_any_write(self):
        # The requirement: setup names the kind before any other question and any write.
        self.assertRule(r"\bkind\b", r"\bbefore\b", r"question", r"\bwrite")

    def test_the_kind_stands_before_the_first_step(self):
        # Done when of S3: the text tests find the kind of a folder before the first question.
        # The first question of the steps is in step 1 (the harnesses), so the kind stands
        # above step 1.
        found = self.kind_sentences()
        self.assertTrue(found, "no sentence of skills/setup/SKILL.md names the kind of a folder")
        self.assertLess(self.text.index(found[0]), first_step_at(self.text),
                        "the kind of a folder stands after the first step:\n%s" % found[0])

    def test_a_folder_with_the_block_workspace_is_a_workspace_with_no_question(self):
        # The requirement: a folder whose i2c.yaml holds the block `workspace` is a workspace,
        # with no question, except as the next requirement (Setup asks the kind of a repo with
        # a workspace file) says. So each sentence of that rule holds a word of exception and
        # names that exception, a git repo with no child git repo, or points at the next
        # requirement by name or as the next rule. A vague exception ("except as needed",
        # "but see below") does not count (lead 1 of verify pass 2).
        pats = [re.compile(p, re.I) for p in
                (r"block `workspace`|`workspace` block", r"\b(is|as) a workspace\b",
                 r"no question")]
        rule = [s for s in sentences(self.text) if all(p.search(s) for p in pats)]
        self.assertTrue(rule, "no sentence of skills/setup/SKILL.md says that a folder with the "
                        "block `workspace` is a workspace with no question")
        exception = re.compile(r"\bexcept\b|\bunless\b|\bbut\b|\bother than\b|\bapart from\b",
                               re.I)
        names_it = re.compile(r"\bgit repo\b[^.]*?\b(with no|without( a| any)?|no) child\b", re.I)
        points_at_it = re.compile(
            r"\bnext (requirement|rule|bullet|item|case|line)\b"
            r"|\bkind of a repo with a workspace file\b", re.I)
        plain = [s for s in rule
                 if not (exception.search(s) and (names_it.search(s) or points_at_it.search(s)))]
        self.assertEqual(plain, [], "a sentence makes every folder with the block `workspace` a "
                         "workspace with no question, and does not name the exception of a git "
                         "repo with no child git repo, nor point at the next rule:\n%s"
                         % "\n".join(plain))

    def test_a_plain_folder_of_repos_gets_one_question_that_confirms_the_workspace(self):
        # Scenario A plain folder of repos: setup asks one question that confirms the kind
        # workspace.
        self.assertRule(r"\bno git repo\b|\bnot a git repo\b", r"\bchild\b", r"\bconfirm",
                        r"\bworkspace\b")

    def test_a_plain_folder_of_repos_goes_on_as_a_workspace_on_a_yes(self):
        # Scenario A plain folder of repos: on a yes it goes on as a workspace, and no sentence
        # stops at a folder that is no git repo while it holds child repos.
        self.assertRule(r"\byes\b", r"\bworkspace\b", r"\bgo(es)? on\b|\bpath of a workspace\b")
        stops = [s for s in sentences(self.text)
                 if re.search(r"(?i)\bno git repo\b|\bnot a git repo\b", s)
                 and re.search(r"(?i)\bstop", s)
                 and not re.search(r"(?i)\bchild\b|\bother folder\b", s)]
        self.assertEqual(stops, [], "a sentence stops at each folder that is no git repo:\n%s"
                         % "\n".join(stops))

    def test_a_git_repo_with_child_repos_asks_workspace_or_repo(self):
        # Scenario A git repo with child repos: setup asks one question, workspace or repo,
        # before any write (the write: test_the_kind_comes_before_any_other_question...).
        self.assertRule(r"\bgit repo\b", r"\bchild\b", r"one question",
                        r"workspace or (a )?repo|repo or (a )?workspace")

    def test_a_plain_repo_is_a_repo_with_no_question(self):
        # Scenario A plain repo: setup asks no question on the kind, and goes on as a repo.
        self.assertRule(r"\bother git repo\b|\bno child\b", r"\bis a repo\b|\bas a repo\b",
                        r"no question")

    def test_any_other_folder_stops_setup(self):
        # The requirement: any other folder stops setup.
        self.assertRule(r"\bother folder\b", r"\bstop")


class TestSetupAsksTheKindOfARepoWithAWorkspaceFile(SetupSkillCase):
    """Requirement: Setup asks the kind of a repo with a workspace file (W1 of verify pass 1)."""

    QUESTION = (r"block `workspace`|`workspace` block|\bworkspace file\b", r"\bgit repo\b",
                r"\bno child\b|\bwithout (a |any )?child\b|\bnot? (any )?child\b",
                r"\bone question\b|\basks?\b",
                r"workspace or (a )?repo|repo or (a )?workspace")

    # The paragraph of the conversion on the answer repo: the trial run, the whole list, one
    # yes, and the run with `--yes` only after that yes.
    CONVERSION = (r"--kind repo", r"--dry-run", r"\bwhole list\b|\beach item\b|\bevery item\b",
                  r"\bone yes\b", r"--yes\b", r"\bonly after\b|\bafter (the|that|one|a) yes\b",
                  r"\bon (the answer )?repo\b|\banswers? repo\b|\bsays\b[^.]*\brepo\b")

    def test_a_repo_with_a_workspace_file_asks_workspace_or_repo(self):
        # Scenario A repo with a workspace file: a git repo with no child git repo, whose
        # i2c.yaml holds the block `workspace`, gets one question, workspace or repo.
        self.assertRule(*self.QUESTION)

    def test_the_question_stands_with_the_kind_before_any_write(self):
        # Scenario A repo with a workspace file: the question comes before any write. The kind
        # of the folder is named before any other question and any write, above the first
        # step, so the question stands there.
        pats = [re.compile(p, re.I) for p in self.QUESTION]
        found = [s for s in sentences(self.text) if all(p.search(s) for p in pats)]
        self.assertTrue(found, "no sentence asks the kind of a git repo with no child repo and "
                        "a workspace file")
        self.assertLess(self.text.index(found[0]), first_step_at(self.text),
                        "the question on the kind of a repo with a workspace file stands after "
                        "the first step:\n%s" % found[0])

    def test_on_repo_the_trial_run_the_whole_list_one_yes_then_the_run(self):
        # Scenario A repo set up as a workspace: on repo, setup runs the program with
        # `--kind repo --dry-run`, shows the whole list, asks one yes, and only after the yes
        # runs it with `--yes`.
        self.assertParagraph(*self.CONVERSION)

    def test_on_repo_the_trial_run_comes_before_the_run_with_yes(self):
        # Scenario A repo set up as a workspace: the trial run first, the run with `--yes` last.
        pats = [re.compile(p, re.I | re.S) for p in self.CONVERSION]
        found = [par for par in paragraphs(self.text) if all(p.search(par) for p in pats)]
        self.assertTrue(found, "no paragraph of skills/setup/SKILL.md holds the conversion "
                        "with `--kind repo` on the answer repo")
        par = found[0]
        self.assertLess(par.index("--dry-run"), re.search(r"--yes\b", par).start(),
                        "the run with `--yes` comes before the trial run:\n%s" % par)

    # A line of the section The kind of the folder on a git repo with no child git repo and a
    # workspace file. The unit is one line: a bullet of the list there, which may hold more
    # than one sentence.
    CASE = (r"block `workspace`|`workspace` block|\bworkspace file\b", r"\bgit repo\b",
            r"\bno child\b|\bwithout (a |any )?child\b|\bnot? (any )?child\b")

    # A sentence that exempts a folder of the case that is set up from the question: an
    # `unless` on set up, a set-up folder with no question (but not "set up or not" or "also
    # when it is set up"), or a stop with no change of a file before the answer workspace.
    UNLESS_SET_UP = re.compile(r"\bunless\b[^.]*\bset up\b|\bexcept\b[^.]*\bset up\b", re.I)
    SET_UP = re.compile(r"\bset up\b|`## Workspace`", re.I)
    NO_QUESTION = re.compile(r"\bno question\b|\bnot? ask|\bwithout (a |any )?question\b",
                             re.I)
    SET_UP_OR_NOT = re.compile(r"\bset up or not\b|\b(also|even) (when|if)\b[^.]*\bset up\b",
                               re.I)
    STOPS = (re.compile(r"\bchanges? no file\b|\bno file (of the folder )?changes\b", re.I),
             re.compile(r"\bstops?\b", re.I))
    ON_WORKSPACE = re.compile(r"\bon (the answer )?workspace\b|\banswers? workspace\b", re.I)

    def exempts(self, sentence):
        if not self.SET_UP_OR_NOT.search(sentence) and (
                self.UNLESS_SET_UP.search(sentence)
                or (self.SET_UP.search(sentence) and self.NO_QUESTION.search(sentence))):
            return True
        return (all(p.search(sentence) for p in self.STOPS)
                and not self.ON_WORKSPACE.search(sentence))

    def test_a_repo_with_a_workspace_file_that_is_set_up_gets_the_question_too(self):
        # Scenario A repo with a workspace file (set up or not): the requirement asks the
        # question "also when it is set up" (O3 of verify pass 3 undid the skip of fix round 2),
        # so no line of the section The kind of the folder on a git repo with no child git repo
        # and a workspace file exempts such a folder that is set up from the question: none
        # says that it gets no question, or that it changes no file and stops before the
        # question.
        kind = section(self.text, "The kind of the folder")
        self.assertTrue(kind, "skills/setup/SKILL.md holds no section The kind of the folder")
        pats = [re.compile(p, re.I) for p in self.CASE]
        lines = [line for line in kind.splitlines() if all(p.search(line) for p in pats)]
        self.assertTrue(lines, "no line of the section The kind of the folder names a git repo "
                        "with no child git repo and a workspace file")
        exempt = [s for line in lines for s in sentences(line) if self.exempts(s)]
        self.assertEqual(exempt, [], "a line of the section The kind of the folder exempts a "
                         "git repo with no child git repo and a workspace file that is set up "
                         "from the question on its kind")


class TestSetupAsksFourChoicesInAWorkspace(SetupSkillCase):
    """Requirement: Setup asks four choices in a workspace (it replaced Setup asks three
    choices in a workspace in the change tracking-item)."""

    def setUp(self):
        super().setUp()
        self.path = section(self.text, "The path of a workspace")

    def assertLine(self, *patterns):
        self.assertTrue(has_line(self.path, *patterns),
                        "no line of the section The path of a workspace of "
                        "skills/setup/SKILL.md holds all of %s" % (patterns,))

    def questions_paragraph(self):
        pats = [re.compile(r"`%s`" % re.escape(key)) for key in WORKSPACE_KEYS]
        found = [par for par in paragraphs(self.path) if all(p.search(par) for p in pats)]
        self.assertTrue(found, "no paragraph of the section The path of a workspace names the "
                        "four keys %s" % (WORKSPACE_KEYS,))
        return found[0]

    def test_a_workspace_asks_the_switch_the_autonomy_the_store_and_the_tracker(self):
        # Scenario: The questions of a workspace
        # Fails when: no paragraph of the path of a workspace says that setup asks four
        # questions there and names `global.plannotator`, `global.autonomy`,
        # `workspace.openspec_store` and `workspace.tracker`
        # The rule and its list may stand in one paragraph.
        self.assertParagraph(r"\bworkspace\b", r"\bfour\b", r"`global\.plannotator`",
                             r"`global\.autonomy`", r"`workspace\.openspec_store`",
                             r"`workspace\.tracker`")
        self.questions_paragraph()

    def test_no_sentence_of_the_path_of_a_workspace_still_counts_three_questions(self):
        # Scenario: The questions of a workspace
        # Fails when: a sentence of the section The path of a workspace still says that a
        # workspace gets three questions, the count of before the change tracking-item
        old = [s for s in sentences(self.path)
               if re.search(r"(?i)\bthree (questions|choices)\b", s)]
        self.assertEqual(old, [], "a sentence of The path of a workspace still counts three "
                         "questions:\n%s" % "\n".join(old))

    def test_the_fourth_question_is_the_tracker(self):
        # Done when of slice S3: the fourth question of a workspace is on the tracker
        # Fails when: the question on `workspace.tracker` does not come after the questions on
        # `global.plannotator`, `global.autonomy` and `workspace.openspec_store`, and no
        # sentence names it the fourth
        if has_sentence(self.path, r"\bfourth\b", r"`workspace\.tracker`|\btracker\b"):
            return
        par = self.questions_paragraph()
        at = [par.index("`%s`" % key) for key in WORKSPACE_KEYS]
        self.assertEqual(at, sorted(at), "the four keys of a workspace stand in another order "
                         "than %s:\n%s" % (WORKSPACE_KEYS, par))

    def test_the_tracker_asks_the_repo_of_the_issues(self):
        # Scenario: The questions of a workspace
        # Fails when: no line of the path of a workspace asks `workspace.tracker` as the repo
        # of the issues on the git host, given as `owner/repo`
        self.assertLine(r"`workspace\.tracker`", r"\bissues\b",
                        r"\bowner/repo\b|\bgit host\b")

    def test_none_on_the_tracker_writes_no_key(self):
        # Scenario: No tracker
        # Fails when: the line of the question on `workspace.tracker` does not offer none, or
        # does not say that none writes no key, so the workspace file would hold a
        # `workspace.tracker` on the answer none
        self.assertLine(r"`workspace\.tracker`", r"\bnone\b",
                        r"\bno key\b|\bwrites? no\b|\bno `workspace\.tracker`")

    def test_the_tracker_recommends_the_one_place_of_the_child_repos(self):
        # Scenario: The child repos name one tracker
        # Fails when: the line of the question on `workspace.tracker` does not recommend the
        # place that the `repo.tracker` of the child repos names when they all name one place
        # (two child repos with `repo.tracker.place: example-org/.github` recommend
        # `example-org/.github`)
        self.assertLine(r"`workspace\.tracker`", r"\brecommend", r"`repo\.tracker",
                        r"\bchild (git )?repos?\b",
                        r"\ball\b|\bevery\b|\beach\b|\bboth\b",
                        r"\bone place\b|\bsame place\b|\bone tracker\b|\bsame tracker\b")

    def test_the_tracker_recommends_none_when_the_child_repos_differ(self):
        # The block "The setup skill" of the interface sheet: else none.
        # Fails when: the line of the question on `workspace.tracker` does not say that it
        # recommends none when the child repos do not all name one place
        self.assertLine(r"`workspace\.tracker`", r"\brecommend",
                        r"\belse\b|\botherwise\b|\bnot all\b|\bdiffer|\bno one place\b"
                        r"|\bmore than one place\b",
                        r"\bnone\b")

    def test_the_store_offers_none_and_recommends_a_child_store(self):
        # The requirement: the OpenSpec store offers none and recommends a child folder that is
        # an OpenSpec store when it finds one.
        # Fails when: no paragraph names `workspace.openspec_store` with none and a recommended
        # child folder
        self.assertParagraph(r"`workspace\.openspec_store`", r"\bnone\b", r"\brecommend",
                             r"\bchild (folder|repo)\b")

    def test_a_workspace_asks_no_choice_of_a_repo(self):
        # Scenario The questions of a workspace: no question on a gate, a command, a rule or a
        # place of a repo.
        # Fails when: no sentence says that a workspace gets no other question and no choice
        # of a repo
        self.assertRule(r"\bworkspace\b", r"\bno (other )?(question|choice)",
                        r"\bof a repo\b|\bgate")


class TestSetupWritesOnlyTheFilesOfAWorkspace(SetupSkillCase):
    """Requirement: Setup writes only the files of a workspace."""

    def test_a_workspace_writes_the_four_files(self):
        # The requirement: i2c.yaml, the two sections of the guide into AGENTS.md from the
        # example file, the line @AGENTS.md into CLAUDE.md, and the plugin into
        # .claude/settings.json. The list may stand in one paragraph.
        self.assertParagraph(r"\bworkspace\b", r"`i2c\.yaml`", re.escape(GUIDE_REL),
                             r"`AGENTS\.md`", r"`@AGENTS\.md`", r"`CLAUDE\.md`",
                             r"`\.claude/settings\.json`")

    def test_the_workspace_file_holds_version_global_and_workspace(self):
        # The requirement: setup writes i2c.yaml with `version`, `global` and `workspace`.
        self.assertRule(r"`i2c\.yaml`", r"`version", r"`global`", r"`workspace`")

    def test_a_workspace_writes_no_file_of_a_repo(self):
        # The requirement: no block `repo`, no openspec/ folder, no generated skill, no build
        # line and no verify line.
        self.assertRule(r"\bwrites? no\b|\bno block\b|\bdoes not write\b", r"`repo`",
                        r"`openspec/`", r"generated (OpenSpec )?skill", r"build line",
                        r"verify line")

    def test_the_answer_on_the_store_writes_the_key_of_the_workspace(self):
        # Scenario A workspace with a store: i2c.yaml holds
        # `workspace.openspec_store: platform-enhancements`.
        self.assertRule(r"`workspace\.openspec_store", r"\bwrites?\b|\banswer\b")

    def test_the_answer_on_the_tracker_writes_the_tracker_of_the_workspace(self):
        # Scenario: A workspace with a tracker
        # Fails when: no sentence of the path of a workspace says that the answer on the
        # tracker writes `workspace.tracker` with `kind: issues` and the answer as its `place`
        # (the answer `example-org/.github` writes `place: example-org/.github`)
        # The run of the check script on such a file is the test
        # test_a_workspace_with_a_tracker_passes of maintainer/test_check_config.py (slice S1).
        self.assertRule(r"`workspace\.tracker`", r"\bwrites?\b|\banswer\b",
                        r"`kind: issues`|`kind`[^.]*`issues`",
                        r"`place(: [^`]*)?`|`workspace\.tracker\.place`",
                        text=section(self.text, "The path of a workspace"),
                        where="the section The path of a workspace of skills/setup/SKILL.md")

    def test_the_check_script_passes_on_a_workspace_file_with_a_store(self):
        # Scenario: A workspace with a store
        # Fails when: the check script refuses a workspace file of version 6 that names its
        # store, in the form that setup writes
        # Slice S1 of the change workspace gave the check script the key; the file is of the
        # form that setup writes, at the current version, 6 since the change tracking-item. The
        # test was a guard of the change workspace; with version 6 it waits for the check script
        # of version 6, so its name does not start with `test_guard_`.
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "i2c.yaml").write_text(
                "version: 6\n\nglobal:\n  plannotator: on\n  autonomy: step\n\nworkspace:\n"
                "  openspec_store: %s\n" % STORE, encoding="utf-8")
            res = subprocess.run([sys.executable, str(CHECK_CONFIG), "--root", tmp],
                                 capture_output=True, text=True, cwd=REPO_ROOT)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_setup_fills_the_table_with_the_child_repos(self):
        # Scenario The guide of a workspace: AGENTS.md holds `## Workspace` with a table of the
        # child repos, which setup fills.
        self.assertRule(r"\btable\b|\brows?\b", r"\bchild (git )?repos?\b|\beach (child )?repo\b")


class TestTheGuideOfAWorkspace(unittest.TestCase):
    """Scenario The guide of a workspace: the template that setup writes into AGENTS.md."""

    def setUp(self):
        self.assertTrue(GUIDE.is_file(), "%s does not exist" % GUIDE_REL)
        self.sections = guide_sections(read(GUIDE))

    def test_the_guide_holds_two_sections(self):
        self.assertEqual(len(self.sections), 2,
                         "%s holds the headings %s" % (GUIDE_REL, [h for h, _ in self.sections]))

    def test_the_section_workspace_holds_a_table_of_the_repos(self):
        bodies = [body for heading, body in self.sections if heading == "## Workspace"]
        self.assertEqual(len(bodies), 1, "%s holds no section `## Workspace`" % GUIDE_REL)
        lines = bodies[0].splitlines()
        table = [n for n, line in enumerate(lines) if TABLE_LINE.match(line)]
        self.assertTrue(table, "the section `## Workspace` holds no table")
        self.assertTrue(len(table) >= 2 and SEPARATOR.match(lines[table[1]]),
                        "the table of `## Workspace` has no separator row under its header")

    def test_the_other_section_says_the_workspace_stores_no_term_and_no_decision(self):
        others = [(heading, body) for heading, body in self.sections
                  if heading != "## Workspace"]
        self.assertEqual(len(others), 1, "%s holds the headings %s"
                         % (GUIDE_REL, [h for h, _ in self.sections]))
        heading, body = others[0]
        self.assertTrue(has_sentence(body, r"\bworkspace\b", r"\bno term\b", r"\bno decision\b"),
                        "no sentence of the section %r says that the workspace stores no term "
                        "and no decision" % heading)


class TestSetupNamesTheChildReposThatAreNotSetUp(SetupSkillCase):
    """Requirement: Setup names the child repos that are not set up."""

    def test_the_end_names_each_child_repo_with_no_file_and_the_command(self):
        # Scenario A child repo that is not set up: the last answer names that repo and
        # `/idea-to-code:setup`.
        pats = (r"\bchild (git )?repos?\b", r"no `i2c\.yaml`|\bnot set up\b",
                r"`/idea-to-code:setup`")
        self.assertTrue(has_sentence(self.end, *pats)
                        or has_sentence(self.text, *pats, r"\bend\b|last answer"),
                        "no sentence of the end of skills/setup/SKILL.md names each child repo "
                        "with no `i2c.yaml` and `/idea-to-code:setup`")


class TestSetupConvertsAFolderOfTheWrongKind(SetupSkillCase):
    """Requirement: Setup converts a folder of the wrong kind."""

    def test_the_trial_run_of_the_kind_workspace(self):
        # Scenario A workspace set up as a repo: setup shows the list of the trial run.
        self.assertRule(r"--kind workspace", r"--dry-run")

    def test_setup_shows_the_whole_list_and_asks_one_yes(self):
        # Scenario A workspace set up as a repo: the whole list and one yes for it.
        self.assertRule(r"\bwhole list\b|\beach item\b|\bevery item\b", r"\bone yes\b")

    def test_the_program_runs_with_yes_only_after_the_yes(self):
        # Scenario A workspace set up as a repo: only after the yes are the items gone.
        self.assertRule(r"`?--yes`?", r"\bonly after\b|\bafter (the|that|one|a) yes\b")

    def test_the_trial_run_comes_before_the_run_with_yes(self):
        # In the path of a workspace: the conversion with `--kind repo` (the requirement Setup
        # asks the kind of a repo with a workspace file) has a run with `--yes` of its own, in
        # the kind of the folder above.
        text = section(self.text, "The path of a workspace")
        dry = [s for s in sentences(text) if "--kind workspace" in s and "--dry-run" in s]
        self.assertTrue(dry, "no sentence of The path of a workspace runs "
                        "`--kind workspace --dry-run`")
        yes = [s for s in sentences(text) if "--yes" in s]
        self.assertTrue(yes, "no sentence of The path of a workspace runs the program with "
                        "`--yes`")
        self.assertLess(text.index(dry[0]), text.index(yes[0]))

    def test_a_refused_openspec_folder_is_kept_or_setup_stops(self):
        # The requirement: on a refused openspec/, setup asks whether to keep it with
        # --keep-openspec or to stop.
        self.assertRule(r"--keep-openspec", r"\bstop")

    def test_on_a_no_no_file_changes(self):
        # Scenario The owner says no: no file of the folder changes.
        self.assertRule(r"\bon a no\b|\banswers? no\b|\bsays no\b",
                        r"\bno file\b|\bnothing\b|\bchanges? no\b|\bnot run\b|without `--yes`")

    def test_the_end_names_the_items_that_stay(self):
        # Scenario The owner says no: the last answer names the items that stay.
        self.assertRule(r"\bitems?\b|\bcleanup\b|\btrial run\b",
                        r"\bstay|\bleft\b|\bkept\b|\bremain", text=self.end,
                        where="the section The end of skills/setup/SKILL.md")


class TestSetupLeavesAWorkspaceThatIsSetUp(SetupSkillCase):
    """Requirement: Setup leaves a workspace that is set up (U1 of verify pass 1, kept by the
    owner). The text held it before the fix round: the test is a guard."""

    def test_guard_a_second_setup_changes_no_file_and_names_the_child_repos(self):
        # Guard of scenario A second setup of a workspace: a workspace whose i2c.yaml passes
        # the check script at the current version with no `news:` line, and whose AGENTS.md
        # holds `## Workspace`, gets no change of a file, and the end names each child repo
        # with no i2c.yaml.
        self.assertRule(r"\bcheck script\b|\bcurrent version\b", r"`news:`",
                        r"`## Workspace`",
                        r"\bchanges? no file\b|\bno file (of the folder )?changes\b",
                        r"\bchild (git )?repos?\b", r"no `i2c\.yaml`",
                        text=section(self.text, "The path of a workspace"),
                        where="the section The path of a workspace of skills/setup/SKILL.md")


class TestSetupLeavesASectionOfTheOwner(SetupSkillCase):
    """Requirement: Setup leaves a section of the owner in the guide of a workspace (U2 of
    verify pass 1, kept by the owner). The text held it before the fix round: the test is a
    guard."""

    def test_guard_a_section_of_the_same_heading_is_left_and_named(self):
        # Guard of scenario The owner's own section `## Workspace`: a section of AGENTS.md with
        # the heading of a section of the guide template stays as it is, and the end names it.
        self.assertRule(r"\bsection\b", r"\bheading\b", r"`AGENTS\.md`",
                        r"\bleave|\bkeep|\bas it (is|was|stands)\b|\bno second\b",
                        r"\bname\b|\bnames\b",
                        text=section(self.text, "The path of a workspace"),
                        where="the section The path of a workspace of skills/setup/SKILL.md")


class TestSetupRecommendsTheStoreOfTheWorkspace(SetupSkillCase):
    """Requirement: Setup recommends the store of the workspace in a repo below."""

    def test_the_question_on_the_store_recommends_the_store_of_the_workspace(self):
        # Scenario A repo below a workspace with a store: the question recommends
        # platform-enhancements, the value of `workspace.openspec_store`.
        # The sentence names the repo, so that the question of a workspace on its own store
        # does not count.
        self.assertRule(r"`workspace\.openspec_store`|\bstore of the workspace\b"
                        r"|\bworkspace file\b",
                        r"\brecommend",
                        r"`repo\.openspec_store`|\brepo below\b|\bbelow a workspace\b"
                        r"|\bin a repo\b")

    def test_the_answer_goes_into_the_repos_own_file(self):
        # Scenario A repo below a workspace with a store: i2c.yaml of the repo holds
        # `repo.openspec_store: platform-enhancements`, so that a lone clone knows its store.
        self.assertRule(r"`repo\.openspec_store|\bstore\b",
                        r"\blone clone\b|\bown file\b|\brepo's own\b")


class TestSetupRecommendsTheTrackerOfTheWorkspace(SetupSkillCase):
    """Requirement: Setup recommends the tracker of the workspace in a repo below (change
    tracking-item). The questions of a repo stand in the section The steps, so the question of a
    workspace on its own tracker, which names `repo.tracker` of the child repos, does not
    count."""

    def setUp(self):
        super().setUp()
        self.steps = section(self.text, "The steps")

    def test_the_question_on_the_tracker_recommends_the_tracker_of_the_workspace(self):
        # Scenario: A repo below a workspace with a tracker
        # Fails when: no sentence of The steps says that in a repo below a workspace file that
        # names `workspace.tracker`, the question on `repo.tracker` recommends that place (a
        # workspace file with `workspace.tracker.place: example-org/.github` recommends
        # `example-org/.github`)
        self.assertRule(r"`workspace\.tracker(\.place)?`|\btracker of the workspace\b",
                        r"\brecommend", r"`repo\.tracker`|\bquestion on the tracker\b",
                        text=self.steps,
                        where="the section The steps of skills/setup/SKILL.md")

    def test_the_answer_goes_into_the_repos_own_file_as_repo_tracker_of_kind_issues(self):
        # Scenario: A repo below a workspace with a tracker
        # Fails when: no sentence of The steps says that the answer goes into the repo's own
        # file as `repo.tracker` with `kind: issues`, so that a lone clone knows its tracker
        # (the answer `example-org/.github` writes `repo.tracker` with `kind: issues` and
        # `place: example-org/.github`)
        self.assertRule(r"`repo\.tracker`|\btracker\b", r"`kind: issues`|`kind`[^.]*`issues`",
                        r"\blone clone\b|\bown file\b|\brepo's own\b",
                        text=self.steps,
                        where="the section The steps of skills/setup/SKILL.md")


class TestTheConfigNamesSetupAsAReaderOfTheTracker(unittest.TestCase):
    """The reader column of skills/setup/CONFIG.md: setup reads `workspace.tracker` for the
    question on `repo.tracker` in a repo below, as it reads `workspace.openspec_store`."""

    def test_the_row_of_workspace_tracker_names_setup(self):
        # Requirement: Setup recommends the tracker of the workspace in a repo below
        # Fails when: the table row of `workspace.tracker` or `workspace.tracker.place` in
        # skills/setup/CONFIG.md does not name `idea-to-code:setup` among its readers
        rows = [line for line in read(CONFIG).splitlines()
                if re.match(r"^\s*\|\s*`workspace\.tracker(\.place)?`\s*\|", line)]
        self.assertTrue(rows, "skills/setup/CONFIG.md holds no row of `workspace.tracker`")
        self.assertTrue(any("idea-to-code:setup" in row for row in rows),
                        "no row of `workspace.tracker` in skills/setup/CONFIG.md names "
                        "`idea-to-code:setup`:\n%s" % "\n".join(rows))


if __name__ == "__main__":
    unittest.main()
