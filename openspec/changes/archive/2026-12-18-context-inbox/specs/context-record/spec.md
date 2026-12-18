## ADDED Requirements

### Requirement: add writes a whole-number option as a number
`context-record add` SHALL write the value of an option whose field has the type `integer` as a number, and SHALL refuse with exit 1 a value that is not a whole number.

#### Scenario: A size is written as a number
- **WHEN** `context-record add artifact --kind attachment --location a.md --normalized a.md --size 2048` runs
- **THEN** the exit code is 0, and the record holds `size` as the number 2048

#### Scenario: A size that is not a whole number is refused
- **WHEN** `context-record add artifact --kind attachment --location a.md --normalized a.md --size big` runs
- **THEN** the exit code is 1, and standard error names the field `size`
