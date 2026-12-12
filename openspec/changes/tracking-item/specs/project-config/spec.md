## RENAMED Requirements

- FROM: `### Requirement: The block workspace names the OpenSpec store`
- TO: `### Requirement: The block workspace names the OpenSpec store and the tracker`

## MODIFIED Requirements

### Requirement: The block workspace names the OpenSpec store and the tracker
The block `workspace` SHALL hold two optional keys: `openspec_store`, the id of the OpenSpec store of the workspace, as text, and `tracker`, which holds `kind` and `place` as `repo.tracker` does. A present key SHALL name its place, and an absent key SHALL mean that the workspace has none. The block SHALL hold no other key. The check script SHALL fail and name a value of another kind and any other key.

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

#### Scenario: A workspace with a tracker
- **WHEN** a workspace file holds `workspace.tracker` with `kind: issues` and `place: example-org/.github`
- **THEN** the check script passes on it

#### Scenario: A workspace tracker of another kind
- **WHEN** a workspace file holds `workspace.tracker.kind: files`
- **THEN** the check script fails, and names `workspace.tracker.kind` and the value `issues`

#### Scenario: A workspace tracker with no place
- **WHEN** a workspace file holds `workspace.tracker.kind: issues` and no `workspace.tracker.place`
- **THEN** the check script fails and names `workspace.tracker.place`

### Requirement: A key that names a place or a command is the switch of its part
Where a key names a file, a folder, a command or a store, the key SHALL be the switch of its part: a present key means that the repo has the part, and an absent key means that it has none. This holds for `repo.glossary`, `repo.adr_folder`, `repo.openspec_store`, `repo.tracker`, `workspace.tracker`, `repo.commands.slice_check`, `repo.commands.test_check` and `repo.rules.release.releases`. The file SHALL hold no second key that turns such a part on or off.

#### Scenario: The repo names no store
- **WHEN** `i2c.yaml` holds no `repo.openspec_store` and the grill of the Idea phase reaches its track question
- **THEN** the grill asks no track question for a store

#### Scenario: The repo names a store
- **WHEN** `i2c.yaml` holds `repo.openspec_store` with an id, and the grill of the Idea phase reaches its track question
- **THEN** the grill asks one track question for the store, and names the store by that id

#### Scenario: The repo names a tracker
- **WHEN** `i2c.yaml` holds `repo.tracker`, and the grill of the Idea phase reaches its track question
- **THEN** the grill asks whether the work is part of an open tracking item in that place, and offers no new item

#### Scenario: A check script is named
- **WHEN** `i2c.yaml` holds `repo.commands.slice_check` with a command
- **THEN** the build runs that command where a slice is checked

#### Scenario: No check script is named
- **WHEN** `i2c.yaml` holds no `repo.commands.slice_check`
- **THEN** no skill runs a slice check script, and the session checks the slice by hand

#### Scenario: No rule on releases from commit types
- **WHEN** `i2c.yaml` holds no `repo.rules.release.releases`
- **THEN** the commit skill takes the type from the kind of the edit
