# question-ledger Specification

## Purpose

Defines where the question ledger of a run lives and which checked facts it holds, so that explore and propose can go on in a new session from the file alone.

## Requirements

### Requirement: The ledger holds the checked claims
The ledger SHALL hold a list `claims`. Each claim SHALL hold its text, its mark (`true`, `false` or `open`), its source, and the commit that the checkout was at when the claim was read. The Idea phase SHALL write each claim of its `Checked claims:` list there before the first question, and each later fact that the design rests on when it is looked up. It SHALL write each line of its `Unknowns:` list there as an `open` claim, worded as a guess, before the lookup.

#### Scenario: A claim checked in the code
- **WHEN** the Idea phase checks a claim in a file of the repo
- **THEN** the ledger holds the claim with its mark, the file and the line as its source, and the commit of the checkout

#### Scenario: A claim settled by a side step
- **WHEN** a side step settles a claim
- **THEN** the source of the claim is the folder of that side step

#### Scenario: An unknown before its lookup
- **WHEN** the Idea phase writes a line of its `Unknowns:` list
- **THEN** the ledger holds that line as a claim with the mark `open` before any lookup of it
- **AND** after the lookup the same claim holds the mark `true` or `false` and its source

### Requirement: An entry names the folder of its side step
An entry that a side step settled SHALL hold the path of the folder of that side step, relative to the folder that holds the ledger.

#### Scenario: The path holds after the move
- **WHEN** the write stage has moved the ledger and the evidence into the change folder
- **THEN** the path in the entry resolves from the change folder to the folder of the side step

### Requirement: A claim whose source changed is looked up again
Before the write stage writes anything, when the Idea phase resumes a run, and before the build writes its first slice, the ledger tool SHALL check each claim. A claim whose source file differs between the commit of the claim and the checkout, or that git does not track, SHALL be looked up again through the tool. A claim whose mark changed SHALL NOT stop the step. In the Idea phase it SHALL open one grill entry in the same session. In the build it SHALL send the change to a refine.

#### Scenario: The source did not change
- **WHEN** the source file of a claim is the same at the commit of the claim and in the checkout
- **THEN** the write stage takes the mark as the ledger holds it

#### Scenario: The source changed and the claim holds
- **WHEN** the source file changed, and the new lookup gives the same mark
- **THEN** the claim holds the commit of the checkout, and the step goes on

#### Scenario: The mark changed
- **WHEN** the new lookup gives another mark than the ledger held, in the Idea phase
- **THEN** the grill of the same session holds one new open entry for that claim
- **AND** the session does not stop, and the write stage waits until that entry is settled

### Requirement: Each question holds both predictions
An entry of the kind `question` SHALL hold a predicted answer and a predicted outcome, written before the answer. The predicted outcome MAY be `none`. An entry of the phase `build` or `verify` that replaces another entry MAY hold neither.

#### Scenario: A question with no prediction
- **WHEN** an agent tries to write a question with no predicted answer
- **THEN** the tool refuses and the ledger holds no entry for it

### Requirement: Each owner answer holds its why
The answer of an entry settled by the owner SHALL hold a why, in the words of the owner. When the owner picked the recommended option with no note, the why SHALL be the reason of the recommendation, marked as taken from it. An owner answer with no why SHALL NOT be recorded. A multi-choice card is the exception: its answer holds the boxes that the owner ticked, and the note of the owner as its why when the owner wrote one.

#### Scenario: The owner explains the pick
- **WHEN** the owner answers a question and gives a reason
- **THEN** the answer of the entry holds that reason as its why

#### Scenario: The owner picks another option and gives no reason
- **WHEN** the owner picks an option that is not the recommended one and gives no reason
- **THEN** the agent asks for the why before it records the answer

### Requirement: Each entry holds a type
Each entry SHALL hold `type`. The value SHALL be `decision`: no other type is built.

#### Scenario: A new entry
- **WHEN** an entry is written
- **THEN** it holds `type: decision`

### Requirement: A question holds its background, its pros and cons and its stakes
Each entry of the ledger that is a question put to the owner SHALL hold a background of one to three sentences, a pro and a con for each option (on a multi-choice card: the detail of a box), and, when the question stops the run or holds up work, its stakes and what it stops or holds up. A question block in the Inbox and a question in the chat SHALL be built from these fields. An entry written before these fields existed SHALL stay valid.

#### Scenario: A question with its background
- **WHEN** the Idea phase puts a question with two options to the owner
- **THEN** the entry holds the background, and a pro and a con for each of the two options, written before the question was shown

#### Scenario: An entry from before the fields
- **WHEN** the check of the ledger runs on a ledger whose settled entries hold no background
- **THEN** the check passes

### Requirement: The write stage reads the decisions from the ledger in any session
The write stage of the Idea phase SHALL take the record of decisions from the ledger file, in the session of the grill or in another one. With no name in its input and none in the conversation, it SHALL use the only run folder that holds a ledger. With several such run folders it SHALL ask the owner which one.

