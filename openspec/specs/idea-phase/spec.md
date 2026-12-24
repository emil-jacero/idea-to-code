# idea-phase Specification

## Purpose

The Idea phase takes the owner's idea to a written, validated and committed OpenSpec change that the owner reviews at the plan gate. It holds the grill and the write stage in one step command.

## Requirements

### Requirement: One step command takes an idea to a reviewed change
The plugin SHALL offer one step command for the Idea phase, `/idea-to-code:idea`. It SHALL take an idea, a topic, the name of a run or the name of a written change as its input. The plugin SHALL offer no command named `/idea-to-code:explore` or `/idea-to-code:propose`.

#### Scenario: The owner starts with an idea
- **WHEN** the owner types `/idea-to-code:idea` with an idea in one sentence
- **THEN** the session starts a run and the grill of the Idea phase

#### Scenario: No old command is left
- **WHEN** `maintainer/check_tree.py` reads the tree
- **THEN** it finds no folder `skills/explore/` or `skills/propose/`

### Requirement: The grill comes before the write
The Idea phase SHALL look up the facts and run the grill before it writes any file of the checkout. While the grill runs, the session SHALL write only the run folder, also in a refine: the log of the run stays in the run folder, and no file of the checkout changes.

#### Scenario: The grill writes no file of the checkout
- **WHEN** the grill of a run has asked two questions and waits for the owner
- **THEN** `git status --porcelain` of the checkout is empty

#### Scenario: The grill of a refine writes the ledger of the change
- **WHEN** the grill of a refine records an answer
- **THEN** the log in the run folder holds it, and no file of the checkout has changed

### Requirement: A design question stops before the grill
An idea that asks how to make something possible SHALL show its researched design, the open questions and one next step, and stop for the owner before the grill. The session SHALL load the repo's `openspec-explore` skill only for such a design question.

#### Scenario: A design question stops before the grill
- **WHEN** the idea asks how to make a thing possible
- **THEN** the session shows the design and its recommendation, writes no change folder and asks no grill question before the owner approves the design

#### Scenario: A decided idea skips OpenSpec's explore skill
- **WHEN** the idea names what to build and asks no design question
- **THEN** the session looks up the facts and runs the grill without loading `openspec-explore`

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

### Requirement: The plan gate is the only stop after the grill
After the grill, the Idea phase SHALL stop for the owner only at the plan gate, or at an owner decision that the write stage finds open; a seam with a real alternative that no answer of the owner settled is such a decision. It SHALL ask no question on whether to write the change.

#### Scenario: The grill ends at step
- **WHEN** the grill of a run whose autonomy is `step` ends with every entry settled
- **THEN** the session writes the change and applies the plan gate, and names no other command in between

### Requirement: A decided change has a grill with no question
A small change with no open decision SHALL go through the same Idea phase, with a grill that asks no question. The session SHALL still look up the facts, write the claims, settle the seam of each part, and apply the plan gate.

#### Scenario: A small decided change
- **WHEN** the owner types `/idea-to-code:idea` with a change whose outcome, done-test and seam are given and that holds no open decision
- **THEN** the session asks no grill question, writes the log with its claims and the seam that the owner gave, and writes the change

### Requirement: The write stage works on the change's own branch
Before it writes the change folder, the write stage SHALL create or switch to the change's own branch: a branch named after the change, unless the apply guidance of the repo's `openspec/config.yaml` names another form. It SHALL never commit on the default branch. The build SHALL use that branch as its working branch.

#### Scenario: The run starts on the default branch
- **WHEN** the write stage starts in a checkout on the default branch
- **THEN** it creates the branch named after the change and writes the change folder there

#### Scenario: The build picks up the branch
- **WHEN** the build starts on a change whose branch exists
- **THEN** it commits on that branch, and creates no other branch

### Requirement: The plan commit and the draft pull request
Before the plan gate, the write stage SHALL commit the change folder and the files it wrote from captures on the change's own branch. A change that the owner asks for at the plan gate SHALL be a further commit on the branch. When the plan gate has its outcome, the session SHALL push the branch and open a draft pull request for the change, at every autonomy. Nothing else of the change SHALL be pushed before the result gate has its outcome.

#### Scenario: The plan gate waits
- **WHEN** the plan gate of a change waits for the owner
- **THEN** the branch holds the plan commit, and nothing of the branch is pushed

#### Scenario: A parked change keeps its captures
- **WHEN** the grill captured a glossary term and the owner parks the change at the plan gate
- **THEN** the plan commit holds the glossary file with that term, and the pushed branch carries it

#### Scenario: The plan gate has its outcome
- **WHEN** the owner approves the plan
- **THEN** the session pushes the branch and opens a draft pull request whose diff holds only the change folder and the files that the write stage wrote from captures

### Requirement: The draft takes the title of the change
The draft pull request SHALL take the title of the change as it will merge, with its type and `!` from the change folder, and not the title of the plan commit. At Ship, the session SHALL update the body for the built diff and check the title against the built change.

#### Scenario: A breaking change opens its draft
- **WHEN** the change folder marks the change as breaking and the plan gate has its outcome
- **THEN** the draft's title carries `!`, and its body links the change folder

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

