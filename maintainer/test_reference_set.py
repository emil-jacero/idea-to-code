"""Tests for the full set of reference documents under docs/reference/.

The tests read the eight reference documents of the real repo and run
maintainer/check_tree.py and maintainer/check_page.py on it. The four phase documents
hold their 23 stages in the form and list them before the first stage, the one
conditional stage (Fix round of Verify) says when it runs, the documents link to the owning skill files, and
the eight documents hold the seven figures and five of the six Open notes of the old WORKFLOW.md (the sixth, on who starts the archive and
whether it runs before or after the pull request opens, is settled by Ship: archive
first, then push, then ready for review).
"""

import re
import subprocess
import sys
import unittest

from maintainer.test_phase_documents import (
    CHECK_PAGE,
    CONDITIONAL,
    PhaseDocumentOnRealRepo,
    frame_rows,
    sections_of,
)
from maintainer.test_reference_docs import (
    PHASES,
    REFERENCE,
    REPO_ROOT,
    run_check_tree,
)

# The eight documents (spec of merge-explore-propose, "Eight reference documents under
# docs/reference").
EIGHT = ("README.md", "idea.md", "build.md", "verify.md", "ship.md", "other-roads.md",
         "optional-parts.md", "setup.md")

# The seven figures of WORKFLOW.md (`diagrams/<name>.svg`), each in the document that the
# tasks give it (tasks 1, 3.2, 3.3, 4.4).
FIGURES = {
    "the-path": "README.md",
    "owner-decision": "README.md",
    "per-slice": "build.md",
    "disputed-test": "build.md",
    "fix-round": "verify.md",
    "track-question": "optional-parts.md",
    "slice-without-specs": "optional-parts.md",
}

# Five Open notes of WORKFLOW.md, each by a phrase of its own words, and the document
# whose source section holds it (Step 2 -> propose, now idea; Step 4 -> verify; chapter 4
# -> optional-parts; chapter 5 -> setup). The note of Step 5 on the archive is settled by
# Ship (design.md of merge-explore-propose, "Ship marks the draft ready").
OPEN_NOTES = (
    ("One split is tentative", "idea.md"),
    ("code review", "verify.md"),
    ("track question", "optional-parts.md"),
    ("Done when", "optional-parts.md"),
    ("workflow list", "setup.md"),
)

# The sections of chapters 3 to 5 of WORKFLOW.md, as tasks 4.3 to 4.5 name them; each
# has a heading in its topic document.
TOPIC_SECTIONS = {
    "other-roads.md": ("small change", "bug", "outside a change"),
    "optional-parts.md": ("enhancement store", "tracker issue", "many repos",
                          "release rules", "without specs", "owner gates"),
    "setup.md": ("what a repo needs", "skills", "profile"),
}

SKILL_LINK = re.compile(r"\]\(\.\./\.\./skills/([^/)#\s]+)/([^)#\s]+)")
OPEN_NOTE = re.compile(r"^\*\*Open:\*\*")


def read(name):
    path = REPO_ROOT / REFERENCE / name
    if not path.is_file():
        raise AssertionError("%s is absent" % path.relative_to(REPO_ROOT).as_posix())
    return path.read_text(encoding="utf-8")


def open_notes(text):
    """The Open notes of a document: the text of each blockquote that starts `**Open:**`."""
    notes, note = [], None
    for line in text.splitlines():
        body = re.sub(r"^>\s?", "", line.strip()) if line.startswith(">") else None
        if body is not None and OPEN_NOTE.match(body):
            note = [body]
            notes.append(note)
        elif body is not None and note is not None and body:
            note.append(body)
        else:
            note = None
    return [" ".join(note) for note in notes]


def run_check_page():
    return subprocess.run([sys.executable, "-I", "-B", str(CHECK_PAGE)], cwd=REPO_ROOT,
                          capture_output=True, text=True, check=False)


