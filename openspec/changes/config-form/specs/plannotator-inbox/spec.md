# Spec Delta

## MODIFIED Requirements

### Requirement: With Plannotator on a run talks to the owner in the Inbox
With Plannotator on for the repo, every question, owner gate and report of a run SHALL go to the Inbox thread of the run, also when the owner types in the chat. With Plannotator off, they SHALL go to the chat, with the question in the lettered form of the grilling skill.

#### Scenario: The owner types in the chat
- **WHEN** the owner answers in the chat during a run with Plannotator on, and the session has its next question
- **THEN** the session sends that question to the thread of the run, and says in the chat where it went

#### Scenario: Plannotator is off
- **WHEN** a run in a repo with `global.plannotator: off` reaches a question for the owner
- **THEN** the session asks it in the chat, with lettered options, and sends no Inbox message

### Requirement: The owner gates are guided reviews with a verdict
With Plannotator on, the plan gate SHALL be a guided review with a verdict of the plan commit, and the result gate one of the diff of the working branch from its base. At `run`, the guided review of the plan gate SHALL carry the question approve and build or approve and park. The session SHALL write the plan gate's guide; a fresh sub-agent SHALL write the result gate's. While a gate waits, the card of the run SHALL stand in In review with a "You:" line that names the gate.

#### Scenario: The plan gate in the Inbox
- **WHEN** the plan gate shows the plan to the owner with Plannotator on
- **THEN** the thread of the run holds a guided review of the change folder that asks for a verdict
- **AND** the card of the run stands in In review with a "You:" line that names the plan gate

#### Scenario: The result gate in the Inbox
- **WHEN** the result gate shows the result to the owner with Plannotator on
- **THEN** a fresh sub-agent sends a guided review of the diff of the working branch, and the session applies the verdict

#### Scenario: The gate in the chat
- **WHEN** the plan gate shows the plan in a repo with `global.plannotator: off`
- **THEN** the session shows the summary of the gate and asks its one question in the chat

#### Scenario: The plan gate at run carries the build-or-park question
- **WHEN** the plan gate shows the plan in a run whose autonomy is `run`, with Plannotator on
- **THEN** its guided review asks one question with the answers approve and build, and approve and park