### Requirement: A refine keeps the closed slices
On a part-built change, a slice whose code commit exists SHALL be closed. The refine SHALL leave the design block, the task section and the commits of each closed slice as they are, and SHALL rewrite only the open slices. A change that a closed slice needs SHALL be a new fix slice. The build SHALL write the tests of a rewritten open slice again, also when that slice has a tests commit from before the refine.

#### Scenario: A design flaw in the second slice
- **WHEN** the build stopped on a design flaw in S2, with S1 closed, and the refine runs
- **THEN** the refine asks about the flaw only, rewrites S2 and the slices after it, and leaves the block, the tasks and the commits of S1 as they are
- **AND** after the plan gate, the build resumes at S2

#### Scenario: The flaw touches a closed slice
- **WHEN** the answer to the flaw changes the behaviour that closed slice S1 delivered
- **THEN** the refine adds a fix slice for it, and S1 keeps its block and its tasks

### Requirement: The Idea phase runs in eight stages
The Idea phase SHALL run in eight stages, in this order: Intake, Facts, Product design, Architecture design, Program design, Slices and tests, Write, Checks and gate. The stages Product design, Architecture design, Program design and Slices and tests SHALL be the levels of the design, from the most abstract to the most concrete.

#### Scenario: The skill names the eight stages
- **WHEN** the text of the Idea skill is read
- **THEN** it names the eight stages in order, and no sentence of it says that the phase has two stages

### Requirement: The levels are settled in order
The session SHALL ask the open decisions of a level only when no decision of a level above it is open. Between two levels it SHALL NOT stop for the owner when no decision is open.

#### Scenario: The levels in order
- **WHEN** a run holds an open product decision and an open point of architecture
- **THEN** the session asks the product decision first, and asks the point of architecture when no product decision is open

#### Scenario: A level with no open decision makes no stop
- **WHEN** the level Architecture design of a run holds no decision that needs the owner
- **THEN** the session settles its own choices of that level and goes on to Program design with no question and no request for approval

### Requirement: A wrong decision is replaced at its own level
When a level finds that a decision of a level above it cannot hold, the session SHALL replace that decision at its own level. It SHALL give each decision that then waits for a second look that look before it goes on at the lower level.

#### Scenario: A lower level finds an upper decision wrong
- **WHEN** the session finds at Program design that a decision of Architecture design cannot hold
- **THEN** it replaces that decision with an entry of the scope `architecture`, and looks again at each decision that the replaced one opened, before it makes another choice of Program design

### Requirement: Side work is a branch from a level
A prototype, a research run, a record of a term or of a decision, and a diagnosis of a bug SHALL run as side work from the level that needs it, and the session SHALL go on at that level with the finding. No text of the Idea phase SHALL name side work as a stage.

#### Scenario: Research from the level Architecture design
- **WHEN** a point of architecture rests on a fact that only a wider search settles
- **THEN** the session starts a research run in its own folder, asks the other open points of the level meanwhile, and settles the point at the level Architecture design when the finding is back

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

### Requirement: The cut starts with a tracer bullet
In the stage Slices and tests, the session SHALL cut the change so that the first slice is the tracer bullet: the one scenario that crosses every layer that the change touches, with the least behaviour, on real code. Each later slice SHALL add one capability and SHALL name at least one scenario that no earlier slice made true.

#### Scenario: The first slice crosses every layer
- **WHEN** a change touches an interface, a service behind it and a store
- **THEN** the first slice of the plan depends on no slice and delivers one scenario that passes through the interface, the service and the store

#### Scenario: A slice makes a new scenario true
- **WHEN** the plan of a change holds four slices
- **THEN** each slice after the first names a scenario that no slice before it names

### Requirement: Some changes have no tracer bullet
A change of one slice, a slice that only adds tests, and a refactor that changes no behaviour SHALL have no tracer bullet, and the rule of the cut SHALL NOT apply to them.

#### Scenario: A change of one slice
- **WHEN** a change holds one slice
- **THEN** the session cuts nothing, and the plan names no tracer bullet

### Requirement: A slice names the tests it may affect
Where the rule of the repo for the Slices section names the field `May affect`, each slice block of a plan SHALL hold it after the field `Seam`: the paths of the existing test files that the slice may break, or the word `none`. Where the rule of the repo names no such field, the write stage SHALL write none.

#### Scenario: A repo whose rule names the field
- **WHEN** the write stage writes the plan of a change in a repo whose rule for the Slices section names `May affect`
- **THEN** each slice block holds a line `May affect:` with paths of test files that exist, or `none`

#### Scenario: A repo with the older rule
- **WHEN** the write stage writes the plan of a change in a repo whose rule names four fields
- **THEN** no slice block holds a line `May affect:`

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

### Requirement: The plan gate shows the least-confident choices first
The plan gate SHALL show the section `## Least confident` of `decisions.md` before any other part of the plan: at the top of the overview of the guided review, or at the top of the summary in the chat.

#### Scenario: A guided review of a plan
- **WHEN** the plan gate of a change is a guided review, and `decisions.md` lists two least-confident choices
- **THEN** the overview of the guide opens with those two choices and their doubts

#### Scenario: A summary in the chat
- **WHEN** the plan gate of a change is shown in the chat
- **THEN** the summary opens with the least-confident choices, before it says what the change does

