## ADDED Requirements

### Requirement: The suite holds no word test
No test file under `maintainer/` SHALL hold a test whose assertion searches the prose of a Markdown or text file. A test that runs code, or that parses a file that a tool reads (YAML, JSON, a workflow or a manifest), MAY stay. Verify's reader SHALL check this rule.

#### Scenario: A test that runs a script
- **WHEN** a test runs `skills/setup/migrate_config.py` on a fixture and asserts on its exit code and output
- **THEN** it stays in the suite

#### Scenario: A test that searches a skill
- **WHEN** a test reads `skills/build/SKILL.md` and asserts that a sentence is in it
- **THEN** verify's reader names the test as a fault of the change that added it
