# Spec Delta

## ADDED Requirements

### Requirement: The stage Slices and tests marks the missing test strategy
The stage `Slices and tests` of `docs/reference/idea.md` SHALL tell what the flow does today for tests, and SHALL hold one note that starts with `**Open:**` and holds the words `test strategy`. `maintainer/check_tree.py` SHALL fail when the stage has no such note.

#### Scenario: The stage Slices and tests holds the Open note
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and the stage `Slices and tests` of `idea.md` holds one note that starts with `**Open:**` and holds the words `test strategy`

#### Scenario: A stage Slices and tests without the Open note fails check_tree.py
- **GIVEN** a copy of the repo tree where the stage `Slices and tests` of `docs/reference/idea.md` holds no note that starts with `**Open:**`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/idea.md` and the stage, and exits non-zero

### Requirement: The reference documents link to the skills and have no word limit
The documents under `docs/reference/` SHALL keep the rules of the flow and its optional parts, and SHALL give exact shell check lines, git trailer syntax and JSON fields by a relative link to the owning file under `skills/`. `maintainer/check_tree.py` SHALL check every relative link of every reference document. The reference documents SHALL have no word limit: `maintainer/check_tree.py` SHALL NOT fail on the number of words that they hold.

#### Scenario: The reference documents link to the owning skill files
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and the reference documents link to at least four files under `skills/` in at least three skill folders

#### Scenario: A link to a missing skill file fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/build.md` links to `../../skills/slice-build/MISSING.md`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/build.md`, the line and the link, and exits non-zero

#### Scenario: A link to a missing heading fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/README.md` links to `build.md#no-such-heading`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/README.md`, the line and the link, and exits non-zero

#### Scenario: Reference documents of any size pass check_tree.py
- **GIVEN** a copy of the repo tree where the documents under `docs/reference/` hold 19,166 words or more together
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check passes and names no word count

## MODIFIED Requirements

### Requirement: Phase documents tell their stages
Each of the four phase documents SHALL hold one section per stage of its phase, under a heading `## Stage <n>: <name>`, numbered from 1 in order. Each stage section SHALL hold a frame, a table with the rows `Runs`, `Goes in`, `Who acts`, `Checks`, `Comes out` and `Stops for the owner` in that order, and the steps of the stage as a numbered list. `maintainer/check_tree.py` SHALL fail on a phase document that breaks this form.

#### Scenario: Each phase document holds its stages in order
- **WHEN** the four phase documents are inspected and `maintainer/check_tree.py` runs on the repo tree
- **THEN** `idea.md` holds the stages Intake, Facts, Product design, Architecture design, Program design, Slices and tests, Write, Checks and gate, in that order, with no stage `Test design`, no stage `Side work` and no second `Intake`
- **AND** `build.md` holds the stages Intake, Set-up, Tests first, Code, Trouble, Report and hand-off
- **AND** `verify.md` holds the stages Intake, Repo checks, Review, Report and verdict, Fix round, Result gate and hand-off
- **AND** `ship.md` holds the stages Archive, Pull request, Merge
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
- **GIVEN** a copy of the repo tree where one stage section of `docs/reference/idea.md` holds no numbered list
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/idea.md` and the stage, and exits non-zero

### Requirement: Phase documents list their stages
Each phase document SHALL hold a stage list before its first stage section: a numbered list with one link per stage section, in order, each with the text `Stage <n>: <name>` and the heading of that section as its target. Before its first stage section it SHALL also link to `README.md#the-phases-and-their-stages`. `maintainer/check_tree.py` SHALL fail on a phase document that breaks this form.

#### Scenario: Each phase document lists its stages before the first stage
- **WHEN** the four phase documents are inspected and `maintainer/check_tree.py` runs on the repo tree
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
- **GIVEN** a copy of the repo tree where the stage list of `docs/reference/idea.md` holds the item of `Product design` before the item of `Facts`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/idea.md` and the stage list, and exits non-zero

#### Scenario: A phase document without the link to the overview list fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/ship.md` holds no link to `README.md#the-phases-and-their-stages` before its first stage section
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/ship.md` and the link, and exits non-zero

### Requirement: A stage says when it runs
The `Runs` row of each stage frame SHALL start with `Always` or with `Only when`. The stages `Trouble` of Build and `Fix round` of Verify SHALL start with `Only when` and name the condition. Every other stage SHALL start with `Always`. `maintainer/check_tree.py` SHALL fail on a `Runs` row that breaks this rule.

#### Scenario: The conditional stages name their condition
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and the `Runs` rows of `Trouble` and `Fix round` start with `Only when`, and each `Runs` row of `idea.md` starts with `Always`

#### Scenario: A conditional stage marked as always fails check_tree.py
- **GIVEN** a copy of the repo tree where the `Runs` row of the stage `Fix round` in `docs/reference/verify.md` starts with `Always`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/verify.md` and the stage, and exits non-zero

### Requirement: A stage map draws the stages and loops of its phase
Each stage map SHALL be valid XML and use the light and dark colour tokens of the other diagrams. It SHALL hold one stage box per stage section of its document, in the order of the document from top to bottom, each with the name of its stage as its label. A stage whose `Runs` row starts with `Only when` SHALL be drawn dashed, and every other stage solid. Each stage map SHALL draw at least one loop of its phase as a back arrow.

#### Scenario: A stage map names every stage in order
- **WHEN** each stage map is parsed and compared with the stage sections of its document
- **THEN** it holds one stage box per stage section, labelled with the name of that stage, ordered from top to bottom as the sections are ordered

#### Scenario: Only the conditional stages are dashed
- **WHEN** the stage boxes of the four stage maps are read
- **THEN** the boxes of `Trouble` of Build and `Fix round` of Verify are dashed, and no other box is dashed

#### Scenario: A stage map draws a loop
- **WHEN** each stage map is parsed
- **THEN** it holds at least one loop arrow

#### Scenario: A stage map uses the colour tokens of the diagrams
- **WHEN** each stage map is parsed
- **THEN** it is valid XML, and its light and dark colour tokens are those of the other files of `diagrams/`

## REMOVED Requirements

### Requirement: The Test design stage marks the missing test strategy
**Reason**: The Idea phase has no stage `Test design` any more. The test work of the phase is a part of the stage `Slices and tests`.
**Migration**: The note on the missing test strategy moves to the stage `Slices and tests`, under the requirement "The stage Slices and tests marks the missing test strategy". It stays open until the test strategy is built.

### Requirement: Skill mechanics stay in the skills
**Reason**: The requirement held a word limit for the reference documents, 19,166 words together, and the tree check failed at it. The owner decided in the build of this change that the reference documents have no word limit.
**Migration**: The rules on the links to the files under `skills/` stand unchanged under the requirement "The reference documents link to the skills and have no word limit". The scenario "Reference documents at the baseline size fail check_tree.py" is gone, and "Reference documents of any size pass check_tree.py" takes its place.