### Requirement: A refine goes on at the level of the replaced decision
When a refine replaces a decision of a written change, the grill of the refine SHALL go on at the level of that decision. It SHALL ask no question of a level above it, and SHALL give each decision that waits for a second look that look.

#### Scenario: A design flaw at the level Architecture design
- **WHEN** a build stops on a design flaw that replaces a decision of Architecture design, and the refine starts
- **THEN** the grill replaces that decision, looks again at each decision that it opened, and asks no product question

### Requirement: The agent marks the critical behaviours of a change
At the level Product design, the session SHALL mark each behaviour of the change that is critical. A mark SHALL name one requirement of the change, one criterion and one sentence why. The session SHALL ask the owner nothing for a mark.

#### Scenario: A behaviour that decides who may read a file
- **WHEN** a change holds a requirement that decides who may read a stored file
- **THEN** the log of the run holds a `critical` record on that requirement with the criterion security and one sentence why

#### Scenario: A change with no critical behaviour
- **WHEN** no behaviour of a change meets a criterion
- **THEN** the session writes no mark, and the decisions file says that no behaviour of the change is marked as critical

### Requirement: A behaviour is critical by one of four criteria
A behaviour SHALL be critical only when it meets one of four criteria: money, lost data, security or a public contract, or a criterion of the project that the test strategy document of the repo names under `## Criteria of a critical behaviour`. The text of the levels SHALL hold one sentence for each of the four criteria, and SHALL say that a repo may add its own criteria in its test strategy document. The session SHALL mark a behaviour for no other reason.

#### Scenario: Money
- **WHEN** a behaviour moves, charges, refunds or computes an amount of money
- **THEN** it is critical by the criterion money

#### Scenario: Lost data
- **WHEN** a fault in a behaviour destroys or corrupts stored data, or loses a write
- **THEN** it is critical by the criterion lost data

#### Scenario: Security
- **WHEN** a behaviour decides who may see or do something, handles a secret, or passes input from outside to a command, a query or a file path
- **THEN** it is critical by the criterion security

#### Scenario: A public contract
- **WHEN** code or people outside the repo rely on the form of a behaviour, such as a public API, a command with its options and exit codes, a file format or a config key
- **THEN** it is critical by the criterion public contract

#### Scenario: The text names the four criteria
- **WHEN** the text of the levels is read
- **THEN** it holds one sentence for each of the four criteria, says that the test strategy document may add criteria of the project, and says that a behaviour is marked for no other reason

#### Scenario: A criterion of the project
- **WHEN** the test strategy document of a repo names the criterion `destructive operation`, and a change holds a requirement that deletes resources outside the repo
- **THEN** the session may mark that requirement with the criterion `destructive operation`

### Requirement: The seams are settled at Architecture design, as a seam map
At the level Architecture design, after the parts of the change are settled, the session SHALL settle the seam of each part: the public interface that the tests of the part go through. Each seam SHALL be a record of the log (a decision, or a question to the owner) that says what tests there catch and what they miss. The stage Slices and tests SHALL ask no seam question.

#### Scenario: A change of three parts
- **WHEN** the level Architecture design of a run has settled three parts
- **THEN** the log holds one seam record for each part, each with the scope `architecture`, before the session makes a choice of Program design

#### Scenario: No seam question after the cut
- **WHEN** the stage Slices and tests of a run starts
- **THEN** the session asks no seam question, and each slice takes a seam that the level Architecture design settled

### Requirement: A seam names what stands in for each outside system
The seam of a part SHALL say what stands in for each outside system that its tests reach: the real thing, a fake, or a contract test. A part inside another part SHALL have no seam of its own, and SHALL name the part through which it is proven.

#### Scenario: An outside system
- **WHEN** the tests of a part reach a store and a clock
- **THEN** the seam of that part says what stands in for the store and for the clock

#### Scenario: A part inside another part
- **WHEN** a part of a change is reached only through another part
- **THEN** its row says that it has no seam of its own, and names the row through which it is proven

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

### Requirement: A point of a topic is asked only with two real options
A point of a topic SHALL be a question to the owner only when it has two real options and no written rule settles it. The files of the written standards of the repo SHALL count as written rules, and a choice that such a file settles SHALL be recorded as a choice by that rule.

#### Scenario: A point that a written standard settles
- **WHEN** a file of the written standards of the repo says how an error is reported, and the change adds an interface that can fail
- **THEN** the session records the form of the error as a choice by that rule, and asks the owner nothing for it

#### Scenario: A point with one sensible option
- **WHEN** only one file of the repo can hold a new part
- **THEN** the session records the file as a choice of its own and asks the owner nothing

### Requirement: Program design writes an interface sheet
For each seam of the seam map that is an interface, the session SHALL settle one block of the interface sheet: the exact names that a caller uses (routes, functions, commands, options, files), what a caller must know (inputs, results, errors, order), and what the part hides. The sheet SHALL hold nothing of the inside of a part. Before it settles the first block, the session SHALL load the `idea-to-code:codebase-design` skill.

#### Scenario: A part behind a command line
- **WHEN** the seam of a part is the command line of a script
- **THEN** the block of that part names the command, each option, each exit code and what each means, and names no function inside the script

