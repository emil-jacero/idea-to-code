# Spec Delta

## MODIFIED Requirements

### Requirement: At chief the chief of staff starts the runs
At `chief`, the chief of staff SHALL start one worker session per run, and the run of each worker SHALL be at `run`. A run that a session other than a worker starts in a repo at `chief` SHALL be at `run` too. In `agy`, and with Plannotator off, `chief` SHALL act as `run`.

#### Scenario: A run in a repo at chief
- **WHEN** the owner starts the Idea phase by hand in a repo whose `i2c.yaml` holds `global.autonomy: chief`
- **THEN** the first answer of the Idea phase names `run` and says that it comes from `chief` in `i2c.yaml`

### Requirement: Where the value of a run comes from
The value of a run SHALL be, in this order: the value that its run file holds, written from the owner's words; else `run`, written into the run file when the owner started the run as a new Inbox thread; else the default of the workspace, `global.autonomy` in the workspace file; else the default of the project, `global.autonomy` in the `i2c.yaml` of the repo; else `step`. In both files `chief` SHALL be read as `run`.

#### Scenario: No value anywhere
- **WHEN** the print command runs for a run with no autonomy in its run file, in a repo whose `i2c.yaml` holds no `global.autonomy` and that has no workspace file
- **THEN** it prints `step` and says that the value is the default of the flow

#### Scenario: The default of the project
- **WHEN** the print command runs for a run with no autonomy in its run file, in a repo whose `i2c.yaml` holds `global.autonomy: run`
- **THEN** it prints `run` and names `i2c.yaml` as the place

#### Scenario: Both places hold a value
- **WHEN** the run file holds `step` from the owner's words and `i2c.yaml` holds `global.autonomy: run`
- **THEN** the print command prints `step` and names the run file and the owner's words as the place

#### Scenario: A run started as a new Inbox thread
- **WHEN** the owner starts a run with a new Inbox thread to a session, in a repo whose `i2c.yaml` holds no `global.autonomy`
- **THEN** the run file holds `run` with the source `thread`, and the print command names the new thread as the place

#### Scenario: A default of chief
- **WHEN** the print command runs for a run with no autonomy in its run file, in a repo whose `i2c.yaml` holds `global.autonomy: chief`
- **THEN** it prints `run` and names `chief` in `i2c.yaml` as the place

#### Scenario: The workspace file states a value
- **WHEN** the print command runs for a run with no autonomy in its run file, the workspace file holds `global.autonomy: run` and the `i2c.yaml` of the repo holds `global.autonomy: step`
- **THEN** it prints `run` and names the workspace file as the place
