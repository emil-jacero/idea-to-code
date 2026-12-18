## MODIFIED Requirements

### Requirement: A lead is recorded with its file and the check that found it

The record command SHALL accept the type `lead`, the note in the run's log of a lead that a verify pass put in the debt log, with the required fields `text`, `file` and `found_by`, and the optional fields `why_left`, `debt` (the id of its entry in the debt log, such as `D12`) and `read_at` (the commit at which the line of `file` was read). It MUST refuse a lead that lacks a required field, and a lead whose `file` names a line or a range of lines (`<path>:<line>`, `<path>:<first>-<last>` or `<path>#L<line>`) with no `read_at`. A lead SHALL take no status: the debt log holds its state, and the record command MUST refuse a `status` that names a lead.

#### Scenario: A lead is added
- **WHEN** the agent runs `context-record add lead` with a text, a file with a line, the `read_at` of that line, a `found_by` and the `debt` `D12`
- **THEN** the log holds one `lead` record with those fields, and the command exits 0

#### Scenario: A lead with a line and no commit is refused
- **WHEN** the agent runs `context-record add lead` with a text, a file with a line and a `found_by`, but no `read_at`
- **THEN** the command exits 1, says that a file with a line needs `read_at`, and the log is unchanged

#### Scenario: A lead with a range of lines and no commit is refused
- **WHEN** the agent runs `context-record add lead` with a text, the file `a.py:3-9` and a `found_by`, but no `read_at`
- **THEN** the command exits 1, says that a file with a line needs `read_at`, and the log is unchanged

#### Scenario: A lead with a file and no line needs no commit
- **WHEN** the agent runs `context-record add lead` with a text, a file with no line and a `found_by`
- **THEN** the log holds one `lead` record, and the command exits 0

#### Scenario: A lead with no file is refused
- **WHEN** the agent runs `context-record add lead` with a text and a `found_by` but no file
- **THEN** the command exits 1, says that `file` is required, and the log is unchanged

#### Scenario: A status with a state a lead does not have
- **WHEN** the agent runs `context-record add status` on a lead with the state `drafted`
- **THEN** the command exits 1, and the log is unchanged

#### Scenario: A status on a lead is refused
- **WHEN** the agent runs `context-record add status` on a lead with the state `fixed`
- **THEN** the command exits 1, says that a lead lists no state, and the log is unchanged

## ADDED Requirements

### Requirement: The resume print lists the leads of the run

`context-print resume` SHALL list each lead of the run under `Leads:`, in log order, one line each: its debt id when it has one, its text, its file and, when it has one, its `read_at`.

#### Scenario: The resume print lists the lead notes
- **WHEN** a run holds two leads, the first with the `debt` `D12`
- **THEN** `resume` lists both under `Leads:`, the first as `- D12: <text> (<file>)` and the second as `- <text> (<file>)`

#### Scenario: A lead with its commit
- **WHEN** a run holds a lead with the `debt` `D12`, a file with a line and a `read_at`
- **THEN** `resume` lists it as `- D12: <text> (<file> at <read_at>)`

#### Scenario: A resume with no lead
- **WHEN** the run holds no lead
- **THEN** `resume` prints no `Leads:` line

## REMOVED Requirements

### Requirement: A lead is open until a status names it
**Reason**: The owner chose on 2026-12-17 that the debt log of the Verify change is the one list of leads. A lead in the run's log is a note with no state, so the state of a lead has no subject left.
**Migration**: The debt log holds the state of a lead: open, picked, and closed as fixed or dropped (`debt.py close`).

### Requirement: The leads list puts open leads first
**Reason**: The owner chose on 2026-12-17 that the debt log of the Verify change is the one list of leads. A lead in the run's log is a note with no state, so the leads list has no subject left.
**Migration**: The debt log lists the leads (`debt.py list`, the `idea-to-code:debt` skill), and `context-print resume` lists the notes of the run.

### Requirement: The leads list covers one run or every run of the project
**Reason**: The owner chose on 2026-12-17 that the debt log of the Verify change is the one list of leads. A lead in the run's log is a note with no state, so the leads list has no subject left.
**Migration**: The debt log lists the leads (`debt.py list`, the `idea-to-code:debt` skill), and `context-print resume` lists the notes of the run.

### Requirement: The leads list can be written to a file
**Reason**: The owner chose on 2026-12-17 that the debt log of the Verify change is the one list of leads. A lead in the run's log is a note with no state, so the file `docs/leads.md` has no subject left.
**Migration**: No file of leads is written in the repo; the debt log lives in `<home>/.i2c/debt/<project>/`.

### Requirement: A lead card is printed for each open lead
**Reason**: The owner chose on 2026-12-17 that the debt log of the Verify change is the one list of leads. A lead in the run's log is a note with no state, so the lead card has no subject left.
**Migration**: The owner picks up a lead with the `idea-to-code:debt` skill, and the Verify report lists each lead with its debt entry.

### Requirement: The leads print holds no home path
**Reason**: The owner chose on 2026-12-17 that the debt log of the Verify change is the one list of leads. A lead in the run's log is a note with no state, so the leads print has no subject left.
**Migration**: The core writes each home path of a record as `<home>/`, a lead note included, and the resume print checks its output for a home path, as each print does.

### Requirement: A lead can be followed through every command
**Reason**: The owner chose on 2026-12-17 that the debt log of the Verify change is the one list of leads. A lead in the run's log is a note with no state, so the path from a lead to the text of an issue has no subject left.
**Migration**: `context-search find` still finds a lead by the words of its text; `debt.py issue` turns a debt entry into an issue.

### Requirement: The resume print lists the open leads
**Reason**: The owner chose on 2026-12-17 that the debt log of the Verify change is the one list of leads. A lead in the run's log is a note with no state, so an open lead has no subject left.
**Migration**: The requirement "The resume print lists the leads of the run" lists each note.

### Requirement: The Inbox reader maps an answered lead card to a status
**Reason**: The owner chose on 2026-12-17 that the debt log of the Verify change is the one list of leads. A lead in the run's log is a note with no state, so the match of a lead card has no subject left.
**Migration**: None: no lead card is sent.

### Requirement: A second card of a lead sets its state
**Reason**: The owner chose on 2026-12-17 that the debt log of the Verify change is the one list of leads. A lead in the run's log is a note with no state, so the match of a lead card has no subject left.
**Migration**: None: no lead card is sent.
