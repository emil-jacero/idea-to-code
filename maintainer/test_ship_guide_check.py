"""Tests of the guide check of the ship tool, slice S4 of guided-review: the command `guide-check`
on the placement of the files, the notes and the chapters of a guide.

Seam: the command line of `skills/slice-build/ship.py`, run as a process with a patch, a guide and
a message in a temporary folder (design.md, seam map, row The guide check). The file system is
real. The tool runs from that folder, which is no git repo.

Expected values come from the guided-review-form delta spec of the change (The ship tool checks a
guide before it is sent; The guide check finds a file out of place) and the block The guide check
of the interface sheet of design.md:

- `guide-check --patch <file> --guide <file> --body <file> --kind code|tests|docs|plan --thread
  <name>` prints one line `guide: <fault>` per fault, and exits 1 on a fault and 0 with none.
- A fault of this slice: a file of the patch that stands in no chapter or in two, or that the guide
  lists as unplaced; a placed file that the patch lacks; a note outside one hunk of its file; more
  than ten chapters.
- A file that cannot be read, or a guide that is no JSON: exit 2, one line on standard error that
  starts with `ship:`, nothing on standard output.

The keys of a guide are those of the schema of Plannotator (`get_guide_brief`): `title`, `intent`,
`overview.text`, `unplacedFiles`, and `sections`, the chapters, each with `title`, `overview`,
`diffs` (each with `file`, `summary` and `notes`) and `diagram`. A note holds `lineStart`,
`lineEnd`, `text` and `side`, `new` or `old`; with no `side` its lines are those of the new side.

The contract that these tests read beyond the interface sheet (the code writer follows it):

- Faults go to standard output, and standard error stays empty.
- A file out of place is one fault, whether the guide leaves it out, lists it as unplaced, or both.
  A file that stands twice in one chapter is placed twice.
- A path of a guide is that of the patch, copied exactly, with the prefix of its part.
- A file of the patch counts whatever its diff holds: a new, a deleted, an empty and a binary file,
  and a file of which only the mode changed.
- The line of a note names its file, its first and its last line. The line of the chapters names
  their count in digits.
- The line of a refusal names the file that was refused, by its path or its name.
- The content of a patch may hold bytes that are no UTF-8, as `git diff` prints them.

The fixture follows the whole form of a guided review (title, intent, headings and words of the
overview, Legend, first line and item of the message), so a guide with no fault stays one when the
check learns the writing rules. `guide_of`, `overview_of`, `chapter` and `message_of` each take the
one piece that a test changes.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import json
import re
import unittest

from maintainer.test_ship_tool import ShipCase, lines

THREAD = "Debt Skill"
CHANGE = "debt-skill"
KINDS = ("code", "tests", "docs", "plan")

SKILL = "S1/skills/debt/SKILL.md"
TOOL = "S1/skills/debt/debt.py"
LIMIT = "S2/skills/debt/limit.txt"
TASKS = "openspec/changes/debt-skill/tasks.md"

# The hunks of SKILL hold the lines 10-15 and 40-46 on the old side, and 10-17 and 42-47 on the new
# side. TOOL is a new file of five lines, and LIMIT a file of one line, whose header has no count.
PATCH = """\
diff --git a/S1/skills/debt/SKILL.md b/S1/skills/debt/SKILL.md
index 1111111..2222222 100644
--- a/S1/skills/debt/SKILL.md
+++ b/S1/skills/debt/SKILL.md
@@ -10,6 +10,8 @@ description: Work on the debt log
 ## Pick an entry
 
 Read the log first.
+Show the entries to the owner.
+Ask which one to take.
 Take one entry.
 
 ## Close an entry
@@ -40,7 +42,6 @@ Read the log first.
 ## Tidy the log
 
 Read each open entry.
-Close it at once.
-Say what was closed.
+Ask the owner before you close it.
 
 The log keeps each closed entry.
