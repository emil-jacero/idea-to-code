# evidence-for-writers Specification

## Purpose

Defines how the evidence of a change reaches the sub-agents of the build: the field of a slice that names it, the check of a research note before a writer reads it, and what each sub-agent gets and may take from it, so that a writer has the facts its work depends on and no unchecked line reaches it.

## Requirements

### Requirement: A slice names the evidence it rests on
Each slice block that the write stage writes into a design SHALL hold a sixth field, `Evidence:`, as the last line of the block, after `Done when:`. The field SHALL name each evidence file that the slice rests on, as a path inside the change folder with a few words on what the file settles, or SHALL hold the one word `none`. A file that shows how a library or a tool outside the repo behaves SHALL carry the words `outside tool`.

#### Scenario: A slice that rests on a research note
- **WHEN** the write stage writes a slice whose design rests on a finding of the note in `evidence/02-retry-backoff/`
- **THEN** the `Evidence:` field of that slice names `evidence/02-retry-backoff/README.md` and says what it settles

#### Scenario: A slice with no evidence
- **WHEN** the write stage writes a slice that rests on no evidence file
- **THEN** its `Evidence:` field holds the one word `none`

#### Scenario: A file on an outside tool
- **WHEN** a slice rests on a runnable check that shows the error that a library returns
- **THEN** the entry of that file in the `Evidence:` field holds the words `outside tool`

#### Scenario: A named file is missing
- **WHEN** the write stage checks the change folder, and an `Evidence:` field names a path that is no file of the change folder
- **THEN** it corrects the field before the plan commit

### Requirement: A slice names no library check
The `Evidence:` field SHALL name no file of a library check. The Libraries section of the design holds the version of each library, and both writers read the design.

#### Scenario: A slice that uses a checked library
- **WHEN** the write stage writes a slice whose code uses a library that the plan checked with a library check
- **THEN** the `Evidence:` field of that slice names no file of the folder of that check, and the Libraries section of the design names the version of the library

### Requirement: A change with no Slices section holds the line in its tasks
In a change with no `## Slices` section, a slice that rests on evidence SHALL hold the `Evidence:` line directly under the heading of its tasks section, in the form of the field.

#### Scenario: A small change
- **WHEN** the write stage writes a change with no `## Slices` section, and its one slice rests on a runnable check
- **THEN** the tasks section of that slice holds an `Evidence:` line directly under its heading

### Requirement: The config rules name the field
The design rule and the tasks rule of the OpenSpec config of this repo, and of the example config that setup copies into a repo, SHALL name the `Evidence:` field and what it holds.

#### Scenario: The example config
- **WHEN** setup copies the example OpenSpec config into a repo
- **THEN** its design rule names the six fields Delivers, Seam, May affect, Depends on, Done when and Evidence

### Requirement: The build reads a plan from before the field
The build SHALL read a slice with no `Evidence:` field as a slice that rests on no evidence, and SHALL build it.

#### Scenario: A plan with five fields
- **WHEN** the build reads a slice block that holds Delivers, Seam, May affect, Depends on and Done when, and no Evidence
- **THEN** it builds the slice, and the briefs of its writers name no evidence

### Requirement: A research note is checked before a writer reads it
Before the write stage names a research note in an `Evidence:` field, a fresh sub-agent SHALL check the note. For each claim of the log that cites the note and that the plan rests on, the sub-agent SHALL open the sources that the note gives for it, and SHALL mark the claim `confirmed` or `not confirmed`. The check SHALL cover research notes only: the files of a prototype, of a runnable check or of a library check need none.

#### Scenario: A note that a slice rests on
- **WHEN** the write stage is about to name the note of `evidence/02-retry-backoff/` in an `Evidence:` field
- **THEN** a fresh sub-agent checks the note first
- **AND** `evidence/02-retry-backoff/CHECK.md` lists each checked claim, the source that was opened, and `confirmed` or `not confirmed`

