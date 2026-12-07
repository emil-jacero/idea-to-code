# question-ledger Specification

## Purpose

Defines where the question ledger of a run lives and which checked facts it holds, so that explore and propose can go on in a new session from the file alone.

## Requirements

### Requirement: The ledger starts in the run folder
The ledger of a run SHALL start at `.i2c/runs/<name>/questions.yaml`, with its hash file `questions.yaml.sha256` beside it. Propose SHALL move both into the change folder, as `questions.yaml` and `questions.yaml.sha256`, before it checks the change folder.

#### Scenario: The first question of explore
- **WHEN** explore puts its first question to the owner
- **THEN** `.i2c/runs/<name>/questions.yaml` holds the entry of that question, written before the question was shown

#### Scenario: Propose moves the ledger
- **WHEN** propose has written the change folder
- **THEN** `openspec/changes/<change>/questions.yaml` holds every entry of the ledger, and `questions.yaml.sha256` stands beside it
- **AND** the run folder holds no `questions.yaml`

#### Scenario: No skill names the old path
- **WHEN** the tree check runs on the plugin
- **THEN** no file under `skills/` holds the string `openspec/explore/`

### Requirement: The ledger holds the checked claims
The ledger SHALL hold a list `claims`. Each claim SHALL hold its text, its mark (`true`, `false` or `open`), its source, and the commit that the checkout was at when the claim was read. Explore SHALL write each claim of its `Checked claims:` list there before the first question, and each later fact that the design rests on when it is looked up.

#### Scenario: A claim checked in the code
- **WHEN** explore checks a claim in a file of the repo
- **THEN** the ledger holds the claim with its mark, the file and the line as its source, and the commit of the checkout

#### Scenario: A claim settled by a side step
- **WHEN** a side step settles a claim
- **THEN** the source of the claim is the folder of that side step

### Requirement: An entry names the folder of its side step
An entry that a side step settled SHALL hold the path of the folder of that side step, relative to the folder that holds the ledger.

#### Scenario: The path holds after the move
- **WHEN** propose has moved the ledger and the evidence into the change folder
- **THEN** the path in the entry resolves from the change folder to the folder of the side step

### Requirement: Propose reads the decisions from the ledger in any session
Propose SHALL take the record of decisions from the ledger file, in the session of the explore or in another one. With no name in its input and none in the conversation, it SHALL use the only run folder that holds a ledger. With several such run folders it SHALL ask the owner which one.

#### Scenario: Propose in a new session
- **WHEN** the owner starts propose with the name of a run in a session that held no explore
- **THEN** propose reads `<run folder>/questions.yaml` and writes the change from its settled entries

#### Scenario: Several runs wait for propose
- **WHEN** propose starts with no name, and two run folders hold a ledger
- **THEN** propose asks the owner one question that lists both runs

### Requirement: A claim whose source changed is looked up again
Before propose writes anything, and when explore resumes a run, the ledger tool SHALL check each claim: each claim whose source file differs between the commit of the claim and the checkout, or that git does not track, SHALL be looked up again, and its mark and its commit SHALL be updated through the tool. A claim whose mark changed SHALL stop propose before it writes.

#### Scenario: The source did not change
- **WHEN** the source file of a claim is the same at the commit of the claim and in the checkout
- **THEN** propose takes the mark as the ledger holds it

#### Scenario: The source changed and the claim holds
- **WHEN** the source file changed, and the new lookup gives the same mark
- **THEN** the claim holds the commit of the checkout, and propose goes on

#### Scenario: The mark changed
- **WHEN** the new lookup gives another mark than the ledger held
- **THEN** propose writes no change file
- **AND** it names the claim and `/idea-to-code:explore <name>` to the owner

### Requirement: Explore on an existing run asks before it goes on
When explore starts on a name whose run folder exists, it SHALL ask the owner one question: resume that run, or take a new name.

#### Scenario: The owner resumes
- **WHEN** the owner answers to resume
- **THEN** explore goes on from the ledger with the entries of the status `open`
- **AND** it asks no question again whose entry is settled

#### Scenario: The owner takes a new name
- **WHEN** the owner answers with a new name
- **THEN** explore creates a run folder of the new name, and changes no file of the existing run folder

### Requirement: Only the ledger tool writes the ledger
A step command and the skills it loads SHALL write `questions.yaml` only through the ledger tool of the plugin. They SHALL NOT write a ledger entry, a claim or a mark with a shell heredoc, a script of their own or an edit tool. The form of the entries stays in the grilling skill as the reference of the form.

#### Scenario: Explore asks a question
- **WHEN** explore puts a question to the owner
- **THEN** the entry stands in the ledger from a run of `ledger.py ask`, written before the question was shown

#### Scenario: A hand edit
- **WHEN** a person or an agent changes the ledger with an editor
- **THEN** `ledger.py check` fails on the next run

### Requirement: Each question holds both predictions
An entry of the kind `question` SHALL hold a predicted answer and a predicted outcome, written before the answer. The predicted outcome MAY be `none`. An entry of the phase `build` or `verify` that replaces another entry MAY hold neither.

#### Scenario: A question with no prediction
- **WHEN** an agent tries to write a question with no predicted answer
- **THEN** the tool refuses and the ledger holds no entry for it

### Requirement: Each owner answer holds its why
The answer of an entry settled by the owner SHALL hold a why, in the words of the owner. When the owner picked the recommended option with no note, the why SHALL be the reason of the recommendation, marked as taken from it. An owner answer with no why SHALL NOT be recorded.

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

### Requirement: Change files are in plain English
Propose SHALL run `ledger lint` on the change folder in its check step, and SHALL correct each hit. The change files SHALL NOT name a ledger id, an option letter or a step number. Each decision in `design.md` SHALL stand under a title, with a plain explanation of what it is, why, and what was not chosen. The record of explore for the owner SHALL name no ledger id.

#### Scenario: A ledger id in the design
- **WHEN** propose checks a change folder whose `design.md` names a ledger id
- **THEN** `ledger lint` fails, and propose corrects the text before it goes on

#### Scenario: Explore ends
- **WHEN** explore writes its record for the owner
- **THEN** the record describes each decision in words and names no ledger id

### Requirement: A question holds its background, its pros and cons and its stakes
Each entry of the ledger that is a question put to the owner SHALL hold a background of one to three sentences, a pro and a con for each option, and, when the question stops the run or holds up work, its stakes and what it stops or holds up. A question block in the Inbox and a question in the chat SHALL be built from these fields. An entry written before these fields existed SHALL stay valid.

#### Scenario: A question with its background
- **WHEN** explore puts a question with two options to the owner
- **THEN** the entry holds the background, and a pro and a con for each of the two options, written before the question was shown

#### Scenario: An entry from before the fields
- **WHEN** the check of the ledger runs on a ledger whose settled entries hold no background
- **THEN** the check passes