class TestPhaseDocumentsOnRealRepo(PhaseDocumentOnRealRepo, unittest.TestCase):
    """The four real phase documents; check_tree.py passes on the real repo."""

    def test_each_phase_document_holds_its_stages_in_order(self):
        """Scenario: Each phase document holds its stages in order (all four)."""
        # Scenario: Each phase document holds its stages in order
        # Fails when: one of the four phase documents holds stage sections other than those of the stage table, such as Trouble as stage 5 of build.md
        self.assertEqual(len(PHASES), 4)
        self.assertEqual(sum(len(stages) for _, stages in PHASES), 23)
        for phase, _ in PHASES:
            with self.subTest(phase=phase):
                self.assertPhaseInForm(phase)
        res = run_check_tree()
        for phase, _ in PHASES:
            self.assertNoFailIn(res, phase)
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_each_phase_document_lists_its_stages_before_the_first_stage(self):
        """Scenario: Each phase document lists its stages before the first stage."""
        for phase, _ in PHASES:
            with self.subTest(phase=phase):
                self.assertStageListInForm(phase)
        res = run_check_tree()
        for phase, _ in PHASES:
            self.assertNoFailIn(res, phase)
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_the_conditional_stages_name_their_condition(self):
        """Scenario: The conditional stages name their condition.

        Over the 23 stages of the four phase documents, the one `Runs` row that starts with
        `Only when` is that of Fix round of Verify; each other `Runs` row, each row of build.md
        and of idea.md among them, starts with `Always` (spec of build-stages-and-tests).
        """
        # Scenario: The conditional stages name their condition
        # Fails when: a stage other than Fix round of Verify, such as a stage of build.md, has a `Runs` row that starts with `Only when`
        conditional, other = set(), {}
        for phase, _ in PHASES:
            for _, stage, lines in sections_of(self.read(phase)):
                rows = dict(frame_rows(lines))
                runs = rows.get("Runs", "")
                if runs.startswith("Only when"):
                    conditional.add((phase, stage))
                elif not runs.startswith("Always"):
                    other[(phase, stage)] = runs
        self.assertEqual(conditional, CONDITIONAL)
        self.assertEqual(other, {}, "Runs rows that start with neither `Always` nor "
                                    "`Only when`")
        res = run_check_tree()
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)


class TestReferenceSetOnRealRepo(unittest.TestCase):
    """The eight real reference documents together."""

    def texts(self):
        return {name: read(name) for name in EIGHT}

    def test_the_reference_documents_link_to_the_owning_skill_files(self):
        """Scenario: The reference documents link to the owning skill files.

        Over the eight documents: links to at least four files under `skills/` in at least
        three skill folders, and check_tree.py passes.
        """
        texts = self.texts()
        files = set()
        for text in texts.values():
            files.update(SKILL_LINK.findall(text))
        folders = {folder for folder, _ in files}
        self.assertGreaterEqual(len(files), 4, "skill files linked: %r" % sorted(files))
        self.assertGreaterEqual(len(folders), 3, "skill folders linked: %r" % sorted(folders))
        for folder, rest in files:
            with self.subTest(target="skills/%s/%s" % (folder, rest)):
                self.assertTrue((REPO_ROOT / "skills" / folder / rest).is_file())
        res = run_check_tree()
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)

    def test_the_eight_documents_hold_the_seven_figures(self):
        """Done when of S4: the eight documents hold all seven figures of WORKFLOW.md."""
        texts = self.texts()
        for name, document in FIGURES.items():
            with self.subTest(figure=name):
                self.assertRegex(
                    texts[document],
                    r"!\[[^\]]+\]\(\.\./\.\./diagrams/%s\.svg\)" % re.escape(name),
                    "%s has no figure `../../diagrams/%s.svg` with a caption"
                    % (document, name))

    def test_the_eight_documents_hold_the_five_open_notes(self):
        """Done when of S4: the eight documents hold the Open notes of WORKFLOW.md that
        the flow has not settled."""
        texts = self.texts()
        notes = {name: open_notes(text) for name, text in texts.items()}
        carried = [note for found in notes.values() for note in found
                   if "test strategy" not in note]
        self.assertGreaterEqual(len(carried), 5,
                                "Open notes besides the test strategy: %r" % carried)
        for phrase, document in OPEN_NOTES:
            with self.subTest(note=phrase):
                self.assertTrue(any(phrase in note for note in notes[document]),
                                "%s holds no Open note on `%s`; its notes: %r"
                                % (document, phrase, notes[document]))

    def test_ship_closes_with_after_main(self):
        """Done when of S4 (After main): ship.md, written from pull-request-and-archive.md,
        closes with it."""
        headings = [line.strip() for line in read("ship.md").splitlines()
                    if line.startswith("## ")]
        self.assertTrue(headings, "ship.md has no `## ` heading")
        self.assertEqual(headings[-1], "## After main")

    def test_each_topic_section_has_a_place(self):
        """Done when of S4 (chapters 3 to 5): each section has a heading in its document."""
        for document, sections in TOPIC_SECTIONS.items():
            headings = [line.lower() for line in read(document).splitlines()
                        if re.match(r"^#{2,4} ", line)]
            for section in sections:
                with self.subTest(document=document, section=section):
                    self.assertTrue(any(section in heading for heading in headings),
                                    "%s has no heading on `%s`; headings: %r"
                                    % (document, section, headings))

    def test_check_tree_and_check_page_pass_on_the_eight_documents(self):
        """Done when of S4: the eight documents exist, check_tree.py and check_page.py pass."""
        missing = [name for name in EIGHT if not (REPO_ROOT / REFERENCE / name).is_file()]
        self.assertEqual(missing, [], "absent reference documents")
        res = run_check_tree()
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        page = run_check_page()
        self.assertEqual(page.returncode, 0, msg=page.stdout + page.stderr)


if __name__ == "__main__":
    unittest.main()
