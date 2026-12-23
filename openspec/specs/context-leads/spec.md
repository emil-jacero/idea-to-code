# context-leads Specification

## Purpose

A lead is a smell or a suggestion that cites no written rule. A verify pass puts each lead, and each finding that the owner kept, in the debt log as a debt entry. This capability keeps the note of each debt entry in the log of a run, with the id of the entry, and lists the notes in the resume print. The debt log holds the state of the entry.

## Requirements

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
