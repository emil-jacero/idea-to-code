## ADDED Requirements

### Requirement: A run of the workspace writes a tracking item when the workspace names a tracker
When the workspace file names `workspace.tracker`, a run of the workspace SHALL show the owner the list of repos in merge order, and SHALL write one tracking item in the place of the tracker only after the owner approves that list. Each idea line that the run ends with SHALL then end with `Part of <item URL>`. With no `workspace.tracker`, the run SHALL write no item and SHALL end as before, with the idea lines in the thread.

#### Scenario: A workspace with a tracker
- **WHEN** a run of the workspace ends in a workspace whose file names `workspace.tracker`, and the owner approves the list of repos
- **THEN** the session writes one tracking item in the place of the tracker, and each idea line ends with `Part of` and the link of the item

#### Scenario: No approval of the list
- **WHEN** the owner has not approved the list of repos
- **THEN** the session writes no tracking item

#### Scenario: A workspace with no tracker
- **WHEN** a run of the workspace ends in a workspace whose file names no `workspace.tracker`
- **THEN** the run ends with the idea lines in the thread and writes no item
