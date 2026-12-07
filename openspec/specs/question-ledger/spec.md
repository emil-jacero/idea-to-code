# question-ledger Specification

## Purpose

Defines where the question ledger of a run lives and which checked facts it holds, so that explore and propose can go on in a new session from the file alone.

## Requirements

### Requirement: The ledger starts in the run folder
The ledger of a run SHALL start at `<run folder>/questions.yaml`, with its hash file `questions.yaml.sha256` beside it. Propose SHALL move both into the change folder, as `questions.yaml` and `questions.yaml.sha256`, before it checks the change folder.

#### Scenario: The first question of explore
- **WHEN** explore puts its first question to the owner
- **THEN** `<run folder>/questions.yaml` holds the entry of that question, written before the question was shown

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
Before propose writes anything, and when explore resumes a run, each claim whose source file differs between the commit of the claim and the checkout SHALL be looked up again, and its mark and its commit SHALL be updated. A claim whose mark changed SHALL stop propose before it writes.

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
