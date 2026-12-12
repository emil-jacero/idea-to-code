## ADDED Requirements

### Requirement: The block workspace names the OpenSpec store
The block `workspace` SHALL hold one optional key, `openspec_store`: the id of the OpenSpec store of the enhancements of the workspace, as text. A present key SHALL name the store, and an absent key SHALL mean that the workspace has none. The block SHALL hold no other key: no glossary, no decision folder and no key of a repo. The check script SHALL fail and name a value of another kind and any other key.

#### Scenario: A workspace with a store
- **WHEN** a workspace file holds `workspace.openspec_store: platform-enhancements`
- **THEN** the check script passes on it

#### Scenario: A workspace with no store
- **WHEN** a workspace file holds `workspace: {}`
- **THEN** the check script passes on it

#### Scenario: A glossary in the workspace block
- **WHEN** a workspace file holds `workspace.glossary: "GLOSSARY.md"`
- **THEN** the check script fails and names `workspace.glossary`

#### Scenario: A store that is no text
- **WHEN** a workspace file holds `workspace.openspec_store: [a, b]`
- **THEN** the check script fails, and names the key and that it accepts text

### Requirement: A cross-repo decision below a workspace names the store of the workspace
In a repo whose workspace file names `workspace.openspec_store`, and whose `i2c.yaml` holds no `repo.rules.decision_records.cross_repo_decisions`, the domain-modeling skill SHALL name a decision that binds several repos to the owner as an open next step to record in that store, by its id. It SHALL write nothing into the store and nothing into the workspace. A repo's own rule on cross-repo decisions SHALL win. With no workspace file, or no store in it, the default of the skill SHALL stay.

#### Scenario: The store is the default
- **WHEN** the owner settles a decision that binds two repos, in a repo with no rule on cross-repo decisions, below a workspace file that names the store `platform-enhancements`
- **THEN** the skill names the decision as an open next step for the store `platform-enhancements`, and writes no file

#### Scenario: The repo's own rule wins
- **WHEN** the repo's `i2c.yaml` holds a rule on cross-repo decisions that names a tracking issue
- **THEN** the skill follows that rule and does not name the store of the workspace

#### Scenario: A lone clone
- **WHEN** the repo has no workspace file above it
- **THEN** the skill follows its default for a decision that binds several repos

## MODIFIED Requirements

### Requirement: The check script checks the workspace file
When the check script runs on a repo, it SHALL also check the workspace file, and SHALL name that file in each finding on it. The block `workspace` SHALL hold only the keys that the requirement on the block `workspace` names, and a workspace file SHALL hold no key of a repo. On a pass, the check script SHALL print one line for each key of `global` that the workspace file states, with the key, its value and the file.

#### Scenario: Another key in the block
- **WHEN** a `workspace` block holds a `gates` key
- **THEN** the check script fails and names the key

#### Scenario: The keys that win are named
- **WHEN** the check script runs on a repo below a workspace file that holds `global.autonomy: run`
- **THEN** it passes, and prints one line that names `global.autonomy`, the value `run` and the workspace file

#### Scenario: A workspace file from before the version
- **WHEN** the file above the main checkout holds `workspace.plannotator: on` and no `version`
- **THEN** the check script fails, names that file and names `/idea-to-code:setup`
