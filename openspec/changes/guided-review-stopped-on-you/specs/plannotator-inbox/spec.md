# Spec Delta

## ADDED Requirements

### Requirement: A gate that waits stands under Stopped on you
With Plannotator on, each guided review that asks a verdict at an owner gate SHALL carry one action item in its note, so that the thread of the run stands under "Stopped on you" while the gate waits. The item SHALL hold an order to give the verdict on the plan or on the result of the change, a `Stopped:` line that names the gate, and a `Watching:` line that names the verdict. A gate that is shown in the chat SHALL have no such item.

#### Scenario: The plan gate waits
- **WHEN** the plan gate shows the plan of the change `upload-retries` to the owner with Plannotator on
- **THEN** the note of its guided review holds one action item with the order to give the verdict on the plan of `upload-retries`, a `Stopped:` line that names the plan gate and a `Watching:` line that names the verdict
- **AND** the list of the Inbox shows the thread of the run under "Stopped on you"

#### Scenario: The plan gate of a refine waits
- **WHEN** the plan gate of a refine shows the rewritten plan with Plannotator on
- **THEN** the note of its guided review holds the action item, as at the first plan gate

#### Scenario: The gate in the chat has no item
- **WHEN** the plan gate shows the plan in a repo with `global.plannotator: off`
- **THEN** the session asks the one question of the gate in the chat and sends no action item

### Requirement: The guide writer of the result gate writes the item
At the result gate, the sub-agent that writes the guide SHALL write the action item into the note of its review, with the words that the session gives in its brief, and SHALL report the id of the message of the review to the session.

#### Scenario: The result gate waits
- **WHEN** a fresh sub-agent sends the guided review of the result gate
- **THEN** the note of that review holds the action item with the order to give the verdict on the result of the change
- **AND** the report of the sub-agent to the session names the id of the message of the review

### Requirement: The session closes the item of a gate when the verdict arrives
When the verdict of a guided review at a gate arrives, the session SHALL close the action item of that review itself, in its next message to the thread of the run, whatever the verdict is. A new guided review that follows Send feedback SHALL carry a new action item. When the verdict of the plan gate arrives and the build-or-park question of that gate is still open, the session SHALL withdraw that question in the same message.

#### Scenario: The owner approves and leaves the item alone
- **WHEN** the owner approves the guided review of a gate and does not mark its action item
- **THEN** the next message of the session to the thread closes the item
- **AND** the thread holds no open action item of the gate

#### Scenario: The owner sends feedback
- **WHEN** the owner answers the guided review of a gate with Send feedback
- **THEN** the session closes the action item of that review, and the new guided review carries a new action item

#### Scenario: The build-or-park question is still open
- **WHEN** the owner approves the guided review of the plan at `run` and leaves the build-or-park question unanswered
- **THEN** the session withdraws that question in the message that closes the item
- **AND** the thread holds no open question of the gate

### Requirement: A marked item of a gate is no verdict
The session SHALL read no verdict from an action item of a gate that the owner marked Done, Can't do it or Skip. The gate SHALL keep waiting, and the session SHALL say once in the thread that the verdict is still owed and SHALL send no new action item.

#### Scenario: The item is marked Done with no verdict
- **WHEN** the owner marks the action item of a gate Done and gives no verdict on the review
- **THEN** the gate has no outcome
- **AND** the session says once in the thread that the verdict is still owed, and sends no new action item
