"""Tests of the review cut of the ship tool, slice S1 of guided-review: the command `review` on
the slices of a built change.

Seam: the command line of `skills/slice-build/ship.py`, run as a process on a temporary git repo
with a built change (design.md, seam map, row The review cut). Git and the file system are real.
The temporary repo is ShipCase of maintainer/test_ship_tool.py: the working branch `upload` left
`main`, and the change folder is `openspec/changes/upload/`. The commits of the build carry the
trailers `Tests-For: S<n>` and `Text-Only: S<n>`, as the slice-build skill makes them.

Expected values come from the guided-review-form delta spec of the change (The ship tool cuts a
built change into its review patches; The review cut finds the parts of the build; The review cut
sorts each file into one patch) and the block The review cut of the interface sheet of design.md:

- `review --base <branch> --change <name> --out <folder>` writes `code.patch`, `tests.patch` and
  `docs.patch` into the folder, each only when it holds a file, and `parts.json`, a list of the
  parts in the order of the build, each with `prefix`, `name`, `from`, `to` and `files`.
- Each file of a part stands in its patch as `<prefix>/<path>`. A path that matches
  `repo.commands.test_files` goes to the test patch. The diff of the change folder without its
  `gates.json`, from the parent of the first slice commit, stands in the code patch with no prefix.
- One line per patch written, `review: <kind> <n> files`, and exit 0.
- A refusal: exit 2, one line on standard error that starts with `ship:`, nothing on standard
  output and no file written.

The contract that these tests read beyond the interface sheet (the code writer follows it):

- A patch has the form of `git diff`: a file stands under `diff --git a/<prefix>/<path>
  b/<prefix>/<path>`, and a file of the change folder under its path from the root of the repo.
- `<n>` counts the files as the patch holds them: a file that two parts changed counts twice, and
  the files of the change folder count in the code patch.
- `from` and `to` of a part are its first and its last commit (decisions.md, What is the interface
  of the review cut?), by the full hash or a short hash of at least seven characters.
- A file of `parts.json` holds `path` (from the root of the repo, with no prefix), `kind` (`code`,
  `tests` or `docs`), `added` and `removed` (the counts of lines, whole numbers).
- `parts.json` holds no entry for the change folder, which is no part.
- A pattern of `repo.commands.test_files` is matched as `runner.py` matches it: `*` stops at a
  slash and `**` does not.
- The line of a refusal names what was refused: `S1` where no slice commit is found, `--out`,
  `--base`, and the name of the change (or `--change`).

The docs pass, the fix rounds, the docs patch, `--since` and the merges are the slices S2 and S3.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import json
import os
import re
import shlex
import shutil
import subprocess
import unittest

from maintainer.test_findings import BASE, CHANGE
from maintainer.test_ship_tool import CHANGE_FOLDER, ShipCase, lines

SOURCE = "src/upload.py"
SKILL = "skills/debt/SKILL.md"
TASKS = CHANGE_FOLDER + "/tasks.md"
SUMMARY = CHANGE_FOLDER + "/slices/S1.md"
GATES = CHANGE_FOLDER + "/gates.json"

# The plan. Its Docs section names the guide alone; the skill text stands in another section.
DESIGN = """\
# Design

## Context

The upload changes `skills/debt/SKILL.md`, which the agents read.

## Docs

### Changed

- How a file is removed: in `docs/guide.md`.

## Slices

