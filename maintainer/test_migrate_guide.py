"""Text tests of the migration guide, skills/setup/MIGRATE.md, for slice S6 of config-form.

The expected values come from the delta spec config-migration (A migration guide holds one
section per version: scenarios The section of version 1 and A stale line of a copied file)
and from design.md (The migration guide and its section of version 1), and the two stale
lines from evidence/04-versioned-setup/facts.md.

The form of the guide (the writer of the guide follows it):

- One section per version, under the heading `## Version <n>`, in the order of the versions.
  The tree check reads the last such heading as the version of the guide.
- A section holds its six parts, each under a `### ` heading of its own. Each heading holds
  the words of its part: `why` (why the version exists), `still work` (whether a file of the
  version before still works), `program` (what the program does), `ask` (what the session
  asks the owner), `other files` (what the session changes in the other files that setup
  wrote) and `done` (when the migration is done).
- A rule stands in one sentence, as in maintainer/test_inbox_skill.py.

A missing guide fails each test on an assertion that names the file.
"""

import re
import unittest
from pathlib import Path

from maintainer.test_inbox_skill import has_sentence, read, sentences

REPO_ROOT = Path(__file__).resolve().parent.parent
MIGRATE = REPO_ROOT / "skills" / "setup" / "MIGRATE.md"
REL = "skills/setup/MIGRATE.md"

# The six parts of a section (config-migration: A migration guide holds one section per
# version), each as the pattern that its `### ` heading holds.
PARTS = {
    "why the version exists": r"\bwhy\b",
    "whether a file of the version before still works": r"still works?",
    "what the program does": r"\bprogram\b",
    "what the session asks the owner": r"\bask",
    "what the session changes in the other files": r"other files",
    "when the migration is done": r"\bdone\b",
}

# The two lines of the OpenSpec config that release 0.7.0 changed in the example
# (evidence/04-versioned-setup/facts.md, 1).
REMOVED_LINE = "inside OpenSpec's apply skill"
OLD_WORDS = "Apply pushes nothing"
NEW_WORDS = "The build pushes nothing"


def version_sections(text):
    """Each `## Version <n>` section of the guide, as a list of (n, body)."""
    found = list(re.finditer(r"^## Version (\d+)\s*$", text, re.M))
    out = []
    for i, m in enumerate(found):
        end = found[i + 1].start() if i + 1 < len(found) else len(text)
        body = text[m.end():end]
        nxt = re.search(r"^## ", body, re.M)
        out.append((int(m.group(1)), body[:nxt.start()] if nxt else body))
    return out


class GuideCase(unittest.TestCase):
    def setUp(self):
        self.assertTrue(MIGRATE.is_file(),
                        "%s does not exist: the setup skill holds no migration guide" % REL)
        self.text = read(MIGRATE)

    def section_of(self, version):
        sections = dict(version_sections(self.text))
        self.assertTrue(version in sections, "%s has no section `## Version %d`" % (REL, version))
        return sections[version]

    def section_one(self):
        return self.section_of(1)

    def part_of(self, version, pattern):
        """The body of the `### ` part of a section whose heading matches `pattern`."""
        body = self.section_of(version)
        found = list(re.finditer(r"^### (.+)$", body, re.M))
        for i, m in enumerate(found):
            if re.search(pattern, m.group(1), re.I):
                end = found[i + 1].start() if i + 1 < len(found) else len(body)
                return body[m.end():end]
        self.fail("the section of version %d of %s has no `### ` heading that matches %r"
                  % (version, REL, pattern))


class TestTheSectionOfVersion1(GuideCase):
    """Scenario: The section of version 1."""

    def test_the_guide_holds_one_section_per_version_in_order(self):
        numbers = [n for n, _ in version_sections(self.text)]
        self.assertTrue(numbers, "%s has no section `## Version <n>`" % REL)
        self.assertEqual(numbers, list(range(1, len(numbers) + 1)))

    def test_the_section_holds_each_of_the_six_parts(self):
        headings = re.findall(r"^### (.+)$", self.section_one(), re.M)
        for part, pattern in PARTS.items():
            with self.subTest(part=part):
                self.assertTrue([h for h in headings if re.search(pattern, h, re.I)],
                                "the section of version 1 of %s has no `### ` heading for %s"
                                % (REL, part))

    def asks_part(self):
        body = self.section_one()
        m = re.search(r"^### [^\n]*\bask[^\n]*$(.*?)(?=^### |\Z)", body, re.M | re.S | re.I)
        self.assertIsNotNone(m, "the section of version 1 of %s has no part on what the "
                             "session asks" % REL)
        return m.group(1)

    def test_the_session_asks_the_id_of_the_store(self):
        self.assertIn("`repo.openspec_store`", self.asks_part())

    def test_the_session_asks_the_place_of_the_tracker(self):
        self.assertIn("`repo.tracker.place`", self.asks_part())


