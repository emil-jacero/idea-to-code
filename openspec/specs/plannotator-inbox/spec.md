# plannotator-inbox Specification

## Purpose

Defines how a run of the flow reaches the owner through Plannotator: the one skill that holds the rules, where questions, gates and reports go, the form of a question, the names of thread, run folder and card, the owner gates as guided reviews, the Board, and the messages of a run.

## Requirements

### Requirement: One skill holds the rules of Plannotator
The plugin SHALL hold one skill, `inbox`, that holds every rule of the flow on Plannotator. Every other skill that asks the owner, applies a gate or reports to the owner SHALL point at it and SHALL hold no rule of its own on Plannotator. The skill SHALL repeat only the forms that the flow fixes (the question block, the gate, the card of a run and the hand-over), and SHALL name Plannotator's own guide, `plannotator inbox --help`, for the rest.

#### Scenario: A skill that asks the owner
- **WHEN** the skill texts of the grilling skill, the owner gate, the worker and the four step commands are read
- **THEN** each names the `inbox` skill where it asks, gates or reports, and none holds a rule on Plannotator beside that pointer

### Requirement: The inbox skill names the tool of each harness
The `inbox` skill SHALL name the tool of each supported harness: in Claude Code the Inbox tool of the Plannotator plugin, in `agy` the tools of the stdio server `plannotator inbox mcp`. It SHALL name `context-send` as the road of a round, of a stage and of a free message of a run, and SHALL say that a session uses the tool of its harness for the first message of a thread, for every send of the debt skill, and for each message and guided review where the shell names no session.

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

### Requirement: Plannotator on and no Inbox in the session
When Plannotator is on and the session has no Inbox tool, the session SHALL say that Plannotator is missing in this session, and SHALL put the question or the gate to the owner in the chat.

#### Scenario: No Inbox in the session
- **WHEN** a run with Plannotator on reaches the plan gate in a session that has no Inbox tool
- **THEN** the session says that Plannotator is missing in this session, shows the summary of the gate and asks its one question in the chat

### Requirement: A round goes in one message
With Plannotator on, all questions of a round that can be asked now SHALL go in one Inbox message, one question block each. A question that waits on running work SHALL go in a later message.

#### Scenario: A round of three questions
- **WHEN** the frontier of a grill holds three questions that can be asked now
- **THEN** the thread of the run gets one message that holds three question blocks

### Requirement: The form of a question block
Each question block of one pick SHALL hold the question, a background of one to three sentences, each choice as a plain label with no letter, a `Pros:` line and a `Cons:` line under each choice, then a `Recommended: <label>` line and a `Why:` line, and a `Stakes:` line with each `Stopped:` or `Holds up:` line. No label SHALL hold "(recommended)", and the recommended choice SHALL keep its place in the natural order. A question of several picks has the form of a multi-choice card.

#### Scenario: A built question block
- **WHEN** the session sends a question with three choices, the second of them recommended, that stops the run
- **THEN** the block holds three labels with no letter in their order, a `Pros:` and a `Cons:` line under each, `Recommended:` with the second label, a `Why:` line, a `Stopped:` line and a `Stakes:` line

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

### Requirement: No skill opens the old Review
No skill of the plugin SHALL open the Review page of Plannotator at a gate: neither the action `annotate` nor the action `review` with a gate.

#### Scenario: No skill opens the old Review
- **WHEN** the skill texts of the plugin are read
- **THEN** none names the action `annotate`, the action `review` of the Review page or `gate: true`

### Requirement: Only the session writes to the owner
A sub-agent SHALL report to the session that started it, and SHALL send nothing to the owner. Only the session SHALL write to the owner. This SHALL hold for the sub-agents that write the guides of the result gate too: each hands its guide and its message to the session, which sends them.

#### Scenario: A sub-agent of the build
- **WHEN** a code writer of a slice finds a choice that it hands back
- **THEN** the writer reports it to the session, and the Inbox holds no message of the writer

### Requirement: The Board holds a card per run and per background side step
With Plannotator on, the session SHALL keep one Board card per run, linked to the thread of the run. It SHALL make one card for each side step that runs in the background when the side step starts, and SHALL close it when the side step reports. A card of a side step whose finding needs a decision of the owner SHALL go to In review with a "You:" line that names the decision. Side steps that run at the same time SHALL only read and run checks, and SHALL write no file of the repo.

#### Scenario: The run card
- **WHEN** a run with Plannotator on starts
- **THEN** the Board holds one card of the run, linked to its thread

