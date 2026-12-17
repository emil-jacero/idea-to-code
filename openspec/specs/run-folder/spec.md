# run-folder Specification

## Purpose

Defines where the working files and the state of one run of the flow live, so that several runs in one repo never write the same file, and a run can pause and go on in another session.

## Requirements

### Requirement: The run folder carries the name of the change
After the write stage of the Idea phase has written the change, the run folder SHALL carry the name of the change. The change takes the run name, so the run folder is renamed only when a run cut into several changes gives a change a name of its own.

#### Scenario: The change gets another name than the idea
- **WHEN** the write stage writes a change whose name differs from the name of the run folder, as a part of a run cut into several changes
- **THEN** the run folder is the folder `<change>` among the run folders of the project
- **AND** no folder of the old name is left

### Requirement: A run in work is not entered without the owner
A step command that finds, at its start, that the last event of `run.yaml` is `started` SHALL put one question to the owner before any other write: go on, or stop. Another session can be at work on the run, or a session ended without an event.

#### Scenario: A second session starts on the same run
- **WHEN** a build runs in one session, and the owner starts the build of the same change in a second session
- **THEN** the second session asks the owner whether to go on or to stop
- **AND** on the answer to stop it writes nothing

#### Scenario: A session ended without an event
- **WHEN** the last event is `started`, and the owner answers to go on
- **THEN** the step command appends a new event `started` and runs its steps

### Requirement: No step command removes a run folder
A step command SHALL NOT remove a run folder, also not after the last step of the flow.

#### Scenario: Verify has passed
- **WHEN** Ship has ended and the result gate has an outcome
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

### Requirement: Each run has one run folder
Each run SHALL have one run folder, `<run folder>`, outside the repo: `<home>/.i2c/runs/<project>/<name>/`, where `<home>` is the home folder of the person, `<project>` the full path of the main checkout with each `/` turned into `-`, and `<name>` the kebab form of the run name. A step command that finds no run folder for its run SHALL create it. A step command SHALL write a working file of the run only into that folder or into the change folder of the run.

#### Scenario: The Idea phase starts a run
- **WHEN** the owner starts the Idea phase with an idea, and no run folder of that name exists
- **THEN** the run folder exists and holds `run.yaml`
- **AND** the grill writes no file of the checkout, apart from the move forward of the fresh-base check

#### Scenario: A decided change starts a run
- **WHEN** the owner starts the Idea phase with a small change that is decided, and the grill asks no question
- **THEN** the Idea phase creates the run folder before it writes the first ledger entry

#### Scenario: Session in a linked worktree
- **WHEN** a step command runs in a linked worktree of the repo
- **THEN** it uses the same run folder as a session in the main checkout

#### Scenario: Two checkouts with one folder name
- **WHEN** two checkouts at different paths carry the same folder name, and each starts a run of the same name
- **THEN** each run has its own run folder

#### Scenario: The run folder is outside the checkout
- **WHEN** a step command finds the run folder
- **THEN** the path it prints is not inside the main checkout and not inside a linked worktree

### Requirement: The grill writes only the run folder and the write stage writes the change
The grill of the Idea phase SHALL write nothing in the checkout, apart from the ledger of a refine, `openspec/changes/<change>/questions.yaml`. Before it writes, the write stage SHALL create or switch to the own branch of the change, and SHALL write the change folder on that branch. It SHALL NOT write on the default branch.

#### Scenario: A grill in a checkout
- **WHEN** the grill of the Idea phase has asked and settled its questions
- **THEN** `git status` of the checkout shows no new file, and the run folder holds the ledger

#### Scenario: The write stage on the default branch
- **WHEN** the write stage starts in a checkout that stands on the default branch
- **THEN** it creates or switches to the branch of the change before it writes the change folder
- **AND** the default branch holds no new commit

### Requirement: A run keeps its state as a list of step events
The run folder SHALL hold `run.yaml` with the name of the run, the time it was created, and a list of events. Each of the four step commands, idea, build, verify and ship, SHALL append an event `started` when it starts, an event `ended` when its last step is done, and an event `stopped` with a note when it ends before its last step. A step command SHALL append each event through the ledger tool, and SHALL NOT write `run.yaml` in any other way. No event SHALL be changed or deleted.

