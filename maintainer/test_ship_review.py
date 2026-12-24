"""Tests of the review cut of the ship tool, slices S1 to S3 of guided-review: the command `review`
on the slices, the docs pass, the fix rounds and the merges of a built change, and since a commit.

Seam: the command line of `skills/slice-build/ship.py`, run as a process on a temporary git repo
with a built change (design.md, seam map, row The review cut). Git and the file system are real.
The temporary repo is ShipCase of maintainer/test_ship_tool.py: the working branch `upload` left
`main`, and the change folder is `openspec/changes/upload/`. The commits of the build carry the
trailers `Tests-For: S<n>` and `Text-Only: S<n>`, as the slice-build skill makes them. The docs
pass, the build report and the fix rounds follow AFTER-LAST-SLICE.md and FIX-ROUND.md of that
skill: one docs commit with the summary of the last slice, the commit of `build-report.md`, and for
each round a tests commit with `Tests-For: verify`, a fix commit, a docs commit and the commit of
`build-report.md` and `findings.yaml`, each only where the round has it.

Expected values come from the guided-review-form delta spec of the change (The ship tool cuts a
built change into its review patches; The review cut finds the parts of the build; The review cut
sorts each file into one patch; The review cut loses no change and shows no change of another
branch; The review cut works with no test-file patterns in the config), from its ship-phase delta
spec (The ship tool answers by its exit code, the scenario of the review cut) and from the block The
review cut of the interface sheet of design.md:

- `review --base <branch> --change <name> --out <folder>` writes `code.patch`, `tests.patch` and
  `docs.patch` into the folder, each only when it holds a file, and `parts.json`, a list of the
  parts in the order of the build, each with `prefix`, `name`, `from`, `to` and `files`.
- Each file of a part stands in its patch as `<prefix>/<path>`. A path that matches
  `repo.commands.test_files` goes to the test patch. The diff of the change folder without its
  `gates.json`, from the parent of the first slice commit, stands in the code patch with no prefix.
- A path that the Docs section of `design.md` names in a code span, or that only docs commits
  changed, goes to the docs patch, and every other path to the code patch.
- The docs commit after the last slice makes the part `docs-pass`, and the commits between two
  report commits after the build report the part `fix-<n>`.
- A commit that nothing else places joins the part before it. What a merge of the default branch
  brought stands in no patch, and what was changed by hand in it makes the part `merge-<n>`.
- With `--since <commit>`, the parts and the diff of the change folder start at that commit. With
  nothing to review: exit 1 and no file written.
- `--test-files <pattern>`, given once for each pattern, holds the test-file patterns of a repo
  whose `i2c.yaml` states no `repo.commands.test_files`, and sorts the files as the key does. With
  both, or with neither, the tool refuses.
- One line per patch written, `review: <kind> <n> files`, and exit 0.
- A refusal: exit 2, one line on standard error that starts with `ship:`, nothing on standard
  output and no file written.
- The tool writes only the files in the folder `--out` and git objects: the working tree, the index,
  the head and the branches stay as they were.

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
  `--base`, `--since`, and the name of the change (or `--change`). With no test-file patterns at all
  it names `repo.commands.test_files` and `--test-files`.
- A refused call leaves the files of an earlier cut in the folder `--out` as they were.
- A report commit is a commit that changes `build-report.md` of the change. The commit of
  `findings.yaml` alone, which records a pass, is none.
- A docs commit is a commit with no slice trailer whose title has the type `docs`.
- `<n>` of `fix-<n>` is the number of the round in the build, also with `--since`.
- "Only docs commits changed" (decisions.md: docs commits of the build) looks at the whole build,
  also with `--since`, so a file has one kind in every part and in every review.
- A merge does not end the part it stands in: a slice whose tests commit and code commit stand on
  both sides of it is one part, with one diff for a file that both changed.
- `<n>` of `merge-<n>` counts the merges that make a part, in the order of the build, also with
  `--since`. A clean merge, and one whose hand edit is in the change folder alone, takes no number.
- `from` and `to` of `merge-<n>` are the merge commit.
- A conflict solved with one of its two sides is solved by hand too, so it makes a part.
- The lines that the diff of a conflict removes are free, as long as none is a line that merged by
  itself: a tool can show there both sides of the conflict, or the side of the branch.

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
GUIDE = "docs/guide.md"
README = "README.md"
TASKS = CHANGE_FOLDER + "/tasks.md"
SUMMARY = CHANGE_FOLDER + "/slices/S1.md"
GATES = CHANGE_FOLDER + "/gates.json"
LAST_SUMMARY = CHANGE_FOLDER + "/slices/S2.md"
REPORT = CHANGE_FOLDER + "/build-report.md"
RECORDS = CHANGE_FOLDER + "/findings.yaml"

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
# What the first and the second fix round make of that line.
FIX_1_LINE = "    return drop(name.strip())"
FIX_2_LINE = "    return drop(name.strip().lower())"

# The file that the branch and `main` both change, and the four lines of it that change.
DEBT = "skills/debt/debt.py"
OTHER = "other.py"
PICK, COUNT, CLOSE, SHOW = ("    return entries[0]", "    return len(entries)",
                            "    entry.done = True", "    print(entry.title)")
DEBT_TEXT = """\
def pick(entries):
%s


def count(entries):
%s


def close(entry):
%s


