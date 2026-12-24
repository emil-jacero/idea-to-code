# writing-for-owner Specification

## Purpose

The skill `idea-to-code:writing-for-owner` is the one home of how an agent of the flow writes to the owner: who reads a message, how much each phase explains, when a thing is drawn, how a question gets its context, and the form and the length of a message.

## Requirements

### Requirement: One skill holds how an agent writes to the owner
The plugin SHALL hold one skill, `writing-for-owner`, that holds the rules on how a message to the owner is worded. It SHALL name the reader of every message: a junior developer who has seen only the thread of the run. It SHALL say that a message is read cold: it names nothing that the thread has not shown without saying what that thing is, and it names a record, a finding or a decision in words and never by an id alone.

#### Scenario: The skill names its reader
- **WHEN** the file `skills/writing-for-owner/SKILL.md` is read
- **THEN** it names the reader of a message as a junior developer who has seen only the thread of the run

#### Scenario: A message is written to be read cold
- **WHEN** a session writes a message that names a tool, a file or a record that no earlier message of the thread has shown
- **THEN** by the rule of the skill the message says in plain words what that thing is before it uses its name

### Requirement: The skill fixes the level of each phase
The skill SHALL fix how much a message of each phase explains, and SHALL give the Idea phase and verify the same level: each explains its terms and its reasons as to a junior developer. No config key SHALL set a level.

#### Scenario: The Idea phase explains as much as verify
- **WHEN** the levels of the skill are read
- **THEN** the Idea phase and verify hold the same level, and the skill names no config key for a level

### Requirement: What has a shape is drawn
The skill SHALL say that a flow, a structure, or a before and an after is shown as one Mermaid diagram or one snippet, in a message and in the `shows` part of a question, and that a thing with no shape gets no diagram.

#### Scenario: A flow in a message
- **WHEN** a session explains to the owner how a message travels through three parts
- **THEN** by the rule of the skill the message holds one diagram of the three parts, and prose only for what the diagram does not say

### Requirement: The skill holds the four tests of a question
The file `QUESTIONS.md` of the skill SHALL hold the four tests of a question, `new`, `shape`, `weight` and `fork`, each with the question that it asks and the part that a yes adds, and SHALL hold the rule of the background of a question. It SHALL say when a question of one pick, a question of several picks and a text question fit, and that a pick of several is asked only when the owner truly picks several things.

#### Scenario: The file on questions names each test and its part
- **WHEN** the file `skills/writing-for-owner/QUESTIONS.md` is read
- **THEN** it holds the four tests, and for each the part of a question that a yes adds: what the question is about, one shown block, what a wrong pick costs, and what each choice leads to

#### Scenario: A choice between keep and drop
- **WHEN** one recommendation covers every box of a list that a session wants to put to the owner
- **THEN** by the rule of the file the session asks one question of one pick with that recommendation, and no card of several picks

### Requirement: The skill holds one form for each kind of message, and the length
The file `MESSAGES.md` of the skill SHALL hold one form for each kind of message of a run that a session words itself: the words of a stage opener, a report with its attached file, the words before a round, an answer to a question of the owner, a message that says what the run waits for, the hand-over of a build and the message at the end of a fix round. Each form SHALL open with one line that says what the message is and whether it asks something.

#### Scenario: A form opens with what the message is
- **WHEN** a session writes a message that reports a result and asks nothing
- **THEN** by the form of the file its first line says what the message is and that nothing is asked

#### Scenario: The hand-over of a build has three lines
- **WHEN** the form of the hand-over of a build is read
- **THEN** it holds three lines after its first line: what was built, the docs and the tests, and what comes next, and it names `build-report.md` as the attached file

### Requirement: The documents of a guided review come as attached files
The skill SHALL say that a document with a diagram that the owner must read beside a guided review goes to the thread as an attached file, with a labelled link for each file, at every review and at a fix review too, because the read mode of a guided review draws no Mermaid diagram.

#### Scenario: A review of a plan with a design
- **WHEN** a session sends the owner a guided review of a plan whose `design.md` holds a Mermaid diagram
- **THEN** by the rule of the skill the thread holds a message with `design.md` attached as a file and a link to it, beside the review

### Requirement: A label of a choice says what happens to what
The skill SHALL say that the label of each choice of a question names the act and the thing it acts on, in words that cannot be read as an act on something else, and that such a label is kept even when it is longer than a short one.

#### Scenario: A label that names what it closes
- **WHEN** an agent words a choice that closes one card of a question answered in the chat
- **THEN** by the rule of the skill its label names the card, such as "An answer typed in the chat closes only the card", and not "closes in the thread", which reads as closing the whole thread

### Requirement: The skill holds the length of a message
The skill SHALL hold the length of a message: a message outside a round stays near 300 words, each part of a question has a limit of its own, and a longer explanation goes into an attached file that the message names.

#### Scenario: A longer explanation goes into an attached file
- **WHEN** a session has more to tell the owner than the length of the skill allows
- **THEN** by the rule of the skill the message holds a short summary and names an attached file that holds the rest

### Requirement: Five roads lead to the skill
The skill SHALL reach an agent that is about to write to the owner by five roads: the inbox skill SHALL order its load before the first message of a run; each of the four step commands SHALL name it where it names the inbox skill; the worker skill and the chief-of-staff skill SHALL name it; and the brief of the sub-agent that writes the guide of the result gate SHALL order its load.

#### Scenario: The inbox skill orders the load
- **WHEN** the file `skills/inbox/SKILL.md` is read
- **THEN** it orders the load of the skill `idea-to-code:writing-for-owner` before the first message of a run

#### Scenario: A step command names the skill
- **WHEN** the files `SKILL.md` of the folders `skills/idea`, `skills/build`, `skills/verify` and `skills/ship` are read
- **THEN** each names the skill `idea-to-code:writing-for-owner` in the sentence that names the inbox skill

#### Scenario: A worker and the chief of staff name the skill
- **WHEN** the files `skills/worker/SKILL.md` and `skills/chief-of-staff/SKILL.md` are read
- **THEN** each names the skill `idea-to-code:writing-for-owner` for what it writes to the owner

#### Scenario: The brief of the guide writer orders the load
- **WHEN** the file `skills/owner-gate/RESULT-GATE.md` is read
- **THEN** it says that the brief of the sub-agent that writes the guide of the result gate orders the load of the skill `idea-to-code:writing-for-owner`

### Requirement: Each gate sends its documents before the review
At the plan gate, one message before the review SHALL attach the proposal, the design, the decisions, the tasks and each spec file of the change, and the link of a spec file SHALL name its capability. At the final review, one message before the docs review SHALL attach each document that the docs review shows.

#### Scenario: The files of a plan with two specs
- **WHEN** the plan gate shows a plan whose specs stand in the folders `upload` and `storage`
- **THEN** the message before the review attaches the proposal, the design, the decisions, the tasks and both spec files, and the links of the spec files read `upload` and `storage`, not `spec.md` twice

#### Scenario: The documents of the docs review
- **WHEN** the final review of a change holds a docs review that shows `docs/reference/ship.md`
- **THEN** the message before the docs review attaches `docs/reference/ship.md` with a labelled link
