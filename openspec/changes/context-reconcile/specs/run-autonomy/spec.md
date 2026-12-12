## REMOVED Requirements

### Requirement: The ledger tool writes and prints the value of a run
**Reason**: The ledger tool is removed, and the value of a run is an `event` of the log.
**Migration**: See the requirement `The autonomy rule reads and writes the value through the context commands` below.

## ADDED Requirements

### Requirement: The autonomy rule reads and writes the value through the context commands
The text of the autonomy rule SHALL read the value of a run with `context-print autonomy`, and SHALL write a value with `context-record add event --kind autonomy`. It SHALL name no `autonomy show` and no `autonomy set` of the old tool.

#### Scenario: The value is read
- **WHEN** the text of `skills/grilling/AUTONOMY.md` is read
- **THEN** it runs `context-print autonomy` before the first answer of each step

#### Scenario: The value is set
- **WHEN** the same text is read for the case that the owner sets the value
- **THEN** it writes an `event` of the kind `autonomy` with the value `step` or `run`
