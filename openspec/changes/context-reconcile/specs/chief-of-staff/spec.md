## MODIFIED Requirements

### Requirement: The chief of staff keeps no record of its own
The chief of staff SHALL keep no file of its own on its workers, apart from the brief and the session file of each worker. To say where the work stands, it SHALL read the Board cards of the project, the list of sessions of Claude Code and the resume print of each run (`context-print resume`). It SHALL NOT wait for a worker inside a turn, and SHALL NOT poll a worker.

#### Scenario: A fresh chief of staff session
- **WHEN** a new session becomes the chief of staff while worker sessions of the project are live
- **THEN** it lists each live worker with its thread and its state, from the three records alone

#### Scenario: A run with a log
- **WHEN** a worker is at work on a run whose log the converter or a step command wrote
- **THEN** the chief of staff states where that run stands from the resume print of its log, and reads no `run.yaml` and no `questions.yaml`

### Requirement: The name of a worker session has one form
The name of a worker session SHALL be a run name: a short title of at most 3 words and 24 characters, as `context-print name` counts them. The chief of staff SHALL pick the name by that standard. The start script SHALL check the name with `context-print name`, without `--new`, SHALL refuse a name that the check refuses, and SHALL then start no session.

#### Scenario: The name has the wrong form
- **WHEN** the start script runs with the name `Upload retries with backoff`
- **THEN** it exits with a status other than 0, names the limit of 3 words, and starts no session

#### Scenario: A short title
- **WHEN** the start script runs with the print flag and the name `Feat example`
- **THEN** it prints the start line and exits 0