diff --git a/S1/skills/debt/debt.py b/S1/skills/debt/debt.py
new file mode 100644
index 0000000..3333333
--- /dev/null
+++ b/S1/skills/debt/debt.py
@@ -0,0 +1,5 @@
+def pick(entries):
+    return [entry for entry in entries if entry.open]
+
+def close(entry):
+    entry.open = False
diff --git a/S2/skills/debt/limit.txt b/S2/skills/debt/limit.txt
index 4444444..5555555 100644
--- a/S2/skills/debt/limit.txt
+++ b/S2/skills/debt/limit.txt
@@ -1 +1 @@
-10
+20
diff --git a/openspec/changes/debt-skill/tasks.md b/openspec/changes/debt-skill/tasks.md
index 6666666..7777777 100644
--- a/openspec/changes/debt-skill/tasks.md
+++ b/openspec/changes/debt-skill/tasks.md
@@ -1,3 +1,3 @@
 # Tasks
 
-- [ ] 1.1 Pick an entry
+- [x] 1.1 Pick an entry
"""

# One more file for the patch, in each form that `git diff` gives a file: name -> (path, its diff).
FORMS = {
    "a deleted file": ("S2/skills/debt/old.md", """\
diff --git a/S2/skills/debt/old.md b/S2/skills/debt/old.md
deleted file mode 100644
index 8888888..0000000
--- a/S2/skills/debt/old.md
+++ /dev/null
@@ -1,3 +0,0 @@
-# Old
-
-Nobody reads this.
"""),
    "a new empty file": ("S2/skills/debt/empty.py", """\
diff --git a/S2/skills/debt/empty.py b/S2/skills/debt/empty.py
new file mode 100644
index 0000000..e69de29
"""),
    "a changed mode": ("S2/skills/debt/run.sh", """\
diff --git a/S2/skills/debt/run.sh b/S2/skills/debt/run.sh
old mode 100644
new mode 100755
"""),
    "a binary file": ("S2/skills/debt/map.png", """\
diff --git a/S2/skills/debt/map.png b/S2/skills/debt/map.png
index 9999999..aaaaaaa 100644
Binary files a/S2/skills/debt/map.png and b/S2/skills/debt/map.png differ
"""),
    # git ends the two lines of a name with a space in a tab.
    "a name with a space": ("S2/skills/debt/how to.md", """\
diff --git a/S2/skills/debt/how to.md b/S2/skills/debt/how to.md
index bbbbbbb..ccccccc 100644
--- a/S2/skills/debt/how to.md\t
+++ b/S2/skills/debt/how to.md\t
@@ -1 +1 @@
-Pick one.
+Pick two.
"""),
}
DELETED, DELETED_DIFF = FORMS["a deleted file"]

# A removed line `-- a/...` and an added line `++ b/...`, which a patch shows as `---` and `+++`.
LOOKALIKE = """\
diff --git a/S2/skills/debt/query.sql b/S2/skills/debt/query.sql
index ddddddd..eeeeeee 100644
--- a/S2/skills/debt/query.sql
+++ b/S2/skills/debt/query.sql
@@ -1,2 +1,2 @@
 select 1;
--- a/S2/skills/debt/before.sql
+++ b/S2/skills/debt/after.sql
"""

# The four sections of the overview of a code review, about 270 words with their headings.
SECTIONS = (
    ("Where the risk is", """\
- **An entry that is lost.** A tidy could close an entry that the owner still wants. The code is in
  the chapter "S1, the skill and its tool". No test proves it, because the question to the owner is
  skill text.
- **A pick of a closed entry.** The function `pick` could show an entry that is closed already. The
  code is in the same chapter. Its proof is the chapter "The pick of an entry" of the test review.

> [!WARNING]
> No test proves that a tidy asks the owner first. Read the chapter "S1, the skill and its tool"
> slowly."""),
    ("What differs from the plan", """\
- The plan showed ten entries at once. The owner asked for more during the build, so the limit is
  now twenty.
- The plan had no word on a closed entry. The log keeps it, so that a later session can read why it
  was closed."""),
    ("What is open", """\
- One lead stands in the debt log: the skill text and the tool both say what an open entry is, so
  the two can drift apart. Nothing in this change rests on it.
- The limit is a plain file. A project cannot set a limit of its own yet, and nobody asked for
  one."""),
    ("The chapters", """\
- "S1, the skill and its tool" adds eight lines. It holds the pick of an entry, the close of an
  entry and the question before a tidy.
- "S2, the limit of a pick" adds one line. It is short, and it only raises the limit.

You can stop here. What follows is the plan and the records of the build.

- "The plan" adds one line. It ticks the task that the first slice finished."""),
)

SHORT_OVERVIEW = """\
This review shows how an entry of the debt log is picked and closed. Read the chapter "S1, the skill
and its tool" first.

