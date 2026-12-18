## Purpose

A lead is a smell or a suggestion that cites no written rule. A verify pass puts each lead, and each finding that the owner kept, in the debt log as a debt entry. This capability keeps the note of each debt entry in the log of a run, with the id of the entry, and lists the notes in the resume print. The debt log holds the state of the entry.

## ADDED Requirements

### Requirement: A lead is recorded with its file and the check that found it

The record command SHALL accept the type `lead` with the required fields `text`, `file` and `found_by`, and the optional field `why_left`. It MUST refuse a lead that lacks a required field, and it MUST accept a status on a lead only with a state that the lead type allows: `planned` (to be fixed in a later change), `fixed`, `sent` (sent to the tracker as an issue), `kept` (accepted as it is, no fix) or `dropped`.

#### Scenario: A lead is added
- **WHEN** the agent runs `context-record add lead` with a text, a file with a line, a `found_by` and a `why_left`
- **THEN** the log holds one `lead` record with those fields, and the command exits 0

#### Scenario: A lead with no file is refused
- **WHEN** the agent runs `context-record add lead` with a text and a `found_by` but no file
- **THEN** the command exits 1, says that `file` is required, and the log is unchanged

#### Scenario: A status with a state a lead does not have
- **WHEN** the agent runs `context-record add status` on a lead with the state `drafted`
- **THEN** the command exits 1, names the states that a lead allows, and the log is unchanged

### Requirement: A lead is open until a status names it

A lead SHALL be open from the write of its record until a `status` record names it. The state of a lead MUST be the state of the newest status that names it, and a status MAY come from another run than the lead.

#### Scenario: A lead with no status
- **WHEN** a log holds a lead and no status that names it
- **THEN** the print of leads shows the lead as open

#### Scenario: A status sets the state
- **WHEN** a status with the state `fixed` and a commit in `ref` names a lead
- **THEN** the print of leads shows the lead with the status `fixed`, and the lead is no longer open

#### Scenario: The newest status wins
- **WHEN** a lead has a status `planned` and a later status `fixed`
- **THEN** the print of leads shows the lead as `fixed`

### Requirement: The leads list puts open leads first

`context-print leads` SHALL print every lead of the run as a Markdown table with the columns Run, Phase, File, Status and Lead. It MUST print the open leads before the others, and it MUST print the others in the order of their records.

#### Scenario: Open leads come first
- **WHEN** a log holds an older lead with the status `dropped` and a newer lead with no status
- **THEN** the table lists the newer, open lead first

#### Scenario: Each row shows its run, phase, file and status
- **WHEN** a log holds a lead found in the phase `verify` with the file `skills/build/SKILL.md:40`
- **THEN** its row holds the run name, `verify`, that file with its line, the status `open` and the lead text

#### Scenario: A run with no lead
- **WHEN** the log holds no lead
- **THEN** the print holds the table header and a line that says that no lead is recorded, and the command exits 0

### Requirement: The leads list covers one run or every run of the project

`context-print leads` SHALL read the log of the run given by `--run`, and with `--all` it MUST read the log of every run folder of the project, so that a lead of an earlier run, and a status of a later run that names it, count.

#### Scenario: One run by default
- **WHEN** the project holds two runs with one lead each and the print runs for the first run without `--all`
- **THEN** the table lists only the lead of the first run

#### Scenario: Every run of the project
- **WHEN** the same print runs with `--all`
- **THEN** the table lists the lead of each run, with the run name in its row

#### Scenario: A status from a later run
- **WHEN** a lead was recorded in an earlier run and a status in a later run names its id with the state `sent`
- **THEN** the print with `--all` shows that lead as `sent`

### Requirement: The leads list can be written to a file

`context-print leads` SHALL write the print to the file named by `--out` in place of standard output. It MUST exit 2 when the folder of that file does not exist, and when the run folder does not exist.

#### Scenario: The list goes to a file
- **WHEN** the print runs with `--all --out docs/leads.md`
- **THEN** the file holds the table, standard output holds nothing, and the command exits 0

