# Spec Delta

## ADDED Requirements

### Requirement: The check script warns of an unused OpenSpec skill
When the repo holds the folder of one of the seven OpenSpec skills that setup deletes, the check script SHALL print a warning that names each such folder and `/idea-to-code:setup`, and SHALL still exit 0 when the config file passes.

#### Scenario: An update brought apply back
- **WHEN** `.claude/skills/openspec-apply-change` exists and `i2c.yaml` is valid
- **THEN** the check script prints a warning that names that folder and `/idea-to-code:setup`
- **AND** it exits 0
