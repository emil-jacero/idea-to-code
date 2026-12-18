# smell-check Specification

## Purpose

Defines the smell reader: the lists it judges a change against, what a smell and a security weakness in the change do, and what it reports outside the change.

## Requirements

### Requirement: The smell reader judges three lists
The brief of the smell reader SHALL name three lists: the smells of the second edition of Fowler's Refactoring, the test smells, and the CWE Top 25. It SHALL stand in the code-review skill, beside the brief of the written standards.

#### Scenario: The smell brief names its lists
- **WHEN** the text of the code-review skill is read
- **THEN** its smell brief names Fowler's smells, the test smells and the CWE Top 25, and its standards brief stands beside it

### Requirement: A smell is a lead, and a security weakness is a finding
A smell in the change SHALL be a lead of the type `code` or `test`. A weakness of the CWE Top 25 in the change SHALL be a finding of the type `security` that cites its CWE id, and the fix round SHALL fix it.

#### Scenario: A long function in the change
- **WHEN** the change adds a function that the smell reader judges a Long Function
- **THEN** the smell reader records a lead of the type `code`, and no fix round starts for it

#### Scenario: A command built from input
- **WHEN** the change builds a shell command from a value that a caller gives, with no quoting
- **THEN** the smell reader records a finding that cites `CWE-78`, and the fix round fixes it

### Requirement: The smell reader reads each file of the diff in full
The smell reader SHALL read in full each file that the diff of its pass touches, and for a test file, the code that the test calls. What it finds there outside the change SHALL be an item outside the change, with its type.

#### Scenario: Debt next to the change
- **WHEN** a file that the change touches holds, in lines that the change did not touch, a function with duplicated code
- **THEN** the smell reader records an item outside the change of the type `code`

#### Scenario: A test file and the code it calls
- **WHEN** the change adds a test that calls one function of a file that the diff does not touch
- **THEN** the smell reader reads that file too before it judges the test

### Requirement: The code review runs both briefs
In verify, each brief of the code review SHALL run as a reader of its own. A code review outside verify SHALL run both briefs and give one report.

#### Scenario: Verify starts the two briefs as two readers
- **WHEN** a pass of verify starts its readers
- **THEN** the standards brief and the smell brief each run in a reader of its own

#### Scenario: A review of a branch
- **WHEN** the owner asks for a code review of a branch outside verify
- **THEN** the review runs the standards brief and the smell brief, and gives one report with both

### Requirement: A brief of the code review sets no word limit
The standards brief and the smell brief of the code review SHALL set no limit on the number of words of a reply. The form of the reply SHALL bound it: in verify the ids of the records, and outside verify each item with its place and its one-sentence why.

#### Scenario: A review of a large diff
- **WHEN** the standards brief runs on a diff that breaks one rule in thirty places
- **THEN** the reader lists each of the thirty places, and no sentence of its brief tells it to stop at a number of words
