"""Tests of the docs checks by machine, slice S4 of verify-passes-and-findings.

Seam: the command line of the verify record tool, `skills/slice-build/findings.py docs --change
<name> --base <branch>`, run as a command on the change folder `openspec/changes/upload/` of a
temporary git repo (design.md, seam map, row The docs checks by machine). Git and the file system
are real. The temporary repo is RepoCase of maintainer/test_debt.py, with `repo.adr_folder:
"docs/decisions"` in its `i2c.yaml`, and DocsCase below adds the working branch: `main` holds
`docs/old-guide.md` and `docs/setup.md` at the merge base, the working branch `upload` holds the
design of the change, and `main` adds `docs/news.md` after the branch left it.

Expected values come from the docs-pass spec of the change (requirement Verify finds a retired
name and a link to a removed doc by machine) and from the interface sheet of design.md, The docs
checks by machine:

- The retired names: each item of `### Retired` under `## Docs` of the design; an item that holds
  a code span gives the text of the span, and any other item gives its whole text. `none` gives
  nothing.
- The removed docs: each item of `### Removed`, a path or a path with `#<heading>`, and each doc
  that the diff from the merge base deletes.
- A living doc: a file that git tracks, that reads as UTF-8 and that holds no NUL byte, except the
  archive of changes (`openspec/changes/archive/`), the ADR folder (`repo.adr_folder`),
  `CHANGELOG.md`, the change folder, each main spec `openspec/specs/<capability>/spec.md` that
  a delta of the change names, and each file that matches a pattern of `repo.commands.test_files`
  (the delta spec, after findings F61 and F62 of verify pass 2). With no
  `repo.commands.test_files`, no file is left out as a test file.
- Output: one line per hit, `<path>:<line>: retired name <name>` or `<path>:<line>: link to
  removed <target>`; a link is an inline Markdown link whose target resolves, from its file, to a
  removed doc or section.
- Exit codes: 0 with no hit, 1 with a hit, 2 a refusal: a change folder with no design or no
  `## Docs` section. A refusal is one line on stderr that starts with `findings:`.

The contract that these tests read beyond the interface sheet (the code writer follows it):

- The hits stand on stdout, one line per hit and no other line; an empty line is ignored, and the
  order of the lines is free.
- `<path>` is the path of the file from the root of the repo, with `/`; `<line>` counts from 1.
- `<name>` is the retired name as its item gives it, with no marks of a code span.
- `<target>` is the removed doc or section as the repo names it: the path of the doc from the
  root of the repo, and for a removed section `<path>#<heading>` as `### Removed` writes it. A
  link reaches a removed section when it resolves to that path and its fragment is the
  `<heading>` of the item. A link to a removed section's doc with no fragment, or with another
  fragment, reaches a doc that is not removed.
- An item of `### Removed` is a list item that holds the path, or the path with `#<heading>`, as
  plain text. A link with only a fragment, `(#<heading>)`, resolves to the file that holds it.
- A doc that the diff deletes is a file that the diff from `git merge-base <branch> HEAD` to
  `HEAD` deletes; each test commits its files on the working branch.
- A retired name is matched as written: these tests put it in a doc in the same letters, and
  never in another case or inside another word.
- A delta of the change names a main spec when the change folder holds
  `specs/<capability>/spec.md`; the deltas of these tests hold `## MODIFIED Requirements`.
- A refusal names the missing section with the word `Docs`, and a missing design with the word
  `design`.
- A crash is a run whose stderr holds a Python traceback.
- A pattern of `repo.commands.test_files` matches a path from the root of the repo as the test lock
  and the tests commits match it (`matches` of `skills/slice-build/runner.py`; CHECKS.md, Test
  lock at verify): a pattern with a slash matches the whole path from the root, a `*` stops at a
  slash, `**/` stands for any folders or none, and a pattern with no slash matches the name of a
  file in any folder. The `i2c.yaml` of DocsCase holds the one pattern `tests/test_*.py` of
  RepoCase; a test of a test file writes its own patterns there.

Each test names its scenario and the wrong behaviour that makes it fail, in a `Scenario:` and a
`Fails when:` line.
"""

import json
import re
import unittest

from maintainer.test_debt import RepoCase
from maintainer.test_findings import BASE, CHANGE, FINDINGS

DESIGN = "openspec/changes/%s/design.md" % CHANGE
ADR_FOLDER = "docs/decisions"
ARCHIVED = "openspec/changes/archive/2026-11-01-rename-the-stages/proposal.md"

OLD_GUIDE = "# Old guide\n\nThe steps of an upload, as they were.\n"
SETUP_PAGE = "# Setup\n\n## Usage\n\nRun the setup command.\n"
NEWS = "# News\n\nThe news of the repo.\n"

DESIGN_HEAD = """\
# Design

## Context

The change renames the stages of verify.

"""

# A section after `## Docs`, with a list item that holds a code span: no retired name.
DESIGN_TAIL = """\
## Slices

### S1: The stages
Delivers: A stage of verify
Seam: The skill texts

- Done when: the skill names `Reading checks`.
"""