#### Scenario: A background side step
- **WHEN** the session starts a research run in the background and the research run reports
- **THEN** the Board held a card of the research run from its start, and that card is done

#### Scenario: A finding that needs the owner
- **WHEN** the finding of a background side step needs a decision of the owner
- **THEN** the card of the side step stands in In review with a "You:" line that names the decision

### Requirement: One name for a run's thread, folder and card
The thread of a run SHALL carry the run name, a short title with no project part. The run folder SHALL carry its kebab form, and the Board card the title. The session SHALL record the thread as a `thread` event in the run's log when it creates or joins it. A thread that the owner started SHALL keep a name that passes the name check. The thread SHALL keep its name when the write stage writes the change. With Plannotator on, the Idea phase SHALL create the thread before it makes the run folder.

#### Scenario: The Idea phase starts a thread
- **WHEN** the Idea phase starts the run named `Upload retries` in the project `shop` with Plannotator on
- **THEN** the Inbox holds a thread named `Upload retries`, the run folder is `upload-retries`, and the Board holds a card of that run linked to it
- **AND** the log of the run holds an `event` of the kind `thread` with that name and its id

#### Scenario: The owner started the thread
- **WHEN** the owner starts a new thread named `Upload retries` to a session that starts a run
- **THEN** the thread keeps the name `Upload retries`, and the run folder is `upload-retries`

#### Scenario: The name does not hold
- **WHEN** the thread that the owner started still has no name after the first reply
- **THEN** the session renames it to the run name with the rename command of the Inbox

#### Scenario: The run is renamed in the write stage
- **WHEN** the write stage writes the change of the run `Upload retries`
- **THEN** the change, the branch and the run folder are `upload-retries`, and the thread is still named `Upload retries`

### Requirement: The messages of a run from its first step to its ready pull request
The session SHALL send one message with the slice summary when a slice of the build closes, one short message when a side step finishes, with its finding and its folder, a hand-over when a step ends, one when the run waits for the owner, one when the owner parks the change, and one when the run ends. A run at `run` SHALL end when the draft pull request is marked ready for review. With Plannotator on they SHALL go to the thread of the run; with Plannotator off, to the chat.

#### Scenario: A slice closes
- **WHEN** a slice of the build closes with its code commit in a run with Plannotator on
- **THEN** the thread of the run gets one message that names the slice and holds its summary, the slice diagram and the progress line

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

### Requirement: The checklist of a build holds one step per slice
With Plannotator on, the checklist of the run's thread SHALL hold one step per slice of the build, named `Build: S<n>`. The send command SHALL build the checklist at every send, and no session SHALL type it. A step SHALL be `doing` when the newest `stage` record of the run names the slice, and `done` when every box of its section of `tasks.md` is ticked. The message of a closed slice SHALL carry the progress line of the build.

#### Scenario: A change with four slices
- **WHEN** the build of a change with four slices has ticked every box of the sections 1 and 2 of `tasks.md`, and the session sends the message of the closed slice S2
- **THEN** the checklist shows `Build: S1` and `Build: S2` done, and `Build: S3` and `Build: S4` to do
- **AND** the message of the closed slice holds the progress line

#### Scenario: No session types the checklist
- **WHEN** the text of the inbox skill and of the slice-build skill is read
- **THEN** neither tells a session to write or to update the steps of the thread of a run

### Requirement: The thread lists the pull requests of its run
With Plannotator on, the first message that the session sends after it opens the draft pull request of a run SHALL add that pull request to the list of pull requests of the thread of the run. A bare mention of the pull request in a message SHALL NOT count as adding it.

#### Scenario: The draft opens
- **WHEN** the session opens the draft pull request of a run with Plannotator on
- **THEN** the list of pull requests of the thread of the run holds that pull request after the next message

#### Scenario: A run cut into several changes
- **WHEN** the session opens the drafts of the third and the fourth part of one run
- **THEN** the list of pull requests of the thread holds both

### Requirement: The debt skill talks in a thread of its own
The debt skill is no run, and with Plannotator on it SHALL still talk to the owner in a thread: each run of the skill SHALL ask the name question of the Idea phase in the chat, start a thread with the picked name, and send its proposals, picks and reports there. The inbox skill SHALL hold this rule, beside the rule that setup, which is no run, asks in the chat.

#### Scenario: The debt skill starts a thread
- **WHEN** the owner invokes the debt skill with Plannotator on and picks the name `Findings tidy`
- **THEN** the Inbox holds an open thread named `Findings tidy`, and the proposals of tidy are messages of that thread

