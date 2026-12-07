# question-ledger delta

## MODIFIED Requirements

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

### Requirement: Propose reads the decisions from the ledger in any session
Propose SHALL take the record of decisions from the ledger file, in the session of the explore or in another one. With no name in its input and none in the conversation, it SHALL use the only run folder that holds a ledger. With several such run folders it SHALL ask the owner which one.

#### Scenario: Propose in a new session
- **WHEN** the owner starts propose with the name of a run in a session that held no explore
- **THEN** propose reads `<run folder>/questions.yaml` and writes the change from its settled entries

#### Scenario: Several runs wait for propose
- **WHEN** propose starts with no name, and two run folders hold a ledger
- **THEN** propose asks the owner one question that lists both runs
