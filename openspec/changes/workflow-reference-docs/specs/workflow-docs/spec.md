# Spec Delta

## ADDED Requirements

### Requirement: Reference documents under docs/reference
The repository SHALL hold the workflow reference as nine Markdown documents under `docs/reference/`: `README.md`, `explore.md`, `propose.md`, `build.md`, `verify.md`, `pull-request-and-archive.md`, `other-roads.md`, `optional-parts.md` and `setup.md`. `WORKFLOW.md` SHALL NOT exist, and no file of the public tree outside `openspec/` SHALL name it. `maintainer/check_tree.py` SHALL fail when one of these rules is broken.

#### Scenario: The repo holds the nine documents and no WORKFLOW.md
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, each of the nine documents exists under `docs/reference/`, and `WORKFLOW.md` does not exist

#### Scenario: A missing reference document fails check_tree.py
- **GIVEN** a copy of the repo tree without `docs/reference/verify.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/verify.md` and exits non-zero

#### Scenario: A WORKFLOW.md at the root fails check_tree.py
- **GIVEN** a copy of the repo tree with a file `WORKFLOW.md` at its root
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `WORKFLOW.md` and exits non-zero

#### Scenario: A file that names WORKFLOW.md fails check_tree.py
- **GIVEN** a copy of the repo tree where `README.md` holds the text `WORKFLOW.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `README.md` and the line, and exits non-zero

#### Scenario: A change folder may name WORKFLOW.md
- **GIVEN** a copy of the repo tree where a file under `openspec/` holds the text `WORKFLOW.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check reports no failure for that file

### Requirement: Three levels of the flow
`docs/reference/README.md` SHALL define the three levels of the flow: a phase is one of the five large parts, a stage is a part of a phase with one focus, and a step is one action. It SHALL list each phase with its stages in order, under a heading `## The phases and their stages`. It SHALL say that some skills call a phase a step and that a step command keeps its name. `maintainer/check_tree.py` SHALL fail when the list leaves out a stage.

#### Scenario: The overview lists the phases and their stages
- **WHEN** `docs/reference/README.md` is inspected and `maintainer/check_tree.py` runs on the repo tree
- **THEN** the section `## The phases and their stages` names the five phases in order, and under each phase the name of every stage that the phase document holds, in the same order, and the check passes

#### Scenario: An overview that leaves out a stage fails check_tree.py
- **GIVEN** a copy of the repo tree where the overview's list does not name the stage `Tests first`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/README.md` and the stage, and exits non-zero

### Requirement: The five parts are called phases
`README.md`, `profiles/TEMPLATE.md`, `workflow.html`, the documents under `docs/reference/` and the files under `diagrams/` SHALL call the five large parts of the flow phases. `maintainer/check_tree.py` SHALL fail when one of these files holds `five steps`, `five-step`, `five workflow steps`, or `Step <n>:` with a number from 1 to 5. The names `step command` and `side step` SHALL stay.

#### Scenario: The repo names the five parts as phases
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it reports no failure of this rule, and `docs/reference/setup.md` still holds the words `step command`

#### Scenario: A document that calls a phase a step fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/build.md` holds the heading `# Step 3: Build`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/build.md` and the line, and exits non-zero

#### Scenario: A page that tells of five steps fails check_tree.py
- **GIVEN** a copy of the repo tree where `workflow.html` holds the text `five steps`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `workflow.html` and the line, and exits non-zero

### Requirement: Phase documents tell their stages
Each of the five phase documents SHALL hold one section per stage of its phase, under a heading `## Stage <n>: <name>`, numbered from 1 in order. Each stage section SHALL hold a frame, a table with the rows `Runs`, `Goes in`, `Who acts`, `Checks`, `Comes out` and `Stops for the owner` in that order, and the steps of the stage as a numbered list. `maintainer/check_tree.py` SHALL fail on a phase document that breaks this form.

#### Scenario: Each phase document holds its stages in order
- **WHEN** the five phase documents are inspected and `maintainer/check_tree.py` runs on the repo tree
- **THEN** `explore.md` holds the stages Intake, Facts, Decisions, Test design, Side work, Record and hand-off
- **AND** `propose.md` holds the stages Intake, Test design, Change design, Open points and records, Checks and gate
- **AND** `build.md` holds the stages Intake, Set-up, Tests first, Code, Trouble, Report and hand-off
- **AND** `verify.md` holds the stages Intake, Repo checks, Review, Report and verdict, Fix round, Result gate and hand-off
- **AND** `pull-request-and-archive.md` holds the stages Archive, Pull request, Merge
- **AND** the check passes

