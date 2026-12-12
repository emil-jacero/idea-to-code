"""Text tests of the setup skill for slice S6 of the change config-form.

The seam is the text of skills/setup/SKILL.md and skills/setup/CONVERT.md (and, for the
comments of the owner, skills/setup/MIGRATE.md). No test runs a session.

The expected values come from the delta specs of the change: setup-command (Setup migrates a
repo that is behind, Setup asks before it migrates the workspace file, Setup can run again at
any time, Setup writes the current version, Setup asks the places of a repo, Setup asks each
choice and writes the answer, Setup moves the rules of the old places, Setup is no step of a
run, Setup asks the default autonomy) and project-config (Idea and setup convert the old
places, A key in both places is put to the owner), and from design.md.

The contract (the writer of the skill follows it):

- A rule stands in one sentence. A sentence ends at a full stop, at a question or
  exclamation mark, or at the end of a line. A test looks for one sentence that holds every
  key pattern of its rule, case ignored.
- Setup runs the migration program as `migrate_config.py --root`, gives a needed value with
  `--set`, and shows the moves of the workspace file with `--dry-run`.
- The skill says migration and migrate, never mend.
- A test whose name starts with `test_guard_` holds before the change by design.
"""

import re
import unittest
from pathlib import Path

from maintainer.test_inbox_skill import has_sentence, read, sentences

REPO_ROOT = Path(__file__).resolve().parent.parent
SETUP = REPO_ROOT / "skills" / "setup"
SETUP_SKILL = SETUP / "SKILL.md"
CONVERT = SETUP / "CONVERT.md"
MIGRATE = SETUP / "MIGRATE.md"

# A key of the old form of i2c.yaml: a key of the blocks `parts` and `agents`, the old key of
# the workspace block, and a key of `gates`, `commands` or `rules` that does not stand under
# `repo.` (design.md, Each key stands with its subject). A file name is no key, so a word
# before the extension of a file, as in `examples/project-rules.md`, is not one
# (project-config: The kit names only keys of the current form). Nor is `commands.jsonl`, the
# log of the runner in the run folder (command-runner: The runner logs each run in the run
# folder).
NOT_A_FILE = r"(?!(?:md|jsonl?|ya?ml|py|html|txt)\b)"
OLD_KEY = re.compile(r"\b(parts|agents)\." + NOT_A_FILE + r"[a-z_]"
                     r"|\bworkspace\.(plannotator|review_tool)"
                     r"|(?<![\w.])(gates|commands|rules)\." + NOT_A_FILE + r"[a-z_]")

# The four places of a repo (setup-command: Setup asks the places of a repo).
PLACES = ["repo.glossary", "repo.adr_folder", "repo.openspec_store", "repo.tracker"]