# The `repo.commands.test_files` of RepoCase's `i2c.yaml`, which a test of a test file replaces.
REPO_TEST_FILES = '    test_files:\n      - "tests/test_*.py"\n'

# `maintainer/test_runner.py` of the scenario A retired name in a test file: a test whose text
# names the retired stage `Repo checks`, on line 6, as the old stage that the runner refuses.
TEST_RUNNER = ("import unittest", "", "", "class TheOldStage(unittest.TestCase):",
               "    def test_the_runner_refuses_the_old_stage(self):",
               "        self.assertRefused(self.run_stage(\"Repo checks\"))")


def listed(items):
    """The body of a list of the Docs section: one list item per item, or `none`."""
    return "\n".join("- " + item for item in items) if items else "none"


def docs_section(retired, removed):
    return ("## Docs\n\nSettled at Slices and tests.\n\n"
            "### New\n\n- The stages, in `docs/reference/verify.md`.\n\n"
            "### Changed\n\n- The stages of verify: search `Mechanical checks`.\n\n"
            "### Retired\n\n%s\n\n### Removed\n\n%s\n\n" % (listed(retired), listed(removed)))


def design(retired, removed):
    return DESIGN_HEAD + docs_section(retired, removed) + DESIGN_TAIL


def verify_reference():
    """`docs/reference/verify.md` of the scenario: the words `Repo checks` on line 53 alone."""
    lines = ["# Verify", ""]
    lines += ["Line %d tells the reader how verify runs." % number for number in range(3, 53)]
    lines += ["The stage Repo checks runs the commands of the repo.", "", "## The stages", "",
              "Each stage runs in its order."]
    return "\n".join(lines) + "\n"


def hit_lines(done):
    return sorted(line.strip() for line in done.stdout.splitlines() if line.strip())


class DocsCase(RepoCase):
    """RepoCase with `repo.adr_folder: "docs/decisions"` and the working branch `upload`. At the
    merge base `main` holds `docs/old-guide.md` and `docs/setup.md` (with a section `## Usage` and
    no section `## Flags`); the branch holds the design of the change, whose list Retired holds
    `Repo checks` and whose list Removed holds `none`; after the branch left it, `main` adds
    `docs/news.md`, which the branch does not hold. No file of the tree holds `Repo checks` but the
    design."""

    def config(self):
        return super().config().replace(
            "repo:\n", "repo:\n  adr_folder: %s\n" % json.dumps(ADR_FOLDER), 1)

    def setUp(self):
        super().setUp()
        self.write("docs/old-guide.md", OLD_GUIDE)
        self.write("docs/setup.md", SETUP_PAGE)
        self.merge_base = self.commit("docs: add the old guide and the setup page")
        self.git("checkout", "-q", "-b", CHANGE)
        self.plan()
        self.commit("docs(openspec): plan the change")
        self.git("checkout", "-q", BASE)
        self.write("docs/news.md", NEWS)
        self.commit("docs: add the news on main")
        self.git("checkout", "-q", CHANGE)

    def plan(self, retired=("`Repo checks`",), removed=()):
        self.write(DESIGN, design(retired, removed))

    def lines(self, rel, *lines):
        self.write(rel, "\n".join(lines) + "\n")

    def write_bytes(self, rel, data):
        path = self.repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

    def remove(self, rel):
        (self.repo / rel).unlink()

    def check_docs(self):
        return self.tool(FINDINGS, "docs", "--change", CHANGE, "--base", BASE)

    def shown(self, done):
        return "exit %s\nstdout:\n%s\nstderr:\n%s" % (
            done.returncode, done.stdout[-3000:], done.stderr[-3000:])

    def assertHits(self, done, *expected):
        """Exit 1, and the lines of stdout are the expected hits, each once."""
        self.assertEqual((done.returncode, hit_lines(done)), (1, sorted(expected)),
                         self.shown(done))

    def assertNoHit(self, done):
        """Exit 0, and stdout holds no line."""
        self.assertEqual((done.returncode, hit_lines(done)), (0, []), self.shown(done))

    def assertRefused(self, done, names):
        """Exit 2, and stderr is one line that starts with `findings:` and matches `names`."""
        lines = [line for line in done.stderr.splitlines() if line.strip()]
        self.assertEqual(done.returncode, 2, self.shown(done))
        self.assertTrue(len(lines) == 1 and lines[0].startswith("findings:"),
                        "stderr is not one line that starts with findings:\n" + self.shown(done))
        self.assertRegex(lines[0], names, "the refusal does not name what is missing\n"
                         + self.shown(done))

    def assertNoCrash(self, done):
        self.assertNotIn("Traceback", done.stderr, self.shown(done))


# ---------------------------------------------------------------------------
# docs-pass: Verify finds a retired name and a link to a removed doc by machine
# ---------------------------------------------------------------------------


