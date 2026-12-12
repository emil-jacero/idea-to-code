## MODIFIED Requirements

### Requirement: The chief of staff keeps no record of its own
The chief of staff SHALL keep no file of its own on its workers, apart from the brief and the session file of each worker. To say where the work stands, it SHALL read the Board cards of the project, the list of sessions of Claude Code and the resume print of each run (`context-print resume`). It SHALL NOT wait for a worker inside a turn, and SHALL NOT poll a worker.

#### Scenario: A fresh chief of staff session
- **WHEN** a new session becomes the chief of staff while worker sessions of the project are live
- **THEN** it lists each live worker with its thread and its state, from the three records alone

#### Scenario: A run with a log
- **WHEN** a worker is at work on a run whose log the converter or a step command wrote
- **THEN** the chief of staff states where that run stands from the resume print of its log, and reads no `run.yaml` and no `questions.yaml`
