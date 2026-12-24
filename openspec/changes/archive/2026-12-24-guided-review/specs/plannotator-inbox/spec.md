## MODIFIED Requirements

### Requirement: The owner gates are guided reviews with a verdict
With Plannotator on, the plan gate SHALL be a guided review with a verdict of the plan commit, and the result gate, which Ship applies, up to three of the built change. At `run`, the guided review of the plan gate SHALL carry the question approve and build or approve and park. The session SHALL write the plan gate's guide; a fresh sub-agent SHALL write each guide of the result gate. While a gate waits, the card of the run SHALL stand in In review with a "You:" line that names the gate.

#### Scenario: The plan gate in the Inbox
- **WHEN** the plan gate shows the plan to the owner with Plannotator on
- **THEN** the thread of the run holds a guided review of the change folder that asks for a verdict
- **AND** the card of the run stands in In review with a "You:" line that names the plan gate

#### Scenario: The result gate in the Inbox
- **WHEN** the stage Final review of Ship shows the result to the owner with Plannotator on
- **THEN** the session sends the guided reviews that fresh sub-agents wrote, the code review first, and applies the verdict of each

#### Scenario: The gate in the chat
- **WHEN** the plan gate shows the plan in a repo with `global.plannotator: off`
- **THEN** the session shows the summary of the gate and asks its one question in the chat

#### Scenario: The plan gate at run carries the build-or-park question
- **WHEN** the plan gate shows the plan in a run whose autonomy is `run`, with Plannotator on
- **THEN** its guided review asks one question with the answers approve and build, and approve and park

#### Scenario: The result gate waits at Ship
- **WHEN** the stage Final review of Ship waits for the owner with Plannotator on
- **THEN** the card of the run stands in In review with a "You:" line that names the result gate

### Requirement: Only the session writes to the owner
A sub-agent SHALL report to the session that started it, and SHALL send nothing to the owner. Only the session SHALL write to the owner. This SHALL hold for the sub-agents that write the guides of the result gate too: each hands its guide and its message to the session, which sends them.

#### Scenario: A sub-agent of the build
- **WHEN** a code writer of a slice finds a choice that it hands back
- **THEN** the writer reports it to the session, and the Inbox holds no message of the writer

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

### Requirement: The item of a new review replaces the item of a review that waits
A guided review that takes the place of a review that still waits for its verdict SHALL carry its action item with a `Replaces:` line that names the open action item of that review, so that the thread holds one open action item for each review that waits. At the result gate a new review SHALL take the place only of a review of its own kind: code, tests or docs. With no open action item of that review in the thread, the action item SHALL hold no `Replaces:` line.

#### Scenario: A review takes the place of a review that waits
- **WHEN** Ship sends a review of the unseen commits in place of a final review that still waits, and the action item of that review is open
- **THEN** the action item of the new review holds a `Replaces:` line with the id of the open action item of the review that waits
- **AND** the thread holds one open action item for each kind of review that waits

#### Scenario: The item of the review that waits is closed already
- **WHEN** Ship sends a review in place of a review that still waits, and the owner has marked the action item of that review Done
- **THEN** the action item of the new review holds no `Replaces:` line

### Requirement: The guide writer of the result gate writes the item
At the result gate, each sub-agent that writes a guide SHALL write the action item into the note of its review, with the words that the session gives in its brief, and SHALL hand the guide and the note to the session. The session SHALL send the review and keep the id of its message. This SHALL hold for each review of the result gate: the first review, the review after feedback and the review of the commits after an approved commit.

#### Scenario: The result gate waits
- **WHEN** the session sends a guided review of the result gate that a fresh sub-agent wrote
- **THEN** the note of that review holds the action item with the order to give the verdict on the result of the change
- **AND** the session holds the id of the message of the review, with which it closes the item later

#### Scenario: A later review of the result gate waits
- **WHEN** the session sends a review after feedback, or a review of the commits after an approved commit
- **THEN** the note of that review holds a new action item, as at the first review of the result gate

### Requirement: The session closes the item of a gate when the verdict arrives
When the verdict of a guided review at a gate arrives, the session SHALL close the action item of that review itself, in its next message to the thread of the run, whatever the verdict is. A new guided review that follows Send feedback SHALL carry a new action item. When the verdict of the plan gate arrives and the build-or-park question of that gate is still open, the session SHALL withdraw that question in the same message.

#### Scenario: The owner approves and leaves the item alone
- **WHEN** the owner approves the guided review of a gate and does not mark its action item
- **THEN** the next message of the session to the thread closes the item
- **AND** the thread holds an open action item only for each other review of the gate that still waits

#### Scenario: The owner sends feedback
- **WHEN** the owner answers the guided review of a gate with Send feedback
- **THEN** the session closes the action item of that review, and the new guided review carries a new action item

#### Scenario: The build-or-park question is still open
- **WHEN** the owner approves the guided review of the plan at `run` and leaves the build-or-park question unanswered
- **THEN** the session withdraws that question in the message that closes the item
- **AND** the thread holds no open question of the gate

### Requirement: Some sends stay with the session
Three sends SHALL stay with the session, and the inbox skill SHALL list them. The first message of the thread of a run (the command needs a thread) and every send of the debt skill (it has no run folder) SHALL go with the Inbox tool of its harness. The guided review of a gate SHALL go from its files with the script of the inbox skill, through the command line of Plannotator, and with the Inbox tool where the shell names no session.

#### Scenario: The list of the inbox skill
- **WHEN** the `inbox` skill is read
- **THEN** it names the first message of a thread, the review of a gate and the sends of the debt skill as the sends that a session makes itself

#### Scenario: The review of a gate
- **WHEN** a run reaches its plan gate with Plannotator on
- **THEN** the session submits the guided review itself, and runs no `context-send` for it

#### Scenario: A review sent from its files
- **WHEN** the session sends a guided review of a gate from a shell that names its session
- **THEN** it runs the script of the inbox skill on the guide, the patch and the message, and a second run on the same three files sends the same idempotency key

### Requirement: The inbox skill names the tool of each harness
The `inbox` skill SHALL name the tool of each supported harness: in Claude Code the Inbox tool of the Plannotator plugin, in `agy` the tools of the stdio server `plannotator inbox mcp`. It SHALL name `context-send` as the road of a round, of a stage and of a free message of a run, and SHALL say that a session uses the tool of its harness for the first message of a thread, for every send of the debt skill, and for each message and guided review where the shell names no session.

#### Scenario: The tool of each harness
- **WHEN** the `inbox` skill is read
- **THEN** it names `plannotator_inbox` for Claude Code and `plannotator inbox mcp` for `agy`

#### Scenario: The send command
- **WHEN** the `inbox` skill is read
- **THEN** it names `context-send` with its words `ask`, `stage` and `say`, and says that a session in `agy` sends the body that the command printed with the tools of `plannotator inbox mcp`

## ADDED Requirements

### Requirement: The item of a review of the result gate names the review
The first line of the action item of a review of the result gate SHALL name the review and the change: the verdict on the code review, on the test review or on the docs review of the change.

#### Scenario: Three reviews of the result gate wait
- **WHEN** the session has sent the code, the test and the docs review of the change `upload-retries`
- **THEN** the thread holds three action items, and their first lines order the verdict on the code review, on the test review and on the docs review of `upload-retries`
