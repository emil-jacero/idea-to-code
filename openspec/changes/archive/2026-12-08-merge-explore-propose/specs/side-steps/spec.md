## REMOVED Requirements

### Requirement: Explore and propose both run side steps
**Reason**: Explore and propose are one Idea phase.
**Migration**: See "The Idea phase runs side steps".

### Requirement: A cited side step is kept as evidence
**Reason**: Its text and scenarios named explore and propose, and the ledger now moves at the write stage.
**Migration**: See "A side step that is cited is kept as evidence".

### Requirement: Every other side step is temporary
**Reason**: Its scenario named explore.
**Migration**: See "A side step that nothing cites is temporary".

### Requirement: Propose moves the evidence into the change
**Reason**: The write stage of the Idea phase does the move.
**Migration**: See "The write stage moves the evidence into the change".

## ADDED Requirements

### Requirement: The Idea phase runs side steps
The Idea phase SHALL settle an open assumption with a research run or a prototype, in the grill or in the write stage. An open assumption in the write stage SHALL NOT send the owner to another command.

#### Scenario: An assumption shows up in the write stage
- **WHEN** the write stage meets a fact that the design rests on and that only running code or a wider search can settle
- **THEN** it runs the side step, and goes on with its finding

#### Scenario: A finding overturns a settled entry
- **WHEN** the finding of a side step contradicts what a settled entry of the ledger rests on
- **THEN** the Idea phase writes a new entry that replaces the old one
- **AND** when the new choice is an owner decision, it asks the owner before it writes the change

### Requirement: A side step that is cited is kept as evidence
A side step that a ledger entry or a claim cites SHALL write into an evidence folder, `evidence/<nn>-<name>/`, in the folder that holds the ledger: in the run folder until the write stage has moved the ledger, and in the change folder after that. `<nn>` SHALL be the next free two-digit number of that `evidence/` folder, taken by the session.

#### Scenario: A side step of the grill
- **WHEN** the grill pauses on an open assumption and starts a prototype
- **THEN** the files of the prototype stand in `<run folder>/evidence/<nn>-<name>/`

#### Scenario: A side step before the write stage has moved the ledger
- **WHEN** a side step starts for a run whose change folder exists and whose ledger is still in the run folder
- **THEN** its files stand in `<run folder>/evidence/<nn>-<name>/`, and the write stage moves them with the ledger

#### Scenario: A side step after the write stage has moved the ledger
- **WHEN** a side step starts for a run whose ledger is in the change folder
- **THEN** its files stand in `openspec/changes/<change>/evidence/<nn>-<name>/`

### Requirement: A side step that nothing cites is temporary
A side step of a run that no ledger entry and no claim cites SHALL write into `<run folder>/scratch/<name of the side step>/`. When an entry or a claim cites it later, its folder SHALL move into the evidence folder. A research run that serves no run SHALL write into `<research folder>/<name of the research>/`. A prototype that serves no run SHALL work in a temporary folder outside any repo.

#### Scenario: Background reading in the grill
- **WHEN** the owner asks for research in the grill that no question of the grill rests on
- **THEN** its note stands under `<run folder>/scratch/`

#### Scenario: A temporary note is cited later
- **WHEN** a later ledger entry rests on a note under `scratch/`
- **THEN** the folder of the note stands under `evidence/` with the next free number, and the entry names it

#### Scenario: Research with no run
- **WHEN** the owner asks for research and no run is in work in the conversation
- **THEN** its note stands under the research folder of the project

### Requirement: The write stage moves the evidence into the change
The write stage SHALL move each folder of the run folder's `evidence/` into `openspec/changes/<change>/evidence/`, under the same folder name. The folder `scratch/` SHALL stay in the run folder.

#### Scenario: Evidence of the grill reaches the change
- **WHEN** the write stage has written the change folder for a run whose `evidence/` holds two folders
- **THEN** `openspec/changes/<change>/evidence/` holds both folders under their names
- **AND** the `design.md` of the change points at each of them
