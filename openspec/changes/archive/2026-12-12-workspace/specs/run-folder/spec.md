## ADDED Requirements

### Requirement: A run of the workspace has its run folder
A run of the workspace SHALL have one run folder, `<home>/.i2c/runs/<project>/<name>/`, where `<project>` is the full path of the workspace folder with each `/` turned into `-`, also when the workspace is no git repo. Its ledger SHALL stay in that run folder, because the run writes no change folder. Its thread SHALL be named `<workspace>/<name>`, where `<workspace>` is the folder name of the workspace.

#### Scenario: A plain folder
- **WHEN** a run of the workspace starts in a workspace folder that is no git repo
- **THEN** its run folder stands under `<home>/.i2c/runs/` with the path of the workspace folder as its project, and holds `run.yaml` and the ledger

#### Scenario: The run ends
- **WHEN** the run of the workspace ends with its lines
- **THEN** its ledger is still in its run folder, and no change folder holds it