class ARetiredNameInALivingDoc(DocsCase):

    def test_the_retired_name_on_line_53_of_the_verify_reference_is_printed(self):
        # Scenario: A retired name in a living doc
        # Fails when: the words `Repo checks` of the list Retired on line 53 of `docs/reference/verify.md` print no one line `docs/reference/verify.md:53: retired name Repo checks`, or the run exits other than 1
        self.write("docs/reference/verify.md", verify_reference())
        self.commit("docs: describe the stages")
        self.assertHits(self.check_docs(), "docs/reference/verify.md:53: retired name Repo checks")

    def test_each_line_that_holds_a_retired_name_is_a_hit_of_its_own(self):
        # Scenario: A retired name in a living doc
        # Fails when: a living doc that holds a retired name on two lines gives one hit for the doc, or the hits of a second doc are lost
        self.lines("docs/stages.md", "# Stages", "Repo checks run first.", "", "",
                   "After the Repo checks, the readers run.")
        self.lines("README.md", "# Upload", "", "Verify starts with the Repo checks.")
        self.commit("docs: name the stages")
        self.assertHits(self.check_docs(),
                        "docs/stages.md:2: retired name Repo checks",
                        "docs/stages.md:5: retired name Repo checks",
                        "README.md:3: retired name Repo checks")

    def test_an_item_with_a_code_span_gives_the_text_of_the_span(self):
        # Scenario: A retired name in a living doc
        # Fails when: an item of `### Retired` that holds a code span gives its whole text as the name, not the text of the span
        self.plan(retired=("`Repo checks`, the old name of the second stage",))
        self.lines("docs/stages.md", "# Stages", "", "Repo checks ran the commands.")
        self.commit("docs: name the old stage")
        self.assertHits(self.check_docs(), "docs/stages.md:3: retired name Repo checks")

    def test_an_item_with_no_code_span_gives_its_whole_text(self):
        # Scenario: A retired name in a living doc
        # Fails when: an item of `### Retired` with no code span gives a part of its text as the name, so a line with only that part is printed, or the whole text is not found
        self.plan(retired=("Stage 3 Review",))
        self.lines("docs/stages.md", "# Stages", "", "Stage 3 reads the diff.",
                   "The Stage 3 Review reads the diff once more.")
        self.commit("docs: name the third stage")
        self.assertHits(self.check_docs(), "docs/stages.md:4: retired name Stage 3 Review")

    def test_a_list_retired_of_none_gives_no_name(self):
        # Scenario: A retired name in a living doc
        # Fails when: the word `none` of an empty list Retired is searched as a retired name, or a name is searched that the list does not hold
        self.plan(retired=(), removed=())
        self.lines("docs/stages.md", "# Stages", "", "none of the stages is retired.",
                   "Repo checks keep their name in this change.")
        self.commit("docs: name the stages")
        self.assertNoHit(self.check_docs())

    def test_only_the_items_of_retired_give_names(self):
        # Scenario: A retired name in a living doc
        # Fails when: a code span or an item of `### New`, of `### Changed` or of a section after `## Docs` is searched as a retired name
        self.lines("docs/stages.md", "# Stages", "",
                   "Mechanical checks run first, as docs/reference/verify.md says.",
                   "Reading checks run next.", "Repo checks was the old name.")
        self.commit("docs: name the new stages")
        self.assertHits(self.check_docs(), "docs/stages.md:5: retired name Repo checks")

    def test_a_list_retired_under_another_section_gives_no_name_beside_the_docs_section(self):
        # Scenario: A retired name in a living doc
        # Fails when: a `### Retired` list under a section other than `## Docs` is read as well as, or in place of, the list Retired of the Docs section
        self.write(DESIGN, DESIGN_HEAD + "## Notes\n\n### Retired\n\n- `Intake`\n\n"
                   + docs_section(("`Repo checks`",), ()) + DESIGN_TAIL)
        self.lines("docs/stages.md", "# Stages", "", "Intake runs first.",
                   "Repo checks was the old name.")
        self.commit("docs: name the stages")
        self.assertHits(self.check_docs(), "docs/stages.md:4: retired name Repo checks")

    def test_a_tracked_text_file_that_is_not_markdown_is_a_living_doc(self):
        # Scenario: A retired name in a living doc
        # Fails when: a tracked text file in a form other than Markdown, such as an `.adoc` page or a Python file, is left out of the living docs
        self.lines("docs/manual.adoc", "= Manual", "", "Repo checks run the commands.")
        self.lines("src/stages.py", "# The stages of verify.",
                   "STAGES = [\"Intake\", \"Repo checks\"]")
        self.commit("feat(stages): name the stages")
        self.assertHits(self.check_docs(),
                        "docs/manual.adoc:3: retired name Repo checks",
                        "src/stages.py:2: retired name Repo checks")

    def test_a_file_that_git_does_not_track_is_no_living_doc(self):
        # Scenario: A retired name in a living doc
        # Fails when: a file of the working tree that git does not track is searched as a living doc
        self.lines("README.md", "# Upload", "", "Verify starts with the Repo checks.")
        self.commit("docs: name the first stage")
        self.lines("docs/draft.md", "# Draft", "", "Repo checks, in a draft that is not added.")
        self.assertHits(self.check_docs(), "README.md:3: retired name Repo checks")


