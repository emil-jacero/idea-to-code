## MODIFIED Requirements

### Requirement: The runner takes the stages of verify
`--stage` SHALL take each stage of the build, each stage of verify and each stage of Ship. The stages of verify are Intake, Mechanical checks, Reading checks, Report and verdict, and Fix round. The stages of Ship are Final review, Push and checks, Archive, and Ready and merge. It SHALL refuse any other stage, the stage Result gate and hand-off included.

#### Scenario: A stage of verify
- **WHEN** `runner.py run test --run <run folder> --stage "Mechanical checks"` runs
- **THEN** the line of the log holds the stage `Mechanical checks`

#### Scenario: A stage of Ship
- **WHEN** `runner.py run test --run <run folder> --stage "Push and checks"` runs
- **THEN** the line of the log holds the stage `Push and checks`

#### Scenario: The retired stage is refused
- **WHEN** `runner.py run test --run <run folder> --stage "Result gate and hand-off"` runs
- **THEN** the runner refuses the stage and runs nothing