#### Scenario: Setup still asks in the chat
- **WHEN** setup asks the owner a question with Plannotator on
- **THEN** the question goes to the chat, and no thread is started

### Requirement: A run that a pick-up starts joins the skill's thread
A run of the flow that a pick-up of the debt skill starts SHALL take the name of the skill's thread as its run name, and SHALL join that thread when it sends with that name, so one piece of debt keeps one thread.

#### Scenario: A pick-up joins the thread
- **WHEN** a pick-up of the debt skill in the thread `Findings tidy` starts the Idea phase with that name
- **THEN** the questions of the Idea phase are messages of the thread `Findings tidy`, and the Inbox holds no second thread of that name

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

### Requirement: A marked item of a gate is no verdict
The session SHALL read no verdict from an action item of a gate that the owner marked Done, Can't do it or Skip. The gate SHALL keep waiting, and the session SHALL say once in the thread that the verdict is still owed and SHALL send no new action item.

#### Scenario: The item is marked Done with no verdict
- **WHEN** the owner marks the action item of a gate Done and gives no verdict on the review
- **THEN** the gate has no outcome
- **AND** the session says once in the thread that the verdict is still owed, and sends no new action item

### Requirement: The form of a multi-choice card
A question of several picks SHALL be one `:::question-multi` block in the form that the send command and `context-print cards` give: the question, a background, each box as a plain label with its detail, a last box `None of these`, one `Recommended:` line that names each recommended label, a `Why:` line, and a `Stakes:` line with each `Stopped:` or `Holds up:` line. It SHALL hold no `Pros:` or `Cons:` line, and no mark of the recommendation in a label.

#### Scenario: A built multi-choice card
- **WHEN** the session sends a card with three boxes, the first and the third of them recommended
- **THEN** the block is a `:::question-multi` block with four plain labels, the last of them `None of these`, and one `Recommended:` line that names the first and the third label

### Requirement: The cards of one level go in one message
The cards that one level of the design ends with SHALL go in one Inbox message, one block each.

#### Scenario: Two cards of one level
- **WHEN** the end of Architecture design holds an ADR card and a glossary card
- **THEN** the thread of the run gets one message that holds both blocks

### Requirement: The rule of one question per message holds in the chat
The rule of the grilling skill that a message holds one question SHALL name the chat as its scope. For the Inbox, the same sentence SHALL name the round of the inbox skill: the questions of a round that can be asked now go in one Inbox message.

#### Scenario: A grill in the chat
- **WHEN** a grill runs with Plannotator off and three questions can be asked now
- **THEN** the session asks them in three messages, one after the other

#### Scenario: A grill in the Inbox
- **WHEN** a grill runs with Plannotator on and three questions can be asked now
- **THEN** the session sends one Inbox message with three question blocks, and the rule of the grilling skill does not read against it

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

### Requirement: A kept build-or-park question gets no second message
When the session withdraws the build-or-park question of the plan gate in the message that closes the item of the review, and Plannotator keeps the question because the owner ticked a choice on it and did not send it, the message that closes the item SHALL still go. The question SHALL stay as the owner left it, and the session SHALL send no second message on it: the verdict of the review is the outcome of the gate.

#### Scenario: The owner ticked the build-or-park question and did not send it
- **WHEN** the owner ticks a choice on the build-or-park question, does not press Send, and approves the guided review of the plan
- **THEN** the message that closes the item goes, and the thread holds no open action item of the gate
- **AND** the build-or-park question keeps the tick of the owner, and the session sends no second message on it

### Requirement: The inbox skill points at the skill on writing for how a message is worded
The `inbox` skill SHALL say where each message of a run goes and which command sends it, and SHALL hold the forms that the send command and Plannotator fix. For how a message is worded (its reader, its level, its length and the background of a question) it SHALL point at the skill `writing-for-owner` and SHALL hold no rule of its own.

#### Scenario: The wording of a message stands in the other skill
- **WHEN** the file `skills/inbox/SKILL.md` is read
- **THEN** it says where each message of a run goes and which command sends it, and for the reader, the level, the length and the background of a question it points at the skill `idea-to-code:writing-for-owner`

### Requirement: The item of a review of the result gate names the review
The first line of the action item of a review of the result gate SHALL name the review and the change: the verdict on the code review, on the test review or on the docs review of the change.

#### Scenario: Three reviews of the result gate wait
- **WHEN** the session has sent the code, the test and the docs review of the change `upload-retries`
- **THEN** the thread holds three action items, and their first lines order the verdict on the code review, on the test review and on the docs review of `upload-retries`
