"""Tests of the guide check of the ship tool, slices S4 and S5 of guided-review: the command
`guide-check` on the placement of the files, the notes and the chapters of a guide (S4), and on the
writing rules of a guide and its message (S5). The fix round after verify added the tests of a guide
that is badly built.

Seam: the command line of `skills/slice-build/ship.py`, run as a process with a patch, a guide and
a message in a temporary folder (design.md, seam map, row The guide check). The file system is
real. The tool runs from that folder, which is no git repo.

Expected values come from the guided-review-form delta spec of the change (The ship tool checks a
guide before it is sent; The guide check finds a file out of place; The guide check finds a break
of the form; The guide check finds a missing item; The guide check knows a later review; The guide
check finds a guide that is badly built) and the block The guide check of the interface sheet of
design.md:

- `guide-check --patch <file> --guide <file> --body <file> --kind code|tests|docs|plan --thread
  <name> [--later]` prints one line `guide: <fault>` per fault, and exits 1 on a fault and 0 with
  none.
- A fault of the placement: a file of the patch that stands in no chapter or in two, or that the guide
  lists as unplaced; a placed file that the patch lacks; a note outside one hunk of its file; more
  than ten chapters.
- A fault of the form: a table, a numbered list or a fenced block in the overview or in a chapter
  text; a chapter named by a number there; an intent of more than one line; a title that does not
  start with the thread name and a colon; a diagram with no Legend box; a first line of the message
  that does not name its kind in bold; a message without one `:::action` item whose first line holds
  `the plan of`, `the code review of`, `the test review of` or `the docs review of`, by the kind.
- At the kind `code` also: an overview outside 200 to 400 words, and each of its four headings that
  is missing. The section `## Your comments` before them is no fault and its words do not count.
  With `--later`, an overview under 200 words and a missing heading are no fault.
- A fault of a guide that is JSON and badly built: no JSON object; no `sections`; no text of the
  overview; `sections`, `diffs`, `notes` or `unplacedFiles` that is no list or holds an entry of the
  wrong type; a diff that names no file; a note with no whole `lineStart` and `lineEnd` or with an
  unknown side; a chapter text that is no text; a diagram with no source.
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
- The line of a break of the form names its place, the overview or the title of the chapter, and the
  thing: `table`, `numbered list`, `fenced block`, the number of the chapter, or `Legend`. The other
  lines hold `title`, `intent`, `message`, `item`, the count of the words in digits, or the heading
  that is missing. One table, one list or one block in a text is one fault.
- A word of the overview is a word that a reader reads: the words of a heading count, and the marks
  of Markdown (`##`, `-`) do not. The section `## Your comments` ends at the next heading of the
  second level.
- The line of a part of the wrong type names the part by its key in the guide, and beside `notes`
  the file. The line of a bad part of a chapter names the chapter by its title or its number.
- In bold, the first line of the message holds `Code review`, `Tests review` or `Docs review`, by
  the kind, and at the kind `plan` the word `plan`, in any case.

The fixture follows the whole form of a guided review (title, intent, headings and words of the
overview, Legend, first line and item of the message), so a guide with no fault stays one when the
check knows the writing rules. `guide_of`, `overview_of`, `chapter` and `message_of` each take the
one piece that a test changes. A test of a near miss, a text that only looks like a break of the
form, gives its guide an intent of two lines, and asks for that one fault and no other.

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

# The titles of two chapters of the fixture.
LIMIT_CHAPTER = "S2, the limit of a pick"
PLAN_CHAPTER = "The plan"

TITLES = {"code": "pick and close a debt entry, code", "tests": "pick and close a debt entry, tests",
          "docs": "pick and close a debt entry, documentation", "plan": "pick and close a debt entry"}
# The first line of the message in bold, and what the first line of its item names, by the kind.
BOLD = {"code": "The Code review", "tests": "The Tests review", "docs": "The Docs review",
        "plan": "The Plan review"}
VERDICT = {"code": "the code review of", "tests": "the test review of",
           "docs": "the docs review of", "plan": "the plan of"}


TWO_LINES = "Pick and close an entry of the debt log.\nThe owner picks it."

TABLE = """\
| Entry | State |
| --- | --- |
| The first | open |
| The second | closed |"""

NUMBERED = """\
1. Read the log.
2. Pick an entry.
3. Close it."""

FENCED = """\
```text
pick the first entry
```"""

# About 80 words under the heading, some of them under a heading of the third level.
COMMENTS = """\
## Your comments

- You asked for a limit that a reader finds at once. The limit now stands in a file of its own, and
  the skill text names that file where it speaks of the pick.

### The question before a tidy

