"""Tests of `context-output draft` of the context system (change context-leads), run as subprocesses.

Expected values come from the spec context-output of the change (openspec/changes/context-leads/specs/
context-output/spec.md) and from the block The outputs of its interface sheet (## Interface sheet in
openspec/changes/context-leads/design.md):

    context-output draft --run <run folder>

writes one file per confirm with an output and no draft into `<run folder>/captures/`, named after the summary of
the proposal in kebab case, with another name when that name exists; its first line is its `Target:` line, as the
domain-modeling skill writes a capture: the repo guide (`AGENTS.md`, else `CLAUDE.md`) for a rule or a check, the
file of `repo.glossary` (else `GLOSSARY.md`) for a glossary term, and `ADR folder` for a decision record. It prints
each path and exits 0. Each file holds the summary and the owner's quote of the proposal that the confirm names.

Slice S8 (Drafts of confirmed outputs). Each test copies a log of maintainer/fixtures/context/output/ (made-up
text) into a scratch run folder `my-run` inside a scratch project folder (`runs/acme`), in a temporary folder. The
current folder of each call is a scratch git repo (`repo`, made with `git init` and the GIT_* variables removed),
which holds the repo guide and, where a test says so, an `i2c.yaml`: the repo whose guide and glossary the Target
line names. HOME is a scratch home, the GIT_* and CLAUDE_* variables are removed, PLANNOTATOR_DATA_DIR is an empty
scratch folder, CONTEXT_GH is the stub gh of maintainer/fixtures/context/artifacts/gh in its mode `fail`, and
CONTEXT_MODEL is the stub model command of maintainer/fixtures/context/propose/model, so no test reaches a model,
GitHub, the network or a file of the owner.

Each fixture log holds an `event` `started` of the step `idea`, the proposals, and one `confirm` by `owner` with
`keep` true per proposal:

- `rule.jsonl`, `check.jsonl`, `decision-record.jsonl`, `glossary-term.jsonl`: one proposal and its confirm with
  that output.
- `four-outputs.jsonl`: the four proposals of the files above, and a confirm for each with its output.
- `same-summary.jsonl`: two proposals with the summary "Keep commit titles short" and other quotes, each confirmed
  with the output `rule`.

The Target line of a rule, a check and a glossary term names the repo file by its path in the repo (`AGENTS.md`,
`docs/terms.md`): an absolute path of a repo under the home folder would be a home path in the draft. A printed
path names a draft by an absolute path, or by a path from the current folder.
"""
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTEXT = os.path.join(ROOT, "skills", "context")
OUTPUT = os.path.join(CONTEXT, "context-output.py")
FIXTURES = os.path.join(ROOT, "maintainer", "fixtures", "context")
LOGS = os.path.join(FIXTURES, "output")
MODEL_STUB = os.path.join(FIXTURES, "propose", "model")
NO_CANDIDATES = os.path.join(FIXTURES, "propose", "no-candidates.json")
GH_STUB = os.path.join(FIXTURES, "artifacts", "gh")
UNSET = ("CONTEXT_NOW", "CONTEXT_GH", "CONTEXT_MODEL", "PLANNOTATOR_DATA_DIR", "XDG_CONFIG_HOME")

# The proposals of the fixture logs: output -> (summary, quote, file name of its draft).
RULE = ("Keep commit titles short", "Keep the commit titles short, well under the cap.",
        "keep-commit-titles-short.md")
CHECK = ("Run the tree check before each commit", "Always run the tree check before you commit anything.",
         "run-the-tree-check-before-each-commit.md")
DECISION = ("The tally lives in one log file", "Put the whole tally in one log file, not one per night.",
            "the-tally-lives-in-one-log-file.md")
TERM = ("A sighting is one wombat seen once", "By a sighting I mean one wombat, seen one time.",
        "a-sighting-is-one-wombat-seen-once.md")
# The quote of the second proposal of same-summary.jsonl, whose summary is RULE's.
SECOND_QUOTE = "Short commit titles, please, the log reads better."

GUIDE_TEXT = "# Acme tools\n\nThe guide of the scratch repo.\n"
# A capture that an earlier step of the run wrote, made-up text.
EARLIER_CAPTURE = "Target: AGENTS.md\n\nAn earlier capture of the wombat run, kept as it is.\n"


