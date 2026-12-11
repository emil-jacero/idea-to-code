# side-steps Specification

## Purpose

Defines where the research runs and the prototypes of a run write their files, which of them are kept as evidence, and which may run at the same time, so that side steps never collide and their findings survive a pause.

## Requirements

### Requirement: The session names the folder of a side step
Before a side step starts, the session SHALL create the folder of the side step and give the side step its full path. The side step SHALL write its kept files only into that folder, SHALL NOT write the ledger, and SHALL commit nothing.

#### Scenario: Two research runs at once
- **WHEN** the session starts two research runs for one run at the same time
- **THEN** each has a folder of its own, created before it started
- **AND** neither writes a file in the folder of the other

#### Scenario: The report of a side step
- **WHEN** a side step reports its finding
- **THEN** the session writes the finding into the ledger, and the side step has written no ledger entry

### Requirement: Side steps that need no owner run in the background
A research run and a runnable check SHALL be able to run in the background, several at the same time, while the session goes on. A logic demo and a UI prototype SHALL run in the foreground, one at a time, because the owner drives them.

#### Scenario: The grill goes on during research
- **WHEN** a research run is in work for one entry of the ledger
- **THEN** that entry keeps the status `open`
- **AND** the grill asks the other questions that the frontier allows

#### Scenario: Two UI prototypes
- **WHEN** a second UI prototype is asked for while the first is shown to the owner
- **THEN** the second starts after the first has ended

### Requirement: The working copy of a UI prototype stays outside the repo
The detached worktree in which a UI prototype runs the app SHALL stand in a temporary folder outside any repo, and SHALL be removed when the prototype ends. Only the patch, the screenshots and the note of the prototype SHALL stand in the folder of the side step.

#### Scenario: A UI prototype ends
- **WHEN** a UI prototype has answered its question
- **THEN** `git worktree list` shows no worktree of the prototype
- **AND** the folder of the side step holds the patch, the screenshots and the `README.md`

### Requirement: The Idea phase runs side steps
The Idea phase SHALL settle an unknown that reading does not settle with a research run or an experiment (a prototype or a runnable check), in the grill or in the write stage. An unknown in the write stage SHALL NOT send the owner to another command.

#### Scenario: An assumption shows up in the write stage
- **WHEN** the write stage meets a fact that the design rests on and that the session cannot state with a source after it read the repo, the tools and the docs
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
