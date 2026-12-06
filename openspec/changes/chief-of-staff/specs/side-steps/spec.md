# side-steps delta

## MODIFIED Requirements

### Requirement: A cited side step is kept as evidence
A side step that a ledger entry or a claim cites SHALL write into an evidence folder, `evidence/<nn>-<name>/`, in the folder that holds the ledger: in the run folder until propose has moved the ledger, and in the change folder after that. `<nn>` SHALL be the next free two-digit number of that `evidence/` folder, taken by the session.

#### Scenario: A side step of explore
- **WHEN** the grill pauses on an open assumption and starts a prototype
- **THEN** the files of the prototype stand in `<run folder>/evidence/<nn>-<name>/`

#### Scenario: A side step before propose has moved the ledger
- **WHEN** a side step starts for a run whose change folder exists and whose ledger is still in the run folder
- **THEN** its files stand in `<run folder>/evidence/<nn>-<name>/`, and propose moves them with the ledger

#### Scenario: A side step after propose has moved the ledger
- **WHEN** a side step starts for a run whose ledger is in the change folder
- **THEN** its files stand in `openspec/changes/<change>/evidence/<nn>-<name>/`

### Requirement: Every other side step is temporary
A side step of a run that no ledger entry and no claim cites SHALL write into `<run folder>/scratch/<name of the side step>/`. When an entry or a claim cites it later, its folder SHALL move into the evidence folder. A research run that serves no run SHALL write into `<research folder>/<name of the research>/`. A prototype that serves no run SHALL work in a temporary folder outside any repo.

#### Scenario: Background reading in explore
- **WHEN** the owner asks for research in explore that no question of the grill rests on
- **THEN** its note stands under `<run folder>/scratch/`

#### Scenario: A temporary note is cited later
- **WHEN** a later ledger entry rests on a note under `scratch/`
- **THEN** the folder of the note stands under `evidence/` with the next free number, and the entry names it

#### Scenario: Research with no run
- **WHEN** the owner asks for research and no run is in work in the conversation
- **THEN** its note stands under the research folder of the project
