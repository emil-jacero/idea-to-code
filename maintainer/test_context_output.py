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

Slice S9 (A draft once, and no draft for the rest), from the requirements "A draft is written once for each
confirm", "A confirm that names no output gets no draft" and "A draft holds no home path": after it writes a draft,
the command appends a `status` by `tool` with the state `drafted` that names the confirm, with the path of the
draft in `ref`, and it writes no second draft for a confirm that has this status. A confirm with the output `none`,
with no output, or with `keep` false gets no draft and no status. When one draft would hold an absolute path under
the home folder (HOME of the call), the command exits 1, names the proposal, and writes no file and no status. The
`ref` of a status names the draft by an absolute path (the core writes a path under the home folder as `<home>/`),
or by a path from the run folder or from the current folder. More logs of maintainer/fixtures/context/output/:

- `none-and-rule.jsonl`, `dropped-and-rule.jsonl`, `no-output-and-rule.jsonl`: the proposal of `rule.jsonl` and
  its confirm with the output `rule`, then a second proposal ("Leave the burrow map as it is") whose confirm has
  the output `none`, has `keep` false, or has no output.
- `no-confirm.jsonl`: two proposals and no confirm.
- `rule-drafted.jsonl`: `rule.jsonl` and a `status` `drafted` by `tool` on its confirm.
- `one-drafted.jsonl`: `four-outputs.jsonl` and a `status` `drafted` by `tool` on the confirm of the rule.
- `mixed.jsonl`: the four confirms of `four-outputs.jsonl`, and three more proposals whose confirms have the output
  `none`, no output, and `keep` false.

A log whose quote holds a home path is written by the test from a fixture, with the quote of one proposal replaced:
a fixture holds no home path.
Slice S10 (The issue text and its refusals), from the requirements "An issue text is printed for an open lead" and
"An issue text is refused for a lead that is not open", and the block The outputs of the interface sheet:

    context-output issue --run <run folder> --lead <id>

