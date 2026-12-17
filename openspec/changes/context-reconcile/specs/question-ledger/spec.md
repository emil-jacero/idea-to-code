## REMOVED Requirements

### Requirement: The ledger holds the checked claims
**Reason**: The ledger is replaced by the log; the requirement is added again under a name that says the log.
**Migration**: See the requirement `The log holds the checked claims` below.

### Requirement: Each question holds both predictions
**Reason**: The predicted outcome is dropped, and the predicted answer is the optional field `predicted`: no reader used either.
**Migration**: None. A question holds `predicted` when the agent expects an answer.

### Requirement: Each entry holds a type
**Reason**: The envelope of every record holds `type`, and the type files list the types.
**Migration**: The record envelope and the type files of the context system.

### Requirement: A question holds its background, its pros and cons and its stakes
**Reason**: The requirement is added again for the record type `question`, with the fields that the log requires.
**Migration**: See the requirement `A question holds its ask, its background and its choices` below.

### Requirement: The ledger of a run starts in the run folder of the grill
**Reason**: The log starts in the run folder and never moves; no file moves at the write stage.
**Migration**: See the requirement `The log starts in the run folder and never moves` below.

### Requirement: The write stage reads the decisions from the ledger in any session
**Reason**: The ledger is replaced by the log.
**Migration**: See the requirement `The write stage reads the decisions from the log in any session` below.

### Requirement: Only the ledger tool writes the ledger of a run
**Reason**: The ledger tool is removed.
**Migration**: See the requirement `Only the context commands write the log of a run` below.

## ADDED Requirements

### Requirement: The log holds the checked claims
The log of a run SHALL hold `claim` records. Each claim SHALL hold its text, its mark (`true`, `false` or `open`), its source, and the commit that the checkout was at when the claim was read. The Idea phase SHALL write each claim of its `Checked claims:` list there before the first question, and each later fact that the design rests on when it is looked up. It SHALL write each line of its `Unknowns:` list there as a claim with the mark `open`, worded as a guess, before the lookup.

#### Scenario: A claim checked in the code
- **WHEN** the Idea phase checks a claim in a file of the repo
- **THEN** the log holds a `claim` record with its mark, the file and the line as its source, and the commit of the checkout

#### Scenario: A claim settled by a side step
- **WHEN** a side step settles a claim
- **THEN** the source of the claim is the folder of that side step

#### Scenario: An unknown before its lookup
- **WHEN** the Idea phase writes a line of its `Unknowns:` list
- **THEN** the log holds that line as a claim with the mark `open` before any lookup of it
- **AND** after the lookup a later claim that names the first one holds the mark `true` or `false` and its source

### Requirement: A question holds its ask, its background and its choices
Each `question` record SHALL hold its ask, a background of one to three sentences, and its choices, each with a pro and a con. On a multi-choice card each choice is a box with its detail in place of a pro and a con. When the question stops the run or holds up work, it SHOULD hold its stakes and what it stops or holds up. The card of the Inbox and the lettered question in the chat SHALL be built from these fields.

#### Scenario: A question with its background
- **WHEN** the Idea phase puts a question with two choices to the owner
- **THEN** the `question` record holds the ask, the background, and a pro and a con for each of the two choices, written before the question was shown

#### Scenario: A question with no background
- **WHEN** an agent tries to write a question with no background
- **THEN** `context-record add question` exits 1 and the log holds no record for it

#### Scenario: A card with its boxes
- **WHEN** the Idea phase puts a card of three boxes to the owner
- **THEN** the `question` record holds the ask, the background, each box with its detail and no pro or con, and the recommended labels, written before the card was shown

### Requirement: The log starts in the run folder and never moves
The log of a run SHALL stand at `<run folder>/log.jsonl` from its first record to its last. The write stage of the Idea phase SHALL NOT move it, and SHALL write the change folder with a print of the decisions only. When the write stage renames the run folder to the name of the change, the log SHALL go with it, and an `event` of the kind `rename` SHALL record the old and the new name.

