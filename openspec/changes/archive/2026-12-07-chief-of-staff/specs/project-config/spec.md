# project-config delta

## MODIFIED Requirements

### Requirement: Each optional part has a switch
The `parts` block SHALL hold one switch, `on` or `off`, for each of these optional parts: the enhancement store, tracker issues, many repos in one workspace, releases from commit types, specs, side steps, the glossary with decision records, check scripts, and the chief of staff. The two keys of the `gates` block SHALL be the switch of the owner gates. The `parts` block with each of its keys and the `gates` block with both of its keys SHALL be required.

#### Scenario: A switch is missing
- **WHEN** `i2c.yaml` holds no `parts.side_steps`
- **THEN** the check script fails and names the key

#### Scenario: The switch of the chief of staff is missing
- **WHEN** `i2c.yaml` holds every other key of the `parts` block and no `parts.chief_of_staff`
- **THEN** the check script fails and names `parts.chief_of_staff`

#### Scenario: The switch of the chief of staff has a value
- **WHEN** `i2c.yaml` holds `parts.chief_of_staff: on`, or `parts.chief_of_staff: off`
- **THEN** the check script passes

#### Scenario: Setup mends a file from before the switch
- **WHEN** setup runs in a repo whose `i2c.yaml` holds no `parts.chief_of_staff`
- **THEN** setup asks the owner for that one switch and writes it
- **AND** the check script passes after the write
