## MODIFIED Requirements

### Requirement: No step command removes a run folder
A step command SHALL NOT remove a run folder, also not after the last step of the flow.

#### Scenario: Verify has passed
- **WHEN** Ship has ended and the result gate has an outcome
- **THEN** the run folder of the change still exists with its `run.yaml`

### Requirement: A run keeps its state as a list of step events
The run folder SHALL hold `run.yaml` with the name of the run, the time it was created, and a list of events. Each of the four step commands, idea, build, verify and ship, SHALL append an event `started` when it starts, an event `ended` when its last step is done, and an event `stopped` with a note when it ends before its last step. A step command SHALL append each event through the ledger tool, and SHALL NOT write `run.yaml` in any other way. No event SHALL be changed or deleted.

#### Scenario: The Idea phase ends
- **WHEN** the Idea phase has named the build command at the end of its plan gate, or the owner parked the change
- **THEN** the last event of `run.yaml` has the step `idea` and the event `ended`

#### Scenario: The Idea phase waits at the plan gate
- **WHEN** the Idea phase ends while the plan gate waits for the owner
- **THEN** the last event of `run.yaml` has the step `idea` and the event `stopped`
- **AND** its note names the plan gate

#### Scenario: The file parses after each write
- **WHEN** a step command has appended an event
- **THEN** `run.yaml` parses as YAML

#### Scenario: Ship ends
- **WHEN** Ship has marked the pull request ready for review, or has merged it
- **THEN** the last event of `run.yaml` has the step `ship` and the event `ended`

#### Scenario: Ship waits for the final review
- **WHEN** Ship ends while the final review waits for the owner
- **THEN** the last event of `run.yaml` has the step `ship` and the event `stopped`
- **AND** its note names the commit of the review
