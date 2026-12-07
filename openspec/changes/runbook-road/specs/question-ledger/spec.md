## MODIFIED Requirements

### Requirement: Each entry holds a type
Each entry SHALL hold `type`. The value SHALL be `decision` for a question or a choice, or `finding` for a deviation, an issue or a problem that a runbook run found. No other type is built.

#### Scenario: A new entry
- **WHEN** a question or a choice is written
- **THEN** it holds `type: decision`

#### Scenario: A finding of a run
- **WHEN** a runbook run writes what went wrong in a step
- **THEN** the entry holds `type: finding`