#### Scenario: The Idea phase ends
- **WHEN** the Idea phase has named the build command at the end of its plan gate, or the owner parked the change
- **THEN** the last event of `run.yaml` has the step `idea` and the event `ended`

#### Scenario: The Idea phase waits at the plan gate
- **WHEN** the Idea phase ends while the plan gate waits for the owner
- **THEN** the last event of `run.yaml` has the step `idea` and the event `stopped`
- **AND** its note names the plan gate

#### Scenario: The file parses after each write
- **WHEN** a step command has appended an event
- **THEN** `run.yaml` parses as YAML

#### Scenario: Ship ends
- **WHEN** Ship has marked the pull request ready for review, or has merged it
- **THEN** the last event of `run.yaml` has the step `ship` and the event `ended`

#### Scenario: Ship waits for the final review
- **WHEN** Ship ends while the final review waits for the owner
- **THEN** the last event of `run.yaml` has the step `ship` and the event `stopped`
- **AND** its note names the commit of the review

### Requirement: A run of the two old phases resumes in the Idea phase
A `run.yaml` that holds events of the steps `explore` or `propose` SHALL still parse. A run whose last events are of those steps SHALL resume in the Idea phase, from its ledger.

#### Scenario: An old run is resumed
- **WHEN** the owner starts the Idea phase on a run whose `run.yaml` holds an event `ended` of the step `explore`
- **THEN** the Idea phase goes on from the ledger of that run
- **AND** the old events are the same, and the new event of the step `idea` is the last one

### Requirement: Captures of the Idea phase wait in the run folder
A glossary term or a decision record that the owner ticks on a card of the Idea phase SHALL be written into `<run folder>/captures/`, in the form of its file. A capture of the write stage SHALL wait there too, until the write stage writes the captures. The write stage SHALL write each capture into the repo's own file and remove it from `captures/`. A decision record SHALL get its number at that write.

#### Scenario: A term is captured in the grill
- **WHEN** the owner ticks a term on a glossary card of the Idea phase
- **THEN** the term stands in a file under `<run folder>/captures/`
- **AND** the glossary file of the repo is not changed

#### Scenario: The write stage writes the captures
- **WHEN** the write stage runs for a run whose `captures/` holds a term and a decision record
- **THEN** the glossary file of the repo holds the term
- **AND** the decision record stands in the repo's ADR folder under the next free number
- **AND** `captures/` is empty

#### Scenario: A change is parked before it is built
- **WHEN** the owner parks the change at the plan gate
- **THEN** the write stage has already written the captures into the repo, and `captures/` is empty

### Requirement: A capture waits only until the write stage has written it
After the write stage has written the captures, in build and in verify, and outside a run, a capture SHALL go into the repo's file at once.

#### Scenario: A term is captured in build or verify
- **WHEN** the owner answers yes to a capture question in build or in verify
- **THEN** the glossary file of the repo holds the term
- **AND** `captures/` holds no file for it

#### Scenario: A term is captured outside a run
- **WHEN** the owner answers yes to a capture question in a session that no step command of the flow started
- **THEN** the glossary file of the repo holds the term

### Requirement: A run of the workspace has its run folder
A run of the workspace SHALL have one run folder, `<home>/.i2c/runs/<project>/<name>/`, where `<project>` is the full path of the workspace folder with each `/` turned into `-`, also when the workspace is no git repo. Its ledger SHALL stay in that run folder, because the run writes no change folder. Its thread SHALL carry the run name, a short title with no workspace part, as the thread of any run does.

#### Scenario: A plain folder
- **WHEN** a run of the workspace starts in a workspace folder that is no git repo
- **THEN** its run folder stands under `<home>/.i2c/runs/` with the path of the workspace folder as its project, and holds `run.yaml` and the ledger

#### Scenario: The run ends
- **WHEN** the run of the workspace ends with its lines
- **THEN** its ledger is still in its run folder, and no change folder holds it
