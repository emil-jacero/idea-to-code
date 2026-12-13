"""Text tests of the skills that read the block `repo`, slice S8 of the change config-form.

The seam is the text of the skill files under skills/. No test runs a session. The tree check
part of the seam is in maintainer/test_switch_order.py and maintainer/test_idea_skill.py, and
the commit skill's rule on releases is in maintainer/test_commit_release_switch.py.

The expected values come from the delta spec of the project config: the requirements "A key
that names a place or a command is the switch of its part", "The offers to write a term or a
decision follow the places", "Six rules sections stand in the config file", "The commands and
the gates stand in the config file" and the scenario "No word cap in the file", and from
design.md (Each key stands with its subject; A key that names a place or a command is its own
switch; The offers to write a term or a decision follow the places). The slice's Done when
line: no file under skills/ names a key of the old form, apart from the migration program and
its guide.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line. A test looks for one sentence that holds every key pattern of
  its rule, case ignored.
- A key of the old form is the pattern `OLD_KEY` of maintainer/test_setup_choices.py, the one
  meaning of the kit: a key of the blocks `parts` and `agents`, `workspace.plannotator` or
  `workspace.review_tool`, and a key of `gates`, `commands` or `rules` with no `repo.` in
  front. A file name is no key, as `commands.jsonl`, the log of the runner.
- In a Python file under skills/, only the string literals and the comments are searched, so a
  key in a message or a comment counts, and code such as `commands.add_parser` does not.
- A test whose name starts with `test_guard_` holds before the change by design.
"""

import io
import re
import tokenize
import unittest
from pathlib import Path

from maintainer.test_inbox_skill import has_sentence, read
from maintainer.test_setup_choices import OLD_KEY

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
COMMIT = SKILLS / "commit" / "SKILL.md"
PR = SKILLS / "pr" / "SKILL.md"
CODE_REVIEW = SKILLS / "code-review" / "SKILL.md"
DOMAIN = SKILLS / "domain-modeling" / "SKILL.md"
SLICE_BUILD = SKILLS / "slice-build" / "SKILL.md"
VERIFY = SKILLS / "verify" / "SKILL.md"

# The migration program and its guide name the old keys that they move.
LEFT_OUT = {"skills/setup/migrate_config.py", "skills/setup/MIGRATE.md"}

# The token kinds of a Python file that hold words for a reader: strings and comments.
TEXT_TOKENS = {tokenize.STRING, tokenize.COMMENT}
if hasattr(tokenize, "FSTRING_MIDDLE"):
    TEXT_TOKENS.add(tokenize.FSTRING_MIDDLE)

# A block of the old form, read as a block: "the `rules` block of `i2c.yaml`".
OLD_BLOCK = re.compile(r"`(parts|agents|gates|commands|rules)` block")
# The switch of the check scripts in words: "the check scripts are on".
CHECK_SCRIPTS_SWITCH = re.compile(r"check scripts? (are|is) (on|off)", re.I)
# The no-offer words of the domain-modeling skill.
NO_OFFER = r"\boffers? no\b|\bno offer\b|\bmakes? no offer\b|\bno capture\b"


def python_text_lines(text):
    """The (line number, line) pairs of the strings and comments of a Python text."""
    out = []
    for tok in tokenize.generate_tokens(io.StringIO(text).readline):
        if tok.type in TEXT_TOKENS:
            for n, line in enumerate(tok.string.splitlines(), tok.start[0]):
                out.append((n, line))
    return out


def text_lines(path, text):
    if path.suffix == ".py":
        return python_text_lines(text)
    return list(enumerate(text.splitlines(), 1))


def skill_files():
    """Each text file under skills/, with its path from the repo root, but the two left out."""
    for path in sorted(SKILLS.rglob("*")):
        rel = path.relative_to(REPO_ROOT).as_posix()
        if not path.is_file() or rel in LEFT_OUT or "__pycache__" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        yield rel, path, text


def assert_names(case, path, phrase, present=True):
    """Assert that the file names the phrase (or not), with a short message."""
    rel = Path(path).relative_to(REPO_ROOT).as_posix()
    if present:
        case.assertTrue(phrase in read(path), "%s does not name %s" % (rel, phrase))
    else:
        case.assertFalse(phrase in read(path), "%s still names %s" % (rel, phrase))