#### Scenario: The phase loads the design vocabulary
- **WHEN** the text of the levels is read
- **THEN** it names the `idea-to-code:codebase-design` skill as the skill that the session loads before it writes the interface sheet

### Requirement: The interface sheet is checked against the scenarios
In the stage Checks and gate, before the plan commit, the session SHALL hold the interface sheet against the scenarios of the change in two checks. First: each scenario of a part can be checked through the block of that part; where one cannot, the session SHALL add what is missing to the block, or correct a scenario that is about the inside. Second: each error and each result on the sheet has a scenario; where one has none, the session SHALL add the scenario.

#### Scenario: A scenario that the interface cannot show
- **WHEN** a scenario says that a link expires, and the block of its part gives a caller no way to set or to see the time
- **THEN** the session adds that way to the block, or corrects the scenario, before the plan commit

#### Scenario: An error with no scenario
- **WHEN** a block of the sheet lists an error that no scenario of the change names
- **THEN** the session adds a scenario for that error before the plan commit

### Requirement: The plan names every library
The plan of a change SHALL name each library that the change adds, and each library whose version it changes. A library that is new to the repo SHALL be a question to the owner, with its library sheet, one alternative and own code with its rough size among the options.

#### Scenario: A change that adds one library
- **WHEN** the owner has agreed to a library that is new to the repo
- **THEN** the Libraries section of the design names its package system, its name and its version, says that it is new, and names its library sheet

#### Scenario: A change that adds no library
- **WHEN** a change adds no library and changes no version
- **THEN** the Libraries section of the design holds the word `none`

### Requirement: A library is preferred in a fixed order
Where no rule of the repo says otherwise, the session SHALL prefer: what the language gives, then what the repo already has, then the best new library that passes the checks, and own code where the need is small.

#### Scenario: The language already gives it
- **WHEN** the need of a change is met by the standard library of the language
- **THEN** the session proposes no new library for it

#### Scenario: The repo already has a library for it
- **WHEN** a library that a dependency file of the repo names meets the need of a change
- **THEN** the session proposes that library, and no new one

### Requirement: A library that the registry does not know is never proposed
The session SHALL never propose a library that the registry of its package system does not know. A library that the owner names and that no sheet covers SHALL stand in the plan with the words that it was not checked.

#### Scenario: A name that the registry does not know
- **WHEN** the library check answers that the registry does not know a name
- **THEN** the session puts no question to the owner that proposes that library

#### Scenario: A library of a private registry
- **WHEN** the owner names a library that the public registry does not know
- **THEN** the Libraries section of the design names it with the words that it was not checked

### Requirement: The agent offers to keep an answer as a rule
After an answer of the owner on a point of a topic of Program design that a later change could meet again, the session SHALL offer once to keep the answer: for this change only, or as a rule of the repo. It SHALL make no offer for an answer that fits only this change, and SHALL never repeat an offer for the same answer. With Plannotator on, the offer SHALL go in the message after the answer.

#### Scenario: An answer on how errors are reported
- **WHEN** the owner answers how a command of the repo reports a failure
- **THEN** the session asks one question: keep the answer for this change, or as a rule of the repo, and the question shows the sentence of the rule and the file that it would go into

#### Scenario: An answer on one name
- **WHEN** the owner answers what one function of this change is called
- **THEN** the session makes no offer

### Requirement: A kept answer goes into a file of the written standards
A rule that the owner keeps SHALL go into the first file that the list of written standards of the config file names, and into `CODING_STANDARDS.md` at the root of the repo where that list is empty. It SHALL stand under the heading of its topic, as one sentence with the reason of the owner. The Idea phase SHALL write no key of the config file for it.

#### Scenario: A repo with no file of written standards
- **WHEN** the owner keeps an answer as a rule in a repo whose list of written standards is empty
- **THEN** the plan commit holds `CODING_STANDARDS.md` with the rule under the heading of its topic, and the config file is unchanged

#### Scenario: A repo that lists a file
- **WHEN** the owner keeps an answer as a rule in a repo whose list of written standards names two files
- **THEN** the rule goes into the first of the two

### Requirement: A kept answer waits as a capture
The session SHALL write a kept rule as a capture in the run folder during the grill, and the write stage SHALL write it into its file, so that the plan commit carries it.

#### Scenario: A kept rule writes no file of the checkout during the grill
- **WHEN** the owner keeps an answer as a rule while the grill runs
- **THEN** the rule waits as a capture in the run folder, and `git status --porcelain` of the checkout is empty

#### Scenario: The plan commit carries the rule
- **WHEN** the write stage has made the plan commit of a change whose grill kept one rule
- **THEN** the commit holds the file of the written standards with that rule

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

### Requirement: The design holds four sections before its slices
In a change that has a design, the write stage SHALL write four sections before the Slices section of `design.md`, in this order: `## Seam map`, `## Interface sheet`, `## Libraries` and `## Docs`. The first line of each SHALL name the level that settled it. The write stage SHALL write them in every repo, also where the rule of the repo for the design does not name them.

#### Scenario: A change with a design
- **WHEN** the write stage has written the plan of a change with three slices
- **THEN** `design.md` holds the sections Seam map, Interface sheet, Libraries and Docs, in that order, before its Slices section

