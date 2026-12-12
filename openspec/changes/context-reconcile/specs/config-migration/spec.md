## ADDED Requirements

### Requirement: The capture step changes only the line of the version
The version that holds `global.capture.proposals` SHALL be the next free version at the time of the build of the change `context-reconcile`. The step to it SHALL change no key and no value, and SHALL need no value, because the key is optional and its default is `confirm`: it writes the new version on the line of the version and keeps each other byte. A file of an older version SHALL still work.

#### Scenario: A file of the version before
- **WHEN** the program runs on a file of the version before the capture version
- **THEN** the file holds the capture version, the program exits 0, and the check script passes on the file with no line that starts with `news:`

#### Scenario: A file with comments
- **WHEN** the program runs on a file of the version before that holds a comment on the line of a key and a comment line between two blocks
- **THEN** the new file differs from the old one only in the line of the version, and the output holds no line that starts with `comment:`

#### Scenario: A trial run
- **WHEN** the program runs with `--dry-run` on a file of the version before
- **THEN** the output says that the file would be at the capture version, and the bytes of the file are unchanged

#### Scenario: The guide holds the section
- **WHEN** the migration guide is read
- **THEN** its last section is the capture version, holds each of the six parts, says that a file of an older version still works, and says that the program needs no value

#### Scenario: The record lists the key
- **WHEN** the record of the capture version under `maintainer/fixtures/setup-version/` is read
- **THEN** it holds the key `global.capture.proposals` among its keys

#### Scenario: The version is the next free one
- **WHEN** the build of the change writes the step
- **THEN** the version is one above the highest version that the migration program holds on the base of the branch