class ALinkToARemovedDoc(DocsCase):

    def test_a_link_of_the_readme_to_a_doc_that_the_diff_deletes_is_printed(self):
        # Scenario: A link to a removed doc
        # Fails when: a link of the README to a doc that the diff from the merge base deletes prints no line that names the README, the line of the link and the deleted doc
        self.remove("docs/old-guide.md")
        self.lines("README.md", "# Upload", "", "See [the old guide](docs/old-guide.md) for the steps.")
        self.commit("docs: remove the old guide")
        self.assertHits(self.check_docs(), "README.md:3: link to removed docs/old-guide.md")

    def test_a_link_to_a_doc_of_the_list_removed_is_printed(self):
        # Scenario: A link to a removed doc
        # Fails when: a doc of the list `### Removed` counts as removed only when the diff deletes it, so a link to it that the list names is not printed
        self.plan(removed=("docs/install.md",))
        self.lines("README.md", "# Upload", "", "Read [the install page](docs/install.md) first.")
        self.commit("docs: plan the removed install page")
        self.assertHits(self.check_docs(), "README.md:3: link to removed docs/install.md")

    def test_a_link_to_a_removed_section_is_printed_and_a_link_to_the_rest_of_its_doc_is_not(self):
        # Scenario: A link to a removed doc
        # Fails when: a link to a removed section `<path>#<heading>` is not printed, or a link to another section of its doc or to the doc as a whole is printed as a link to the removed section
        self.plan(removed=("docs/setup.md#flags",))
        self.lines("README.md", "# Upload", "",
                   "The [flags of setup](docs/setup.md#flags) are gone.",
                   "The [usage of setup](docs/setup.md#usage) stays.",
                   "The [setup page](docs/setup.md) stays.")
        self.commit("docs: plan the removed flags section")
        self.assertHits(self.check_docs(), "README.md:3: link to removed docs/setup.md#flags")

    def test_a_link_with_only_a_fragment_resolves_to_its_own_file(self):
        # Scenario: A link to a removed doc
        # Fails when: a link `(#<heading>)` in a doc is not resolved to that doc, so a link to a removed section of its own file is missed
        self.plan(removed=("docs/setup.md#flags",))
        self.lines("docs/setup.md", "# Setup", "", "## Usage", "",
                   "Run the setup command. The [flags](#flags) are gone.")
        self.commit("docs: plan the removed flags section")
        self.assertHits(self.check_docs(), "docs/setup.md:5: link to removed docs/setup.md#flags")

    def test_a_link_resolves_from_the_folder_of_its_own_file(self):
        # Scenario: A link to a removed doc
        # Fails when: a link is matched to a removed doc by its text or by the name of its file, not by the path that it resolves to from the folder of its own file
        self.remove("docs/old-guide.md")
        self.lines("docs/index.md", "# Docs", "", "- [The old guide](old-guide.md)",
                   "- [The old guide again](./old-guide.md)")
        self.lines("docs/reference/notes.md", "# Notes", "",
                   "Read [the old guide](../old-guide.md) first.")
        self.lines("README.md", "# Upload", "",
                   "The [guide at the root](old-guide.md) is another page.")
        self.commit("docs: remove the old guide")
        self.assertHits(self.check_docs(),
                        "docs/index.md:3: link to removed docs/old-guide.md",
                        "docs/index.md:4: link to removed docs/old-guide.md",
                        "docs/reference/notes.md:3: link to removed docs/old-guide.md")

    def test_a_doc_that_the_base_added_after_the_branch_left_it_is_not_removed(self):
        # Scenario: A link to a removed doc
        # Fails when: the deleted docs are read from a diff against the tip of the base branch, not from the merge base, so a doc that the base added after the working branch left it counts as removed
        self.remove("docs/old-guide.md")
        self.lines("README.md", "# Upload", "", "The [news](docs/news.md) of main.",
                   "See [the old guide](docs/old-guide.md).")
        self.commit("docs: remove the old guide")
        self.assertHits(self.check_docs(), "README.md:4: link to removed docs/old-guide.md")

    def test_a_removed_doc_named_in_text_and_not_in_an_inline_link_is_no_hit(self):
        # Scenario: A link to a removed doc
        # Fails when: a path of a removed doc that stands in prose or in a code span, and in no inline Markdown link, is printed as a link to it
        self.remove("docs/old-guide.md")
        self.lines("README.md", "# Upload", "",
                   "The old guide was docs/old-guide.md, and it is gone.",
                   "Its path was `docs/old-guide.md`.",
                   "Read [the old guide](docs/old-guide.md) no more.")
        self.commit("docs: remove the old guide")
        self.assertHits(self.check_docs(), "README.md:5: link to removed docs/old-guide.md")