class DraftCase(unittest.TestCase):
    """A scratch home, a scratch git repo with an AGENTS.md as the current folder, and the run folder `my-run`."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = os.path.realpath(tmp.name)
        self.home = os.path.join(self.tmp, "home")
        self.repo = os.path.join(self.tmp, "repo")
        self.data = os.path.join(self.tmp, "plannotator")
        self.run_dir = os.path.join(self.tmp, "runs", "acme", "my-run")
        for folder in (self.home, self.repo, self.data, self.run_dir):
            os.makedirs(folder)
        self.log = os.path.join(self.run_dir, "log.jsonl")
        self.captures = os.path.join(self.run_dir, "captures")
        self.git("init", "-q")
        self.write_repo_file("AGENTS.md", GUIDE_TEXT)

    def env(self):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("GIT_") and not k.startswith("CLAUDE_") and k not in UNSET}
        env["HOME"] = self.home
        env["PLANNOTATOR_DATA_DIR"] = self.data
        env["CONTEXT_MODEL"] = shlex.join([sys.executable, MODEL_STUB, os.path.join(self.tmp, "model-calls.jsonl"),
                                           NO_CANDIDATES])
        env["CONTEXT_GH"] = shlex.join([sys.executable, GH_STUB, os.path.join(self.tmp, "gh-calls.jsonl"), "fail",
                                        "acme/tools#42"])
        return env

    def git(self, *args):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env["HOME"] = self.home
        subprocess.run(["git", *args], cwd=self.repo, env=env, check=True, capture_output=True)

    def write_repo_file(self, name, text):
        path = os.path.join(self.repo, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def use_log(self, name):
        shutil.copy(os.path.join(LOGS, name), self.log)

    def draft(self):
        return subprocess.run([sys.executable, OUTPUT, "draft", "--run", self.run_dir], capture_output=True,
                              text=True, env=self.env(), cwd=self.repo, timeout=60)

    def drafted(self):
        """Run the draft and assert exit 0; return the printed paths, each made absolute from the current folder."""
        done = self.draft()
        self.assertEqual(done.returncode, 0, "exit %d, stderr: %s" % (done.returncode, done.stderr))
        lines = [line.strip() for line in done.stdout.splitlines() if line.strip()]
        return [os.path.realpath(os.path.join(self.repo, line)) for line in lines]

    def capture_names(self):
        if not os.path.isdir(self.captures):
            return []
        return sorted(os.listdir(self.captures))

    def read_capture(self, name):
        with open(os.path.join(self.captures, name), encoding="utf-8") as f:
            return f.read()

    def first_line(self, name):
        return self.read_capture(name).splitlines()[0]

    def assert_one_draft(self, file_name):
        """The run wrote exactly the draft `file_name` into captures/ and printed its path; return its text."""
        printed = self.drafted()
        self.assertEqual(self.capture_names(), [file_name])
        self.assertEqual(printed, [os.path.join(self.captures, file_name)])
        return self.read_capture(file_name)


class RuleDraftTest(DraftCase):
    """Scenario: A rule draft."""

    def test_a_rule_draft_is_one_file_with_its_path_printed(self):
        """Fails when a confirm with the output `rule` does not give exactly one file in captures/, or its path
        is not the one line on standard output."""
        self.use_log("rule.jsonl")
        self.assert_one_draft(RULE[2])

    def test_a_rule_draft_holds_the_summary_and_the_quote(self):
        """Fails when the draft of a rule does not hold the summary and the owner's quote of the proposal that
        the confirm names."""
        self.use_log("rule.jsonl")
        text = self.assert_one_draft(RULE[2])
        self.assertIn(RULE[0], text)
        self.assertIn(RULE[1], text)

    def test_a_rule_draft_targets_the_repo_guide(self):
        """Fails when the first line of a rule draft is not `Target: AGENTS.md`, the repo guide of the repo."""
        self.use_log("rule.jsonl")
        self.assert_one_draft(RULE[2])
        self.assertEqual(self.first_line(RULE[2]), "Target: AGENTS.md")


class CheckDraftTest(DraftCase):
    """Scenario: A check draft."""

    def test_a_check_draft_is_one_file(self):
        """Fails when a confirm with the output `check` does not give exactly one file in captures/, named after
        its summary, with its path printed."""
        self.use_log("check.jsonl")
        self.assert_one_draft(CHECK[2])

    def test_a_check_draft_holds_the_summary_and_the_quote(self):
        """Fails when the draft of a check does not hold the summary and the quote of its proposal."""
        self.use_log("check.jsonl")
        text = self.assert_one_draft(CHECK[2])
        self.assertIn(CHECK[0], text)
        self.assertIn(CHECK[1], text)

    def test_a_check_draft_targets_the_repo_guide(self):
        """Fails when the first line of a check draft is not `Target: AGENTS.md`, the repo guide of the repo."""
        self.use_log("check.jsonl")
        self.assert_one_draft(CHECK[2])
        self.assertEqual(self.first_line(CHECK[2]), "Target: AGENTS.md")


class DecisionRecordDraftTest(DraftCase):
    """Scenario: A decision record draft."""

    def test_a_decision_record_draft_is_one_file(self):
        """Fails when a confirm with the output `decision-record` does not give exactly one file in captures/,
        named after its summary, with its path printed."""
        self.use_log("decision-record.jsonl")
        self.assert_one_draft(DECISION[2])

    def test_a_decision_record_draft_starts_with_target_adr_folder(self):
        """Fails when the first line of a decision record draft is not exactly `Target: ADR folder`."""
        self.use_log("decision-record.jsonl")
        self.assert_one_draft(DECISION[2])
        self.assertEqual(self.first_line(DECISION[2]), "Target: ADR folder")

    def test_a_decision_record_draft_holds_the_summary_and_the_quote(self):
        """Fails when the draft of a decision record does not hold the summary and the quote of its proposal."""
        self.use_log("decision-record.jsonl")
        text = self.assert_one_draft(DECISION[2])
        self.assertIn(DECISION[0], text)
        self.assertIn(DECISION[1], text)


class GlossaryTermDraftTest(DraftCase):
    """Scenario: A glossary term draft."""

    def test_a_glossary_term_draft_is_one_file(self):
        """Fails when a confirm with the output `glossary-term` does not give exactly one file in captures/,
        named after its summary, with its path printed."""
        self.use_log("glossary-term.jsonl")
        self.assert_one_draft(TERM[2])

    def test_a_glossary_term_draft_holds_the_summary_and_the_quote(self):
        """Fails when the draft of a glossary term does not hold the summary and the quote of its proposal."""
        self.use_log("glossary-term.jsonl")
        text = self.assert_one_draft(TERM[2])
        self.assertIn(TERM[0], text)
        self.assertIn(TERM[1], text)

    def test_a_glossary_term_draft_targets_the_file_of_repo_glossary(self):
        """Fails when the first line of a glossary term draft is not `Target: <repo.glossary>` when the
        i2c.yaml of the repo sets `repo.glossary`."""
        self.write_repo_file("i2c.yaml", 'version: 1\n\nrepo:\n  glossary: "docs/terms.md"\n')
        self.use_log("glossary-term.jsonl")
        self.assert_one_draft(TERM[2])
        self.assertEqual(self.first_line(TERM[2]), "Target: docs/terms.md")

    def test_a_glossary_term_draft_targets_glossary_md_with_no_repo_glossary(self):
        """Fails when the first line of a glossary term draft is not `Target: GLOSSARY.md` when the repo has no
        i2c.yaml, so no `repo.glossary`."""
        self.use_log("glossary-term.jsonl")
        self.assert_one_draft(TERM[2])
        self.assertEqual(self.first_line(TERM[2]), "Target: GLOSSARY.md")


class FirstLineTest(DraftCase):
    """Scenario: The first line."""

    def test_the_first_line_of_each_draft_begins_with_target(self):
        """Fails when the first line of a draft of any of the four outputs does not begin with `Target: `."""
        self.use_log("four-outputs.jsonl")
        self.drafted()
        names = self.capture_names()
        self.assertEqual(len(names), 4, names)
        for name in names:
            with self.subTest(draft=name):
                self.assertTrue(self.first_line(name).startswith("Target: "), self.first_line(name))

    def test_a_rule_draft_targets_claude_md_when_the_repo_has_no_agents_md(self):
        """Fails when the first line of a rule draft is not `Target: CLAUDE.md` in a repo whose guide is
        CLAUDE.md and that has no AGENTS.md."""
        os.remove(os.path.join(self.repo, "AGENTS.md"))
        self.write_repo_file("CLAUDE.md", GUIDE_TEXT)
        self.use_log("rule.jsonl")
        self.assert_one_draft(RULE[2])
        self.assertEqual(self.first_line(RULE[2]), "Target: CLAUDE.md")

    def test_a_rule_draft_targets_agents_md_when_the_repo_has_both_guides(self):
        """Fails when the first line of a rule draft is not `Target: AGENTS.md` in a repo that has both AGENTS.md
        and CLAUDE.md (AGENTS.md comes first)."""
        self.write_repo_file("CLAUDE.md", "Read AGENTS.md first.\n")
        self.use_log("rule.jsonl")
        self.assert_one_draft(RULE[2])
        self.assertEqual(self.first_line(RULE[2]), "Target: AGENTS.md")


class FileNameTest(DraftCase):
    """Scenario: The file name."""

    def test_the_summary_keep_commit_titles_short_names_the_file(self):
        """Fails when the draft of the proposal with the summary "Keep commit titles short" is not
        `captures/keep-commit-titles-short.md`."""
        self.use_log("rule.jsonl")
        self.drafted()
        self.assertTrue(os.path.isfile(os.path.join(self.captures, "keep-commit-titles-short.md")),
                        self.capture_names())


class NameExistsTest(DraftCase):
    """Scenario: The name exists."""

    def test_a_draft_whose_name_exists_gets_another_name_and_the_file_is_unchanged(self):
        """Fails when, with `captures/keep-commit-titles-short.md` there before the run, the draft of a proposal
        with that summary is not written under another Markdown name in captures/ with its path printed, or the
        earlier file is changed."""
        os.makedirs(self.captures)
        with open(os.path.join(self.captures, RULE[2]), "w", encoding="utf-8") as f:
            f.write(EARLIER_CAPTURE)
        self.use_log("rule.jsonl")
        printed = self.drafted()
        self.assertEqual(self.read_capture(RULE[2]), EARLIER_CAPTURE)
        others = [name for name in self.capture_names() if name != RULE[2]]
        self.assertEqual(len(others), 1, self.capture_names())
        self.assertTrue(others[0].endswith(".md"), others)
        self.assertEqual(printed, [os.path.join(self.captures, others[0])])
        text = self.read_capture(others[0])
        self.assertTrue(text.startswith("Target: "), text)
        self.assertIn(RULE[1], text)

    def test_two_drafts_with_the_same_summary_in_one_run_get_two_names(self):
        """Fails when two confirms in one run whose proposals share the summary "Keep commit titles short" do not
        give two files in captures/, one named `keep-commit-titles-short.md`, each holding the quote of its own
        proposal, with both paths printed."""
        self.use_log("same-summary.jsonl")
        printed = self.drafted()
        names = self.capture_names()
        self.assertEqual(len(names), 2, names)
        self.assertIn(RULE[2], names)
        self.assertEqual(sorted(printed), sorted(os.path.join(self.captures, name) for name in names))
        texts = [self.read_capture(name) for name in names]
        held = [[quote for quote in (RULE[1], SECOND_QUOTE) if quote in text] for text in texts]
        self.assertEqual(sorted(quotes[0] for quotes in held if len(quotes) == 1), sorted((RULE[1], SECOND_QUOTE)),
                         held)


class DoneWhenTest(DraftCase):
    """Done when: `context-output draft` writes one file in `captures/` for each confirm that names an output,
    with a `Target:` line first and a name taken from the summary."""

    def test_one_draft_per_confirm_with_its_target_line_and_its_name(self):
        """Fails when a log with one confirm of each output (rule, check, decision-record, glossary-term) does not
        give exactly the four drafts named after their summaries, each with its Target line first and the
        summary and quote of its proposal, and each path printed once."""
        self.use_log("four-outputs.jsonl")
        printed = self.drafted()
        expected = {RULE[2]: ("Target: AGENTS.md", RULE), CHECK[2]: ("Target: AGENTS.md", CHECK),
                    DECISION[2]: ("Target: ADR folder", DECISION), TERM[2]: ("Target: GLOSSARY.md", TERM)}
        self.assertEqual(self.capture_names(), sorted(expected))
        self.assertEqual(sorted(printed), sorted(os.path.join(self.captures, name) for name in expected))
        for name, (target, (summary, quote, _name)) in expected.items():
            with self.subTest(draft=name):
                text = self.read_capture(name)
                self.assertEqual(text.splitlines()[0], target)
                self.assertIn(summary, text)
                self.assertIn(quote, text)


if __name__ == "__main__":
    unittest.main()