#### Scenario: The first question of the grill
- **WHEN** the grill of the Idea phase puts its first question to the owner
- **THEN** `<run folder>/log.jsonl` holds the `question` record, written before the question was shown

#### Scenario: The write stage moves no log
- **WHEN** the write stage has written the change folder
- **THEN** the log stands in the run folder, and `openspec/changes/<change>/` holds `decisions.md` and no `log.jsonl` and no `questions.yaml`

#### Scenario: The run folder is renamed
- **WHEN** the write stage renames the run folder to the name of the change
- **THEN** the log stands in the renamed folder, and its newest `event` of the kind `rename` holds the old and the new name

#### Scenario: No skill names the old path
- **WHEN** the tree check runs on the plugin
- **THEN** no file under `skills/` holds the string `openspec/explore/`

### Requirement: The write stage reads the decisions from the log in any session
The write stage of the Idea phase SHALL take the record of decisions from the log of the run folder, in the session of the grill or in another one. With no name in its input and none in the conversation, it SHALL use the only run folder that holds a log with an open step of the Idea phase. With several such run folders it SHALL ask the owner which one.

#### Scenario: The write stage in a new session
- **WHEN** the owner starts the Idea phase with the name of a run whose grill ended in another session
- **THEN** the write stage reads `<run folder>/log.jsonl` and writes the change from its settled questions and its decisions

#### Scenario: Several runs wait for the write stage
- **WHEN** the Idea phase starts with no name, and two run folders hold a log that waits for the write stage
- **THEN** it asks the owner one question that lists both runs

### Requirement: Only the context commands write the log of a run
A step command and the skills it loads SHALL write `log.jsonl` only through the commands of the context system. They SHALL NOT write a record with a shell heredoc, a script of their own or an edit tool. The form of the records stays in the type files and in the skill `idea-to-code:context`.

#### Scenario: The grill asks a question
- **WHEN** the Idea phase puts a question to the owner
- **THEN** the record stands in the log from a run of `context-record add question`, written before the question was shown

#### Scenario: A hand edit
- **WHEN** a person or an agent edits a line of the log so that it no longer fits its type
- **THEN** `context-record check` exits 1 and names the line

## MODIFIED Requirements

### Requirement: An entry names the folder of its side step
A record that a side step settled SHALL hold the path of the folder of that side step, relative to the folder that holds its `evidence/` folder.

#### Scenario: The path holds after the move
- **WHEN** the write stage has moved the evidence into the change folder
- **THEN** the path in the record resolves from the change folder to the folder of the side step

### Requirement: A claim whose source changed is looked up again
Before the write stage writes anything, when the Idea phase resumes a run, and before the build writes its first slice, `context-record check --claims` SHALL check each claim. A claim whose source changed, or that git does not track, SHALL be looked up again, and a later `claim` record SHALL hold the new mark. A changed mark SHALL NOT stop the step: the Idea phase opens one grill question, and the build sends the change to a refine.

#### Scenario: The source did not change
- **WHEN** the source file of a claim is the same at the commit of the claim and in the checkout
- **THEN** the write stage takes the mark as the log holds it

#### Scenario: The source changed and the claim holds
- **WHEN** the source file changed, and the new lookup gives the same mark
- **THEN** the claim holds the commit of the checkout, and the step goes on

#### Scenario: The mark changed
- **WHEN** the new lookup gives another mark than the log held, in the Idea phase
- **THEN** the grill of the same session holds one new open question for that claim
- **AND** the session does not stop, and the write stage waits until that question is settled

### Requirement: Each owner answer holds its why
The answer of an entry settled by the owner SHALL hold a why or a note, in the words of the owner: the note is the owner's note from the Inbox, kept in the `note` of the answer on every kind of question, and the why is the reason the owner gave in the chat. When the owner picked the recommended option with no note, the why SHALL be the reason of the recommendation, marked as taken from it. An owner answer that picks another choice than the recommended one and holds neither a why nor a note SHALL be recorded and SHALL wait as "needs a why" until a later answer gives it. A card needs no why.

#### Scenario: The owner explains the pick
- **WHEN** the owner answers a question and gives a reason
- **THEN** the answer of the entry holds that reason as its why