class TestTheOldTextOfNoDecisionHome(GuideCase):
    """Verify finding 1 of config-form. Requirement (project-config): The offers to write a
    term or a decision follow the places: a present `repo.rules.decision_records.decision_home`
    turns the offer of a decision on. The old example wrote `No decision home.` as its default,
    and the program moves that text as it is. What the session does with it is a judgement, so
    the section of version 1 names it in one sentence with the key and the text."""

    def test_the_section_names_the_decision_home_that_says_none(self):
        self.assertTrue(
            has_sentence(self.section_one(), r"`repo\.rules\.decision_records\.decision_home`",
                         r"No decision home"),
            "no sentence of the section of version 1 of %s names "
            "`repo.rules.decision_records.decision_home` with the old text `No decision home.`"
            % REL)


class TestNoDecisionHomeMovesWithTheGlossaryOff(GuideCase):
    """Second verify finding of config-form, with the owner's answer. Requirement
    (config-migration): The first step turns five switches into places. With
    `parts.glossary_and_decision_records: off` the program removes and prints
    `rules.decision_records.decision_home`, so no decision home moves with that switch off.
    The section of version 1 says no such case."""

    def test_no_sentence_says_that_a_decision_home_moves_with_the_glossary_off(self):
        found = [s for s in sentences(self.section_one())
                 if re.search(r"decision_home", s)
                 and re.search(r"glossary_and_decision_records`?:? *`?off\b", s)
                 and re.search(r"\bmove[ds]?\b", s, re.I)]
        self.assertEqual(found, [],
                         "the section of version 1 of %s says that a decision home moves with "
                         "the old switch `parts.glossary_and_decision_records: off`" % REL)


def points(body):
    """The points of a list in a part of the guide: each line that starts with `- `."""
    return [line for line in body.splitlines() if line.startswith("- ")]


class TestADeletedNoDecisionHomeTurnsTheOfferOff(GuideCase):
    """Third fix round of config-form, finding 5 and gap 1 of the audit
    evidence/07-migration-audit/finding.md. The moved text `No decision home.` stands in a file
    whose old switch of the glossary was on, so the offer to record a decision was on before.
    The key does not now turn the offer on: deleting it turns the offer off. The point of the
    section of version 1 that names `No decision home` says so."""

    WRONG = r"\bnow turns the offer to record a decision on\b"

    def no_decision_home_points(self):
        found = [p for p in points(self.section_one()) if re.search(r"No decision home", p)]
        self.assertTrue(found, "no point of the section of version 1 of %s names the text "
                        "`No decision home.`" % REL)
        return found

    def test_no_point_says_that_the_key_now_turns_the_offer_on(self):
        found = [s for p in self.no_decision_home_points() for s in sentences(p)
                 if re.search(self.WRONG, s, re.I)]
        self.assertEqual(found, [],
                         "the point on `No decision home.` of %s says that the key now turns "
                         "the offer to record a decision on" % REL)

    def test_the_point_says_that_a_deleted_key_turns_the_offer_off(self):
        self.assertTrue(
            [p for p in self.no_decision_home_points()
             if has_sentence(p, r"\bdelet", r"\boffer\b", r"\boff\b")],
            "no sentence of the point on `No decision home.` of %s says that deleting the key "
            "turns the offer to record a decision off" % REL)


class TestARemovedAdrFolderIsShownToTheOwner(GuideCase):
    """Third fix round of config-form, finding 6 and gap 4 of the audit. The program removes
    `rules.decision_records.adr_folder` when the repo holds no folder that the old rule names.
    The section of version 1 tells the session to show that removed value to the owner and to
    ask for the folder."""

    def test_a_point_shows_a_removed_adr_folder_to_the_owner_and_asks_for_the_folder(self):
        found = [p for p in points(self.section_one())
                 if re.search(r"(?<![\w.])rules\.decision_records\.adr_folder\b", p)
                 and re.search(r"\bremoved?\b", p)
                 and has_sentence(p, r"\bshow", r"\bowner\b")
                 and has_sentence(p, r"\bask", r"\bfolder\b")]
        self.assertTrue(found,
                        "no point of the section of version 1 of %s shows a removed "
                        "`rules.decision_records.adr_folder` to the owner and asks for the "
                        "folder" % REL)


