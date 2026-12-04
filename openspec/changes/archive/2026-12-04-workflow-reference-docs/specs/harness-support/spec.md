# Spec Delta

## MODIFIED Requirements

### Requirement: Setup docs cover each harness
`README.md` and `docs/reference/setup.md` SHALL describe the install, the repo setup and the update of the plugin for each supported harness. Where a step differs between harnesses, the docs SHALL name the step for each one.

#### Scenario: A person on agy follows the README
- **WHEN** a person who uses only `agy` follows the README from a fresh clone of a repo
- **THEN** they reach a working `/idea-to-code:explore` without a Claude Code step