- You asked what happens when nobody answers the question. The session now waits for the answer and
  closes no entry before it. The skill text says so in the section on the tidy, and the chapter on
  the skill holds the change."""

HEADINGS = tuple(heading for heading, _ in SECTIONS)
WORDS = "the owner picks one open entry of the log and the session closes it later".split()


def overview_of(sections=SECTIONS):
    return "\n\n".join("## %s\n\n%s" % section for section in sections)


def bullet(count):
    """A bullet of `count` plain words, wrapped as a writer wraps it."""
    words = [WORDS[n % len(WORDS)] for n in range(count)]
    return "- " + "\n  ".join(" ".join(words[n:n + 12]) for n in range(0, count, 12))


def overview_with(count, headings=HEADINGS):
    """An overview of `count` words, those of its headings included, under each of `headings`."""
    left = count - sum(len(heading.split()) for heading in headings)
    share = left // len(headings)
    sizes = [share] * (len(headings) - 1) + [left - share * (len(headings) - 1)]
    return overview_of([(heading, bullet(size)) for heading, size in zip(headings, sizes)])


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

    def run_check(self, *extra, kind="code", thread=THREAD):
        return self.ship("guide-check", "--patch", str(self.patch_file), "--guide",
                         str(self.guide_file), "--body", str(self.message_file), "--kind", kind,
                         "--thread", thread, *extra, cwd=self.folder)

    def check(self, guide=None, patch=PATCH, kind="code", *extra, message=None, thread=THREAD):
        self.lay(guide, patch, kind, message)
        return self.run_check(*extra, kind=kind, thread=thread)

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

    def assertOneFault(self, done, *words):
        """One fault, whose line holds each of `words`, in any case; returns the line."""
        line = self.assertFaults(done)[0]
        for word in words:
            self.assertIn(word.lower(), line.lower())
        return line

    def assertOnlyTheIntent(self, done):
        """One fault, that of the intent of two lines, so the near miss beside it is no fault."""
        self.assertOneFault(done, "intent")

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


# ---------------------------------------------------------------------------
# guided-review-form: The guide check finds a break of the form
# ---------------------------------------------------------------------------


class FormCase(GuideCase):
    """GuideCase with a text put in the overview or in the chapter of the limit."""

    def check_overview(self, text, kind="code", **given):
        """The check of a guide whose overview ends with `text`."""
        whole = guide_of(kind)["overview"]["text"] + "\n\n" + text
        return self.check(guide_of(kind, overview={"text": whole}, **given), kind=kind)

    def check_chapter(self, text, **given):
        """The check of a guide whose chapter of the limit has the text `text`."""
        chapters = chapters_of()
        chapters[1]["overview"] = text
        return self.check(guide_of(chapters=chapters, **given))

    def assertNoBreak(self, text):
        """`text` is no break of the form, neither in the overview nor in a chapter."""
        self.assertOnlyTheIntent(self.check_overview(text, intent=TWO_LINES))
        self.assertOnlyTheIntent(self.check_chapter(text, intent=TWO_LINES))


class ATableInAText(FormCase):

    def test_a_table_in_the_overview_is_named_at_each_kind(self):
        """Scenario: A table in the overview
        Fails when: a table in the overview passes at one of the four kinds, or its line does not say that a table stands in the overview

        Done when of S5, the table in the overview.
        """
        for kind in KINDS:
            with self.subTest(kind=kind):
                self.assertOneFault(self.check_overview(TABLE, kind), "table", "overview")

    def test_a_table_in_each_form_is_named_in_its_chapter(self):
        """Scenario: A table in the overview
        Fails when: only the overview is read, or the check knows a table only by the pipes at the ends of its rows, by a delimiter row with no colon or by an empty line above it
        """
        for form, text in (
                ("pipes at the ends", TABLE),
                ("no pipe at the ends", "Entry | State\n--- | ---\nThe first | open"),
                ("aligned columns", "| Entry | State |\n|:---|---:|\n| The first | open |"),
                ("right under a sentence", "The log holds two entries.\n" + TABLE)):
            with self.subTest(form=form):
                self.assertOneFault(self.check_chapter(text), "table", LIMIT_CHAPTER)

    def test_a_pipe_outside_a_table_is_no_fault(self):
        """Scenario: A table in the overview
        Fails when: each pipe counts as a table, so a code span or a sentence that holds one, or a line of dashes, is a fault
        """
        for text in ("The option is `code|tests|docs`.",
                     "`pick | close` is the choice of the owner.",
                     "The owner takes one of two: pick | close.",
                     "The pick comes first.\n\n---\n\nThe close comes last."):
            with self.subTest(text=text):
                self.assertNoBreak(text)


class ANumberedListAndAFencedBlock(FormCase):

    def test_a_list_and_a_block_in_two_chapters_give_one_line_each(self):
        """Scenario: A numbered list and a fenced block
        Fails when: the check stops at the first of the two, or a line does not name the thing and the chapter that holds it
        """
        chapters = chapters_of()
        chapters[1]["overview"] = "The session does three things:\n\n" + NUMBERED
        chapters[2]["overview"] = "The session shows this:\n\n" + FENCED
        found = self.assertFaults(self.check(guide_of(chapters=chapters)), 2)
        for thing, title in (("numbered list", LIMIT_CHAPTER), ("fenced block", PLAN_CHAPTER)):
            self.assertEqual(len([line for line in found
                                  if thing in line.lower() and title in line]), 1,
                             "not one line on the %s of %s: %s" % (thing, title, found))

    def test_a_list_and_a_block_in_the_overview_are_named(self):
        """Scenario: A numbered list and a fenced block
        Fails when: the check looks for a numbered list or a fenced block only in the chapters, so one in the overview passes
        """
        for thing, text in (("numbered list", NUMBERED), ("fenced block", FENCED)):
            with self.subTest(thing=thing):
                self.assertOneFault(self.check_overview(text), thing, "overview")

    def test_a_numbered_list_in_each_form_is_named(self):
        """Scenario: A numbered list and a fenced block
        Fails when: the check knows a numbered list only with a point after the number, only from the number one, only after an empty line, only at the start of a line or only with one digit
        """
        for form, text in (
                ("a bracket", "1) Read the log.\n2) Pick an entry."),
                ("from three", "3. Close it.\n4. Say so."),
                ("two digits", "10. Close it.\n11. Say so."),
                ("right under a sentence", "The session does this:\n1. Read the log.\n2. Pick."),
                ("inside a bullet", "- The session does this:\n\n  1. Read the log.\n  2. Pick.")):
            with self.subTest(form=form):
                self.assertOneFault(self.check_chapter(text), "numbered list", LIMIT_CHAPTER)

    def test_a_fenced_block_in_each_form_is_named(self):
        """Scenario: A numbered list and a fenced block
        Fails when: the check knows a fenced block only by backticks, only with the name of a language or only at the start of a line, or lets a Mermaid block pass
        """
        for form, text in (("no language", "```\npick\n```"), ("tildes", "~~~\npick\n~~~"),
                           ("Mermaid", "```mermaid\nflowchart LR\n  log --> pick\n```"),
                           ("inside a bullet", "- The call:\n\n  ```text\n  pick\n  ```")):
            with self.subTest(form=form):
                self.assertOneFault(self.check_chapter(text), "fenced block", LIMIT_CHAPTER)

    def test_a_number_that_starts_a_line_is_no_list(self):
        """Scenario: A numbered list and a fenced block
        Fails when: a line that starts with a year, a version or an amount, a bullet that starts with a number or in bold, or a heading of the third level counts as a numbered list
        """
        for text in ("2026 was the year of the first log.",
                     "The project wrote the first entry of its debt log in the year\n"
                     "2026. The log holds each entry since then.",
                     "1.5 seconds is the time of a pick.",
                     "0.29.51 is the version that was tried.",
                     "- 20 entries show at once.\n- **1 of them** is new.",
                     "- **Pick:** the owner takes one entry.\n- **Close:** the session closes it.",
                     "### The 2 ways to close\n\nThe owner closes an entry, or a tidy does."):
            with self.subTest(text=text):
                self.assertNoBreak(text)

    def test_a_code_span_is_no_fenced_block(self):
        """Scenario: A numbered list and a fenced block
        Fails when: each run of backticks counts as a fence, so a code span, at the start of a line or around three backticks, is a fault
        """
        for text in ("`pick` shows the open entries.",
                     "A fence is written as `` ``` `` and the log holds none."):
            with self.subTest(text=text):
                self.assertNoBreak(text)


class AChapterNamedByItsNumber(FormCase):

    def assertNamesNumber(self, done, place):
        """One fault, whose line names its place and the number 6."""
        line = self.assertOneFault(done, "chapter", place)
        self.assertTrue(names_number(line, 6), "the line does not name chapter 6: %s" % line)

    def test_a_chapter_number_in_a_text_is_named(self):
        """Scenario: A chapter named by its number
        Fails when: the check knows the number only after a capital letter, at the start of a text, on the same line or after the singular, or its line does not name the number and the place

        Done when of S5, the words `Chapter 6` in a chapter text.
        """
        for text in ("Chapter 6 shows the fix.", "Read chapter 6 slowly.",
                     "The fix of the second round stands in chapter\n6 of this review.",
                     "The fix stands in chapters 6 and 7.", "- **Chapter 6:** the fix."):
            with self.subTest(text=text):
                self.assertNamesNumber(self.check_chapter(text), LIMIT_CHAPTER)

    def test_a_chapter_number_in_the_overview_is_named(self):
        """Scenario: A chapter named by its number
        Fails when: the check reads only the texts of the chapters, so an overview that points to a chapter by its number passes
        """
        self.assertNamesNumber(self.check_overview("Read chapter 6 slowly."), "overview")

    def test_a_chapter_named_by_its_name_is_no_fault(self):
        """Scenario: A chapter named by its number
        Fails when: a number near the word chapter is enough, so a name in quotes that holds a number, a count of files or of chapters, or the first number of the next sentence is a fault
        """
        for text in ('Read chapter "S5 and S6" slowly.', 'Chapter "6 entries at once" is short.',
                     "This chapter holds 6 files.", "The 6 chapters of code come first.",
                     "Nothing else stands in this chapter. 6 entries stay open.",
                     "The next chapter shows the plan."):
            with self.subTest(text=text):
                self.assertNoBreak(text)


class ATitleAndAnIntentOutOfForm(GuideCase):

    def test_a_title_and_an_intent_out_of_form_give_one_line_each(self):
        """Scenario: A title and an intent out of form
        Fails when: a title with no thread name or an intent of two lines passes, at one of the four kinds, or the two share one line
        """
        for kind in KINDS:
            with self.subTest(kind=kind):
                guide = guide_of(kind, title="Pick and close a debt entry", intent=TWO_LINES)
                found = self.assertFaults(self.check(guide, kind=kind), 2)
                for word in ("title", "intent"):
                    self.assertEqual(len([line for line in found if word in line.lower()]), 1,
                                     "not one line on the %s: %s" % (word, found))

    def test_a_title_that_only_holds_the_thread_name_is_named(self):
        """Scenario: A title and an intent out of form
        Fails when: the thread name is enough anywhere in the title, with no colon right after it, in other letters, or as the start of a longer name
        """
        for title in ("Debt Skill, pick and close a debt entry, code",
                      "The Debt Skill: pick and close a debt entry, code",
                      "Pick a debt entry, Debt Skill: code",
                      "debt skill: pick and close a debt entry, code",
                      "Debt Skill Two: pick and close a debt entry, code"):
            with self.subTest(title=title):
                self.assertOneFault(self.check(guide_of(title=title)), "title")

    def test_the_thread_name_is_read_as_plain_text(self):
        """Scenario: A title and an intent out of form
        Fails when: the check reads the thread name as a pattern, so a name with a bracket or a plus sign is not found at the start of its own title
        """
        thread = "Debt (C++)"
        guide = guide_of(title="%s: pick a debt entry, code" % thread, intent=TWO_LINES)
        self.assertOnlyTheIntent(self.check(guide, thread=thread))
        guide = guide_of(title="Debt C: pick a debt entry, code")
        self.assertOneFault(self.check(guide, thread="Debt ."), "title")

    def test_an_intent_is_one_line_whatever_its_length(self):
        """Scenario: A title and an intent out of form
        Fails when: the check counts the sentences or the words of the intent and not its lines, or misses a second line after an empty one
        """
        long = ("Pick and close an entry of the debt log. The owner picks it, the session closes it, "
                "and a tidy asks the owner before it closes an entry that nobody picked.")
        self.assertOneFault(self.check(guide_of(intent=long, title="Pick, code")), "title")
        self.assertOneFault(self.check(guide_of(intent="Pick an entry.\n\nClose it.")), "intent")


class AMapWithNoLegend(GuideCase):

    BARE = """\