#### Scenario: The write stage in a new session
- **WHEN** the owner starts the Idea phase with the name of a run whose grill ended in another session
- **THEN** the write stage reads `<run folder>/questions.yaml` and writes the change from its settled entries

#### Scenario: Several runs wait for the write stage
- **WHEN** the Idea phase starts with no name, and two run folders hold a ledger
- **THEN** it asks the owner one question that lists both runs

### Requirement: The write stage starts only when no entry is open
The write stage SHALL run `ledger.py settled --run <run folder>` first. It SHALL write nothing when the command exits 1, and it SHALL go back to the grill for each entry the command lists. No stop SHALL stand between the grill and the write stage: the plan gate is the only stop after the grill.

#### Scenario: An open entry holds the write stage back
- **WHEN** the grill has ended its questions and `settled` exits 1 and lists one open entry
- **THEN** the write stage writes no file of the change, and the grill goes on with that entry

#### Scenario: All entries are settled
- **WHEN** `settled` exits 0
- **THEN** the write stage writes the change with no question to the owner between the grill and the write

### Requirement: The idea command on an existing run asks before it goes on
When the Idea phase starts on a name whose run folder exists, it SHALL ask the owner one question: resume that run, or take a new name.

#### Scenario: The owner resumes
- **WHEN** the owner answers to resume
- **THEN** the Idea phase goes on from the ledger with the entries of the status `open`
- **AND** it asks no question again whose entry is settled

#### Scenario: The owner takes a new name
- **WHEN** the owner answers with a new name
- **THEN** the Idea phase creates a run folder of the new name, and changes no file of the existing run folder

### Requirement: The build checks the claims of the change before its first slice
Before its first slice, the build SHALL run the claims check on the ledger in the change folder. A claim whose mark changed SHALL send the change to a refine: the build SHALL write no test, and SHALL name the claim and `/idea-to-code:idea <change>` to the owner.

#### Scenario: No claim changed
- **WHEN** the build starts and no source file of a claim differs from the commit of the claim
- **THEN** the build goes on to its first slice

#### Scenario: A claim holds after a new lookup
- **WHEN** a source file changed, and the new lookup gives the same mark
- **THEN** the claim holds the commit of the checkout, and the build goes on to its first slice

#### Scenario: A mark changed before the first slice
- **WHEN** the new lookup of a claim gives another mark than the ledger held
- **THEN** the build writes no test
- **AND** it names the claim and `/idea-to-code:idea <change>` to the owner

### Requirement: The change files and the record of the idea are in plain English
The write stage SHALL run `ledger lint` on the change folder in its check step, and SHALL correct each hit. The change files SHALL NOT name a ledger id, an option letter or a step number. Each decision of the change SHALL stand in `decisions.md`, which the ledger tool prints from the ledger, with what was decided, why, and what was not chosen. The record of the idea for the owner SHALL name no ledger id.

#### Scenario: A ledger id in the design
- **WHEN** the write stage checks a change folder whose `design.md` names a ledger id
- **THEN** `ledger lint` fails, and the write stage corrects the text before it goes on

#### Scenario: The Idea phase ends
- **WHEN** the Idea phase writes its record for the owner
- **THEN** the record describes each decision in words and names no ledger id

### Requirement: Only the ledger tool writes the ledger of a run
A step command and the skills it loads SHALL write `questions.yaml` only through the ledger tool of the plugin. They SHALL NOT write a ledger entry, a claim or a mark with a shell heredoc, a script of their own or an edit tool. The form of the entries stays in the grilling skill as the reference of the form.

#### Scenario: The grill asks a question
- **WHEN** the Idea phase puts a question to the owner
- **THEN** the entry stands in the ledger from a run of `ledger.py ask`, written before the question was shown

#### Scenario: A hand edit
- **WHEN** a person or an agent changes the ledger with an editor
- **THEN** `ledger.py check` fails on the next run

### Requirement: The write stage adds a claim for each modified requirement
The write stage SHALL add one claim for each requirement that the change MODIFIES, with the spec file of that requirement as its source, so that a later check sees when another change rewrote the requirement.

#### Scenario: A claim for a modified requirement
- **WHEN** the write stage writes a change that MODIFIES two requirements of `openspec/specs/run-folder/spec.md`
- **THEN** the ledger holds one claim for each of the two requirements, and the source of each is `openspec/specs/run-folder/spec.md`

### Requirement: The idea command refines a written or part-built change
`/idea-to-code:idea <change>` on a written change SHALL refine it, also after tests of the change are committed. It SHALL read the ledger in the change folder, reopen the grill for what changed, rewrite the change files and apply the plan gate again. The fix round SHALL stay the road for a finding of verify.

#### Scenario: A refine after a changed claim
- **WHEN** the owner starts `/idea-to-code:idea <change>` for a change with no committed tests, after the build named a claim whose mark changed
- **THEN** the grill holds an open entry for that claim, read from the ledger in the change folder
- **AND** when the entry is settled, the change files are rewritten and the plan gate applies again