class ARetiredNameInARecord(DocsCase):

    def test_a_retired_name_only_in_the_records_gives_nothing(self):
        # Scenario: A retired name in a record
        # Fails when: a retired name that stands only in the archive of changes, the ADR folder of `repo.adr_folder`, `CHANGELOG.md` or the change folder is printed, or the run exits other than 0
        self.lines(ARCHIVED, "# Proposal", "", "Rename the Repo checks.")
        self.lines(ADR_FOLDER + "/0001-name-the-stages.md", "# Name the stages", "",
                   "Repo checks becomes Mechanical checks.")
        self.lines("CHANGELOG.md", "# Changelog", "", "## 0.1.0", "",
                   "- Repo checks run the commands.")
        self.lines("openspec/changes/upload/notes.md", "# Notes", "",
                   "Repo checks is the old name.")
        self.commit("docs: record the old name")
        self.assertNoHit(self.check_docs())

    def test_the_archive_is_left_out_and_another_change_folder_is_read(self):
        # Scenario: A retired name in a record
        # Fails when: the whole of `openspec/changes/` is left out with the archive, so the folder of another change, which is no record of this change, is not read
        self.lines(ARCHIVED, "# Proposal", "", "Rename the Repo checks.")
        self.lines("openspec/changes/next-change/proposal.md", "# Proposal", "",
                   "The Repo checks stay as they are.")
        self.commit("docs(openspec): propose the next change")
        self.assertHits(self.check_docs(),
                        "openspec/changes/next-change/proposal.md:3: retired name Repo checks")

    def test_the_adr_folder_is_left_out_and_a_file_beside_it_is_read(self):
        # Scenario: A retired name in a record
        # Fails when: the ADR folder is left out by a prefix of its path, so a file beside it whose name starts with the name of the folder is not read
        self.lines(ADR_FOLDER + "/0001-name-the-stages.md", "# Name the stages", "",
                   "Repo checks becomes Mechanical checks.")
        self.lines("docs/decisions-howto.md", "# How to write a decision", "",
                   "Name the stage, as in Repo checks.")
        self.commit("docs: record the old name")
        self.assertHits(self.check_docs(), "docs/decisions-howto.md:3: retired name Repo checks")

    def test_a_folder_of_decisions_that_repo_adr_folder_does_not_name_is_read(self):
        # Scenario: A retired name in a record
        # Fails when: the ADR folder is a fixed name such as `adr/` or `docs/adr/`, not the folder that `repo.adr_folder` of `i2c.yaml` names
        self.lines(ADR_FOLDER + "/0001-name-the-stages.md", "# Name the stages", "",
                   "Repo checks becomes Mechanical checks.")
        self.lines("adr/0001-stages.md", "# Stages", "", "Repo checks run first.")
        self.lines("docs/adr/0001-stages.md", "# Stages", "", "Repo checks run first.")
        self.commit("docs: keep two old folders")
        self.assertHits(self.check_docs(),
                        "adr/0001-stages.md:3: retired name Repo checks",
                        "docs/adr/0001-stages.md:3: retired name Repo checks")

    def test_the_changelog_is_left_out_and_the_readme_beside_it_is_read(self):
        # Scenario: A retired name in a record
        # Fails when: a retired name in `CHANGELOG.md` at the root of the repo is printed, or the README beside it is not read
        self.lines("CHANGELOG.md", "# Changelog", "", "## 0.1.0", "",
                   "- Repo checks run the commands.")
        self.lines("README.md", "# Upload", "", "Verify starts with the Repo checks.")
        self.commit("docs: name the first stage")
        self.assertHits(self.check_docs(), "README.md:3: retired name Repo checks")

    def test_the_change_folder_is_left_out_and_a_folder_whose_name_starts_with_its_name_is_read(self):
        # Scenario: A retired name in a record
        # Fails when: the change folder is left out by a prefix of its path, so the folder of another change whose name starts with the name of this change is not read
        self.lines("openspec/changes/upload/notes.md", "# Notes", "",
                   "Repo checks is the old name.")
        self.lines("openspec/changes/upload-later/proposal.md", "# Proposal", "",
                   "The Repo checks stay as they are.")
        self.commit("docs(openspec): propose a later change")
        self.assertHits(self.check_docs(),
                        "openspec/changes/upload-later/proposal.md:3: retired name Repo checks")


class ARetiredNameInAMainSpecWithADelta(DocsCase):

    def delta(self, capability):
        self.lines("openspec/changes/%s/specs/%s/spec.md" % (CHANGE, capability),
                   "## MODIFIED Requirements", "", "### Requirement: The first stage",
                   "Mechanical checks SHALL run first.")

    def main_spec(self, capability):
        self.lines("openspec/specs/%s/spec.md" % capability, "# %s Specification" % capability,
                   "", "## Requirements", "", "### Requirement: The first stage",
                   "Repo checks SHALL run first.")

    def test_the_main_spec_of_a_delta_is_left_out_and_a_main_spec_with_no_delta_is_read(self):
        # Scenario: A retired name in a main spec with a delta
        # Fails when: a main spec that a delta of the change modifies is searched, or every main spec is left out with it, so a main spec that no delta names is not read
        self.delta("verify")
        self.main_spec("verify")
        self.main_spec("setup")
        self.commit("docs(openspec): modify the spec of verify")
        self.assertHits(self.check_docs(), "openspec/specs/setup/spec.md:6: retired name Repo checks")

    def test_a_main_spec_whose_capability_starts_with_the_name_of_a_delta_is_read(self):
        # Scenario: A retired name in a main spec with a delta
        # Fails when: a main spec is left out because the name of its capability starts with the name of a capability that a delta of the change names
        self.delta("verify")
        self.main_spec("verify")
        self.main_spec("verify-stages")
        self.commit("docs(openspec): modify the spec of verify")
        self.assertHits(self.check_docs(),
                        "openspec/specs/verify-stages/spec.md:6: retired name Repo checks")


