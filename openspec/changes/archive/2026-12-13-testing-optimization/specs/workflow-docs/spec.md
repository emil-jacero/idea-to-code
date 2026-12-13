## REMOVED Requirements

### Requirement: Three levels of the flow
**Reason**: The tree check no longer checks wording, so no check fails on this rule, and its scenarios of a failing check no longer hold.
**Migration**: The rule is added again under the name "The overview defines the three levels of the flow", with no tree check. Verify's reader reads the document against it.

### Requirement: Phase documents tell their stages
**Reason**: The tree check no longer checks wording, so no check fails on this rule, and its scenarios of a failing check no longer hold.
**Migration**: The rule is added again under the name "Each phase document holds its stages", with no tree check. Verify's reader reads the document against it.

### Requirement: Phase documents list their stages
**Reason**: The tree check no longer checks wording, so no check fails on this rule, and its scenarios of a failing check no longer hold.
**Migration**: The rule is added again under the name "Each phase document holds a stage list", with no tree check. Verify's reader reads the document against it.

### Requirement: A stage says when it runs
**Reason**: The tree check no longer checks wording, so no check fails on this rule, and its scenarios of a failing check no longer hold.
**Migration**: The rule is added again under the name "The frame of a stage says when it runs", with no tree check. Verify's reader reads the document against it.

### Requirement: Reference documents are pure Markdown
**Reason**: The tree check no longer checks wording, so no check fails on this rule, and its scenarios of a failing check no longer hold.
**Migration**: The rule is added again under the name "Reference documents hold pure Markdown", with no tree check. Verify's reader reads the document against it.

### Requirement: Tree checker reads the reference documents
**Reason**: The tree check no longer checks wording, so no check fails on this rule, and its scenarios of a failing check no longer hold.
**Migration**: The rule is added again under the name "Reference documents link to the examples and the profile template", with no tree check. Verify's reader reads the document against it.

### Requirement: Eight reference documents under docs/reference
**Reason**: The tree check no longer checks wording, so no check fails on this rule, and its scenarios of a failing check no longer hold.
**Migration**: The rule is added again under the name "The workflow reference is eight documents", with no tree check. Verify's reader reads the document against it.

### Requirement: The four parts are called phases
**Reason**: The tree check no longer checks wording, so no check fails on this rule, and its scenarios of a failing check no longer hold.
**Migration**: The rule is added again under the name "The four parts are named phases", with no tree check. Verify's reader reads the document against it.

### Requirement: The Ship phase document says what Ship does
**Reason**: The tree check no longer checks wording, so no check fails on this rule, and its scenarios of a failing check no longer hold.
**Migration**: The rule is added again under the name "The Ship document says what Ship does", with no tree check. Verify's reader reads the document against it.

### Requirement: The glossary defines the terms of the flow
**Reason**: The tree check no longer checks wording, so no check fails on this rule, and its scenarios of a failing check no longer hold.
**Migration**: The rule is added again under the name "The glossary holds the terms of the flow", with no tree check. Verify's reader reads the document against it.

### Requirement: The reference of the Idea phase tells the test work of each level
**Reason**: The tree check no longer checks wording, so no check fails on this rule, and its scenarios of a failing check no longer hold.
**Migration**: The rule is added again under the name "The Idea reference tells the test work of each level", with no tree check. Verify's reader reads the document against it.

### Requirement: Trouble is a section of the reference of the build and no stage
**Reason**: The tree check no longer checks wording, so no check fails on this rule, and its scenario of a failing check no longer holds.
**Migration**: The rule is added again under the name "Trouble is a section of the build reference and no stage", with no tree check. Verify's reader reads the document against it.

## ADDED Requirements

### Requirement: The overview defines the three levels of the flow
`docs/reference/README.md` SHALL define the three levels of the flow: a phase is one of the four large parts, a stage is a part of a phase with one focus, and a step is one action. It SHALL list each phase with its stages in order, under a heading `## The phases and their stages`. It SHALL say that some skills call a phase a step and that a step command keeps its name.

#### Scenario: The overview lists the phases and their stages
- **WHEN** `docs/reference/README.md` is read by verify's reader
- **THEN** the section `## The phases and their stages` names the four phases in order, and under each phase every stage that the phase document holds, in the same order

### Requirement: Each phase document holds its stages
Each of the four phase documents SHALL hold one section per stage of its phase, under a heading `## Stage <n>: <name>`, numbered from 1 in order. Each stage section SHALL hold a frame, a table with the rows `Runs`, `Goes in`, `Who acts`, `Checks`, `Comes out` and `Stops for the owner` in that order, and the steps of the stage as a numbered list.

#### Scenario: Each phase document holds its stages in order
- **WHEN** the four phase documents are read by verify's reader
- **THEN** `idea.md` holds the stages Intake, Facts, Product design, Architecture design, Program design, Slices and tests, Write, Checks and gate, in that order; `build.md` holds Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off; `verify.md` holds Intake, Repo checks, Review, Report and verdict, Fix round, Result gate and hand-off; `ship.md` holds Archive, Pull request, Merge