flowchart LR
  log["debt log"] --> pick["pick [NEW]"]
  style pick fill:#123d1f,stroke:#4ade80,color:#ffffff"""

    def check_map(self, kind="code", **given):
        """The check of a guide whose chapter of the limit is made with `given`."""
        chapters = chapters_of()
        chapters[1] = chapter(LIMIT_CHAPTER, LIMIT, **given)
        return self.check(guide_of(kind, chapters), kind=kind)

    def test_a_map_with_no_legend_is_named_by_its_chapter_at_each_kind(self):
        """Scenario: A map with no Legend
        Fails when: a diagram with no Legend box passes at one of the four kinds, because another chapter has one or because none is looked for, or the line does not name the chapter
        """
        for kind in KINDS:
            with self.subTest(kind=kind):
                self.assertOneFault(self.check_map(kind, diagram=self.BARE), "legend",
                                    LIMIT_CHAPTER)

    def test_the_word_legend_outside_a_box_is_no_legend(self):
        """Scenario: A map with no Legend
        Fails when: the word is enough wherever it stands, so the text of the chapter or a comment in the source of the map takes the place of the box
        """
        for name, given in (
                ("in the text", {"diagram": self.BARE,
                                 "text": CHAPTER_TEXT + "\n\nThe Legend explains each mark."}),
                ("in a comment", {"diagram": self.BARE + "\n  %% Legend: [NEW] is added here"})):
            with self.subTest(legend=name):
                self.assertOneFault(self.check_map(**given), "legend", LIMIT_CHAPTER)

    def test_a_legend_group_and_a_chapter_with_no_map_are_no_fault(self):
        """Scenario: A map with no Legend
        Fails when: the check knows only one way to write the Legend box, so a group of boxes named Legend is a fault, or it asks a chapter with no diagram for a Legend
        """
        group = self.BARE + '\n  subgraph Legend\n    new["[NEW]: added by this part"]\n  end'
        chapters = chapters_of()
        chapters[1] = chapter(LIMIT_CHAPTER, LIMIT, diagram=group)
        del chapters[2]["diagram"]
        self.assertOnlyTheIntent(self.check(guide_of(chapters=chapters, intent=TWO_LINES)))