class ADesignWithNoDocsSection(DocsCase):

    def test_a_design_with_no_docs_section_is_refused_and_the_refusal_names_it(self):
        # Scenario: A design with no Docs section
        # Fails when: a design with no `## Docs` section is not refused with exit 2 and one line that names the missing section, or a design that holds the section is refused too
        self.assertNoHit(self.check_docs())
        self.write(DESIGN, DESIGN_HEAD + DESIGN_TAIL)
        self.commit("docs(openspec): drop the docs section")
        self.assertRefused(self.check_docs(), re.compile(r"(?<![\w-])Docs(?![\w-])"))

    def test_a_list_retired_outside_the_docs_section_does_not_stand_for_it(self):
        # Scenario: A design with no Docs section
        # Fails when: a `### Retired` list under a section other than `## Docs` is read in place of the missing section, so the run gives its hits and is not refused
        self.lines("README.md", "# Upload", "", "Verify starts with the Repo checks.")
        self.commit("docs: name the first stage")
        self.assertHits(self.check_docs(), "README.md:3: retired name Repo checks")
        self.write(DESIGN, DESIGN_HEAD + "## Notes\n\n### Retired\n\n- `Repo checks`\n\n"
                   + DESIGN_TAIL)
        self.commit("docs(openspec): move the list of retired names")
        self.assertRefused(self.check_docs(), re.compile(r"(?<![\w-])Docs(?![\w-])"))

    def test_a_change_folder_with_no_design_is_refused_and_the_refusal_names_the_design(self):
        # Scenario: A design with no Docs section
        # Fails when: a change folder with no `design.md` is not refused with exit 2 and one line that names the missing design
        self.assertNoHit(self.check_docs())
        self.remove(DESIGN)
        self.commit("docs(openspec): drop the design")
        self.assertRefused(self.check_docs(), re.compile(r"design", re.I))


class ATestFileCase(DocsCase):
    """DocsCase whose test names the patterns of `repo.commands.test_files` itself."""

    def name_test_files(self, *patterns):
        """Write `i2c.yaml` with `repo.commands.test_files` holding `patterns`; with no pattern,
        `i2c.yaml` names no `repo.commands.test_files`. The test commits it with its files."""
        config = self.config()
        self.assertIn(REPO_TEST_FILES, config)
        listed_patterns = "".join("      - %s\n" % json.dumps(p) for p in patterns)
        self.write("i2c.yaml", config.replace(
            REPO_TEST_FILES, "    test_files:\n" + listed_patterns if patterns else ""))