#### Scenario: A stage out of order fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/build.md` holds the section of `Code` before the section of `Tests first`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/build.md` and the stage, and exits non-zero

#### Scenario: A stage without a frame row fails check_tree.py
- **GIVEN** a copy of the repo tree where one stage section of `docs/reference/verify.md` has no row `Stops for the owner`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/verify.md`, the stage and the row, and exits non-zero

#### Scenario: A stage without a numbered step fails check_tree.py
- **GIVEN** a copy of the repo tree where one stage section of `docs/reference/explore.md` holds no numbered list
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/explore.md` and the stage, and exits non-zero

### Requirement: Phase documents list their stages
Each phase document SHALL hold a stage list before its first stage section: a numbered list with one link per stage section, in order, each with the text `Stage <n>: <name>` and the heading of that section as its target. Before its first stage section it SHALL also link to `README.md#the-phases-and-their-stages`. `maintainer/check_tree.py` SHALL fail on a phase document that breaks this form.

#### Scenario: Each phase document lists its stages before the first stage
- **WHEN** the five phase documents are inspected and `maintainer/check_tree.py` runs on the repo tree
- **THEN** each phase document holds, before its heading `## Stage 1`, a numbered list with one link per stage section, in the order of the stage sections
- **AND** each link has the text `Stage <n>: <name>` and names the heading of that stage section
- **AND** each phase document holds, before its heading `## Stage 1`, a link to `README.md#the-phases-and-their-stages`
- **AND** the check passes

#### Scenario: A phase document without a stage list fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/build.md` holds no stage list before its first stage section
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/build.md` and the stage list, and exits non-zero

#### Scenario: A stage list that leaves out a stage fails check_tree.py
- **GIVEN** a copy of the repo tree where the stage list of `docs/reference/verify.md` has no item for the stage `Fix round`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/verify.md` and the stage, and exits non-zero

#### Scenario: A stage list out of order fails check_tree.py
- **GIVEN** a copy of the repo tree where the stage list of `docs/reference/explore.md` holds the item of `Decisions` before the item of `Facts`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/explore.md` and the stage list, and exits non-zero

#### Scenario: A phase document without the link to the overview list fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/propose.md` holds no link to `README.md#the-phases-and-their-stages` before its first stage section
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/propose.md` and the link, and exits non-zero

### Requirement: A stage says when it runs
The `Runs` row of each stage frame SHALL start with `Always` or with `Only when`. The stages `Side work` of Explore, `Trouble` of Build and `Fix round` of Verify SHALL start with `Only when` and name the condition. Every other stage SHALL start with `Always`. `maintainer/check_tree.py` SHALL fail on a `Runs` row that breaks this rule.

#### Scenario: The conditional stages name their condition
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and the `Runs` rows of `Side work`, `Trouble` and `Fix round` start with `Only when`

#### Scenario: A conditional stage marked as always fails check_tree.py
- **GIVEN** a copy of the repo tree where the `Runs` row of the stage `Fix round` in `docs/reference/verify.md` starts with `Always`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/verify.md` and the stage, and exits non-zero

### Requirement: Test design stages mark the missing test strategy
The stage `Test design` of `docs/reference/explore.md` and of `docs/reference/propose.md` SHALL tell what the flow does today for tests, and each SHALL hold one note that starts with `**Open:**` and holds the words `test strategy`. `maintainer/check_tree.py` SHALL fail when one of the two stages has no such note.

#### Scenario: Both Test design stages hold the Open note
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and the stage `Test design` of `explore.md` and of `propose.md` each hold a note that starts with `**Open:**` and holds the words `test strategy`

