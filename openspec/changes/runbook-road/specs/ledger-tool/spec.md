## MODIFIED Requirements

### Requirement: Each entry holds a type
Each entry written by `ask`, `choice` or `replace` SHALL hold `type: decision`, and each entry written by `finding add` SHALL hold `type: finding`. `check` SHALL accept no other type.

#### Scenario: A new entry
- **WHEN** `ask` or `choice` writes an entry
- **THEN** the entry holds `type: decision`

#### Scenario: Another type
- **WHEN** `check` runs on a ledger with an entry of `type: want`
- **THEN** the exit code is 1 and the output names the entry and the accepted types

### Requirement: The tool appends the events of a run
`event` SHALL append one event of the step `explore`, `propose`, `build`, `verify`, `runbook-capture`, `runbook-run` or `runbook-learn` and the kind `started`, `ended` or `stopped` to `run.yaml`, with the time from the clock and a note. It SHALL require a note for `stopped`. It SHALL change no earlier event, and it SHALL create `run.yaml` with the name and the creation time when none exists.

#### Scenario: A step starts
- **WHEN** a session runs `event --step explore --event started` on a run folder with no `run.yaml`
- **THEN** `run.yaml` holds the name, the creation time and one event `started`

#### Scenario: A step stops without a note
- **WHEN** a session runs `event --event stopped` with no note
- **THEN** the exit code is 1 and `run.yaml` is not changed

#### Scenario: The events stay
- **WHEN** a session appends a second event
- **THEN** the first event is the same, and the new event is the last one

#### Scenario: A runbook step
- **WHEN** a session runs `event --step runbook-run --event started`
- **THEN** the exit code is 0, and the last event has the step `runbook-run`

#### Scenario: An unknown step
- **WHEN** a session runs `event --step deploy --event started`
- **THEN** the exit code is 2, and `run.yaml` is not changed

## ADDED Requirements

### Requirement: A finding is written with its step and kind
`finding add` SHALL write an entry with `type: finding`, the step of the run, the kind `deviation`, `issue` or `problem`, the text of what happened, the time, and `status: open`. A finding SHALL hold no options and no predictions. The call SHALL exit 1 and write nothing when the kind is not one of the three or the text is empty.

#### Scenario: A finding is added
- **WHEN** a session runs `finding add` with a step, the kind `issue` and a text
- **THEN** the ledger holds a new entry with `type: finding`, that step, that kind, that text and `status: open`, and `check` passes

#### Scenario: A finding of an unknown kind
- **WHEN** a session runs `finding add` with the kind `idea`
- **THEN** the exit code is 1 and the ledger is not changed

### Requirement: A finding is fixed with a commit
`finding fix` SHALL set an open finding to `status: fixed` and write the commit that fixed it and the time. It SHALL exit 1 and change nothing for a finding that is fixed already, for an entry that is no finding, and for a commit that the repo does not hold.

#### Scenario: A finding is fixed
- **WHEN** a session runs `finding fix` on an open finding with a commit that the repo holds
- **THEN** the finding holds `status: fixed` and that commit, and `check` passes

#### Scenario: A decision cannot be fixed
- **WHEN** a session runs `finding fix` on an entry of `type: decision`
- **THEN** the exit code is 1 and the ledger is not changed
