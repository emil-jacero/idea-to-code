"""Tests for slices S5 and S6 of chief-of-staff: the chief of staff skill.

The seam is the text of skills/chief-of-staff/SKILL.md. No test runs a session, `claude` or
`plannotator`. The live check by hand belongs to verify.

The contract (the writer of the skill follows it):

- skills/chief-of-staff/SKILL.md exists, and its front matter has `name: chief-of-staff`.
- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item or a table row is a sentence of its own). The test
  looks for a sentence that holds every key pattern of the rule, case ignored. Removing that
  sentence fails the test of the rule.
- Key patterns, one test each:
  1. The autonomy is not chief (S8 of run-ladder; config-form S7 moved the key to
     `global.autonomy`): a sentence with `global.autonomy`, `chief`, a
     negation and `worker` (no worker start unless the value is `chief`); a sentence with
     `global.autonomy`, `/idea-to-code:setup` and `one line`; a sentence with `i2c.yaml` and
     `no` for a repo with no file. Plannotator is off: a sentence with `chief`, `plannotator`,
     `off`, `acts as` and `run` in one line, and a sentence with `plannotator`, `off` and a
     negation about a worker start.
  2. The autonomy comes first: a sentence with `global.autonomy` and `before any other`, and the
     first mention of `global.autonomy` stands before the first mention of the start script, the
     brief, the Board card, `claude agents` and `run.yaml`. No file under skills/ names
     `parts.chief_of_staff`.
  2a. The workspace file wins (config-form S7): a sentence with `CONFIG.md`, `workspace file`
     and `wins`, the pointer at the rule of the list of the keys of the setup skill.
  2b. The owner names a value: a sentence with `owner`, `value`, `brief` and `own words`.
  3. Asked to be the chief of staff: a sentence with `ready`, `count` and `live worker`; a
     sentence with `own session` and a negation (the skill starts no session of its own).
  4. Kind in the first line: a sentence with `first line`, `kind` and `run of the flow`, and
     the run named (`name` and `run`); a sentence with `first line` and `plain work`; a sentence
     that the owner corrects the kind (`correct`, `follow`). A run of the flow goes through the
     `three step commands` (merge-explore-propose S3: idea, build and verify).
  5. Answers itself: a sentence with `answer`, `itself`, `state` and `worker`; a sentence with
     `start`, `one worker session` and `every other request`; a sentence with `edit`, `no file`
     (or `not`/`never`) and `repo`.
  6. Brief: a sentence with `brief`, `own words` and `quote`; a sentence with `brief` and
     `before` and `start`; a sentence that it adds no requirement of its own (`no requirement`)
     and marks each added line as its own (`mark`, `own`).
  7. Start script: a sentence with `start_worker.py`, and a sentence with `only` and `start_worker.py`.
  8. Records: a sentence with `Board card`, `claude agents` and `run.yaml` (the command
     `claude agents` is the settled list of sessions of Claude Code, see questions.yaml); a
     sentence with `live worker`, `thread` and `state` (the listing of a fresh session); a sentence that it
     keeps no file of its own (`no file`/`not`, `own`); a sentence with a negation, `wait` and
     `poll`.
  9. Count: a sentence with `each`, `start`, `count` and `live worker`; a sentence with `no cap`.
  10. Claude Code only: a sentence with `agy`, `stop`, `one line` and `Claude Code`; a sentence
     with `agy` and `no file` (or `writes no`), and `no worker`/`starts no`.
  11. No answer for the owner and no relay: a sentence with `answer`, `worker`, `for the owner`
     and a negation; a sentence with `answer`, `owner`, `pass`/`relay`, a negation and `worker`.
  12. The rest of the plugin in agy: no step command skill (idea with its WRITE.md, build, verify)
     names `chief_of_staff`, and skills/grilling/AUTONOMY.md has one sentence with `agy`,
     `chief`, `acts as` and `run`, and one with `first answer`, `chief` and `run`. (A step
     command never loads this skill, so the skill holds no sentence on it.)
  13. Its place in the docs: README.md has one line (a paragraph) that holds
     `idea-to-code:chief-of-staff` and `role skill`, in one sentence or in two adjacent ones, as
     the worker line at README.md:305 does;
     docs/reference/setup.md has a skills table row for `chief-of-staff`;
     docs/reference/optional-parts.md names `global.autonomy` and not `parts.chief_of_staff`
     (config-form S9: the reference names only keys of the current form).
  14. The way into a worker: one sentence holds `reply`, `thread` and `start`; the file holds
     `claude attach <id>`, and `claude --resume <name>` in a sentence with `folder`; one
     sentence holds `id`, `name` and `reply` (or `say`, `give`).

The voice of the skill is free (`itself` or `yourself`, `its own` or `your own`), as the files
around it use the second person. When the skill file is missing, each rule test fails on its
rule (no sentence holds the pattern), and one test names the missing file.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL = REPO_ROOT / "skills" / "chief-of-staff" / "SKILL.md"
NEG = r"\b(no|not|never)\b"


SELF = r"\b(it|your)self\b"
OWN = r"\b(its|your) own\b"


def read(path):
    assert Path(path).is_file(), f"{Path(path).relative_to(REPO_ROOT)} does not exist"
    return Path(path).read_text(encoding="utf-8")


def read_or_empty(path):
    return Path(path).read_text(encoding="utf-8") if Path(path).is_file() else ""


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


class ChiefOfStaffRuleCase(unittest.TestCase):
    def setUp(self):
        self.text = read_or_empty(SKILL)

    def assertRule(self, *patterns):
        self.assertTrue(
            has_sentence(self.text, *patterns),
            f"no sentence of skills/chief-of-staff/SKILL.md holds all of {patterns}",
        )

    def test_the_skill_file_exists(self):
        read(SKILL)

    def test_front_matter_names_the_skill(self):
        self.assertRegex(self.text, r"\A---\n(?:(?!---).*\n)*?name:\s*chief-of-staff\s*\n")

    # The autonomy (S8 of run-ladder)
    def test_autonomy_not_chief_starts_no_worker(self):
        # Scenario: The autonomy is not chief (config-form S7: the key is `global.autonomy`)
        self.assertRule(r"global\.autonomy", r"\bchief\b", NEG, r"\bworker")

    def test_autonomy_not_chief_answer_names_the_key_and_setup(self):
        self.assertRule(r"global\.autonomy", r"/idea-to-code:setup", r"one line")

    def test_no_i2c_yaml_is_the_same_case(self):
        self.assertRule(r"global\.autonomy", r"i2c\.yaml", r"\b(no|without)\b", r"worker")

    def test_the_workspace_file_wins_as_config_md_says(self):
        # Scenarios: The workspace wins, The workspace leaves a key out (config-form S7)
        self.assertRule(r"CONFIG\.md", r"workspace file", r"\bwins?\b")

    def test_plannotator_off_answer_says_chief_acts_as_run(self):
        self.assertRule(r"\bchief\b", r"plannotator", r"\boff\b", r"acts? as `?run`?", r"one line")

    def test_plannotator_off_starts_no_worker(self):
        self.assertRule(r"plannotator", r"\boff\b", NEG, r"\bworker")

    def test_autonomy_is_read_before_any_other_act(self):
        self.assertRule(r"global\.autonomy", r"before any other")
        body = self.text.split("---", 2)[-1]
        first = body.find("global.autonomy")
        self.assertGreaterEqual(first, 0, "the skill never names global.autonomy")
        for act in (r"start_worker\.py", r"\bbrief\b", r"Board card", r"claude agents", r"run\.yaml"):
            m = re.search(act, body, re.I)
            if m:
                self.assertLess(first, m.start(), f"global.autonomy is named after {act}")

    def test_no_skill_file_names_the_removed_switch(self):
        """No file under skills/ names `parts.chief_of_staff`, except skills/setup/: the check
        script refuses the old key by name and setup mends it, so that folder must keep the name."""
        for path in sorted((REPO_ROOT / "skills").rglob("*")):
            if "setup" in path.relative_to(REPO_ROOT / "skills").parts[:1]:
                continue
            if path.is_file() and path.suffix in (".md", ".py", ".yaml", ".yml", ".json"):
                with self.subTest(path=str(path.relative_to(REPO_ROOT))):
                    self.assertNotIn("chief_of_staff", path.read_text(encoding="utf-8").replace("chief-of-staff", ""))

    def test_a_value_the_owner_named_goes_into_the_brief_in_the_owners_words(self):
        self.assertRule(r"\bowner\b", r"\bvalue\b", r"\bbrief\b", r"own words")

    # The role
    def test_ready_with_count_of_live_workers(self):
        self.assertRule(r"\bready\b", r"\bcount\b", r"live worker")

    def test_no_step_starts_its_own_session(self):
        self.assertRule(OWN + r" session", NEG)

    # The kind of the request
    def test_kind_is_named_in_the_first_line(self):
        self.assertRule(r"first line", r"\bkind\b", r"run of the flow")

    def test_a_run_of_the_flow_goes_through_the_three_step_commands(self):
        # Scenario: A request to change the repo (merge-explore-propose S3: idea, build, verify)
        self.assertRule(r"run of the flow", r"three step commands")

    def test_a_run_of_the_flow_names_the_run(self):
        self.assertRule(r"first line", r"run of the flow", r"\bnames? the run\b")

    def test_plain_work_is_named_in_the_first_line(self):
        self.assertRule(r"first line", r"plain work")

    def test_owner_corrects_the_kind(self):
        self.assertRule(r"\bcorrect", r"\bfollow", r"\bkind\b")

    # Small things and the rest
    def test_it_answers_a_question_on_its_workers_itself(self):
        self.assertRule(r"\banswers?\b", SELF, r"\bstate\b", r"\bworkers?\b")

    def test_a_question_on_the_state_starts_no_worker(self):
        self.assertRule(r"\bstate\b", r"\bstarts? no worker session")

    def test_every_other_request_starts_one_worker(self):
        self.assertRule(r"\bstarts?\b", r"one worker session", r"every other request")

    def test_it_edits_no_file_of_the_repo(self):
        self.assertRule(r"\bedit", r"\b(no file|never|not)\b", r"\brepo\b")

    # The brief and the start
    def test_brief_holds_the_owner_words_as_a_quote(self):
        self.assertRule(r"\bbrief\b", r"own words", r"\bquote\b")

    def test_brief_is_written_before_the_start(self):
        self.assertRule(r"\bbrief\b", r"\bbefore\b", r"\bstart")

    def test_it_adds_no_requirement_and_marks_its_own_lines(self):
        self.assertRule(r"no requirement", r"own")
        self.assertRule(r"\bmark", r"\bown\b", r"\badd")

    def test_start_goes_through_the_start_script(self):
        self.assertRule(r"start_worker\.py")
        self.assertRule(r"\bonly\b", r"start_worker\.py")

    def test_start_command_names_the_starter_option(self):
        # Fix round after verify: the command line of the start holds --starter, so a worker
        # learns which session started it.
        self.assertRule(r"start_worker\.py", r"--starter")

    def test_own_session_name_comes_from_the_harness_tool_that_lists_the_sessions(self):
        self.assertRule(r"\bharness\b", r"own session", r"\bname\b", r"\blists?\b")

    def test_reply_after_each_start_gives_the_way_into_the_worker(self):
        self.assertRule(r"\breply\b", r"\bthread\b", r"\bstart")
        self.assertRule(r"claude attach <id>")
        self.assertRule(r"claude --resume <name>")
        self.assertRule(r"claude --resume <name>", r"\bfolder\b")
        self.assertRule(r"\bid\b", r"\bname\b", r"\breply\b|\bsay\b|\bgive\b")

    # The state
    def test_state_is_read_from_three_records(self):
        self.assertRule(r"Board card", r"claude agents", r"run\.yaml")

    def test_fresh_session_lists_each_live_worker_with_thread_and_state(self):
        self.assertRule(r"live worker", r"\bthread\b", r"\bstate\b")

    def test_it_keeps_no_record_of_its_own(self):
        self.assertRule(r"\b(no file|not|never)\b", r"\bof (its|your) own\b", r"\bworkers?\b")

    def test_no_wait_and_no_poll(self):
        self.assertRule(NEG, r"\bwait", r"\bpoll")

    def test_count_of_live_workers_at_each_start(self):
        self.assertRule(r"\beach\b", r"\bstart", r"\bcount\b", r"live worker")

    def test_it_holds_no_cap(self):
        self.assertRule(r"no cap")

    # Harness
    def test_claude_code_only_with_stop_for_agy(self):
        self.assertRule(r"\bagy\b", r"\bstop", r"one line", r"Claude Code")

    def test_agy_starts_no_worker_and_writes_no_file(self):
        self.assertRule(r"\bagy\b", r"no file|writes? no", r"no worker|starts? no")

    # The owner
    def test_no_answer_for_the_owner(self):
        self.assertRule(r"\banswer", r"\bworker", r"for the owner", NEG)

    def test_no_relay_of_an_answer_of_the_owner(self):
        self.assertRule(r"\banswer", r"\bowner\b", r"\b(pass(es)?|relays?)\b", NEG, r"\bworker")


class StepCommandsNameNoSwitchCase(unittest.TestCase):
    """The rest of the plugin in agy: a step command does not branch on the switch, and the rule
    of the autonomy says that `chief` acts as `run` in agy (a guard: S4 wrote it)."""

    def test_autonomy_rule_says_chief_acts_as_run_in_agy(self):
        text = read(REPO_ROOT / "skills" / "grilling" / "AUTONOMY.md")
        self.assertTrue(has_sentence(text, r"\bagy\b", r"\bchief\b", r"acts? as `?run`?"))

    def test_autonomy_rule_names_chief_as_run_in_the_first_answer(self):
        text = read(REPO_ROOT / "skills" / "grilling" / "AUTONOMY.md")
        self.assertTrue(has_sentence(text, r"first answer", r"\bchief\b", r"`run`"))

    def test_guard_autonomy_rule_names_global_autonomy_chief_in_the_first_answer(self):
        # Scenario: The rest of the plugin in agy (config-form S7: a repo with
        # `global.autonomy: chief`; slice S4 wrote the key into AUTONOMY.md).
        text = read(REPO_ROOT / "skills" / "grilling" / "AUTONOMY.md")
        self.assertTrue(has_sentence(text, r"`global\.autonomy: chief`", r"first answer", r"`run`"))

    def test_no_step_command_reads_the_chief_of_staff_switch(self):
        for rel in ("build/SKILL.md", "idea/SKILL.md", "idea/WRITE.md", "verify/SKILL.md"):
            with self.subTest(skill=rel):
                text = read(REPO_ROOT / "skills" / rel)
                self.assertNotRegex(text, r"chief_of_staff")


class PlaceInTheDocsCase(unittest.TestCase):
    def test_readme_names_the_skill_as_a_role_skill(self):
        text = read(REPO_ROOT / "README.md")
        found = any(
            re.search(r"idea-to-code:chief-of-staff", line) and re.search(r"role skill", line, re.I)
            for line in text.splitlines()
        )
        self.assertTrue(found, "README.md has no line with `idea-to-code:chief-of-staff` and `role skill`")

    def test_reference_skills_table_has_a_row(self):
        text = read(REPO_ROOT / "docs" / "reference" / "setup.md")
        self.assertRegex(text, r"(?m)^\| `chief-of-staff` \|")

    def test_reference_names_the_switch_of_the_part(self):
        text = read(REPO_ROOT / "docs" / "reference" / "optional-parts.md")
        self.assertIn("global.autonomy", text)
        self.assertNotIn("parts.chief_of_staff", text)


if __name__ == "__main__":
    unittest.main()
