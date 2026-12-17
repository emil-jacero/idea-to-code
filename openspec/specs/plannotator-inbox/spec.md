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
The `inbox` skill SHALL name the tool of each supported harness: in Claude Code the Inbox tool of the Plannotator plugin, in `agy` the tools of the stdio server `plannotator inbox mcp`.

#### Scenario: The tool of each harness
- **WHEN** the `inbox` skill is read
- **THEN** it names `plannotator_inbox` for Claude Code and `plannotator inbox mcp` for `agy`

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
With Plannotator on, the plan gate SHALL be a guided review with a verdict of the plan commit, and the result gate one of the diff of the working branch from its base, which Ship applies. At `run`, the guided review of the plan gate SHALL carry the question approve and build or approve and park. The session SHALL write the plan gate's guide; a fresh sub-agent SHALL write the result gate's. While a gate waits, the card of the run SHALL stand in In review with a "You:" line that names the gate.

#### Scenario: The plan gate in the Inbox
- **WHEN** the plan gate shows the plan to the owner with Plannotator on
- **THEN** the thread of the run holds a guided review of the change folder that asks for a verdict
- **AND** the card of the run stands in In review with a "You:" line that names the plan gate

#### Scenario: The result gate in the Inbox
- **WHEN** the stage Final review of Ship shows the result to the owner with Plannotator on
- **THEN** a fresh sub-agent sends a guided review of the diff of the working branch, and the session applies the verdict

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
A sub-agent SHALL report to the session that started it, and SHALL send nothing to the owner. Only the session SHALL write to the owner. The one exception SHALL be the sub-agent that writes the guide of the result gate, which sends that guide.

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

### Requirement: The checklist of a build holds one step per slice
With Plannotator on, the checklist of the run's thread SHALL hold one step per slice of the build, named `Build: S<n>`. A step SHALL be `doing` from the slice's first tests commit, or from the start of the slice when it has no tests commit, and `done` at its code commit, with the hash of that commit in its note. The message of a closed slice SHALL carry the progress line of the build.

#### Scenario: A change with four slices
- **WHEN** the build of a change with four slices closes S2 with the code commit `abc1234`
- **THEN** the checklist shows `Build: S1` and `Build: S2` done, `Build: S2` with `abc1234` in its note, and `Build: S3` and `Build: S4` to do
- **AND** the message of the closed slice holds the progress line

### Requirement: A long build falls back to one checklist step
When the steps of the slices and the other steps of the run do not fit in the twelve steps of a checklist, the checklist SHALL hold one step `Build` in place of the steps of the slices, and its note SHALL carry the progress line.

#### Scenario: A change with too many slices
- **WHEN** the steps of the slices and the other steps of the run would pass twelve
- **THEN** the checklist holds one step `Build`, whose note holds the progress line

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

### Requirement: The form of a multi-choice card
A question of several picks that a run puts to the owner SHALL be one `:::question-multi` block that the ledger tool printed: the question, a background of one to three sentences, each box as a plain label with its detail, a last box `None of these`, one `Recommended:` line that names each recommended label, a `Why:` line, and a `Stakes:` line with each `Stopped:` or `Holds up:` line. It SHALL hold no `Pros:` or `Cons:` line, and no mark of the recommendation in a label.

#### Scenario: A built multi-choice card
- **WHEN** the session sends a card with three boxes, the first and the third of them recommended
- **THEN** the block is a `:::question-multi` block with four plain labels, the last of them `None of these`, and one `Recommended:` line that names the first and the third label

### Requirement: The cards of one level go in one message
The cards that one level of the design ends with SHALL go in one Inbox message, one block each.

#### Scenario: Two cards of one level
- **WHEN** the end of Architecture design holds an ADR card and a glossary card
- **THEN** the thread of the run gets one message that holds both blocks
