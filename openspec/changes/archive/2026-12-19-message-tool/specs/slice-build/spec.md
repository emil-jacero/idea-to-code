## ADDED Requirements

### Requirement: The build records each stage with its slice
The slice-build skill SHALL tell the session to run `context-send stage <stage name>` at the start of each of the six stages of the build, and to name the slice with `--slice S<n>` at the stages Tests first and Code. The stage Intake SHALL so open the build with a stage opener in the thread of the run.

#### Scenario: The slice-build skill names the call at each stage
- **WHEN** the text of the slice-build skill is read
- **THEN** each of the six stages names `context-send stage` with its stage name, and the stages Tests first and Code name `--slice`

#### Scenario: The checklist follows the slice
- **WHEN** a build starts the stage Tests first of S3 and runs `context-send stage "Tests first" --slice S3`
- **THEN** the next message of the run shows `Build: S3` as `doing` in the checklist of the thread
