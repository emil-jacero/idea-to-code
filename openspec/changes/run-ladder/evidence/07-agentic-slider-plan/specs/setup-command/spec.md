# Spec Delta

## ADDED Requirements

### Requirement: Setup asks the default autonomy
Setup SHALL ask the default autonomy of the project as one of its questions, with `step` as the recommended option, and SHALL write the answer as `agents.autonomy`. Setup SHALL ask no question on the models of the sizes, and SHALL write no `agents.models` block. In a repo whose `i2c.yaml` passes the check script and holds no `agents` block, setup SHALL not stop for that block.

#### Scenario: The owner takes the default
- **WHEN** the owner answers the question on the autonomy with `step`
- **THEN** `i2c.yaml` holds `agents.autonomy: step` and no `agents.models`

#### Scenario: A repo from before the block
- **WHEN** the owner runs setup in a repo whose `i2c.yaml` passes the check script and holds no `agents` block
- **THEN** setup reports that the file is well formed, as it does today