class ARetiredNameInATestFile(ATestFileCase):

    def test_a_test_file_that_names_a_retired_name_gives_nothing_and_every_other_living_doc_is_read(self):
        # Scenario: A retired name in a test file
        # Fails when: `maintainer/test_runner.py`, which matches `maintainer/test_*.py` of `repo.commands.test_files`, gives a hit for the retired name in the text of its test, or the README or a file beside it that the pattern does not match (`maintainer/run_tests.py`, `maintainer/test_notes.md`) is left out with it
        self.name_test_files("maintainer/test_*.py")
        self.lines("maintainer/test_runner.py", *TEST_RUNNER)
        self.lines("maintainer/run_tests.py", "# Runs each test module.",
                   "# The Repo checks ran them once.")
        self.lines("maintainer/test_notes.md", "# Notes on the tests", "",
                   "The Repo checks had tests of their own.")
        self.lines("README.md", "# Upload", "", "Verify starts with the Repo checks.")
        self.commit("test: refuse the old stage")
        self.assertHits(self.check_docs(),
                        "README.md:3: retired name Repo checks",
                        "maintainer/run_tests.py:2: retired name Repo checks",
                        "maintainer/test_notes.md:3: retired name Repo checks")

    def test_a_link_to_a_removed_doc_in_a_test_file_gives_nothing_and_the_same_link_beside_it_is_printed(self):
        # Scenario: A retired name in a test file
        # Fails when: a link to a doc that the diff deletes, in `maintainer/test_runner.py` that matches `maintainer/test_*.py`, is printed as a link to a removed doc, or the same link in the README or in `maintainer/run_tests.py`, which the pattern does not match, is not
        self.name_test_files("maintainer/test_*.py")
        self.remove("docs/old-guide.md")
        self.lines("maintainer/test_runner.py", "import unittest", "", "",
                   "class TheOldGuide(unittest.TestCase):",
                   "    def test_a_link_to_the_old_guide_is_found(self):",
                   "        self.assertFound(\"See [the old guide](../docs/old-guide.md).\")")
        self.lines("maintainer/run_tests.py", "# Runs each test module.",
                   "# See [the old guide](../docs/old-guide.md) for the steps.")
        self.lines("README.md", "# Upload", "", "See [the old guide](docs/old-guide.md) for the steps.")
        self.commit("docs: remove the old guide")
        self.assertHits(self.check_docs(),
                        "README.md:3: link to removed docs/old-guide.md",
                        "maintainer/run_tests.py:2: link to removed docs/old-guide.md")

    def test_a_file_that_matches_the_second_pattern_of_the_list_gives_nothing(self):
        # Scenario: A retired name in a test file
        # Fails when: only the first pattern of `repo.commands.test_files` is read, so `tests/test_upload.py`, which matches the second pattern `tests/test_*.py`, gives a hit, or a file of `tests/` that matches neither pattern is left out
        self.name_test_files("maintainer/test_*.py", "tests/test_*.py")
        self.lines("maintainer/test_runner.py", *TEST_RUNNER)
        self.lines("tests/test_upload.py", "def upload_check():",
                   "    assert stage() != \"Repo checks\"")
        self.lines("tests/upload_steps.md", "# Steps", "", "The Repo checks ran the upload.")
        self.commit("test: refuse the old stage")
        self.assertHits(self.check_docs(), "tests/upload_steps.md:3: retired name Repo checks")

    def test_a_pattern_with_no_slash_matches_the_name_of_a_file_in_any_folder(self):
        # Scenario: A retired name in a test file
        # Fails when: a pattern with no slash, `test_*.py`, is matched against the whole path from the root, so `maintainer/test_runner.py` or `skills/verify/test_stages.py` gives a hit, or `skills/verify/stages.py`, whose name the pattern does not match, is left out
        self.name_test_files("test_*.py")
        self.lines("maintainer/test_runner.py", *TEST_RUNNER)
        self.lines("skills/verify/test_stages.py", "STAGES = [\"Intake\", \"Repo checks\"]")
        self.lines("test_upload_root.py", "STAGES = [\"Intake\", \"Repo checks\"]")
        self.lines("skills/verify/stages.py", "STAGES = [\"Intake\", \"Repo checks\"]")
        self.commit("test: refuse the old stage")
        self.assertHits(self.check_docs(), "skills/verify/stages.py:1: retired name Repo checks")

    def test_a_pattern_with_a_slash_matches_the_whole_path_from_the_root(self):
        # Scenario: A retired name in a test file
        # Fails when: `maintainer/test_*.py` leaves out a file it does not match from the root of the repo: `maintainer/test_data/stages.py`, because a `*` matches across a slash, or `vendor/maintainer/test_runner.py`, because the pattern matches the end of a path; or `maintainer/test_runner.py`, which it matches, gives a hit
        self.name_test_files("maintainer/test_*.py")
        self.lines("maintainer/test_runner.py", *TEST_RUNNER)
        self.lines("maintainer/test_data/stages.py", "STAGES = [\"Intake\", \"Repo checks\"]")
        self.lines("vendor/maintainer/test_runner.py", *TEST_RUNNER)
        self.commit("test: refuse the old stage")
        self.assertHits(self.check_docs(),
                        "maintainer/test_data/stages.py:1: retired name Repo checks",
                        "vendor/maintainer/test_runner.py:6: retired name Repo checks")

    def test_a_double_star_matches_any_folders_or_none(self):
        # Scenario: A retired name in a test file
        # Fails when: the `**/` of `examples/**/test_*.py` does not match two folders or no folder, so `examples/upload/unit/test_upload.py` or `examples/test_upload.py` gives a hit, or `examples/upload/stages.py`, whose name the pattern does not match, is left out
        self.name_test_files("examples/**/test_*.py")
        self.lines("examples/upload/unit/test_upload.py", "STAGES = [\"Intake\", \"Repo checks\"]")
        self.lines("examples/test_upload.py", "STAGES = [\"Intake\", \"Repo checks\"]")
        self.lines("examples/upload/stages.py", "STAGES = [\"Intake\", \"Repo checks\"]")
        self.commit("test: refuse the old stage")
        self.assertHits(self.check_docs(), "examples/upload/stages.py:1: retired name Repo checks")


class ARepoWithNoTestFilePatterns(ATestFileCase):

    def test_guard_with_no_test_file_patterns_a_test_file_is_a_living_doc(self):
        # A guard of the scenario A repo with no test-file patterns: the docs checks skipped no
        # file as a test file before the change, and with no patterns they still skip none.
        # Scenario: A repo with no test-file patterns
        # Fails when: with no `repo.commands.test_files` in `i2c.yaml`, the docs checks skip a file as a test file by a pattern of their own, of the language or of the test runner (such as `test_*.py` or a `tests/` folder), so the retired name in `maintainer/test_runner.py` or in `tests/test_upload.py` gives no hit
        self.name_test_files()
        self.lines("maintainer/test_runner.py", *TEST_RUNNER)
        self.lines("tests/test_upload.py", "def upload_check():",
                   "    assert stage() != \"Repo checks\"")
        self.lines("README.md", "# Upload", "", "Verify starts with the Repo checks.")
        self.commit("test: refuse the old stage")
        self.assertHits(self.check_docs(),
                        "maintainer/test_runner.py:6: retired name Repo checks",
                        "tests/test_upload.py:2: retired name Repo checks",
                        "README.md:3: retired name Repo checks")