def show(entry):
%s
""" % (PICK, COUNT, CLOSE, SHOW)
# What the branch, `main` and a hand in a merge make of them.
STUB = "    raise NotImplementedError"
PICK_BRANCH, PICK_MAIN, PICK_HAND = ("    return entries[-1]", "    return min(entries)",
                                     "    return max(entries)")
COUNT_BRANCH = "    return len(set(entries))"
CLOSE_BRANCH = "    entry.done = 1"
SHOW_MAIN = "    print(entry.title.upper())"

DIFF_HEADER = re.compile(r"^diff --git a/(.+) b/\1$")

# The key `repo.commands.test_files` in the `i2c.yaml` of the temporary repo, and the two patterns
# that a session gives in its place.
TEST_FILES_KEY = '    test_files:\n      - "tests/test_*.py"\n'
PY_AND_GO = ("test_*.py", "**/*_test.go")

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

    def append(self, rel, text):
        path = self.repo / rel
        self.write(rel, (self.read(rel) if path.is_file() else "") + text)

    def docs_pass(self, files):
        """The docs commit after the last slice: `files` (path -> added text) and the summary of
        that slice."""
        for rel, text in files.items():
            self.append(rel, text)
        self.write(LAST_SUMMARY, "# S2\n\nA size has a limit.\n")
        return self.commit("docs(upload): describe how a file is removed")

    def build_report(self):
        self.write(REPORT, "# Build report\n")
        return self.commit("docs(openspec): add the build report of upload")

    def fix_round(self, number, tests=None, code=None, docs=None):
        """The commit of a verify pass and one fix round: the tests, the fix and the docs commit,
        each only where it has files (path -> whole text), and the report commit. Returns the hash
        of each by its name."""
        made = {}
        self.append(RECORDS, "# pass %d\n" % number)
        self.commit("docs(openspec): record pass %d of upload" % number)
        for rel, text in (tests or {}).items():
            self.write(rel, text)
        if tests:
            made["tests"] = self.commit_slice("test(upload): cover the findings of verify",
                                              "Tests-For: verify")
        for rel, text in (code or {}).items():
            self.write(rel, text)
        if code:
            made["code"] = self.commit("fix(upload): fix the findings of verify")
        for rel, text in (docs or {}).items():
            self.write(rel, text)
        if docs:
            made["docs"] = self.commit("docs(upload): correct what the fix made false")
        self.append(REPORT, "\n## Fix round\n\nRound %d.\n" % number)
        self.append(RECORDS, "# round %d\n" % number)
        made["report"] = self.commit("docs(openspec): report fix round %d of upload" % number)
        return made

    def review(self, *extra, change=CHANGE, out=None, cwd=None, since=None, test_files=()):
        if since is not None:
            extra += ("--since", since)
        for pattern in test_files:
            extra += ("--test-files", pattern)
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

    def rows(self):
        """For each part of `parts.json` its files, sorted, as (path, kind, added, removed)."""
        return [sorted((f["path"], f["kind"], f["added"], f["removed"]) for f in part["files"])
                for part in self.parts()]

    def assertNothingToReview(self, done):
        """Exit 1, no line on standard output and no file written."""
        self.assertEqual(done.returncode, 1, msg=done.stdout + done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertEqual(self.written(), [])

    def everything(self):
        """Each file and folder of the working tree with the bytes of each file."""
        return {str(path.relative_to(self.repo)): path.read_bytes() if path.is_file() else None
                for path in self.repo.rglob("*")
                if path.relative_to(self.repo).parts[0] != ".git"}

    def held(self):
        """The name and the bytes of each file in the folder `out`."""
        return {path.name: path.read_bytes() for path in self.out.iterdir()}

    def name_test_files(self, *patterns):
        """Write `i2c.yaml` with `patterns` under `repo.commands.test_files`; with no pattern, with
        no such key. The file is not committed, so the cut of the same commits stays the same."""
        config = ReviewCase.config(self)
        self.assertIn(TEST_FILES_KEY, config)
        key = "    test_files:\n" + "".join("      - %s\n" % json.dumps(p) for p in patterns)
        self.write("i2c.yaml", config.replace(TEST_FILES_KEY, key if patterns else ""))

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


class FinishedCase(BuiltCase):
    """BuiltCase with its docs pass, its build report and one fix round, which changed a test and a
    code file. The docs pass changes the guide, which the Docs section names, and the README, which
    it does not. `self.done` is the head."""

    def setUp(self):
        super().setUp()
        self.docs = self.docs_pass({GUIDE: "\nRun `upload -r <name>` to remove a file.\n",
                                    README: "It removes a file too.\n"})
        self.build_report()
        self.round_1 = self.fix_round(
            1, tests={"tests/test_upload.py": self.read("tests/test_upload.py") + "# a space\n"},
            code={SOURCE: self.read(SOURCE).replace(S2_LINE, FIX_1_LINE)})
        self.done = self.head()

    def second_round(self):
        """A second fix round, which changed a code file and the guide."""
        return self.fix_round(
            2, code={SOURCE: self.read(SOURCE).replace(FIX_1_LINE, FIX_2_LINE)},
            docs={GUIDE: self.read(GUIDE) + "The name is taken in small letters.\n"})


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


class TheDocsPassAndAFixRound(FinishedCase):

    def test_the_code_patch_holds_the_fix_round_under_its_own_prefix(self):
        """Scenario: A change with slices and a fix round
        Fails when: the code file of the fix round stands under `S2/` or another prefix than `fix-1/`, the code patch holds a doc of the docs pass, or it lacks a file of a slice or of the change folder, such as the build report
        """
        self.cut()
        self.assertEqual(self.paths("code"),
                         ["S1/src/upload.py", "S2/src/size.py", "S2/src/upload.py",
                          "fix-1/src/upload.py",
                          "openspec/changes/upload/build-report.md",
                          "openspec/changes/upload/findings.yaml",
                          "openspec/changes/upload/slices/S1.md",
                          "openspec/changes/upload/slices/S2.md",
                          "openspec/changes/upload/tasks.md"])

    def test_the_test_patch_holds_the_tests_of_the_fix_round(self):
        """Scenario: A change with slices and a fix round
        Fails when: the tests commit `Tests-For: verify` joins S2 or no part, so its test file does not stand under `fix-1/`
        """
        self.cut()
        self.assertEqual(self.paths("tests"),
                         ["S1/tests/test_upload.py", "S2/tests/test_size.py",
                          "fix-1/tests/test_upload.py"])

    def test_the_docs_patch_holds_the_files_of_the_docs_pass(self):
        """Scenario: A change with slices and a fix round
        Fails when: no docs patch is written, or it lacks the guide that the Docs section names or the README that only the docs commit changed, holds another file, or stands under another prefix than `docs-pass/`
        """
        self.cut()
        self.assertEqual(self.paths("docs"), ["docs-pass/README.md", "docs-pass/docs/guide.md"])
        self.assertEqual(self.one("docs", "docs-pass/README.md"), (["It removes a file too."], []))
        self.assertEqual(self.one("docs", "docs-pass/docs/guide.md"),
                         (["", "Run `upload -r <name>` to remove a file."], []))

    def test_the_fix_round_shows_its_own_change_alone(self):
        """Scenario: A change with slices and a fix round
        Fails when: a file that S1, S2 and the fix round changed shows the change of a slice under `fix-1/`, or the change of the fix round under `S2/`
        """
        self.cut()
        self.assertEqual(self.one("code", "fix-1/src/upload.py"), ([FIX_1_LINE], [S2_LINE]))
        self.assertEqual(self.one("code", "S2/src/upload.py"), ([S2_LINE], [S1_LINE]))
        self.assertEqual(self.one("tests", "fix-1/tests/test_upload.py"), (["# a space"], []))

    def test_parts_json_holds_the_four_parts_with_their_files(self):
        """Scenario: A change with slices and a fix round
        Fails when: `parts.json` lacks the docs pass or the fix round, holds a part for a report commit or for the record of a pass, gives a part no name, or gives a file another path, kind or count of lines than its part changed
        """
        self.cut()
        parts = self.parts()
        self.assertEqual([part["prefix"] for part in parts], ["S1", "S2", "docs-pass", "fix-1"])
        for part in parts:
            self.assertTrue(isinstance(part["name"], str) and part["name"].strip(), part)
        self.assertEqual(self.rows(), [[("src/upload.py", "code", 4, 0),
                                        ("tests/test_upload.py", "tests", 1, 0)],
                                       [("src/size.py", "code", 2, 0),
                                        ("src/upload.py", "code", 1, 1),
                                        ("tests/test_size.py", "tests", 2, 0)],
                                       [("README.md", "docs", 1, 0),
                                        ("docs/guide.md", "docs", 2, 0)],
                                       [("src/upload.py", "code", 1, 1),
                                        ("tests/test_upload.py", "tests", 1, 0)]])

    def test_parts_json_names_the_commits_of_the_docs_pass_and_the_fix_round(self):
        """Scenario: A change with slices and a fix round
        Fails when: S2 runs on into the docs pass, the docs pass or the fix round starts or ends at the commit of a report or of a pass, or either holds a commit of the other
        """
        self.cut()
        self.assertEqual(self.prefixes(), ["S1", "S2", "docs-pass", "fix-1"])
        _, second, docs, fix = self.parts()
        self.assertCommit(second["to"], self.s2_code, "`to` of S2")
        self.assertCommit(docs["from"], self.docs, "`from` of docs-pass")
        self.assertCommit(docs["to"], self.docs, "`to` of docs-pass")
        self.assertCommit(fix["from"], self.round_1["tests"], "`from` of fix-1")
        self.assertCommit(fix["to"], self.round_1["code"], "`to` of fix-1")

    def test_one_line_is_printed_for_each_of_the_three_patches(self):
        """Scenario: A change with slices and a fix round
        Fails when: the tool prints no line `review: docs <n> files`, counts other files than a patch holds, or does not write the three patches and `parts.json`
        """
        done = self.cut()
        self.assertEqual(sorted(lines(done.stdout)),
                         ["review: code 9 files", "review: docs 2 files", "review: tests 3 files"])
        self.assertEqual(self.written(), ["code.patch", "docs.patch", "parts.json", "tests.patch"])

    def test_two_fix_rounds_are_two_parts_and_nothing_is_left_since_the_head(self):
        """Scenario: A change with slices and a fix round
        Fails when: the second fix round joins the first or a slice, its corrected guide is missing from the docs patch, or the tool finds something to review since the head

        Done when of S2.
        """
        second = self.second_round()
        self.assertNothingToReview(self.review(since=self.head()))
        self.cut()
        self.assertEqual(self.prefixes(), ["S1", "S2", "docs-pass", "fix-1", "fix-2"])
        self.assertEqual(self.one("code", "fix-2/src/upload.py"), ([FIX_2_LINE], [FIX_1_LINE]))
        self.assertEqual(self.paths("docs"), ["docs-pass/README.md", "docs-pass/docs/guide.md",
                                              "fix-2/docs/guide.md"])
        part = self.parts()[4]
        self.assertCommit(part["from"], second["code"], "`from` of fix-2")
        self.assertCommit(part["to"], second["docs"], "`to` of fix-2")


class ThePlaceOfADocsCommit(BuiltCase):

    def test_a_docs_commit_after_the_build_report_is_a_fix_round_and_no_docs_pass(self):
        """Scenario: A change with slices and a fix round
        Fails when: in a build whose docs pass changed no doc, the docs commit of the first fix round makes a part `docs-pass` or joins S2, or the missing docs commit makes an empty part
        """
        self.build_report()
        self.fix_round(1, docs={GUIDE: self.read(GUIDE) + "A name is short.\n"})
        self.cut()
        self.assertEqual(self.prefixes(), ["S1", "S2", "fix-1"])
        self.assertEqual(self.paths("docs"), ["fix-1/docs/guide.md"])

    def test_only_the_docs_commit_after_the_last_slice_is_the_docs_pass(self):
        """Scenario: A change with slices and a fix round
        Fails when: a docs commit before the last slice starts the part `docs-pass`, or a slice commit whose title has the type `docs` counts as a docs commit, so its part is `docs-pass` or its skill text stands in the docs patch
        """
        self.append(GUIDE, "A size has a limit.\n")
        self.commit("docs(upload): name the limit")
        self.write(SKILL, "# Debt\n\nPick an entry.\n")
        self.commit_slice("docs(debt): write the debt skill", "Text-Only: S3")
        self.docs_pass({README: "It removes a file too.\n"})
        self.build_report()
        self.cut()
        self.assertEqual(self.prefixes(), ["S1", "S2", "S3", "docs-pass"])
        self.assertEqual(self.one("code", "S3/skills/debt/SKILL.md"),
                         (["# Debt", "", "Pick an entry."], []))
        self.assertEqual(self.paths("docs"), ["S2/docs/guide.md", "docs-pass/README.md"])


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


class TheSortOfADoc(ReviewCase):

    def test_a_doc_that_the_docs_section_names_in_a_code_span_goes_to_the_docs_patch(self):
        """Scenario: A change with slices and a fix round
        Fails when: a doc that the Docs section names and a code commit changed or deleted stands in the code patch, or a file counts as named that a search word is a part of, that the section names in plain words, or that another section of `design.md` names in a code span
        """
        self.write("docs/old.md", "# Old\n")
        self.write(CHANGE_FOLDER + "/design.md",
                   "# Design\n\n## Context\n\nThe upload reads `docs/before.md`.\n\n"
                   "## Docs\n\n### Changed\n\n- The limit: search `size` and `docs/` in "
                   "`docs/guide.md`, not in docs/plain.md.\n\n### Retired\n\n- `docs/old.md`\n\n"
                   "## Slices\n\n### S1: Limit the size\n\nIt writes `docs/after.md`.\n")
        self.commit("docs(openspec): refine the plan of upload")
        self.commit_tests("S1", "tests/test_size.py", "size.limit()\n")
        (self.repo / "docs/old.md").unlink()
        for rel in (GUIDE, "docs/plain.md", "docs/before.md", "docs/after.md", "src/size.py"):
            self.append(rel, "A size has a limit.\n")
        self.commit("feat(upload): limit the size")
        self.cut()
        self.assertEqual(self.paths("docs"), ["S1/docs/guide.md", "S1/docs/old.md"])
        self.assertEqual(self.paths("code"), ["S1/docs/after.md", "S1/docs/before.md",
                                              "S1/docs/plain.md", "S1/src/size.py"])

    def test_a_file_that_a_code_commit_changed_too_is_code_in_every_part(self):
        """Scenario: A change with slices and a fix round
        Fails when: the docs pass alone decides the kind of a file, so skill text that S1 wrote, or a file that a later fix commit changed, stands in the docs patch under `docs-pass/`
        """
        self.commit_tests("S1", "tests/test_remove.py", "print('remove')\n")
        self.commit_code(SKILL, "# Debt\n")
        self.docs_pass({SKILL: "Pick an entry.\n", "notes.md": "A note.\n",
                        README: "It removes a file too.\n"})
        self.build_report()
        self.fix_round(1, code={"notes.md": "A note.\nA fix.\n"})
        self.cut()
        self.assertEqual([path for path in self.paths("code") if not path.startswith("openspec/")],
                         ["S1/skills/debt/SKILL.md", "docs-pass/notes.md",
                          "docs-pass/skills/debt/SKILL.md", "fix-1/notes.md"])
        self.assertEqual(self.paths("docs"), ["docs-pass/README.md"])

    def test_a_test_file_stays_in_the_test_patch(self):
        """Scenario: A change with slices and a fix round
        Fails when: a path that matches `repo.commands.test_files` goes to the docs patch, because the Docs section names it or only a docs commit changed it
        """
        self.write(CHANGE_FOLDER + "/design.md",
                   "# Design\n\n## Docs\n\n### Changed\n\n- `tests/test_remove.py`\n")
        self.commit("docs(openspec): refine the plan of upload")
        self.commit_tests("S1", "tests/test_remove.py", "print('remove')\n")
        self.docs_pass({"tests/test_notes.py": "print('notes')\n",
                        README: "It removes a file too.\n"})
        self.cut()
        self.assertEqual(self.paths("tests"),
                         ["S1/tests/test_remove.py", "docs-pass/tests/test_notes.py"])
        self.assertEqual(self.paths("docs"), ["docs-pass/README.md"])


class SinceAnApprovedCommit(FinishedCase):

    def test_one_test_file_changed_since_gives_the_test_patch_alone(self):
        """Scenario: Since an approved commit
        Fails when: the cut holds a part, a file or a line from before `H1`, writes or prints a code or a docs patch, or `parts.json` holds a part with no commit after `H1`
        """
        self.append("tests/test_size.py", "size.zero()\n")
        made = self.commit_slice("test(upload): cover an empty file", "Tests-For: verify")
        done = self.cut(since=self.done)
        self.assertEqual(lines(done.stdout), ["review: tests 1 files"])
        self.assertEqual(self.written(), ["parts.json", "tests.patch"])
        # The spec names no part for a commit that no report commit follows yet.
        ((path, added, removed),) = self.patch("tests")
        self.assertRegex(path, r"^[^/]+/tests/test_size\.py$")
        self.assertEqual((added, removed), (["size.zero()"], []))
        self.assertEqual(self.rows(), [[("tests/test_size.py", "tests", 1, 0)]])
        (part,) = self.parts()
        self.assertCommit(part["from"], made, "`from` of the part")
        self.assertCommit(part["to"], made, "`to` of the part")

    def test_the_patches_of_an_earlier_cut_are_gone(self):
        """Scenario: Since an approved commit
        Fails when: a second cut into the same folder leaves the code or the docs patch of the first cut there, so the session takes it for a patch of this review
        """
        self.cut()
        self.append("tests/test_size.py", "size.zero()\n")
        self.commit_slice("test(upload): cover an empty file", "Tests-For: verify")
        self.cut(since=self.done)
        self.assertEqual(self.written(), ["parts.json", "tests.patch"])

    def test_a_fix_round_since_the_round_before_keeps_its_number(self):
        """Scenario: Since an approved commit
        Fails when: with `--since` the end of the first round, the second round is named `fix-1`, or the diff of the change folder starts at the first slice, so it shows the tasks or the report of the first round again
        """
        self.second_round()
        self.cut(since=self.done)
        self.assertEqual(self.prefixes(), ["fix-2"])
        self.assertEqual(self.paths("code"), ["fix-2/src/upload.py",
                                              "openspec/changes/upload/build-report.md",
                                              "openspec/changes/upload/findings.yaml"])
        self.assertEqual(self.one("code", REPORT), (["", "## Fix round", "", "Round 2."], []))
        self.assertEqual(self.paths("docs"), ["fix-2/docs/guide.md"])

    def test_a_since_inside_a_part_leaves_the_rest_of_that_part(self):
        """Scenario: Since an approved commit
        Fails when: with `--since` the tests commit of S2, the cut shows the whole of S2 with its tests, drops S2 with its code commit, or starts the part before `H1`
        """
        self.cut(since=self.s2_tests)
        self.assertEqual(self.prefixes(), ["S2", "docs-pass", "fix-1"])
        self.assertEqual(self.paths("tests"), ["fix-1/tests/test_upload.py"])
        self.assertEqual(self.one("code", TASKS),
                         (["- [x] 2.1 Limit the size"], ["- [ ] 2.1 Limit the size"]))
        part = self.parts()[0]
        self.assertEqual(self.rows()[0], [("src/size.py", "code", 2, 0),
                                          ("src/upload.py", "code", 1, 1)])
        self.assertCommit(part["from"], self.s2_code, "`from` of S2")
        self.assertCommit(part["to"], self.s2_code, "`to` of S2")

    def test_a_code_file_that_a_docs_commit_changed_since_is_still_code(self):
        """Scenario: Since an approved commit
        Fails when: the tool looks only at the commits after `H1`, so a source file of S2 that a docs commit changed after `H1` moves from the code to the docs review
        """
        self.fix_round(2, docs={"src/size.py": "def limit():\n    return 10  # files\n"})
        self.cut(since=self.done)
        self.assertEqual(self.one("code", "fix-2/src/size.py"),
                         (["    return 10  # files"], ["    return 10"]))
        self.assertEqual(self.written(), ["code.patch", "parts.json"])


# ---------------------------------------------------------------------------
# guided-review-form: The review cut loses no change and shows no change of another branch
# ---------------------------------------------------------------------------


class MergeCase(ReviewCase):
    """ReviewCase with the file `skills/debt/debt.py` on `main`, which the branch took in with a
    clean merge before its first slice. The four lines of that file that the tests change stand so
    far apart that git merges a change of one with a change of another."""

    def setUp(self):
        super().setUp()
        self.on_main({DEBT: DEBT_TEXT})
        self.merge_main()

    def on_main(self, files, trailer="Reviewed-by: t"):
        """A commit on `main` that writes `files` (path -> whole text)."""
        self.git("checkout", "-q", BASE)
        for rel, text in files.items():
            self.write(rel, text)
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "feat: a change of main", "--trailer", trailer)
        self.git("checkout", "-q", CHANGE)

    def main_changes(self, *swaps):
        """A commit on `main` that swaps lines of the debt file, each as (old, new), and brings
        `other.py`."""
        text = self.git("show", BASE + ":" + DEBT)
        for old, new in swaps:
            self.assertIn(old + "\n", text)
            text = text.replace(old + "\n", new + "\n")
        self.on_main({DEBT: text, OTHER: "OTHER = True\n"})

    def merge_main(self, hand=None, conflict=()):
        """Take `main` into the branch in a merge commit. `conflict` holds the files in which git
        must find a conflict, and `hand` what is written by hand before the commit (path -> whole
        text)."""
        subprocess.run(["git", "merge", "-q", "--no-ff", "--no-commit", BASE], cwd=self.repo,
                       env=self.env(), capture_output=True, text=True)
        self.assertEqual(lines(self.git("diff", "--name-only", "--diff-filter=U")), list(conflict),
                         "the fixture merges with other conflicts")
        for rel, text in (hand or {}).items():
            self.write(rel, text)
        made = self.commit("Merge branch 'main' into upload")
        self.assertEqual(len(self.git("rev-parse", made + "^@").split()), 2, "no merge commit")
        return made

    def swapped(self, *swaps):
        """The debt file of the branch with lines swapped, each as (old, new)."""
        text = self.read(DEBT)
        for old, new in swaps:
            self.assertIn(old + "\n", text)
            text = text.replace(old + "\n", new + "\n")
        return text

    def slice_1(self):
        """S1 changes the line `pick` of the debt file."""
        self.commit_tests("S1", "tests/test_pick.py", "print('pick')\n")
        return self.commit_code(DEBT, self.swapped((PICK, PICK_BRANCH)))

    def slice_2(self):
        """S2 adds the file `src/size.py`."""
        self.commit_tests("S2", "tests/test_size.py", "print('size')\n")
        return self.commit_code("src/size.py", "LIMIT = 10\n")

    def conflict_in_pick(self):
        """After S1: `main` changes the line `pick` too, and the line `show`, which merges by
        itself. The line `pick` is then written by hand. Returns the merge."""
        self.main_changes((PICK, PICK_MAIN), (SHOW, SHOW_MAIN))
        return self.merge_main(conflict=[DEBT],
                               hand={DEBT: DEBT_TEXT.replace(PICK, PICK_HAND)
                                     .replace(SHOW, SHOW_MAIN)})

    def assertPickSolvedByHand(self, path):
        """The one diff of `path` in the code patch adds the line `pick` as it was written by hand
        and nothing else, and does not show the line `show`, which the merge brought. How it shows
        the two sides of the conflict is free: they can only stand there as removed lines."""
        added, removed = self.one("code", path)
        self.assertEqual(added, [PICK_HAND])
        self.assertEqual([line for line in removed if line in (SHOW, SHOW_MAIN)], [])


class ACleanMerge(MergeCase):

    def test_a_clean_merge_between_two_slices_stands_nowhere(self):
        """Scenario: A clean merge of the default branch
        Fails when: a patch holds `other.py` or a line that the merge brought into a file that both slices changed too, `parts.json` holds a part for the merge, or the merged commit, which carries the trailer `Tests-For: S2` of another change, joins S2
        """
        self.slice_1()
        self.on_main({OTHER: "OTHER = True\n",
                      DEBT: DEBT_TEXT.replace(SHOW, SHOW_MAIN)}, trailer="Tests-For: S2")
        self.merge_main()
        self.commit_tests("S2", "tests/test_count.py", "print('count')\n")
        self.commit_code(DEBT, self.swapped((COUNT, COUNT_BRANCH)))
        self.cut()
        self.assertEqual(self.prefixes(), ["S1", "S2"])
        self.assertEqual(self.written(), ["code.patch", "parts.json", "tests.patch"])
        self.assertEqual(self.paths("code"), ["S1/" + DEBT, "S2/" + DEBT])
        self.assertEqual(self.paths("tests"), ["S1/tests/test_pick.py", "S2/tests/test_count.py"])
        self.assertEqual(self.one("code", "S1/" + DEBT), ([PICK_BRANCH], [PICK]))
        self.assertEqual(self.one("code", "S2/" + DEBT), ([COUNT_BRANCH], [COUNT]))

    def test_a_clean_merge_inside_a_slice_shows_no_line_that_it_brought(self):
        """Scenario: A clean merge of the default branch
        Fails when: with a merge between the tests commit and the code commit of S1, the diff of S1 shows the line that the merge brought into a file of S1, shows the stub that the code commit replaced, splits the file into two diffs or counts the line of the merge in `parts.json`, or the merge ends S1 or makes a part
        """
        self.write(DEBT, self.swapped((PICK, STUB)))
        first = self.commit_tests("S1", "tests/test_pick.py", "print('pick')\n")
        self.main_changes((SHOW, SHOW_MAIN))
        self.merge_main()
        code = self.commit_code(DEBT, self.swapped((STUB, PICK_BRANCH)))
        self.cut()
        self.assertEqual(self.one("code", "S1/" + DEBT), ([PICK_BRANCH], [PICK]))
        self.assertEqual(self.paths("code"), ["S1/" + DEBT])
        self.assertEqual(self.rows(), [[(DEBT, "code", 1, 1),
                                        ("tests/test_pick.py", "tests", 1, 0)]])
        (part,) = self.parts()
        self.assertCommit(part["from"], first, "`from` of S1")
        self.assertCommit(part["to"], code, "`to` of S1")

    def test_a_merge_after_since_shows_no_line_that_it_brought(self):
        """Scenario: A clean merge of the default branch
        Fails when: with `--since` a commit before the merges, a merge alone counts as something to review, or the patch holds `other.py` or the line that the second merge brought into a file that the branch changed before and after it
        """
        self.slice_1()
        since = self.slice_2()
        self.on_main({"first.py": "FIRST = True\n"})
        self.merge_main()
        self.assertNothingToReview(self.review(since=since))
        self.commit_code(DEBT, self.swapped((COUNT, COUNT_BRANCH)))
        self.main_changes((SHOW, SHOW_MAIN))
        self.merge_main()
        self.commit_code(DEBT, self.swapped((CLOSE, CLOSE_BRANCH)))
        self.cut(since=since)
        self.assertEqual(self.paths("code"), ["S2/" + DEBT])
        self.assertEqual(self.one("code", "S2/" + DEBT),
                         ([COUNT_BRANCH, CLOSE_BRANCH], [COUNT, CLOSE]))


class AMergeWithAHandEdit(MergeCase):

    def test_the_part_of_the_merge_holds_what_was_changed_by_hand_alone(self):
        """Scenario: A merge with a conflict solved by hand
        Fails when: the code patch lacks `merge-1/` with the line written by hand, shows there a line of the same file that merged by itself, holds `other.py`, which the merge brought, or shows the line written by hand under `S1/` or `S2/`
        """
        self.slice_1()
        self.conflict_in_pick()
        self.slice_2()
        self.cut()
        self.assertEqual(self.paths("code"), ["S1/" + DEBT, "S2/src/size.py", "merge-1/" + DEBT])
        self.assertEqual(self.paths("tests"), ["S1/tests/test_pick.py", "S2/tests/test_size.py"])
        self.assertPickSolvedByHand("merge-1/" + DEBT)
        self.assertEqual(self.one("code", "S1/" + DEBT), ([PICK_BRANCH], [PICK]))

    def test_parts_json_holds_the_merge_between_the_slices(self):
        """Scenario: A merge with a conflict solved by hand
        Fails when: `parts.json` lacks the part `merge-1`, sets it out of the order of the build, gives it no name, other commits than the merge, or another file, kind or count of added lines than was changed by hand, or git cannot read the code patch
        """
        self.slice_1()
        merge = self.conflict_in_pick()
        self.slice_2()
        self.cut()
        self.assertEqual(self.prefixes(), ["S1", "merge-1", "S2"])
        part = self.parts()[1]
        self.assertTrue(isinstance(part["name"], str) and part["name"].strip(), part)
        self.assertCommit(part["from"], merge, "`from` of merge-1")
        self.assertCommit(part["to"], merge, "`to` of merge-1")
        self.assertEqual([(f["path"], f["kind"], f["added"]) for f in part["files"]],
                         [(DEBT, "code", 1)])
        done = subprocess.run(["git", "apply", "--numstat", "code.patch"], cwd=self.out,
                              env=self.env(), capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_conflict_solved_with_one_of_its_sides_is_shown(self):
        """Scenario: A merge with a conflict solved by hand
        Fails when: a conflict that was solved by keeping the line of the branch or the line of `main` makes no part, so the owner never sees that the other line was dropped, or the part shows a line that merged by itself
        """
        self.slice_1()
        self.main_changes((PICK, PICK_MAIN), (SHOW, SHOW_MAIN))
        before = self.head()
        for side in (PICK_BRANCH, PICK_MAIN):
            with self.subTest(side=side):
                self.git("reset", "-q", "--hard", before)
                self.merge_main(conflict=[DEBT], hand={
                    DEBT: DEBT_TEXT.replace(PICK, side).replace(SHOW, SHOW_MAIN)})
                self.cut()
                self.assertEqual(self.prefixes(), ["S1", "merge-1"])
                added, removed = self.one("code", "merge-1/" + DEBT)
                self.assertEqual([line for line in added + removed if line in (SHOW, SHOW_MAIN)],
                                 [])

    def test_a_hand_edit_with_no_conflict_is_shown(self):
        """Scenario: A merge with a conflict solved by hand
        Fails when: only a file with a conflict counts as changed by hand, so an edit that slipped into a clean merge is in no patch; or the part shows what the merge brought, as a line of the edited file or as the whole of `other.py`, or a test file changed by hand is not in the test patch
        """
        self.slice_1()
        self.main_changes((SHOW, SHOW_MAIN))
        self.merge_main(hand={
            DEBT: DEBT_TEXT.replace(PICK, PICK_BRANCH).replace(COUNT, COUNT_BRANCH)
            .replace(SHOW, SHOW_MAIN),
            OTHER: "OTHER = True\nHAND = True\n", "tests/test_hand.py": "print('hand')\n"})
        self.cut()
        self.assertEqual(self.prefixes(), ["S1", "merge-1"])
        self.assertEqual(self.paths("code"), ["S1/" + DEBT, "merge-1/" + OTHER, "merge-1/" + DEBT])
        self.assertEqual(self.one("code", "merge-1/" + DEBT), ([COUNT_BRANCH], [COUNT]))
        self.assertEqual(self.one("code", "merge-1/" + OTHER), (["HAND = True"], []))
        self.assertEqual(self.one("tests", "merge-1/tests/test_hand.py"), (["print('hand')"], []))

    def test_a_conflict_inside_a_slice_leaves_the_slice_whole(self):
        """Scenario: A merge with a conflict solved by hand
        Fails when: with the merge between the tests commit and the code commit of S1, the code commit joins the merge and not S1, or the diff of S1 shows the line written by hand or a line that the merge brought
        """
        self.write(DEBT, self.swapped((PICK, STUB)))
        first = self.commit_tests("S1", "tests/test_pick.py", "print('pick')\n")
        self.conflict_in_pick()
        code = self.commit_code("src/pick.py", "PICK = True\n")
        self.cut()
        self.assertEqual(self.prefixes(), ["S1", "merge-1"])
        self.assertEqual(self.paths("code"), ["S1/" + DEBT, "S1/src/pick.py", "merge-1/" + DEBT])
        self.assertEqual(self.one("code", "S1/" + DEBT), ([STUB], [PICK]))
        self.assertPickSolvedByHand("merge-1/" + DEBT)
        part = self.parts()[0]
        self.assertCommit(part["from"], first, "`from` of S1")
        self.assertCommit(part["to"], code, "`to` of S1")

    def test_a_clean_merge_and_one_with_a_conflict_make_one_part(self):
        """Scenario: A merge with a conflict solved by hand
        Fails when: the clean merge takes the number 1, so the merge with the conflict is `merge-2`, a patch holds `first.py` or `other.py`, which only the merges brought, or the commit with no trailer after S2 does not stand under `S2/`

        Done when of S3.
        """
        self.slice_1()
        self.on_main({"first.py": "FIRST = True\n"})
        self.merge_main()
        self.slice_2()
        self.commit_code(DEBT, self.swapped((CLOSE, CLOSE_BRANCH)))
        self.main_changes((PICK, PICK_MAIN), (SHOW, SHOW_MAIN))
        self.merge_main(conflict=[DEBT], hand={
            DEBT: DEBT_TEXT.replace(PICK, PICK_HAND).replace(CLOSE, CLOSE_BRANCH)
            .replace(SHOW, SHOW_MAIN)})
        self.cut()
        self.assertEqual(self.prefixes(), ["S1", "S2", "merge-1"])
        self.assertEqual(self.paths("code"), ["S1/" + DEBT, "S2/" + DEBT, "S2/src/size.py",
                                              "merge-1/" + DEBT])
        self.assertEqual(self.paths("tests"), ["S1/tests/test_pick.py", "S2/tests/test_size.py"])
        self.assertEqual(self.written(), ["code.patch", "parts.json", "tests.patch"])
        self.assertPickSolvedByHand("merge-1/" + DEBT)
        self.assertEqual(self.one("code", "S2/" + DEBT), ([CLOSE_BRANCH], [CLOSE]))

    def test_the_second_merge_keeps_its_number_since_the_first(self):
        """Scenario: A merge with a conflict solved by hand
        Fails when: two merges with a hand edit share one part or one number, or with `--since` the first of them the cut shows that merge again or names the second `merge-1`
        """
        self.slice_1()
        first = self.conflict_in_pick()
        self.slice_2()
        self.on_main({OTHER: "OTHER = False\n"})
        self.merge_main(hand={"src/size.py": "LIMIT = 20\n"})
        self.cut()
        self.assertEqual(self.prefixes(), ["S1", "merge-1", "S2", "merge-2"])
        self.assertPickSolvedByHand("merge-1/" + DEBT)
        self.assertEqual(self.one("code", "merge-2/src/size.py"), (["LIMIT = 20"], ["LIMIT = 10"]))
        self.cut(since=first)
        self.assertEqual(self.prefixes(), ["S2", "merge-2"])
        self.assertEqual(self.paths("code"), ["S2/src/size.py", "merge-2/src/size.py"])

    def test_a_hand_edit_of_the_change_folder_alone_makes_no_part(self):
        """Scenario: A merge with a conflict solved by hand
        Fails when: a merge in which only a file of the change folder was changed by hand makes a part or takes the number 1, or that edit is missing from the diff of the change folder
        """
        self.slice_1()
        self.on_main({"first.py": "FIRST = True\n"})
        self.merge_main(hand={TASKS: self.read(TASKS) + "- [ ] 3.1 Show the size\n"})
        self.conflict_in_pick()
        self.cut()
        self.assertEqual(self.prefixes(), ["S1", "merge-1"])
        self.assertEqual(self.paths("code"), ["S1/" + DEBT, "merge-1/" + DEBT, TASKS])
        self.assertEqual(self.one("code", TASKS), (["- [ ] 3.1 Show the size"], []))


class ACommitWithNoTrailer(MergeCase):

    def test_a_commit_after_s2_stands_under_s2(self):
        """Scenario: A commit with no trailer
        Fails when: the commit after S2 that changes `skills/debt/debt.py` is in no patch, stands in the test or the docs patch or under another prefix than `S2/`, or `to` of S2 is not that commit

        A guard: S1 built this behaviour.
        """
        self.slice_1()
        self.slice_2()
        last = self.commit_code(DEBT, self.swapped((COUNT, COUNT_BRANCH)))
        self.cut()
        self.assertEqual(self.prefixes(), ["S1", "S2"])
        self.assertEqual(self.paths("code"), ["S1/" + DEBT, "S2/" + DEBT, "S2/src/size.py"])
        self.assertEqual(self.one("code", "S2/" + DEBT), ([COUNT_BRANCH], [COUNT]))
        self.assertCommit(self.parts()[1]["to"], last, "`to` of S2")

    def test_a_commit_joins_the_part_before_it_at_each_place(self):
        """Scenario: A commit with no trailer
        Fails when: a commit with no trailer after S1, after S2 or after the docs pass is missing from the patches or joins another part than the one before it

        A guard: S1 and S2 built this behaviour.
        """
        self.slice_1()
        self.commit_code("src/after_s1.py", "AFTER = 1\n")
        self.slice_2()
        self.commit_code("src/after_s2.py", "AFTER = 2\n")
        self.docs_pass({README: "It removes a file too.\n"})
        self.commit_code("src/after_docs.py", "AFTER = 3\n")
        self.cut()
        self.assertEqual([path for path in self.paths("code") if not path.startswith("openspec/")],
                         ["S1/" + DEBT, "S1/src/after_s1.py", "S2/src/after_s2.py",
                          "S2/src/size.py", "docs-pass/src/after_docs.py"])

    def test_a_commit_after_a_clean_merge_shows_its_own_change_alone(self):
        """Scenario: A commit with no trailer
        Fails when: a clean merge between S2 and the commit keeps the commit out of S2, or the diff of S2 shows the line that the merge brought into the file that both changed
        """
        self.slice_1()
        self.commit_tests("S2", "tests/test_count.py", "print('count')\n")
        self.commit_code(DEBT, self.swapped((COUNT, COUNT_BRANCH)))
        self.main_changes((SHOW, SHOW_MAIN))
        self.merge_main()
        self.commit_code(DEBT, self.swapped((CLOSE, CLOSE_BRANCH)))
        self.cut()
        self.assertEqual(self.prefixes(), ["S1", "S2"])
        self.assertEqual(self.paths("code"), ["S1/" + DEBT, "S2/" + DEBT])
        self.assertEqual(self.one("code", "S2/" + DEBT),
                         ([COUNT_BRANCH, CLOSE_BRANCH], [COUNT, CLOSE]))


# ---------------------------------------------------------------------------
# guided-review-form: The ship tool cuts a built change into its review patches (nothing to review)
# ---------------------------------------------------------------------------


class NothingToReview(FinishedCase):

    def test_since_the_head_there_is_nothing_to_review(self):
        """Scenario: Nothing to review
        Fails when: with `--since` the head, the tool writes a patch or `parts.json`, prints a line `review:`, or exits 0 or 2
        """
        self.assertNothingToReview(self.review(since=self.done))

    def test_a_commit_of_the_gate_record_alone_leaves_nothing_to_review(self):
        """Scenario: Only the gate record changed
        Fails when: the commit that records a verdict in `gates.json` of the change counts as something to review, so a patch is written or the exit is 0
        """
        self.write(GATES, '{"result": {"outcome": "reviewed"}}\n')
        self.commit("docs(openspec): record the result gate of upload")
        self.assertNothingToReview(self.review(since=self.done))

    def test_another_file_of_the_change_folder_is_something_to_review(self):
        """Scenario: Only the gate record changed
        Fails when: the tool leaves out more than `gates.json` of the change, so a commit that changes the gate record and the tasks counts as nothing to review
        """
        self.write(GATES, '{"result": {"outcome": "reviewed"}}\n')
        self.append(TASKS, "- [ ] 3.1 Show the size\n")
        self.commit("docs(openspec): add a task of upload")
        done = self.cut(since=self.done)
        self.assertEqual(lines(done.stdout), ["review: code 1 files"])
        self.assertEqual(self.patch("code"), [(TASKS, ["- [ ] 3.1 Show the size"], [])])


# ---------------------------------------------------------------------------
# guided-review-form: The ship tool cuts a built change into its review patches (refusals)
# ---------------------------------------------------------------------------


class ASinceThatIsNoAncestor(FinishedCase):

    def test_a_commit_that_the_head_does_not_hold_is_refused(self):
        """Scenario: A since that is no ancestor
        Fails when: the tool cuts since a commit of `main` that the branch does not hold, a commit that was taken off the branch, or a hash that names no commit, exits 0 or 1, refuses with a line that does not name `--since`, or writes a file; or it refuses the parent of the head, which is an ancestor
        """
        taken = self.tmp / "taken"
        taken.mkdir()
        self.cut(since=self.git("rev-parse", "HEAD^").strip(), out=taken)
        self.append(SOURCE, "# taken off\n")
        dropped = self.commit("feat(upload): a commit that is taken off")
        self.git("reset", "-q", "--hard", self.done)
        for what, since in (("main", self.base_tip), ("off the branch", dropped),
                            ("no commit", "1234567" * 5 + "12345")):
            with self.subTest(what=what):
                self.assertRefusedAndWroteNothing("--since", since=since)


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

    def test_a_since_that_starts_with_a_dash_is_refused_and_reaches_no_git(self):
        """Scenario: A since that is no ancestor
        Fails when: `--since=--output=x` is taken, is refused with a line that does not name `--since`, reaches git, which would write the file `x`, or a file is written
        """
        before = self.everything()
        rest = ("--base", BASE, "--change", CHANGE, "--out", str(self.out))
        done, calls = self.ship_logged("review", "--since=" + DASH_VALUE, *rest)
        self.assertRefusedOver(done, "--since")
        self.assertEqual([call for call in calls if DASH_VALUE in call], [])
        self.assertEqual(self.written(), [])
        self.assertEqual(self.everything(), before)
        # The refusal is of the value and not of the option: a commit of the branch is taken.
        done = self.ship("review", "--since=" + self.s2_tests, *rest)
        self.assertEqual(done.returncode, 0, msg=done.stdout + done.stderr)

    def test_a_base_with_a_dash_inside_its_name_is_taken(self):
        """Scenario: A base that starts with a dash
        Fails when: the tool refuses each value that holds a dash, so the default branch `release-1` is refused
        """
        self.git("branch", "release-1", BASE)
        done = self.ship("review", "--base", "release-1", "--change", CHANGE, "--out",
                         str(self.out))
        self.assertEqual(done.returncode, 0, msg=done.stdout + done.stderr)
        self.assertEqual(self.paths("tests"), ["S1/tests/test_upload.py", "S2/tests/test_size.py"])


# ---------------------------------------------------------------------------
# guided-review-form: The review cut works with no test-file patterns in the config
# ---------------------------------------------------------------------------


class PatternsOnTheCommandLine(ReviewCase):
    """A repo whose `i2c.yaml` states no `repo.commands.test_files`."""

    def setUp(self):
        super().setUp()
        self.name_test_files()
        self.commit("chore: state no test files")

    def test_each_file_that_matches_one_of_two_patterns_goes_to_the_test_patch(self):
        """Scenario: A repo with no patterns in its config
        Fails when: the tool refuses the option, reads only the first or the last of two, matches `test_*.py` at the root alone or against a folder name, does not match `**/*_test.go` at the root, or takes a file just outside a pattern for a test
        """
        for rel in ("test_root.py", "src/a/b/test_deep.py", "disk_test.go", "lib/a/b/disk_test.go",
                    # Just outside `test_*.py`, then just outside `**/*_test.go`.
                    "src/my_test_a.py", "src/test_a.pyi", "src/test.py", "test_data/helper.py",
                    "lib/disktest.go", "lib/disk_test.go.txt", "lib/a_test.go/disk.go"):
            self.write(rel, "one line\n")
        self.commit_slice("test(upload): cover slice S1", "Tests-For: S1")
        done = self.cut(test_files=PY_AND_GO)
        self.assertEqual(self.paths("tests"), ["S1/disk_test.go", "S1/lib/a/b/disk_test.go",
                                               "S1/src/a/b/test_deep.py", "S1/test_root.py"])
        self.assertEqual(self.paths("code"),
                         ["S1/lib/a_test.go/disk.go", "S1/lib/disk_test.go.txt",
                          "S1/lib/disktest.go", "S1/src/my_test_a.py", "S1/src/test.py",
                          "S1/src/test_a.pyi", "S1/test_data/helper.py"])
        self.assertEqual(lines(done.stdout), ["review: code 7 files", "review: tests 4 files"])

    def test_one_pattern_with_a_slash_matches_from_the_root_and_stops_at_a_slash(self):
        """Scenario: A repo with no patterns in its config
        Fails when: the tool needs more than one `--test-files`, matches `tests/test_*.py` one folder deeper or in another folder, or lets its `*` cross a slash
        """
        for rel in ("tests/test_remove.py", "tests/unit/test_remove.py",
                    "tests/test_data/remove.py", "src/tests/test_remove.py",
                    "src/test_remove.py"):
            self.write(rel, "one line\n")
        self.commit_slice("test(upload): cover slice S1", "Tests-For: S1")
        self.cut(test_files=("tests/test_*.py",))
        self.assertEqual(self.paths("tests"), ["S1/tests/test_remove.py"])
        self.assertEqual(self.paths("code"), ["S1/src/test_remove.py",
                                              "S1/src/tests/test_remove.py",
                                              "S1/tests/test_data/remove.py",
                                              "S1/tests/unit/test_remove.py"])

    def test_a_config_with_no_commands_at_all_takes_the_option(self):
        """Scenario: A repo with no patterns in its config
        Fails when: the tool takes the option only where `i2c.yaml` holds the block `repo.commands`, so a repo that states no command at all is refused
        """
        self.commit_tests("S1", "src/test_remove.py", "print('remove')\n")
        self.write("i2c.yaml", "version: 5\n")
        self.cut(test_files=PY_AND_GO)
        self.assertEqual(self.paths("tests"), ["S1/src/test_remove.py"])


class TheSameCutWithTheKeyAndTheOption(FinishedCase):

    def test_the_files_of_the_cut_are_the_same(self):
        """Scenario: A repo with no patterns in its config
        Fails when: a patch, `parts.json` or a printed line differs between the two patterns under the key and the same two on the command line, in the whole cut or with `--since`
        """
        self.commit_tests("verify", "lib/disk_test.go", "package lib\n")
        for since in (None, self.s1_code):
            with self.subTest(since=since):
                self.name_test_files(*PY_AND_GO)
                by_key = self.cut(since=since)
                files = self.held()
                self.assertEqual(sorted(files),
                                 ["code.patch", "docs.patch", "parts.json", "tests.patch"])
                self.name_test_files()
                by_option = self.cut(since=since, test_files=PY_AND_GO)
                self.assertEqual(self.held(), files)
                self.assertEqual(by_option.stdout, by_key.stdout)

    def test_the_option_sorts_the_files_of_a_later_cut(self):
        """Scenario: A repo with no patterns in its config
        Fails when: with `--since` the option is refused or not read, so the test of the second fix round stands in the code patch, or the cut shows a file from before that commit
        """
        self.fix_round(2, tests={"tests/test_size.py": "import size\nsize.limit()\nsize.zero()\n"},
                       code={"src/size.py": "def limit():\n    return 20\n"})
        self.name_test_files()
        self.cut(since=self.done, test_files=PY_AND_GO)
        self.assertEqual(self.paths("tests"), ["fix-2/tests/test_size.py"])
        self.assertEqual([path for path in self.paths("code") if not path.startswith("openspec/")],
                         ["fix-2/src/size.py"])


class PatternsInBothPlaces(BuiltCase):

    def test_the_option_is_refused_where_the_key_is_stated_and_taken_where_it_is_not(self):
        """Scenario: Patterns in the config and on the command line
        Fails when: the tool cuts with the patterns of the key, of the option or of both, when both are given, the same pattern or another, or writes a file; or it refuses the same call once the key is gone, so the refusal is not of the two together
        """
        for patterns in (("tests/test_*.py",), PY_AND_GO):
            with self.subTest(patterns=patterns):
                self.name_test_files("tests/test_*.py")
                self.assertRefusedAndWroteNothing("ship:", test_files=patterns)
                self.name_test_files()
                self.cut(test_files=patterns)
                self.assertEqual(self.paths("tests"),
                                 ["S1/tests/test_upload.py", "S2/tests/test_size.py"])
                for path in self.out.iterdir():
                    path.unlink()

    def test_the_refusal_leaves_the_files_of_an_earlier_cut(self):
        """Scenario: Patterns in the config and on the command line
        Fails when: a call with `--test-files`, in a repo whose `i2c.yaml` states the key, removes, empties or rewrites the patches or the `parts.json` of the earlier cut before it is refused
        """
        self.name_test_files()
        self.cut(test_files=PY_AND_GO)
        files = self.held()
        self.name_test_files("tests/test_*.py")
        self.assertRefused(self.review(test_files=PY_AND_GO))
        self.assertEqual(self.held(), files)


class NoPatternsAtAll(BuiltCase):

    def setUp(self):
        super().setUp()
        self.name_test_files()

    def test_the_refusal_names_the_key_and_the_option(self):
        """Scenario: No patterns at all
        Fails when: with no key and no option the tool cuts, with patterns of its own or with every file as code, or refuses with a line that lacks the key or the option, in the whole cut or with `--since`, or writes a file
        """
        for since in (None, self.s1_code):
            for word in ("repo.commands.test_files", "--test-files"):
                with self.subTest(since=since, word=word):
                    self.assertRefusedAndWroteNothing(word, since=since)

    def test_the_refusal_leaves_the_files_of_an_earlier_cut(self):
        """Scenario: No patterns at all
        Fails when: a call without `--test-files`, in a repo whose `i2c.yaml` does not state the key, removes, empties or rewrites the patches or the `parts.json` of the earlier cut before it is refused
        """
        self.cut(test_files=PY_AND_GO)
        files = self.held()
        self.assertRefused(self.review())
        self.assertEqual(self.held(), files)


# ---------------------------------------------------------------------------
# ship-phase: The ship tool answers by its exit code
# ---------------------------------------------------------------------------


class ACutBesideChangesOfTheOwner(MergeCase):
    """A build with a conflict solved by hand between its slices, for which the tool makes a merge
    of its own. Beside it stand changes that the owner did not commit: one in the stash, one in the
    index, one in the working tree alone and one file that git does not track."""

    def setUp(self):
        super().setUp()
        self.slice_1()
        self.conflict_in_pick()
        self.slice_2()
        self.append(README, "Kept in the stash.\n")
        self.git("stash", "push", "-q", "-m", "kept by the owner")
        self.append(GUIDE, "In the index.\n")
        self.git("add", GUIDE)
        self.append(DEBT, "# In the working tree alone.\n")
        self.write("notes.txt", "A note of the owner, not tracked.\n")

    def state(self):
        """What the cut must leave as it was. The object store, to which it adds, is not read."""
        return {"the working tree": self.everything(),
                "git status": self.status(),
                "the index": self.git("ls-files", "--stage"),
                "the head": (self.head(), self.git("rev-parse", "--symbolic-full-name", "HEAD")),
                "the branches, the stash and the other refs": self.git(
                    "for-each-ref", "--format=%(refname) %(objectname)")}

    def test_the_cut_writes_its_patches_and_leaves_the_repo_as_it_was(self):
        """Scenario: The review cut writes only outside the repo
        Fails when: the cut writes a file into the repo, stages, stashes or commits a change of the owner, moves the head or a branch, or leaves a merge in the working tree, or the patches do not stand in the folder `--out`
        """
        before = self.state()
        self.assertEqual(len(before["git status"]), 3, before["git status"])
        self.assertIn("refs/stash", before["the branches, the stash and the other refs"])
        self.cut()
        after = self.state()
        for what, value in before.items():
            with self.subTest(what=what):
                self.assertEqual(after[what], value, "the cut changed %s" % what)
        self.assertEqual(self.written(), ["code.patch", "parts.json", "tests.patch"])
        self.assertIn("merge-1/" + DEBT, self.paths("code"))


if __name__ == "__main__":
    unittest.main()
