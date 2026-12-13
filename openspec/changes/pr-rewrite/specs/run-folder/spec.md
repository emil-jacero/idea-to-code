## MODIFIED Requirements

### Requirement: The run folder carries the name of the change
After the write stage of the Idea phase has written the change, the run folder SHALL carry the name of the change. The change takes the run name, so the run folder is renamed only when a run cut into several changes gives a change a name of its own.

#### Scenario: The change gets another name than the idea
- **WHEN** the write stage writes a change whose name differs from the name of the run folder, as a part of a run cut into several changes
- **THEN** the run folder is the folder `<change>` among the run folders of the project
- **AND** no folder of the old name is left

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

### Requirement: A run of the workspace has its run folder
A run of the workspace SHALL have one run folder, `<home>/.i2c/runs/<project>/<name>/`, where `<project>` is the full path of the workspace folder with each `/` turned into `-`, also when the workspace is no git repo. Its ledger SHALL stay in that run folder, because the run writes no change folder. Its thread SHALL carry the run name, a short title with no workspace part, as the thread of any run does.

#### Scenario: A plain folder
- **WHEN** a run of the workspace starts in a workspace folder that is no git repo
- **THEN** its run folder stands under `<home>/.i2c/runs/` with the path of the workspace folder as its project, and holds `run.yaml` and the ledger

#### Scenario: The run ends
- **WHEN** the run of the workspace ends with its lines
- **THEN** its ledger is still in its run folder, and no change folder holds it