### S1: Remove a file
Delivers: A file is removed
"""

# What S1 adds to the source, and what S2 makes of its last line.
REMOVE = "\n\ndef remove(name):\n    return store.remove(name)\n"
S1_LINE = "    return store.remove(name)"
S2_LINE = "    return drop(name)"

DIFF_HEADER = re.compile(r"^diff --git a/(.+) b/\1$")

# A value that git reads as an option: `git diff --output=x` writes the file `x`.
DASH_VALUE = "--output=x"


def files_of(patch):
    """The files of a patch in the form of `git diff`, in its order: a list of (path, added lines,
    removed lines). A header whose two paths differ is an error."""
    found, in_hunk = [], False
    for line in patch.splitlines():
        if line.startswith("diff --git "):
            match = DIFF_HEADER.match(line)
            if not match:
                raise AssertionError("no header of one file under a/ and b/: %r" % line)
            found.append((match.group(1), [], []))
            in_hunk = False
        elif line.startswith("@@"):
            in_hunk = True
        elif in_hunk and line.startswith("+"):
            found[-1][1].append(line[1:])
        elif in_hunk and line.startswith("-"):
            found[-1][2].append(line[1:])
    return found


class ReviewCase(ShipCase):
    """ShipCase with the plan of the change `upload` committed on the branch, one commit past a
    file that the branch changed before its first slice, and an empty folder `out` beside the
    repo."""

    def setUp(self):
        super().setUp()
        self.out = self.tmp / "out"
        self.out.mkdir()
        self.write("src/early.py", "EARLY = True\n")
        self.commit("feat(upload): add a file before the first slice")
        self.write(CHANGE_FOLDER + "/design.md", DESIGN)
        self.write(TASKS, "# Tasks\n\n- [ ] 1.1 Remove a file\n- [ ] 2.1 Limit the size\n")
        self.write(GATES, '{"plan": {"outcome": "reviewed"}}\n')
        self.plan = self.commit("docs(openspec): add the plan of upload")

    def commit_slice(self, title, trailer):
        """A commit of the whole tree with `trailer` and one more trailer after it."""
        self.git("add", "-A")
        self.git("commit", "-q", "-m", title, "--trailer", trailer, "--trailer", "Reviewed-by: t")
        return self.head()

    def commit_tests(self, number, rel, text):
        self.write(rel, text)
        return self.commit_slice("test(upload): cover slice %s" % number, "Tests-For: %s" % number)

    def commit_code(self, rel, text):
        self.write(rel, text)
        return self.commit("feat(upload): write %s" % rel)

    def review(self, *extra, change=CHANGE, out=None, cwd=None):
        return self.ship("review", "--base", BASE, "--change", change, "--out",
                         str(self.out if out is None else out), *extra, cwd=cwd)

    def cut(self, **given):
        """`review` that must exit 0."""
        done = self.review(**given)
        self.assertEqual(done.returncode, 0, msg=done.stdout + done.stderr)
        return done

    def written(self, out=None):
        return sorted(path.name for path in (out or self.out).iterdir())

    def patch(self, kind):
        path = self.out / (kind + ".patch")
        self.assertTrue(path.is_file(), "no %s.patch; the folder holds %s" % (kind, self.written()))
        return files_of(path.read_text(encoding="utf-8"))

    def paths(self, kind):
        """The paths of a patch, sorted; a path that stands twice is there twice."""
        return sorted(path for path, _, _ in self.patch(kind))

    def one(self, kind, path):
        """The added and the removed lines of the one diff of `path` in a patch."""
        found = [(added, removed) for name, added, removed in self.patch(kind) if name == path]
        self.assertEqual(len(found), 1, "%s stands %d times in %s.patch, which holds %s"
                         % (path, len(found), kind, self.paths(kind)))
        return found[0]

    def parts(self):
        data = json.loads((self.out / "parts.json").read_text(encoding="utf-8"))
        self.assertIsInstance(data, list, "parts.json holds no list")
        return data

    def prefixes(self):
        return [part["prefix"] for part in self.parts()]

    def everything(self):
        """Each file and folder of the working tree with the bytes of each file."""
        return {str(path.relative_to(self.repo)): path.read_bytes() if path.is_file() else None
                for path in self.repo.rglob("*")
                if path.relative_to(self.repo).parts[0] != ".git"}

    def assertRefusedOver(self, done, word):
        """A refusal whose one line names `word`."""
        self.assertRefused(done)
        self.assertIn(word, done.stderr, "the refusal does not name %s" % word)

    def assertRefusedAndWroteNothing(self, word, **given):
        """`review` refuses with a line that names `word`, and neither the folder `out` nor the
        repo holds a new, changed or missing file or folder."""
        before = self.everything()
        self.assertRefusedOver(self.review(**given), word)
        self.assertEqual(self.written(), [], "the refused call wrote into the folder")
        self.assertEqual(self.everything(), before, "the refused call changed the repo")


class BuiltCase(ReviewCase):
    """ReviewCase with a build of the slices S1 and S2. S1 changes the source and its test, S2 a
    line that S1 wrote, a new file and a new test. The commits tick the tasks, the tests commit of
    S2 carries the summary of S1, and a last commit changes `gates.json` alone."""

    def setUp(self):
        super().setUp()
        self.s1_tests = self.commit_tests("S1", "tests/test_upload.py",
                                          self.read("tests/test_upload.py") + "# a removed file\n")
        self.write(TASKS, self.read(TASKS).replace("- [ ] 1.1", "- [x] 1.1"))
        self.s1_code = self.commit_code(SOURCE, self.read(SOURCE) + REMOVE)
        self.write(SUMMARY, "# S1\n\nA file can be removed.\n")
        self.s2_tests = self.commit_tests("S2", "tests/test_size.py", "import size\nsize.limit()\n")
        self.write(TASKS, self.read(TASKS).replace("- [ ] 2.1", "- [x] 2.1"))
        self.write("src/size.py", "def limit():\n    return 10\n")
        self.s2_code = self.commit_code(SOURCE, self.read(SOURCE).replace(S1_LINE, S2_LINE))
        self.write(GATES, '{"plan": {"outcome": "reviewed", "result": "approve"}}\n')
        self.commit("docs(openspec): record a gate of upload")


# ---------------------------------------------------------------------------
# guided-review-form: The review cut finds the parts of the build
# ---------------------------------------------------------------------------


class ABuildOfTwoSlices(BuiltCase):

    def test_the_code_patch_holds_both_slices_and_the_change_folder(self):
        """Scenario: A change with slices and a fix round
        Fails when: the code patch lacks a code file of S1 or S2 under its prefix or a file of the change folder with no prefix, puts the change folder under a prefix, or holds a test, `gates.json`, or a file that the branch changed before its first slice or that `main` changed

        Done when of S1, the code patch.
        """
        self.cut()
        self.assertEqual(self.paths("code"),
                         ["S1/src/upload.py", "S2/src/size.py", "S2/src/upload.py",
                          "openspec/changes/upload/slices/S1.md",
                          "openspec/changes/upload/tasks.md"])

    def test_the_test_patch_holds_the_tests_of_both_slices(self):
        """Scenario: A change with slices and a fix round
        Fails when: the test patch lacks the test file of S1 or S2 under its prefix, or holds any other file

        Done when of S1, the test patch.
        """
        self.cut()
        self.assertEqual(self.paths("tests"), ["S1/tests/test_upload.py", "S2/tests/test_size.py"])

    def test_a_file_of_two_slices_shows_the_change_of_each_slice_under_its_prefix(self):
        """Scenario: A change with slices and a fix round
        Fails when: a file that S1 and S2 changed shows under a prefix the change of the other slice, the net change of the whole build, or the change that the branch made before S1
        """
        self.cut()
        self.assertEqual(self.one("code", "S1/src/upload.py"),
                         (["", "", "def remove(name):", S1_LINE], []))
        self.assertEqual(self.one("code", "S2/src/upload.py"), ([S2_LINE], [S1_LINE]))

    def test_the_change_folder_shows_what_changed_from_the_first_slice_to_the_head(self):
        """Scenario: A change with slices and a fix round
        Fails when: the diff of the change folder starts before the first slice commit, so it shows the whole tasks file as new, or ends before the head, so it lacks the tick of S2
        """
        self.cut()
        self.assertEqual(self.one("code", TASKS),
                         (["- [x] 1.1 Remove a file", "- [x] 2.1 Limit the size"],
                          ["- [ ] 1.1 Remove a file", "- [ ] 2.1 Limit the size"]))

    def test_git_reads_both_patches(self):
        """Scenario: A change with slices and a fix round
        Fails when: git cannot read a written patch as a patch, or reads other files or counts of lines from it than the build changed
        """
        self.cut()
        wanted = {"code": ["1\t1\tS2/src/upload.py", "2\t0\tS2/src/size.py",
                           "2\t2\topenspec/changes/upload/tasks.md",
                           "3\t0\topenspec/changes/upload/slices/S1.md",
                           "4\t0\tS1/src/upload.py"],
                  "tests": ["1\t0\tS1/tests/test_upload.py", "2\t0\tS2/tests/test_size.py"]}
        for kind, stat in wanted.items():
            with self.subTest(kind=kind):
                done = subprocess.run(["git", "apply", "--numstat", kind + ".patch"], cwd=self.out,
                                      env=self.env(), capture_output=True, text=True)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(sorted(lines(done.stdout)), stat)

    def test_one_line_is_printed_per_patch_and_no_docs_patch_is_written(self):
        """Scenario: A change with slices and a fix round
        Fails when: the tool prints another line than `review: <kind> <n> files` for each written patch, counts other files than the patch holds, writes or prints a docs patch that holds no file, or leaves out `parts.json`
        """
        done = self.cut()
        self.assertEqual(sorted(lines(done.stdout)), ["review: code 5 files", "review: tests 2 files"])
        self.assertEqual(self.written(), ["code.patch", "parts.json", "tests.patch"])

    def test_parts_json_holds_each_part_with_its_files(self):
        """Scenario: A change with slices and a fix round
        Fails when: `parts.json` lacks S1 or S2, holds a part more, such as one for the change folder, gives a part no name, or gives a file of a part another path, kind or count of added or removed lines than the slice changed
        """
        self.cut()
        parts = self.parts()
        self.assertEqual([part["prefix"] for part in parts], ["S1", "S2"])
        for part in parts:
            self.assertTrue(isinstance(part["name"], str) and part["name"].strip(), part)
        rows = [sorted((f["path"], f["kind"], f["added"], f["removed"]) for f in part["files"])
                for part in parts]
        self.assertEqual(rows, [[("src/upload.py", "code", 4, 0),
                                 ("tests/test_upload.py", "tests", 1, 0)],
                                [("src/size.py", "code", 2, 0),
                                 ("src/upload.py", "code", 1, 1),
                                 ("tests/test_size.py", "tests", 2, 0)]])

    def test_parts_json_names_the_first_and_the_last_commit_of_each_part(self):
        """Scenario: A change with slices and a fix round
        Fails when: `from` of a part is not its tests commit or `to` is not its code commit, so a part holds the commit of another slice or the commit of `gates.json` after it
        """
        self.cut()
        first, second = self.parts()
        self.assertCommit(first["from"], self.s1_tests, "`from` of S1")
        self.assertCommit(first["to"], self.s1_code, "`to` of S1")
        self.assertCommit(second["from"], self.s2_tests, "`from` of S2")
        self.assertCommit(second["to"], self.s2_code, "`to` of S2")

    def test_the_tool_cuts_the_same_from_a_folder_of_the_repo(self):
        """Scenario: A change with slices and a fix round
        Fails when: the tool, run from the folder `src`, refuses, leaves out the files outside that folder, or names a file by its path from there
        """
        done = self.cut(cwd=self.repo / "src")
        self.assertEqual(sorted(lines(done.stdout)), ["review: code 5 files", "review: tests 2 files"])
        self.assertEqual(self.paths("tests"), ["S1/tests/test_upload.py", "S2/tests/test_size.py"])

    def test_the_cut_leaves_the_repo_as_it_was(self):
        """Scenario: A change with slices and a fix round
        Fails when: the tool writes, changes or removes a file of the repo, or moves its head, while it cuts the change
        """
        before, head = self.everything(), self.head()
        self.cut()
        self.assertEqual(self.everything(), before)
        self.assertEqual((self.head(), self.status()), (head, []))


class TheCommitsOfAPart(ReviewCase):

    def test_a_commit_of_the_change_folder_alone_joins_no_part(self):
        """Scenario: A change with slices and a fix round
        Fails when: a commit that changes only the change folder counts as the code commit of a slice or as the end of one, so the code commit after it is missing from S1, or `to` of S1 is a commit of the change folder
        """
        first = self.commit_tests("S1", "tests/test_upload.py", "print('remove')\n")
        self.write(CHANGE_FOLDER + "/decisions.md", "# Decisions\n")
        self.commit("docs(openspec): add a decision of upload")
        code = self.commit_code("src/remove.py", "REMOVE = True\n")
        self.write(TASKS, "# Tasks\n\n- [x] 1.1 Remove a file\n")
        self.commit("docs(openspec): tick the task of upload")
        self.cut()
        self.assertEqual(self.paths("code"),
                         ["S1/src/remove.py", "openspec/changes/upload/decisions.md",
                          "openspec/changes/upload/tasks.md"])
        (part,) = self.parts()
        self.assertCommit(part["from"], first, "`from` of S1")
        self.assertCommit(part["to"], code, "`to` of S1")

    def test_a_stub_of_the_tests_commit_and_its_code_are_one_diff(self):
        """Scenario: A change with slices and a fix round
        Fails when: a file that the tests commit and the code commit of a slice both changed stands twice in the code patch, or shows the stub that the code commit replaced
        """
        self.write("src/remove.py", "raise NotImplementedError\n")
        self.commit_tests("S1", "tests/test_upload.py", "print('remove')\n")
        self.commit_code("src/remove.py", "REMOVE = True\n")
        self.cut()
        self.assertEqual(self.one("code", "S1/src/remove.py"), (["REMOVE = True"], []))

    def test_two_tests_commits_of_one_slice_make_one_part(self):
        """Scenario: A change with slices and a fix round
        Fails when: a second tests commit of S1 starts a second part S1, or the part lacks the files of the first tests commit or of the code commit
        """
        first = self.commit_tests("S1", "tests/test_upload.py", "print('remove')\n")
        self.commit_tests("S1", "tests/test_more.py", "print('more')\n")
        code = self.commit_code("src/remove.py", "REMOVE = True\n")
        self.cut()
        (part,) = self.parts()
        self.assertEqual(part["prefix"], "S1")
        self.assertEqual(sorted(f["path"] for f in part["files"]),
                         ["src/remove.py", "tests/test_more.py", "tests/test_upload.py"])
        self.assertCommit(part["from"], first, "`from` of S1")
        self.assertCommit(part["to"], code, "`to` of S1")

    def test_the_parts_stand_in_the_order_of_the_build(self):
        """Scenario: A change with slices and a fix round
        Fails when: `parts.json` sorts the parts by their names, so S2, which was built after S3, stands before it
        """
        for number in ("S1", "S3", "S2"):
            self.commit_tests(number, "tests/test_%s.py" % number, "print('%s')\n" % number)
            self.commit_code("src/%s.py" % number, "NUMBER = '%s'\n" % number)
        self.cut()
        self.assertEqual(self.prefixes(), ["S1", "S3", "S2"])

    def test_a_deleted_file_stands_in_the_patch_of_its_kind(self):
        """Scenario: A change with slices and a fix round
        Fails when: a file that a slice deleted is missing from the patches, so its removal is approved unseen
        """
        (self.repo / "tests/test_upload.py").unlink()
        self.commit_tests("S1", "tests/test_remove.py", "print('remove')\n")
        (self.repo / "src/early.py").unlink()
        self.commit_code("src/remove.py", "REMOVE = True\n")
        self.cut()
        self.assertEqual(self.one("code", "S1/src/early.py"), ([], ["EARLY = True"]))
        self.assertEqual(self.paths("tests"), ["S1/tests/test_remove.py", "S1/tests/test_upload.py"])


# ---------------------------------------------------------------------------
# guided-review-form: The review cut sorts each file into one patch
# ---------------------------------------------------------------------------


class TheSortOfAFile(ReviewCase):

    def config(self):
        return super().config() + "      - \"lib/**/*_test.go\"\n"

    def test_only_a_path_that_matches_a_test_pattern_goes_to_the_test_patch(self):
        """Scenario: A change with slices and a fix round
        Fails when: a path that matches a pattern of `repo.commands.test_files` stands in the code patch, or a path just outside each pattern (a helper beside the tests, a test name in another folder or one folder deeper than `*` reaches) stands in the test patch, or a file stands in both or in none
        """
        for rel in ("tests/helper.py", "tests/unit/test_deep.py", "src/test_upload.py",
                    "lib/a/b/disk_test.go", "lib/disk_test.go", "lib/a/disk.go",
                    "other/disk_test.go"):
            self.write(rel, "one line\n")
        self.commit_tests("S1", "tests/test_remove.py", "print('remove')\n")
        self.cut()
        self.assertEqual(self.paths("tests"),
                         ["S1/lib/a/b/disk_test.go", "S1/lib/disk_test.go",
                          "S1/tests/test_remove.py"])
        self.assertEqual(self.paths("code"),
                         ["S1/lib/a/disk.go", "S1/other/disk_test.go", "S1/src/test_upload.py",
                          "S1/tests/helper.py", "S1/tests/unit/test_deep.py"])

    def test_skill_text_of_a_slice_stands_in_the_code_patch_under_its_prefix(self):
        """Scenario: Skill text is code
        Fails when: a Markdown file under `skills/` that the Docs section does not name is sorted as docs, for its ending or because another section of `design.md` names it, or stands under another prefix than its slice
        """
        self.commit_tests("S1", "tests/test_remove.py", "print('remove')\n")
        self.commit_code(SKILL, "# Debt\n\nPick an entry.\n")
        self.cut()
        self.assertEqual(self.one("code", "S1/skills/debt/SKILL.md"),
                         (["# Debt", "", "Pick an entry."], []))
        self.assertEqual(self.written(), ["code.patch", "parts.json", "tests.patch"])

    def test_skill_text_of_a_text_only_slice_stands_under_the_prefix_of_that_slice(self):
        """Scenario: Skill text is code
        Fails when: the tool does not read the trailer `Text-Only: S2`, so the skill text of S2 joins S1 or no part, or sorts it as docs
        """
        self.commit_tests("S1", "tests/test_remove.py", "print('remove')\n")
        self.commit_code("src/remove.py", "REMOVE = True\n")
        self.write(SKILL, "# Debt\n\nPick an entry.\n")
        text = self.commit_slice("feat(debt): write the debt skill", "Text-Only: S2")
        self.cut()
        self.assertEqual(self.paths("code"), ["S1/src/remove.py", "S2/skills/debt/SKILL.md"])
        self.assertEqual(self.prefixes(), ["S1", "S2"])
        part = self.parts()[1]
        self.assertEqual([(f["path"], f["kind"]) for f in part["files"]], [(SKILL, "code")])
        self.assertCommit(part["from"], text, "`from` of S2")
        self.assertCommit(part["to"], text, "`to` of S2")

    def test_a_build_that_starts_with_a_text_only_slice_has_no_test_patch(self):
        """Scenario: Skill text is code
        Fails when: the tool refuses a build whose first slice commit carries `Text-Only: S1`, or writes or prints a test patch that holds no file
        """
        self.write(SKILL, "# Debt\n\nPick an entry.\n")
        self.commit_slice("feat(debt): write the debt skill", "Text-Only: S1")
        done = self.cut()
        self.assertEqual(lines(done.stdout), ["review: code 1 files"])
        self.assertEqual(self.written(), ["code.patch", "parts.json"])
        self.assertEqual(self.paths("code"), ["S1/skills/debt/SKILL.md"])

    def test_a_build_of_tests_alone_has_no_code_patch(self):
        """Scenario: A change with slices and a fix round
        Fails when: the tool writes or prints a code patch that holds no file, when the slices changed test files alone and nothing of the change folder
        """
        self.commit_tests("S1", "tests/test_remove.py", "print('remove')\n")
        done = self.cut()
        self.assertEqual(lines(done.stdout), ["review: tests 1 files"])
        self.assertEqual(self.written(), ["parts.json", "tests.patch"])


# ---------------------------------------------------------------------------
# guided-review-form: The ship tool cuts a built change into its review patches (refusals)
# ---------------------------------------------------------------------------


class NoSliceCommit(ReviewCase):

    def test_a_branch_that_holds_the_plan_alone_is_refused(self):
        """Scenario: No slice commit
        Fails when: a branch with no slice commit gives a patch, exit 0 or exit 1, a refusal that does not name S1, or a file in the folder
        """
        self.assertRefusedAndWroteNothing("S1")

    def test_a_trailer_that_is_not_that_of_s1_is_no_slice_commit(self):
        """Scenario: No slice commit
        Fails when: the tool starts the cut at a trailer of another slice, takes `S10` or `S11` for `S1`, or takes a line `Tests-For: S1` in the middle of a message for a trailer
        """
        for message in ("test: cover S2\n\nTests-For: S2", "test: cover S10\n\nTests-For: S10",
                        "feat: write the text\n\nText-Only: S11",
                        "test: cover a finding\n\nTests-For: verify",
                        "test: cover it\n\nTests-For: S1\n\nThat line stands in the text."):
            with self.subTest(message=message):
                self.git("reset", "-q", "--hard", self.plan)
                self.write("tests/test_remove.py", "print('remove')\n")
                self.commit(message)
                self.assertRefusedAndWroteNothing("S1")

    def test_a_slice_commit_of_main_is_none_of_the_branch(self):
        """Scenario: No slice commit
        Fails when: the tool takes the commit `Tests-For: S1` of an earlier change, which stands on `main`, for the first slice of the branch, so it cuts a branch with no slice commit, or shows the earlier change once the branch has a slice of its own
        """
        self.git("checkout", "-q", BASE)
        self.commit_tests("S1", "tests/test_earlier.py", "print('earlier')\n")
        self.git("checkout", "-q", "-b", "later")
        self.write(CHANGE_FOLDER + "/design.md", DESIGN)
        self.commit_code("src/remove.py", "REMOVE = True\n")
        self.assertRefusedAndWroteNothing("S1")
        self.commit_tests("S1", "tests/test_remove.py", "print('remove')\n")
        self.cut()
        self.assertEqual(self.paths("tests"), ["S1/tests/test_remove.py"])


class AnOutFolderInsideTheRepo(BuiltCase):

    def test_each_out_folder_inside_the_repo_is_refused(self):
        """Scenario: An out folder inside the repo
        Fails when: the tool takes a new folder, a folder that exists, the root of the repo, a relative path that ends inside the repo, or a link from outside that leads into it, so it writes a patch or makes a folder in the repo
        """
        link = self.tmp / "link"
        link.symlink_to(self.repo / "docs", target_is_directory=True)
        source = self.repo / "src"
        for out, cwd in ((self.repo / "out", None), (self.repo / "docs", None), (self.repo, None),
                         ("out", None), ("../out", source), (link, None)):
            with self.subTest(out=str(out)):
                self.assertRefusedAndWroteNothing("--out", out=out, cwd=cwd)

    def test_a_folder_beside_the_repo_whose_name_starts_with_that_of_the_repo_is_taken(self):
        """Scenario: An out folder inside the repo
        Fails when: the tool compares the paths as text, so the folder `repo-out` beside the folder `repo` counts as inside it and is refused
        """
        beside = self.tmp / "repo-out"
        beside.mkdir()
        self.cut(out=beside)
        self.assertEqual(self.written(beside), ["code.patch", "parts.json", "tests.patch"])


class NoChangeFolder(BuiltCase):

    def test_a_change_with_no_folder_is_refused(self):
        """Scenario: No change folder
        Fails when: the tool cuts the slices of the branch for a change that has no folder, exits 0 or 1, refuses with a line that does not name the change, or writes a file
        """
        self.assertRefusedAndWroteNothing("no-such-change", change="no-such-change")

    def test_a_name_that_no_folder_of_the_changes_holds_is_refused(self):
        """Scenario: No change folder
        Fails when: the tool takes as a change a file under `openspec/changes/`, the folder of the changes itself, or a folder outside it that the name climbs or points to
        """
        self.write("openspec/changes/notes", "A file and no folder.\n")
        self.write("openspec/other/proposal.md", "# Proposal\n")
        self.commit("docs(openspec): add notes")
        absolute = str((self.repo / CHANGE_FOLDER).resolve())
        for name in ("notes", "", ".", "..", "../other", absolute):
            with self.subTest(name=name):
                self.assertRefusedAndWroteNothing("change", change=name)


class ABaseThatStartsWithADash(BuiltCase):
    """A stand-in `git` first on the path logs the words of each call and runs the real git."""

    def ship_logged(self, *args):
        """Run the ship tool; return it and the calls of git that it made."""
        calls = self.tmp / "git-calls.txt"
        calls.write_text("", encoding="utf-8")
        env = self.env()
        folder = self.tmp / "bin"
        folder.mkdir(exist_ok=True)
        wrapper = folder / "git"
        wrapper.write_text("#!/bin/sh\nprintf '%%s\\n' \"$*\" >> %s\nexec %s \"$@\"\n"
                           % (shlex.quote(str(calls)),
                              shlex.quote(shutil.which("git", path=env.get("PATH")))),
                           encoding="utf-8")
        wrapper.chmod(0o755)
        self.logged_path = str(folder) + os.pathsep + env.get("PATH", "")
        try:
            done = self.ship(*args)
        finally:
            self.logged_path = None
        return done, lines(calls.read_text(encoding="utf-8"))

    logged_path = None

    def env(self):
        env = super().env()
        if self.logged_path:
            env["PATH"] = self.logged_path
        return env

    def test_the_value_is_refused_and_reaches_no_git(self):
        """Scenario: A base that starts with a dash
        Fails when: `--base=--output=x` is taken or refused with a line that does not name `--base`, the tool runs git with that value, or a file is written, in the folder or as `x` in the repo
        """
        before = self.everything()
        rest = ("--change", CHANGE, "--out", str(self.out))
        done, calls = self.ship_logged("review", "--base=" + DASH_VALUE, *rest)
        self.assertRefusedOver(done, "--base")
        self.assertEqual([call for call in calls if DASH_VALUE in call], [])
        self.assertEqual(self.written(), [])
        self.assertEqual(self.everything(), before)
        # The log sees git at work: the same call with a base that the tool takes runs git.
        done, calls = self.ship_logged("review", "--base", BASE, *rest)
        self.assertEqual(done.returncode, 0, msg=done.stdout + done.stderr)
        self.assertNotEqual(calls, [], "the stand-in git logged no call")

    def test_a_base_with_a_dash_inside_its_name_is_taken(self):
        """Scenario: A base that starts with a dash
        Fails when: the tool refuses each value that holds a dash, so the default branch `release-1` is refused
        """
        self.git("branch", "release-1", BASE)
        done = self.ship("review", "--base", "release-1", "--change", CHANGE, "--out",
                         str(self.out))
        self.assertEqual(done.returncode, 0, msg=done.stdout + done.stderr)
        self.assertEqual(self.paths("tests"), ["S1/tests/test_upload.py", "S2/tests/test_size.py"])


if __name__ == "__main__":
    unittest.main()