class TestTheProgramNamesTheFormsOfAnAdrFolder(GuideCase):
    """Fourth fix round of config-form, with the owner's answer after the third verify pass.
    Requirement (config-migration): The first step finds the ADR folder of the old rule. The
    step takes a folder only as a name in backticks, as a word that holds a slash, or as the
    whole text of the rule. The part of the section of version 1 on what the program does
    names those three forms in its point on `repo.adr_folder`."""

    FORMS = {
        "a name in backticks": r"\bbackticks?\b",
        "a word that holds a slash": r"\bslash\b",
        "the whole text of the rule": r"\bwhole text\b",
    }

    def program_part(self):
        body = self.section_one()
        m = re.search(r"^### [^\n]*\bprogram\b[^\n]*$(.*?)(?=^### |\Z)", body,
                      re.M | re.S | re.I)
        self.assertIsNotNone(m, "the section of version 1 of %s has no part on what the "
                             "program does" % REL)
        return m.group(1)

    def test_the_point_on_the_adr_folder_names_the_three_forms(self):
        found = [p for p in points(self.program_part()) if "`repo.adr_folder`" in p]
        self.assertTrue(found, "no point of the part on what the program does in %s names "
                        "`repo.adr_folder`" % REL)
        for form, pattern in self.FORMS.items():
            with self.subTest(form=form):
                self.assertTrue([p for p in found if re.search(pattern, p, re.I)],
                                "the point on `repo.adr_folder` of the part on what the "
                                "program does in %s does not name %s" % (REL, form))


class TestAStaleLineOfACopiedFile(GuideCase):
    """Scenario: A stale line of a copied file."""

    def test_the_section_names_the_openspec_config(self):
        self.assertIn("openspec/config.yaml", self.section_one())

    def test_the_section_names_the_line_that_went(self):
        self.assertIn(REMOVED_LINE, self.section_one())

    def test_the_section_names_the_changed_words(self):
        body = self.section_one()
        self.assertIn(OLD_WORDS, body)
        self.assertIn(NEW_WORDS, body)

    def test_the_session_shows_a_stale_line_to_the_owner_before_it_changes_one(self):
        self.assertTrue(
            has_sentence(self.section_one(), r"\bshow", r"\bowner\b", r"\bbefore\b",
                         r"\bchang"),
            "no sentence of the section of version 1 of %s shows a stale line to the owner "
            "before it changes one" % REL)


# Change idea-seams-and-program-design: version 2. The expected values come from its delta spec
# config-migration (A migration guide holds one section per version: scenarios The section of
# version 2 and The stale rules of version 2; The second step changes only the line of the
# version). The four rules of examples/openspec-config.yaml that version 2 changed are named by
# words that each rule holds, case ignored; no test asks for a whole sentence of the guide.

NEGATION = re.compile(r"\b(?:not|no longer|never|n't)\b|^\s*no\b", re.I)


class TestTheSectionOfVersion2(GuideCase):
    """Scenario: The section of version 2."""

    def test_the_section_holds_each_of_the_six_parts(self):
        headings = re.findall(r"^### (.+)$", self.section_of(2), re.M)
        for part, pattern in PARTS.items():
            with self.subTest(part=part):
                self.assertTrue([h for h in headings if re.search(pattern, h, re.I)],
                                "the section of version 2 of %s has no `### ` heading for %s"
                                % (REL, part))

    def test_the_section_says_that_a_file_of_version_1_still_works(self):
        part = self.part_of(2, PARTS["whether a file of the version before still works"])
        found = [s for s in sentences(part)
                 if re.search(r"\bversion 1\b", s, re.I) and re.search(r"still works?", s, re.I)
                 and not NEGATION.search(s)]
        self.assertTrue(found, "no sentence of the part on whether a file of the version before "
                        "still works, in the section of version 2 of %s, says that a file of "
                        "version 1 still works" % REL)

    def test_the_section_says_that_the_program_needs_no_value(self):
        self.assertTrue(
            has_sentence(self.section_of(2), r"\bprogram\b", r"\bneeds?\b",
                         r"\bno (?:\w+ )?values?\b"),
            "no sentence of the section of version 2 of %s says that the program needs no "
            "value" % REL)