class AMessageWithoutItsKind(GuideCase):

    def test_a_first_line_that_does_not_name_its_kind_in_bold_is_a_fault(self):
        """Scenario: A message without its kind
        Fails when: the check takes the kind without bold, outside the bold part, in a later line, or any of the kinds for the one of the review
        """
        for name, first in (
                ("no bold", "The Tests review: the first review of the change."),
                ("outside the bold", "**The first review.** It is the Tests review."),
                ("in the next line", "The first review.\n**The Tests review of the change.**"),
                ("the Code review", "**The Code review: the first review of the change.**"),
                ("no kind", "**The first review of the change.**")):
            with self.subTest(first=name):
                self.assertOneFault(self.check(kind="tests",
                                               message=message_of("tests", first=first)), "message")

    def test_each_kind_asks_for_its_own_name(self):
        """Scenario: A message without its kind
        Fails when: one of the four kinds is not checked, or takes the name of another kind
        """
        for kind in KINDS:
            other = "**%s: the first review of the change.**" % BOLD[
                "docs" if kind == "code" else "code"]
            with self.subTest(kind=kind):
                self.assertOneFault(self.check(kind=kind, message=message_of(kind, first=other)),
                                    "message")

    def test_a_first_line_that_names_its_kind_in_bold_is_no_fault(self):
        """Scenario: A message without its kind
        Fails when: the check asks for one fixed sentence, so a review after feedback, a line that goes on after its bold part, or the line that the skills give for a plan that waits is a fault
        """
        for kind, first in (
                ("tests", "**The Tests review after feedback, since `1a2b3c4`.**"),
                ("code", "**This is the Code review of new commits.** You approved the rest."),
                ("docs", "**The Docs review, the first review.** Two documents changed."),
                ("plan", "**The Plan review: the first review of the change `debt-skill`.**"),
                ("plan", "**The run waits for your verdict on the plan. It asks you for one "
                         "thing.**")):
            with self.subTest(first=first):
                self.assertOnlyTheIntent(self.check(guide_of(kind, intent=TWO_LINES), kind=kind,
                                                    message=message_of(kind, first=first)))


# ---------------------------------------------------------------------------
# guided-review-form: The guide check finds a missing item
# ---------------------------------------------------------------------------


QUESTION = """\
:::question
Does the build start when you approve the plan?

- [ ] Approve and build
- [ ] Approve and park
:::"""