#### Scenario: A Test design stage without the Open note fails check_tree.py
- **GIVEN** a copy of the repo tree where the stage `Test design` of `docs/reference/propose.md` holds no note that starts with `**Open:**`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/propose.md` and the stage, and exits non-zero

### Requirement: Reference documents are pure Markdown
Each document under `docs/reference/` SHALL be pure Markdown with zero `<details>` elements, and each of its blockquotes SHALL be a GitHub alert (`> [!NOTE]` or `> [!IMPORTANT]`). `maintainer/check_tree.py` SHALL fail on a document that breaks this rule.

#### Scenario: A details element in a reference document fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/setup.md` holds a `<details>` element
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/setup.md` and the line, and exits non-zero

#### Scenario: A blockquote that is no alert fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/other-roads.md` holds a blockquote whose first line is `> **Note:** text`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/other-roads.md` and the line, and exits non-zero

### Requirement: Skill mechanics stay in the skills
The documents under `docs/reference/` SHALL keep the rules of the flow and its optional parts, and SHALL give exact shell check lines, git trailer syntax and JSON fields by a relative link to the owning file under `skills/`. Together the nine documents SHALL hold fewer words than the 19,166-word baseline of the old `WORKFLOW.md`. `maintainer/check_tree.py` SHALL check every relative link of every reference document, and SHALL fail when the documents reach the baseline.

#### Scenario: The reference documents link to the owning skill files
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, the reference documents link to at least four files under `skills/` in at least three skill folders, and together they hold fewer than 19,166 words

#### Scenario: A link to a missing skill file fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/build.md` links to `../../skills/slice-build/MISSING.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/build.md`, the line and the link, and exits non-zero

#### Scenario: A link to a missing heading fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/README.md` links to `build.md#no-such-heading`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/README.md`, the line and the link, and exits non-zero

#### Scenario: Reference documents at the baseline size fail check_tree.py
- **GIVEN** a copy of the repo tree where the documents under `docs/reference/` hold 19,166 words or more together
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names the word count and exits non-zero

### Requirement: Tree checker reads the reference documents
`maintainer/check_tree.py` SHALL require each fixed phrase that it required in `WORKFLOW.md` in one named document: the phrase on routing commands in `docs/reference/optional-parts.md`, and the other five in `docs/reference/setup.md`. It SHALL require a link from the reference documents to `examples/project-rules.md`, `examples/verify.md` and `profiles/TEMPLATE.md`.

#### Scenario: A reference document without its fixed phrase fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/setup.md` does not hold the sentence that names the four step commands
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/setup.md` and the phrase, and exits non-zero

#### Scenario: No link to the profile template fails check_tree.py
- **GIVEN** a copy of the repo tree where no document under `docs/reference/` links to `profiles/TEMPLATE.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `profiles/TEMPLATE.md` and exits non-zero

### Requirement: Links into this repo's main branch resolve
`maintainer/check_tree.py` SHALL check a link that starts with the `repository` address of `.claude-plugin/plugin.json` followed by `/blob/main/` like a relative link: the path SHALL exist in the public tree, and an anchor SHALL be a heading of the target. The rule SHALL hold for `README.md`, `profiles/TEMPLATE.md` and each document under `docs/reference/`.

#### Scenario: The template links into the reference documents
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and each link of `profiles/TEMPLATE.md` into this repo's main branch names a file of the tree and a heading that the file holds

#### Scenario: A template link to a missing heading fails check_tree.py
- **GIVEN** a copy of the repo tree where `profiles/TEMPLATE.md` links to `docs/reference/explore.md#no-such-heading` on this repo's main branch
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `profiles/TEMPLATE.md`, the line and the link, and exits non-zero

### Requirement: Page pointers name reference documents
`maintainer/check_page.py` SHALL read the documents under `docs/reference/`. Each `data-src` of `workflow.html` SHALL have the form `<document>#<anchor>`: the file name of a reference document without `.md`, and the anchor of a heading in it. At least one pointer SHALL name each reference document. The page SHALL keep its ids, and the script SHALL keep its rules that no id is used twice and that every in-page link resolves.

#### Scenario: The real page passes with pointers into the reference documents
- **WHEN** `maintainer/check_page.py` runs on `workflow.html` of the repo
- **THEN** every check passes, every `data-src` names a reference document and a heading in it, and each of the nine documents is named at least once

#### Scenario: A pointer to a missing heading fails check_page.py
- **GIVEN** a page with `data-src="build#no-such-heading"`
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names the pointer and exits non-zero

#### Scenario: A pointer to a missing document fails check_page.py
- **GIVEN** a page with `data-src="no-such-document#intake"`
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names the pointer and exits non-zero

#### Scenario: A pointer without a document fails check_page.py
- **GIVEN** a page with `data-src="the-grill"`
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names the pointer and exits non-zero

#### Scenario: A reference document that no pointer names fails check_page.py
- **GIVEN** a repo with a document `docs/reference/setup.md` and a page with no `data-src` that starts with `setup#`
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the check fails, names `setup` and exits non-zero