class AFileThatIsNoText(DocsCase):

    def test_a_tracked_file_with_a_nul_byte_is_skipped_and_the_other_hits_are_printed(self):
        # Scenario: A file that is no text
        # Fails when: a tracked file that holds a NUL byte is searched, also only on its lines before the NUL byte, or the run stops or crashes on it before it prints the hits of the other files
        self.write_bytes("docs/a-diagram.bin", b"Repo checks run first.\n\x00\x01\x02\n")
        self.lines("docs/z-notes.md", "# Notes", "", "Repo checks run first.")
        self.commit("docs: add a diagram")
        done = self.check_docs()
        self.assertNoCrash(done)
        self.assertHits(done, "docs/z-notes.md:3: retired name Repo checks")

    def test_a_tracked_file_that_is_not_utf8_is_skipped_and_the_other_hits_are_printed(self):
        # Scenario: A file that is no text
        # Fails when: a tracked file that does not read as UTF-8 is searched, on its lines that decode or with its bad bytes replaced, or the run crashes on it
        self.write_bytes("docs/a-latin.txt", b"Repo checks run first.\nd\xe9j\xe0 vu\n")
        self.lines("docs/z-notes.md", "# Notes", "", "Repo checks run first.")
        self.commit("docs: add a page in Latin-1")
        done = self.check_docs()
        self.assertNoCrash(done)
        self.assertHits(done, "docs/z-notes.md:3: retired name Repo checks")

    def test_a_utf8_file_with_letters_beyond_ascii_is_a_living_doc(self):
        # Scenario: A file that is no text
        # Fails when: a file that reads as UTF-8 is skipped because it holds a letter beyond ASCII
        self.lines("docs/accents.md", "# Accents", "", "Les Repo checks, d\u00e9j\u00e0 vu.")
        self.commit("docs: add a page with accents")
        self.assertHits(self.check_docs(), "docs/accents.md:3: retired name Repo checks")


class DoneWhenOfS4(DocsCase):

    def test_each_retired_name_and_each_link_to_a_removed_doc_of_a_living_doc_and_nothing_of_a_record(self):
        # Scenario: Done when of S4
        # Fails when: in one temporary repo, a retired name or a link to a removed doc or section in a living doc is not printed, or a retired name or a link in a record is printed
        self.plan(retired=("`Repo checks`, the old name of the second stage", "Stage 3 Review"),
                  removed=("docs/install.md", "docs/setup.md#flags"))
        self.remove("docs/old-guide.md")
        # The living docs.
        self.write("docs/reference/verify.md", verify_reference())
        self.lines("README.md", "# Upload", "", "See [the old guide](docs/old-guide.md).",
                   "Read [the install page](docs/install.md) first.",
                   "The [flags of setup](docs/setup.md#flags) are gone.")
        self.lines("docs/index.md", "# Docs", "", "The Stage 3 Review reads the diff.",
                   "- [The old guide](old-guide.md)")
        # The records: each holds a retired name and a link to a removed doc or section.
        self.lines(ARCHIVED, "# Proposal", "", "Rename the Repo checks and the Stage 3 Review.",
                   "Drop [the old guide](../../../../docs/old-guide.md).")
        self.lines(ADR_FOLDER + "/0001-name-the-stages.md", "# Name the stages", "",
                   "Repo checks becomes Mechanical checks.",
                   "The [old guide](../old-guide.md) named them.")
        self.lines("CHANGELOG.md", "# Changelog", "", "## 0.1.0", "",
                   "- Repo checks and the Stage 3 Review, in [the guide](docs/old-guide.md).",
                   "- The [install page](docs/install.md).")
        self.lines("openspec/changes/upload/notes.md", "# Notes", "",
                   "Repo checks is the old name; see [the guide](../../../docs/old-guide.md).")
        self.lines("openspec/changes/upload/specs/verify/spec.md", "## MODIFIED Requirements",
                   "", "### Requirement: The first stage", "Mechanical checks SHALL run first.")
        self.lines("openspec/specs/verify/spec.md", "# verify Specification", "",
                   "### Requirement: The first stage", "Repo checks SHALL run first.",
                   "The [flags](../../../docs/setup.md#flags) of setup.")
        self.commit("docs: rename the stages and remove the old guide")
        self.assertHits(self.check_docs(),
                        "docs/reference/verify.md:53: retired name Repo checks",
                        "README.md:3: link to removed docs/old-guide.md",
                        "README.md:4: link to removed docs/install.md",
                        "README.md:5: link to removed docs/setup.md#flags",
                        "docs/index.md:3: retired name Stage 3 Review",
                        "docs/index.md:4: link to removed docs/old-guide.md")


if __name__ == "__main__":
    unittest.main()
