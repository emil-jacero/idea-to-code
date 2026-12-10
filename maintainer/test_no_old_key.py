"""Tests of the rule of the tree check on keys of the old form, slice S9 of the change config-form.

The seam is the tree check of the kit, `maintainer/check_tree.py`, run on the repo or with
`--tree` on a copy of the kit. Each copy differs from the kit in one line.

The expected values come from the delta spec of the project config, the requirement "The kit
names only keys of the current form" (scenarios An old key in a skill and The migration guide
names an old key), and from design.md (The kit's own config file keeps the old form while this
change is built; Risks: the guard leaves the folder of the changes out). The slice's Done when
line: the tree check fails on a copy of the kit in which `docs/reference/setup.md` names
`parts.specs`, and passes on the kit as it is.

The contract (the writer of the rule follows it):

- The places of the rule: each file under `skills/`, `docs/reference/`, `examples/` and
  `profiles/`, and `README.md` and `workflow.html`. The migration program
  `skills/setup/migrate_config.py` and the migration guide `skills/setup/MIGRATE.md` are left
  out. So are the kit's own `i2c.yaml` and the folder `openspec/`.
- A key of the old form has the one meaning of the kit, the pattern `OLD_KEY` of
  maintainer/test_setup_choices.py: a key of the blocks `parts` and `agents`,
  `workspace.plannotator` or `workspace.review_tool`, and a key of `gates`, `commands` or
  `rules` with no `repo.` in front. A file name is no key (`examples/project-rules.md`,
  `optional-parts.md`, `gates.json`). Words of prose with no dotted name are no key.
- A block of the old form named as a block is a key of the old form too: the name `parts`,
  `agents`, `gates`, `commands` or `rules` in backticks or in a `<code>` element, then the word
  block, as in "the `gates` block". It is the pattern `OLD_BLOCK` of
  maintainer/test_repo_block.py, which holds the same for the files under `skills/`.
- In a Python file, only the strings and the comments count, so code such as
  `commands.add_parser` is no key. The test of slice S8 holds the same for `skills/`.
- The keys of the OpenSpec config in `examples/openspec-config.yaml`, `rules.specs` and
  `rules.design`, are no keys of `i2c.yaml`, and the kit passes with them. A key of the old
  form in that file still fails.
- A failure is a line of the output that starts with `FAIL` and names the file and the line,
  as `<path from the root>:<line number>`.
- A test whose name starts with `test_guard_` holds before the change by design.
"""

import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from maintainer.test_setup_choices import OLD_KEY

REPO_ROOT = Path(__file__).resolve().parent.parent
CHECK_TREE = REPO_ROOT / "maintainer" / "check_tree.py"

SETUP_DOC = "docs/reference/setup.md"
SKILL_FILE = "skills/setup/CONFIG.md"
OTHER_SKILL_FILE = "skills/setup/CONVERT.md"
SKILL_PROGRAM = "skills/chief-of-staff/start_worker.py"
GUIDE = "skills/setup/MIGRATE.md"
PROGRAM = "skills/setup/migrate_config.py"
EXAMPLE = "examples/project-rules.md"
OPENSPEC_EXAMPLE = "examples/openspec-config.yaml"
PROFILE = "profiles/TEMPLATE.md"
README = "README.md"
PAGE = "workflow.html"

# The line before which a line goes into the page: the end of its main part.
PAGE_ANCHOR = "</main>"


def run_tree_check(tree=None):
    args = [sys.executable, "-I", "-B", str(CHECK_TREE)]
    if tree is not None:
        args += ["--tree", str(tree)]
    return subprocess.run(args, cwd=REPO_ROOT, capture_output=True, text=True, check=False)


def fail_lines(output):
    return [line for line in output.splitlines() if line.startswith("FAIL")]


def place(rel, number=None):
    """A pattern for `<rel>:<number>` in a line of output, or for any line of the file."""
    tail = ":%d\\b" % number if number is not None else ":"
    return re.compile(r"(?<![\w./-])" + re.escape(rel) + tail)


