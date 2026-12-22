## ADDED Requirements

### Requirement: The drafter of a slice summary is medium
The drafter of a slice summary SHALL have the size `medium`, because it writes a draft to a brief and judges no code. The table of sizes SHALL name it among the roles of the type Write to a plan.

#### Scenario: The drafter of a slice
- **WHEN** a build starts the drafter after the code commit of a slice
- **THEN** the drafter is started at the size `medium`

#### Scenario: The table names the drafter
- **WHEN** the row Write to a plan of the table of sizes is read
- **THEN** it names the drafter of a slice summary among its roles
