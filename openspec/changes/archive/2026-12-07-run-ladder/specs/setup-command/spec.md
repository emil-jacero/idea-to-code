# Spec Delta

## ADDED Requirements

### Requirement: Setup asks the default autonomy
Setup SHALL ask the default autonomy of the project as one of its questions, with the values `step`, `run` and `chief` and with `step` as the recommended option, and SHALL write the answer as `agents.autonomy`. The question SHALL say that `chief` needs Claude Code and Plannotator. Setup SHALL ask no question on the models of the sizes, and SHALL write no `agents.models` block. In a repo whose `i2c.yaml` passes the check script and holds no `agents` block, setup SHALL not stop for that block.

#### Scenario: The owner takes the default
- **WHEN** the owner answers the question on the autonomy with `step`
- **THEN** `i2c.yaml` holds `agents.autonomy: step` and no `agents.models`

#### Scenario: A repo from before the block
- **WHEN** the owner runs setup in a repo whose `i2c.yaml` passes the check script and holds no `agents` block
- **THEN** setup reports that the file is well formed, as it does today

### Requirement: Setup mends the old keys
In a repo whose `i2c.yaml` holds `parts.review_tool` or `parts.chief_of_staff`, setup SHALL write the new key by a fixed map, remove the old key, ask no question for it, and list each change. `parts.review_tool: plannotator` SHALL become `parts.plannotator: on`, and `none` SHALL become `off`. `parts.chief_of_staff: on` SHALL become `agents.autonomy: chief`, and `parts.chief_of_staff: off` SHALL be removed with no new key.

#### Scenario: An old file is mended
- **WHEN** setup runs in a repo whose `i2c.yaml` holds `parts.review_tool: none` and `parts.chief_of_staff: on`
- **THEN** `i2c.yaml` holds `parts.plannotator: off` and `agents.autonomy: chief`, and neither old key
- **AND** the last answer of setup lists both changes

### Requirement: Setup asks before it mends the workspace file
When the `i2c.yaml` of the folder that holds the main checkout holds `workspace.review_tool`, setup SHALL show the change to `workspace.plannotator` by the same map as the repo file, and SHALL ask the owner for a yes before it writes that file.

#### Scenario: An old key in the workspace file
- **WHEN** setup runs in a repo whose workspace file holds `workspace.review_tool: plannotator`
- **THEN** setup shows the line `workspace.plannotator: on`, and asks for a yes before it changes that file

## MODIFIED Requirements

### Requirement: Setup is no step of a run
Setup SHALL create no run folder and SHALL write no run event. It SHALL read its input from the text that the person typed after the command, and SHALL NOT depend on a harness filling in a placeholder. In a repo that is set up, setup SHALL show the values that the repo holds, and ask which choice to change.

#### Scenario: Setup runs a second time
- **WHEN** the owner runs setup in a repo whose `i2c.yaml` passes the check script
- **THEN** setup shows the values of the file and asks which choice to change
- **AND** it changes no key that the owner did not name

#### Scenario: Text after the command
- **WHEN** a person types `/idea-to-code:setup plannotator` in either harness
- **THEN** setup goes to the choice of the switch of Plannotator