prints a title line, a blank line and a body for `gh issue create`, from the text of the lead, its file, the check
that found it (`found_by`) and why it was left (`why_left`), for a lead that is open, `planned` or `kept`, or `sent`
with no issue in `ref` yet, and exits 0. It creates no issue, calls no tracker (the stub gh named by CONTEXT_GH
records each call in its calls file, so a call leaves that file behind) and writes nothing to the log or to a file.
A lead that is `fixed` or `dropped`, or `sent` with an issue in `ref`, exits 1, prints nothing on standard output and
says on standard error that the lead is not open; a text that would hold an absolute path under the home folder
(HOME of the call) exits 1 and prints nothing. No run folder, and an id that names no record, exit 2. The current
folder of each call is the scratch git repo of DraftCase. The lead is the one of
maintainer/fixtures/context/leads/one-open-lead.jsonl (no status: open); the logs
maintainer/fixtures/context/output/issue-<state>.jsonl hold that lead and one `status` that names it: `planned`,
`kept`, `sent` with a note in `why` and no `ref` (as the Inbox reader writes the owner's "send as an issue"),
`sent-with-issue` (`ref` `acme/tools#42`), `fixed` and `dropped`. A log whose lead text holds a home path is written
by the test from the open lead: a fixture holds no home path.
"""
import json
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
ONE_OPEN_LEAD = os.path.join(FIXTURES, "leads", "one-open-lead.jsonl")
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


# Slice S9: a draft once, and no draft for the rest.

# The confirms of the fixture logs, by output.
RULE_CONFIRM = "r-confaaaaaaaa"
CHECK_CONFIRM = "r-confbbbaaaaa"
DECISION_CONFIRM = "r-confcccaaaaa"
TERM_CONFIRM = "r-confdddaaaaa"
# The confirms of mixed.jsonl that name no output: the output `none`, no output, `keep` false.
NO_DRAFT_CONFIRMS = ("r-conffffaaaaa", "r-confgggaaaaa", "r-confhhhaaaaa")
# The proposal of the check in four-outputs.jsonl.
CHECK_PROPOSAL = "r-propbbbaaaaa"
RULE_PROPOSAL = "r-propaaaaaaaa"
# A capture that is in captures/ before the run, under a name no draft of the fixtures takes.
EARLIER_NAME = "an-earlier-capture.md"


class MarkCase(DraftCase):
    """DraftCase with readers of the log: its bytes, its records and the `drafted` statuses."""

    def log_bytes(self):
        with open(self.log, "rb") as f:
            return f.read()

    def records(self):
        with open(self.log, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]

    def new_records(self, before):
        """The records of the log after its first `before` records."""
        return self.records()[before:]

    def drafted_statuses(self, records):
        return [r for r in records if r.get("type") == "status" and (r.get("body") or {}).get("state") == "drafted"]

    def ref_file(self, ref):
        """The absolute path of the draft that a `ref` names: an absolute path (with `<home>` expanded), or a path
        from the run folder or from the current folder (the scratch repo)."""
        ref = str(ref)
        if ref.startswith("<home>"):
            ref = self.home + ref[len("<home>"):]
        if os.path.isabs(ref):
            return os.path.realpath(ref)
        for base in (self.run_dir, self.repo):
            candidate = os.path.realpath(os.path.join(base, ref))
            if os.path.exists(candidate):
                return candidate
        return os.path.realpath(os.path.join(self.run_dir, ref))

    def snapshot(self):
        """The names and texts of captures/, and the bytes of the log."""
        return ({name: self.read_capture(name) for name in self.capture_names()}, self.log_bytes())

    def write_earlier_capture(self):
        os.makedirs(self.captures, exist_ok=True)
        with open(os.path.join(self.captures, EARLIER_NAME), "w", encoding="utf-8") as f:
            f.write(EARLIER_CAPTURE)

    def use_log_with_home_quote(self, name, proposal_id):
        """Copy a fixture log, with the quote of one proposal replaced by one that holds a path under the scratch
        home (HOME of the call)."""
        with open(os.path.join(LOGS, name), encoding="utf-8") as f:
            records = [json.loads(line) for line in f if line.strip()]
        for record in records:
            if record["id"] == proposal_id:
                record["body"]["quote"] = "Copy the counts from %s/notes/wombats.txt first." % self.home
        with open(self.log, "w", encoding="utf-8") as f:
            for record in records:
                f.write(json.dumps(record) + "\n")


class ConfirmIsMarkedTest(MarkCase):
    """Scenario: The confirm is marked."""

    def test_a_draft_appends_one_status_drafted_that_names_its_confirm(self):
        """Fails when the draft of the confirm of a rule does not append exactly one record to the log: a `status`
        with the state `drafted` whose `about` is the confirm."""
        self.use_log("rule.jsonl")
        before = len(self.records())
        self.drafted()
        new = self.new_records(before)
        self.assertEqual(len(new), 1, new)
        self.assertEqual(new[0].get("type"), "status", new[0])
        self.assertEqual(new[0]["body"].get("state"), "drafted", new[0])
        self.assertEqual(new[0].get("about"), [RULE_CONFIRM], new[0])

    def test_the_status_drafted_is_by_tool(self):
        """Fails when the `status` `drafted` that a draft appends is not by `tool`."""
        self.use_log("rule.jsonl")
        self.drafted()
        statuses = self.drafted_statuses(self.records())
        self.assertEqual(len(statuses), 1, statuses)
        self.assertEqual(statuses[0].get("by"), "tool", statuses[0])

    def test_the_status_drafted_holds_the_path_of_the_draft_in_ref(self):
        """Fails when the `ref` of the `status` `drafted` does not name the draft that the run wrote and printed,
        `captures/keep-commit-titles-short.md`."""
        self.use_log("rule.jsonl")
        printed = self.drafted()
        statuses = self.drafted_statuses(self.records())
        self.assertEqual(len(statuses), 1, statuses)
        ref = statuses[0]["body"].get("ref")
        self.assertTrue(ref, statuses[0])
        self.assertEqual(self.ref_file(ref), os.path.join(self.captures, RULE[2]))
        self.assertEqual(printed, [os.path.join(self.captures, RULE[2])])

    def test_each_of_four_confirms_gets_a_status_with_the_path_of_its_own_draft(self):
        """Fails when, of four confirms with the four outputs, any confirm does not get exactly one `status`
        `drafted` whose `ref` names the draft of its own proposal."""
        self.use_log("four-outputs.jsonl")
        self.drafted()
        expected = {RULE_CONFIRM: RULE[2], CHECK_CONFIRM: CHECK[2], DECISION_CONFIRM: DECISION[2],
                    TERM_CONFIRM: TERM[2]}
        statuses = self.drafted_statuses(self.records())
        got = {}
        for status in statuses:
            for ident in status.get("about") or []:
                got.setdefault(ident, []).append(self.ref_file(status["body"].get("ref", "")))
        self.assertEqual(got, {ident: [os.path.join(self.captures, name)] for ident, name in expected.items()})

    def test_the_log_with_the_status_passes_the_check_of_the_record_command(self):
        """Fails when the draft appends no `status` `drafted`, or the log it leaves is not clean for
        `context-record check` (exit 0, no finding)."""
        self.use_log("rule.jsonl")
        self.drafted()
        self.assertEqual(len(self.drafted_statuses(self.records())), 1)
        done = subprocess.run([sys.executable, os.path.join(CONTEXT, "context-record.py"), "check", "--run",
                               self.run_dir], capture_output=True, text=True, env=self.env(), cwd=self.repo,
                              timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(done.stdout.strip(), "")


class DraftedSourceTest(MarkCase):
    """Fix round 1 of context-leads, a lead of verify pass 1: the `status` `drafted` carries the source of the
    command that writes it. A record from a command has the source kind `tool` and the name of that command as its
    ref (skills/context/REFERENCE.md, 1, "Source form"), so the status that `context-output draft`
    appends has the source `tool:context-output`, not the core's default `tool:context-record`."""

    def test_the_status_drafted_has_the_source_tool_context_output(self):
        """Fails when the `status` `drafted` that a draft appends carries a source other than `tool:context-output`, such as the core's default `tool:context-record`."""
        self.use_log("rule.jsonl")
        self.drafted()
        statuses = self.drafted_statuses(self.records())
        self.assertEqual(len(statuses), 1, statuses)
        self.assertEqual(statuses[0].get("source"), "tool:context-output", statuses[0])


class SecondRunTest(MarkCase):
    """Scenario: A second run writes nothing."""

    def test_a_second_run_with_no_new_confirm_prints_nothing(self):
        """Fails when a second run of `context-output draft` on the same log, with no new confirm, does not exit 0
        with nothing on standard output."""
        self.use_log("four-outputs.jsonl")
        self.drafted()
        done = self.draft()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")

    def test_a_second_run_with_no_new_confirm_writes_no_file(self):
        """Fails when a second run with no new confirm adds or changes a file in captures/."""
        self.use_log("four-outputs.jsonl")
        self.drafted()
        files, _log = self.snapshot()
        self.draft()
        self.assertEqual(self.snapshot()[0], files)

    def test_a_second_run_with_no_new_confirm_appends_no_record(self):
        """Fails when a second run with no new confirm changes the log that the first run left with its four
        `status` `drafted` records."""
        self.use_log("four-outputs.jsonl")
        self.drafted()
        self.assertEqual(len(self.drafted_statuses(self.records())), 4)
        log = self.log_bytes()
        self.draft()
        self.assertEqual(self.log_bytes(), log)

    def test_a_confirm_with_a_status_drafted_gets_no_draft(self):
        """Fails when a confirm that a `status` `drafted` names gets a draft, though its earlier draft is no longer
        in captures/: the status, not the file, marks it; the run prints nothing, writes no file, appends no
        record and exits 0."""
        self.use_log("rule-drafted.jsonl")
        log = self.log_bytes()
        done = self.draft()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.capture_names(), [])
        self.assertEqual(self.log_bytes(), log)

    def test_only_the_confirms_with_no_status_drafted_are_drafted(self):
        """Fails when, of four confirms of which the rule's has a `status` `drafted`, the run does not draft exactly
        the other three, print their paths, and append one `status` `drafted` for each of them and none for the
        rule's."""
        self.use_log("one-drafted.jsonl")
        before = len(self.records())
        printed = self.drafted()
        names = sorted((CHECK[2], DECISION[2], TERM[2]))
        self.assertEqual(self.capture_names(), names)
        self.assertEqual(sorted(printed), [os.path.join(self.captures, name) for name in names])
        named = sorted(i for s in self.drafted_statuses(self.new_records(before)) for i in s.get("about") or [])
        self.assertEqual(named, sorted((CHECK_CONFIRM, DECISION_CONFIRM, TERM_CONFIRM)))

    def test_a_new_confirm_after_a_run_gets_its_draft_and_the_rest_none(self):
        """Fails when, after a run that drafted the rule, a new proposal and its confirm with the output `check`
        added to the log do not give, on the next run, exactly the draft of the check, its path printed, and one
        `status` `drafted` on its confirm."""
        self.use_log("rule.jsonl")
        self.drafted()
        with open(os.path.join(LOGS, "four-outputs.jsonl"), encoding="utf-8") as f:
            added = [line for line in f if '"%s"' % CHECK_PROPOSAL in line]
        self.assertEqual(len(added), 2, added)
        with open(self.log, "a", encoding="utf-8") as f:
            f.writelines(added)
        before = len(self.records())
        printed = self.drafted()
        self.assertEqual(printed, [os.path.join(self.captures, CHECK[2])])
        self.assertEqual(self.capture_names(), sorted((RULE[2], CHECK[2])))
        new = self.new_records(before)
        self.assertEqual([(r.get("type"), r.get("about")) for r in new], [("status", [CHECK_CONFIRM])])