def item_of(first):
    return """\
:::action
%s
The run goes on when the verdict arrives. I close this item then.

Stopped: the run waits at the gate
Watching: your verdict on the review; I close this item when it arrives
:::""" % first


class AMessageWithoutItsItem(GuideCase):

    def test_a_message_with_no_action_item_is_a_fault_at_each_kind(self):
        """Scenario: A message without its item
        Fails when: a message with no item passes at one of the four kinds, because no item is looked for, because the words of the order in a plain sentence are enough, or because a question counts as an item

        Done when of S5, the message with no action item.
        """
        for kind in KINDS:
            order = "Give your verdict on %s %s." % (VERDICT[kind], CHANGE)
            for name, item in (("nothing", ""), ("a sentence", order), ("a question", QUESTION)):
                with self.subTest(kind=kind, item=name):
                    self.assertOneFault(self.check(kind=kind, message=message_of(kind, item=item)),
                                        "item")

    def test_an_item_that_names_another_review_is_a_fault(self):
        """Scenario: A message without its item
        Fails when: any item is enough, or the item of another kind passes at one of the four kinds
        """
        for kind in KINDS:
            for other in KINDS:
                if other == kind:
                    continue
                item = item_of("Give your verdict on %s %s" % (VERDICT[other], CHANGE))
                with self.subTest(kind=kind, item=other):
                    self.assertOneFault(self.check(kind=kind, message=message_of(kind, item=item)),
                                        "item")

    def test_an_item_that_names_its_review_below_its_first_line_is_a_fault(self):
        """Scenario: A message without its item
        Fails when: the check looks for the kind in the whole item and not in its first line
        """
        item = item_of("Give your verdict\nThis is the docs review of the change.")
        self.assertOneFault(self.check(kind="docs", message=message_of("docs", item=item)), "item")

    def test_two_action_items_are_a_fault(self):
        """Scenario: A message without its item
        Fails when: the check stops at the first item that fits, so a message with a second action item passes
        """
        item = item_of("Give your verdict on the docs review of %s" % CHANGE)
        for name, second in (("the same", item), ("another", item_of("Merge the pull request"))):
            with self.subTest(second=name):
                message = message_of("docs", item=item + "\n\n" + second)
                self.assertOneFault(self.check(kind="docs", message=message), "item")

    def test_an_item_beside_a_question_or_with_a_line_more_is_no_fault(self):
        """Scenario: A message without its item
        Fails when: the question of the plan gate beside the item counts as a second item, or a `Replaces:` line in the item makes it one that the check does not know
        """
        item = item_of("Give your verdict on the plan of %s" % CHANGE)
        replaces = item[:-len(":::")] + "Replaces: 0123abcd/verdict\n:::"
        for name, given in (("a question before", QUESTION + "\n\n" + item),
                            ("a question after", item + "\n\n" + QUESTION),
                            ("a line more", replaces)):
            with self.subTest(message=name):
                self.assertOnlyTheIntent(self.check(guide_of("plan", intent=TWO_LINES), kind="plan",
                                                    message=message_of("plan", item=given)))


# ---------------------------------------------------------------------------
# guided-review-form: The overview of a code review, and a later review
# ---------------------------------------------------------------------------


class OverviewCase(GuideCase):

    def check_text(self, text, *extra, kind="code", **given):
        """The check of a guide whose whole overview is `text`."""
        return self.check(guide_of(kind, overview={"text": text}, **given), PATCH, kind, *extra)

    def assertCount(self, done, count):
        """One fault, whose line names the overview and the count of its words."""
        line = self.assertOneFault(done, "overview")
        self.assertTrue(names_number(line, count),
                        "the line does not hold the count %d: %s" % (count, line))


class AShortOverviewOfACodeReview(OverviewCase):

    def test_an_overview_of_150_words_gives_a_line_with_the_count(self):
        """Scenario: A short overview of a code review
        Fails when: an overview of 150 words with its four headings passes, or its line does not hold the count 150

        Done when of S5, the code overview of 150 words with no `--later`.
        """
        self.assertCount(self.check_text(overview_with(150)), 150)

    def test_the_overview_holds_200_to_400_words(self):
        """Scenario: A short overview of a code review
        Fails when: 200 or 400 words count as out of the range, 199 or 401 as in it, or a mark of Markdown counts as a word
        """
        for count in (199, 401):
            with self.subTest(words=count):
                self.assertCount(self.check_text(overview_with(count)), count)
        for count in (200, 400):
            with self.subTest(words=count):
                self.assertOnlyTheIntent(self.check_text(overview_with(count), intent=TWO_LINES))

    def test_each_heading_that_is_missing_is_named(self):
        """Scenario: A short overview of a code review
        Fails when: the check asks for fewer than the four headings, or takes the words of a heading in bold for the heading, or its line does not name the heading
        """
        for heading in HEADINGS:
            with self.subTest(heading=heading):
                text = overview_of().replace("## %s\n" % heading, "**%s**\n" % heading)
                self.assertNotIn("## %s" % heading, text)
                self.assertOneFault(self.check_text(text), heading)

    def test_the_words_of_your_comments_do_not_count(self):
        """Scenario: A short overview of a code review
        Fails when: the words of `## Your comments` count, only those up to its first heading of the third level are left out, or the section itself is a fault, in a review with no `--later`
        """
        for count in (199, 401):
            with self.subTest(words=count):
                self.assertCount(self.check_text(COMMENTS + "\n\n" + overview_with(count)), count)
        for count in (200, 400):
            with self.subTest(words=count):
                self.assertOnlyTheIntent(self.check_text(
                    COMMENTS + "\n\n" + overview_with(count), intent=TWO_LINES))

    def test_the_overview_of_another_review_has_no_count_and_no_headings(self):
        """Scenario: A short overview of a code review
        Fails when: the words and the headings of the code review are asked of a test review, a docs review or a plan
        """
        for kind in ("tests", "docs", "plan"):
            for count in (60, 450):
                with self.subTest(kind=kind, words=count):
                    self.assertOnlyTheIntent(self.check_text(bullet(count), kind=kind,
                                                             intent=TWO_LINES))