#### Scenario: Each section names its level
- **WHEN** the four sections of a design are read
- **THEN** the first line of the seam map names Architecture design, the first lines of the interface sheet and of the libraries name Program design, and the first line of the docs names Slices and tests

### Requirement: The seam map is one table
The section Seam map SHALL be one table with a row for each part and the columns Part, Its tests go through, Catches, Misses and Outside systems. A behaviour that no test proves SHALL be a row that says so. The section Interface sheet SHALL hold one block for each row that is an interface, under the name of the row.

#### Scenario: A row for each part
- **WHEN** the log of a run holds the seams of three parts
- **THEN** the seam map of the design holds three rows, and the interface sheet holds one block under the name of each row that is an interface

#### Scenario: A behaviour that no test proves
- **WHEN** the log of a run records that a behaviour is not proven by a test
- **THEN** the seam map holds a row for that behaviour that says so

### Requirement: A small change holds none of the four sections
A small change with no design SHALL hold none of the four sections, and its seam SHALL stand on the `Seam:` line of each task section. A change that adds a library or changes a version SHALL be written with a design.

#### Scenario: A small change
- **WHEN** the write stage writes a change of one task section that adds no library
- **THEN** the change holds no `design.md`, and the seam stands on the `Seam:` line under the heading of its task section

#### Scenario: A small change that adds a library
- **WHEN** the write stage writes a change of one task section that adds a library
- **THEN** the change holds a `design.md` with the Libraries section

### Requirement: The plan holds four lists for docs
The Docs section of the design SHALL hold four lists under the headings `### New`, `### Changed`, `### Retired` and `### Removed`, in that order. A list with no item SHALL hold the word `none`.

#### Scenario: A change that touches no doc
- **WHEN** a change alters nothing that a doc of the repo says
- **THEN** each of the four lists holds the word `none`

### Requirement: Each list for docs holds one kind of item
An item of New SHALL say what a reader must learn and name the doc that will say it. An item of Changed SHALL name a behaviour that changes and the words to search the docs for. An item of Retired SHALL be a name that must be gone from the docs. An item of Removed SHALL be a doc, or a section of one, that has no subject left.

#### Scenario: A change that renames a command
- **WHEN** a change renames a command that the docs name
- **THEN** the list Retired holds the old name, and the list Changed holds the behaviour with the words to search for

#### Scenario: A change that removes a feature with a page of its own
- **WHEN** a change removes a feature that one doc describes and nothing else
- **THEN** the list Removed holds the path of that doc

### Requirement: The plan gate shows the critical behaviours and what no test proves
Right after the section `## Least confident`, the plan gate SHALL show each critical behaviour of the change with its criterion, and each behaviour that the plan records as not proven by a test: in the overview of the guided review, or in the summary in the chat. A mark that the owner corrects at the plan gate SHALL be recorded in the log as a `status` `dropped` by the owner on the mark, and the decisions file SHALL be printed again in the same plan commit.

#### Scenario: A plan with two critical behaviours
- **WHEN** the plan gate of a change is a guided review, and the decisions file lists two critical behaviours
- **THEN** the overview of the guide names both, with the criterion of each, after the least-confident choices and before it says what the change does

#### Scenario: The owner removes a mark
- **WHEN** the owner says at the plan gate that a marked behaviour is not critical
- **THEN** the log holds a `status` `dropped` on that mark by the owner, with the owner's reason, and the next plan commit holds the decisions file without it

### Requirement: The example config names the four sections of the design
The example config of the kit, `examples/openspec-config.yaml`, and the config of this repo, `openspec/config.yaml`, SHALL hold a rule for the design that names the four sections Seam map, Interface sheet, Libraries and Docs, and that says that the `Seam` line of a slice names the rows of the seam map that its tests go through.

#### Scenario: The example config names the sections
- **WHEN** `examples/openspec-config.yaml` is read
- **THEN** its rules for the design name the sections Seam map, Interface sheet, Libraries and Docs

### Requirement: The owner may give the name of a run
The name of a run SHALL be optional in the input of the Idea phase. When the owner's words give a name for a new idea, the session SHALL take it. When they give none, or give one that the name check refuses, the session SHALL ask one question in the chat before it creates the thread, with three names from the idea that each pass the name check with `--new`. With Plannotator on, the session SHALL then create the thread with the picked name, and ask again when Plannotator refuses it as taken.

#### Scenario: The owner gives a name
- **WHEN** the owner types `/idea-to-code:idea` with an idea and the words `call it PR Rewrite`
- **THEN** the session asks no name question, and the thread is named `PR Rewrite`

#### Scenario: The owner gives no name
- **WHEN** the owner types `/idea-to-code:idea` with an idea and no name
- **THEN** the first question of the session, in the chat and before any thread exists, offers three names, each of at most 3 words and 24 characters
- **AND** the thread is created only after the owner picks one, and takes that name

#### Scenario: A name over the limit
- **WHEN** the owner gives the name `Upload retries with backoff`, which has four words
- **THEN** the session asks the name question, and its background says that a name has at most 3 words

#### Scenario: The thread name is taken
- **WHEN** Plannotator refuses to create the thread `Upload retries` because another thread holds that name
- **THEN** the session asks the name question again, with three new names, and creates no thread before the owner picks one
- **AND** no run folder exists until the thread with the picked name is created