#### Scenario: A folder that does not exist
- **WHEN** the print runs with `--out` in a folder that does not exist
- **THEN** the command exits 2 and no file is written

#### Scenario: Leads print with no run folder
- **WHEN** the print runs with a `--run` that is no folder
- **THEN** the command exits 2

### Requirement: A lead card is printed for each open lead

`context-print leads --cards` SHALL print one card for each open lead of the run, for the Verify end report, in the form of the `idea-to-code:inbox` skill. A card MUST name the lead and its file in its first line, MUST offer the choices fix it later, send as an issue, keep as it is, and drop, and MUST show no record id where words do.

#### Scenario: One card per open lead
- **WHEN** a run holds two open leads and one lead with the status `fixed`
- **THEN** the print holds two cards

#### Scenario: A card names the lead and its file
- **WHEN** the print runs for a run with one open lead
- **THEN** the first line of the card holds the lead text and its file, and the card lists the four choices

#### Scenario: No open lead
- **WHEN** the run holds no open lead
- **THEN** the print holds nothing and the command exits 0

### Requirement: The leads print holds no home path

`context-print leads` MUST check its output for a path under the home folder before it writes anything. When it finds one, it MUST exit 1, write nothing to standard output, and leave a file of `--out` as it was.

#### Scenario: A home path in a lead
- **WHEN** a log line holds a lead whose text has an absolute path under the home folder, and the print runs with `--out`
- **THEN** the command exits 1, says which lead holds the path, and the file of `--out` is not created or changed

### Requirement: A lead can be followed through every command

A lead recorded with `context-record` SHALL be listed by `context-print leads`, found by `context-search find` through the words of its text, and turned into issue text by `context-output issue`.

#### Scenario: A lead from record to issue text
- **WHEN** the agent adds a lead, lists it with `context-print leads`, finds it with `context-search find` on a word of its text, and runs `context-output issue` on its id
- **THEN** each command exits 0, the list and the search show the lead, and the issue print gives a title line, a blank line and a body that holds the lead text and its file

### Requirement: The resume print lists the open leads

`context-print resume` SHALL list each open lead of the run, with its text and its file.

#### Scenario: The resume print lists the open leads
- **WHEN** a run holds one open lead and one lead with the status `fixed`
- **THEN** `resume` lists the open lead with its file, and not the fixed one

### Requirement: The Inbox reader maps an answered lead card to a status

`context-inbox read` SHALL match an answered card of a linked thread against the lead card of each lead of the run, and write a `status` by `owner` that names the lead, with the note in `why`. The choices SHALL map one to one: "fix it later" to `planned`, "send as an issue" to `sent`, "keep as it is" to `kept`, "drop" to `dropped`. `fixed` is written by the run that fixes the lead, naming it. A lead card SHALL count as matched, never as the fault of a card that matches nothing.

#### Scenario: Each choice of a lead card gives its state
- **WHEN** the owner answers four lead cards with "fix it later", "send as an issue", "keep as it is" and "drop", each with a note
- **THEN** the four leads get one `status` by `owner` each, `planned`, `sent`, `kept` and `dropped`, with the note in `why`, and none is open

#### Scenario: A send card lets the issue be printed
- **WHEN** the owner sends "send as an issue" on the card of an open lead
- **THEN** one `status` `sent` with no issue in `ref` names the lead, and `context-output issue` prints the lead

#### Scenario: A lead card is no fault
- **WHEN** the reader reads an answered lead card
- **THEN** it writes no `status` fault and exits 0

### Requirement: A second card of a lead sets its state

`context-inbox read` SHALL match a lead card to its lead whether the lead is open or settled. When the owner answers a second card of the same lead, in the same read or a later one, the reader MUST write the new pick as one more `status` by `owner`, so the newest answer sets the state of the lead, and MUST write no fault for it.

#### Scenario: A second card of the same lead
- **WHEN** the owner answers "send as an issue" on the card of a lead, and later "drop" on a second card of the same lead
- **THEN** the lead gets two `status` records by `owner`, `sent` and then `dropped`, its state is `dropped`, the reader writes no `status` fault and exits 0