#### Scenario: A refine after a design-flaw stop
- **WHEN** the build stopped on a design flaw after its first tests commit, and the owner starts `/idea-to-code:idea <change>`
- **THEN** the grill holds an open entry for the flaw, read from the ledger in the change folder

### Requirement: A marked decision gets a second look before the write
When the ledger holds a settled entry that waits for a second look, the session SHALL look at each such entry before the write stage starts. A marked choice of the agent or of a rule, and a marked choice that the owner delegated, SHALL be kept with one sentence why, or replaced.

#### Scenario: A choice of the agent is kept
- **WHEN** a product decision is replaced by another answer, and a choice of the agent that it opened still holds
- **THEN** the session keeps the choice with one sentence why, and asks the owner nothing for it

#### Scenario: A marked choice holds the write back
- **WHEN** the ledger of a run holds no open entry and one choice that waits for a second look
- **THEN** the session writes no change file before it has kept or replaced that choice

### Requirement: A marked answer of the owner goes back to the owner
A marked answer of the owner SHALL go back to the owner as a question that replaces it, with the same options and the owner's earlier answer as the recommended choice. The session SHALL NOT keep an answer of the owner by itself.

#### Scenario: An answer of the owner goes back to the owner
- **WHEN** a product decision is replaced by another answer, and it had opened a question that the owner answered
- **THEN** the session asks that question again as an entry that replaces it, with the owner's earlier answer as the recommended choice
- **AND** the write stage starts only when the owner has answered it

#### Scenario: The same answer ends the second look
- **WHEN** the owner gives the earlier answer again
- **THEN** no entry below that answer waits for a second look because of it

### Requirement: The write stage prints the decisions file
After it has moved the ledger into the change folder, the write stage SHALL run the `decisions` command of the ledger tool on the change folder. The plan commit SHALL hold `decisions.md`. A step that writes the ledger of a change folder after the plan SHALL commit `decisions.md` with the ledger.

#### Scenario: The plan commit holds the decisions file
- **WHEN** the write stage has made the plan commit of a change
- **THEN** the commit holds `openspec/changes/<change>/decisions.md`, and `ledger.py check` on the change folder exits 0

#### Scenario: An answer in the build changes the file
- **WHEN** an answer of the owner in the build replaces a decision of the plan
- **THEN** the commit that carries the ledger carries `decisions.md` too, and the file holds the section `## Changed in the build`

### Requirement: The design file holds no decision of its own
`design.md` SHALL hold one line under its `## Decisions` heading that names `decisions.md`, and no decision of its own.

#### Scenario: The design names the decisions file
- **WHEN** the write stage has written the change folder of a change with a design
- **THEN** the `## Decisions` section of `design.md` holds one line that names `decisions.md`, and no `###` title of a decision

### Requirement: Each entry of the grill names its parent and its level
The Idea phase SHALL name, for each question that it asks and each choice that it makes, the entry whose answer opened it, or the idea when no entry did. An entry SHALL take the scope of the level that it is settled at: `product`, `architecture`, `program-design` or `slices`. The seam of a part SHALL take the scope `architecture`, and the cut SHALL take the scope `slices`. A seam entry that a ledger holds from before SHALL keep its scope.

#### Scenario: A question that an answer opened
- **WHEN** an answer of the owner on a product decision opens a question of architecture
- **THEN** the session writes that question with the product decision as its parent and with the scope `architecture`

#### Scenario: An entry of the write stage names its parent
- **WHEN** the write stage asks an owner decision that is still open, or records an open choice as an assumption
- **THEN** the session writes the entry with the entry whose answer opened it as its parent, or with the idea when no entry did

#### Scenario: A seam has the scope of Architecture design
- **WHEN** the session settles the seam of a part of the work
- **THEN** the entry of the seam holds the scope `architecture`, and the decisions file prints it under `## Architecture design`

#### Scenario: A seam entry from before
- **WHEN** a run resumes whose ledger holds a settled seam entry with the scope `slices`
- **THEN** the session keeps that entry with its scope, and settles that seam no second time

### Requirement: The ledger of a run starts in the run folder of the grill
The ledger of a run SHALL start at `<run folder>/questions.yaml`, with its hash file `questions.yaml.sha256` beside it. The write stage of the Idea phase SHALL move both into the change folder, as `questions.yaml` and `questions.yaml.sha256`, before it checks the change folder.

#### Scenario: The first question of the grill
- **WHEN** the grill of the Idea phase puts its first question to the owner
- **THEN** `<run folder>/questions.yaml` holds the entry of that question, written before the question was shown

#### Scenario: The write stage moves the ledger
- **WHEN** the write stage has written the change folder
- **THEN** `openspec/changes/<change>/questions.yaml` holds every entry of the ledger, and `questions.yaml.sha256` stands beside it
- **AND** the run folder holds no `questions.yaml`
