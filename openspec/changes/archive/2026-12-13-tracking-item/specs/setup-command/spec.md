## ADDED Requirements

### Requirement: Setup recommends the tracker of the workspace in a repo below
In a repo whose workspace file names `workspace.tracker`, the question of setup on the tracker of the repo SHALL recommend the place of that tracker. Setup SHALL write the answer into the repo's own file, as `repo.tracker` with `kind: issues`, so that a lone clone knows its tracker.

#### Scenario: A repo below a workspace with a tracker
- **WHEN** the owner runs setup in a repo below a workspace file whose `workspace.tracker.place` is `example-org/.github`
- **THEN** the question on the tracker recommends `example-org/.github`, and on that answer `i2c.yaml` of the repo holds `repo.tracker` with `kind: issues` and `place: example-org/.github`

## RENAMED Requirements

- FROM: `### Requirement: Setup asks three choices in a workspace`
- TO: `### Requirement: Setup asks four choices in a workspace`

## MODIFIED Requirements

### Requirement: Setup asks four choices in a workspace
In a workspace, setup SHALL ask four choices, one question each: the Plannotator switch, the autonomy, the OpenSpec store, which offers none and recommends a child folder that is an OpenSpec store when it finds one, and the tracker, the repo of its issues on the git host, which offers none and recommends the place that the `repo.tracker` of the child repos names when they all name one place. The answer none SHALL write no key. It SHALL ask no choice of a repo.

#### Scenario: The questions of a workspace
- **WHEN** the owner runs setup in a workspace
- **THEN** setup asks the four questions, and no question on a gate, a command, a rule or a place of a repo

#### Scenario: A workspace with a tracker
- **WHEN** the owner sets up a workspace and names the tracker `example-org/.github`
- **THEN** `i2c.yaml` holds `workspace.tracker` with `kind: issues` and `place: example-org/.github`, and the check script passes on it

#### Scenario: The child repos name one tracker
- **WHEN** the owner sets up a workspace whose two child repos each hold `repo.tracker.place: example-org/.github`
- **THEN** the question on the tracker recommends `example-org/.github`

#### Scenario: No tracker
- **WHEN** the owner answers none to the question on the tracker
- **THEN** `i2c.yaml` of the workspace holds no `workspace.tracker`

### Requirement: Setup writes the current version
Setup SHALL write `version` with the current version as the first line of each `i2c.yaml` that it creates. The conversion of the old places SHALL do the same.

#### Scenario: A fresh repo
- **WHEN** setup writes the first `i2c.yaml` of a repo
- **THEN** the first line of the file is the line of the current version, `version: 6`
