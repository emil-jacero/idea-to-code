## MODIFIED Requirements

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
