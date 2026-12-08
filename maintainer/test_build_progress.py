"""Tests for slice S5 of the change build-apply-lessons: progress on the checklist.

The expected values come from the delta specs of the change: slice-build (requirement The
progress of the build, scenario The second of four slices closes) and plannotator-inbox
(requirements The checklist of a build holds one step per slice and A long build falls back to
one checklist step, scenarios A change with four slices and A change with too many slices); from
the design decision Progress on the checklist; and from the Done when line of S5: the text tests
find the step `Build: S<n>` with its states and its hash, the fallback to one `Build` step past
twelve, and the progress line in the message of a closed slice.

The seam is the text of skills/inbox/SKILL.md (the section `## The messages of a run`) and of
skills/slice-build/SKILL.md (the steps `### (d) Tests commit` and `### (g) Code commit`). No test
runs a session or `plannotator`.

The contract (the writer of the skill text follows it):

- A rule stands in one sentence. A sentence ends at a full stop, a question or exclamation mark,
  or at the end of a line (a list item is a sentence of its own). A test looks for one sentence
  that holds every key pattern of its rule, case ignored. A missing file or section reads as
  empty text, so each test fails on its assertion.
- The states of a checklist step are those of the Plannotator checklist: `todo`, `doing`,
  `done`. The step of a slice is named `Build: S<n>`, and the one step of the fallback `Build`.
- The progress line has the fixed form `S<n> of <total> done · <done>/<all> tasks`, written once
  in the section `## The messages of a run` of skills/inbox/SKILL.md. Filled for S2 of a change
  with four slices and sixteen tasks, seven of them done, it reads `S2 of 4 done · 7/16 tasks`.
- The counts of the line come from the CLI (`openspec instructions apply --json`), which step
  (g) of skills/slice-build/SKILL.md names in the sentence on the progress line.
"""

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INBOX = REPO_ROOT / "skills" / "inbox" / "SKILL.md"
SLICE_BUILD = REPO_ROOT / "skills" / "slice-build" / "SKILL.md"

PROGRESS_FORM = "S<n> of <total> done · <done>/<all> tasks"
SLICE_STEP = r"`Build: S<n>`"
# The one step of the fallback: `Build` with no slice after it.
BUILD_STEP = r"`Build`"
CHECKLIST = r"\bchecklist\b"
PER_SLICE = r"\b(per|each|every) slice\b|\bslices? of the build\b|\bone step (per|for each)\b"
TODO = r"`todo`|\bto do\b"
DOING = r"`doing`|\bdoing\b"
DONE = r"`done`|\bdone\b"
FIRST_TESTS_COMMIT = r"\bfirst tests commit\b"
CODE_COMMIT = r"\bcode commit\b"
HASH = r"\bhash\b"
NOTE = r"\bnotes?\b"
TWELVE = r"\btwelve\b|\b12\b"
IN_PLACE = r"\bin place of\b|\binstead\b|\bonly one\b|\bone step\b|\bfalls? back\b"
PROGRESS_LINE = r"\bprogress line\b"
MESSAGE = r"\bmessages?\b"
SLICE_CLOSES = r"\bslice closes\b|\bclosed slice\b|\bslice is closed\b|\bcloses a slice\b"
CLI = r"\bCLI\b|openspec instructions apply|`progress`"
STEP_OF_SLICE = SLICE_STEP + r"|\bchecklist\b|\bstep of the slice\b"


def read(path):
    path = Path(path)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def section(text, heading_pattern):
    """The text from the first heading that matches to the next heading of the same or higher level."""
    lines = text.splitlines()
    start = level = None
    for i, line in enumerate(lines):
        m = re.match(r"(#+)\s+(.*)", line)
        if start is None:
            if m and re.search(heading_pattern, m.group(2), re.I):
                start, level = i, len(m.group(1))
        elif m and len(m.group(1)) <= level:
            return "\n".join(lines[start:i])
    return "\n".join(lines[start:]) if start is not None else ""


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