def hits(pattern):
    """Each line of a file under skills/ that matches the pattern, as `path:line: text`."""
    found = []
    for rel, path, text in skill_files():
        for n, line in text_lines(path, text):
            for m in pattern.finditer(line):
                # The whole dotted name of the match, for the message.
                name = re.match(r"[^\s`(),;:]*", line[m.start():]).group(0).rstrip(".")
                found.append("%s:%d: %s" % (rel, n, name if len(name) > len(m.group(0)) else m.group(0)))
    return found


class TestNoKeyOfTheOldFormUnderSkills(unittest.TestCase):
    """Slice S8, Done when: no file under skills/ names a key of the old form, apart from the
    migration program and its guide."""

    def test_no_file_under_skills_names_a_key_of_the_old_form(self):
        # Scenario: An old key in a skill
        # Fails when: a file under skills/ names a key of the old form, such as `commands.test`,
        # or the test takes a file name, such as `commands.jsonl`, for a key
        found = hits(OLD_KEY)
        self.assertFalse(found, "%d names of an old key under skills/:\n%s"
                         % (len(found), "\n".join(found)))

    def test_guard_the_log_of_the_runner_is_a_file_name_and_each_old_command_key_is_a_key(self):
        # Scenario: An old key in a skill
        # Fails when: the pattern of an old key matches the log file `commands.jsonl` that the
        # runner writes, or misses a key of the old block `commands`
        for text in ("`commands.jsonl`", "<run folder>/commands.jsonl"):
            with self.subTest(file_name=text):
                self.assertIsNone(OLD_KEY.search(text))
        for key in ("check", "test", "test_files", "slice_check", "test_check"):
            with self.subTest(key=key):
                self.assertIsNotNone(OLD_KEY.search("`commands.%s`" % key))

    def test_no_file_under_skills_reads_a_block_of_the_old_form(self):
        found = hits(OLD_BLOCK)
        self.assertFalse(found, "a skill reads a block of the old form:\n" + "\n".join(found))

    def test_guard_the_two_files_left_out_exist(self):
        for rel in sorted(LEFT_OUT):
            with self.subTest(file=rel):
                self.assertTrue((REPO_ROOT / rel).is_file())

    def test_guard_python_code_is_no_key(self):
        code = ("sub = commands.add_parser('lint')\n"
                "for k, v in rules.items():\n"
                "    ok = parts.is_absolute() and parts.parts\n")
        self.assertEqual([line for _, line in python_text_lines(code) if OLD_KEY.search(line)], [])

    def test_guard_a_key_in_a_message_or_a_comment_of_a_program_is_found(self):
        code = ("# reads gates.plan of the file\n"
                "print('set parts.specs to on')\n"
                "msg = f\"{name}: commands.test is missing\"\n")
        found = [line for _, line in python_text_lines(code) if OLD_KEY.search(line)]
        self.assertEqual(len(found), 3, found)


class TestTheSwitchesThatStayUnderRepo(unittest.TestCase):
    """The switches `repo.specs` and `repo.side_steps`, and no switch of many repos (tasks 8.2,
    8.3 and 8.4; design.md, A key that names a place or a command is its own switch)."""

    def test_the_build_runs_as_without_specs_when_repo_specs_is_off(self):
        self.assertTrue(has_sentence(read(SLICE_BUILD), r"`repo\.specs`", r"without specs"))

    def test_verify_reads_repo_specs(self):
        assert_names(self, VERIFY, "`repo.specs`")

    def test_the_grill_and_the_levels_read_repo_side_steps(self):
        for path in (SKILLS / "grilling" / "SKILL.md", SKILLS / "idea" / "LEVELS.md"):
            with self.subTest(file=path.relative_to(REPO_ROOT).as_posix()):
                assert_names(self, path, "`repo.side_steps` is `off`")

    def test_no_skill_names_a_switch_of_many_repos(self):
        for path in (SLICE_BUILD, CODE_REVIEW):
            with self.subTest(file=path.relative_to(REPO_ROOT).as_posix()):
                assert_names(self, path, "many_repos", present=False)


