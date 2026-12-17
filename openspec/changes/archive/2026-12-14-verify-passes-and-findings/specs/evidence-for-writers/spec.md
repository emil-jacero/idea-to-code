## MODIFIED Requirements

### Requirement: The other sub-agents get no evidence
The prompt of the code review, the brief of the docs writer, the brief of the mechanical sub-agent of verify and the brief of each reader of verify SHALL name no evidence file and no evidence folder.

#### Scenario: The code review of a change with evidence
- **WHEN** verify starts the code review of a change whose folder holds evidence
- **THEN** the prompt of the code review names no path under `evidence/`

#### Scenario: The docs writer and the verify sub-agent
- **WHEN** the build starts the docs writer, and the session starts the mechanical sub-agent and the readers of verify
- **THEN** no brief names a path under `evidence/`
