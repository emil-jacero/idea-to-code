# plugin-release delta

## ADDED Requirements

### Requirement: The Inbox tests run with and without plannotator
The unit tests of the ledger tool SHALL run the Inbox send and pull against a fake `plannotator` first on the PATH, in every environment. On a machine where the real `plannotator` is installed, they SHALL also run the same send and pull against the real `plannotator` with a scratch Inbox, set by `PLANNOTATOR_DATA_DIR`, and SHALL write nothing to the Inbox of the person. The CI workflow SHALL NOT install `plannotator` and SHALL need no secret for these tests.

#### Scenario: CI has no plannotator
- **WHEN** the CI workflow runs the unit tests
- **THEN** the Inbox tests with the fake pass, and the tests of the real `plannotator` are reported as skipped

#### Scenario: A local run with plannotator
- **WHEN** a maintainer runs the unit tests on a machine where `plannotator` is installed
- **THEN** the tests of the real `plannotator` run against a scratch Inbox, and the Inbox of the maintainer holds no new message