### Requirement: Page checker scopes inline SVG parity to reference document figures
`maintainer/check_page.py` Check 10 SHALL verify 1:1 inline SVG parity only for the diagrams that the documents under `docs/reference/` reference (with `<style>` removed), so a standalone overview SVG used only by `README.md` does not cause Check 10 to fail. Each `figcaption` of the page SHALL equal the caption of its figure in the reference documents, word for word.

#### Scenario: Standalone README overview SVG does not fail Check 10
- **GIVEN** `diagrams/the-path-overview.svg` exists in `diagrams/` and is linked from `README.md` but from no document under `docs/reference/`
- **WHEN** `maintainer/check_page.py` runs on `workflow.html`
- **THEN** Check 10 verifies all figures referenced in the reference documents and passes without requiring `the-path-overview.svg` inline in `workflow.html`

#### Scenario: Out-of-sync inline SVG fails Check 10
- **GIVEN** an inline SVG in `workflow.html` that differs from its matching `diagrams/<name>.svg` file (after removing `<style>`)
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** Check 10 fails and exits non-zero

#### Scenario: A figure of a reference document that the page lacks fails Check 10
- **GIVEN** a document under `docs/reference/` that references `../../diagrams/sample.svg`, and a page without that figure inline
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** Check 10 fails, names `sample` and exits non-zero

#### Scenario: A caption that differs from the reference document fails check_page.py
- **GIVEN** a page whose `figcaption` differs by one word from the caption of that figure in the reference documents
- **WHEN** `maintainer/check_page.py` runs on that page
- **THEN** the caption check fails and exits non-zero

## MODIFIED Requirements

### Requirement: Horizontal overview diagram for README
The repository SHALL include a compact horizontal overview SVG at `diagrams/the-path-overview.svg` showing all five phases (`Explore`, `Propose`, `Build`, `Verify`, `Pull request and archive`) in a wide aspect ratio suitable for the top of `README.md`, using the same light/dark colour tokens as the other diagrams.

#### Scenario: Overview SVG has compact horizontal geometry and valid tokens
- **WHEN** `diagrams/the-path-overview.svg` is parsed as XML
- **THEN** its `viewBox` width is greater than its height, its rendered height is at most 300px, and it labels all five phases

### Requirement: Simplified vertical workflow diagrams
The vertical SVGs referenced by the documents under `docs/reference/` and by `workflow.html` SHALL use short scannable labels instead of multi-line prose blocks inside boxes, reducing the height of `diagrams/disputed-test.svg` and `diagrams/fix-round.svg` while keeping every diagram valid XML with matching inline copies in `workflow.html`.

#### Scenario: Simplified branch SVGs are shorter and synced with workflow.html
- **WHEN** `diagrams/disputed-test.svg` and `diagrams/fix-round.svg` are inspected and `maintainer/check_page.py` runs
- **THEN** `disputed-test.svg` has viewBox height under 560, `fix-round.svg` has viewBox height under 640, and Check 10 passes with inline copies synced in `workflow.html`

### Requirement: Extreme high-level README overview
`README.md` SHALL open with an extreme high-level overview before the setup instructions: a concise pitch, `diagrams/the-path-overview.svg`, the core rules at a glance, and a reading map to `workflow.html` and `docs/reference/README.md`. Install, repo setup, and update for each supported harness SHALL remain below the overview (with secondary notes folded in `<details>`).

#### Scenario: New reader sees the overview before setup in README.md
- **WHEN** `README.md` is inspected
- **THEN** `diagrams/the-path-overview.svg` and links to `workflow.html` and `docs/reference/README.md` appear before the setup instructions, and `maintainer/check_tree.py` passes

## REMOVED Requirements

### Requirement: Page checker scopes inline SVG parity to WORKFLOW.md figures
**Reason**: `WORKFLOW.md` is removed, and the figures are referenced by the documents under `docs/reference/`.
**Migration**: The requirement "Page checker scopes inline SVG parity to reference document figures" holds the same rule for the new documents.

### Requirement: Pure-Markdown happy-path-first WORKFLOW.md
**Reason**: `WORKFLOW.md` is removed. The summary table of a step and its happy path become the frame and the numbered steps of each stage.
**Migration**: The requirements "Reference documents are pure Markdown" and "Phase documents tell their stages" hold the rules for the new documents.

### Requirement: Low-level skill mechanics linked to skills
**Reason**: The requirement and its scenario name `WORKFLOW.md`, which is removed.
**Migration**: The requirement "Skill mechanics stay in the skills" holds the same rule and the same word baseline for the documents under `docs/reference/`.
