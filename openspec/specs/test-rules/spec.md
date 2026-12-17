# test-rules Specification

## Purpose

Defines the rules for a test that the writers of a build follow: each test names its scenario and what makes it fail, a rule is tested at its edges, a property test is written where the repo names a tool for it, each test of a critical behaviour must fail under a break of the code, and verify finds a test that names no scenario and two tests that catch the same thing.

## Requirements

### Requirement: Each test names its scenario and what makes it fail
Each test that a test writer writes SHALL hold two plain lines in a comment or in its docstring, before its first statement: `Scenario: <the name of the scenario in the spec>` and `Fails when: <the wrong behaviour that the test must catch>`. The `Fails when:` line SHALL be written before the code exists. The report of the test writer SHALL hold one row per test, with its scenario and its `Fails when:` line.

#### Scenario: The brief of the test writer asks for both lines
- **WHEN** the test writer brief of the slice-build skill is read
- **THEN** it asks for a `Scenario:` line and a `Fails when:` line in each test, before its first statement, and for one row per test in the report

#### Scenario: A test of the empty file name
- **WHEN** a test writer writes a test for the scenario "An empty file name is refused"
- **THEN** the test holds the line `Scenario: An empty file name is refused` and a line that starts with `Fails when:` and names the wrong behaviour, such as an upload that is stored under an empty name

### Requirement: A rule is tested by its edges
A scenario that says never, always or every states a rule. The test writer SHALL test a rule by its edges: a test on each side of each edge of the rule, and not one example of it.

#### Scenario: The brief names the edges
- **WHEN** the test writer brief of the slice-build skill is read
- **THEN** it says that a scenario with never, always or every is a rule, and asks for a test on each side of each edge of the rule

### Requirement: A property test where the repo names a tool for it
Where `i2c.yaml` holds `repo.property_tool`, the test writer SHALL also write a property test with that tool for each rule of the slice. Where the key is absent, the test writer SHALL write no property test and SHALL add no tool for it.

#### Scenario: A repo with a property tool
- **WHEN** `repo.property_tool` holds `hypothesis` and a slice delivers a scenario that says every stored name is unique
- **THEN** the brief of the test writer names `hypothesis`, and asks for a property test of that rule beside its edge tests

#### Scenario: A repo with no property tool
- **WHEN** `i2c.yaml` holds no `repo.property_tool`
- **THEN** the brief of the test writer asks for no property test

### Requirement: The code writer breaks the code for each test of a critical behaviour
For each test whose `Scenario:` line names a scenario of a requirement with a critical mark, the session SHALL list the test in the brief of the code writer. As its last step, the code writer SHALL copy the file that it breaks outside the repo, make the break that the `Fails when:` line names, run the test, put the copy back and compare the two. The test SHALL fail on its assertion, and the report SHALL hold each break with its output.

#### Scenario: The session lists the tests to break
- **WHEN** a slice delivers a scenario of a requirement with a critical mark, and its tests commit holds two tests whose `Scenario:` line names that scenario
- **THEN** the brief of the code writer lists both tests for the break check

#### Scenario: A test that fails under its break
- **WHEN** the code writer makes the break that a listed test names, and the test fails on its assertion
- **THEN** the report holds the break and the output, and the file equals its copy after the restore

#### Scenario: A slice with no critical behaviour
- **WHEN** no scenario of a slice belongs to a requirement with a critical mark
- **THEN** the brief of the code writer lists no test for the break check

### Requirement: A test that stays green under its break is a failed check
A listed test that passes under its break SHALL be a failed check of the slice. The session SHALL start a fresh test writer with the break and its output, as after a failed red check, and SHALL make no code commit before the corrected test is red on the break.

#### Scenario: A test that stays green under its break
- **WHEN** a listed test passes under its break
- **THEN** the session starts a fresh test writer with the break and its output, and makes no code commit before the corrected test is red on the break

#### Scenario: The failures file names the case
- **WHEN** the failures file of the slice-build skill is read
- **THEN** it names a test that stays green under its break, with a fresh test writer and at most three tries, as for the red check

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