class AShortReviewOfAFix(OverviewCase):

    FIX = overview_with(60, ("Where the risk is", "The chapters"))

    def test_a_later_review_with_your_comments_and_60_more_words_passes(self):
        """Scenario: A short review of a fix
        Fails when: `--later` is refused, or with it an overview under 200 words, a missing heading or the section `## Your comments` is still a fault
        """
        self.assertNoFault(self.check_text(COMMENTS + "\n\n" + self.FIX, "--later"))

    def test_the_overview_of_150_words_passes_only_with_later(self):
        """Scenario: A short review of a fix
        Fails when: `--later` does not excuse an overview of 150 words with its four headings, or the check excuses it without the option

        Done when of S5, the overview of 150 words with `--later`.
        """
        self.assertNoFault(self.check_text(overview_with(150), "--later"))
        self.assertCount(self.check_text(overview_with(150)), 150)

    def test_a_later_review_is_taken_at_each_kind(self):
        """Scenario: A short review of a fix
        Fails when: `--later` is refused or gives a fault at a kind other than `code`
        """
        for kind in KINDS:
            with self.subTest(kind=kind):
                self.assertNoFault(self.check(guide_of(kind), PATCH, kind, "--later"))

    def test_later_excuses_no_other_fault(self):
        """Scenario: A short review of a fix
        Fails when: `--later` turns off more than the lower bound of the words and the headings, so an overview of more than 400 words, a table or a message with no item passes
        """
        self.assertCount(self.check_text(overview_with(401), "--later"), 401)
        self.assertOneFault(self.check_text(self.FIX + "\n\n" + TABLE, "--later"),
                            "table", "overview")
        self.assertOneFault(self.check(guide_of(), PATCH, "code", "--later",
                                       message=message_of(item="")), "item")


# ---------------------------------------------------------------------------
# guided-review-form: The guide check finds a guide that is badly built
# ---------------------------------------------------------------------------

REST_CHAPTER = "The rest"
A_TEXT = "The owner asked for this."


def without(holder, key):
    return {name: value for name, value in holder.items() if name != key}


def places_in(value, place=()):
    """The place of each value inside a guide, as the keys and indexes that lead to it."""
    items = (value.items() if isinstance(value, dict)
             else enumerate(value) if isinstance(value, list) else ())
    for key, inner in items:
        yield place + (key,)
        yield from places_in(inner, place + (key,))


def with_value(guide, place, value):
    """A copy of the guide with `value` at a place of `places_in`."""
    made = json.loads(json.dumps(guide))
    holder = made
    for key in place[:-1]:
        holder = holder[key]
    holder[place[-1]] = value
    return made


class BadlyBuiltCase(GuideCase):
    """GuideCase with a fourth chapter, "The rest", which a test builds badly. The three chapters
    before it place each file of the patch, so the bad part is the one fault of the guide."""

    def check_rest(self, **given):
        """The check of a guide whose fourth chapter has no file; `given` replaces a key of it."""
        rest = dict(chapter(REST_CHAPTER), **given)
        return self.check(guide_of(chapters=chapters_of() + [rest]))

    def check_note(self, made):
        """The check of a guide with one note, on the new file of five lines."""
        return self.check(guide_of(chapters=chapters_of(tool=placed(TOOL, made))))

    def assertNamesChapter(self, line, title, number):
        self.assertTrue(title in line or names_number(line, number),
                        "the line does not name the chapter %r, number %d: %s"
                        % (title, number, line))

    def assertFaultOfTheRest(self, done, *words):
        """One fault, whose line names the fourth chapter and holds each of `words`."""
        self.assertNamesChapter(self.assertOneFault(done, *words), REST_CHAPTER, 4)

    def assertNamesSections(self, done):
        """One line names `sections`, beside a line for each of the four files of the patch, which
        now stand in no chapter."""
        found = self.assertFaults(done, 5)
        self.assertEqual(len([line for line in found if "sections" in line]), 1, msg=done.stdout)


class AGuideThatIsNoObject(BadlyBuiltCase):

    def test_a_guide_that_is_another_kind_of_json_is_named(self):
        """Scenario: A guide that is no object
        Fails when: a JSON list, with a good guide in it or empty, a text, a number, `true` or `null` passes, ends in a traceback or in exit 2, or gives no line that says that the guide is no JSON object
        """
        self.lay()
        for text in (json.dumps([guide_of()]), "[]", '"The guide"', "7", "true", "null"):
            with self.subTest(guide=text[:12]):
                self.guide_file.write_text(text, encoding="utf-8")
                self.assertOneFault(self.run_check(), "no JSON object")


