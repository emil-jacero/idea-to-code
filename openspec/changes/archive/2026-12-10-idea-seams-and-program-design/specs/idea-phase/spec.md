## ADDED Requirements

### Requirement: The agent marks the critical behaviours of a change
At the level Product design, the session SHALL mark each behaviour of the change that is critical. A mark SHALL name one requirement of the change, one criterion and one sentence why. The session SHALL ask the owner nothing for a mark.

#### Scenario: A behaviour that decides who may read a file
- **WHEN** a change holds a requirement that decides who may read a stored file
- **THEN** the ledger of the run holds a mark on that requirement with the criterion security and one sentence why

#### Scenario: A change with no critical behaviour
- **WHEN** no behaviour of a change meets a criterion
- **THEN** the session writes no mark, and the decisions file says that no behaviour of the change is marked as critical

### Requirement: A behaviour is critical by one of four criteria
A behaviour SHALL be critical only when it meets one of four criteria: money, lost data, security or a public contract. The text of the levels SHALL hold one sentence for each criterion, and the session SHALL mark a behaviour for no other reason.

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
- **THEN** it holds one sentence for each of the four criteria, and says that a behaviour is marked for no other reason

### Requirement: The seams are settled at Architecture design, as a seam map
At the level Architecture design, after the parts of the change are settled, the session SHALL settle the seam of each part: the public interface that the tests of the part go through. Each seam SHALL be an entry of the ledger that says what tests there catch and what they miss. The stage Slices and tests SHALL ask no seam question.

#### Scenario: A change of three parts
- **WHEN** the level Architecture design of a run has settled three parts
- **THEN** the ledger holds one seam entry for each part, each with the scope `architecture`, before the session makes a choice of Program design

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
A seam with two or more real options SHALL be a question to the owner, and each option of the question SHALL say what its tests catch and what they miss. A seam with one sensible option SHALL be a choice of the agent, recorded in the ledger. On "you decide", the session SHALL pick the seam and record it as delegated.

#### Scenario: Two real options
- **WHEN** the tests of a part can go through its public API or through a function behind it, and each catches what the other misses
- **THEN** the session asks the owner one question for that seam, with a line on what each option catches and a line on what it misses

#### Scenario: One sensible option
- **WHEN** the repo tests a kind of part at one seam only, and the change adds a part of that kind
- **THEN** the session records the seam as a choice of its own and asks the owner nothing for it

### Requirement: A behaviour that no seam catches is closed or written down
After the seams are settled, the session SHALL hold each critical behaviour, and each answer of the owner at the levels Product design and Architecture design that says what the code must do or hold, against the seams. Where no seam catches one, the session SHALL close the gap with a new seam or a new scenario, or SHALL record that the behaviour is not proven by a test, with the reason. Each gap SHALL be an entry of the ledger.

#### Scenario: A decision that no test can see
- **WHEN** the owner answered that only the hash of a secret is stored, and no seam of the change can show what the store holds
- **THEN** the ledger holds an entry for that gap: a new seam, a new scenario, or the words that the behaviour is not proven by a test

#### Scenario: Every behaviour is caught
- **WHEN** each critical behaviour and each such answer of the owner is caught by a seam
- **THEN** the session writes no entry for a gap

### Requirement: Program design works through four topics
At the level Program design, the session SHALL work through four topics, and each SHALL leave its result in the plan: interfaces, libraries, errors, and layout and names. No key of the config file SHALL switch a topic.

#### Scenario: The text names the four topics and their results
- **WHEN** the text of the levels is read
- **THEN** it names the interface sheet as the result of the topic interfaces, the Libraries section of the design as the result of libraries, the errors on the interface sheet as the result of errors, and choices in the ledger as the result of layout and names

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
The cut SHALL be an entry of the ledger with the scope `slices`. The `Seam` line of each slice SHALL hold the name of each row of the seam map that the tests of the slice go through, word for word, with a semicolon between two names. A slice that no row of the map can test SHALL send the session back to the level Architecture design, where it settles the missing seam, before the cut is recorded.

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
- **WHEN** the ledger of a run holds the seams of three parts
- **THEN** the seam map of the design holds three rows, and the interface sheet holds one block under the name of each row that is an interface

