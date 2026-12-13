## ADDED Requirements

### Requirement: The thread lists the pull requests of its run
With Plannotator on, the first message that the session sends after it opens the draft pull request of a run SHALL add that pull request to the list of pull requests of the thread of the run. A bare mention of the pull request in a message SHALL NOT count as adding it.

#### Scenario: The draft opens
- **WHEN** the session opens the draft pull request of a run with Plannotator on
- **THEN** the list of pull requests of the thread of the run holds that pull request after the next message

#### Scenario: A run cut into several changes
- **WHEN** the session opens the drafts of the third and the fourth part of one run
- **THEN** the list of pull requests of the thread holds both

## MODIFIED Requirements

### Requirement: One name for a run's thread, folder and card
The thread of a run SHALL carry the run name, a short title with no project part. The run folder SHALL carry its kebab form, and the Board card the title. The session SHALL record the thread in `run.yaml` when it creates or joins it. A thread that the owner started SHALL keep a name that passes the name check. The thread SHALL keep its name when the write stage writes the change.

#### Scenario: The Idea phase starts a thread
- **WHEN** the Idea phase starts the run named `Upload retries` in the project `shop` with Plannotator on
- **THEN** the Inbox holds a thread named `Upload retries`, the run folder is `upload-retries`, and the Board holds a card of that run linked to it
- **AND** `run.yaml` holds the thread with its name and its id

#### Scenario: The owner started the thread
- **WHEN** the owner starts a new thread named `Upload retries` to a session that starts a run
- **THEN** the thread keeps the name `Upload retries`, and the run folder is `upload-retries`

#### Scenario: The name does not hold
- **WHEN** the thread that the owner started still has no name after the first reply
- **THEN** the session renames it to the run name with the rename command of the Inbox

#### Scenario: The run is renamed in the write stage
- **WHEN** the write stage writes the change of the run `Upload retries`
- **THEN** the change, the branch and the run folder are `upload-retries`, and the thread is still named `Upload retries`
