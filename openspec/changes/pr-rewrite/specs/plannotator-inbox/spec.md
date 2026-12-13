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
The thread of a run SHALL carry the run name, a short title with no project part. The run folder SHALL carry its kebab form, and the Board card the title. The session SHALL record the thread in `run.yaml` when it creates or joins it. A thread that the owner started SHALL keep a name that passes the name check. The thread SHALL keep its name when the write stage writes the change. With Plannotator on, the Idea phase SHALL create the thread before it makes the run folder.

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

### Requirement: With Plannotator on a run talks to the owner in the Inbox
With Plannotator on for the repo, every question, owner gate and report of a run SHALL go to the Inbox thread of the run, also when the owner types in the chat. The name question of the Idea phase SHALL go to the chat, also when it is asked again after Plannotator refuses a name as taken, because it comes before the thread. With Plannotator off, they SHALL go to the chat, with the question in the lettered form of the grilling skill.

#### Scenario: The owner types in the chat
- **WHEN** the owner answers in the chat during a run with Plannotator on, and the session has its next question
- **THEN** the session sends that question to the thread of the run, and says in the chat where it went

#### Scenario: Plannotator is off
- **WHEN** a run in a repo with `global.plannotator: off` reaches a question for the owner
- **THEN** the session asks it in the chat, with lettered options, and sends no Inbox message

#### Scenario: The name question
- **WHEN** the owner starts the Idea phase with Plannotator on and gives no name
- **THEN** the session asks the name question in the chat, and sends the questions after the thread exists to the thread
