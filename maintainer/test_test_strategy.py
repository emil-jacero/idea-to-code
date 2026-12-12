"""Tests for slices S9 and S10 of build-stages-and-tests: the test strategy document and its
eight worked examples.

The expected values come from the test-strategy delta spec of the change (requirements A repo may
keep a test strategy document, The kit holds a template and eight worked examples, The template
names the candidates of a criterion of the project, Setup drafts the test strategy document,
Setup writes the document only on the owner's approval, The Idea phase reads the test strategy
document and The test writer reads the test strategy document), the interface sheet of design.md
(block The text of the skills: the template `examples/test-strategy.md` with its four sections,
the examples `examples/test-strategy/<kind>.md` and the default path `docs/test-strategy.md`; the
test writer brief names the test strategy document where `repo.test_strategy` names one), and
the decisions "What columns does the table of the kinds of test in the template have?", "How
does setup pick the worked example for a repo?", "What path does setup propose for the test
strategy document?", "Which candidates for the project's own criteria of a critical behaviour
does the template name?" and "What form does a worked example take?".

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
- The worked examples are the eight files under examples/test-strategy/ that the requirement names;
  a ninth file is not refused. Each example holds the four `## ` sections of the template, in its
  order, and no other. Under `## Kinds of test` its first table, a table whose lines start with
  `|`, has the header row of the six columns and at least one more row, and each row under the
  delimiter row holds six cells: a `\\|` is part of its cell, and an empty cell counts, since a
  cost with no source may be left out.
- No link: outside code (a fenced block or a code span), an example holds no Markdown link
  `[text](target)`, no image, no reference link `[text][label]` or `[text][]`, no reference
  definition `[label]: target`, no autolink `<scheme:target>` and no HTML `<a href`. Anywhere,
  code included, it names no web address: nothing that starts with `http://`, `https://`,
  `ftp://` or `www.`. A bracket with no target, such as `[not settled]`, a domain name with no
  scheme, such as clig.dev, and a connection string of another scheme in a code span are no link.
- No quote: outside a fenced block, no line of an example starts with `>` (a block quote, at any
  indent) and it holds no `<blockquote>`; outside code, no passage stands between quote marks,
  straight or curly, double or single. An apostrophe is no quote mark: a straight `'` opens a
  passage only where no letter, digit or apostrophe stands before it, and closes it only where no
  letter or digit stands after it; a curly `’` with no `‘` before it is an apostrophe. A `>`
  inside a line, or inside a code span at the start of a line, is no block quote.
- Each edge of the form is shown on both sides with planted texts built from SAMPLE, a small
  example of the test's own; the eight files show the side with no fault.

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
# test-strategy: The kit holds a template and eight worked examples
# ---------------------------------------------------------------------------

EXAMPLES_DIR = REPO_ROOT / "examples" / "test-strategy"

# The eight files that the requirement names, in its order.
EXAMPLE_FILES = ["web-service.md", "infrastructure-as-code.md", "configuration-language.md",
                 "agent-kit.md", "library.md", "command-line-tool.md", "frontend-app.md",
                 "data-pipeline.md"]

# A small worked example in the form of the template, of the tests' own: each planted text below
# is SAMPLE with one change, so that each edge of the form shows on both sides.
KINDS_HEADER = "| Kind | Runs against | Where | Catches | Misses | Costs |"
KINDS_DELIMITER = "| --- | --- | --- | --- | --- | --- |"
KINDS_ROW = ("| Unit | the functions of one module | `tests/unit/` | a wrong result of a function "
             "| the built binary | seconds |")
SAMPLE = "\n".join([
    "# Test strategy: a command-line tool",
    "",
    "## Kinds of test",
    "",
    KINDS_HEADER,
    KINDS_DELIMITER,
    KINDS_ROW,
    "",
    "## Outside systems",
    "",
    "| System | Stand-in |",
    "| --- | --- |",
    "| File system | real, in a temporary folder of the test |",
    "",
    "## Not tested",
    "",
    "- Real key input: the tests have no terminal.",
    "",
    "## Criteria of a critical behaviour",
    "",
    "- destructive operation: a command that deletes the files of a user.",
    "",
])

MARKDOWN_LINK = re.compile(
    r"!?\[[^\]\n]*\]\([^)\n]*\)"                   # an inline link or an image: [text](target)
    r"|\[[^\]\n]+\]\[[^\]\n]*\]"                   # a reference link: [text][label] or [text][]
    r"|^ {0,3}\[[^\]\n]+\]:"                       # a reference definition: [label]: target
    r"|<[A-Za-z][A-Za-z0-9+.-]{1,31}:[^\s<>]*>"    # an autolink: <scheme:target>
    r"|<a\s[^>]*\bhref\s*=",                       # an HTML link
    re.MULTILINE | re.IGNORECASE)
WEB_ADDRESS = re.compile(r"\b(?:https?|ftp)://\S*|\bwww\.\S+", re.IGNORECASE)
BLOCK_QUOTE = re.compile(r"^[ \t]*>.*$|<blockquote\b", re.MULTILINE | re.IGNORECASE)
QUOTED_PASSAGE = re.compile(
    r"\"[^\"\n]+\""                                # straight double quote marks
    r"|“[^”\n]*”"                   # curly double quote marks
    r"|‘[^’\n]*’"                   # curly single quote marks
    r"|(?<![\w'’])'(?=\S)[^'\n]*?\S'(?!\w)")  # straight single quote marks


def planted(line):
    """SAMPLE with line added at the end of its section `## Not tested`."""
    return SAMPLE.replace("\n## Criteria", "\n%s\n\n## Criteria" % line)


def code_masked(text):
    """The lines of text outside a fenced code block, each code span written over with x."""
    return "\n".join(re.sub(r"(`+)(.+?)\1", lambda m: "x" * len(m.group(0)), line)
                     for line in outside_fences(text))


def table_cells(line):
    """The cells of a table row; a `\\|` is part of its cell."""
    row = line.strip()
    row = row[1:] if row.startswith("|") else row
    row = row[:-1] if row.endswith("|") and not row.endswith("\\|") else row
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", row)]


def table_rows(text):
    """The rows of the first table of text, each as its cells, the delimiter row left out."""
    rows = []
    for line in text.splitlines():
        if line.strip().startswith("|"):
            cells = table_cells(line)
            if not all(re.fullmatch(r":?-+:?", cell) for cell in cells):
                rows.append(cells)
        elif rows:
            break
    return rows


def section_faults(text):
    found = headings(text)
    return [] if found == SECTIONS else ["its `## ` headings are %s" % found]


def column_faults(text):
    found = header_row(section(text, SECTIONS[0]))
    return [] if found == KINDS_COLUMNS else ["the header row of its kinds of test is %s" % found]


def row_faults(text):
    rows = table_rows(section(text, SECTIONS[0]))[1:]
    if not rows:
        return ["the table under `## Kinds of test` holds no kind of test"]
    return ["the row %s holds %d cells" % (row, len(row)) for row in rows
            if len(row) != len(KINDS_COLUMNS)]


def markdown_links(text):
    return [match.group(0) for match in MARKDOWN_LINK.finditer(code_masked(text))]


def web_addresses(text):
    return WEB_ADDRESS.findall(text)


def block_quotes(text):
    return [match.group(0) for match in BLOCK_QUOTE.finditer(code_masked(text))]


def quoted_passages(text):
    return QUOTED_PASSAGE.findall(code_masked(text))


class ExampleCase(unittest.TestCase):
    def example(self, name):
        text = read(EXAMPLES_DIR / name)
        self.assertTrue(text.strip(), "examples/test-strategy/%s is absent or empty" % name)
        return text

    def assertForm(self, faults, faulty, clean):
        """faults(text) lists the faults of an example: each faulty planted text has one, each
        clean planted text has none, and each of the eight examples has none."""
        for label, text in faulty.items():
            with self.subTest(planted=label):
                self.assertTrue(faults(text), "the planted text with %s shows no fault" % label)
        for label, text in clean.items():
            with self.subTest(planted=label):
                self.assertEqual(faults(text), [], "the planted text with %s" % label)
        for name in EXAMPLE_FILES:
            with self.subTest(example=name):
                self.assertEqual(faults(self.example(name)), [],
                                 "the faults of examples/test-strategy/%s" % name)

    def assertNone(self, found, faulty, clean):
        """As assertForm, with each planted text a line added to the section `## Not tested`."""
        self.assertForm(found, {line: planted(line) for line in faulty},
                        {line: planted(line) for line in clean})


class EightExamplesInTheFormOfTheTemplate(ExampleCase):
    """Scenario: Eight examples in the form of the template."""

    def test_the_folder_holds_the_eight_examples(self):
        # Scenario: Eight examples in the form of the template
        # Fails when: one of the eight worked examples is missing from `examples/test-strategy/`, or stands under a name of its own, such as `cli.md` for the command-line tool
        for name in EXAMPLE_FILES:
            with self.subTest(example=name):
                self.assertTrue((EXAMPLES_DIR / name).is_file(),
                                "examples/test-strategy/%s is not a file" % name)

    def test_each_example_holds_the_four_sections_in_the_order_of_the_template(self):
        # Scenario: Eight examples in the form of the template
        # Fails when: a worked example drops a section of the template, puts Outside systems after Not tested, or keeps a fifth `## ` section such as the Gaps of its research note
        swapped = (SAMPLE.replace("## Outside systems", "## SWAP")
                   .replace("## Not tested", "## Outside systems")
                   .replace("## SWAP", "## Not tested"))
        self.assertForm(section_faults, {
            "the sections Outside systems and Not tested in each other's place": swapped,
            "the section Not tested left out": SAMPLE.replace("## Not tested\n", ""),
            "a fifth section `## Gaps`": SAMPLE + "\n## Gaps\n\n- The costs are not settled.\n",
            "the heading `## Kinds of tests`": SAMPLE.replace("## Kinds of test",
                                                              "## Kinds of tests"),
        }, {"the four sections in order": SAMPLE})

    def test_the_table_of_the_kinds_of_test_of_each_example_has_the_six_columns(self):
        # Scenario: Eight examples in the form of the template
        # Fails when: a worked example gives its kinds of test as a list, or as a table with a seventh column such as a Source, or with the six columns in another order
        table = "\n".join([KINDS_HEADER, KINDS_DELIMITER, KINDS_ROW])
        self.assertForm(column_faults, {
            "the kinds of test as a list": SAMPLE.replace(
                table, "- Unit: the functions of one module, in `tests/unit/`."),
            "a seventh column Source": SAMPLE.replace(table, "\n".join([
                KINDS_HEADER + " Source |", KINDS_DELIMITER + " --- |",
                KINDS_ROW + " the docs of the tool |"])),
            "Catches and Misses in each other's place": SAMPLE.replace(
                KINDS_HEADER, "| Kind | Runs against | Where | Misses | Catches | Costs |"),
            "the column Costs left out": SAMPLE.replace(
                KINDS_HEADER, "| Kind | Runs against | Where | Catches | Misses |"),
        }, {"the six columns": SAMPLE})

    def test_each_kind_of_test_of_an_example_fills_one_row_of_six_cells(self):
        # Scenario: Eight examples in the form of the template
        # Fails when: a row under the header of the kinds of test of a worked example holds five cells or seven, or the table holds the header and no kind of test
        self.assertForm(row_faults, {
            "a row of five cells": SAMPLE.replace(KINDS_ROW, KINDS_ROW[:-len(" seconds |")]),
            "a row of seven cells": SAMPLE.replace(KINDS_ROW, KINDS_ROW + " more |"),
            "the header and no row": SAMPLE.replace(KINDS_ROW + "\n", ""),
        }, {
            "one row of six cells": SAMPLE,
            "an empty cell for a cost that is left out": SAMPLE.replace("| seconds |", "|  |"),
            "a `\\|` in a code span of a cell": SAMPLE.replace("`tests/unit/`", "`a \\| b`"),
        })

    def test_no_example_holds_a_markdown_link(self):
        # Scenario: Eight examples in the form of the template
        # Fails when: a worked example holds a Markdown link, an image, a reference link, a reference definition, an autolink or an HTML link, such as a link to a page of the docs of a tool
        self.assertNone(markdown_links, [
            "- Contract tests: see [the guide](../guide.md).",
            "- The pyramid: ![the pyramid](pyramid.png)",
            "- Contract tests: see [the docs][pact].",
            "- Contract tests: see [the docs][].",
            "[pact]: ../pact.md",
            "- Write to the team: <mailto:team>",
            '- Contract tests: see <a href="guide.md">the guide</a>.',
        ], [
            "- Load tests: [not settled] (no source states a cost).",
            "- A link in code, `[text](target)`, is no link.",
            "- A placeholder such as <name of the kind> is no link.",
            "- The run takes < 1 s, and the suite > 0 s.",
        ])

    def test_no_example_holds_a_web_address(self):
        # Scenario: Eight examples in the form of the template
        # Fails when: a worked example names a web address that starts with `http://`, `https://`, `ftp://` or `www.`, bare or in a code span, which goes stale in a file of the kit
        self.assertNone(web_addresses, [
            "- Plan tests: https://developer.hashicorp.com/terraform/language/tests",
            "- The modules: <https://cuelang.org/docs/reference/modules/>",
            "- Policy checks: the docs at www.conftest.dev name them.",
            "- A test server: `http://localhost:8080`.",
            "- The files: ftp://files.example.org/data",
        ], [
            "- The guide clig.dev names the rule.",
            "- A connection string, `postgres://localhost/test`, in a code span.",
        ])

    def test_no_example_holds_a_block_quote(self):
        # Scenario: Eight examples in the form of the template
        # Fails when: a worked example holds a block quote, a line that starts with `>` or a `<blockquote>`, such as a passage copied from a page of a tool
        self.assertNone(block_quotes, [
            "> Mocks rarely match the provider.",
            "  > Mocks rarely match the provider.",
            "<blockquote>Mocks rarely match the provider.</blockquote>",
        ], [
            "- A slow suite runs in > 10 minutes.",
            "- The order of the stand-ins: real -> fake -> stub.",
            "`> snapshot` writes the output to a file.",
        ])

    def test_no_example_holds_a_passage_in_quote_marks(self):
        # Scenario: Eight examples in the form of the template
        # Fails when: a worked example puts the words of a source in quote marks, straight or curly, double or single, such as the claim that mocks rarely match
        self.assertNone(quoted_passages, [
            '- Provider behaviour: mocks return values that "rarely match".',
            "- Provider behaviour: mocks return values that “rarely match”.",
            "- Provider behaviour: mocks return values that ‘rarely match’.",
            "- Provider behaviour: mocks return values that 'rarely match'.",
        ], [
            "- Other team's service: a Pact contract.",
            "- Real users' usability: it needs people.",
            "- The team’s own service: a fake.",
            '- A filter in code: `pytest -m "not slow"`.',
            "- The `CliRunner`'s run and the tests' own interpreter.",
        ])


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