#### Scenario: The owner picks another option and gives no reason
- **WHEN** the owner picks an option that is not the recommended one and gives no reason
- **THEN** the agent records the answer, which waits as "needs a why", and asks the owner for the why

#### Scenario: A card answered with no note
- **WHEN** the owner ticks two boxes of a card, one of them not recommended, and writes no note
- **THEN** the agent records the answer with its picks and no why, and the card waits for nothing

### Requirement: The write stage starts only when no entry is open
The write stage SHALL run `context-record check --settled --run <run folder>` first. It SHALL write nothing when the command exits 1, and it SHALL go back to the grill for each record the command lists. No stop SHALL stand between the grill and the write stage: the plan gate is the only stop after the grill.

#### Scenario: An open entry holds the write stage back
- **WHEN** the grill has ended its questions and `context-record check --settled` exits 1 and lists one open question
- **THEN** the write stage writes no file of the change, and the grill goes on with that entry

#### Scenario: All entries are settled
- **WHEN** `context-record check --settled` exits 0
- **THEN** the write stage writes the change with no question to the owner between the grill and the write

### Requirement: The idea command on an existing run asks before it goes on
When the Idea phase starts on a name whose run folder exists, it SHALL ask the owner one question: resume that run, or take a new name.

#### Scenario: The owner resumes
- **WHEN** the owner answers to resume
- **THEN** the Idea phase goes on from the log with its open questions
- **AND** it asks no question again whose question is settled

#### Scenario: The owner takes a new name
- **WHEN** the owner answers with a new name
- **THEN** the Idea phase creates a run folder of the new name, and changes no file of the existing run folder

### Requirement: The build checks the claims of the change before its first slice
Before its first slice, the build SHALL run `context-record check --claims` on the log of the run. A claim whose mark changed SHALL send the change to a refine: the build SHALL write no test, and SHALL name the claim and `/idea-to-code:idea <change>` to the owner.

#### Scenario: No claim changed
- **WHEN** the build starts and no source file of a claim differs from the commit of the claim
- **THEN** the build goes on to its first slice

#### Scenario: A claim holds after a new lookup
- **WHEN** a source file changed, and the new lookup gives the same mark
- **THEN** the claim holds the commit of the checkout, and the build goes on to its first slice

#### Scenario: A mark changed before the first slice
- **WHEN** the new lookup of a claim gives another mark than the log held
- **THEN** the build writes no test
- **AND** it names the claim and `/idea-to-code:idea <change>` to the owner

### Requirement: The change files and the record of the idea are in plain English
The write stage SHALL run `context-record check --change` on the change folder in its check step, and SHALL correct each hit. The change files SHALL NOT name a record id, an option letter or a step number. Each decision of the change SHALL stand in `decisions.md`, which `context-print decisions` prints from the log, with what was decided, why, and what was not chosen. The record of the idea for the owner SHALL name no record id.

#### Scenario: A ledger id in the design
- **WHEN** the write stage checks a change folder whose `design.md` names a record id
- **THEN** `context-record check --change` exits 1, and the write stage corrects the text before it goes on

#### Scenario: The Idea phase ends
- **WHEN** the Idea phase writes its record for the owner
- **THEN** the record describes each decision in words and names no record id

### Requirement: The write stage adds a claim for each modified requirement
The write stage SHALL add one claim for each requirement that the change MODIFIES, with the spec file of that requirement as its source, so that a later check sees when another change rewrote the requirement.

#### Scenario: A claim for a modified requirement
- **WHEN** the write stage writes a change that MODIFIES two requirements of `openspec/specs/run-folder/spec.md`
- **THEN** the log holds one `claim` record for each of the two requirements, and the source of each is `openspec/specs/run-folder/spec.md`

### Requirement: The idea command refines a written or part-built change
`/idea-to-code:idea <change>` on a written change SHALL refine it, also after tests of the change are committed. It SHALL read the log of the run folder and the `decisions.md` of the change folder, reopen the grill for what changed, rewrite the change files and apply the plan gate again. The fix round SHALL stay the road for a finding of verify.

