## ADDED Requirements

### Requirement: The stage of a run is a record of its own type
The log SHALL hold the stage of a run as a record of the type `stage`, loaded from a type file as every type is, with the name of the stage, the slice that the stage works on when it has one, and the session. The type file SHALL hold the stage names of each phase as data, and a record SHALL be refused when the phase of its envelope does not hold its name. The stage of a run SHALL be the newest `stage` record.

#### Scenario: A stage record is written
- **WHEN** a session runs `context-record add stage --name "Program design"` in a run whose phase is `idea`
- **THEN** the exit code is 0 and the log holds one `stage` record with that name

#### Scenario: A name that the phase does not hold is refused
- **WHEN** a session runs `context-record add stage --name "Fix round"` in a run whose phase is `idea`
- **THEN** the exit code is 1, standard error names the field, and the log is unchanged

#### Scenario: The newest stage is the stage of the run
- **WHEN** the log holds a `stage` record `Facts` and a later one `Product design`
- **THEN** the replayed state of the run gives `Product design` as its stage

#### Scenario: The stage names are those of the reference docs
- **WHEN** the tests of the reference docs run
- **THEN** one test fails when the stage names of a phase in the type file differ from the stage names of that phase in the reference docs

### Requirement: A stage record is no event
A `stage` record SHALL be no `event`. The newest event of a run, the run of a session and the last event of the resume print SHALL be the same with a `stage` record and without it.

#### Scenario: A stage record after a started event
- **WHEN** a `stage` record with no session is written after the `started` event of a session
- **THEN** the run of that session is still found from the log, and the resume print shows the `started` event as the last event
