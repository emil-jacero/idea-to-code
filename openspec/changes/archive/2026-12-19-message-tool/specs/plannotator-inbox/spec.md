## MODIFIED Requirements

### Requirement: The inbox skill names the tool of each harness
The `inbox` skill SHALL name the tool of each supported harness: in Claude Code the Inbox tool of the Plannotator plugin, in `agy` the tools of the stdio server `plannotator inbox mcp`. It SHALL name `context-send` as the road of a round, of a stage and of a free message of a run, and SHALL say that a session uses the tool of its harness for the sends that stay with the session and for a message that the command printed because the shell names no session.

#### Scenario: The tool of each harness
- **WHEN** the `inbox` skill is read
- **THEN** it names `plannotator_inbox` for Claude Code and `plannotator inbox mcp` for `agy`

#### Scenario: The send command
- **WHEN** the `inbox` skill is read
- **THEN** it names `context-send` with its words `ask`, `stage` and `say`, and says that a session in `agy` sends the body that the command printed with the tools of `plannotator inbox mcp`

### Requirement: With Plannotator on a run talks to the owner in the Inbox
With Plannotator on for the repo, every question, owner gate and report of a run SHALL go only to the Inbox thread of the run. The name question of the Idea phase SHALL go to the chat, also when it is asked again after Plannotator refuses a name as taken, because it comes before the thread. With Plannotator off, they SHALL go to the chat, with the question in the lettered form of the grilling skill.

#### Scenario: The owner types in the chat
- **WHEN** the owner answers in the chat during a run with Plannotator on, and the session has its next question
- **THEN** the session sends that question to the thread of the run, and says in the chat where it went

#### Scenario: Plannotator is off
- **WHEN** a run in a repo with `global.plannotator: off` reaches a question for the owner
- **THEN** the session asks it in the chat, with lettered options, and sends no Inbox message

#### Scenario: The name question
- **WHEN** the owner starts the Idea phase with Plannotator on and gives no name
- **THEN** the session asks the name question in the chat, and sends the questions after the thread exists to the thread

### Requirement: The checklist of a build holds one step per slice
With Plannotator on, the checklist of the run's thread SHALL hold one step per slice of the build, named `Build: S<n>`. The send command SHALL build the checklist at every send, and no session SHALL type it. A step SHALL be `doing` when the newest `stage` record of the run names the slice, and `done` when every box of its section of `tasks.md` is ticked. The message of a closed slice SHALL carry the progress line of the build.

#### Scenario: A change with four slices
- **WHEN** the build of a change with four slices has ticked every box of the sections 1 and 2 of `tasks.md`, and the session sends the message of the closed slice S2
- **THEN** the checklist shows `Build: S1` and `Build: S2` done, and `Build: S3` and `Build: S4` to do
- **AND** the message of the closed slice holds the progress line

#### Scenario: No session types the checklist
- **WHEN** the text of the inbox skill and of the slice-build skill is read
- **THEN** neither tells a session to write or to update the steps of the thread of a run

### Requirement: The form of a multi-choice card
A question of several picks SHALL be one `:::question-multi` block in the form that the send command and `context-print cards` give: the question, a background, each box as a plain label with its detail, a last box `None of these`, one `Recommended:` line that names each recommended label, a `Why:` line, and a `Stakes:` line with each `Stopped:` or `Holds up:` line. It SHALL hold no `Pros:` or `Cons:` line, and no mark of the recommendation in a label.

#### Scenario: A built multi-choice card
- **WHEN** the session sends a card with three boxes, the first and the third of them recommended
- **THEN** the block is a `:::question-multi` block with four plain labels, the last of them `None of these`, and one `Recommended:` line that names the first and the third label

## ADDED Requirements

### Requirement: A round and a free message go through the send command
The skills SHALL tell a session to ask each round of a run with `context-send ask`, and to send each message of a run whose words it writes itself with `context-send say`: a hand-over, a message that the run waits, a park with its action item, and the message of a closed slice. No skill SHALL tell a session to print the cards of a round and send them with the Inbox tool.

#### Scenario: The skills that ask
- **WHEN** the text of the inbox, context, grilling and idea skills is read, with the files of the levels and of the log
- **THEN** each place that asks the owner names `context-send ask`, and none tells a session to send the output of `context-print cards`

#### Scenario: The skills that report
- **WHEN** the text of the inbox, slice-build, owner-gate and worker skills is read
- **THEN** each message of a run that a session writes itself is sent with `context-send say`

### Requirement: The chat gets one line, and words typed in the chat are answered there
With Plannotator on, the chat SHALL get one line for each message of a run that went to the thread: what went there and the link of the thread, and no copy of the message. What the owner types in the chat SHALL be answered in the chat. A worker session SHALL be exempt: it answers the owner in its thread.

#### Scenario: A report of a run
- **WHEN** a session sends a report of a run to its thread
- **THEN** the chat gets one line that names the report and the link of the thread, and holds no copy of the report

#### Scenario: A question typed in the chat
- **WHEN** the owner asks in the chat how far a run is, during a run with Plannotator on
- **THEN** the session answers in the chat, and sends no message to the thread for that answer

#### Scenario: A worker session
- **WHEN** the owner writes to a worker session in its thread
- **THEN** the worker answers in that thread, and the rule of the chat does not apply to it

### Requirement: Some sends stay with the session
Three sends SHALL stay with the session, which makes them with the Inbox tool of its harness: the first message that starts the thread of a run, because the command needs a thread; the review of a gate, which is a guided review; and every send of the debt skill, which has no run folder. The inbox skill SHALL list the three.

#### Scenario: The list of the inbox skill
- **WHEN** the `inbox` skill is read
- **THEN** it names the first message of a thread, the review of a gate and the sends of the debt skill as the sends that a session makes itself

#### Scenario: The review of a gate
- **WHEN** a run reaches its plan gate with Plannotator on
- **THEN** the session submits the guided review itself, and runs no `context-send` for it

## REMOVED Requirements

### Requirement: A long build falls back to one checklist step
**Reason**: The owner decided that the slices of a build are never folded into one step `Build`. The send command builds the checklist, and its spec holds the rule for a checklist that would pass twelve steps.
**Migration**: None. The requirement `A checklist past twelve steps folds around the open slices` of the capability `context-send` takes its place.
