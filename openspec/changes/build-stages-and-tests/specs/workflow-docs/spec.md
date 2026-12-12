## ADDED Requirements

### Requirement: Trouble is a section of the reference of the build and no stage
`docs/reference/build.md` SHALL hold a section `## Trouble` after its last stage section, which says what the build does when a step fails and from which stages it starts. The stage list SHALL not link it, and no stage frame SHALL be written for it. `maintainer/check_tree.py` SHALL fail when `build.md` holds Trouble as a stage.

#### Scenario: Trouble after the stages
- **WHEN** `docs/reference/build.md` is read and `maintainer/check_tree.py` runs on the repo tree
- **THEN** the document holds the section `## Trouble` after the section of the stage Report and hand-off, its stage list holds no item for Trouble, and the check passes

#### Scenario: Trouble written as a stage fails check_tree.py
- **GIVEN** a copy of the repo tree where `docs/reference/build.md` holds a section `## Stage 5: Trouble`
- **WHEN** `maintainer/check_tree.py` runs on that copy
- **THEN** the check fails, names `docs/reference/build.md` and the stage, and exits non-zero

### Requirement: The reference of the Idea phase names the test strategy document
The stage Architecture design of `docs/reference/idea.md` SHALL name the test strategy document of a repo as what the seam map and the critical marks read, and SHALL say that the Idea phase proposes an edit of the document when a change brings something new.

#### Scenario: The stage names the document
- **WHEN** the stage Architecture design of `docs/reference/idea.md` is read
- **THEN** it names the test strategy document, what the seam map takes from it, and the edits that the Idea phase proposes

## REMOVED Requirements

### Requirement: The stage Slices and tests marks the missing test strategy
**Reason**: A repo can now keep a test strategy document, so the open note that says a repo has none is no longer true.
**Migration**: The note goes from the stage Slices and tests of `docs/reference/idea.md`, and its rule goes from `maintainer/check_tree.py`; the stage Architecture design names the document instead.

## MODIFIED Requirements

### Requirement: Phase documents tell their stages
Each of the four phase documents SHALL hold one section per stage of its phase, under a heading `## Stage <n>: <name>`, numbered from 1 in order. Each stage section SHALL hold a frame, a table with the rows `Runs`, `Goes in`, `Who acts`, `Checks`, `Comes out` and `Stops for the owner` in that order, and the steps of the stage as a numbered list. `maintainer/check_tree.py` SHALL fail on a phase document that breaks this form.

#### Scenario: Each phase document holds its stages in order
- **WHEN** the four phase documents are inspected and `maintainer/check_tree.py` runs on the repo tree
- **THEN** `idea.md` holds the stages Intake, Facts, Product design, Architecture design, Program design, Slices and tests, Write, Checks and gate, in that order, with no stage `Test design`, no stage `Side work` and no second `Intake`
- **AND** `build.md` holds the stages Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off, and no stage `Trouble`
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

### Requirement: A stage says when it runs
The `Runs` row of each stage frame SHALL start with `Always` or with `Only when`. The stage `Fix round` of Verify SHALL start with `Only when` and name the condition. Every other stage SHALL start with `Always`. `maintainer/check_tree.py` SHALL fail on a `Runs` row that breaks this rule.

#### Scenario: The conditional stages name their condition
- **WHEN** `maintainer/check_tree.py` runs on the repo tree
- **THEN** it passes, and the `Runs` row of `Fix round` starts with `Only when`, each `Runs` row of `build.md` starts with `Always`, and each `Runs` row of `idea.md` starts with `Always`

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
- **THEN** the box of `Fix round` of Verify is dashed, and no other box is dashed

#### Scenario: A stage map draws a loop
- **WHEN** each stage map is parsed
- **THEN** it holds at least one loop arrow

#### Scenario: A stage map uses the colour tokens of the diagrams
- **WHEN** each stage map is parsed
- **THEN** it is valid XML, and its light and dark colour tokens are those of the other files of `diagrams/`