class TestTheStaleRulesOfVersion2(GuideCase):
    """Scenario: The stale rules of version 2."""

    # The words of each of the four rules that version 2 changed, case ignored.
    WORDS = ["seam map", "## Interface sheet", "## Libraries", "## Docs", "small change",
             "agreed seam"]

    def test_the_section_names_the_openspec_config(self):
        body = self.section_of(2)
        self.assertTrue(re.search(r"openspec/config\.yaml|openspec-config\.yaml", body),
                        "the section of version 2 of %s names no OpenSpec config" % REL)

    def test_the_section_names_each_of_the_four_rules(self):
        body = self.section_of(2).lower()
        for words in self.WORDS:
            with self.subTest(words=words):
                self.assertIn(words.lower(), body,
                              "the section of version 2 of %s does not name %r"
                              % (REL, words))

    def test_the_session_shows_the_rules_to_the_owner_before_it_changes_one(self):
        self.assertTrue(
            has_sentence(self.section_of(2), r"\bshow", r"\bowner\b", r"\bbefore\b",
                         r"\bchang"),
            "no sentence of the section of version 2 of %s shows a stale rule to the owner "
            "before it changes one" % REL)


# Change wider-research-rule: version 3. The expected values come from its delta spec
# config-migration (A migration guide holds one section per version: scenarios The section of
# version 3 and The stale rules of version 3; The third step changes only the line of the
# version). The two rules of examples/openspec-config.yaml that version 3 changed are the rule on
# the Slices section (`rules.design`) and the rule on a change with no Slices section
# (`rules.tasks`), both for the field `Evidence:`. They are named by words that each rule holds,
# case ignored; no test asks for a whole sentence of the guide.


class TestTheSectionOfVersion3(GuideCase):
    """Scenario: The section of version 3."""

    def test_the_section_holds_each_of_the_six_parts(self):
        headings = re.findall(r"^### (.+)$", self.section_of(3), re.M)
        for part, pattern in PARTS.items():
            with self.subTest(part=part):
                self.assertTrue([h for h in headings if re.search(pattern, h, re.I)],
                                "the section of version 3 of %s has no `### ` heading for %s"
                                % (REL, part))

    def test_the_section_says_that_a_file_of_version_1_or_2_still_works(self):
        part = self.part_of(3, PARTS["whether a file of the version before still works"])
        found = [s for s in sentences(part)
                 if re.search(r"\bversions? 1\b", s, re.I) and re.search(r"\b2\b", s)
                 and re.search(r"still works?", s, re.I) and not NEGATION.search(s)]
        self.assertTrue(found, "no sentence of the part on whether a file of the version before "
                        "still works, in the section of version 3 of %s, says that a file of "
                        "version 1 or 2 still works" % REL)

    def test_the_section_says_that_the_program_needs_no_value(self):
        self.assertTrue(
            has_sentence(self.section_of(3), r"\bprogram\b", r"\bneeds?\b",
                         r"\bno (?:\w+ )?values?\b"),
            "no sentence of the section of version 3 of %s says that the program needs no "
            "value" % REL)


class TestTheStaleRulesOfVersion3(GuideCase):
    """Scenario: The stale rules of version 3."""

    def test_the_section_names_the_openspec_config(self):
        body = self.section_of(3)
        self.assertTrue(re.search(r"openspec/config\.yaml|openspec-config\.yaml", body),
                        "the section of version 3 of %s names no OpenSpec config" % REL)

    def test_the_section_names_the_field(self):
        self.assertIn("`Evidence:`", self.section_of(3),
                      "the section of version 3 of %s does not name the field `Evidence:`" % REL)

    def test_the_section_names_the_rule_on_the_slices_section(self):
        body = self.section_of(3)
        # The rule of `rules.design` that gives the `## Slices` section its slice blocks.
        body = re.sub(r"\bno (?:`## )?Slices`? section\b", "", body, flags=re.I)
        self.assertTrue(re.search(r"## Slices|\bSlices section\b|\bslice blocks?\b|"
                                  r"\bdesign rule\b|`rules\.design`", body, re.I),
                        "the section of version 3 of %s does not name the rule on the Slices "
                        "section" % REL)

    def test_the_section_names_the_rule_on_a_change_with_no_slices_section(self):
        body = self.section_of(3)
        # The rule of `rules.tasks` on the line of a change with no Slices section.
        self.assertTrue(re.search(r"\bno (?:`## )?Slices`? section\b", body, re.I),
                        "the section of version 3 of %s does not name the rule on a change "
                        "with no Slices section" % REL)

    def test_the_session_shows_the_rules_to_the_owner_before_it_changes_one(self):
        self.assertTrue(
            has_sentence(self.section_of(3), r"\bshow", r"\bowner\b", r"\bbefore\b",
                         r"\bchang"),
            "no sentence of the section of version 3 of %s shows a stale rule to the owner "
            "before it changes one" % REL)