class KitCopyCase(unittest.TestCase):
    def copy_kit(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        tree = Path(tmp.name) / "tree"
        shutil.copytree(REPO_ROOT, tree, symlinks=True,
                        ignore=shutil.ignore_patterns(".git", "__pycache__", ".i2c", "maintainer"))
        return tree

    def plant(self, rel, line, before=None):
        """A copy of the kit with one more line in a file: (the copy, the number of the line).

        The line goes at the end of the file, or before the first line that is `before`.
        """
        tree = self.copy_kit()
        path = tree / rel
        self.assertTrue(path.is_file(), "%s is not in the kit" % rel)
        lines = path.read_text(encoding="utf-8").split("\n")
        if before is None:
            index = len(lines) - 1 if lines[-1] == "" else len(lines)
        else:
            found = [i for i, text in enumerate(lines) if text.strip() == before]
            self.assertTrue(found, "%s holds no line `%s`" % (rel, before))
            index = found[0]
        lines.insert(index, line)
        path.write_text("\n".join(lines), encoding="utf-8")
        return tree, index + 1

    def assertFailsAt(self, rel, line, before=None):
        tree, number = self.plant(rel, line, before)
        res = run_tree_check(tree)
        out = res.stdout + res.stderr
        self.assertEqual(res.returncode, 1, "the tree check passes on a copy of the kit in which "
                         "%s:%d is %r:\n%s" % (rel, number, line, out[-1500:]))
        pattern = place(rel, number)
        self.assertTrue(any(pattern.search(text) for text in fail_lines(res.stdout)),
                        "no FAIL line names %s:%d:\n%s" % (rel, number,
                                                           "\n".join(fail_lines(res.stdout))))

    def assertNoFailAt(self, rel, line, before=None):
        tree, number = self.plant(rel, line, before)
        res = run_tree_check(tree)
        pattern = place(rel, number)
        found = [text for text in fail_lines(res.stdout) if pattern.search(text)]
        self.assertEqual(found, [], "the tree check fails for %s:%d, %r" % (rel, number, line))


class TestAnOldKeyFailsInEachPlace(KitCopyCase):
    """Requirement: The kit names only keys of the current form. Each place of the rule."""

    def test_an_old_key_in_a_skill_fails_and_names_the_file_and_the_line(self):
        # Scenario: An old key in a skill.
        self.assertFailsAt(SKILL_FILE, "Set `parts.specs` to on.")

    def test_the_reference_of_setup_names_parts_specs(self):
        # Done when: the tree check fails on a copy of the kit in which
        # docs/reference/setup.md names `parts.specs`.
        self.assertFailsAt(SETUP_DOC, "Set `parts.specs` to on.")

    def test_an_old_key_in_an_example_fails(self):
        self.assertFailsAt(EXAMPLE, "The gates stand in `gates.plan` and `gates.result`.")

    def test_an_old_key_in_the_openspec_example_fails(self):
        # The file holds keys of the OpenSpec config, and a key of i2c.yaml still counts.
        self.assertFailsAt(OPENSPEC_EXAMPLE, "# Set parts.specs to on in i2c.yaml.")

    def test_an_old_key_in_the_profile_template_fails(self):
        self.assertFailsAt(PROFILE, "The autonomy stands in `agents.autonomy`.")

    def test_an_old_key_in_the_readme_fails(self):
        self.assertFailsAt(README, "The check command is `commands.check`.")

    def test_an_old_key_in_the_page_fails(self):
        self.assertFailsAt(PAGE, "<p>Set <code>workspace.plannotator</code> to on.</p>",
                           before=PAGE_ANCHOR)

    def test_a_rules_key_with_no_repo_in_front_fails(self):
        self.assertFailsAt(SETUP_DOC, "The subject rule is `rules.commit.subject`.")


class TestAnOldBlockFails(KitCopyCase):
    """A block of the old form named as a block is a key of the old form (the pattern
    `OLD_BLOCK` of maintainer/test_repo_block.py, in the other places of the rule)."""

    def test_an_old_block_in_the_reference_fails(self):
        self.assertFailsAt(SETUP_DOC, "The `parts` block holds the switches.")

    def test_an_old_block_in_a_code_element_of_the_page_fails(self):
        self.assertFailsAt(PAGE, "<p>The <code>gates</code> block turns a gate off.</p>",
                           before=PAGE_ANCHOR)


class TestAKeyInAProgram(KitCopyCase):
    """In a Python file only the strings and the comments count (the finding of slice S8)."""

    def test_an_old_key_in_a_comment_of_a_program_fails(self):
        self.assertFailsAt(SKILL_PROGRAM, "# reads parts.specs of the file")

    def test_an_old_key_in_a_string_of_a_program_fails(self):
        self.assertFailsAt(SKILL_PROGRAM, 'MESSAGE = "set parts.specs to on"')

    def test_guard_python_code_is_no_key(self):
        self.assertNoFailAt(SKILL_PROGRAM, "probe = lambda parts, commands, rules: "
                            "(parts.parts, commands.add_parser, rules.items())")


class TestTheMigrationIsLeftOut(KitCopyCase):
    """Scenario: The migration guide names an old key."""

    LINE = "When the old file had `parts.enhancement_store: on`, ask for the id of the store."

    def test_guard_the_migration_guide_names_parts_enhancement_store(self):
        self.assertNoFailAt(GUIDE, self.LINE)

    def test_the_same_line_in_another_skill_file_fails(self):
        # The red twin of the guard above: the guide is left out, and no other skill file is.
        self.assertFailsAt(OTHER_SKILL_FILE, self.LINE)

    def test_guard_the_migration_program_names_parts_enhancement_store(self):
        self.assertNoFailAt(PROGRAM, "# The old key parts.enhancement_store becomes a place.")


class TestWhatIsNoKey(KitCopyCase):
    """The findings of the slices S6 and S8 on the pattern bind the rule of the tree check."""

    def test_guard_a_file_name_is_no_key(self):
        self.assertNoFailAt(SETUP_DOC, "Read `examples/project-rules.md`, `optional-parts.md` "
                            "and `gates.json`.")

    def test_guard_a_file_name_in_a_url_is_no_key(self):
        self.assertNoFailAt(PROFILE, "See https://example.com/docs/reference/optional-parts.md "
                            "for the parts.")

    def test_guard_words_of_prose_are_no_key(self):
        self.assertNoFailAt(SETUP_DOC, "The rules of the project, the parts of a slice and the "
                            "gates of a run stay. Start no more agents. Run the commands.")

    def test_guard_a_key_of_the_current_form_is_no_old_key(self):
        self.assertNoFailAt(SETUP_DOC, "Set `repo.specs`, `repo.gates.plan`, `repo.commands.test`, "
                            "`repo.rules.commit.subject`, `global.autonomy` and "
                            "`global.plannotator`.")

    def test_guard_the_workspace_block_is_no_old_block(self):
        self.assertNoFailAt(SETUP_DOC, "A workspace file holds the `workspace` block.")


class TestTheKitAsItIs(unittest.TestCase):
    """Done when: the tree check passes on the kit as it is. The files that the rule leaves
    out keep their keys of the old form."""

    def test_guard_the_tree_check_passes_on_the_kit_as_it_is(self):
        res = run_tree_check()
        self.assertEqual(res.returncode, 0, "\n".join(fail_lines(res.stdout)))

    def test_guard_the_keys_of_the_openspec_config_in_the_example_pass(self):
        text = (REPO_ROOT / OPENSPEC_EXAMPLE).read_text(encoding="utf-8")
        for key in ("`rules.specs`", "`rules.design`"):
            self.assertIn(key, text, "%s no longer names %s" % (OPENSPEC_EXAMPLE, key))
        res = run_tree_check()
        pattern = place(OPENSPEC_EXAMPLE)
        self.assertEqual([line for line in fail_lines(res.stdout) if pattern.search(line)], [])

    def test_guard_the_kits_own_config_file_keeps_the_old_form(self):
        text = (REPO_ROOT / "i2c.yaml").read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^parts:", "the kit's own i2c.yaml holds no block `parts`")
        res = run_tree_check()
        pattern = place("i2c.yaml")
        self.assertEqual([line for line in fail_lines(res.stdout) if pattern.search(line)], [])

    def test_guard_the_folder_of_openspec_keeps_its_old_keys(self):
        named = [path for path in sorted((REPO_ROOT / "openspec").rglob("*.md"))
                 if OLD_KEY.search(path.read_text(encoding="utf-8"))]
        self.assertTrue(named, "no file under openspec/ names a key of the old form")
        res = run_tree_check()
        pattern = re.compile(r"(?<![\w./-])openspec/")
        self.assertEqual([line for line in fail_lines(res.stdout) if pattern.search(line)], [])


if __name__ == "__main__":
    unittest.main()