### Requirement: The change takes the run name
The write stage SHALL give the change the kebab form of the run name, so the change, its branch and the run folder carry one name. Only when the run is cut into several changes SHALL each change take a name of its own, and the session SHALL record the part of each change as an `event` of the kind `part` in the log of the run folder of that change.

#### Scenario: A run of one change
- **WHEN** the write stage writes the one change of the run named `PR Rewrite`
- **THEN** the change folder and the branch are `pr-rewrite`, and the run folder is not renamed

#### Scenario: A run cut into several changes
- **WHEN** a run is cut into six changes
- **THEN** the log of the run folder of each change holds an `event` of the kind `part` with its number, the total 6 and the change before it

### Requirement: The plan marks a slice of text only by its Seam line
The write stage SHALL give a slice that changes only text, and whose behaviour no test proves, a `Seam` line that names only rows of the seam map that say `Not proven by a test`. It SHALL add no other field, and no kind line. A slice that changes code, or that a test proves, SHALL name the row that its tests go through.

#### Scenario: A slice that edits skill text
- **WHEN** the write stage cuts a slice that changes only the text of a skill, and the seam map holds the row `The build rule for text-only slices` with `Not proven by a test`
- **THEN** the `Seam` line of the slice reads `The build rule for text-only slices`

#### Scenario: A slice that changes code and text
- **WHEN** the write stage cuts a slice that changes a script and the text that names it
- **THEN** the `Seam` line of the slice names the row that the tests of the script go through

### Requirement: A requirement added at the final review is a refine of the built change
A requirement that the owner adds or changes at the final review of Ship SHALL go back to the Idea phase as a refine of the built change. The refine SHALL keep each closed slice, SHALL add the requirement with its scenario and a slice at the next free number, and SHALL apply the plan gate again. Nothing SHALL be pushed for it. A finding of verify, a red check of the host and a conflict with the default branch SHALL be no refine.

#### Scenario: The owner adds a requirement at the final review
- **WHEN** the owner comments at the final review that the upload must also retry on a timeout, and the built change has four closed slices
- **THEN** the refine keeps S1 to S4, adds the requirement with its scenario and the slice S5, and applies the plan gate again
- **AND** nothing is pushed for the refine

#### Scenario: The plan gate shows the changed plan
- **WHEN** the refine of a requirement from the final review has written the changed plan
- **THEN** the plan gate shows it to the owner, and no slice is built before the owner's answer

#### Scenario: A finding of verify is no refine
- **WHEN** verify records a finding on a built change
- **THEN** the finding goes to a fix round, and the Idea phase does not refine the change

#### Scenario: A red check or a conflict is no refine
- **WHEN** a check of the host fails, or the working branch conflicts with the default branch
- **THEN** it goes back to verify as a finding, and the Idea phase does not refine the change

### Requirement: The plan gate of a requirement from the final review shows the plan at every autonomy
While the plan gate is on, the plan gate of a refine that a requirement of the final review started SHALL show the changed plan to the owner at every value of the autonomy, also when none of its criteria holds. With no criterion at `step`, its record SHALL hold the outcome `reviewed` and the source `owner`, and never the outcome `passed`. The build of the new slice SHALL start only after the owner's answer. A plan gate that is off SHALL stay off.

#### Scenario: No criterion holds at step
- **WHEN** the refine of a requirement from the final review has written a changed plan that rests on no assumption and touches no public contract, in a run whose autonomy is `step`, with `gates.plan` on
- **THEN** the plan gate shows the changed plan to the owner, and its record holds the outcome `reviewed` and the source `owner`
- **AND** no slice is built before the owner's answer

#### Scenario: The plan gate is off for the refine
- **WHEN** `gates.plan` is `off`, and the refine of a requirement from the final review has written the changed plan
- **THEN** the plan gate has the outcome `off`

### Requirement: The ADR card closes Architecture design
At the end of Architecture design, after the seams are settled and before Program design, the session SHALL put one multi-choice card to the owner, the ADR card. It SHALL list as a box each answer that the owner gave at that level in this run and that no later answer replaced, the answer on a test seam included. A level with no answer of the owner SHALL send no ADR card.

#### Scenario: Two answers at Architecture design
- **WHEN** the owner gave two answers at Architecture design, one of them on a test seam
- **THEN** the session sends one ADR card with two boxes after the seams are settled, and asks no point of Program design before it

#### Scenario: No answer of the owner at Architecture design
- **WHEN** the session settled every decision of Architecture design by itself
- **THEN** the session sends no ADR card

### Requirement: The tests of a decision record give the recommendation of the ADR card
The ADR card SHALL recommend the boxes that pass the tests of a decision record in the domain-modeling skill, and only those. The session SHALL leave no answer of the owner off the card because it fails a test, and the detail of each box SHALL say which test it passes or fails.

#### Scenario: One of two answers passes the tests
- **WHEN** the owner gave two answers at Architecture design, and one of them passes the tests of a decision record
- **THEN** the `Recommended:` line of the ADR card names the box of that answer, and not the other box

#### Scenario: An answer that fails the tests stands on the card
- **WHEN** the one answer of the owner at Architecture design fails the test of a named quality attribute
- **THEN** the ADR card holds a box for it, the detail of the box names the failed test, and the card recommends `None of these`