#### Scenario: A refine after a changed claim
- **WHEN** the owner starts `/idea-to-code:idea <change>` for a change with no committed tests, after the build named a claim whose mark changed
- **THEN** the grill holds an open question for that claim, read from the log of the run folder
- **AND** when the question is settled, the change files are rewritten and the plan gate applies again

#### Scenario: A refine after a design-flaw stop
- **WHEN** the build stopped on a design flaw after its first tests commit, and the owner starts `/idea-to-code:idea <change>`
- **THEN** the grill holds an open question for the flaw, read from the log of the run folder

### Requirement: A marked decision gets a second look before the write
When the log holds a decision that waits for a second look, the session SHALL look at each such decision before the write stage starts. A marked decision of the agent or of a rule, and a marked decision that the owner delegated, SHALL be kept with a `status` `kept` that holds one sentence why, or replaced.

#### Scenario: A choice of the agent is kept
- **WHEN** a product decision is replaced by another answer, and a choice of the agent that it opened still holds
- **THEN** the session keeps the choice with one sentence why, and asks the owner nothing for it

#### Scenario: A marked choice holds the write back
- **WHEN** the log of a run holds no open question and one decision that waits for a second look
- **THEN** the session writes no change file before it has kept or replaced that choice

### Requirement: A marked answer of the owner goes back to the owner
A marked answer of the owner SHALL go back to the owner as a question that replaces it, with the same options and the owner's earlier answer as the recommended choice. The session SHALL NOT keep an answer of the owner by itself.

#### Scenario: An answer of the owner goes back to the owner
- **WHEN** a product decision is replaced by another answer, and it had opened a question that the owner answered
- **THEN** the session asks that question again as a question that replaces it, with the owner's earlier answer as the recommended choice
- **AND** the write stage starts only when the owner has answered it

#### Scenario: The same answer ends the second look
- **WHEN** the owner gives the earlier answer again
- **THEN** no record below that answer waits for a second look because of it

### Requirement: The write stage prints the decisions file
After it has written the change folder, the write stage SHALL run `context-print decisions --out openspec/changes/<change>/decisions.md`. The plan commit SHALL hold `decisions.md`. A step that changes a decision after the plan SHALL print the file again and commit it with the change.

#### Scenario: The plan commit holds the decisions file
- **WHEN** the write stage has made the plan commit of a change
- **THEN** the commit holds `openspec/changes/<change>/decisions.md`, and `context-record check --change openspec/changes/<change>` exits 0

#### Scenario: An answer in the build changes the file
- **WHEN** an answer of the owner in the build replaces a decision of the plan
- **THEN** the commit that carries the changed decision carries `decisions.md` too, and the file holds the section `## Changed in the build`

### Requirement: Each entry of the grill names its parent and its level
The Idea phase SHALL name, in `opened_by`, for each question that it asks and each decision that it makes, the record whose answer opened it, or the idea when no record did. A record SHALL take the scope of the level that it is settled at: `product`, `architecture`, `program-design` or `slices`. The seam of a part SHALL take the scope `architecture`, and the cut SHALL take the scope `slices`. A seam record that a log holds from the converter SHALL keep its scope.

#### Scenario: A question that an answer opened
- **WHEN** an answer of the owner on a product decision opens a question of architecture
- **THEN** the session writes that question with the product decision as its parent and with the scope `architecture`

#### Scenario: An entry of the write stage names its parent
- **WHEN** the write stage asks an owner decision that is still open, or records an open choice as an assumption
- **THEN** the session writes the record with the record whose answer opened it in `opened_by`, or with the idea when no record did

#### Scenario: A seam has the scope of Architecture design
- **WHEN** the session settles the seam of a part of the work
- **THEN** the record of the seam holds the scope `architecture`, and the decisions file prints it under `## Architecture design`

#### Scenario: A seam entry from before
- **WHEN** a run resumes whose log holds a settled seam record with the scope `slices`
- **THEN** the session keeps that entry with its scope, and settles that seam no second time