class NoDraftForTheRestTest(MarkCase):
    """Scenarios: Keep as it is, Dropped (and the confirm with no output of the same requirement)."""

    def assert_only_the_rule_is_drafted(self):
        before = len(self.records())
        printed = self.drafted()
        self.assertEqual(self.capture_names(), [RULE[2]])
        self.assertEqual(printed, [os.path.join(self.captures, RULE[2])])
        named = [s.get("about") for s in self.new_records(before) if s.get("type") == "status"]
        self.assertEqual(named, [[RULE_CONFIRM]])

    def test_keep_as_it_is_a_confirm_with_output_none_gets_no_draft_and_no_status(self):
        """Scenario: Keep as it is. Fails when a confirm with the output `none` gets a file in captures/ or a
        `status`, beside a confirm with the output `rule` in the same log that gets its draft and its status."""
        self.use_log("none-and-rule.jsonl")
        self.assert_only_the_rule_is_drafted()

    def test_dropped_a_confirm_with_keep_false_gets_no_draft_and_no_status(self):
        """Scenario: Dropped. Fails when a confirm with `keep` false (and the output `rule`) gets a file in
        captures/ or a `status`, beside a kept confirm with the output `rule` that gets its draft and its status."""
        self.use_log("dropped-and-rule.jsonl")
        self.assert_only_the_rule_is_drafted()

    def test_a_confirm_with_no_output_gets_no_draft_and_no_status(self):
        """Requirement: A confirm that names no output gets no draft. Fails when a kept confirm with no output
        gets a file in captures/ or a `status`, beside a confirm with the output `rule` that gets its draft and
        its status."""
        self.use_log("no-output-and-rule.jsonl")
        self.assert_only_the_rule_is_drafted()


