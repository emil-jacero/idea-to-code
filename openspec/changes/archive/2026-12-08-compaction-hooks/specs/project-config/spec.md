# Spec Delta

## MODIFIED Requirements

### Requirement: The parts block holds one switch per optional part
The `parts` block SHALL hold one switch, `on` or `off`, for each of these optional parts: the enhancement store, tracker issues, many repos in one workspace, releases from commit types, specs, side steps, the glossary with decision records, check scripts, and Plannotator. The two keys of the `gates` block SHALL be the switch of the owner gates. The `parts` block with each of these keys and the `gates` block with both of its keys SHALL be required.

#### Scenario: A switch is missing
- **WHEN** `i2c.yaml` holds no `parts.side_steps`
- **THEN** the check script fails and names the key

#### Scenario: The switch of Plannotator is missing
- **WHEN** `i2c.yaml` holds every other key of the `parts` block and no `parts.plannotator`
- **THEN** the check script fails and names `parts.plannotator`

## ADDED Requirements

### Requirement: The switch of the compaction hooks is optional
The `parts` block SHALL accept one more switch, `compaction_hooks`, `on` or `off`, for the compaction hooks. This key SHALL NOT be required: the check script SHALL pass on a file without it, and an absent key SHALL mean `on`.

#### Scenario: The switch of the compaction hooks is absent
- **WHEN** `i2c.yaml` holds each required key of the `parts` block and no `parts.compaction_hooks`
- **THEN** the check script passes

#### Scenario: The switch of the compaction hooks is stated
- **WHEN** `i2c.yaml` holds `parts.compaction_hooks: off`
- **THEN** the check script passes

#### Scenario: The switch of the compaction hooks holds another value
- **WHEN** `i2c.yaml` holds `parts.compaction_hooks: sometimes`
- **THEN** the check script fails and names `parts.compaction_hooks`