# Change workspace: version 4. The expected values come from its delta spec config-migration (A
# migration guide holds one section per version: scenario The section of version 4; The step to
# version 4: version 4 exists because the block `workspace` gained the optional key
# `openspec_store`, the step changes no key and no value and needs no value, and a file of
# version 1, 2 or 3 still works).


class TestTheSectionOfVersion4(GuideCase):
    """Scenario: The section of version 4."""

    def test_the_section_holds_each_of_the_six_parts(self):
        headings = re.findall(r"^### (.+)$", self.section_of(4), re.M)
        for part, pattern in PARTS.items():
            with self.subTest(part=part):
                self.assertTrue([h for h in headings if re.search(pattern, h, re.I)],
                                "the section of version 4 of %s has no `### ` heading for %s"
                                % (REL, part))

    def test_the_section_says_why_the_version_exists(self):
        # The step to version 4: the block `workspace` gained the optional key
        # `openspec_store`.
        part = self.part_of(4, PARTS["why the version exists"])
        self.assertTrue(re.search(r"`workspace\.openspec_store`|`openspec_store`", part),
                        "the part on why version 4 exists, in %s, does not name the key "
                        "`workspace.openspec_store`" % REL)

    def test_the_section_says_that_a_file_of_version_1_2_or_3_still_works(self):
        part = self.part_of(4, PARTS["whether a file of the version before still works"])
        found = [s for s in sentences(part)
                 if re.search(r"\bversions? 1\b", s, re.I) and re.search(r"\b2\b", s)
                 and re.search(r"\b3\b", s) and re.search(r"still works?", s, re.I)
                 and not NEGATION.search(s)]
        self.assertTrue(found, "no sentence of the part on whether a file of the version before "
                        "still works, in the section of version 4 of %s, says that a file of "
                        "version 1, 2 or 3 still works" % REL)

    def test_the_section_says_that_the_program_needs_no_value(self):
        self.assertTrue(
            has_sentence(self.section_of(4), r"\bprogram\b", r"\bneeds?\b",
                         r"\bno (?:\w+ )?values?\b"),
            "no sentence of the section of version 4 of %s says that the program needs no "
            "value" % REL)


# Change workspace, slice S2: the cleanup of version 4. The expected values come from its delta
# spec config-migration (A migration guide holds one section per version: scenario The cleanup of
# version 4) and from the block "The migration guide" of the interface sheet in its design: the
# trial run with `--kind workspace --dry-run`, the whole list to the owner, one yes, the run with
# `--yes`, and the question on an `openspec/` folder that the program refuses.

DRY_RUN = r"--kind workspace --dry-run\b"
YES_RUN = r"--yes\b"


