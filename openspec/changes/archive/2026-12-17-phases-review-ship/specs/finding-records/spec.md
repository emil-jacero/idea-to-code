## MODIFIED Requirements

### Requirement: Each finding is a record that says why, where and at which commit
The record tool SHALL keep `findings.yaml` in the change folder. Each record SHALL hold its pass, its check, its kind, the place as a file and a line, and one sentence on why it is a finding; a record of the kind `answered` MAY hold no place, and so MAY a finding of the check `host_check` or `merge`. A record of the kind `finding` SHALL cite what it breaks. The place SHALL stand at the last commit of its pass, and the pass SHALL name that commit.

#### Scenario: A finding of the change
- **WHEN** a reader records a finding with a check, a citation, a why and a file with a line
- **THEN** `findings.yaml` holds the record with an id, its pass and those fields, and the pass names its last commit

#### Scenario: A finding with no why
- **WHEN** a reader records a finding with no why
- **THEN** the record tool refuses it, writes nothing and exits 2

#### Scenario: A finding with no citation
- **WHEN** a reader records a record of the kind `finding` with no citation
- **THEN** the record tool refuses it, writes nothing and exits 2

#### Scenario: An unknown check
- **WHEN** a reader records a finding with the check `review`
- **THEN** the record tool refuses it, names the checks it takes, writes nothing and exits 2

#### Scenario: A lead with no type
- **WHEN** a reader records a lead with no type
- **THEN** the record tool refuses it, writes nothing and exits 2

#### Scenario: A place with no line
- **WHEN** a reader records a finding whose place names a file and no line
- **THEN** the record tool refuses it, writes nothing and exits 2

#### Scenario: An answered record with no place
- **WHEN** a reader records the kind `answered` with no place, such as the owner's answer on a past commit
- **THEN** the record tool takes it, prints one record id and no debt id, and the report lists it under the answered items

#### Scenario: A change name that is a path is refused
- **WHEN** a command of the record tool gets a `--change` that is no plain name of a change: an empty value, `.`, `..`, a value with a path separator, or an absolute path
- **THEN** the record tool refuses it with exit 2, and writes no file, also where the folder that the value names exists

## ADDED Requirements

### Requirement: The record tool takes two checks of Ship
The record tool SHALL take the checks `host_check` and `merge`, in a group of their own beside `result_gate`, the check of the owner: twenty-three checks in all. A finding of one of the two SHALL need no place. A finding of one of the two SHALL still hold one sentence on why, and what it cites: the name and the link of the check that failed, or the commit of the default branch that it does not merge with.

#### Scenario: A finding of a check of the host with no place
- **WHEN** the session records a finding of the check `host_check` with its why and a citation of the check that failed, and with no place
- **THEN** the record tool takes it, and `findings.yaml` holds the record with its id

#### Scenario: A finding of the check merge with no place
- **WHEN** the session records a finding of the check `merge` with its why and a citation, and with no place
- **THEN** the record tool takes it, and `findings.yaml` holds the record with its id

#### Scenario: A finding of the check merge with no why
- **WHEN** the session records a finding of the check `merge` with no why
- **THEN** the record tool refuses it, writes nothing and exits 2

#### Scenario: A record with no place in the report
- **WHEN** a pass holds a finding of the check `host_check` with no place, and the report of that pass is printed
- **THEN** the report shows the finding in the section of its check, with its why and what it cites, and with no place

### Requirement: A lead of a check of Ship keeps its place
A lead or an item outside the change of the check `host_check` or `merge` SHALL still name its place as a file and a line, because its debt entry holds one. The record tool SHALL refuse one with no place, write nothing and exit 2.

#### Scenario: A lead of a check of the host with no place
- **WHEN** the session records a lead of the check `host_check`, or an item outside the change of the check `merge`, with no place
- **THEN** the record tool refuses it, writes nothing and exits 2