class TestAKeyOfACheckScriptIsItsSwitch(unittest.TestCase):
    """Requirement: A key that names a place or a command is the switch of its part.
    Scenarios: A check script is named; No check script is named. The Idea phase's half is in
    maintainer/test_idea_skill.py."""

    def test_the_build_runs_the_slice_check_script_of_the_key(self):
        # Scenario: A check script is named.
        self.assertTrue(has_sentence(read(SLICE_BUILD), r"`repo\.commands\.slice_check`", r"\brun"))

    def test_the_build_runs_the_test_check_script_of_the_key(self):
        self.assertTrue(has_sentence(read(SLICE_BUILD), r"`repo\.commands\.test_check`", r"\brun"))

    def test_verify_runs_the_slice_check_script_of_the_key(self):
        # Scenario: A check script is named.
        self.assertTrue(has_sentence(read(VERIFY), r"`repo\.commands\.slice_check`", r"\brun"))

    def test_with_no_key_the_build_checks_the_slice_by_hand(self):
        # Scenario: No check script is named.
        self.assertTrue(has_sentence(read(SLICE_BUILD), r"`repo\.commands\.slice_check`",
                                     r"\bby hand\b"))

    def test_no_skill_names_a_switch_of_the_check_scripts(self):
        # Scenario: No check script is named. The file holds no second key that turns the part
        # on or off, so no skill names one in words.
        found = hits(CHECK_SCRIPTS_SWITCH)
        self.assertFalse(found, "a skill names a switch of the check scripts:\n" + "\n".join(found))


class TestTheCommandsStandInTheRepoBlock(unittest.TestCase):
    """Requirement: The commands and the gates stand in the config file. The gates and the
    scenarios Verify runs the test command and A gate is off are in
    maintainer/test_idea_skill.py (GuardsOfTheProjectConfig)."""

    # Each file that reads a command today, with the commands that it reads.
    READERS = {
        "skills/slice-build/SKILL.md": ["test", "check", "test_files", "slice_check", "test_check"],
        "skills/slice-build/CHECKS.md": ["test", "test_files", "slice_check", "test_check"],
        "skills/slice-build/NO-SPECS.md": ["check"],
        "skills/verify/SKILL.md": ["test", "check", "slice_check", "test_check"],
        "skills/commit/SKILL.md": ["check"],
    }

    def test_each_reader_names_its_commands_under_repo_commands(self):
        for rel, keys in self.READERS.items():
            for key in keys:
                with self.subTest(file=rel, key=key):
                    assert_names(self, REPO_ROOT / rel, "`repo.commands.%s`" % key)


class TestSixRulesSectionsStandInTheRepoBlock(unittest.TestCase):
    """Requirement: Six rules sections stand in the config file. Scenario: The commit skill
    reads its rules."""

    # Each skill that reads a rules section, with the sections that it reads first.
    READERS = {
        "skills/commit/SKILL.md": ["commit", "release"],
        "skills/pr/SKILL.md": ["pull_request", "release", "merge"],
        "skills/code-review/SKILL.md": ["written_standards", "decision_records"],
        "skills/domain-modeling/SKILL.md": ["decision_records"],
    }
    # The heading of each section, which a skill names as the key of the section.
    HEADINGS = {
        "commit": "## Commit rules",
        "release": "## Release rules",
        "pull_request": "## Pull request rules",
        "merge": "## Merge rule",
        "written_standards": "## Written standards",
        "decision_records": "## Decision records",
    }

    def test_each_skill_reads_its_sections_from_repo_rules_in_i2c_yaml(self):
        for rel, sections in self.READERS.items():
            patterns = [r"`repo\.rules\.%s`" % s for s in sections] + [r"`i2c\.yaml`"]
            with self.subTest(file=rel):
                self.assertTrue(has_sentence(read(REPO_ROOT / rel), *patterns),
                                "no sentence of %s holds all of %s" % (rel, patterns))

    def test_each_heading_is_named_as_its_key_under_repo_rules(self):
        for rel, sections in self.READERS.items():
            text = read(REPO_ROOT / rel)
            for s in sections:
                with self.subTest(file=rel, section=s):
                    self.assertTrue(has_sentence(text, re.escape(self.HEADINGS[s]),
                                                 r"`repo\.rules\.%s`" % s))

    def test_guard_the_project_rules_line_of_the_commit_skill_names_i2c_yaml(self):
        # Scenario: The commit skill reads its rules, its second THEN.
        self.assertTrue(has_sentence(read(COMMIT), r"`Project rules:`", r"`i2c\.yaml`"))


