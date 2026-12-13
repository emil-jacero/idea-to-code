## MODIFIED Requirements

### Requirement: Phase documents tell their stages
Each of the four phase documents SHALL hold one section per stage of its phase, under a heading `## Stage <n>: <name>`, numbered from 1 in order. Each stage section SHALL hold a frame, a table with the rows `Runs`, `Goes in`, `Who acts`, `Checks`, `Comes out` and `Stops for the owner` in that order, and the steps of the stage as a numbered list. `maintainer/check_tree.py` SHALL fail on a phase document that breaks this form.

#### Scenario: Each phase document holds its stages in order
- **WHEN** the four phase documents are inspected and `maintainer/check_tree.py` runs on the repo tree
- **THEN** `idea.md` holds the stages Intake, Facts, Product design, Architecture design, Program design, Slices and tests, Write, Checks and gate, in that order, with no stage `Test design`, no stage `Side work` and no second `Intake`
- **AND** `build.md` holds the stages Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off, and no stage `Trouble`
- **AND** `verify.md` holds the stages Intake, Mechanical checks, Reading checks, Report and verdict, Fix round, Result gate and hand-off, and no stage `Repo checks`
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
