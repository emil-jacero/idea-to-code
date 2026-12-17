## MODIFIED Requirements

### Requirement: The check finds a broken ledger
`check` SHALL fail on an unknown value of `phase`, `scope`, `kind`, `status`, `type` or `leads_to`, on an id that stands twice, on `replaces` that names no entry, and on `opened_by` that names neither an entry nor the word `idea`. The values of `phase` SHALL be `idea`, `build`, `verify` and `ship`, and `check` SHALL also accept `explore` and `propose` in a ledger written before the Idea phase existed.

#### Scenario: A duplicate id
- **WHEN** `check` runs on a ledger in which two entries hold the id `dup`
- **THEN** the exit code is 1 and the output names `dup`

#### Scenario: An old ledger with the phase explore
- **WHEN** `check` runs on a ledger whose entries hold `phase: explore` and `phase: propose`
- **THEN** the exit code is 0

#### Scenario: A parent that no entry holds
- **WHEN** `check` runs on a ledger in which one entry holds an `opened_by` that is neither the id of an entry nor the word `idea`
- **THEN** the exit code is 1 and the output names the entry

### Requirement: The tool appends the events of a run
`event` SHALL append one event of the step `idea`, `build`, `verify` or `ship` and the kind `started`, `ended` or `stopped` to `run.yaml`, with the time from the clock and a note. It SHALL refuse the step `explore` or `propose` for a new event, and SHALL accept `run.yaml` of an earlier run that holds events of those steps. It SHALL require a note for `stopped`. It SHALL change no earlier event, and it SHALL create `run.yaml` with the name and the creation time when none exists.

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

#### Scenario: Ship starts
- **WHEN** a session runs `event --step ship --event started` on a run folder
- **THEN** `run.yaml` holds one more event `started` of the step `ship`, and the earlier events are the same

### Requirement: A new write names the phase idea
`ask`, `choice` and `replace` SHALL take `idea`, `build`, `verify` or `ship` as `--phase`. They SHALL refuse `explore` and `propose` for a new write, SHALL exit 2 and SHALL write nothing. A ledger that holds an entry of the phase `explore` or `propose` SHALL stay valid, and its entries SHALL be read as entries of the Idea phase.

#### Scenario: A question in the Idea phase
- **WHEN** a session runs `ask --phase idea` with a complete question
- **THEN** the ledger holds an open entry with `phase: idea`

#### Scenario: An old phase for a new write
- **WHEN** a session runs `ask --phase explore` with a complete question
- **THEN** the exit code is 2, the output names the phase, and the ledger holds no new entry

#### Scenario: A question in Ship
- **WHEN** a session runs `ask --phase ship` with a complete question
- **THEN** the ledger holds an open entry with `phase: ship`
