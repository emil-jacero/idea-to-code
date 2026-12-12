## Purpose

The outputs turn the owner's answers of a phase-end batch into drafts for the repo, and turn a lead that the owner chose to send into the text of a tracker issue. They deliver nothing and create nothing outside the run folder.

## ADDED Requirements

### Requirement: A draft is written for each confirm that names an output

`context-output draft` SHALL write one file into `<run folder>/captures/` for each `confirm` that names an output of `rule`, `check`, `decision-record` or `glossary-term` and has no draft yet, print the path of each file, and exit 0. Each file MUST hold the summary and the owner's quote of the proposal that the confirm names.

#### Scenario: A rule draft
- **WHEN** a confirm with the output `rule` names a proposal with a summary and a quote
- **THEN** one file is written in `captures/` that holds that summary and that quote, and its path is printed

#### Scenario: A check draft
- **WHEN** a confirm with the output `check` names a proposal
- **THEN** one file is written in `captures/` for it

#### Scenario: A decision record draft
- **WHEN** a confirm with the output `decision-record` names a proposal
- **THEN** one file is written in `captures/` for it, and its first line is `Target: ADR folder`

#### Scenario: A glossary term draft
- **WHEN** a confirm with the output `glossary-term` names a proposal
- **THEN** one file is written in `captures/` for it

### Requirement: A draft starts with its Target line

The first line of each draft SHALL be `Target: <path of the repo file>`, as the domain-modeling skill writes a capture: the repo guide (`AGENTS.md`, else `CLAUDE.md`) for a rule or a check, the file of `repo.glossary` (else `GLOSSARY.md`) for a glossary term, and `Target: ADR folder` for a decision record; and the draft MUST be named after its summary in kebab case, with another name when that name exists.

#### Scenario: The first line
- **WHEN** a draft of any output is written
- **THEN** its first line begins with `Target: `

#### Scenario: The file name
- **WHEN** the summary of the proposal is "Keep commit titles short"
- **THEN** the file is `captures/keep-commit-titles-short.md`

#### Scenario: The name exists
- **WHEN** `captures/keep-commit-titles-short.md` exists and a second draft has the same summary
- **THEN** the second draft gets another name and the first file is unchanged

### Requirement: A draft is written once for each confirm

After it writes a draft, `context-output draft` SHALL append a `status` with the state `drafted` that names the confirm, with the path of the draft in `ref`, and it MUST write no second draft for a confirm that has this status.

#### Scenario: The confirm is marked
- **WHEN** a draft is written
- **THEN** the log holds a `status` `drafted` that names the confirm, by `tool`, with the path of the draft

#### Scenario: A second run writes nothing
- **WHEN** `context-output draft` runs twice with no new confirm
- **THEN** the second run prints nothing, writes no file and appends no record

### Requirement: A confirm that names no output gets no draft

`context-output draft` MUST write no draft for a confirm with the output `none`, a confirm with no output, or a confirm with `keep` false.

#### Scenario: Keep as it is
- **WHEN** a confirm has the output `none`
- **THEN** no file is written and no status is appended

#### Scenario: Dropped
- **WHEN** a confirm has `keep` false
- **THEN** no file is written and no status is appended

#### Scenario: No confirm
- **WHEN** the log holds no confirm
- **THEN** the command prints nothing and exits 0

### Requirement: A draft holds no home path

`context-output draft` MUST check each draft for a path under the home folder before it writes. When one draft would hold such a path, the command SHALL exit 1 and write no file and no status.

#### Scenario: A home path in a quote
- **WHEN** a confirm with an output names a proposal whose quote holds an absolute path under the home folder
- **THEN** the command exits 1, names the proposal, and `captures/` and the log are unchanged

### Requirement: An issue text is printed for an open lead

`context-output issue --lead <id>` SHALL print, for a lead that is open, `planned` or `kept`, or `sent` with no issue in `ref` yet, a title line, a blank line and a body for `gh issue create`, from the text of the lead, its file, the check that found it and why it was left, and exit 0. It MUST create no issue, call no tracker and write nothing to the log or to a file.

#### Scenario: The issue text
- **WHEN** the command runs on an open lead
- **THEN** standard output holds a title line, a blank line and a body that holds the lead text, its file and its `found_by`

#### Scenario: A planned or kept lead is printed
- **WHEN** the lead has a status `planned`, or a status `kept`
- **THEN** the command prints the issue text and exits 0

#### Scenario: A lead the owner chose to send is printed
- **WHEN** the lead has a status `sent` with no issue in `ref`
- **THEN** the command prints the issue text and exits 0

#### Scenario: Nothing is created
- **WHEN** the command runs with the `gh` command set to a stub that records its calls
- **THEN** the stub was not called, and the log and the run folder are as before

### Requirement: An issue text is refused for a lead that is not open

`context-output issue` SHALL exit 1 and print nothing when the lead is `fixed` or `dropped`, or `sent` with an issue in `ref`, and when the text would hold a path under the home folder. It MUST exit 2 when the run folder does not exist, and when no record has the id.

#### Scenario: A lead that was fixed
- **WHEN** the lead has a status `fixed`
- **THEN** the command exits 1 and says that the lead is not open

#### Scenario: A home path in the lead
- **WHEN** the text of the lead holds an absolute path under the home folder
- **THEN** the command exits 1 and prints nothing

#### Scenario: No such id
- **WHEN** the id names no record of the run
- **THEN** the command exits 2

#### Scenario: Issue with no run folder
- **WHEN** `--run` is no folder
- **THEN** the command exits 2
