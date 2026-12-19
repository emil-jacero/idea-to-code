## ADDED Requirements

### Requirement: The resume print shows the stage of the run
`context-print resume` SHALL print the stage of the run: the name of the newest `stage` record, with its slice when it holds one. For a run that holds no `stage` record it SHALL print no line of a stage.

#### Scenario: The stage of the run
- **WHEN** the newest `stage` record of the run holds the name `Tests first` and the slice `S2`
- **THEN** `resume` shows one line of the stage that holds `Tests first` and `S2`

#### Scenario: A run with no stage
- **WHEN** the log of a run holds no `stage` record, as the log of a run from before this record type
- **THEN** `resume` exits 0 and its output holds no line of a stage
