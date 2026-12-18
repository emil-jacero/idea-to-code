## MODIFIED Requirements

### Requirement: The grill comes before the write
The Idea phase SHALL look up the facts and run the grill before it writes any file of the checkout. While the grill runs, the session SHALL write only the run folder, also in a refine: the log of the run stays in the run folder, and no file of the checkout changes.

#### Scenario: The grill writes no file of the checkout
- **WHEN** the grill of a run has asked two questions and waits for the owner
- **THEN** `git status --porcelain` of the checkout is empty

#### Scenario: The grill of a refine writes the ledger of the change
- **WHEN** the grill of a refine records an answer
- **THEN** the log in the run folder holds it, and no file of the checkout has changed

### Requirement: The write stage waits for a settled ledger
The write stage of the Idea phase SHALL start only when the grill's stop rule has ended the questions, no question of the log is open, and no decision waits for a second look. Before it writes, it SHALL run `context-record check --settled` on the run folder, and on exit 1 it SHALL write no change file and go back to the grill for each record that the command lists.

#### Scenario: An open entry holds the write back
- **WHEN** the log of a run holds one open question and the grill is about to end
- **THEN** `context-record check --settled` exits 1 and names the question, and the session writes no change file

#### Scenario: A settled ledger starts the write
- **WHEN** every question of the log is answered, replaced or dropped, and no decision waits for a second look
- **THEN** `context-record check --settled` exits 0, and the write stage starts in the same session with no question to the owner

#### Scenario: A marked entry holds the write back
- **WHEN** no question of the log is open, and one decision waits for a second look
- **THEN** `context-record check --settled` exits 1 and names the decision, and the session writes no change file

### Requirement: A decided change has a grill with no question
A small change with no open decision SHALL go through the same Idea phase, with a grill that asks no question. The session SHALL still look up the facts, write the claims, settle the seam of each part, and apply the plan gate.

#### Scenario: A small decided change
- **WHEN** the owner types `/idea-to-code:idea` with a change whose outcome, done-test and seam are given and that holds no open decision
- **THEN** the session asks no grill question, writes the log with its claims and the seam that the owner gave, and writes the change

### Requirement: Runs from before the merge resume in the Idea phase
A run whose old `run.yaml` held `explore` or `propose` events and whose log the converter wrote SHALL resume in the Idea phase from its log. The session SHALL ask no settled question again, and SHALL keep the converted events as the converter wrote them.

#### Scenario: A run that stopped in explore
- **WHEN** the owner types `/idea-to-code:idea <name>` for a run whose last event is a `stopped` of `explore`, and picks resume when the session asks to resume that run or take a new name
- **THEN** the session goes on with the open questions of its log, and writes a `started` event of `idea`

### Requirement: A written or part-built change can be refined
`/idea-to-code:idea <change>` SHALL refine a written change, also when its build has closed slices. The refine SHALL read the log of the run folder and the `decisions.md` of the change folder, check its claims, reopen the grill only for what changed, rewrite the change files, commit them on the change's own branch and apply the plan gate again.

#### Scenario: A parked change is refined
- **WHEN** the owner types `/idea-to-code:idea <change>` for a parked change with no tests commit
- **THEN** the session reads the log of the run folder, asks only what changed, rewrites the files and applies the plan gate again

### Requirement: The agent marks its least-confident choices
At the end of the level Program design, the session SHALL mark with a doubt each of its own choices that it is least sure of: at least one when it made a choice of its own at a level of the design, and at most five. A doubt SHALL say in one sentence what could make the choice wrong. Every decision of the agent SHALL be able to hold a doubt, and the text of the levels SHALL say so.

#### Scenario: The agent made choices of its own
- **WHEN** the level Program design of a run ends, and the log holds six decisions of the agent
- **THEN** between one and five of them hold a doubt

#### Scenario: Every decision was the owner's
- **WHEN** the log of a run holds no decision of the agent at a level of the design
- **THEN** the session marks nothing

#### Scenario: The text names every choice of the agent
- **WHEN** the text of the levels is read
- **THEN** it says that every decision of the agent can hold a doubt, and it does not name only a decision that replaces another

### Requirement: The agent marks the critical behaviours of a change
At the level Product design, the session SHALL mark each behaviour of the change that is critical. A mark SHALL name one requirement of the change, one criterion and one sentence why. The session SHALL ask the owner nothing for a mark.

#### Scenario: A behaviour that decides who may read a file
- **WHEN** a change holds a requirement that decides who may read a stored file
- **THEN** the log of the run holds a `critical` record on that requirement with the criterion security and one sentence why

