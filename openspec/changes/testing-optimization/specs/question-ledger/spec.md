## REMOVED Requirements

### Requirement: The ledger starts in the run folder of the grill
**Reason**: The tree check no longer checks wording, so no check fails on the old path in a skill, and its scenario of a failing check no longer holds.
**Migration**: The rule is added again under the name "The ledger of a run starts in the run folder of the grill", with the two scenarios that hold and no tree check.

## ADDED Requirements

### Requirement: The ledger of a run starts in the run folder of the grill
The ledger of a run SHALL start at `<run folder>/questions.yaml`, with its hash file `questions.yaml.sha256` beside it. The write stage of the Idea phase SHALL move both into the change folder, as `questions.yaml` and `questions.yaml.sha256`, before it checks the change folder.

#### Scenario: The first question of the grill
- **WHEN** the grill of the Idea phase puts its first question to the owner
- **THEN** `<run folder>/questions.yaml` holds the entry of that question, written before the question was shown

#### Scenario: The write stage moves the ledger
- **WHEN** the write stage has written the change folder
- **THEN** `openspec/changes/<change>/questions.yaml` holds every entry of the ledger, and `questions.yaml.sha256` stands beside it
- **AND** the run folder holds no `questions.yaml`