class ChecklistOfABuildCase(unittest.TestCase):
    """Requirement: The checklist of a build holds one step per slice (scenario A change with
    four slices)."""

    def setUp(self):
        self.messages = section(read(INBOX), r"^The messages of a run$")

    def assertRule(self, *patterns):
        self.assertTrue(
            has_sentence(self.messages, *patterns),
            f"no sentence of `## The messages of a run` in skills/inbox/SKILL.md holds all of "
            f"{patterns}",
        )

    def test_the_checklist_holds_one_step_build_s_n_per_slice(self):
        self.assertRule(CHECKLIST, SLICE_STEP, PER_SLICE)

    def test_the_step_of_a_slice_not_started_is_to_do(self):
        # S3 and S4 of four slices are to do while S2 closes.
        self.assertRule(TODO, SLICE_STEP + r"|\bslices?\b|\bsteps?\b")

    def test_the_step_is_doing_from_the_first_tests_commit(self):
        self.assertRule(DOING, FIRST_TESTS_COMMIT)

    def test_the_step_is_done_at_the_code_commit_with_its_hash_in_the_note(self):
        # S2 closes with the code commit abc1234: `Build: S2` is done, abc1234 in its note.
        self.assertRule(DONE, CODE_COMMIT, HASH, NOTE)


class FallbackCase(unittest.TestCase):
    """Requirement: A long build falls back to one checklist step (scenario A change with too
    many slices)."""

    def setUp(self):
        self.messages = section(read(INBOX), r"^The messages of a run$")

    def assertRule(self, *patterns):
        self.assertTrue(
            has_sentence(self.messages, *patterns),
            f"no sentence of `## The messages of a run` in skills/inbox/SKILL.md holds all of "
            f"{patterns}",
        )

    def test_past_twelve_steps_one_step_build_takes_the_place_of_the_slice_steps(self):
        self.assertRule(TWELVE, BUILD_STEP, IN_PLACE)

    def test_the_note_of_the_one_build_step_holds_the_progress_line(self):
        self.assertRule(BUILD_STEP, NOTE, PROGRESS_LINE)


class ProgressLineCase(unittest.TestCase):
    """Requirement: The progress of the build (scenario The second of four slices closes), and
    the progress line in the message of a closed slice (scenario A change with four slices)."""

    def setUp(self):
        self.messages = section(read(INBOX), r"^The messages of a run$")
        self.g = section(read(SLICE_BUILD), r"^\(g\) Code commit$")

    def test_the_message_of_a_closed_slice_holds_the_progress_line(self):
        self.assertTrue(
            has_sentence(self.messages, MESSAGE, SLICE_CLOSES, PROGRESS_LINE),
            "no sentence of `## The messages of a run` puts the progress line in the message "
            "of a closed slice",
        )

    def test_the_progress_line_has_its_fixed_form(self):
        # Filled for S2 of four slices and sixteen tasks, seven done: `S2 of 4 done · 7/16 tasks`.
        self.assertIn(PROGRESS_FORM, self.messages,
                      "`## The messages of a run` does not give the form of the progress line")

    def test_the_counts_of_the_progress_line_come_from_the_cli(self):
        self.assertTrue(
            has_sentence(self.g, PROGRESS_LINE, CLI),
            "no sentence of step (g) in skills/slice-build/SKILL.md takes the counts of the "
            "progress line from the CLI",
        )


class SliceBuildStepsCase(unittest.TestCase):
    """Task 5.2: slice-build updates the step of the slice at the first tests commit and at the
    code commit."""

    def setUp(self):
        text = read(SLICE_BUILD)
        self.d = section(text, r"^\(d\) Tests commit$")
        self.g = section(text, r"^\(g\) Code commit$")

    def test_the_first_tests_commit_sets_the_step_of_the_slice_to_doing(self):
        self.assertTrue(
            has_sentence(self.d, DOING, r"\bfirst\b", STEP_OF_SLICE),
            "no sentence of step (d) sets the step of the slice to `doing` at its first tests "
            "commit",
        )

    def test_the_code_commit_sets_the_step_of_the_slice_to_done_with_its_hash(self):
        self.assertTrue(
            has_sentence(self.g, DONE, HASH, STEP_OF_SLICE),
            "no sentence of step (g) sets the step of the slice to `done` with the hash of the "
            "code commit",
        )


if __name__ == "__main__":
    unittest.main()
