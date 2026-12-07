# run-folder Specification

## Purpose

Defines where the working files and the state of one run of the flow live, so that several runs in one repo never write the same file, and a run can pause and go on in another session.

## Requirements

### Requirement: One run folder per run
Each run SHALL have one run folder, `<run folder>`, outside the repo: `<home>/.i2c/runs/<project>/<name>/`, where `<home>` is the home folder of the person, `<project>` the full path of the main checkout with each `/` turned into `-`, and `<name>` the short name of the idea in kebab-case. A step command that finds no run folder for its run SHALL create it. A step command SHALL write a working file of the run only into that folder or into the change folder of the run.

#### Scenario: Explore starts a run
- **WHEN** the owner starts explore with an idea, and no run folder of that name exists
- **THEN** the run folder exists and holds `run.yaml`
- **AND** explore writes no file of the checkout, apart from the move forward of the fresh-base check

#### Scenario: Propose starts a run with no explore
- **WHEN** propose starts on the fast path, and no run folder exists for the work
- **THEN** propose creates the run folder before it writes the first ledger entry

#### Scenario: Session in a linked worktree
- **WHEN** a step command runs in a linked worktree of the repo
- **THEN** it uses the same run folder as a session in the main checkout

#### Scenario: Two checkouts with one folder name
- **WHEN** two checkouts at different paths carry the same folder name, and each starts a run of the same name
- **THEN** each run has its own run folder

#### Scenario: The run folder is outside the checkout
- **WHEN** a step command finds the run folder
- **THEN** the path it prints is not inside the main checkout and not inside a linked worktree

### Requirement: The run folder carries the name of the change
After propose has written the change, the run folder SHALL carry the name of the change.

#### Scenario: The change gets another name than the idea
- **WHEN** propose writes a change whose name differs from the name of the run folder
- **THEN** the run folder is the folder `<change>` among the run folders of the project
- **AND** no folder of the old name is left

### Requirement: The state of a run is a list of step events
The run folder SHALL hold `run.yaml` with the name of the run, the time it was created, and a list of events. Each of the four step commands SHALL append an event `started` when it starts, an event `ended` when its last step is done, and an event `stopped` with a note when it ends before its last step. A step command SHALL append each event through the ledger tool, and SHALL NOT write `run.yaml` in any other way. No event SHALL be changed or deleted.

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

### Requirement: A run in work is not entered without the owner
A step command that finds, at its start, that the last event of `run.yaml` is `started` SHALL put one question to the owner before any other write: go on, or stop. Another session can be at work on the run, or a session ended without an event.

#### Scenario: A second session starts on the same run
- **WHEN** a build runs in one session, and the owner starts the build of the same change in a second session
- **THEN** the second session asks the owner whether to go on or to stop
- **AND** on the answer to stop it writes nothing

#### Scenario: A session ended without an event
- **WHEN** the last event is `started`, and the owner answers to go on
- **THEN** the step command appends a new event `started` and runs its steps

### Requirement: Captures of explore wait in the run folder
A glossary term or a decision record that explore captures on the owner's yes SHALL be written into `<run folder>/captures/`, in the form of its file. A capture of propose SHALL wait there too, until propose has written the captures. Propose SHALL write each capture into the repo's own file and remove it from `captures/`. A decision record SHALL get its number at that write.

#### Scenario: A term is captured in explore
- **WHEN** the owner answers yes to a capture question in explore
- **THEN** the term stands in a file under `<run folder>/captures/`
- **AND** the glossary file of the repo is not changed

#### Scenario: Propose writes the captures
- **WHEN** propose runs for a run whose `captures/` holds a term and a decision record
- **THEN** the glossary file of the repo holds the term
- **AND** the decision record stands in the repo's ADR folder under the next free number
- **AND** `captures/` is empty

#### Scenario: Explore ends with no change
- **WHEN** explore ends, and the owner starts no propose
- **THEN** the captures stay in the run folder, and the record of explore lists them

### Requirement: A capture waits only while propose can still write it
In propose after it has written the captures, in build and in verify, and outside a run, a capture SHALL go into the repo's file at once.

#### Scenario: A term is captured in build or verify
- **WHEN** the owner answers yes to a capture question in build or in verify
- **THEN** the glossary file of the repo holds the term
- **AND** `captures/` holds no file for it

#### Scenario: A term is captured outside a run
- **WHEN** the owner answers yes to a capture question in a session that no step command of the flow started
- **THEN** the glossary file of the repo holds the term

### Requirement: No step command removes a run folder
A step command SHALL NOT remove a run folder, also not after the last step of the flow.

#### Scenario: Verify has passed
- **WHEN** verify has passed and the result gate has an outcome
- **THEN** the run folder of the change still exists with its `run.yaml`

### Requirement: The research folder of a project
A research run that serves no run SHALL write into `<research folder>/<name of the research>/`. `<research folder>` SHALL be `<home>/.i2c/research/<project>/`, with `<home>` and `<project>` as for the run folder.

#### Scenario: A research run with no run
- **WHEN** the owner asks for a research that serves no run
- **THEN** its note stands under `<home>/.i2c/research/<project>/`, outside the checkout

### Requirement: A run folder in the old place is brought over
A step command that finds no run folder for its run in the new place, and finds one at `.i2c/runs/<name>/` under the root of the main checkout, SHALL bring that folder to the new place before any other write of the run, and SHALL tell the owner both paths. It SHALL move the folder when the session can write the main checkout, and SHALL copy it and leave the old one when the session cannot.

#### Scenario: A run from before the update
- **WHEN** a step command starts for a run whose folder stands only at `.i2c/runs/<name>/` under the main checkout
- **THEN** the run folder in the new place holds the `run.yaml` of that run
- **AND** the step command names both paths to the owner

### Requirement: The new place wins
When the old place and the new place both hold a run, a step command SHALL use the run folder in the new place, and SHALL change nothing in the old one.

#### Scenario: Both places hold the run
- **WHEN** a step command starts for a run whose folder stands in both places
- **THEN** it uses the run folder in the new place
- **AND** the folder in the old place is unchanged