- "S1, the skill and its tool" holds the pick and the close.
- "S2, the limit of a pick" raises the limit.
- "The plan" ticks one task."""

CHAPTER_TEXT = """\
The session shows the open entries, and the owner picks one of them.

**How to read the map below**

- **New:** `pick` is a box of this part.
- **No mark:** the log is as it was."""

MAP = """\
flowchart LR
  log["debt log"] --> pick["pick [NEW]"]
  legend["Legend: [NEW] is added by this part"]
  style pick fill:#123d1f,stroke:#4ade80,color:#ffffff"""

TITLES = {"code": "pick and close a debt entry, code", "tests": "pick and close a debt entry, tests",
          "docs": "pick and close a debt entry, documentation", "plan": "pick and close a debt entry"}
# The first line of the message in bold, and what the first line of its item names, by the kind.
BOLD = {"code": "The Code review", "tests": "The Tests review", "docs": "The Docs review",
        "plan": "The Plan review"}
VERDICT = {"code": "the code review of", "tests": "the test review of",
           "docs": "the docs review of", "plan": "the plan of"}


def overview_of(sections=SECTIONS):
    return "\n\n".join("## %s\n\n%s" % section for section in sections)


def note(start, end, side=None):
    made = {"lineStart": start, "lineEnd": end, "text": "The owner asked for this line."}
    return made if side is None else dict(made, side=side)


def placed(path, *notes):
    """The entry of a file in a chapter, with its notes."""
    entry = {"file": path, "summary": "Changes how an entry is picked."}
    return dict(entry, notes=list(notes)) if notes else entry


def chapter(title, *diffs, text=CHAPTER_TEXT, diagram=MAP):
    """A chapter with its files, each a path or what `placed` gives."""
    return {"title": title, "overview": text,
            "diffs": [placed(d) if isinstance(d, str) else d for d in diffs],
            "diagram": {"kind": "mermaid", "source": diagram}}


def chapters_of(skill=SKILL, tool=TOOL, limit=LIMIT, tasks=TASKS):
    """The three chapters of the patch; each file can be given with its notes or another path."""
    return [chapter("S1, the skill and its tool (critical: lost data)", skill, tool),
            chapter("S2, the limit of a pick", limit),
            chapter("The plan", tasks)]


def guide_of(kind="code", chapters=None, unplaced=(), **given):
    """A guide that follows the form; `given` replaces a key of it."""
    guide = {"title": "%s: %s" % (THREAD, TITLES[kind]),
             "intent": "Pick and close an entry of the debt log.",
             "overview": {"text": overview_of() if kind == "code" else SHORT_OVERVIEW},
             "sections": chapters_of() if chapters is None else chapters,
             "unplacedFiles": list(unplaced)}
    return dict(guide, **given)


def message_of(kind="code", first=None, item=None):
    """The message beside a review; `first` replaces its first line, `item` its action item."""
    if first is None:
        first = "**%s: the first review of the change `%s`.**" % (BOLD[kind], CHANGE)
    if item is None:
        item = """\
:::action
Give your verdict on %s %s
The review shows what was made. The run goes on when the verdict arrives. I close this item then.

Stopped: the run waits at the gate
Watching: your verdict on the review; I close this item when it arrives
:::""" % (VERDICT[kind], CHANGE)
    return "%s\n\nVerify ran one pass and left no finding open.\n\n%s\n" % (first, item)


def names_path(line, path):
    """The line names `path` whole: not as the end or the start of a longer path."""
    return re.search(r"(?<![\w./-])%s(?![\w/-])" % re.escape(path), line) is not None


def names_number(line, number):
    return re.search(r"(?<!\d)%d(?!\d)" % number, line) is not None


