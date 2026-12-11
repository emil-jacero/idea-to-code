"""Tests for slice S10 of run-ladder: the sizes and models in skills/grilling/MODELS.md.

The seam is the text of skills/grilling/MODELS.md and of each skill text that starts a sub-agent.
No test runs a session. The live check by hand belongs to verify.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence. A sentence ends at a full stop, at a question or exclamation
  mark, or at the end of a line (a list item or a table row is a sentence of its own). A test
  looks for one sentence that holds every key pattern of its rule, case ignored. Removing that
  sentence turns the test red. A missing file reads as empty text, so each test fails on its
  assertion.
- Sizes stand in backticks: `small`, `medium`, `large`. Config keys stand in backticks.
- MODELS.md gives each role its size in one sentence or table row (role and size together), and
  each size its default model in one row (size and model together).
- Each skill text that starts a sub-agent names the size of that sub-agent in one sentence with
  the role, and links `MODELS.md` somewhere in the file. No sentence of such a skill text names
  a model (Haiku, Sonnet, Opus).
- The sub-agent that runs verify is tested in skills/verify/SKILL.md (its brief is there).
- The tests are in the order of the scenarios of the sub-agent-models delta spec.
- config-form S7: a model is a value of `global.models.small`, `global.models.medium` or
  `global.models.large`. A size with no such key runs on the default of the table. MODELS.md
  points at the rule of `CONFIG.md` of the setup skill that the workspace file wins.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
MODELS = SKILLS / "grilling" / "MODELS.md"
MODEL_NAMES = r"\b(haiku|sonnet|opus)\b"

SUB_AGENT_SKILLS = (
    "slice-build/SKILL.md",
    "slice-build/BRIEFS.md",
    "slice-build/FIX-ROUND.md",
    "code-review/SKILL.md",
    "research/SKILL.md",
    "prototype/SKILL.md",
    "verify/SKILL.md",
    "owner-gate/SKILL.md",
    "library-check/SKILL.md",
)


def read(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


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


class RuleCase(unittest.TestCase):
    path = MODELS

    def setUp(self):
        self.text = read(self.path)

    def assertRule(self, *patterns):
        self.assertTrue(
            has_sentence(self.text, *patterns),
            f"no sentence of {self.path.relative_to(REPO_ROOT)} holds all of {patterns}",
        )


class ModelsTableCase(RuleCase):
    # The writers of a slice
    def test_the_test_writer_has_the_size_large(self):
        self.assertRule(r"test writer", r"`large`")

    def test_the_code_writer_has_the_size_medium(self):
        self.assertRule(r"code writer", r"`medium`")

    def test_a_fix_round_writer_has_the_size_of_its_role_in_the_build(self):
        self.assertRule(r"fix round", r"size", r"role", r"build")

    # A research run
    def test_a_research_run_has_the_size_small(self):
        self.assertRule(r"research", r"`small`")

    def test_a_lookup_has_the_size_small(self):
        self.assertRule(r"lookup", r"`small`")

    # The writer of the result-gate guide
    def test_the_writer_of_the_result_gate_guide_has_the_size_medium(self):
        self.assertRule(r"result[- ]gate guide", r"`medium`")

    def test_the_docs_writer_and_the_runnable_check_have_the_size_medium(self):
        self.assertRule(r"docs writer", r"`medium`")
        self.assertRule(r"runnable check", r"`medium`")

    def test_the_code_review_and_the_verify_sub_agent_have_the_size_large(self):
        self.assertRule(r"code review", r"`large`")
        self.assertRule(r"\bverify\b", r"`large`")

    # The check of a research note (wider-research-rule S4)
    def test_the_check_of_a_research_note_has_the_size_large(self):
        self.assertRule(r"\bcheck(s|ed)? (of )?(a |the )?research notes?\b", r"`large`")

    # No model in the config
    def test_small_defaults_to_haiku(self):
        self.assertRule(r"`small`", r"\bhaiku\b")

    def test_medium_defaults_to_sonnet(self):
        self.assertRule(r"`medium`", r"\bsonnet\b")

    def test_large_defaults_to_opus(self):
        self.assertRule(r"`large`", r"\bopus\b")

    def test_in_claude_code_the_session_names_the_model_of_the_size_on_each_sub_agent(self):
        self.assertRule(r"Claude Code", r"session", r"\bmodel\b", r"size", r"sub-agent")

    # The project changes one size (config-form S7: the keys stand under `global.models`)
    def test_a_value_of_global_models_replaces_the_default_of_that_size_only(self):
        self.assertRule(r"`global\.models", r"i2c\.yaml|config", r"replaces?", r"default", r"\bsize\b")

    def test_the_three_keys_of_global_models_are_named(self):
        for size in ("small", "medium", "large"):
            with self.subTest(size=size):
                self.assertTrue(f"global.models.{size}" in self.text,
                                f"skills/grilling/MODELS.md names no global.models.{size}")

    # No model for a size (project-config, An absent key keeps its default)
    def test_a_size_with_no_key_in_global_models_runs_on_the_default_of_the_table(self):
        self.assertRule(r"`global\.models", r"\bno\b|absent|leaves? out", r"default", r"table")

    # The workspace wins, The workspace leaves a key out (config-form S7)
    def test_the_workspace_file_wins_as_config_md_says(self):
        self.assertRule(r"CONFIG\.md", r"workspace file", r"\bwins?\b")

    # A build in agy
    def test_in_agy_the_sizes_hold_in_claude_code_only_and_the_model_is_the_session_s(self):
        self.assertRule(r"\bagy\b", r"sizes", r"Claude Code", r"\bonly\b")

    def test_in_agy_a_sub_agent_runs_on_the_model_of_the_session_with_no_model_named(self):
        self.assertRule(r"\bagy\b", r"model of the session|session'?s model", r"no model|names? no|without")


class SkillTextCase(unittest.TestCase):
    def test_each_skill_that_starts_a_sub_agent_links_models_md(self):
        for rel in SUB_AGENT_SKILLS:
            with self.subTest(skill=rel):
                self.assertIn("MODELS.md", read(SKILLS / rel), f"skills/{rel} links no MODELS.md")

    # The writers of a slice
    def test_slice_build_names_large_for_the_test_writer_and_medium_for_the_code_writer(self):
        for rel in ("slice-build/SKILL.md", "slice-build/BRIEFS.md"):
            text = read(SKILLS / rel)
            with self.subTest(skill=rel):
                self.assertTrue(has_sentence(text, r"test writer", r"`large`"), rel)
                self.assertTrue(has_sentence(text, r"code writer", r"`medium`"), rel)

    def test_the_fix_round_names_the_size_of_each_writer(self):
        text = read(SKILLS / "slice-build/FIX-ROUND.md")
        self.assertTrue(has_sentence(text, r"test writer", r"`large`"))
        self.assertTrue(has_sentence(text, r"code writer", r"`medium`"))

    # A research run
    def test_research_starts_its_agent_at_the_size_small(self):
        text = read(SKILLS / "research/SKILL.md")
        self.assertTrue(has_sentence(text, r"\bagent\b", r"`small`"))

    # The check of a research note (wider-research-rule S4)
    def test_research_starts_the_check_of_a_note_at_the_size_large(self):
        text = read(SKILLS / "research/SKILL.md")
        self.assertTrue(has_sentence(text, r"\bcheck", r"\bnotes?\b|\bsub-agent\b", r"`large`"),
                        "skills/research/SKILL.md names no size `large` for the check of a note")

    # A size in each skill that starts a sub-agent
    def test_code_review_names_large(self):
        self.assertTrue(has_sentence(read(SKILLS / "code-review/SKILL.md"), r"sub-agent", r"`large`"))

    def test_prototype_names_medium_for_a_runnable_check(self):
        self.assertTrue(has_sentence(read(SKILLS / "prototype/SKILL.md"), r"runnable check", r"`medium`"))

    def test_verify_names_large_for_the_fresh_sub_agent(self):
        self.assertTrue(has_sentence(read(SKILLS / "verify/SKILL.md"), r"sub-agent", r"`large`"))

    # The writer of the result-gate guide
    def test_the_result_gate_starts_the_guide_writer_at_the_size_medium(self):
        text = read(SKILLS / "owner-gate/SKILL.md")
        self.assertTrue(has_sentence(text, r"sub-agent", r"\bguide\b", r"`medium`"))

    def test_no_skill_text_that_starts_a_sub_agent_names_a_model(self):
        # Guard: "Only the table names a model" passes before the change by design.
        for rel in SUB_AGENT_SKILLS:
            with self.subTest(skill=rel):
                bad = [s for s in sentences(read(SKILLS / rel)) if re.search(MODEL_NAMES, s, re.I)]
                self.assertEqual(bad, [], f"skills/{rel} names a model")


if __name__ == "__main__":
    unittest.main()