class TestNoWordCapInTheFile(unittest.TestCase):
    """Scenario: No word cap in the file."""

    def test_the_word_cap_is_a_key_of_repo_rules_pull_request(self):
        self.assertTrue(has_sentence(read(PR), r"`Word cap:`|`word_cap`|`repo\.rules\.pull_request\.word_cap`",
                                     r"`repo\.rules\.pull_request(\.word_cap)?`"))

    def test_guard_the_default_word_cap_is_250(self):
        self.assertTrue(has_sentence(read(PR), r"`Word cap:`|`word_cap`", r"\(default: 250\)"))


class TestTheADRFolderIsAPlace(unittest.TestCase):
    """design.md, The offers to write a term or a decision follow the places: the six skills
    that read the folder of the decision records read `repo.adr_folder`. It is no rule of the
    section of the decision records any more (`check_config.py --keys`)."""

    SIX = ["code-review", "domain-modeling", "tdd", "diagnosing-bugs", "verify", "slice-build"]

    def test_each_of_the_six_skills_reads_repo_adr_folder(self):
        for name in self.SIX:
            with self.subTest(skill=name):
                assert_names(self, SKILLS / name / "SKILL.md", "`repo.adr_folder`")

    def test_no_skill_names_the_adr_folder_as_a_rule_of_the_decision_records(self):
        found = hits(re.compile(r"`ADR folder:`|decision_records\.adr_folder"))
        self.assertFalse(found, "a skill names the ADR folder as a rule:\n" + "\n".join(found))


class TestTheOffersFollowThePlaces(unittest.TestCase):
    """Requirement: The offers to write a term or a decision follow the places."""

    def setUp(self):
        self.text = read(DOMAIN)

    def assertRule(self, *patterns):
        self.assertTrue(has_sentence(self.text, *patterns),
                        "no sentence of skills/domain-modeling/SKILL.md holds all of %s" % (patterns,))

    def test_no_glossary_key_makes_no_offer_of_a_term(self):
        # Scenario: No glossary is named.
        self.assertRule(r"`repo\.glossary`", r"\bterm", NO_OFFER)

    def test_a_term_is_written_into_the_file_of_the_glossary_key(self):
        self.assertRule(r"`repo\.glossary`", r"\bterm", r"\binto\b")

    def test_a_decision_home_or_an_adr_folder_lets_the_grill_offer_a_decision(self):
        # Scenario: A decision home and no ADR folder.
        self.assertRule(r"`repo\.adr_folder`", r"decision home|decision_home", r"\boffer")

    def test_guard_the_decision_goes_into_the_decision_home_on_a_yes(self):
        # Scenario: A decision home and no ADR folder, its write.
        self.assertRule(r"decision home", r"\bwrite\b", r"owner's yes")

    def test_with_neither_place_the_grill_makes_no_offer_of_a_decision(self):
        # Scenario: No place for a decision.
        self.assertRule(r"`repo\.adr_folder`", r"decision home|decision_home", NO_OFFER)

    def test_with_neither_place_no_new_reference_file_is_offered(self):
        # Scenario: No place for a decision. Today the capture question offers a new reference
        # file of the repo; with neither place the grill offers nothing.
        self.assertFalse(has_sentence(self.text, r"new reference file", r"\boffers?\b"),
                         "skills/domain-modeling/SKILL.md still offers a new reference file")

    def test_guard_a_write_that_the_owner_asks_for_still_runs(self):
        self.assertRule(r"owner asks for", r"still runs?")


if __name__ == "__main__":
    unittest.main()