#### Scenario: A behaviour that no test proves
- **WHEN** the ledger of a run records that a behaviour is not proven by a test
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
Right after the section `## Least confident`, the plan gate SHALL show each critical behaviour of the change with its criterion, and each behaviour that the plan records as not proven by a test: in the overview of the guided review, or in the summary in the chat. A mark that the owner corrects at the plan gate SHALL be recorded in the ledger as the owner's, and the decisions file SHALL be printed again in the same plan commit.

#### Scenario: A plan with two critical behaviours
- **WHEN** the plan gate of a change is a guided review, and the decisions file lists two critical behaviours
- **THEN** the overview of the guide names both, with the criterion of each, after the least-confident choices and before it says what the change does

#### Scenario: The owner removes a mark
- **WHEN** the owner says at the plan gate that a marked behaviour is not critical
- **THEN** the ledger holds that mark as dropped by the owner, with the owner's reason, and the next plan commit holds the decisions file without it

### Requirement: The example config names the four sections of the design
The example config of the kit, `examples/openspec-config.yaml`, and the config of this repo, `openspec/config.yaml`, SHALL hold a rule for the design that names the four sections Seam map, Interface sheet, Libraries and Docs, and that says that the `Seam` line of a slice names the rows of the seam map that its tests go through.

#### Scenario: The example config names the sections
- **WHEN** `examples/openspec-config.yaml` is read
- **THEN** its rules for the design name the sections Seam map, Interface sheet, Libraries and Docs

## MODIFIED Requirements

### Requirement: The plan gate is the only stop after the grill
After the grill, the Idea phase SHALL stop for the owner only at the plan gate, or at an owner decision that the write stage finds open; a seam with a real alternative that no answer of the owner settled is such a decision. It SHALL ask no question on whether to write the change.

#### Scenario: The grill ends at step
- **WHEN** the grill of a run whose autonomy is `step` ends with every entry settled
- **THEN** the session writes the change and applies the plan gate, and names no other command in between

### Requirement: A decided change has a grill with no question
A small change with no open decision SHALL go through the same Idea phase, with a grill that asks no question. The session SHALL still look up the facts, write the claims, settle the seam of each part, and apply the plan gate.

#### Scenario: A small decided change
- **WHEN** the owner types `/idea-to-code:idea` with a change whose outcome, done-test and seam are given and that holds no open decision
- **THEN** the session asks no grill question, writes the ledger with its claims and the seam that the owner gave, and writes the change

### Requirement: The agent marks its least-confident choices
At the end of the level Program design, the session SHALL mark with a doubt each of its own choices that it is least sure of: at least one when it made a choice of its own at a level of the design, and at most five. A doubt SHALL say in one sentence what could make the choice wrong. Every settled entry that the agent answered SHALL be able to take a doubt, whichever command wrote it, and the text of the levels SHALL say so.

#### Scenario: The agent made choices of its own
- **WHEN** the level Program design of a run ends, and the ledger holds six choices of the agent
- **THEN** between one and five of them hold a doubt

#### Scenario: Every decision was the owner's
- **WHEN** the ledger of a run holds no choice of the agent at a level of the design
- **THEN** the session marks nothing

#### Scenario: The text names every choice of the agent
- **WHEN** the text of the levels is read
- **THEN** it says that every settled entry that the agent answered can take a doubt, and it does not name only an entry that replaces another

## REMOVED Requirements

### Requirement: The cut comes before the seams
**Reason**: The seam of a part is settled at the level Architecture design, as a row of the seam map, before the cut. The stage Slices and tests asks no seam question, and only a seam with a real alternative is a question to the owner.
**Migration**: The cut stays an entry of the scope `slices`, under the requirement "The cut names the seams of the seam map". A seam is settled under "The seams are settled at Architecture design, as a seam map" and "Only a row with a real alternative is a question to the owner". A run that is in its grill when the new text is installed settles its open seams by the new text; a seam entry that it already holds keeps its scope.