class GuideCase(ShipCase):
    """ShipCase with the folder `review`, beside the repo and in no repo, which holds `review.patch`,
    `guide.json` and `message.md` of one review."""

    def setUp(self):
        super().setUp()
        self.folder = self.tmp / "review"
        self.folder.mkdir()
        self.patch_file = self.folder / "review.patch"
        self.guide_file = self.folder / "guide.json"
        self.message_file = self.folder / "message.md"

    def lay(self, guide=None, patch=PATCH, kind="code", message=None):
        """Write the three files; with no `guide` and no `message`, those with no fault."""
        self.patch_file.write_bytes(patch if isinstance(patch, bytes) else patch.encode("utf-8"))
        self.guide_file.write_text(json.dumps(guide_of(kind) if guide is None else guide, indent=2),
                                   encoding="utf-8")
        self.message_file.write_text(message_of(kind) if message is None else message,
                                     encoding="utf-8")

    def run_check(self, *extra, kind="code"):
        return self.ship("guide-check", "--patch", str(self.patch_file), "--guide",
                         str(self.guide_file), "--body", str(self.message_file), "--kind", kind,
                         "--thread", THREAD, *extra, cwd=self.folder)

    def check(self, guide=None, patch=PATCH, kind="code"):
        self.lay(guide, patch, kind)
        return self.run_check(kind=kind)

    def assertNoFault(self, done):
        """Exit 0 and no output."""
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""))

    def assertFaults(self, done, count=1):
        """Exit 1, `count` lines on standard output that each start with `guide: `, and nothing on
        standard error; returns the lines."""
        self.assertEqual(done.returncode, 1, msg=done.stdout + done.stderr)
        self.assertEqual(done.stderr, "")
        found = lines(done.stdout)
        self.assertEqual(len(found), count, msg=done.stdout)
        for line in found:
            self.assertRegex(line, r"^guide: \S")
        return found

    def assertNamesFile(self, done, path):
        """One fault, whose line names `path`."""
        line = self.assertFaults(done)[0]
        self.assertTrue(names_path(line, path), "the line does not name %s: %s" % (path, line))

    def assertRefusedFile(self, done, path):
        """A refusal whose one line names the file."""
        self.assertRefused(done)
        self.assertIn(path.name, done.stderr)


# ---------------------------------------------------------------------------
# guided-review-form: The ship tool checks a guide before it is sent
# ---------------------------------------------------------------------------


class AGuideWithNoFault(GuideCase):

    def test_a_guide_that_places_each_file_once_passes_at_each_kind(self):
        """Scenario: A guide with no fault
        Fails when: the check prints a line, exits with another code than 0, or refuses one of the four kinds, on a guide that places each file once with each note inside a hunk

        Done when of S4, the guide with no fault.
        """
        chapters = chapters_of(skill=placed(SKILL, note(13, 14), note(43, 45, "old")),
                               tool=placed(TOOL, note(1, 2)))
        for kind in KINDS:
            with self.subTest(kind=kind):
                self.assertNoFault(self.check(guide_of(kind, chapters), kind=kind))

    def test_a_file_in_each_form_of_a_diff_is_a_file_of_the_patch(self):
        """Scenario: A guide with no fault
        Fails when: the check does not see a deleted, an empty or a binary file, a file of which only the mode changed, or a name with a space, so it says that the patch lacks a file that the patch holds
        """
        for form, (path, diff) in FORMS.items():
            with self.subTest(form=form):
                chapters = chapters_of() + [chapter("The rest", path)]
                self.assertNoFault(self.check(guide_of(chapters=chapters), PATCH + diff))

    def test_a_line_of_a_hunk_that_looks_like_a_header_names_no_file(self):
        """Scenario: A guide with no fault
        Fails when: the check takes a removed line `-- a/...` or an added line `++ b/...` for the header of a file, so it asks for a file that the patch does not change
        """
        chapters = chapters_of() + [chapter("The rest", "S2/skills/debt/query.sql")]
        self.assertNoFault(self.check(guide_of(chapters=chapters), PATCH + LOOKALIKE))

    def test_a_patch_with_bytes_that_are_no_utf_8_is_read(self):
        """Scenario: A guide with no fault
        Fails when: the check refuses or breaks on a patch whose content holds a byte that is no UTF-8, as the diff of a file in another encoding does
        """
        patch = PATCH.encode("utf-8").replace(b"+20\n", b"+20 \xfc\n")
        self.assertIn(b"\xfc", patch)
        self.assertNoFault(self.check(patch=patch))