#### Scenario: A change with no critical behaviour
- **WHEN** no behaviour of a change meets a criterion
- **THEN** the session writes no mark, and the decisions file says that no behaviour of the change is marked as critical

### Requirement: The seams are settled at Architecture design, as a seam map
At the level Architecture design, after the parts of the change are settled, the session SHALL settle the seam of each part: the public interface that the tests of the part go through. Each seam SHALL be a record of the log (a decision, or a question to the owner) that says what tests there catch and what they miss. The stage Slices and tests SHALL ask no seam question.

#### Scenario: A change of three parts
- **WHEN** the level Architecture design of a run has settled three parts
- **THEN** the log holds one seam record for each part, each with the scope `architecture`, before the session makes a choice of Program design

#### Scenario: No seam question after the cut
- **WHEN** the stage Slices and tests of a run starts
- **THEN** the session asks no seam question, and each slice takes a seam that the level Architecture design settled

### Requirement: Only a row with a real alternative is a question to the owner
A seam with two or more real options SHALL be a question to the owner, and each option of the question SHALL say what its tests catch and what they miss. A seam with one sensible option SHALL be a choice of the agent, recorded in the log as a decision. On "you decide", the session SHALL pick the seam and record it as delegated.

#### Scenario: Two real options
- **WHEN** the tests of a part can go through its public API or through a function behind it, and each catches what the other misses
- **THEN** the session asks the owner one question for that seam, with a line on what each option catches and a line on what it misses

#### Scenario: One sensible option
- **WHEN** the repo tests a kind of part at one seam only, and the change adds a part of that kind
- **THEN** the session records the seam as a choice of its own and asks the owner nothing for it

### Requirement: A behaviour that no seam catches is closed or written down
After the seams are settled, the session SHALL hold each critical behaviour, and each answer of the owner at the levels Product design and Architecture design that says what the code must do or hold, against the seams. Where no seam catches one, the session SHALL close the gap with a new seam or a new scenario, or SHALL record that the behaviour is not proven by a test, with the reason. Each gap SHALL be a record of the log.

#### Scenario: A decision that no test can see
- **WHEN** the owner answered that only the hash of a secret is stored, and no seam of the change can show what the store holds
- **THEN** the log holds a record for that gap: a new seam, a new scenario, or the words that the behaviour is not proven by a test

#### Scenario: Every behaviour is caught
- **WHEN** each critical behaviour and each such answer of the owner is caught by a seam
- **THEN** the session writes no record for a gap

### Requirement: Program design works through four topics
At the level Program design, the session SHALL work through four topics, each leaving its result in the plan: interfaces, libraries, errors, and layout and names. Each topic SHALL have a switch under `repo.program_design`. When a topic is off, the session SHALL decide each point of it alone and ask the owner nothing on it, except a decision of the owner's five kinds, which SHALL still go to the owner. It SHALL still record each choice in the log and leave the topic's result in the plan.

#### Scenario: The text names the four topics and their results
- **WHEN** the text of the levels is read
- **THEN** it names the interface sheet as the result of the topic interfaces, the Libraries section of the design as the result of libraries, the errors on the interface sheet as the result of errors, and decisions in the log as the result of layout and names

#### Scenario: A topic that is off
- **WHEN** `repo.program_design.layout_and_names` is `off`, and a point of layout has two real options
- **THEN** the session records the point as a choice of its own and asks the owner nothing on it

#### Scenario: A library new to the repo with libraries off
- **WHEN** `repo.program_design.libraries` is `off`, and the change needs a library for dates that the repo does not have
- **THEN** the session asks the owner one question on that library, with its library sheet, as it does with the topic on

#### Scenario: The text names the switches
- **WHEN** the text of the levels is read
- **THEN** it names the switch of each topic under `repo.program_design`, says that a topic that is off is decided by the session alone, and says that a point of the five kinds of decision of the owner still goes to the owner

### Requirement: The cut names the seams of the seam map
The cut SHALL be a record of the log with the scope `slices`. The `Seam` line of each slice SHALL hold the name of each row of the seam map that the tests of the slice go through, word for word, with a semicolon between two names. A slice that no row of the map can test SHALL send the session back to the level Architecture design, where it settles the missing seam, before the cut is recorded.

#### Scenario: A slice names a row
- **WHEN** the write stage writes the plan of a change whose seam map holds the row `The upload API`
- **THEN** the `Seam` line of each slice whose tests go through that interface reads `The upload API`

#### Scenario: A slice with tests at two interfaces
- **WHEN** the tests of a slice go through the rows `The upload API` and `The command line of the import tool`
- **THEN** the `Seam` line of the slice holds both names, with a semicolon between them

