## MODIFIED Requirements

### Requirement: A worker session is started by the start script
The chief of staff SHALL start a worker session only through the start script of the plugin. The script SHALL build one start line that gives the session its name first, turns Remote Control on under the same name, names the model and the effort, and hands the session the path of its brief. With its print flag, the script SHALL print the start line and SHALL start no session.

#### Scenario: The print flag
- **WHEN** the start script runs with the print flag, the name `Feat example`, a model, an effort and the path of a brief
- **THEN** it prints one start line that holds the name as the session name and as the name of Remote Control, the model, the effort and the path of the brief
- **AND** no session is started

#### Scenario: The flag of Remote Control does not take the prompt
- **WHEN** the start script prints a start line
- **THEN** the word after the flag of Remote Control is the name of the session, and the prompt is the last word of the line

### Requirement: The name of a worker session has one form
The name of a worker session SHALL be a run name: a short title of at most 3 words and 24 characters, as the name check of the ledger tool counts them. The chief of staff SHALL pick the name by that standard. The start script SHALL check the name with the name check of the ledger tool, without `--new`, SHALL refuse a name that the check refuses, and SHALL then start no session.

#### Scenario: The name has the wrong form
- **WHEN** the start script runs with the name `Upload retries with backoff`
- **THEN** it exits with a status other than 0, names the limit of 3 words, and starts no session

#### Scenario: A short title
- **WHEN** the start script runs with the print flag and the name `Feat example`
- **THEN** it prints the start line and exits 0

### Requirement: A worker opens its thread first
A worker session SHALL load the worker skill as its first act. Before it reads any other file of the work, it SHALL send one message to the Inbox in a thread named exactly like its session, and SHALL make one Board card linked to that thread. When the owner started the thread, the worker SHALL join that thread by its name and SHALL make no second thread.

#### Scenario: A worker starts
- **WHEN** a worker session with the name `Feat example` starts
- **THEN** an Inbox thread with the name `Feat example` holds its first message before it has read a file of the repo
- **AND** a Board card of that thread exists
