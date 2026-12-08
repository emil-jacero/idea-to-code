## MODIFIED Requirements

### Requirement: The check finds a broken ledger
`check` SHALL fail on an unknown value of `phase`, `scope`, `kind`, `status`, `type` or `leads_to`, on an id that stands twice, and on `opened_by` or `replaces` that names no entry. The values of `phase` SHALL be `idea`, `build` and `verify`, and `check` SHALL also accept `explore` and `propose` in a ledger written before the Idea phase existed.

#### Scenario: A duplicate id
- **WHEN** `check` runs on a ledger in which two entries hold the id `dup`
- **THEN** the exit code is 1 and the output names `dup`

#### Scenario: An old ledger with the phase explore
- **WHEN** `check` runs on a ledger whose entries hold `phase: explore` and `phase: propose`
- **THEN** the exit code is 0

### Requirement: The tool appends the events of a run
`event` SHALL append one event of the step `idea`, `build` or `verify` and the kind `started`, `ended` or `stopped` to `run.yaml`, with the time from the clock and a note. It SHALL refuse the step `explore` or `propose` for a new event, and SHALL accept `run.yaml` of an earlier run that holds events of those steps. It SHALL require a note for `stopped`. It SHALL change no earlier event, and it SHALL create `run.yaml` with the name and the creation time when none exists.

#### Scenario: A step starts
- **WHEN** a session runs `event --step idea --event started` on a run folder with no `run.yaml`
- **THEN** `run.yaml` holds the name, the creation time and one event `started`

#### Scenario: A step stops without a note
- **WHEN** a session runs `event --event stopped` with no note
- **THEN** the exit code is 1 and `run.yaml` is not changed

#### Scenario: The events stay
- **WHEN** a session appends a second event
- **THEN** the first event is the same, and the new event is the last one

#### Scenario: An old step is refused for a new event
- **WHEN** a session runs `event --step explore --event started`
- **THEN** the exit code is 2 and `run.yaml` is not changed

#### Scenario: An old run.yaml takes a new event
- **WHEN** a session runs `event --step idea --event started` on a run folder whose `run.yaml` holds events of the steps `explore` and `propose`
- **THEN** the old events are the same, and the new event is the last one

## ADDED Requirements

### Requirement: A new write names the phase idea
`ask`, `choice` and `replace` SHALL take `idea`, `build` or `verify` as `--phase`. They SHALL refuse `explore` and `propose` for a new write, SHALL exit 2 and SHALL write nothing. A ledger that holds an entry of the phase `explore` or `propose` SHALL stay valid, and its entries SHALL be read as entries of the Idea phase.

#### Scenario: A question in the Idea phase
- **WHEN** a session runs `ask --phase idea` with a complete question
- **THEN** the ledger holds an open entry with `phase: idea`

#### Scenario: An old phase for a new write
- **WHEN** a session runs `ask --phase explore` with a complete question
- **THEN** the exit code is 2, the output names the phase, and the ledger holds no new entry

### Requirement: The settled command finds the open entries
`settled --run <run folder>` SHALL read the ledger of the run folder and exit 0 when no entry holds the status `open`. It SHALL exit 1 and list each open entry when one or more are open. It SHALL write nothing. It SHALL exit 2 and name the missing file when the run folder holds no `questions.yaml`.

#### Scenario: No entry is open
- **WHEN** a session runs `settled --run <run folder>` on a temporary run folder whose entries are all settled, dropped or replaced
- **THEN** the exit code is 0

#### Scenario: Two entries are open
- **WHEN** a session runs `settled --run <run folder>` on a run folder with two open entries
- **THEN** the exit code is 1 and the output lists both entries
- **AND** `questions.yaml` and its hash file are byte for byte the same

#### Scenario: No ledger
- **WHEN** a session runs `settled --run <run folder>` on a run folder with no `questions.yaml`
- **THEN** the exit code is 2 and the output names the missing file