class AGuideThatIsNoJson(GuideCase):

    def test_a_guide_file_with_no_json_is_refused(self):
        """Scenario: A guide that is no JSON
        Fails when: the check exits 0 or 1, prints a traceback or a fault, or does not name the guide file, on a guide of prose, an empty file, a JSON text that is cut off or a text that is no UTF-8
        """
        self.lay()
        whole = self.guide_file.read_bytes()
        for name, data in (("prose", b"The guide of the debt skill.\n"), ("empty", b""),
                           ("cut off", whole[:len(whole) // 2]),
                           ("no UTF-8", b'{"title": "\xe9"}\n')):
            with self.subTest(guide=name):
                self.guide_file.write_bytes(data)
                self.assertRefusedFile(self.run_check(), self.guide_file)


class AFileThatCannotBeRead(GuideCase):

    def test_a_patch_that_does_not_exist_is_refused(self):
        """Scenario: A patch that cannot be read
        Fails when: the check takes a missing patch for an empty one and prints faults, prints a traceback, or does not name the patch file
        """
        self.lay()
        self.patch_file.unlink()
        self.assertRefusedFile(self.run_check(), self.patch_file)

    def test_a_patch_that_is_a_folder_is_refused(self):
        """Scenario: A patch that cannot be read
        Fails when: the check knows only a missing file, so another failure to read the patch ends in a traceback
        """
        self.lay()
        self.patch_file.unlink()
        self.patch_file.mkdir()
        self.assertRefusedFile(self.run_check(), self.patch_file)

    def test_a_missing_guide_and_a_missing_message_are_refused(self):
        """Scenario: A patch that cannot be read
        Fails when: only the patch is looked at, so a guide or a message that does not exist ends in a traceback, in a fault or in a pass
        """
        for path in (self.guide_file, self.message_file):
            with self.subTest(file=path.name):
                self.lay()
                path.unlink()
                self.assertRefusedFile(self.run_check(), path)


# ---------------------------------------------------------------------------
# guided-review-form: The guide check finds a file out of place
# ---------------------------------------------------------------------------


class AFilePlacedTwice(GuideCase):

    def test_a_file_in_two_chapters_is_named_at_each_kind(self):
        """Scenario: A file placed twice
        Fails when: a file that stands in two chapters gives no line, a line that does not name it, or exit 0, at one of the four kinds

        Done when of S4, the file that stands twice.
        """
        chapters = chapters_of()
        chapters[1]["diffs"].append(placed(SKILL))
        for kind in KINDS:
            with self.subTest(kind=kind):
                self.assertNamesFile(self.check(guide_of(kind, chapters), kind=kind), SKILL)

    def test_a_file_twice_in_one_chapter_is_named(self):
        """Scenario: A file placed twice
        Fails when: the check counts the chapters of a file and not its places, so a file that stands twice in one chapter passes
        """
        chapters = chapters_of()
        chapters[0]["diffs"].append(placed(SKILL))
        self.assertNamesFile(self.check(guide_of(chapters=chapters)), SKILL)

    def test_the_same_file_under_two_prefixes_is_two_files(self):
        """Scenario: A file placed twice
        Fails when: the check drops the prefix of the part, so a file that S1 and S2 both changed counts as placed twice
        """
        again = PATCH + PATCH[:PATCH.index("diff --git a/S1/skills/debt/debt.py")].replace(
            "/S1/", "/S2/")
        chapters = chapters_of()
        chapters[1]["diffs"].append(placed("S2/skills/debt/SKILL.md"))
        self.assertNoFault(self.check(guide_of(chapters=chapters), again))

    def test_each_fault_has_its_own_line(self):
        """Scenario: A file placed twice
        Fails when: the check stops at the first fault or joins faults in one line, so a guide with a file placed twice, a file in no chapter and a note outside its hunk does not print three lines
        """
        chapters = chapters_of(tool=placed(TOOL, note(6, 6)))
        chapters[1] = chapter("S2, the limit of a pick", SKILL)
        found = self.assertFaults(self.check(guide_of(chapters=chapters)), 3)
        for path in (SKILL, LIMIT, TOOL):
            self.assertEqual(len([line for line in found if names_path(line, path)]), 1,
                             "not one line for %s: %s" % (path, found))


class AFilePlacedInNoChapter(GuideCase):

    def test_a_file_that_the_guide_leaves_out_is_named(self):
        """Scenario: A file placed in no chapter
        Fails when: a file of the patch that no chapter and no list of the guide holds gives no line that names it
        """
        chapters = chapters_of()[:2]
        self.assertNamesFile(self.check(guide_of(chapters=chapters)), TASKS)

    def test_a_file_that_the_guide_lists_as_unplaced_is_named(self):
        """Scenario: A file placed in no chapter
        Fails when: the list `unplacedFiles` excuses a file that no chapter holds, as Plannotator lets it
        """
        guide = guide_of(chapters=chapters_of()[:2], unplaced=[TASKS])
        self.assertNamesFile(self.check(guide), TASKS)

    def test_a_file_in_a_chapter_that_the_guide_also_lists_as_unplaced_is_named(self):
        """Scenario: A file placed in no chapter
        Fails when: the check does not read `unplacedFiles` once a chapter holds the file, so a guide that places a file and lists it as unplaced passes
        """
        self.assertNamesFile(self.check(guide_of(unplaced=[TASKS])), TASKS)

    def test_a_file_in_each_form_of_a_diff_is_missed(self):
        """Scenario: A file placed in no chapter
        Fails when: the check sees only files with a hunk or with a new side, so a deleted, an empty or a binary file, a changed mode or a name with a space goes to the owner in no chapter
        """
        for form, (path, diff) in FORMS.items():
            with self.subTest(form=form):
                self.assertNamesFile(self.check(patch=PATCH + diff), path)


class AFileThatThePatchLacks(GuideCase):

    def test_a_path_that_the_patch_does_not_hold_is_named(self):
        """Scenario: A file that the patch lacks
        Fails when: a chapter places a path that stands nowhere in the patch, and the check prints no line that names it
        """
        path = "S2/skills/debt/tidy.py"
        chapters = chapters_of()
        chapters[1]["diffs"].append(placed(path))
        self.assertNamesFile(self.check(guide_of(chapters=chapters)), path)

    def test_a_path_with_no_prefix_or_in_other_letters_is_not_that_of_the_patch(self):
        """Scenario: A file that the patch lacks
        Fails when: the check compares paths without their prefix or without their case, so a path that Plannotator refuses passes, or it names only one of the two: the path of the guide and the file left in no chapter
        """
        for path in ("skills/debt/SKILL.md", "S1/skills/debt/skill.md"):
            with self.subTest(path=path):
                found = self.assertFaults(self.check(guide_of(chapters=chapters_of(skill=path))), 2)
                for named in (path, SKILL):
                    self.assertEqual(len([line for line in found if names_path(line, named)]), 1,
                                     "not one line for %s: %s" % (named, found))


class ANoteOutsideItsHunk(GuideCase):

    def check_note(self, made, path=SKILL):
        """The check of a guide whose one note is `made`, on `path`."""
        key = {SKILL: "skill", TOOL: "tool", LIMIT: "limit"}[path]
        return self.check(guide_of(chapters=chapters_of(**{key: placed(path, made)})))

    def assertNamesNote(self, done, path, start, end):
        """One fault, whose line names the file and, outside the path, both lines of the note."""
        self.assertNamesFile(done, path)
        rest = done.stdout.replace(path, "")
        for number in (start, end):
            self.assertTrue(names_number(rest, number),
                            "the line does not name line %d: %s" % (number, done.stdout))

    def test_a_note_up_to_the_edges_of_a_hunk_passes(self):
        """Scenario: A note outside its hunk
        Fails when: the first or the last line of a hunk counts as outside, the second hunk is not read, a header with no count is read wrong, or the lines of one side are measured on the other
        """
        for path, start, end, side in (
                (SKILL, 10, 17, "new"), (SKILL, 10, 10, "new"), (SKILL, 17, 17, "new"),
                (SKILL, 42, 47, "new"), (SKILL, 47, 47, None), (SKILL, 10, 17, None),
                (SKILL, 10, 15, "old"), (SKILL, 40, 46, "old"), (SKILL, 40, 41, "old"),
                (TOOL, 1, 5, "new"), (LIMIT, 1, 1, "new"), (LIMIT, 1, 1, "old")):
            with self.subTest(path=path, lines=(start, end), side=side):
                self.assertNoFault(self.check_note(note(start, end, side), path))

    def test_a_note_past_an_edge_of_a_hunk_is_named(self):
        """Scenario: A note outside its hunk
        Fails when: a note that starts one line before a hunk, ends one line after it, or stands between two hunks gives no line with its file and its lines
        """
        for path, start, end, side in (
                (SKILL, 9, 10, "new"), (SKILL, 17, 18, "new"), (SKILL, 9, 9, "new"),
                (SKILL, 18, 18, "new"), (SKILL, 20, 25, "new"), (SKILL, 41, 42, "new"),
                (SKILL, 47, 48, "new"), (SKILL, 39, 40, "old"), (SKILL, 15, 16, "old"),
                (SKILL, 46, 47, "old"), (TOOL, 5, 6, "new"), (LIMIT, 2, 2, "new")):
            with self.subTest(path=path, lines=(start, end), side=side):
                self.assertNamesNote(self.check_note(note(start, end, side), path),
                                     path, start, end)

    def test_a_note_from_one_hunk_to_the_next_is_named(self):
        """Scenario: A note outside its hunk
        Fails when: the check looks at the first and the last line of a note apart, each in any hunk, so a note that starts in one hunk and ends in the next passes
        """
        for start, end, side in ((17, 42, "new"), (15, 40, "old")):
            with self.subTest(lines=(start, end), side=side):
                self.assertNamesNote(self.check_note(note(start, end, side)), SKILL, start, end)

    def test_a_note_is_measured_on_its_own_side(self):
        """Scenario: A note outside its hunk
        Fails when: a note passes because the other side of the hunk holds its lines, or a note with no side is measured on the old side
        """
        for start, end, side in ((16, 17, "old"), (47, 47, "old"), (40, 41, "new"), (40, 41, None)):
            with self.subTest(lines=(start, end), side=side):
                self.assertNamesNote(self.check_note(note(start, end, side)), SKILL, start, end)

    def test_a_note_on_a_side_that_the_file_does_not_have_is_named(self):
        """Scenario: A note outside its hunk
        Fails when: the check measures a note on the side that the file has, whatever its `side` says, so a note on the old side of a new file or on the new side of a deleted file passes
        """
        self.assertNamesNote(self.check_note(note(1, 1, "old"), TOOL), TOOL, 1, 1)
        for made, passes in ((note(1, 3, "old"), True), (note(1, 1, "new"), False)):
            with self.subTest(side=made["side"]):
                chapters = chapters_of() + [chapter("The rest", placed(DELETED, made))]
                done = self.check(guide_of(chapters=chapters), PATCH + DELETED_DIFF)
                if passes:
                    self.assertNoFault(done)
                else:
                    self.assertNamesNote(done, DELETED, 1, 1)

    def test_the_hunk_of_another_file_does_not_hold_a_note(self):
        """Scenario: A note outside its hunk
        Fails when: the check looks for the lines of a note in the hunks of the whole patch, so a note on line 10 of a file of five lines passes because another file has a hunk there
        """
        self.assertNamesNote(self.check_note(note(10, 12), TOOL), TOOL, 10, 12)


class ElevenChapters(GuideCase):

    NAMES = ("pick", "close", "tidy", "count", "show", "sort", "find", "merge", "split", "print",
             "archive")

    def check_chapters(self, count):
        """The check of a docs review with `count` chapters, each with the one file of its part."""
        paths = ["S%d/docs/%s.md" % (n, name) for n, name in enumerate(self.NAMES[:count], 1)]
        patch = "".join("diff --git a/%s b/%s\nindex 1111111..2222222 100644\n--- a/%s\n+++ b/%s\n"
                        "@@ -1 +1 @@\n-Old text.\n+New text.\n" % ((path,) * 4) for path in paths)
        chapters = [chapter("How to %s an entry" % name, path)
                    for name, path in zip(self.NAMES, paths)]
        self.assertEqual(len(chapters), count)
        return self.check(guide_of("docs", chapters), patch, "docs")

    def test_a_guide_with_ten_chapters_passes(self):
        """Scenario: Eleven chapters
        Fails when: the tenth chapter counts as one too many
        """
        self.assertNoFault(self.check_chapters(10))

    def test_a_guide_with_eleven_chapters_gives_a_line_with_the_count(self):
        """Scenario: Eleven chapters
        Fails when: a guide with eleven chapters passes, or its line does not hold the count 11
        """
        line = self.assertFaults(self.check_chapters(11))[0]
        self.assertTrue(names_number(line, 11), "the line does not hold the count: %s" % line)


if __name__ == "__main__":
    unittest.main()