### Requirement: Each phase document holds a stage list
Each phase document SHALL hold a stage list before its first stage section: a numbered list with one link per stage section, in order, each with the text `Stage <n>: <name>` and the heading of that section as its target. Before its first stage section it SHALL also link to `README.md#the-phases-and-their-stages`.

#### Scenario: Each phase document lists its stages before the first stage
- **WHEN** the four phase documents are read by verify's reader
- **THEN** each holds, before its heading `## Stage 1`, the numbered list of links and the link to `README.md#the-phases-and-their-stages`, and the tree check resolves each link

### Requirement: The frame of a stage says when it runs
The `Runs` row of each stage frame SHALL start with `Always` or with `Only when`. The stage `Fix round` of Verify SHALL start with `Only when` and name the condition. Every other stage SHALL start with `Always`. Trouble is a section of `build.md` and no stage, so it has no `Runs` row.

#### Scenario: The conditional stages name their condition
- **WHEN** the `Runs` rows are read by verify's reader
- **THEN** the row of `Fix round` starts with `Only when`, and every other row starts with `Always`

### Requirement: Reference documents hold pure Markdown
Each document under `docs/reference/` SHALL be pure Markdown with zero `<details>` elements, and each of its blockquotes SHALL be a GitHub alert (`> [!NOTE]` or `> [!IMPORTANT]`).

#### Scenario: A reference document holds no details element
- **WHEN** a document under `docs/reference/` is read by verify's reader
- **THEN** it holds no `<details>` element, and each blockquote starts with an alert marker

### Requirement: Reference documents link to the examples and the profile template
`maintainer/check_tree.py` SHALL require a link from the reference documents to `examples/project-rules.md`, `examples/verify.md` and `profiles/TEMPLATE.md`.

#### Scenario: No link to the profile template fails check_tree.py
- **WHEN** `maintainer/check_tree.py --tree` runs on a copy of the repo tree where no document under `docs/reference/` links to `profiles/TEMPLATE.md`
- **THEN** the check fails, names `profiles/TEMPLATE.md` and exits non-zero

### Requirement: The workflow reference is eight documents
The repository SHALL hold the workflow reference as eight Markdown documents under `docs/reference/`: `README.md`, `idea.md`, `build.md`, `verify.md`, `ship.md`, `other-roads.md`, `optional-parts.md` and `setup.md`. `maintainer/check_tree.py` SHALL fail when one of the eight does not exist. `explore.md`, `propose.md`, `pull-request-and-archive.md` and a `WORKFLOW.md` SHALL NOT exist.

#### Scenario: A missing reference document fails check_tree.py
- **WHEN** `maintainer/check_tree.py --tree` runs on a copy of the repo tree without `docs/reference/verify.md`
- **THEN** the check fails, names `docs/reference/verify.md` and exits non-zero

### Requirement: The four parts are named phases
`README.md`, `profiles/TEMPLATE.md`, `workflow.html`, the documents under `docs/reference/` and the files under `diagrams/` SHALL call the four large parts of the flow phases, named Idea, Build, Verify and Ship. The names `step command` and `side step` SHALL stay.

#### Scenario: The repo names the four parts as phases
- **WHEN** those files are read by verify's reader
- **THEN** each calls the four large parts phases, and `docs/reference/setup.md` still holds the words `step command`

### Requirement: The Ship document says what Ship does
`docs/reference/ship.md` SHALL say that Ship archives the change first, then pushes the branch, then marks the draft pull request ready for review, and that Ship opens no pull request, because the draft was opened after the plan gate. It SHALL say that no step command starts Ship.

#### Scenario: The Ship document names the draft and the ready mark
- **WHEN** `docs/reference/ship.md` is read by verify's reader
- **THEN** it names the order archive, push, ready for review, and says that Ship opens no pull request

### Requirement: The glossary holds the terms of the flow
`GLOSSARY.md` SHALL define the terms `Idea`, `Parked change`, `Refine` and `Ship`.

#### Scenario: The glossary holds the four terms
- **WHEN** `GLOSSARY.md` is read by verify's reader
- **THEN** it defines `Idea`, `Parked change`, `Refine` and `Ship`

### Requirement: The Idea reference tells the test work of each level
`docs/reference/idea.md` SHALL tell the test work of the Idea phase at the stage that does it: the critical behaviours at `Product design`, the seam map at `Architecture design`, the interface sheet at `Program design`, and at `Slices and tests` that a slice names a row of the seam map.

#### Scenario: Each stage tells its test work
- **WHEN** the four stages of `idea.md` are read by verify's reader
- **THEN** Product design tells the critical behaviours, Architecture design the seam map, Program design the interface sheet and Slices and tests that a slice names a row of the seam map

### Requirement: Trouble is a section of the build reference and no stage
`docs/reference/build.md` SHALL hold a section `## Trouble` after its last stage section, which says what the build does when a step fails and from which stages it starts. The stage list SHALL not link it, and no stage frame SHALL be written for it.

#### Scenario: Trouble after the stages
- **WHEN** `docs/reference/build.md` is read by verify's reader
- **THEN** the document holds the section `## Trouble` after the section of the stage Report and hand-off, and its stage list holds no item for Trouble
