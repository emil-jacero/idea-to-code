"""Tests for skills/setup/check_config.py, run as a command on fixture repos.

Each fixture under maintainer/fixtures/check_config/ is the root of a repo that
holds one i2c.yaml. The expected values come from the change
project-config-and-setup: its spec of the project config and its design.

The tests of a linked worktree build their repos with git in a temporary folder: a
primary checkout, a linked worktree of it in another folder (`git worktree add`), and
the i2c.yaml of the workspace in the folder that holds the primary checkout.

The tests of fix slice S12 build a git submodule (`git submodule add`) and a repo made with
`git init --separate-git-dir` the same way. They run the lines of Find the run folder in
skills/grilling/RUN.md in those repos for `M`, the root of the checkout, whose folder above is
the folder that the owner gate reads, and run the check script with `--root` at that root.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_CONFIG = REPO_ROOT / "skills" / "setup" / "check_config.py"
FIXTURES = REPO_ROOT / "maintainer" / "fixtures" / "check_config"


def run_check(root, env=None):
    """Run the check script on a repo root; return the exit code and all output."""
    result = subprocess.run(
        [sys.executable, str(CHECK_CONFIG), "--root", str(root)],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        env=env,
    )
    return result.returncode, result.stdout + result.stderr


def git_env():
    """The environment of a git call on a scratch repo.

    No `GIT_*` variable of the caller reaches it (a hook sets `GIT_DIR`), and no config
    file of the user or of the machine (a signing rule would stop the commit).
    """
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update({
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "test",
        "GIT_AUTHOR_EMAIL": "test@localhost",
        "GIT_COMMITTER_NAME": "test",
        "GIT_COMMITTER_EMAIL": "test@localhost",
    })
    return env


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, env=git_env(), check=True,
                   capture_output=True, text=True)


# The name of the folder that holds the primary checkout. A finding on the file of the
# workspace names this folder in its path.
WORKSPACE_FOLDER = "the-workspace"
WORKSPACE_FILE = str(Path(WORKSPACE_FOLDER) / "i2c.yaml")

# The i2c.yaml of the folder that holds the primary checkout. Each holds a `workspace`
# block only, the one block that is read there.
# Scenario Another key in the block: a `workspace` block holds a `gates` key.
WORKSPACE_WITH_GATES = "workspace:\n  review_tool: plannotator\n  gates:\n    plan: off\n"
# The review tool is `plannotator` or `none`: this value is neither.
WORKSPACE_WITH_MISSPELT_TOOL = "workspace:\n  review_tool: planotator\n"
# Scenario The workspace wins: a block that is well formed.
WORKSPACE_WELL_FORMED = "workspace:\n  review_tool: none\n"


def make_checkouts(tmp, workspace_text):
    """Build a primary checkout and a linked worktree of it; return their two roots.

    <tmp>/the-workspace/i2c.yaml    the file of the workspace, when `workspace_text` is given
    <tmp>/the-workspace/repo/       the primary checkout, with the i2c.yaml of fixture `valid`
    <tmp>/elsewhere/repo-linked/    a linked worktree of it: its folder above holds no i2c.yaml
    """
    workspace = Path(tmp) / WORKSPACE_FOLDER
    primary = workspace / "repo"
    primary.mkdir(parents=True)
    if workspace_text is not None:
        (workspace / "i2c.yaml").write_text(workspace_text, encoding="utf-8")
    shutil.copy(FIXTURES / "valid" / "i2c.yaml", primary / "i2c.yaml")
    git(primary, "init", "-q")
    git(primary, "add", "i2c.yaml")
    git(primary, "commit", "-q", "-m", "add the config file")
    linked = Path(tmp) / "elsewhere" / "repo-linked"
    linked.parent.mkdir()
    git(primary, "worktree", "add", "-q", "--detach", str(linked))
    return primary, linked


class CheckConfigTestCase(unittest.TestCase):
    def assert_passes(self, fixture):
        code, output = run_check(FIXTURES / fixture)
        self.assertEqual(code, 0, output)
        return output

    def assert_fails_naming(self, root, key):
        code, output = run_check(root)
        self.assertEqual(code, 1, output)
        self.assertIn(key, output)
        self.assertIn("i2c.yaml", output)
        return output


class TestWellFormedFile(CheckConfigTestCase):
    def test_parts_and_gates_alone_pass(self):
        self.assert_passes("valid")

    def test_example_file_passes(self):
        # Task 1.3 and the Done when line of slice S1.
        self.assertTrue((REPO_ROOT / "examples" / "i2c.yaml").is_file(),
                        "examples/i2c.yaml is missing")
        code, output = run_check(REPO_ROOT / "examples")
        self.assertEqual(code, 0, output)


class TestNoFile(CheckConfigTestCase):
    def test_root_without_file_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            code, output = run_check(root)
        self.assertEqual(code, 2, output)


class TestTopLevelBlocks(CheckConfigTestCase):
    def test_a_sixth_block_fails_and_is_named(self):
        # Scenario: A sixth block.
        self.assert_fails_naming(FIXTURES / "sixth_block", "extras")


class TestRulesBlock(CheckConfigTestCase):
    def test_rules_text_is_refused(self):
        # Scenario: Text rules stay in the repo guide (the check).
        self.assert_fails_naming(FIXTURES / "rules_text", "rules.text")

    def test_an_added_rule_passes(self):
        # Scenario: An added rule (the check).
        self.assert_passes("added_rule")

    def test_a_section_of_the_projects_own_passes(self):
        # Scenario: A section of the project's own (the check).
        self.assert_passes("own_section")

    def test_a_key_with_a_typing_error_fails_and_is_named(self):
        # Scenario: A key with a typing error.
        self.assert_fails_naming(FIXTURES / "key_typo", "rules.pull_request.wordcap")

    def test_word_cap_that_is_no_number_fails(self):
        # Scenario: A wrong kind of value (design: word_cap is a number).
        self.assert_fails_naming(FIXTURES / "wrong_kind_word_cap",
                                 "rules.pull_request.word_cap")


class TestSwitches(CheckConfigTestCase):
    def test_a_missing_switch_fails_and_is_named(self):
        # Scenario: A switch is missing.
        self.assert_fails_naming(FIXTURES / "switch_missing", "parts.side_steps")

    def test_a_key_of_a_part_that_is_off_is_reported_and_passes(self):
        # Scenario: A switch disagrees with a value (the report).
        output = self.assert_passes("switch_disagrees")
        self.assertIn("commands.slice_check", output)

    def test_a_key_of_a_part_that_is_on_is_not_reported(self):
        # Scenario: A switch disagrees with a value: the report is for an off part only.
        output = self.assert_passes("switch_on_with_value")
        self.assertNotIn("commands.slice_check", output)


SETUP_SKILL = REPO_ROOT / "skills" / "setup" / "SKILL.md"
EXAMPLE_PARTS = (REPO_ROOT / "examples" / "i2c.yaml").read_text(encoding="utf-8")


def example_with_switch(value):
    """The text of examples/i2c.yaml with the switch of the chief of staff set, or dropped.

    The example file is read as text and the lines of the key are cut out, so the other
    keys of the `parts` block stay as the example shows them.
    """
    lines = [line for line in EXAMPLE_PARTS.splitlines()
             if not line.strip().startswith("chief_of_staff:")]
    if value is not None:
        index = next(i for i, line in enumerate(lines) if line.startswith("parts:"))
        lines.insert(index + 1, "  chief_of_staff: %s" % value)
    return "\n".join(lines) + "\n"


class TestChiefOfStaffSwitch(CheckConfigTestCase):
    """Slice S1: the switch parts.chief_of_staff, run as the check script on a repo folder."""

    def check_text(self, text):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            (root / "i2c.yaml").write_text(text, encoding="utf-8")
            return run_check(root)

    def test_the_switch_missing_fails_and_is_named(self):
        # Scenario: The switch of the chief of staff is missing.
        code, output = self.check_text(example_with_switch(None))
        self.assertEqual(code, 1, output)
        self.assertIn("parts.chief_of_staff", output)
        self.assertIn("i2c.yaml", output)

    def test_the_switch_on_passes(self):
        # Scenario: The switch of the chief of staff has a value (on).
        code, output = self.check_text(example_with_switch("on"))
        self.assertEqual(code, 0, output)

    def test_the_switch_off_passes(self):
        # Scenario: The switch of the chief of staff has a value (off).
        code, output = self.check_text(example_with_switch("off"))
        self.assertEqual(code, 0, output)

    def test_a_value_that_is_no_switch_fails_and_names_the_values(self):
        # Scenario: The switch of the chief of staff has a value: only on or off is accepted.
        # The key is named by the unknown-key message today, so the test asks for the
        # message of a switch: the key and the values that it accepts.
        code, output = self.check_text(example_with_switch("maybe"))
        self.assertEqual(code, 1, output)
        line = next((l for l in output.splitlines() if "parts.chief_of_staff" in l), "")
        self.assertIn("on or off", line, output)
        self.assertNotIn("not a known key", line, output)


class TestSetupMendsTheSwitch(unittest.TestCase):
    """Scenario: Setup mends a file from before the switch (a text test of the setup skill)."""

    def setUp(self):
        self.text = SETUP_SKILL.read_text(encoding="utf-8")

    def test_setup_asks_for_the_chief_of_staff_part(self):
        step = self.text.split("5. **The choices.**")[1].split("6. **The writes.**")[0]
        self.assertIn("chief of staff", step.lower())
        self.assertIn("parts.chief_of_staff", step)

    def test_setup_names_that_the_part_needs_claude_code(self):
        step = self.text.split("5. **The choices.**")[1].split("6. **The writes.**")[0]
        line = next((l for l in step.splitlines() if "chief of staff" in l.lower()), "")
        self.assertIn("Claude Code", line)

    def test_setup_asks_that_one_switch_in_a_file_from_before(self):
        # Scenario: Setup mends a file from before the switch. One passage names the key,
        # says the file holds none, says that setup asks that one switch only, writes it,
        # and runs the check script after.
        passages = [p for p in re.split(r"\n\s*\n", self.text) if "parts.chief_of_staff" in p]
        mend = [p for p in passages
                if re.search(r"(?i)\b(missing|holds no|has no|without)\b|no `parts\.chief_of_staff`", p)]
        self.assertTrue(mend, "no passage on a file that holds no parts.chief_of_staff")
        text = " ".join(mend)
        self.assertRegex(text, r"(?i)\b(only|that one|one switch)\b", "does not limit the ask to that switch")
        self.assertRegex(text, r"(?i)\bwrit(e|es|ten)\b", "does not say that the switch is written")
        self.assertRegex(text, r"check_config\.py|check script", "does not run the check after the write")


class TestGlossarySwitchOff(CheckConfigTestCase):
    """Scenario A switch disagrees with a value, for the part glossary and decision records.

    Fixture `glossary_off_decision_keys`: `parts.glossary_and_decision_records` is `off`
    and every key of `rules.decision_records` is set. Only the capture of the
    domain-modeling skill reads `decision_home`, `cross_repo_decisions` and
    `term_backing`; other skills still read `adr_folder`, so the switch leaves it read.
    """

    FIXTURE = "glossary_off_decision_keys"
    SWITCH = "because parts.glossary_and_decision_records is off"

    def report_lines(self, output, dotted):
        """The lines that report the key `dotted` itself as not read."""
        pattern = re.compile(r": %s: not read, " % re.escape(dotted))
        return [line for line in output.splitlines() if pattern.search(line)]

    def test_guard_the_check_passes(self):
        # Guard: exit 0 holds today; a key of a part that is off never fails the check.
        self.assert_passes(self.FIXTURE)

    def test_the_keys_of_the_capture_are_reported_as_not_read(self):
        output = self.assert_passes(self.FIXTURE)
        for key in ("decision_home", "cross_repo_decisions", "term_backing"):
            dotted = "rules.decision_records." + key
            lines = self.report_lines(output, dotted)
            self.assertEqual(len(lines), 1, "%s is not reported once:\n%s" % (dotted, output))
            self.assertIn(self.SWITCH, lines[0])
            self.assertIn("i2c.yaml", lines[0])

    def test_the_block_as_a_whole_is_not_reported(self):
        output = self.assert_passes(self.FIXTURE)
        self.assertEqual(self.report_lines(output, "rules.decision_records"), [], output)

    def test_guard_the_adr_folder_is_not_reported(self):
        # Guard: holds today, as only the block as a whole is reported; it keeps the
        # narrowed entry from taking in `adr_folder`, which other skills still read.
        output = self.assert_passes(self.FIXTURE)
        self.assertNotIn("rules.decision_records.adr_folder", output)


class TestGates(CheckConfigTestCase):
    def test_a_wrong_kind_of_value_names_the_key_and_the_values(self):
        # Scenario: A wrong kind of value.
        # Design: one line per finding, with the file, the key and what it accepts.
        output = self.assert_fails_naming(FIXTURES / "wrong_kind_gate", "gates.plan")
        lines = [line for line in output.splitlines() if "gates.plan" in line]
        self.assertTrue(
            any(re.search(r"\bon\b", line) and re.search(r"\boff\b", line)
                for line in lines),
            output,
        )

    def test_yaml_true_and_false_pass_for_a_gate(self):
        # Design: the script also accepts the YAML values true and false for on and off.
        self.assert_passes("gate_true_false")


class TestWorkspaceBlock(CheckConfigTestCase):
    def test_another_key_in_the_block_fails_and_is_named(self):
        # Scenario: Another key in the block (the block in the repo's own file).
        self.assert_fails_naming(FIXTURES / "workspace_other_key", "workspace.gates")

    def test_another_key_in_the_block_one_folder_above_fails(self):
        # Scenario: Another key in the block (the file in the folder above the root).
        self.assert_fails_naming(FIXTURES / "workspace_above_other_key" / "repo",
                                 "workspace.gates")


class TestWorkspaceBlockAndLinkedWorktree(CheckConfigTestCase):
    """Requirement A workspace may override the review tool: the owner gate reads the
    `workspace` block of the i2c.yaml in the folder that holds the main (primary) checkout
    of the repo, and the check script fails on any other key in that block. A step command
    that runs in a linked worktree calls the script with the root of that worktree."""

    def assert_fails_on_the_workspace_file(self, root, key):
        """Exit 1, and one line names the key together with the file of the workspace."""
        code, output = run_check(root, env=git_env())
        self.assertEqual(code, 1, output)
        lines = [line for line in output.splitlines()
                 if key in line and WORKSPACE_FILE in line]
        self.assertTrue(lines, "no line names %s with %s:\n%s" % (key, WORKSPACE_FILE, output))
        return lines

    def test_another_key_in_the_block_fails_from_a_linked_worktree(self):
        # Scenario: Another key in the block. The root is a linked worktree in another
        # folder than the primary checkout.
        with tempfile.TemporaryDirectory() as tmp:
            _, linked = make_checkouts(tmp, WORKSPACE_WITH_GATES)
            self.assert_fails_on_the_workspace_file(linked, "workspace.gates")

    def test_a_misspelt_review_tool_fails_from_a_linked_worktree(self):
        # Scenario: A wrong kind of value, in the block that the owner gate reads: the
        # script names the key and the values that it accepts.
        with tempfile.TemporaryDirectory() as tmp:
            _, linked = make_checkouts(tmp, WORKSPACE_WITH_MISSPELT_TOOL)
            lines = self.assert_fails_on_the_workspace_file(linked, "workspace.review_tool")
        self.assertTrue(
            any(re.search(r"\bplannotator\b", line) and re.search(r"\bnone\b", line)
                for line in lines),
            lines,
        )

    def test_guard_the_block_is_checked_from_the_primary_checkout(self):
        # Guard: from the primary checkout, the script reads the same file as today.
        cases = [(WORKSPACE_WITH_GATES, "workspace.gates"),
                 (WORKSPACE_WITH_MISSPELT_TOOL, "workspace.review_tool")]
        for text, key in cases:
            with self.subTest(key=key), tempfile.TemporaryDirectory() as tmp:
                primary, _ = make_checkouts(tmp, text)
                self.assert_fails_on_the_workspace_file(primary, key)

    def test_guard_a_well_formed_block_passes_from_both_checkouts(self):
        # Guard, scenario The workspace wins: the file of the workspace holds its block
        # and no other key, and the script reads no other key of that file.
        with tempfile.TemporaryDirectory() as tmp:
            for name, root in zip(("primary", "linked"),
                                  make_checkouts(tmp, WORKSPACE_WELL_FORMED)):
                with self.subTest(root=name):
                    code, output = run_check(root, env=git_env())
                    self.assertEqual(code, 0, output)

    def test_guard_a_lone_clone_passes_from_both_checkouts(self):
        # Guard, scenario A lone clone: the folder above the repo holds no i2c.yaml.
        with tempfile.TemporaryDirectory() as tmp:
            for name, root in zip(("primary", "linked"), make_checkouts(tmp, None)):
                with self.subTest(root=name):
                    code, output = run_check(root, env=git_env())
                    self.assertEqual(code, 0, output)


# Fix slice S12: a submodule and a repo made with `--separate-git-dir`.

RUN_MD = REPO_ROOT / "skills" / "grilling" / "RUN.md"
RUN_NAME = "the-run"

# Scenario The workspace wins: the repo says `none`, the file of the workspace `plannotator`.
WORKSPACE_PLANNOTATOR = "workspace:\n  review_tool: plannotator\n"


def repo_text(review_tool):
    """The i2c.yaml of fixture `valid`, with its `parts.review_tool` set to the given value."""
    text = (FIXTURES / "valid" / "i2c.yaml").read_text(encoding="utf-8")
    old = "  review_tool: plannotator\n"
    assert old in text, "fixture valid no longer sets parts.review_tool: plannotator"
    return text.replace(old, "  review_tool: %s\n" % review_tool)


def find_the_run_folder_lines():
    """The lines of the `sh` block of the section Find the run folder in RUN.md."""
    text = RUN_MD.read_text(encoding="utf-8")
    section = text.split("## Find the run folder", 1)[1].split("\n## ", 1)[0]
    match = re.search(r"```sh\n(.*?)```", section, re.S)
    assert match, "RUN.md: Find the run folder holds no sh block"
    return match.group(1).replace("<name>", RUN_NAME)


def run_folder_root(cwd):
    """Run the lines of Find the run folder in cwd; return `M` from the `Run folder:` line."""
    result = subprocess.run(["sh", "-c", find_the_run_folder_lines()], cwd=cwd, env=git_env(),
                            capture_output=True, text=True)
    lines = [line[len("Run folder: "):] for line in result.stdout.splitlines()
             if line.startswith("Run folder: ")]
    assert result.returncode == 0 and len(lines) == 1, (
        "the lines of Find the run folder did not print one Run folder line:\n%s%s"
        % (result.stdout, result.stderr))
    run_folder = Path(lines[0])
    suffix = Path(".i2c") / "runs" / RUN_NAME
    assert str(run_folder).endswith(str(suffix)), run_folder
    return Path(str(run_folder)[:-len(str(suffix))].rstrip("/")).resolve()


def make_submodule(tmp, workspace_text, text):
    """Build a superproject with a submodule; return the superproject and the submodule.

    <tmp>/upstream/                  the repo that the submodule clones, with i2c.yaml `text`
    <tmp>/the-workspace/             the superproject, that holds the checkout of the submodule
    <tmp>/the-workspace/i2c.yaml     the file of the workspace, when `workspace_text` is given
    <tmp>/the-workspace/sub/         the checkout of the submodule; its git folder is
                                     <tmp>/the-workspace/.git/modules/sub
    """
    upstream = Path(tmp) / "upstream"
    upstream.mkdir(parents=True)
    (upstream / "i2c.yaml").write_text(text, encoding="utf-8")
    git(upstream, "init", "-q")
    git(upstream, "add", "i2c.yaml")
    git(upstream, "commit", "-q", "-m", "add the config file")
    workspace = Path(tmp) / WORKSPACE_FOLDER
    workspace.mkdir()
    git(workspace, "init", "-q")
    git(workspace, "commit", "-q", "--allow-empty", "-m", "start")
    git(workspace, "-c", "protocol.file.allow=always", "submodule", "add", "-q",
        str(upstream), "sub")
    if workspace_text is not None:
        (workspace / "i2c.yaml").write_text(workspace_text, encoding="utf-8")
    return workspace.resolve(), (workspace / "sub").resolve()


def make_separate_git_dir(tmp, workspace_text, text):
    """Build a repo made with `--separate-git-dir`; return its checkout and its git folder.

    <tmp>/the-workspace/i2c.yaml     the file of the workspace, when `workspace_text` is given
    <tmp>/the-workspace/repo/        the checkout, with i2c.yaml `text`
    <tmp>/git-folders/repo.git/      the git folder of the checkout
    """
    workspace = Path(tmp) / WORKSPACE_FOLDER
    checkout = workspace / "repo"
    checkout.mkdir(parents=True)
    git_folder = Path(tmp) / "git-folders" / "repo.git"
    git_folder.parent.mkdir(parents=True)
    if workspace_text is not None:
        (workspace / "i2c.yaml").write_text(workspace_text, encoding="utf-8")
    (checkout / "i2c.yaml").write_text(text, encoding="utf-8")
    git(checkout, "init", "-q", "--separate-git-dir", str(git_folder))
    git(checkout, "add", "i2c.yaml")
    git(checkout, "commit", "-q", "-m", "add the config file")
    return checkout.resolve(), git_folder.resolve()


class TestFindTheRunFolderGivesTheCheckout(unittest.TestCase):
    """Fix slice S12, Done when: the lines of Find the run folder give the root of the
    checkout as `M` in a submodule and in a repo made with `--separate-git-dir`, and the run
    folder stands in the checkout and not inside a git folder; a normal clone and a linked
    worktree give the same `M` as today."""

    def test_the_minimised_repro_names_the_submodule(self):
        # Done when, the minimised repro: after `git submodule add <repo> sub`, the first line
        # of `git -C sub worktree list --porcelain` names a folder under `.git/modules/`, and
        # the corrected lines name `sub`.
        with tempfile.TemporaryDirectory() as tmp:
            workspace, sub = make_submodule(tmp, None, repo_text("plannotator"))
            listing = subprocess.run(["git", "-C", str(sub), "worktree", "list", "--porcelain"],
                                     env=git_env(), capture_output=True, text=True, check=True)
            first = listing.stdout.splitlines()[0]
            self.assertIn("/.git/modules/", first)
            self.assertEqual(run_folder_root(sub), sub)

    def test_a_subfolder_of_the_submodule_gives_the_submodule(self):
        # Done when: RUN.md runs the lines from any folder of the checkout.
        with tempfile.TemporaryDirectory() as tmp:
            _, sub = make_submodule(tmp, None, repo_text("plannotator"))
            deep = sub / "deep" / "er"
            deep.mkdir(parents=True)
            self.assertEqual(run_folder_root(deep), sub)

    def test_the_run_folder_of_a_submodule_is_not_inside_a_git_folder(self):
        # Delivers: the run folder stands in the checkout and not inside a `.git` folder.
        with tempfile.TemporaryDirectory() as tmp:
            workspace, sub = make_submodule(tmp, None, repo_text("plannotator"))
            run_folder_root(sub)
            self.assertFalse((workspace / ".git" / "modules" / "sub" / ".i2c").exists(),
                             "the lines wrote .i2c/ inside the git folder of the submodule")
            self.assertTrue((sub / ".i2c" / ".gitignore").is_file(),
                            "the lines wrote no .i2c/.gitignore in the submodule")

    def test_a_separate_git_dir_gives_the_checkout(self):
        # Done when: a repo made with `--separate-git-dir`, from its root and a subfolder.
        with tempfile.TemporaryDirectory() as tmp:
            checkout, git_folder = make_separate_git_dir(tmp, None, repo_text("plannotator"))
            deep = checkout / "deep"
            deep.mkdir()
            for cwd in (checkout, deep):
                with self.subTest(cwd=cwd.name):
                    self.assertEqual(run_folder_root(cwd), checkout)
            self.assertFalse((git_folder / ".i2c").exists(),
                             "the lines wrote .i2c/ inside the separate git folder")

    def test_guard_a_normal_clone_and_a_linked_worktree_give_the_primary_checkout(self):
        # Guard, Done when: a normal clone and a linked worktree give the same `M` as today,
        # the root of the primary checkout (requirement One run folder per run, scenario
        # Session in a linked worktree).
        with tempfile.TemporaryDirectory() as tmp:
            primary, linked = make_checkouts(tmp, None)
            for name, cwd in (("primary", primary), ("linked", linked)):
                with self.subTest(root=name):
                    self.assertEqual(run_folder_root(cwd), primary.resolve())


class TestGateAndCheckScriptReadOneFile(unittest.TestCase):
    """Fix slice S12, Done when: the owner gate takes the folder above `M`, and
    `check_config.py --root <M>` checks the `workspace` block of the i2c.yaml in that same
    folder, in a submodule and in a repo made with `--separate-git-dir`."""

    def builds(self):
        """Each kind of repo: its name and a builder that returns the root of its checkout."""
        return [
            ("submodule", lambda tmp, ws, text: make_submodule(tmp, ws, text)[1]),
            ("separate-git-dir", lambda tmp, ws, text: make_separate_git_dir(tmp, ws, text)[0]),
        ]

    def test_another_key_in_the_block_fails_on_the_file_above_m(self):
        # Scenario Another key in the block: a `workspace` block holds a `gates` key, in the
        # file of the folder that the owner gate reads; the check script, called with `M` as
        # its root, fails and names the key in that file.
        for name, build in self.builds():
            with self.subTest(repo=name), tempfile.TemporaryDirectory() as tmp:
                root = build(tmp, WORKSPACE_WITH_GATES, repo_text("plannotator"))
                m = run_folder_root(root)
                gate_file = m.parent / "i2c.yaml"
                code, output = run_check(m, env=git_env())
                self.assertEqual(code, 1, "check_config.py --root %s:\n%s" % (m, output))
                self.assertTrue(
                    [line for line in output.splitlines()
                     if "workspace.gates" in line and str(gate_file) in line],
                    "no line names workspace.gates in %s:\n%s" % (gate_file, output))

    def test_the_workspace_wins_from_the_file_above_m(self):
        # Scenario The workspace wins: the repo's i2c.yaml holds `parts.review_tool: none`,
        # the i2c.yaml one folder above holds `workspace.review_tool: plannotator`. The gate
        # reads the file in the folder above `M`, so that file must be the one of the
        # workspace, and the check script, called with `M` as its root, passes on it.
        for name, build in self.builds():
            with self.subTest(repo=name), tempfile.TemporaryDirectory() as tmp:
                root = build(tmp, WORKSPACE_PLANNOTATOR, repo_text("none"))
                workspace_file = (Path(tmp) / WORKSPACE_FOLDER / "i2c.yaml").resolve()
                m = run_folder_root(root)
                self.assertEqual(m.parent / "i2c.yaml", workspace_file,
                                 "the owner gate would read the folder above %s" % m)
                self.assertIn("review_tool: none", (m / "i2c.yaml").read_text(encoding="utf-8"))
                code, output = run_check(m, env=git_env())
                self.assertEqual(code, 0, output)


class TestCheckScriptFromSubmoduleAndSeparateGitDir(CheckConfigTestCase):
    """Fix slice S12, task 12.1: the check script, run with the root of a submodule or of a
    repo made with `--separate-git-dir`, checks the `workspace` block of the i2c.yaml in the
    folder above that root."""

    assert_fails_on_the_workspace_file = (
        TestWorkspaceBlockAndLinkedWorktree.assert_fails_on_the_workspace_file)

    def roots(self, tmp, workspace_text):
        _, sub = make_submodule(Path(tmp) / "a", workspace_text, repo_text("plannotator"))
        checkout, _ = make_separate_git_dir(Path(tmp) / "b", workspace_text,
                                            repo_text("plannotator"))
        return [("submodule", sub), ("separate-git-dir", checkout)]

    def test_guard_another_key_in_the_block_fails_from_both_roots(self):
        # Guard, scenario Another key in the block, in a submodule and in a repo made with
        # `--separate-git-dir`: the script already reads the folder above the root there.
        with tempfile.TemporaryDirectory() as tmp:
            for name, root in self.roots(tmp, WORKSPACE_WITH_GATES):
                with self.subTest(repo=name):
                    self.assert_fails_on_the_workspace_file(root, "workspace.gates")

    def test_guard_the_workspace_wins_block_passes_from_both_roots(self):
        # Guard, scenario The workspace wins, in a submodule and in a repo made with
        # `--separate-git-dir`: a block that holds only `review_tool` passes.
        with tempfile.TemporaryDirectory() as tmp:
            for name, root in self.roots(tmp, WORKSPACE_PLANNOTATOR):
                with self.subTest(repo=name):
                    code, output = run_check(root, env=git_env())
                    self.assertEqual(code, 0, output)


# Fix slice S13: a linked worktree of a submodule.


def make_submodule_linked_worktree(tmp, workspace_text, text):
    """Build a submodule as make_submodule does, and a linked worktree of it in another folder.

    Return the superproject, the checkout of the submodule and the linked worktree.

    <tmp>/the-workspace/sub/         the checkout of the submodule (`git submodule add`)
    <tmp>/elsewhere/sub-linked/      `git -C sub worktree add`: its folder above holds no i2c.yaml
    """
    workspace, sub = make_submodule(tmp, workspace_text, text)
    linked = Path(tmp) / "elsewhere" / "sub-linked"
    linked.parent.mkdir()
    git(sub, "worktree", "add", "-q", str(linked))
    return workspace, sub, linked.resolve()


class TestLinkedWorktreeOfASubmodule(CheckConfigTestCase):
    """Fix slice S13, Done when: in a superproject, after `git submodule add <repo> sub` and
    `git -C sub worktree add <lw>`, the lines of Find the run folder run in `<lw>` name `sub` as
    `M`, not `<lw>`, and `check_config.py --root <lw>` checks the `workspace` block of the
    i2c.yaml in the folder above `sub`."""

    def test_the_lines_name_the_submodule_and_not_the_linked_worktree(self):
        # Done when: the lines of Find the run folder run in `<lw>`, from its root and from a
        # subfolder, name `sub` as `M`.
        with tempfile.TemporaryDirectory() as tmp:
            _, sub, linked = make_submodule_linked_worktree(tmp, None, repo_text("plannotator"))
            deep = linked / "deep"
            deep.mkdir()
            for cwd in (linked, deep):
                with self.subTest(cwd=cwd.name):
                    self.assertEqual(run_folder_root(cwd), sub)

    def test_the_linked_worktree_and_the_submodule_share_one_run_folder(self):
        # Delivers: every worktree of the submodule finds the same run folder, and the lines
        # write its .i2c/.gitignore in the checkout of the submodule, not in the linked worktree.
        with tempfile.TemporaryDirectory() as tmp:
            _, sub, linked = make_submodule_linked_worktree(tmp, None, repo_text("plannotator"))
            self.assertEqual(run_folder_root(linked), run_folder_root(sub))
            self.assertTrue((sub / ".i2c" / ".gitignore").is_file(),
                            "the lines wrote no .i2c/.gitignore in the submodule")
            self.assertFalse((linked / ".i2c").exists(),
                             "the lines wrote .i2c/ in the linked worktree")

    def test_another_key_in_the_block_fails_from_the_linked_worktree(self):
        # Scenario Another key in the block: the i2c.yaml in the folder above `sub` holds a
        # `workspace` block with a `gates` key; `check_config.py --root <lw>` fails and names
        # the key in that file.
        with tempfile.TemporaryDirectory() as tmp:
            workspace, _, linked = make_submodule_linked_worktree(
                tmp, WORKSPACE_WITH_GATES, repo_text("plannotator"))
            gate_file = workspace / "i2c.yaml"
            code, output = run_check(linked, env=git_env())
            self.assertEqual(code, 1, "check_config.py --root %s:\n%s" % (linked, output))
            self.assertTrue(
                [line for line in output.splitlines()
                 if "workspace.gates" in line and str(gate_file) in line],
                "no line names workspace.gates in %s:\n%s" % (gate_file, output))

    def test_the_workspace_wins_from_the_linked_worktree(self):
        # Scenario The workspace wins: the repo's i2c.yaml holds `parts.review_tool: none`, the
        # i2c.yaml one folder above `sub` holds `workspace.review_tool: plannotator`. The gate
        # reads the file in the folder above `M`, so from `<lw>` that file must be the one of
        # the workspace, and the check script, called with `<lw>` as its root, passes on it.
        with tempfile.TemporaryDirectory() as tmp:
            workspace, _, linked = make_submodule_linked_worktree(
                tmp, WORKSPACE_PLANNOTATOR, repo_text("none"))
            m = run_folder_root(linked)
            self.assertEqual(m.parent / "i2c.yaml", workspace / "i2c.yaml",
                             "the owner gate would read the folder above %s" % m)
            self.assertIn("review_tool: none", (m / "i2c.yaml").read_text(encoding="utf-8"))
            code, output = run_check(linked, env=git_env())
            self.assertEqual(code, 0, output)

    def test_guard_the_s12_layouts_give_the_same_m(self):
        # Guard, Done when: a submodule, a repo made with `--separate-git-dir`, a normal clone
        # and a linked worktree of a normal clone give the same `M` as after S12.
        with tempfile.TemporaryDirectory() as tmp:
            _, sub = make_submodule(Path(tmp) / "a", None, repo_text("plannotator"))
            checkout, _ = make_separate_git_dir(Path(tmp) / "b", None, repo_text("plannotator"))
            (Path(tmp) / "c").mkdir()
            primary, linked = make_checkouts(Path(tmp) / "c", None)
            cases = [("submodule", sub, sub),
                     ("separate-git-dir", checkout, checkout),
                     ("normal clone", primary, primary.resolve()),
                     ("linked worktree of a normal clone", linked, primary.resolve())]
            for name, cwd, expected in cases:
                with self.subTest(repo=name):
                    self.assertEqual(run_folder_root(cwd), expected)


if __name__ == "__main__":
    unittest.main()
