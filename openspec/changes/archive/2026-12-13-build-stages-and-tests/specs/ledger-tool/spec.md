## ADDED Requirements

### Requirement: A criterion of the project comes from the test strategy document
`critical add` SHALL accept as a criterion of the project a name that the document of `repo.test_strategy`, in the `i2c.yaml` at the root of the repo that it runs in, lists under `## Criteria of a critical behaviour`. With no such key or no such file, only the four criteria SHALL count. For any other criterion, the command SHALL exit 1, print the criteria that it accepts, and write nothing.

#### Scenario: A criterion of the project
- **WHEN** the test strategy document that `repo.test_strategy` names lists `- destructive operation: a command that deletes resources outside the repo`, and a session runs `critical add --criterion "destructive operation"`
- **THEN** the ledger holds one record with the criterion `destructive operation` and `criterion_from: docs/test-strategy.md`, and `check` exits 0

#### Scenario: A repo with no document
- **WHEN** a session runs `critical add --criterion "destructive operation"` in a repo with no `repo.test_strategy`
- **THEN** the exit code is 1, and the output lists the four criteria

## MODIFIED Requirements

### Requirement: A critical mark is a record of the ledger
`critical add` SHALL add one record to the list `critical` of the ledger: a behaviour, a criterion, a why, who marked it and the time. The criterion SHALL be one of `money`, `lost-data`, `security` and `public-contract`, or a criterion of the project, and a record with a criterion of the project SHALL also hold `criterion_from`, the path of its document. It SHALL hold `by: agent`, or `by: owner` with `--by owner`. On a ledger with no list `critical`, the command SHALL create it.

#### Scenario: A mark is added
- **WHEN** a session runs `critical add` with a behaviour, the criterion `security` and a why
- **THEN** the ledger holds one record in `critical` with those values and `by: agent`, and `check` exits 0

#### Scenario: A mark of the owner
- **WHEN** a session runs `critical add` with `--by owner`
- **THEN** the record holds `by: owner`

#### Scenario: An unknown criterion
- **WHEN** a session runs `critical add --criterion important` in a repo whose test strategy document lists no criterion `important`
- **THEN** the exit code is 1, the output lists the criteria that the command accepts, and the ledger holds no new record

#### Scenario: A mark on a ledger from before
- **WHEN** a session runs `critical add` on a ledger that holds no list `critical`
- **THEN** the ledger holds the list `critical` with one record, and `check` exits 0

### Requirement: The check reads the list of marks
`check` SHALL fail on a mark with no behaviour, with a criterion that is none of the four and holds no `criterion_from`, or with a `by` that is neither `agent` nor `owner`. It SHALL read no test strategy document. It SHALL pass on a ledger with no list `critical`.

#### Scenario: A mark with a broken criterion
- **WHEN** a ledger holds a mark whose criterion was changed to another word, with a hash that matches, and `check` runs
- **THEN** the exit code is 1 and the output names the mark

#### Scenario: A mark with no behaviour
- **WHEN** a ledger holds a mark with an empty behaviour, with a hash that matches, and `check` runs
- **THEN** the exit code is 1 and the output names the mark

#### Scenario: A mark by an unknown name
- **WHEN** a ledger holds a mark whose `by` is neither `agent` nor `owner`, with a hash that matches, and `check` runs
- **THEN** the exit code is 1 and the output names the mark

#### Scenario: A mark of the project after its document changed
- **WHEN** a ledger holds a mark with the criterion `destructive operation` and its `criterion_from`, and the document no longer lists that criterion
- **THEN** `check` exits 0