class NoConfirmTest(MarkCase):
    """Scenario: No confirm."""

    def test_a_log_with_no_confirm_prints_nothing_and_exits_0(self):
        """Fails when a log with proposals and no confirm does not exit 0 with nothing on standard output, or the
        run writes a file in captures/ or changes the log."""
        self.use_log("no-confirm.jsonl")
        log = self.log_bytes()
        done = self.draft()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.capture_names(), [])
        self.assertEqual(self.log_bytes(), log)


class HomePathInAQuoteTest(MarkCase):
    """Scenario: A home path in a quote."""

    def test_a_home_path_in_a_quote_exits_1(self):
        """Fails when a confirm with the output `rule` that names a proposal whose quote holds a path under the
        home folder does not make the command exit 1."""
        self.use_log_with_home_quote("rule.jsonl", RULE_PROPOSAL)
        done = self.draft()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)

    def test_a_home_path_in_a_quote_names_the_proposal(self):
        """Fails when the refusal of a draft whose quote holds a home path does not name the proposal, by its id
        or by its summary, on standard output or standard error."""
        self.use_log_with_home_quote("rule.jsonl", RULE_PROPOSAL)
        done = self.draft()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        said = done.stdout + done.stderr
        self.assertTrue(RULE_PROPOSAL in said or RULE[0] in said, said)

    def test_a_home_path_in_a_quote_leaves_captures_and_the_log_unchanged(self):
        """Fails when, with an earlier capture in captures/, a draft whose quote holds a home path adds or changes a
        file in captures/ or changes the log."""
        self.write_earlier_capture()
        self.use_log_with_home_quote("rule.jsonl", RULE_PROPOSAL)
        before = self.snapshot()
        done = self.draft()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(self.snapshot(), before)

    def test_one_home_path_among_four_drafts_writes_no_draft_at_all(self):
        """Fails when, of four confirms with outputs, the one whose proposal's quote holds a home path does not
        stop the whole run: exit 1, no file in captures/ (not even the three clean drafts), the log unchanged, and
        no draft path printed."""
        self.use_log_with_home_quote("four-outputs.jsonl", CHECK_PROPOSAL)
        log = self.log_bytes()
        done = self.draft()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(self.capture_names(), [])
        self.assertEqual(self.log_bytes(), log)
        self.assertNotIn("captures", done.stdout)