class AGuideWithNoChapters(BadlyBuiltCase):

    def test_a_guide_with_no_sections_is_named(self):
        """Scenario: A guide with no chapters
        Fails when: a guide that lacks `sections` ends in a traceback or in exit 2, or gives only the lines of the files that stand in no chapter
        """
        self.assertNamesSections(self.check(without(guide_of(), "sections")))

    def test_a_guide_with_no_sections_is_a_fault_beside_an_empty_patch(self):
        """Scenario: A guide with no chapters
        Fails when: only a file that stands in no chapter makes the guide fail, so a guide that lacks `sections` passes where the patch holds no file
        """
        self.assertOneFault(self.check(without(guide_of(), "sections"), patch=""), "sections")


class APartOfTheWrongType(BadlyBuiltCase):

    # What a list of a guide can hold in place of a list; the first two are empty for Python.
    NO_LISTS = (None, {}, "S1", 7, {"title": "S1"})

    def test_sections_that_is_no_list_is_named(self):
        """Scenario: A part of the wrong type
        Fails when: a text, a number, an object or `null` as `sections` ends in a traceback, is read as a guide with no chapter or letter by letter, or gives no line that names `sections`
        """
        for value in self.NO_LISTS:
            with self.subTest(sections=value):
                self.assertNamesSections(self.check(guide_of(sections=value)))

    def test_diffs_that_is_no_list_is_named(self):
        """Scenario: A part of the wrong type
        Fails when: a text, a number, an object or `null` as the `diffs` of a chapter ends in a traceback, passes as a chapter with no file, or gives no line that names `diffs` and the chapter
        """
        for value in self.NO_LISTS:
            with self.subTest(diffs=value):
                self.assertFaultOfTheRest(self.check_rest(diffs=value), "diffs")

    def test_notes_that_is_no_list_is_named(self):
        """Scenario: A part of the wrong type
        Fails when: a text, a number, an object (one note with no list around it) or `null` as the `notes` of a file ends in a traceback, passes, or gives no line that names `notes` and the file
        """
        for value in self.NO_LISTS + (note(1, 2),):
            with self.subTest(notes=value):
                done = self.check(guide_of(
                    chapters=chapters_of(tool=dict(placed(TOOL), notes=value))))
                self.assertNamesFile(done, TOOL)
                self.assertOneFault(done, "notes")

    def test_unplaced_files_that_is_no_list_is_named(self):
        """Scenario: A part of the wrong type
        Fails when: a text (the path of one file), a number, an object or `null` as `unplacedFiles` ends in a traceback, passes, is read letter by letter, or gives no line that names `unplacedFiles`
        """
        for value in self.NO_LISTS + (TASKS,):
            with self.subTest(unplacedFiles=value):
                self.assertOneFault(self.check(guide_of(unplacedFiles=value)), "unplacedFiles")

    def test_an_entry_of_sections_that_is_no_chapter_is_named(self):
        """Scenario: A part of the wrong type
        Fails when: a number, a title, a list or `null` among the chapters ends in a traceback, is passed over with no fault, or gives no line that names `sections`
        """
        for value in (7, REST_CHAPTER, [], None):
            with self.subTest(entry=value):
                self.assertOneFault(self.check(guide_of(chapters=chapters_of() + [value])),
                                    "sections")

    def test_an_entry_of_diffs_that_is_no_diff_is_named(self):
        """Scenario: A part of the wrong type
        Fails when: a number, a path with no object around it, a list or `null` among the `diffs` of a chapter ends in a traceback, is passed over with no fault, or gives no line that names `diffs` and the chapter
        """
        for value in (7, SKILL, [], None):
            with self.subTest(entry=value):
                self.assertFaultOfTheRest(self.check_rest(diffs=[value]), "diffs")

    def test_an_entry_of_notes_that_is_no_note_is_named(self):
        """Scenario: A part of the wrong type
        Fails when: a number, a text, a list or `null` beside a good note ends in a traceback, is passed over with no fault, or gives no line that names `notes` and the file
        """
        for value in (7, A_TEXT, [], None):
            with self.subTest(entry=value):
                done = self.check(guide_of(
                    chapters=chapters_of(tool=placed(TOOL, note(1, 2), value))))
                self.assertNamesFile(done, TOOL)
                self.assertOneFault(done, "notes")

    def test_an_entry_of_unplaced_files_that_is_no_path_is_named(self):
        """Scenario: A part of the wrong type
        Fails when: a number, an object that holds a path, a list or `null` in `unplacedFiles` ends in a traceback, is passed over with no fault, or gives no line that names `unplacedFiles`
        """
        for value in (7, {"file": TASKS}, [], None):
            with self.subTest(entry=value):
                self.assertOneFault(self.check(guide_of(unplaced=[value])), "unplacedFiles")

    def test_no_value_of_a_guide_ends_in_a_traceback(self):
        """Scenario: A part of the wrong type
        Fails when: a list with a number in it at any one place of a guide, those that no fault speaks of included (a summary, the title of a chapter, the text of a note), ends in a traceback or in exit 2 in place of an answer
        """
        whole = guide_of(chapters=[chapter("S1, the skill and its tool",
                                           placed(SKILL, note(13, 14, "new")))] + chapters_of()[1:],
                         unplaced=[TOOL])
        first = ("sections", 0)
        places = [place for place in places_in(whole)
                  if place[0] != "sections" or len(place) == 1 or place[:2] == first]
        self.assertIn(first + ("diffs", 0, "notes", 0, "side"), places)
        for place in places:
            with self.subTest(place=place):
                done = self.check(with_value(whole, place, [7]))
                self.assertEqual((done.returncode, done.stderr), (1, ""))


