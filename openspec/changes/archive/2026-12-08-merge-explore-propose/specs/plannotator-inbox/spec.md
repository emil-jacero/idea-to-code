## ADDED Requirements

### Requirement: One name for a run's thread, folder and card
The thread of a run SHALL be named `<project>/<run>`: the folder name of the main checkout and the name of the run folder. The Board card SHALL carry the run name. A thread that the owner started SHALL get that name on the first reply. When the write stage of the Idea phase renames the run folder, the session SHALL rename the thread and the card to the new run name.

#### Scenario: The Idea phase starts a thread
- **WHEN** the Idea phase starts the run `upload-retries` in the project `shop` with Plannotator on
- **THEN** the Inbox holds a thread named `shop/upload-retries`, and the Board a card of that run linked to it

#### Scenario: The owner started the thread
- **WHEN** the owner starts a new thread to a session that starts the run `upload-retries`
- **THEN** the first reply of the session names that thread `shop/upload-retries`

#### Scenario: The name does not hold
- **WHEN** the thread that the owner started still has no name after the first reply
- **THEN** the session renames it `shop/upload-retries` with the rename command of the Inbox

#### Scenario: The run is renamed in the write stage
- **WHEN** the write stage of the Idea phase renames the run folder `upload-retries` to `retry-backoff`
- **THEN** the thread is named `shop/retry-backoff` and the card carries `retry-backoff`

### Requirement: The messages of a run from its first step to its ready pull request
The session SHALL send one short message when a slice of the build closes, one when a side step finishes, with its finding and its folder, a hand-over when a step ends, one when the run waits for the owner, one when the owner parks the change, and one when the run ends. A run at `run` SHALL end when the draft pull request is marked ready for review. With Plannotator on they SHALL go to the thread of the run; with Plannotator off, to the chat.

#### Scenario: A slice closes
- **WHEN** a slice of the build closes with its code commit in a run with Plannotator on
- **THEN** the thread of the run gets one short message that names the slice and its commit

#### Scenario: A side step finishes
- **WHEN** a research run of the run reports
- **THEN** the thread of the run gets one short message with the finding and the folder of the research run

#### Scenario: A step ends
- **WHEN** a step ends, such as the Idea phase at its plan gate
- **THEN** the thread of the run gets a hand-over that names what follows

#### Scenario: The run waits
- **WHEN** the run stops for a question of the owner or a gate
- **THEN** the thread of the run gets one message that says what waits for the owner

#### Scenario: The owner parks the change
- **WHEN** the owner parks the change at the plan gate
- **THEN** the thread of the run gets one message that names the branch, the draft pull request and `/idea-to-code:build <change>`, and the card of the run leaves In review

#### Scenario: The run ends
- **WHEN** a run at `run` has marked its draft pull request ready for review
- **THEN** the thread of the run gets one message with the pull request, and the card of the run names it

## MODIFIED Requirements

### Requirement: One skill holds the rules of Plannotator
The plugin SHALL hold one skill, `inbox`, that holds every rule of the flow on Plannotator. Every other skill that asks the owner, applies a gate or reports to the owner SHALL point at it and SHALL hold no rule of its own on Plannotator. The skill SHALL repeat only the forms that the flow fixes (the question block, the gate, the card of a run and the hand-over), and SHALL name Plannotator's own guide, `plannotator inbox --help`, for the rest.

#### Scenario: A skill that asks the owner
- **WHEN** the skill texts of the grilling skill, the owner gate, the worker and the three step commands are read
- **THEN** each names the `inbox` skill where it asks, gates or reports, and none holds a rule on Plannotator beside that pointer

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
- **WHEN** the plan gate shows the plan in a repo with `parts.plannotator: off`
- **THEN** the session shows the summary of the gate and asks its one question in the chat

#### Scenario: The plan gate at run carries the build-or-park question
- **WHEN** the plan gate shows the plan in a run whose autonomy is `run`, with Plannotator on
- **THEN** its guided review asks one question with the answers approve and build, and approve and park

### Requirement: The verdict maps to the answers of the gate
The verdict of a guided review at a gate SHALL map to the answers of the gate: Approve to `approve`, Approve with line comments to `approve-with-changes`, and Send feedback to change and show again. At the plan gate at `run`, the answer to the build-or-park question SHALL go with the verdict, and an unanswered question SHALL count as approve and build.

#### Scenario: The owner approves with line comments
- **WHEN** the owner approves the guided review of the plan with two line comments
- **THEN** the session makes a change for each comment, and the record of the gate holds the result `approve-with-changes` and both comments

#### Scenario: The owner sends feedback
- **WHEN** the owner answers the guided review with Send feedback
- **THEN** the session makes each change and sends a new guided review, and the gate has no result yet

#### Scenario: The owner approves and parks
- **WHEN** the owner approves the guided review of the plan at `run` and answers approve and park
- **THEN** the record of the gate holds the result `approve`, and the session starts no build

## REMOVED Requirements

### Requirement: One name for thread, run folder and card
**Reason**: Its scenarios name explore and propose, which are now the Idea phase and its write stage.
**Migration**: Use "One name for a run's thread, folder and card".

### Requirement: The messages of a run
**Reason**: Its scenarios name explore and the open pull request; the draft pull request opens after the plan gate and the run ends when it is marked ready.
**Migration**: Use "The messages of a run from its first step to its ready pull request".
