## MODIFIED Requirements

### Requirement: Each phase document holds its stages
Each of the four phase documents SHALL hold one section per stage of its phase, under a heading `## Stage <n>: <name>`, numbered from 1 in order. Each stage section SHALL hold a frame, a table with the rows `Runs`, `Goes in`, `Who acts`, `Checks`, `Comes out` and `Stops for the owner` in that order, and the steps of the stage as a numbered list.

#### Scenario: Each phase document holds its stages in order
- **WHEN** the four phase documents are read by verify's reader
- **THEN** `idea.md` holds the stages Intake, Facts, Product design, Architecture design, Program design, Slices and tests, Write, Checks and gate, in that order; `build.md` holds Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off; `verify.md` holds Intake, Mechanical checks, Reading checks, Report and verdict, Fix round, Result gate and hand-off; `ship.md` holds Archive, Pull request, Merge
- **AND** `verify.md` holds no stage `Repo checks` and no stage `Review`