### Requirement: A decision of several repos gets no box
A decision that binds more than one repo SHALL get no box on the ADR card, and the message of the card SHALL name it as an open next step.

#### Scenario: A decision of several repos
- **WHEN** an answer of the owner at Architecture design binds this repo and another repo
- **THEN** the ADR card holds no box for it, and the message of the card names it as an open next step

### Requirement: The glossary card closes a level that brought a new term
At the end of each of the four levels of the design, the session SHALL put one multi-choice card to the owner, the glossary card, when the level brought a new term. Each box SHALL hold the term as its label and its definition as its detail, with the words to avoid. The card SHALL recommend the terms that fit the rules of the glossary format. A level that brought no new term SHALL send no glossary card.

#### Scenario: A level with two new terms
- **WHEN** Product design settled two terms that the glossary does not hold
- **THEN** the session sends one glossary card with two boxes at the end of Product design, each with the term and its definition

#### Scenario: A level with no new term
- **WHEN** Program design brought no new term
- **THEN** the session sends no glossary card at the end of Program design

### Requirement: A new term is listed once
A new term SHALL be a term of the project that the level settled or coined, that the glossary of the repo does not hold, and that no earlier card of the run listed.

#### Scenario: A term that the owner declined
- **WHEN** the owner left the box of a term unticked on the glossary card of Product design
- **THEN** no later glossary card of the run lists that term

#### Scenario: A term that the glossary holds
- **WHEN** a level uses a term that the glossary of the repo defines
- **THEN** the glossary card of that level holds no box for it

### Requirement: A question on what a word means stays a single question
A question on what a word means, such as a clash with the glossary or a word with two meanings, SHALL stay a single question that the session asks when it comes up.

#### Scenario: A word with two meanings
- **WHEN** the owner uses a word that the glossary defines in another way
- **THEN** the session asks which meaning holds as a single question at once, and waits for no card

### Requirement: A card is an open decision of its level
The session SHALL write each card to the log with `context-record add question --kind multi` before it shows the card, with the scope of its level. A card SHALL count as an open decision of its level: the session SHALL NOT start the next level, and SHALL NOT start the write stage, while a card is open. The session SHALL send no card that would hold no box.

#### Scenario: A card is written to the ledger first
- **WHEN** the session sends the glossary card of Architecture design
- **THEN** the log holds an open `question` of the kind `multi` with the scope `architecture`, written before the send

#### Scenario: The next level waits for a card
- **WHEN** the ADR card is sent and the owner has not answered it
- **THEN** the session asks no point of Program design

### Requirement: A ticked box waits as a capture
For each box that the owner ticked, the session SHALL write one capture in the run folder, in the form that the domain-modeling skill gives: the entry of a term for the glossary, or a decision record in the template of the repo. A box that the owner left unticked SHALL leave no capture.

#### Scenario: A ticked decision
- **WHEN** the owner ticked one box of the ADR card
- **THEN** the run folder holds one capture with the decision record of that box, in the template of the repo, and the checkout is not changed

#### Scenario: A box left unticked
- **WHEN** the owner ticked one of two boxes of a card
- **THEN** the run folder holds one capture, and none for the box that was left unticked

### Requirement: A note of the owner changes the capture
A note of the owner on a card that changes a word or a definition SHALL change the capture, and the session SHALL use the changed word from then on.

#### Scenario: A ticked term with a changed word
- **WHEN** the owner ticked a term and wrote another word for it in the note
- **THEN** the capture holds the term under the word of the owner, and the later questions of the run use that word

### Requirement: The grill of the Idea phase offers a write only on a card
In the grill of the Idea phase, the session SHALL offer the write of a term or of a decision record only on a card, and never as a single question.

#### Scenario: No single offer in the grill
- **WHEN** the owner answers an architecture question of the grill with a decision that passes the tests of a decision record
- **THEN** the session asks no capture question after the answer, and the decision stands on the ADR card at the end of the level

### Requirement: The cards follow the places
The session SHALL send the glossary card only in a repo that names `repo.glossary`. It SHALL send the ADR card only in a repo that names `repo.adr_folder` or the rule `repo.rules.decision_records.decision_home`. In a repo that names a decision home and no ADR folder, a ticked decision SHALL be captured for the decision home, in the form of that place.

#### Scenario: A repo with no glossary
- **WHEN** a level brings a new term in a repo whose `i2c.yaml` holds no `repo.glossary`
- **THEN** the session sends no glossary card

#### Scenario: A decision home takes a ticked decision
- **WHEN** the owner ticks a box of the ADR card in a repo that names a decision home and no `repo.adr_folder`
- **THEN** the capture of that decision names the decision home as its target

#### Scenario: A repo with no place for a decision
- **WHEN** the owner answers at Architecture design in a repo that names neither `repo.adr_folder` nor a decision home
- **THEN** the session sends no ADR card

### Requirement: A replaced decision goes on a new ADR card
When a later answer replaces an answer of the owner that an ADR card listed, the session SHALL delete the capture of the replaced decision, when it holds one, and SHALL send a new ADR card that lists only the replacing answer.