class TestTheCleanupOfVersion4(GuideCase):
    """Scenario: The cleanup of version 4."""

    def first_sentence(self, found, after, what):
        """The index of the first sentence at or after `after` that `found` accepts."""
        all_sentences = sentences(self.section_of(4))
        for index in range(after, len(all_sentences)):
            if found(all_sentences[index]):
                return index
        self.fail("no sentence of the section of version 4 of %s %s" % (REL, what))

    def test_the_trial_run_in_a_folder_that_setup_names_a_workspace(self):
        self.assertTrue(
            has_sentence(self.section_of(4), DRY_RUN, r"\bsetup\b", r"\bworkspace\b"),
            "no sentence of the section of version 4 of %s says to run the program with "
            "`--kind workspace --dry-run` in a folder that setup names a workspace" % REL)

    def test_the_owner_sees_the_whole_list(self):
        self.assertTrue(
            has_sentence(self.section_of(4), r"\bshow", r"\bowner\b", r"\bwhole list\b"),
            "no sentence of the section of version 4 of %s says to show the owner the whole "
            "list" % REL)

    def test_the_session_asks_one_yes(self):
        self.assertTrue(
            has_sentence(self.section_of(4), r"\bask", r"\bone yes\b"),
            "no sentence of the section of version 4 of %s says to ask one yes" % REL)

    def test_the_order_is_trial_run_whole_list_one_yes_then_the_run_with_yes(self):
        # The trial run comes first, then the whole list to the owner, then one yes, and only
        # then the run with `--yes`.
        trial = self.first_sentence(lambda s: re.search(DRY_RUN, s), 0,
                                    "names the trial run with `--kind workspace --dry-run`")
        shown = self.first_sentence(
            lambda s: re.search(r"\bshow", s, re.I) and re.search(r"\bwhole list\b", s, re.I),
            trial, "after the trial run shows the owner the whole list")
        asked = self.first_sentence(lambda s: re.search(r"\bone yes\b", s, re.I), shown,
                                    "after the whole list asks one yes")
        self.first_sentence(
            lambda s: re.search(YES_RUN, s) and not re.search(r"needs: --yes", s)
            and re.search(r"\brun\b", s, re.I),
            asked, "after the one yes runs the program with `--yes`")

    def test_the_session_asks_whether_to_keep_a_refused_openspec_folder(self):
        self.assertTrue(
            has_sentence(self.section_of(4), r"\bask", r"\bowner\b", r"\bkeep",
                         r"`openspec/`", r"\brefus|\bexits? 1\b"),
            "no sentence of the section of version 4 of %s says to ask the owner whether to "
            "keep an `openspec/` folder that the program refuses" % REL)


# Change build-stages-and-tests: version 5. The expected values come from its delta spec
# config-migration (A migration guide holds one section per version: scenario The section of
# version 5; The fifth step changes only the line of the version: version 5 exists because the
# block `repo` gained four optional keys, `commands.test_scope`, `property_tool`, `test_strategy`
# and `program_design`, the step needs no value, and a file of version 1 to 4 still works). A key
# counts as named in its full form, such as `repo.property_tool`, or in its form under the block
# `repo`, such as `property_tool`, as the test of version 4 accepts `openspec_store`; a key under
# it, such as `repo.program_design.errors`, names it too.

KEYS_OF_VERSION_5 = {
    "repo.commands.test_scope": r"`(?:repo\.)?commands\.test_scope[`.]",
    "repo.property_tool": r"`(?:repo\.)?property_tool`",
    "repo.test_strategy": r"`(?:repo\.)?test_strategy`",
    "repo.program_design": r"`(?:repo\.)?program_design[`.]",
}


class TestTheSectionOfVersion5(GuideCase):
    """Scenario: The section of version 5."""

    def test_the_section_holds_each_of_the_six_parts(self):
        # Scenario: The section of version 5
        # Fails when: the guide has no section `## Version 5`, or the section lacks a `### `
        # heading for one of the six parts
        headings = re.findall(r"^### (.+)$", self.section_of(5), re.M)
        for part, pattern in PARTS.items():
            with self.subTest(part=part):
                self.assertTrue([h for h in headings if re.search(pattern, h, re.I)],
                                "the section of version 5 of %s has no `### ` heading for %s"
                                % (REL, part))

    def test_the_part_on_why_names_the_four_new_optional_keys(self):
        # Scenario: The section of version 5
        # Fails when: the part on why version 5 exists leaves out one of the four new keys, or
        # does not say that they are optional
        part = self.part_of(5, PARTS["why the version exists"])
        for key, pattern in KEYS_OF_VERSION_5.items():
            with self.subTest(key=key):
                self.assertTrue(re.search(pattern, part),
                                "the part on why version 5 exists, in %s, does not name the key "
                                "`%s`" % (REL, key))
        self.assertTrue(re.search(r"\boptional\b", part, re.I),
                        "the part on why version 5 exists, in %s, does not say that the new "
                        "keys are optional" % REL)

    def test_the_section_says_that_a_file_of_version_1_2_3_or_4_still_works(self):
        # Scenario: The section of version 5
        # Fails when: the part on whether a file of the version before still works leaves out
        # version 4, or says that such a file no longer works
        part = self.part_of(5, PARTS["whether a file of the version before still works"])
        found = [s for s in sentences(part)
                 if re.search(r"\bversions? 1\b", s, re.I) and re.search(r"\b2\b", s)
                 and re.search(r"\b3\b", s) and re.search(r"\b4\b", s)
                 and re.search(r"still works?", s, re.I) and not NEGATION.search(s)]
        self.assertTrue(found, "no sentence of the part on whether a file of the version before "
                        "still works, in the section of version 5 of %s, says that a file of "
                        "version 1, 2, 3 or 4 still works" % REL)

    def test_the_section_says_that_the_program_needs_no_value(self):
        # Scenario: The section of version 5
        # Fails when: no sentence of the section of version 5 says that the program needs no
        # value for the step
        self.assertTrue(
            has_sentence(self.section_of(5), r"\bprogram\b", r"\bneeds?\b",
                         r"\bno (?:\w+ )?values?\b"),
            "no sentence of the section of version 5 of %s says that the program needs no "
            "value" % REL)