class DraftOnceDoneWhenTest(MarkCase):
    """Done when (slice S9): a confirm gets one draft and a status `drafted`, a confirm with no output gets none,
    and a draft that would hold a home path exits 1 and writes nothing (the last part: HomePathInAQuoteTest)."""

    def test_each_confirm_with_an_output_gets_one_draft_and_one_status_and_the_rest_none(self):
        """Fails when a log with the four outputs and three confirms that name no output (`none`, no output, `keep`
        false) does not give exactly the four drafts and one `status` `drafted` by `tool` per draft, naming its
        confirm with its path, and no draft and no status for the other three; and when a second run then prints,
        writes or appends anything."""
        self.use_log("mixed.jsonl")
        before = len(self.records())
        self.drafted()
        expected = {RULE_CONFIRM: RULE[2], CHECK_CONFIRM: CHECK[2], DECISION_CONFIRM: DECISION[2],
                    TERM_CONFIRM: TERM[2]}
        self.assertEqual(self.capture_names(), sorted(expected.values()))
        new = self.new_records(before)
        self.assertEqual(len(new), 4, new)
        got = {}
        for record in new:
            self.assertEqual((record.get("type"), record.get("by"), record["body"].get("state")),
                             ("status", "tool", "drafted"), record)
            for ident in record.get("about") or []:
                got[ident] = self.ref_file(record["body"].get("ref", ""))
        self.assertEqual(got, {ident: os.path.join(self.captures, name) for ident, name in expected.items()})
        for ident in NO_DRAFT_CONFIRMS:
            self.assertNotIn(ident, got)
        after = self.snapshot()
        done = self.draft()
        self.assertEqual((done.returncode, done.stdout), (0, ""), done.stderr)
        self.assertEqual(self.snapshot(), after)


# The lead of maintainer/fixtures/context/leads/one-open-lead.jsonl and of the issue-<state>.jsonl logs.
LEAD_ID = "r-6sq3k2ab7wmz"
LEAD_TEXT = "The wombat tally drops the last sighting of each night"
LEAD_FILE = "skills/build/SKILL.md:40"
LEAD_FOUND_BY = "code review"
LEAD_WHY_LEFT = "Outside the scope of this change."
# An id of the form of the core that names no record of any fixture log.
NO_SUCH_ID = "r-6sq3kzzzzzzz"