#### Scenario: A ticked decision is replaced
- **WHEN** Program design replaces an answer of Architecture design whose box the owner had ticked
- **THEN** the run folder holds no capture of the replaced decision, and the owner gets an ADR card with one box, for the replacing answer

### Requirement: A refine lists only what it settles again
On a refine, a card SHALL list only the answers and the terms of the levels that the refine settles again, and SHALL list nothing that a card of the run listed before.

#### Scenario: A refine at Program design
- **WHEN** a refine goes on at Program design and brings one new term
- **THEN** the session sends one glossary card with that term, and sends no ADR card

### Requirement: With Plannotator off a card is one chat question
With `global.plannotator` off, the session SHALL put a card to the owner as one question in the chat, in the chat form that `context-print cards --chat` prints: each box with a letter, and an answer of letters or of none.

#### Scenario: A card in the chat
- **WHEN** a level ends with two new terms in a repo with Plannotator off
- **THEN** the chat holds one question that lists both terms with the letters A and B, and the owner answers with letters or with none

### Requirement: The Idea phase records each stage and opens each design level
The Idea skill SHALL tell the session to run `context-send stage <stage name>` at the start of each of its eight stages, also on a refine and on a resume, for the stage that the session goes on with. Each of the four design levels SHALL so open with a stage opener in the thread of the run, and the session SHALL go on without waiting for an answer to it.

#### Scenario: The Idea skill names the call at each stage
- **WHEN** the text of the Idea skill, of its levels file and of its write file is read
- **THEN** each of the eight stages names `context-send stage` with its stage name as its first act

#### Scenario: A design level opens and stops nothing
- **WHEN** a session of the Idea phase starts Architecture design with Plannotator on
- **THEN** the thread of the run gets the stage opener of Architecture design, and the session asks its first question of the level without an answer to the opener

### Requirement: A plan of more than eight slices is proposed as parts
When the cut of the stage Slices and tests gives more than eight slices, the session SHALL propose to the owner, as one question before the write stage, to cut the run into parts, each a change with its own pull request, and SHALL name the slices of each part. The owner picks: the parts, or one change with all its slices. A cut of eight slices or fewer SHALL ask nothing.

#### Scenario: A cut of nine slices
- **WHEN** the cut of a change gives nine slices
- **THEN** the session asks the owner one question that proposes parts, with the slices of each part, and writes no change folder before the answer

#### Scenario: The owner keeps one change
- **WHEN** the owner answers that the nine slices stay one change
- **THEN** the session writes the plan with its nine slices and asks no second time

#### Scenario: A cut of eight slices
- **WHEN** the cut of a change gives eight slices
- **THEN** the session asks nothing on parts and goes on to the write stage

### Requirement: The pick of a waiting run has one home and goes in the chat
The rule that asks the owner which run to take, when the Idea command starts with no input and several runs wait for the write stage, SHALL stand once, in the file of the run folder of the grilling skill, and the idea skill SHALL point at it. The question SHALL go to the chat, because no run and so no thread is picked yet, and it SHALL get no `question` record.

#### Scenario: Several runs wait for the write stage
- **WHEN** the Idea command starts with no input and two runs wait for the write stage
- **THEN** the session asks the owner in the chat one question that lists the two runs, sends no message to a thread for it, and writes no record of it

### Requirement: A new design points to the summaries of its slices
The write stage SHALL add one line to the `## Slices` section of each `design.md` that it writes, before the first block of a slice: the summary of each slice stands in `slices/S<n>.md` of the change folder after its build. The build SHALL change no block of the design for a summary.

#### Scenario: A design of three slices
- **WHEN** the write stage writes a `design.md` with three slices
- **THEN** its `## Slices` section holds one line that names `slices/S<n>.md` as the place of each summary, before the block of S1

#### Scenario: The build leaves the design as it is
- **WHEN** a slice of a build closes and its summary is written
- **THEN** `design.md` is the file of the plan commit, and `slices/S<n>.md` holds the summary

### Requirement: The plan gate's guided review shows its chapters in a fixed order
The guided review of the plan gate SHALL follow the form of a guided review. Its chapters SHALL stand in this order: the proposal and the design, the proposal first; one chapter per folder under `specs/`, in the order of the first slice that delivers a scenario of it, its text naming the slice of each requirement; the decisions, with each file that a capture of the Idea phase wrote; the tasks and the evidence last.

#### Scenario: A plan with three spec folders
- **WHEN** the plan gate shows a change whose specs stand in the folders `upload`, `storage` and `audit`, and slice S1 delivers a scenario of `storage`, S2 one of `upload` and S3 one of `audit`
- **THEN** the chapters are the proposal and design, then `storage`, `upload` and `audit` in that order, then the decisions, then the tasks and the evidence

#### Scenario: A requirement named by its slice
- **WHEN** the chapter of the spec folder `upload` holds two requirements, one delivered by S2 and one by S4
- **THEN** the chapter text names S2 for the first requirement and S4 for the second

### Requirement: Neighbouring specs share a chapter at the plan gate
When the guided review of the plan gate would need more than ten chapters, neighbouring spec folders SHALL share a chapter, so that the guide holds at most ten.

#### Scenario: Too many spec folders
- **WHEN** a plan has nine spec folders, so the chapters would number twelve
- **THEN** neighbouring spec folders share a chapter until the guide holds ten chapters
