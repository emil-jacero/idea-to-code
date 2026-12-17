# finding-records Specification

## Purpose

Defines the record of each pass and each finding of verify, kept in the change folder, and the report of a pass that is printed from those records.

## Requirements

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

### Requirement: Each pass is a record
The record tool SHALL record each pass with its number, full or scoped, its first and last commit, its base and its time, and SHALL print that pass on one line.

#### Scenario: A pass is recorded
- **WHEN** the session starts a pass with the record tool
- **THEN** `findings.yaml` holds one more pass, and the tool prints its number, full or scoped, and its two commits

### Requirement: The report of a pass is printed from its records
The record tool SHALL print the report of a pass in Markdown: the verify rules and the base first, then the findings by check, each check that ran with no finding, each finding of an earlier pass that is still open, with its pass and the `to` commit of that pass, the leads, the items outside the change and the answered items, each under a heading of its own. A finding is open while its outcome is empty or `open`. The session SHALL show that report word for word.

#### Scenario: The report of a pass
- **WHEN** a pass holds two findings of the docs check and one lead of the smell check
- **THEN** the report lists both findings under the docs check, with why and place, and the lead under the leads

#### Scenario: A finding that an earlier pass left open
- **WHEN** pass 1 holds one finding with the outcome `open` and one with the outcome `fixed`, and pass 2 holds no finding
- **THEN** the report of pass 2 lists the open finding of pass 1 under its own heading, with pass 1 and the `to` commit of pass 1, and not the fixed one

#### Scenario: A check with no finding
- **WHEN** the docs reader marked its check as run and recorded nothing
- **THEN** the report lists the docs check with no finding

#### Scenario: A note of a check
- **WHEN** the code review reader marks its check as run with the note `Project rules: CODING_STANDARDS.md`
- **THEN** the report ends with that note

#### Scenario: An answered offence
- **WHEN** the mechanical sub-agent records a test-lock offence that a record of the owner answers, as the kind `answered`
- **THEN** the report lists it under the answered items, and the pass holds no finding for it

### Requirement: A lead or an item outside the change gets a debt entry
When a reader records a lead or an item outside the change, the record tool SHALL write a debt entry with the debt tool in the same call, and the record SHALL name that entry.

#### Scenario: A lead of the change
- **WHEN** the smell reader records a lead of the type `code`
- **THEN** the debt log holds one more open entry of the type `code` whose found names the change, the pass, the check and the record
- **AND** the record names the id of that entry

#### Scenario: An item outside the change
- **WHEN** the docs reader records an item outside the change of the type `docs`
- **THEN** the debt log holds one more open entry of the type `docs`, and the report lists the item under its own heading

### Requirement: The records of readers that write at once are all kept
The record tool SHALL hold a lock while it writes, so that two readers that record at once both keep their records.

#### Scenario: Two readers record at once
- **WHEN** two readers record a finding at the same time
- **THEN** `findings.yaml` holds both records, with two ids

### Requirement: The record tool answers full or scoped
When the session starts a pass, the record tool SHALL decide full or scoped by the count rule of verify, from the records of the last full pass.

#### Scenario: Leads do not count
- **WHEN** the last full pass holds two records of the kind `finding`, three leads and two items outside the change, and the count is 3
- **THEN** the record tool starts a scoped pass

#### Scenario: Findings of the change count
- **WHEN** the last full pass holds three records of the kind `finding`, and the count is 3
- **THEN** the record tool starts a full pass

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