class IssueCase(DraftCase):
    """DraftCase with the issue print, the calls file of the stub gh and a snapshot of every file of the scratch."""

    def use_lead_log(self, name=None):
        """Copy the log of the open lead, or the fixture log `issue-<name>.jsonl` of the output fixtures."""
        if name is None:
            shutil.copy(ONE_OPEN_LEAD, self.log)
        else:
            self.use_log("issue-%s.jsonl" % name)

    def issue(self, lead=LEAD_ID, run=None):
        return subprocess.run([sys.executable, OUTPUT, "issue", "--run", self.run_dir if run is None else run,
                               "--lead", lead], capture_output=True, text=True, env=self.env(), cwd=self.repo,
                              timeout=60)

    def gh_calls(self):
        return os.path.join(self.tmp, "gh-calls.jsonl")

    def tree(self):
        """Every file under the temporary folder, outside `.git` of the scratch repo, with its bytes."""
        found = {}
        for folder, dirs, files in os.walk(self.tmp):
            dirs[:] = [d for d in dirs if d != ".git"]
            for name in files:
                path = os.path.join(folder, name)
                with open(path, "rb") as f:
                    found[os.path.relpath(path, self.tmp)] = f.read()
        return found

    def assert_issue_text(self, done):
        """Exit 0, a title line, a blank line and a body that holds the lead text, its file and its found_by;
        return the body."""
        self.assertEqual(done.returncode, 0, "exit %d, stderr: %s" % (done.returncode, done.stderr))
        lines = done.stdout.splitlines()
        self.assertGreaterEqual(len(lines), 3, done.stdout)
        self.assertTrue(lines[0].strip(), "the first line is no title line:\n%s" % done.stdout)
        self.assertEqual(lines[1], "", "the second line is not blank:\n%s" % done.stdout)
        body = "\n".join(lines[2:])
        for part in (LEAD_TEXT, LEAD_FILE, LEAD_FOUND_BY):
            self.assertIn(part, body)
        return body

    def assert_refused_not_open(self, done):
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertIn("not open", done.stderr.lower(), "standard error does not say that the lead is not open")


class IssueTextTest(IssueCase):
    """Scenario: The issue text."""

    def test_an_open_lead_prints_a_title_line_a_blank_line_and_a_body_with_its_text_file_and_found_by(self):
        """Fails when `context-output issue` on a lead with no status does not exit 0, or standard output is not
        a title line, a blank line and a body that holds the lead text, its file and its found_by."""
        self.use_lead_log()
        self.assert_issue_text(self.issue())

    def test_the_body_holds_why_the_lead_was_left(self):
        """Fails when the body of the issue text of a lead with a why_left does not hold that why_left (the
        requirement names why it was left as a source of the text)."""
        self.use_lead_log()
        self.assertIn(LEAD_WHY_LEFT, self.assert_issue_text(self.issue()))


class PlannedOrKeptLeadIsPrintedTest(IssueCase):
    """Scenario: A planned or kept lead is printed."""

    def test_a_planned_lead_is_printed(self):
        """Fails when a lead whose status is `planned` does not exit 0 with the issue text."""
        self.use_lead_log("planned")
        self.assert_issue_text(self.issue())

    def test_a_kept_lead_is_printed(self):
        """Fails when a lead whose status is `kept` does not exit 0 with the issue text."""
        self.use_lead_log("kept")
        self.assert_issue_text(self.issue())


class SentLeadIsPrintedTest(IssueCase):
    """Scenario: A lead the owner chose to send is printed."""

    def test_a_sent_lead_with_no_issue_in_ref_is_printed(self):
        """Fails when a lead whose status is `sent` by `owner`, with a note and no `ref`, does not exit 0 with the
        issue text."""
        self.use_lead_log("sent")
        self.assert_issue_text(self.issue())


class NothingIsCreatedTest(IssueCase):
    """Scenario: Nothing is created."""

    def assert_nothing_created(self, name):
        self.use_lead_log(name)
        before = self.tree()
        self.assert_issue_text(self.issue())
        self.assertFalse(os.path.exists(self.gh_calls()), "the stub gh was called")
        self.assertEqual(self.tree(), before, "a file of the scratch changed, or a new one was written")

    def test_an_open_lead_calls_no_gh_and_leaves_the_log_and_the_run_folder_as_before(self):
        """Fails when the issue print of an open lead calls the stub gh named by CONTEXT_GH, or changes, adds or
        removes a file of the log, the run folder, the scratch repo or the scratch home."""
        self.assert_nothing_created(None)

    def test_a_sent_lead_calls_no_gh_and_leaves_the_log_and_the_run_folder_as_before(self):
        """Fails when the issue print of a lead the owner chose to send calls the stub gh, or changes a file: the
        print writes no `ref` of an issue into the log."""
        self.assert_nothing_created("sent")