# Change tracking-item: version 6. The expected values come from its delta spec config-migration
# (A migration guide holds one section per version: scenario The section of version 6; The step
# to version 6: version 6 exists because the block `workspace` gained the optional key
# `tracker`, the step needs no value, and a file of version 1 to 5 still works) and from the
# block "The migration guide" of the interface sheet in its design: the section `## Version 6`,
# in the six parts of every section. The key counts as named as `workspace.tracker`, or as a key
# under it, such as `workspace.tracker.place`. A file of version 1 to 5 counts as named in the
# words `1 to 5`, or with each of the versions 1, 2, 3, 4 and 5 in the sentence.


def names_versions_1_to_5(sentence):
    """True when the sentence names the versions 1 to 5: `version 1 to 5`, `versions 1 to 5`, or
    `version 1` with 2, 3, 4 and 5."""
    if re.search(r"\bversions? 1 to 5\b", sentence, re.I):
        return True
    return bool(re.search(r"\bversions? 1\b", sentence, re.I)
                and all(re.search(r"\b%d\b" % n, sentence) for n in (2, 3, 4, 5)))


class TestTheSectionOfVersion6(GuideCase):
    """Scenario: The section of version 6."""

    def test_the_section_holds_each_of_the_six_parts(self):
        # Scenario: The section of version 6
        # Fails when: the guide has no section `## Version 6`, or the section lacks a `### `
        # heading for one of the six parts
        headings = re.findall(r"^### (.+)$", self.section_of(6), re.M)
        for part, pattern in PARTS.items():
            with self.subTest(part=part):
                self.assertTrue([h for h in headings if re.search(pattern, h, re.I)],
                                "the section of version 6 of %s has no `### ` heading for %s"
                                % (REL, part))

    def test_the_part_on_why_names_the_tracker_of_a_workspace(self):
        # Scenario: The section of version 6
        # Fails when: the part on why version 6 exists does not name the key
        # `workspace.tracker`, or does not say that it is optional
        # The step to version 6: the block `workspace` gained the optional key `tracker`.
        part = self.part_of(6, PARTS["why the version exists"])
        self.assertTrue(re.search(r"`workspace\.tracker[`.]", part),
                        "the part on why version 6 exists, in %s, does not name the key "
                        "`workspace.tracker`" % REL)
        self.assertTrue(re.search(r"\boptional\b", part, re.I),
                        "the part on why version 6 exists, in %s, does not say that the new key "
                        "is optional" % REL)

    def test_the_section_says_that_a_file_of_version_1_to_5_still_works(self):
        # Scenario: The section of version 6
        # Fails when: the part on whether a file of the version before still works leaves out
        # version 5, or says that such a file no longer works
        part = self.part_of(6, PARTS["whether a file of the version before still works"])
        found = [s for s in sentences(part)
                 if names_versions_1_to_5(s) and re.search(r"still works?", s, re.I)
                 and not NEGATION.search(s)]
        self.assertTrue(found, "no sentence of the part on whether a file of the version before "
                        "still works, in the section of version 6 of %s, says that a file of "
                        "version 1 to 5 still works" % REL)

    def test_the_section_says_that_the_program_needs_no_value(self):
        # Scenario: The section of version 6
        # Fails when: no sentence of the section of version 6 says that the program needs no
        # value for the step
        self.assertTrue(
            has_sentence(self.section_of(6), r"\bprogram\b", r"\bneeds?\b",
                         r"\bno (?:\w+ )?values?\b"),
            "no sentence of the section of version 6 of %s says that the program needs no "
            "value" % REL)


if __name__ == "__main__":
    unittest.main()