def section(text, heading):
    """The body of the `## heading` section, up to the next `## ` heading ('' when missing)."""
    m = re.search(r"^## " + re.escape(heading) + r"\s*$(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1) if m else ""


def old_keys(text):
    return ["%d: %s" % (n, line.strip()) for n, line in enumerate(text.splitlines(), 1)
            if OLD_KEY.search(line)]


class TestTheOldKeyPattern(unittest.TestCase):
    """Requirement (project-config): The kit names only keys of the current form."""

    def test_guard_a_key_of_the_old_form_is_found(self):
        # Scenario: An old key in a skill.
        self.assertTrue(old_keys("Set `parts.specs` to on."))

    def test_guard_a_file_name_is_no_key(self):
        # The kit keeps the file examples/project-rules.md, and its name is no key.
        self.assertFalse(old_keys("Copy `examples/project-rules.md` into the repo."))


class SetupSkillCase(unittest.TestCase):
    def setUp(self):
        self.text = read(SETUP_SKILL)
        self.end = section(self.text, "The end")

    def assertRule(self, *patterns, text=None, where="skills/setup/SKILL.md"):
        self.assertTrue(has_sentence(self.text if text is None else text, *patterns),
                        "no sentence of %s holds all of %s" % (where, patterns))


class TestSetupMigratesARepoThatIsBehind(SetupSkillCase):
    """Requirement: Setup migrates a repo that is behind."""

    def test_setup_runs_the_migration_program(self):
        # Scenario: An old file is migrated.
        self.assertRule(r"migrate_config\.py --root")

    def test_setup_migrates_a_file_from_before_the_version_or_behind(self):
        # Scenario: An old file is migrated; Scenario: A run after a plugin update.
        self.assertRule(r"before the version|behind", r"migrat")

    def test_setup_reads_the_sections_of_the_guide_for_the_versions_in_between(self):
        self.assertRule(r"MIGRATE\.md", r"section", r"version")

    def test_setup_asks_no_question_for_a_key_that_only_moves(self):
        # Scenario: An old file is migrated: setup asked no question for these keys.
        self.assertRule(r"only moves", r"no question")

    def test_setup_asks_one_question_for_each_value_that_the_program_needs(self):
        # Scenario: A value that only the owner knows.
        self.assertRule(r"exits? 3|value that (it|the program) needs|values? (that )?the program needs",
                        r"one question")

    def test_setup_runs_the_program_again_with_the_answers(self):
        # Scenario: A value that only the owner knows: i2c.yaml then holds the answer.
        self.assertRule(r"--set", r"again")

    def test_the_end_lists_each_change_of_the_migration(self):
        # Scenario: An old file is migrated: its last answer lists both changes.
        self.assertTrue(self.end, "skills/setup/SKILL.md has no section `## The end`")
        self.assertRule(r"each change", r"migration", text=self.end,
                        where="the section The end of skills/setup/SKILL.md")

    def test_a_comment_of_the_owner_goes_back_at_its_new_key(self):
        # Scenario: A comment of the owner. The rule may stand in the skill or in the guide.
        text = self.text + "\n" + read(MIGRATE)
        self.assertTrue(has_sentence(text, r"comment", r"\bback\b", r"new key"),
                        "no sentence of skills/setup/SKILL.md or skills/setup/MIGRATE.md puts a "
                        "printed comment back at its new key")

    def test_the_end_names_a_comment_whose_key_is_gone(self):
        # Scenario: A comment of the owner: named in the last answer when the key is gone.
        self.assertRule(r"comment", r"\bgone\b|removed", text=self.end,
                        where="the section The end of skills/setup/SKILL.md")

    def test_the_skill_says_migration_and_never_mend(self):
        # Removed requirement: Setup mends the old keys. The word of the change is migration.
        self.assertNotRegex(self.text, r"(?i)\bmend")


class TestSetupAsksBeforeItMigratesTheWorkspaceFile(SetupSkillCase):
    """Requirement: Setup asks before it migrates the workspace file."""

    def test_setup_shows_the_moves_of_the_workspace_file_with_a_dry_run(self):
        # Scenario: An old workspace file: setup shows the line global.plannotator: on.
        self.assertRule(r"--dry-run", r"workspace file")

    def test_setup_asks_for_a_yes_before_the_program_writes_the_workspace_file(self):
        # Scenario: An old workspace file: it asks for a yes before it changes that file.
        self.assertRule(r"\byes\b", r"before", r"workspace file")

    def test_the_dry_run_comes_before_the_yes(self):
        # The order of two acts: show the moves first, then ask for the yes. Both stand in The
        # migration: the kind of the folder names a workspace file too, for the conversion of a
        # repo with a workspace file, which has a yes of its own.
        text = section(self.text, "The migration")
        dry = [s for s in sentences(text) if "--dry-run" in s and "workspace file" in s]
        self.assertTrue(dry, "no sentence of The migration names `--dry-run` and the workspace "
                        "file")
        yes = [s for s in sentences(text)
               if re.search(r"(?i)\byes\b", s) and re.search(r"(?i)workspace file", s)]
        self.assertTrue(yes, "no sentence of The migration asks for a yes on the workspace file")
        self.assertLessEqual(text.index(dry[0]), text.index(yes[0]))

    def test_guard_on_a_no_the_workspace_file_stays_as_it_is(self):
        # Guard (Scenario: The owner says no): the rule of the old mend stays: the workspace file holds the same bytes as before.
        self.assertRule(r"\bon a no\b", r"workspace file", r"as it is|leave|unchanged")

    def test_the_end_names_a_workspace_file_that_was_left(self):
        # Scenario: The owner says no: the last answer of setup names it.
        self.assertRule(r"workspace file", r"\bno\b|left|not migrated", text=self.end,
                        where="the section The end of skills/setup/SKILL.md")


class TestSetupCanRunAgain(SetupSkillCase):
    """Requirement: Setup can run again at any time; Setup is no step of a run."""

    def test_a_run_in_a_current_repo_changes_no_file_and_asks_no_question(self):
        # Scenario: A second run right after the first.
        self.assertRule(r"\bcurrent\b", r"no question")
        self.assertRule(r"\bcurrent\b", r"changes? no (file|key)|changes nothing")

    def test_setup_runs_a_second_time_shows_the_values_says_current_and_names_how_to_change(self):
        # Scenario: Setup runs a second time.
        self.assertRule(r"show the values")
        self.assertRule(r"\bsay", r"repo is current")
        self.assertRule(r"how to change", r"one choice|a choice")

    def test_a_second_run_no_longer_asks_which_choice_to_change(self):
        # Scenario: Setup runs a second time: it asks no question.
        self.assertNotRegex(self.text, r"(?i)ask which choice to change")

    def test_guard_setup_makes_no_run(self):
        # Guard (Requirement: Setup is no step of a run).
        self.assertRule(r"creates no run folder and writes no run event")

    def test_guard_the_input_names_plannotator_as_a_choice(self):
        # Guard (Scenario: Text after the command).
        para = next((p for p in re.split(r"\n\s*\n", self.text)
                     if p.startswith("The input may name a choice")), "")
        self.assertIn("`plannotator`", para)
        self.assertNotIn("review tool", para)


class TestSetupWritesTheCurrentVersion(SetupSkillCase):
    """Requirement: Setup writes the current version."""

    def test_the_first_write_puts_version_5_as_the_first_line(self):
        # Scenario: A fresh repo
        # Fails when: the setup skill writes a first line other than `version: 5` into the
        # first `i2c.yaml` of a repo
        # The first line is the line of the current version, `version: 5` (change
        # build-stages-and-tests).
        self.assertRule(r"`version: 5`", r"first line")

    def test_the_conversion_writes_version_5_as_the_first_line(self):
        # Scenario: A fresh repo
        # Fails when: the conversion of the old places writes a first line other than
        # `version: 5`
        # The requirement: the conversion of the old places does the same as setup.
        self.assertRule(r"`version: 5`", r"first line", text=read(CONVERT),
                        where="skills/setup/CONVERT.md")

    def test_no_text_writes_an_older_version_as_the_first_line(self):
        # Scenario: A fresh repo
        # Fails when: a sentence of SKILL.md or CONVERT.md still names `version: 4` or an
        # older version as the first line of a file
        # The requirement: each file that setup or the conversion creates holds the current
        # version. No sentence of SKILL.md or CONVERT.md still names `version: 1` to
        # `version: 4` as the first line.
        for where, text in (("skills/setup/SKILL.md", self.text),
                            ("skills/setup/CONVERT.md", read(CONVERT))):
            for old in ("1", "2", "3", "4"):
                with self.subTest(text=where, version=old):
                    self.assertFalse(has_sentence(text, r"`version: %s`" % old, r"first line"),
                                     "a sentence of %s still names `version: %s` as the first "
                                     "line" % (where, old))


class TestSetupAsksThePlaces(SetupSkillCase):
    """Requirement: Setup asks the places of a repo."""

    def test_setup_asks_each_of_the_four_places(self):
        for key in PLACES:
            with self.subTest(key=key):
                self.assertRegex(self.text, r"`%s`" % re.escape(key))

    def test_each_place_offers_none_and_none_writes_no_key(self):
        # Scenario: The repo has no store.
        self.assertRule(r"\bnone\b", r"no key")

    def test_the_glossary_is_written_as_a_text(self):
        # Scenario: The repo has a glossary: repo.glossary: "GLOSSARY.md".
        self.assertIn('`repo.glossary: "GLOSSARY.md"`', self.text)

    def test_the_skill_names_no_key_of_the_old_form(self):
        hits = old_keys(self.text)
        self.assertFalse(hits, "skills/setup/SKILL.md names a key of the old form:\n" + "\n".join(hits[:8]))


class TestSetupAsksEachChoice(SetupSkillCase):
    """Requirement: Setup asks each choice and writes the answer."""

    def test_an_answer_equal_to_the_default_is_written(self):
        # Scenario: An answer equals the default.
        self.assertIn("`repo.rules.pull_request.word_cap: 250`", self.text)

    def test_guard_the_attribution_line(self):
        # Guard (Scenario: The attribution line).
        self.assertRule(r"no attribution line", r"`Attribution:`|Attribution:")

    def test_guard_the_check_script_runs_after_each_write(self):
        # Guard: the check script runs after each write of i2c.yaml.
        self.assertRule(r"after each write of `i2c\.yaml`")


class TestSetupWritesNoKeyForAPartThatIsAbsent(SetupSkillCase):
    """Verify finding 1 of config-form. Requirements (project-config): A key that names a place
    or a command is the switch of its part (`repo.rules.release.releases` is one); The offers
    to write a term or a decision follow the places (a present
    `repo.rules.decision_records.decision_home` turns the offer of a decision on). So when the
    owner's answer is that the repo has no such rule, setup writes no key: the answer to keep
    the defaults of a section must not write such a key with a text that says there is none.
    Each rule stands in one sentence that names the key, the answer none and no key."""

    def test_none_on_the_rule_on_releases_writes_no_key(self):
        self.assertRule(r"`repo\.rules\.release\.releases`", r"\bnone\b", r"no key")

    def test_none_on_the_decision_home_writes_no_key(self):
        self.assertRule(r"`repo\.rules\.decision_records\.decision_home`", r"\bnone\b",
                        r"no key")


class TestSetupAsksTheDefaultAutonomy(SetupSkillCase):
    """Requirement: Setup asks the default autonomy."""

    def autonomy_sentences(self):
        return [s for s in sentences(self.text) if "global.autonomy" in s]

    def test_setup_asks_global_autonomy_with_the_three_values(self):
        # Scenario: The owner takes the default.
        hits = [s for s in self.autonomy_sentences()
                if all("`%s`" % v in s for v in ("step", "run", "chief"))]
        self.assertTrue(hits, "no sentence names `global.autonomy` with `step`, `run` and `chief`")

    def test_step_is_the_recommended_autonomy(self):
        text = "\n".join(self.autonomy_sentences())
        self.assertRegex(text, r"(?is)recommend\w*[^.]{0,40}`step`|`step`[^.]{0,40}recommend")

    def test_guard_chief_needs_claude_code_and_plannotator(self):
        # Guard (Scenario: The owner takes the default): the note stays.
        self.assertRule(r"`chief`", r"Claude Code", r"Plannotator")

    def test_setup_writes_no_models_block(self):
        # Scenario: The owner takes the default: i2c.yaml holds no global.models.
        self.assertRule(r"no `global\.models`")

    def test_a_file_with_no_autonomy_is_well_formed(self):
        # Scenario: A repo from before the block.
        self.assertRule(r"no `global\.autonomy`", r"well formed")

    def test_setup_asks_no_question_on_a_missing_autonomy(self):
        # Scenario: A repo from before the block: setup asks no question on the autonomy.
        self.assertRule(r"no `global\.autonomy`", r"no question|not stop|does not ask")


class TestTheConversion(unittest.TestCase):
    """Requirements: Setup moves the rules of the old places; Idea and setup convert the old
    places; A key in both places is put to the owner."""

    def setUp(self):
        self.text = read(CONVERT)

    def table_keys(self):
        """The first code span of the second cell of each row of the table of old lines."""
        keys = []
        for line in self.text.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) != 2 or set(cells[1]) <= set("-") or cells[1].startswith("Key"):
                continue
            m = re.search(r"`([^`]+)`", cells[1])
            if m:
                keys.append((cells[0], m.group(1)))
        return keys

    def test_each_old_line_moves_under_repo(self):
        rows = self.table_keys()
        self.assertTrue(rows, "skills/setup/CONVERT.md holds no table of the old lines")
        for old, key in rows:
            with self.subTest(old=old):
                self.assertTrue(key.startswith("repo."), "%s moves to `%s`" % (old, key))

    def test_a_rule_of_commit_moves_under_repo_rules_commit(self):
        # Scenario: Idea finds a rules file.
        self.assertIn("`repo.rules.commit.<label>`", self.text)

    def test_a_point_of_pull_request_rules_moves_under_repo_rules_pull_request(self):
        # Scenario: A repo set up the old way: Word cap: 300 -> repo.rules.pull_request.word_cap.
        self.assertIn("`repo.rules.pull_request.<label>`", self.text)

    def test_the_conversion_names_no_key_of_the_old_form(self):
        hits = old_keys(self.text)
        self.assertFalse(hits, "skills/setup/CONVERT.md names a key of the old form:\n" + "\n".join(hits[:8]))

    def test_the_conversion_writes_no_parts_block(self):
        self.assertNotRegex(self.text, r"`parts` block")

    def test_guard_a_key_in_both_places_is_one_question_and_no_value_changes(self):
        # Guard (Scenario: A key stands in both places).
        self.assertTrue(has_sentence(self.text, r"change neither value before the answer"))
        self.assertTrue(has_sentence(self.text, r"one question", r"idea-to-code:grilling"))

    def test_guard_setup_runs_the_conversion_first_and_asks_one_question(self):
        # Guard (Scenario: A repo set up the old way: setup shows the converted values).
        text = read(SETUP_SKILL)
        self.assertTrue(has_sentence(text, r"run the conversion first"))
        self.assertTrue(has_sentence(text, r"the converted values in one list"))
        self.assertTrue(has_sentence(text, r"keep them all, or go through them one by one"))


if __name__ == "__main__":
    unittest.main()