#### Scenario: A note that no slice names
- **WHEN** a research note settled a question of the grill, and no `Evidence:` field names it
- **THEN** no check runs for that note

#### Scenario: The files of a runnable check
- **WHEN** an `Evidence:` field names the files of a runnable check
- **THEN** no check of a note runs for them

#### Scenario: The folder of a library check
- **WHEN** the run holds the folder of a library check, with its sheet and the file of its reader
- **THEN** no check of a note runs for that folder

### Requirement: The check writes one file of its own
The sub-agent that checks a research note SHALL write its result into a file of its own, `CHECK.md`, beside the note. It SHALL change no word of the note, and SHALL write no record of the log.

#### Scenario: The note stays as it was written
- **WHEN** the check of a note has ended
- **THEN** the `README.md` of the note holds the same text as before the check, and the log holds no record that the sub-agent wrote

### Requirement: A claim that the check does not confirm is open again
When the check marks a claim `not confirmed`, the session SHALL write a later `claim` record that names it with the mark `open`, and SHALL make one more research pass on it. When that pass does not settle the claim, the session SHALL put it to the owner before it writes the change. No `Evidence:` field SHALL name a note for a claim that the check did not confirm.

#### Scenario: One claim is not confirmed
- **WHEN** the check of a note marks one of two claims `not confirmed`
- **THEN** the log holds a later claim on it with the mark `open`, and the session starts one more research run for it

#### Scenario: The field leaves the claim out
- **WHEN** the write stage writes the `Evidence:` field of a slice that rests on both claims of that note, before the open claim is settled
- **THEN** the field names the note for the confirmed claim only

#### Scenario: The second pass on a claim that was not confirmed
- **WHEN** the second research pass ends with no source for the claim
- **THEN** the write stage asks the owner before it writes the change

### Requirement: The code writer gets the evidence of its slice
The brief of the code writer SHALL name each file of the `Evidence:` field of its slice, with what the file settles. The brief SHALL say that the code writer takes facts and exact values from these files, and takes no code from a prototype or from a check script.

#### Scenario: A slice with evidence
- **WHEN** the build starts the code writer of a slice whose `Evidence:` field names two files
- **THEN** the brief names both files and what each settles

#### Scenario: A slice with none
- **WHEN** the build starts the code writer of a slice whose `Evidence:` field holds `none`
- **THEN** the brief holds no line on evidence

#### Scenario: The limit on what the code writer takes
- **WHEN** the brief of a code writer names an evidence file
- **THEN** the brief says that facts and exact values come from the file, and that no code of a prototype or of a check script goes into the product

### Requirement: The test writer gets only the evidence on outside tools
The brief of the test writer SHALL name only the files of the `Evidence:` field of its slice that carry the words `outside tool`. The brief SHALL say that the stand-ins and the fixtures for that tool may follow these files, and that every expected value of the product comes from the spec.

#### Scenario: A slice with a file on an outside tool
- **WHEN** the `Evidence:` field of a slice names a runnable check with the words `outside tool`
- **THEN** the brief of the test writer names that file

#### Scenario: A note on the design
- **WHEN** the `Evidence:` field of a slice names a research note with no such words
- **THEN** the brief of the test writer does not name that note, and the brief of the code writer does

#### Scenario: Expected values stay with the spec
- **WHEN** the brief of a test writer names an evidence file
- **THEN** the brief still says that expected values come from the spec or its worked examples, never from running code

### Requirement: The other sub-agents get no evidence
The prompt of the code review, the brief of the docs writer, the brief of the mechanical sub-agent of verify and the brief of each reader of verify SHALL name no evidence file and no evidence folder.

#### Scenario: The code review of a change with evidence
- **WHEN** verify starts the code review of a change whose folder holds evidence
- **THEN** the prompt of the code review names no path under `evidence/`

#### Scenario: The docs writer and the verify sub-agent
- **WHEN** the build starts the docs writer, and the session starts the mechanical sub-agent and the readers of verify
- **THEN** no brief names a path under `evidence/`
