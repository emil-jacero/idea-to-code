## MODIFIED Requirements

### Requirement: Verify finds a test that names no scenario and two tests that catch the same thing
Verify SHALL report as a finding each test that the change adds with no `Scenario:` line, each test that the change adds with no `Fails when:` line, and each pair of tests that the change adds with the same `Fails when:` line.

#### Scenario: A test with no scenario
- **WHEN** a test that the change adds holds no `Scenario:` line
- **THEN** the verify report holds a finding that names the test

#### Scenario: A test with no Fails when line
- **WHEN** a test that the change adds holds a `Scenario:` line and no `Fails when:` line
- **THEN** the verify report holds a finding of its own that names the test

#### Scenario: Two tests with one Fails when line
- **WHEN** two tests that the change adds hold the same `Fails when:` line
- **THEN** the verify report holds one finding that names both tests

#### Scenario: The verify skill names both findings
- **WHEN** the text of the verify skill is read
- **THEN** it names the three findings: a test with no `Scenario:` line, a test with no `Fails when:` line, and two tests with the same `Fails when:` line