class FixedLeadTest(IssueCase):
    """Scenario: A lead that was fixed."""

    def test_a_fixed_lead_exits_1_prints_nothing_and_says_it_is_not_open(self):
        """Fails when a lead whose status is `fixed` does not exit 1, prints any issue text, or standard error
        does not say that the lead is not open."""
        self.use_lead_log("fixed")
        self.assert_refused_not_open(self.issue())


class HomePathInTheLeadTest(IssueCase):
    """Scenario: A home path in the lead."""

    def test_a_lead_text_with_a_home_path_exits_1_and_prints_nothing(self):
        """Fails when an open lead whose text holds an absolute path under the home folder does not exit 1, or
        prints anything on standard output."""
        with open(ONE_OPEN_LEAD, encoding="utf-8") as f:
            record = json.loads(f.readline())
        record["body"]["text"] = "The wombat tally in %s/notes/tally.txt drops the last sighting" % self.home
        with open(self.log, "w", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
        before = self.tree()
        done = self.issue()
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertNotIn(self.home, done.stderr)
        self.assertEqual(self.tree(), before)


class NoSuchIdTest(IssueCase):
    """Scenario: No such id."""

    def test_an_id_that_names_no_record_exits_2_and_prints_nothing(self):
        """Fails when an id that names no record of the run does not exit 2, or prints anything on standard
        output."""
        self.use_lead_log()
        done = self.issue(lead=NO_SUCH_ID)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")


class IssueWithNoRunFolderTest(IssueCase):
    """Scenario: Issue with no run folder."""

    def test_a_run_that_is_no_folder_exits_2_and_prints_nothing(self):
        """Fails when `--run` names a path that does not exist and the command does not exit 2, or prints
        anything on standard output."""
        done = self.issue(run=os.path.join(self.tmp, "runs", "acme", "no-such-run"))
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")

    def test_a_run_that_is_a_file_exits_2(self):
        """Fails when `--run` names a file, which is no folder, and the command does not exit 2."""
        self.use_lead_log()
        done = self.issue(run=self.log)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")


class IssueDoneWhenTest(IssueCase):
    """Done when (slice S10): the issue print gives the text for an open, planned or kept lead and for a lead the
    owner chose to send, creates nothing, and refuses a lead that is fixed, dropped or sent with an issue, a home
    path and a missing id with the exit codes of the sheet. The open, planned, kept and sent cases, the home path,
    the missing id and nothing created are the scenario tests above; this class adds the refusals the scenarios do
    not name."""

    def test_a_dropped_lead_exits_1_prints_nothing_and_says_it_is_not_open(self):
        """Fails when a lead whose status is `dropped` does not exit 1, prints any issue text, or standard error
        does not say that the lead is not open."""
        self.use_lead_log("dropped")
        self.assert_refused_not_open(self.issue())

    def test_a_lead_sent_with_an_issue_in_ref_exits_1_prints_nothing_and_says_it_is_not_open(self):
        """Fails when a lead whose status is `sent` with `acme/tools#42` in `ref` does not exit 1, prints any
        issue text, or standard error does not say that the lead is not open."""
        self.use_lead_log("sent-with-issue")
        self.assert_refused_not_open(self.issue())

    def test_each_state_gives_the_exit_code_of_the_sheet_and_no_call_of_gh(self):
        """Fails when, over the open lead and each status log, the exit codes are not 0 for open, planned, kept
        and sent with no issue, and 1 for fixed, dropped and sent with an issue; or when any of these calls the
        stub gh."""
        expected = {None: 0, "planned": 0, "kept": 0, "sent": 0, "fixed": 1, "dropped": 1, "sent-with-issue": 1}
        got = {}
        for name in expected:
            self.use_lead_log(name)
            got[name] = self.issue().returncode
        self.assertEqual(got, expected)
        self.assertFalse(os.path.exists(self.gh_calls()), "the stub gh was called")


if __name__ == "__main__":
    unittest.main()