class AMissingField(BadlyBuiltCase):

    # The keys and values that make a note with no whole lines, or with an unknown side. The other
    # lines stand inside the hunk of the file, so nothing else is wrong with the note.
    BAD_NOTES = (("no lineStart", without(note(1, 2), "lineStart")),
                 ("no lineEnd", without(note(1, 2), "lineEnd")),
                 ("no lines", {"text": A_TEXT}),
                 ("lineStart true", note(True, 2)),
                 ("lineEnd true", note(1, True)),
                 ("lineStart 1.5", note(1.5, 2)),
                 ("lineEnd 1.5", note(1, 1.5)),
                 ("lineStart a text", note("1", 2)),
                 ("lineEnd null", note(1, None)),
                 ("lineStart a list", note([1], 2)),
                 ("an unknown side", note(1, 2, "right")),
                 ("a side that is a number", note(1, 2, 1)),
                 ("a side that is a list", note(1, 2, ["new"])))

    def test_a_diff_a_note_and_a_diagram_give_one_line_each(self):
        """Scenario: A diff, a note and a diagram with a missing field
        Fails when: a diff with no file, a note with no `lineEnd` or a diagram with no source ends in a traceback or hides one of the two others, or a line does not name its file or its chapter
        """
        no_file = without(placed(TOOL), "file")
        chapters = [chapter("S1, the skill and its tool",
                            placed(SKILL, without(note(13, 14), "lineEnd")), TOOL),
                    chapter(LIMIT_CHAPTER, LIMIT, no_file),
                    dict(chapter(PLAN_CHAPTER, TASKS), diagram={"kind": "mermaid"})]
        found = self.assertFaults(self.check(guide_of(chapters=chapters)), 3)
        (of_note,) = [line for line in found if names_path(line, SKILL)]
        self.assertIn("note", of_note)
        (of_diagram,) = [line for line in found if "diagram" in line]
        self.assertNamesChapter(of_diagram, PLAN_CHAPTER, 3)
        (of_diff,) = [line for line in found if line not in (of_note, of_diagram)]
        self.assertIn("file", of_diff)
        self.assertNamesChapter(of_diff, LIMIT_CHAPTER, 2)

    def test_a_diff_that_names_no_file_is_named_by_its_chapter(self):
        """Scenario: A diff, a note and a diagram with a missing field
        Fails when: a diff with no `file`, or whose `file` is `null`, a number, a list or an object, ends in a traceback, passes, or gives no line that names its chapter
        """
        for name, entry in [("none", without(placed(TOOL), "file"))] + [
                (repr(value), placed(value)) for value in (None, 7, [TOOL], {"path": TOOL})]:
            with self.subTest(file=name):
                self.assertFaultOfTheRest(self.check_rest(diffs=[entry]), "file")

    def test_a_note_with_no_whole_lines_or_an_unknown_side_is_named_by_its_file(self):
        """Scenario: A diff, a note and a diagram with a missing field
        Fails when: a note that lacks a line, whose line is `true` (which Python counts as 1), a fraction, a text, a list or `null`, or whose side is neither `new` nor `old`, ends in a traceback, passes, or gives no line that names its file
        """
        for name, made in self.BAD_NOTES:
            with self.subTest(note=name):
                done = self.check_note(made)
                self.assertNamesFile(done, TOOL)
                self.assertOneFault(done, "note")

    def test_a_diagram_with_no_source_is_named_by_its_chapter(self):
        """Scenario: A diff, a note and a diagram with a missing field
        Fails when: a diagram that is empty, lacks `source`, holds a source that is no text, or is itself a text, a list or `false` ends in a traceback, passes as a chapter with no diagram, or gives no line that names its chapter
        """
        for value in ({}, {"kind": "mermaid"}, {"kind": "mermaid", "source": None},
                      {"kind": "mermaid", "source": 7}, {"kind": "mermaid", "source": [MAP]},
                      MAP, [], False):
            with self.subTest(diagram=value):
                self.assertFaultOfTheRest(self.check_rest(diagram=value), "diagram")


class ATextThatIsMissing(BadlyBuiltCase):

    def test_a_guide_with_no_overview_text_is_named_at_each_kind(self):
        """Scenario: A text that is missing
        Fails when: a guide that lacks `overview` passes or ends in a traceback at a kind, where only a code review has its words counted, or `--later` excuses it
        """
        for kind in KINDS:
            for extra in ((), ("--later",)):
                with self.subTest(kind=kind, extra=extra):
                    self.assertOneFault(self.check(without(guide_of(kind), "overview"), PATCH,
                                                   kind, *extra), "overview")

    def test_an_overview_whose_text_is_no_text_is_named(self):
        """Scenario: A text that is missing
        Fails when: an overview that is `null`, a list or a text with no object around it, or whose `text` is missing, `null`, a number or a list ends in a traceback, passes, or gives no line that names the overview
        """
        for value in (None, [], overview_of(), {}, {"text": None}, {"text": 7},
                      {"text": [overview_of()]}):
            with self.subTest(overview=str(value)[:24]):
                self.assertOneFault(self.check(guide_of(overview=value)), "overview")

    def test_a_chapter_text_that_is_no_text_is_named_by_its_chapter(self):
        """Scenario: A text that is missing
        Fails when: a chapter whose text is a number, `null`, a list or an object that holds the text, as the overview of the guide is, ends in a traceback, passes, or gives no line that names the chapter
        """
        for value in (7, 0, None, [], {"text": CHAPTER_TEXT}):
            with self.subTest(text=value):
                self.assertFaultOfTheRest(self.check_rest(overview=value))


if __name__ == "__main__":
    unittest.main()
