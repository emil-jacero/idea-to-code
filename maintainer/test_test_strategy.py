"""Tests for slice S9 of build-stages-and-tests: the test strategy document.

The expected values come from the test-strategy delta spec of the change (requirements A repo may
keep a test strategy document, The template names the candidates of a criterion of the project,
Setup drafts the test strategy document, Setup writes the document only on the owner's approval,
The Idea phase reads the test strategy document and The test writer reads the test strategy
document), the interface sheet of design.md (block The text of the skills: the template
`examples/test-strategy.md` with its four sections, the examples `examples/test-strategy/<kind>.md`
and the default path `docs/test-strategy.md`; the test writer brief names the test strategy
document where `repo.test_strategy` names one), and the decisions "What columns does the table of
the kinds of test in the template have?", "How does setup pick the worked example for a repo?",
"What path does setup propose for the test strategy document?" and "Which candidates for the
project's own criteria of a critical behaviour does the template name?".

The seam is the text of the skills and the example file (the seam map of design.md, row The text
of the skills). Setup's draft of a real repo is not proven by a test (row Setup's draft of the
test strategy document): these tests read the step of setup and the template that it drafts from.
The ledger tool's criterion of the project is tested in maintainer/test_ledger.py, the criteria
of the levels in maintainer/test_idea_skill.py, and the reference of the Idea phase in
maintainer/test_phase_documents.py.

The contract (the writer of the text follows it):

- An item is a paragraph or a list item of a Markdown file, as in maintainer/test_test_rules.py;
  a sentence ends at a full stop, a question or an exclamation mark before white space, or at the
  end of its item. A test looks for one sentence (or, where it says so, one item) that holds every
  key pattern of its rule, case ignored. No rule is asked for word for word. A missing file reads
  as empty text, so each test fails on its assertion.
- The template is examples/test-strategy.md. Its `## ` headings are the four sections, in order,
  and no other; a title `# ` line may stand above them. The first table of a section is its table.
- The text of setup is the body of skills/setup/SKILL.md and each `.md` file of skills/setup/ that
  SKILL.md names by its file name: the body of SKILL.md stands about 2,750 bytes under the limit of
  check d of maintainer/check_tree.py, so the detail of the draft may stand in such a file. The
  offer to draft stands in SKILL.md itself.
- The levels of the Idea phase are skills/idea/LEVELS.md; the rule of a seam row may stand there
  or in skills/grilling/SEAM.md, which LEVELS.md names for the seam map.
- The test writer brief is the section `## Test writer` of skills/slice-build/BRIEFS.md; its inputs
  are the bullets under its line "Inputs:".

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import re
import unittest
from pathlib import Path

from maintainer.test_idea_skill import body
from maintainer.test_test_rules import ONLY_WHERE, BriefCase, find_items, holds, items
from maintainer.test_writer_context import inputs

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = REPO_ROOT / "examples" / "test-strategy.md"
SETUP_DIR = REPO_ROOT / "skills" / "setup"
SETUP_SKILL = SETUP_DIR / "SKILL.md"
LEVELS = REPO_ROOT / "skills" / "idea" / "LEVELS.md"
SEAM_MD = REPO_ROOT / "skills" / "grilling" / "SEAM.md"

# The four sections of the document, in order, and the columns of its two tables (test-strategy:
# A repo may keep a test strategy document).
SECTIONS = ["Kinds of test", "Outside systems", "Not tested", "Criteria of a critical behaviour"]
KINDS_COLUMNS = ["Kind", "Runs against", "Where", "Catches", "Misses", "Costs"]
SYSTEMS_COLUMNS = ["System", "Stand-in"]

# The five candidates of a criterion of the project (test-strategy: The template names the
# candidates of a criterion of the project), each by the words of the spec.
CANDIDATES = {
    "an irreversible or destructive operation": (r"\birreversible\b", r"\bdestructive\b"),
    "availability": (r"\bavailability\b",),
    "safety": (r"\bsafety\b",),
    "privacy": (r"\bprivacy\b",),
    "accessibility for a repo with a user interface": (r"\baccessibility\b",
                                                       r"\buser interface\b"),
}

# The eight worked examples (test-strategy: The kit holds a template and eight worked examples):
# the stem of each file under examples/test-strategy/, and its kind in words.
EXAMPLE_KINDS = {
    "web-service": r"\bweb[- ]services?\b",
    "infrastructure-as-code": r"\binfrastructure[- ]as[- ]code\b",
    "configuration-language": r"\bconfiguration[- ]languages?\b",
    "agent-kit": r"\bagent[- ]kits?\b",
    "library": r"\blibrar(y|ies)\b",
    "command-line-tool": r"\bcommand[- ]line[- ]tools?\b",
    "frontend-app": r"\bfrontend[- ]apps?\b",
    "data-pipeline": r"\bdata[- ]pipelines?\b",
}

STRATEGY = r"\btest strategy document\b|`repo\.test_strategy`"
DEFAULT_PATH = r"`?docs/test-strategy\.md`?"
NEGATION = r"\b(no|not|never|none|nothing|neither|without)\b|n't"
APPROVAL = r"\bapprov(e|es|al|ed)\b|\b(a|the|owner'?s?) yes\b|\bon a yes\b"
DECLINE = r"\bdeclin(e|es|ed)\b|\bon a no\b|\b(answers?|says?) no\b|\brefus(e|es|ed)\b"
WRITES_NONE = (r"\bwrites? (no|nothing|neither)\b|\bno document\b|\bnothing is written\b"
               r"|\bdoes not write\b")
DRAFTS_NONE = (r"\bdrafts? nothing\b|\bno draft\b|\bdoes not draft\b|\bdraft(s)? no\b"
               r"|\bnothing to draft\b|\bnever drafts?\b")


def read(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def rule_sentences(text):
    """Each sentence of each paragraph and list item of text."""
    out = []
    for own, _ in items(text):
        out += [part for part in re.split(r"(?<=[.!?])\s+", own) if part.strip()]
    return out


def has_rule(text, *patterns):
    return any(holds(sentence, *patterns) for sentence in rule_sentences(text))


def outside_fences(text):
    """The lines of text that stand outside a fenced code block."""
    lines, fence = [], None
    for line in text.splitlines():
        mark = re.match(r"^\s*(```|~~~)", line)
        if fence is None and mark:
            fence = mark.group(1)
        elif fence is not None and line.strip().startswith(fence):
            fence = None
        elif fence is None:
            lines.append(line)
    return lines


def headings(text):
    """The `## ` headings of text, outside a code block, in order."""
    return [line[3:].strip() for line in outside_fences(text) if line.startswith("## ")]


def section(text, heading):
    """The lines under the `## heading` of text, up to the next `## ` heading, or ''."""
    found = re.search(r"(?ms)^## " + re.escape(heading) + r"\s*$(.*?)(?=^## |\Z)", text)
    return found.group(1) if found else ""


def header_row(text):
    """The cells of the first table row of text, or []."""
    for line in text.splitlines():
        if line.strip().startswith("|"):
            return [cell.strip() for cell in line.strip().strip("|").split("|")]
    return []


def setup_text():
    """The body of skills/setup/SKILL.md, then each `.md` file of skills/setup/ that it names."""
    skill = body(read(SETUP_SKILL))
    names = sorted(set(re.findall(r"\b([A-Za-z0-9_-]+\.md)\b", skill)) - {"SKILL.md"})
    linked = [SETUP_DIR / name for name in names if (SETUP_DIR / name).is_file()]
    return "\n\n".join([skill] + [read(path) for path in linked])


# ---------------------------------------------------------------------------
# test-strategy: A repo may keep a test strategy document; The template names the candidates of a
# criterion of the project
# ---------------------------------------------------------------------------


class TemplateCase(unittest.TestCase):
    def template(self):
        text = read(TEMPLATE)
        self.assertTrue(text.strip(), "examples/test-strategy.md is absent or empty")
        return text

    def criteria(self):
        return section(self.template(), SECTIONS[3])


class TheTemplateHoldsTheFourSections(TemplateCase):
    """Scenario: The template holds the four sections."""

    def test_the_template_holds_the_four_sections_in_order(self):
        # Scenario: The template holds the four sections
        # Fails when: the template of the kit lacks one of the four sections, holds them in another order, or holds a fifth `## ` section beside them
        self.assertEqual(headings(read(TEMPLATE)), SECTIONS,
                         "the `## ` headings of examples/test-strategy.md")

    def test_the_table_of_the_kinds_of_test_has_the_six_columns(self):
        # Scenario: The template holds the four sections
        # Fails when: the table of the kinds of test leaves out a column of the six, such as Runs against or Where, or holds them in another order
        self.assertEqual(header_row(section(self.template(), SECTIONS[0])), KINDS_COLUMNS,
                         "the header row of the table under `## Kinds of test`")

    def test_the_table_of_the_outside_systems_has_the_two_columns(self):
        # Scenario: The template holds the four sections
        # Fails when: the table of the outside systems names no stand-in column, or holds a column beside System and Stand-in
        self.assertEqual(header_row(section(self.template(), SECTIONS[1])), SYSTEMS_COLUMNS,
                         "the header row of the table under `## Outside systems`")

    def test_the_section_not_tested_is_a_list(self):
        # Scenario: The template holds the four sections
        # Fails when: the section Not tested of the template is a table or prose, so a drafted document holds no list with a reason on each line
        lines = [line for line in section(self.template(), SECTIONS[2]).splitlines()
                 if re.match(r"^- \S", line)]
        self.assertTrue(lines, "the section `## Not tested` of the template holds no list")

    def test_the_section_of_the_criteria_shows_the_line_of_a_criterion(self):
        # Scenario: The template holds the four sections
        # Fails when: the section of the criteria gives a criterion in a form other than a line `- <name>: <one sentence>`, such as a table, which the ledger tool does not read
        lines = [line for line in self.criteria().splitlines()
                 if re.match(r"^- [^:\n]+: \S", line)]
        self.assertTrue(lines, "the section `## Criteria of a critical behaviour` of the template "
                               "holds no line in the form `- <name>: <one sentence>`")


class TheCandidatesOfTheCriteria(TemplateCase):
    """Scenario: The candidates of the criteria."""

    def test_the_section_of_the_criteria_names_the_five_candidates(self):
        # Scenario: The candidates of the criteria
        # Fails when: the section of the criteria of the template leaves out one of the five candidates, such as privacy, or names accessibility with no tie to a user interface
        criteria = self.criteria()
        for candidate, patterns in CANDIDATES.items():
            with self.subTest(candidate=candidate):
                self.assertTrue(find_items(criteria, patterns),
                                "no item of `## Criteria of a critical behaviour` of the template "
                                "names %s; patterns: %s" % (candidate, patterns))

    def test_a_repo_lists_only_the_candidates_that_fit_it(self):
        # Scenario: The candidates of the criteria
        # Fails when: the template asks a repo to list all five candidates, and never says that a repo lists only those that fit it
        self.assertTrue(find_items(self.criteria(), (r"\bonly\b", r"\bfits?\b")),
                        "no item of `## Criteria of a critical behaviour` of the template says "
                        "that a repo lists only the candidates that fit it")


# ---------------------------------------------------------------------------
# test-strategy: Setup drafts the test strategy document; Setup writes the document only on the
# owner's approval
# ---------------------------------------------------------------------------


class SetupCase(unittest.TestCase):
    def assertSetupRule(self, what, *patterns, text=None):
        self.assertTrue(has_rule(setup_text() if text is None else text, *patterns),
                        "no sentence of the setup text %s; patterns: %s" % (what, patterns))


class TheTextOfSetupHoldsTheDraft(SetupCase):
    """Scenario: The text of setup holds the draft."""

    def test_setup_offers_the_draft_in_a_repo_with_no_test_strategy_key(self):
        # Scenario: The text of setup holds the draft
        # Fails when: skills/setup/SKILL.md never offers to draft the test strategy document where the repo has no `repo.test_strategy`
        self.assertSetupRule("in skills/setup/SKILL.md offers the draft where `repo.test_strategy` "
                             "is absent", r"`repo\.test_strategy`", r"\bdraft", NEGATION,
                             text=body(read(SETUP_SKILL)))

    def test_setup_drafts_from_the_template(self):
        # Scenario: The text of setup holds the draft
        # Fails when: setup drafts the document from no file of the kit, as the text never names the template `examples/test-strategy.md`
        self.assertSetupRule("names the template", r"`?examples/test-strategy\.md`?",
                             r"\btemplate\b|\bdraft")

    def test_setup_names_the_folder_of_the_worked_examples(self):
        # Scenario: The text of setup holds the draft
        # Fails when: setup never reads a worked example, as the text names no folder `examples/test-strategy/`
        self.assertSetupRule("names the folder of the worked examples",
                             r"`?examples/test-strategy/", r"\bexamples?\b")

    def test_setup_names_each_of_the_eight_worked_examples(self):
        # Scenario: The text of setup holds the draft
        # Fails when: the setup text leaves out the worked example of one of the eight kinds, so a data pipeline or a frontend app is drafted from the template alone
        text = setup_text()
        for stem, words in EXAMPLE_KINDS.items():
            with self.subTest(kind=stem):
                self.assertTrue(
                    find_items(text, (r"\b%s\b|%s" % (re.escape(stem), words), r"\bexamples?\b")),
                    "no item of the setup text names the worked example %s.md" % stem)

    def test_setup_names_the_kind_of_the_repo_from_its_files(self):
        # Scenario: The text of setup holds the draft
        # Fails when: setup asks the owner for the kind of the repo, or names no kind, in place of naming it from the files of the repo
        self.assertSetupRule("names the kind of the repo from its files", r"\bkinds?\b",
                             r"\brepo\b", r"\bfiles?\b", r"\bexamples?\b")

    def test_each_line_of_the_draft_names_its_source_file(self):
        # Scenario: The text of setup holds the draft
        # Fails when: a line of the draft states a kind of test or a stand-in with no source file, so the owner cannot check it against the repo
        self.assertSetupRule("puts the source file on each line of the draft",
                             r"\bsource files?\b|\bfiles? (that )?it comes from\b|\bits source\b",
                             r"\b(each|every) (line|row)\b")

    def test_setup_drafts_from_the_test_folders_the_fakes_and_the_outside_systems(self):
        # Scenario: The text of setup holds the draft
        # Fails when: setup fills the draft from the template alone, and reads neither the test folders, the fakes nor the outside systems that the code calls
        self.assertSetupRule("drafts from the test folders, the fakes and the outside systems",
                             r"\btest folders?\b|\bfolders? of (the )?tests\b",
                             r"\bfakes?\b", r"\boutside systems?\b")

    def test_setup_proposes_a_candidate_criterion_only_where_the_repo_shows_it(self):
        # Scenario: The text of setup holds the draft
        # Fails when: setup proposes the five candidates of the template to every repo, also a criterion that the repo shows nothing of
        self.assertSetupRule("proposes a candidate criterion only where the repo shows it",
                             r"\bcandidates?\b|\bcriteri(on|a)\b", r"\bonly\b", r"\bshows?\b")


class AMixedRepo(SetupCase):
    """Scenario: A mixed repo. In a repo with a web service and its Terraform files, setup reads
    the examples of both kinds and names both when it shows the draft."""

    def test_setup_reads_the_example_of_each_kind_that_fits(self):
        # Scenario: A mixed repo
        # Fails when: setup reads one worked example for a repo, so a web service with its Terraform files gets no example of infrastructure as code
        self.assertSetupRule("reads the example of each kind that fits",
                             r"\bexamples?\b", r"\bread",
                             r"\b(each|every) kind\b|\bseveral\b|\bmore than one\b|\bmixed\b"
                             r"|\bboth\b|\ball (the )?kinds\b")

    def test_setup_names_the_kinds_that_it_read_when_it_shows_the_draft(self):
        # Scenario: A mixed repo
        # Fails when: setup shows the draft with no word on the kinds of repo that it read, so the owner cannot see that the example of one kind was missed
        self.assertSetupRule("names the kinds that it read when it shows the draft",
                             r"\bshows?\b", r"\bdraft\b", r"\bkinds?\b", r"\bread\b")


class TheOwnerApproves(SetupCase):
    """Scenario: The owner approves."""

    def test_setup_proposes_the_path_docs_test_strategy_md(self):
        # Scenario: The owner approves
        # Fails when: setup proposes another path than `docs/test-strategy.md`, such as `TESTING.md`, or proposes none
        self.assertSetupRule("proposes the path `docs/test-strategy.md`", DEFAULT_PATH,
                             r"\bpropos|\brecommend|\bdefault\b|\boffers?\b")

    def test_the_owner_may_change_the_path(self):
        # Scenario: The owner approves
        # Fails when: setup writes the document at `docs/test-strategy.md` with no way for the owner to name another path
        self.assertSetupRule("lets the owner change the path", DEFAULT_PATH,
                             r"\bchange|\banother\b|\bother\b|\bcorrect")

    def test_an_approval_writes_the_document_and_the_key(self):
        # Scenario: The owner approves
        # Fails when: on the owner's approval setup writes the document and no `repo.test_strategy`, or the key and no document
        self.assertSetupRule("writes the document and `repo.test_strategy` on the approval",
                             r"\bwrit", r"`repo\.test_strategy`", r"\bdocument\b", APPROVAL)

    def test_the_owner_may_approve_a_corrected_draft(self):
        # Scenario: The owner approves
        # Fails when: setup offers only a yes or a no on its own draft, and never takes a draft that the owner corrected
        self.assertSetupRule("takes a corrected draft", r"\bcorrect", r"\bdraft\b")


class TheOwnerDeclines(SetupCase):
    """Scenario: The owner declines."""

    def test_a_decline_writes_no_document_and_no_key(self):
        # Scenario: The owner declines
        # Fails when: on a no to the draft setup still writes `repo.test_strategy`, or writes the document anyway
        self.assertSetupRule("writes no document and no `repo.test_strategy` on a decline",
                             DECLINE, r"`repo\.test_strategy`", WRITES_NONE)


class ARepoThatHasADocument(SetupCase):
    """Scenario: A repo that has a document."""

    def test_setup_drafts_nothing_where_the_key_names_a_file_that_exists(self):
        # Scenario: A repo that has a document
        # Fails when: setup drafts a second document in a repo whose `repo.test_strategy` names a file that exists
        self.assertSetupRule("drafts nothing where `repo.test_strategy` names a file that exists",
                             r"`repo\.test_strategy`", r"\bexists?\b", DRAFTS_NONE)

    def test_setup_leaves_that_file_as_it_is(self):
        # Scenario: A repo that has a document
        # Fails when: setup rewrites or fills the test strategy document of a repo that has one
        self.assertSetupRule("leaves the document that exists as it is", r"\bexists?\b",
                             r"\bleaves?\b|\bas it is\b|\bunchanged\b|\bchanges? (no|nothing)\b",
                             r"\bfile\b|\bdocument\b")


# ---------------------------------------------------------------------------
# test-strategy: The Idea phase reads the test strategy document
# ---------------------------------------------------------------------------


class LevelsCase(unittest.TestCase):
    def levels(self):
        return read(LEVELS)

    def assertLevelsRule(self, what, *patterns, text=None):
        self.assertTrue(has_rule(self.levels() if text is None else text, *patterns),
                        "no sentence of %s %s; patterns: %s"
                        % ("skills/idea/LEVELS.md" if text is None
                           else "skills/idea/LEVELS.md or skills/grilling/SEAM.md", what, patterns))


class TheTextOfTheLevelsNamesTheDocument(LevelsCase):
    """Scenario: The text of the levels names the document."""

    def test_architecture_design_reads_the_test_strategy_document(self):
        # Scenario: The text of the levels names the document
        # Fails when: the levels of the Idea phase read the test strategy document at no level, or at a level other than Architecture design
        self.assertLevelsRule("reads the test strategy document at Architecture design", STRATEGY,
                              r"\bArchitecture design\b")

    def test_the_seam_map_reads_the_test_strategy_document(self):
        # Scenario: The text of the levels names the document
        # Fails when: the levels name the test strategy document, but never as what the seam map reads
        self.assertLevelsRule("names the test strategy document for the seam map", STRATEGY,
                              r"\bseam map\b")

    def test_a_critical_mark_reads_the_test_strategy_document(self):
        # Scenario: The text of the levels names the document
        # Fails when: the levels name the test strategy document for the seam map only, so a critical mark never takes a criterion of the project from it
        self.assertLevelsRule("names the test strategy document for the critical marks", STRATEGY,
                              r"\bcritical\b", r"\bmarks?\b|\bcriteri(on|a)\b")

    def test_a_repo_with_no_document_works_as_before(self):
        # Scenario: The text of the levels names the document
        # Fails when: the levels make the test strategy document a must, with no word for a repo whose `i2c.yaml` names none
        self.assertLevelsRule(
            "says what a repo with no test strategy document does",
            r"\b(no|without)\b[^.]*(\btest strategy document\b|`repo\.test_strategy`|\bdocument\b)"
            r"|(\btest strategy document\b|`repo\.test_strategy`)[^.]*\b(absent|missing|none)\b")


class ASeamRowFromTheDocument(LevelsCase):
    """Scenario: A seam row from the document. The document names a real database in a container
    as the stand-in of the database; the seam row of a part that writes to the database names it,
    or its ledger entry says why it differs."""

    def seam_text(self):
        return self.levels() + "\n\n" + body(read(SEAM_MD))

    def test_a_seam_row_takes_the_kinds_of_test_and_the_stand_ins_of_the_document(self):
        # Scenario: A seam row from the document
        # Fails when: a seam row of a part that the document covers picks its own stand-in, as the levels give the row neither the kinds of test nor the stand-ins of the document
        self.assertLevelsRule("gives a seam row the kinds of test and the stand-ins of the document",
                              r"\bkinds? of tests?\b", r"\bstand-ins?\b",
                              r"\bdocument\b|`repo\.test_strategy`", text=self.seam_text())

    def test_a_row_that_differs_from_the_document_says_why_in_its_entry(self):
        # Scenario: A seam row from the document
        # Fails when: a seam row names another stand-in than the document and its ledger entry gives no reason
        self.assertLevelsRule("says that a row that differs from the document says why in its entry",
                              r"\bdiffers?\b|\bdeparts?\b|\banother stand-in\b|\bother than\b",
                              r"\bwhy\b|\breasons?\b", r"\bentry\b|\bledger\b",
                              text=self.seam_text())


# ---------------------------------------------------------------------------
# test-strategy: The test writer reads the test strategy document
# ---------------------------------------------------------------------------


class StrategyBriefCase(BriefCase):
    BRIEF = "Test writer"

    def strategy_inputs(self):
        return [bullet for bullet in inputs(self.brief())
                if re.search(r"`repo\.test_strategy`", bullet)]


class ARepoWithADocument(StrategyBriefCase):
    """Scenario: A repo with a document. With `repo.test_strategy: docs/test-strategy.md`, the
    session fills the placeholder of the path, so the brief names `docs/test-strategy.md`."""

    def test_an_input_carries_the_path_of_repo_test_strategy_in_a_placeholder(self):
        # Scenario: A repo with a document
        # Fails when: the test writer brief has no input with a placeholder for the path that `repo.test_strategy` names, so the brief of a repo with `docs/test-strategy.md` never names it
        found = [bullet for bullet in self.strategy_inputs() if re.search(r"<[^<>]+>", bullet)]
        self.assertTrue(found, "no input of the test writer brief names `repo.test_strategy` with "
                               "a placeholder for its path")

    def test_the_input_says_that_the_document_gives_the_stand_ins_and_the_kinds_of_test(self):
        # Scenario: A repo with a document
        # Fails when: the input of the document gives the test writer no reason, or a reason that names neither the stand-ins nor the kinds of test
        found = [bullet for bullet in self.strategy_inputs()
                 if holds(bullet, r"\bWhy:", r"\bstand-ins?\b", r"\bkinds? of tests?\b")]
        self.assertTrue(found, "no input of the test writer brief on `repo.test_strategy` says why: "
                               "the stand-ins and the kinds of test")


class ARepoWithNoDocumentInTheBrief(StrategyBriefCase):
    """Scenario: A repo with no document."""

    def test_the_input_goes_in_only_where_the_config_names_the_document(self):
        # Scenario: A repo with no document
        # Fails when: the brief hands the test writer a test strategy document in a repo whose `i2c.yaml` holds no `repo.test_strategy`
        found = [bullet for bullet in self.strategy_inputs() if holds(bullet, ONLY_WHERE)]
        self.assertTrue(found, "no input of the test writer brief puts the test strategy document "
                               "in only where `i2c.yaml` holds `repo.test_strategy`")

    def test_every_word_of_the_brief_on_the_document_hangs_on_the_key(self):
        # Scenario: A repo with no document
        # Fails when: a sentence of the test writer brief sends the writer to a test strategy document whatever `i2c.yaml` holds, so a repo with no document is told to read one
        sentences = [s for s in rule_sentences(self.brief())
                     if re.search(r"\btest strategy\b", s, re.I)]
        self.assertTrue(sentences, "the test writer brief names no test strategy document")
        tied = (r"`repo\.test_strategy`|\bonly\b|\bwhere\b|\bwhen\b|\bif\b|\bnone\b"
                r"|\b(that|this|the) document\b|\byour inputs\b")
        loose = [s for s in sentences if not re.search(tied, s, re.I)]
        self.assertEqual(loose, [], "sentences of the test writer brief that send the writer to a "
                                    "test strategy document whatever the repo names")


if __name__ == "__main__":
    unittest.main()