#### Scenario: A slice with no row
- **WHEN** the session cuts a change and finds a slice whose tests no row of the seam map can hold
- **THEN** it settles a seam for that slice at the level Architecture design, and records the cut after that

### Requirement: The seam map is one table
The section Seam map SHALL be one table with a row for each part and the columns Part, Its tests go through, Catches, Misses and Outside systems. A behaviour that no test proves SHALL be a row that says so. The section Interface sheet SHALL hold one block for each row that is an interface, under the name of the row.

#### Scenario: A row for each part
- **WHEN** the log of a run holds the seams of three parts
- **THEN** the seam map of the design holds three rows, and the interface sheet holds one block under the name of each row that is an interface

#### Scenario: A behaviour that no test proves
- **WHEN** the log of a run records that a behaviour is not proven by a test
- **THEN** the seam map holds a row for that behaviour that says so

### Requirement: The plan gate shows the critical behaviours and what no test proves
Right after the section `## Least confident`, the plan gate SHALL show each critical behaviour of the change with its criterion, and each behaviour that the plan records as not proven by a test: in the overview of the guided review, or in the summary in the chat. A mark that the owner corrects at the plan gate SHALL be recorded in the log as a `status` `dropped` by the owner on the mark, and the decisions file SHALL be printed again in the same plan commit.

#### Scenario: A plan with two critical behaviours
- **WHEN** the plan gate of a change is a guided review, and the decisions file lists two critical behaviours
- **THEN** the overview of the guide names both, with the criterion of each, after the least-confident choices and before it says what the change does

#### Scenario: The owner removes a mark
- **WHEN** the owner says at the plan gate that a marked behaviour is not critical
- **THEN** the log holds a `status` `dropped` on that mark by the owner, with the owner's reason, and the next plan commit holds the decisions file without it

### Requirement: The name of a change is checked when the run takes it
Before it creates the run folder, the Idea phase SHALL check the name of the run with the name check of the context commands, `context-print name --new`. When an active change or a branch holds the name and the input did not name that change, it SHALL ask the owner one question before any write: refine that change, or take a new name. A name that changes later SHALL be checked in the same way. The write stage SHALL ask no question on the name.

#### Scenario: The name is taken by an active change
- **WHEN** the owner types `/idea-to-code:idea` with an idea, and the name that the session takes for it is the name of an active change folder
- **THEN** the session asks one question, refine that change or take a new name, and writes no run folder before the answer

#### Scenario: The name is free
- **WHEN** no change folder, no branch and no run folder holds the kebab form of the name of the run, and the name is within its limit
- **THEN** the session creates the run folder and asks no question on the name

#### Scenario: The write stage asks no name question
- **WHEN** the write stage creates the branch of a change whose name was checked at Intake
- **THEN** it asks the owner nothing on the name

### Requirement: The change takes the run name
The write stage SHALL give the change the kebab form of the run name, so the change, its branch and the run folder carry one name. Only when the run is cut into several changes SHALL each change take a name of its own, and the session SHALL record the part of each change as an `event` of the kind `part` in the log of the run folder of that change.

#### Scenario: A run of one change
- **WHEN** the write stage writes the one change of the run named `PR Rewrite`
- **THEN** the change folder and the branch are `pr-rewrite`, and the run folder is not renamed

#### Scenario: A run cut into several changes
- **WHEN** a run is cut into six changes
- **THEN** the log of the run folder of each change holds an `event` of the kind `part` with its number, the total 6 and the change before it

### Requirement: A card is an open decision of its level
The session SHALL write each card to the log with `context-record add question --kind multi` before it shows the card, with the scope of its level. A card SHALL count as an open decision of its level: the session SHALL NOT start the next level, and SHALL NOT start the write stage, while a card is open. The session SHALL send no card that would hold no box.

#### Scenario: A card is written to the ledger first
- **WHEN** the session sends the glossary card of Architecture design
- **THEN** the log holds an open `question` of the kind `multi` with the scope `architecture`, written before the send

#### Scenario: The next level waits for a card
- **WHEN** the ADR card is sent and the owner has not answered it
- **THEN** the session asks no point of Program design

### Requirement: With Plannotator off a card is one chat question
With `global.plannotator` off, the session SHALL put a card to the owner as one question in the chat, in the chat form that `context-print cards --chat` prints: each box with a letter, and an answer of letters or of none.

#### Scenario: A card in the chat
- **WHEN** a level ends with two new terms in a repo with Plannotator off
- **THEN** the chat holds one question that lists both terms with the letters A and B, and the owner answers with letters or with none
