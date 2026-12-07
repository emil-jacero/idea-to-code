## MODIFIED Requirements

### Requirement: The state of a run is a list of step events
The run folder SHALL hold `run.yaml` with the name of the run, the time it was created, and a list of events. Each of the four step commands and of the three runbook commands SHALL append an event `started` when it starts, `ended` when its last step is done, and `stopped` with a note when it ends before its last step. Each SHALL append events only through the ledger tool. No event SHALL be changed or deleted.

#### Scenario: Explore ends
- **WHEN** explore has named the next step
- **THEN** the last event of `run.yaml` has the step `explore` and the event `ended`

#### Scenario: Propose waits at the plan gate
- **WHEN** propose ends while the plan gate waits for the owner
- **THEN** the last event of `run.yaml` has the step `propose` and the event `stopped`
- **AND** its note names the plan gate

#### Scenario: The file parses after each write
- **WHEN** a step command has appended an event
- **THEN** `run.yaml` parses as YAML

#### Scenario: A runbook run waits for a go
- **WHEN** `runbook-run` ends its turn while the go of a target waits for the owner
- **THEN** the last event of `run.yaml` has the step `runbook-run` and the event `stopped`, and its note names the target
