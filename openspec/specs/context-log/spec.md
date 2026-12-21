# context-log Specification

## Purpose

TBD - created by archiving change context-core. Update Purpose after archive.

## Requirements

### Requirement: Every record has the same envelope
Every record SHALL be one JSON object on one line of `log.jsonl`, with the fields `v`, `id`, `at`, `run`, `phase`, `type`, `type_v`, `by`, `source`, `about` and `body`. The fields of a type SHALL sit in `body`, so that a new type adds no envelope key.

#### Scenario: A written record has the whole envelope
- **WHEN** a record is appended to a run folder
- **THEN** the last line of `log.jsonl` is one JSON object with exactly the eleven envelope fields, `v` is 1, `type_v` is the version of the type file, and the fields of the type are in `body`

#### Scenario: The run field holds the folder name
- **WHEN** a record is appended to the run folder `my-run`
- **THEN** the `run` field of the record is `my-run`

### Requirement: Ids are unique and sort by time
An id SHALL be `r-` followed by 12 lowercase base32 characters, the first ones from the time of the write and the rest random. Ids SHALL sort by time. The time of a write SHALL come from the environment variable `CONTEXT_NOW` when it is set, in UTC to the second. An append MAY be given a time `at`, which then takes the place of the clock in the `at` field and in the id; only the converter of old ledgers gives one.

#### Scenario: An id has the id form
- **WHEN** a record is appended
- **THEN** its id matches `r-` and 12 lowercase base32 characters

#### Scenario: Ids sort by time
- **WHEN** two records are appended with `CONTEXT_NOW` one hour apart
- **THEN** the id of the later record sorts after the id of the earlier one

#### Scenario: The clock is set by the environment
- **WHEN** a record is appended with `CONTEXT_NOW` set to a fixed time
- **THEN** the `at` field of the record is that time in UTC to the second

#### Scenario: A given time takes the place of the clock
- **WHEN** a record is appended with `at` set to a time a year before the clock
- **THEN** the `at` field of the record is the given time, and its id sorts before the id of a record appended with no `at`

### Requirement: A time that is not in the clock form is refused
A `CONTEXT_NOW` or an `at` that is not in the form `YYYY-MM-DDTHH:MM:SSZ` SHALL be refused with a line that names it, and nothing SHALL be written.

#### Scenario: A clock that is not in the clock form is refused
- **WHEN** a record is added with `CONTEXT_NOW` set to `yesterday`
- **THEN** the command exits 1, standard error holds one line that names `CONTEXT_NOW` and no traceback, and the log is unchanged

#### Scenario: A given time that is not in the clock form is refused
- **WHEN** a record is appended with the time `at` set to `2026-12-12 10:00`
- **THEN** the append is refused, the refusal names `at`, and the log is unchanged

### Requirement: The log keeps every record written
The core SHALL keep every record that a caller wrote. An append SHALL take an exclusive lock on `log.lock`, write one whole line, flush it and sync it to disk, and then let the lock go. A record that fails its check SHALL write nothing. When `log.jsonl` does not end with a newline, the next append SHALL start its record on a new line.

#### Scenario: Two writers at once keep both records
- **WHEN** two processes append at the same time, many records each
- **THEN** every record of both processes is in the log as one whole line, and none is torn or doubled

#### Scenario: A torn last line is not joined to the next record
- **WHEN** `log.jsonl` ends with half a line and no newline, and a record is appended
- **THEN** the new record is on its own line, and a read returns the new record and reports the half line

#### Scenario: A record that fails its check leaves the log unchanged
- **WHEN** a record with a missing required field is appended
- **THEN** the append is refused with the cause and `log.jsonl` is byte for byte as it was

#### Scenario: A torn last line that cuts a character is not joined to the next record
- **WHEN** `log.jsonl` ends with half a line that stops inside a character of more than one byte, with no newline, and a record is appended
- **THEN** the new record is on its own line, and a read returns the new record and reports the half line as not UTF-8, with its number

#### Scenario: A short write is completed
- **WHEN** the system writes only a part of the line at the first write of an append
- **THEN** the append writes the rest, and the log holds the whole line

#### Scenario: A record is on disk when the append returns
- **WHEN** an append returns
- **THEN** a read of the file by another handle shows the whole line

### Requirement: Artifact and message records keep no private content in the repo
The core SHALL write every absolute path under the home folder as `<home>/...`, in every field of every record, so that no record holds a home path and no print can leak one. The repo is public, and owner messages, transcripts and attachments hold private text and paths.

#### Scenario: A home path in a body is written as the home placeholder
- **WHEN** a record is appended whose body field holds the home folder followed by a path
- **THEN** the line in the log holds `<home>/` and that path, and not the home folder

#### Scenario: A home path in its resolved form is rewritten
- **WHEN** the home folder is reached through a symbolic link, and a record is appended whose body holds a path under the folder that the link resolves to and a path under the home folder as written
- **THEN** each of them is written with `<home>/`

#### Scenario: A home path inside a list or a group is rewritten
- **WHEN** a record is appended with a home path inside a list item and inside the field of a group item
- **THEN** each of them is written with `<home>/`

#### Scenario: A path outside the home folder is kept
- **WHEN** a record is appended whose body holds `/etc/hosts` and a repo path
- **THEN** both are written as they were

### Requirement: The record types are data files
The core SHALL load each record type from one data file in `skills/context/context_core/types/`, with its name, version, fields, required fields, allowed values, the types its `about` may name and the states a status may set on it. The core SHALL have no code for one type. The first release of the core SHALL hold `question`, `answer`, `decision`, `claim`, `want`, `like`, `correction`, `critical`, `event` and `status`.

#### Scenario: The ten type files load
- **WHEN** the core loads its types
- **THEN** it returns the ten types, each with a name, a version and its fields

#### Scenario: An unknown type is refused
- **WHEN** a record of a type that has no file is appended
- **THEN** the append is refused and names the type

### Requirement: The core has no code for one type
No name of a type SHALL stand in the code of the core. Each rule of How a record changes SHALL come from the replay rules of a type file, and the core SHALL refuse to load a type file whose replay rule is of a kind it does not know.

#### Scenario: The core names no type
- **WHEN** the code of the core library is read
- **THEN** no string in it is the name of a type file of the types folder

#### Scenario: A replay rule of an unknown kind is refused
- **WHEN** a type file holds a replay rule of a kind the core does not know
- **THEN** loading the types fails with an error that names the file and the kind

### Requirement: A record is checked against its type
An append SHALL check the record against its type file: each required field is there, each value is allowed, each `about` id names a record of the project, and a record of a type that the type file allows. A status SHALL set only a state that the named record's type lists.

#### Scenario: A missing required field is refused
- **WHEN** a `want` is appended with no `text`
- **THEN** the append is refused and names the field

#### Scenario: A value that is not allowed is refused
- **WHEN** a `claim` is appended with a `mark` other than `true`, `false` or `open`
- **THEN** the append is refused and names the field and the allowed values

#### Scenario: An about id that names no record is refused
- **WHEN** a record is appended whose `about` holds an id that no record of the project has
- **THEN** the append is refused and names the id

#### Scenario: An about id of a type that is not allowed is refused
- **WHEN** an `answer` is appended that names a `want` in `about`
- **THEN** the append is refused and names the type

#### Scenario: A status that sets a state the record's type does not list
- **WHEN** a `status` with the state `fixed` is appended on a `want`
- **THEN** the append is refused and names the states that a `want` allows

#### Scenario: An about id of another run resolves
- **WHEN** a record in one run names a record of another run of the same project by its bare id
- **THEN** the append succeeds

### Requirement: A status notes the state of a part
A `status` with the field `part` (`inbox`, `proposer` or `capture`) SHALL be a note on a part of the system, and its state SHALL be `off` or `fault`. Its `about` MAY name the records that the note concerns, and SHALL set no state on them.

#### Scenario: A note on a part
- **WHEN** a `status` with `part` `inbox` and the state `off` is appended with no `about`
- **THEN** the append succeeds

#### Scenario: A part note with a state of a record
- **WHEN** a `status` with `part` `capture` and the state `dropped` is appended
- **THEN** the append is refused and names the states `off` and `fault`

#### Scenario: A status that names no record and no part is refused
- **WHEN** a `status` with no `part` and no `about` is appended
- **THEN** the append is refused and says that the status names no record and no part, and the command that appends it exits 1

#### Scenario: A part note that names a record sets no state
- **WHEN** a `status` with `part` `inbox`, the state `fault` and a question in `about` is appended
- **THEN** the append succeeds, and the replayed state of the question is as before

### Requirement: Replay gives the state of a run from its lines
The core SHALL read the lines of `log.jsonl` in order and give the state of the run by keeping the newest word on each record. A line that does not parse SHALL be skipped and reported with its line number. A line whose `type_v` is newer than the type file the reader has SHALL be read with the fields the reader knows and reported. No state SHALL be stored beside the log.

#### Scenario: A bad line is skipped and reported
- **WHEN** a log holds a line that is not JSON between two good lines
- **THEN** the read returns both good records and one problem with the number of the bad line

#### Scenario: A newer type version is read and reported
- **WHEN** a log holds a line whose `type_v` is above the version of its type file
- **THEN** the record is read with the fields the reader knows, and one problem names the line and the version

#### Scenario: An open question is open until an answer names it
- **WHEN** a log holds a question and then an answer that names it
- **THEN** the replayed state has no open question

#### Scenario: A dropped question is not open
- **WHEN** a log holds a question and then a status `dropped` that names it
- **THEN** the replayed state has no open question

#### Scenario: A replaced question is not open
- **WHEN** a log holds a question, and then a second question that replaces it
- **THEN** the first is not open and the second is open

#### Scenario: A pick of another label with no why needs a why
- **WHEN** an owner answer picks a label other than the recommended one and holds no why
- **THEN** the question is settled and also listed as needing a why

#### Scenario: A later answer with a why settles the need
- **WHEN** a second answer with a why names a question that needs a why
- **THEN** the question no longer needs a why

#### Scenario: A decision waits for a second look
- **WHEN** a decision's `opened_by` question was replaced, and the replacement was settled with another answer
- **THEN** the decision is listed as waiting for a second look, and no record marks it

#### Scenario: A kept status ends the second look
- **WHEN** a status `kept` names the decision that waits
- **THEN** the decision no longer waits for a second look

#### Scenario: A kept status on a question
- **WHEN** a status `kept` names a question
- **THEN** the append succeeds, the question stays as open or as settled as it was, and no record waits for a second look

#### Scenario: A later decision ends the second look
- **WHEN** a later decision replaces the decision that waits
- **THEN** the earlier decision no longer waits for a second look

#### Scenario: A question replaces a decision
- **WHEN** a question names an earlier decision in `replaces`
- **THEN** the replayed state holds the decision as replaced by the question, and a decision that waited for a second look no longer waits

#### Scenario: A decision replaces a question
- **WHEN** a decision names an earlier open question in `replaces`
- **THEN** the question is not open

#### Scenario: A record of a type that cannot be replaced
- **WHEN** a question names a `want` in `replaces`
- **THEN** the replayed state holds no replacement

#### Scenario: A claim that names an earlier claim updates it
- **WHEN** a claim with `about` set to an earlier claim is appended with another mark
- **THEN** the replayed state holds the later mark for that claim

#### Scenario: A critical mark holds until a status drops it
- **WHEN** a critical record is followed by a status `dropped` that names it
- **THEN** the replayed state does not list it, and before the status it did

### Requirement: The replay rule is general
The replay rule SHALL be general, so that a type added later needs no change of the core: it SHALL follow any `about` link of any type; a status SHALL set on a record only a state that the record's type file lists; a record whose type file names a type that it waits for SHALL wait until a record of that type names it; and a later record of the same type that names an earlier one SHALL update it. A record that names an earlier record in the replace field of its type file SHALL replace it when the type file of the earlier record holds a replace field too, whatever the two types are.

#### Scenario: A new type file needs no change of the core
- **WHEN** a type file of a new type that lists the state `done` is added to the types folder, and a record of that type and a status `done` that names it are appended
- **THEN** the replayed state gives that record the state `done`, with no change of the code of the core

#### Scenario: A record waits until a record of the type it waits for names it
- **WHEN** a type file names a second type as the type it waits for, and a record of the first type is appended
- **THEN** the replayed state lists the record as waiting, and after a record of the second type names it, it no longer does

### Requirement: The lists of the replayed state come from replay rules
Each list and each map of the replayed state SHALL come from a replay rule of a type file, which names the list or the map and the records that close it.

#### Scenario: A new type gets its list from its replay rule
- **WHEN** a type file of a new type holds a rule that keeps its records in the list `open_leads` until a status sets `fixed` on them, and a record of that type is appended
- **THEN** the replayed state lists the record under `open_leads`, and after a status `fixed` that names it, it does not, with no change of the code of the core

### Requirement: The run of a session is found from the log
The core SHALL find the run folder whose newest `event` names a session id, among the run folders of a project. When the newest events of more than one run folder name the session, the run folder whose event has the newest `at` SHALL be found, whatever the order in which the folders are given.

#### Scenario: The run of a session
- **WHEN** two run folders hold events and the newest `event` of one names session `s1`
- **THEN** the lookup of `s1` returns that run folder

#### Scenario: Two runs name the session
- **WHEN** the newest event of one run folder names session `s1` at 10:00, the newest event of a second names `s1` at 11:00, and the lookup is given the first folder first
- **THEN** the lookup of `s1` returns the second run folder

#### Scenario: No run for a session
- **WHEN** no run folder has an event that names the session
- **THEN** the lookup returns nothing

#### Scenario: A later event of another session takes the run
- **WHEN** the newest event of a run names another session than the one asked
- **THEN** the run is not found for the first session

### Requirement: The tree check accepts the context folder
The tree check of the repo, `maintainer/check_tree.py`, SHALL accept the folder `skills/context` beside the skill folders and the step commands. The folder holds the commands of the log, their library and the skill `idea-to-code:context`; it is no step command, and the check of the folder list (check 9) counts it among the folders under `skills/`, whose number the tree-check spec holds.

#### Scenario: The tree check accepts the context folder
- **WHEN** the tree check runs on a tree whose `skills/` holds the skill folders, the step commands, the setup command and `context`
- **THEN** check 9 finds no extra and no missing folder, and a tree with no `skills/context` fails it with `context` as missing

### Requirement: The model call runs a command with no shell
The core SHALL run the model command from the environment variable `CONTEXT_MODEL`, split into words and run with no shell, and SHALL give the text on standard input and never on the command line. With no `CONTEXT_MODEL`, the command SHALL be `claude -p` with a small model and JSON output; with no `claude` on the `PATH`, the model SHALL be off and the call SHALL raise `ModelOff`.

#### Scenario: The text goes on standard input
- **WHEN** the model call runs a stub command named by `CONTEXT_MODEL` with text that holds shell characters
- **THEN** the stub reads the whole text on standard input, it is not in the arguments, and no shell ran it

#### Scenario: No model command
- **WHEN** `CONTEXT_MODEL` is not set and no `claude` is on the `PATH`
- **THEN** the call raises `ModelOff`

### Requirement: A field of a type file may be a whole number
A type file MAY give a field the type `integer`. The type check SHALL accept a whole number for such a field, and SHALL refuse any other value: a text, a number with a fraction, and true or false.

#### Scenario: A whole number is accepted
- **WHEN** an `artifact` record of kind `attachment` holds `size` 2048
- **THEN** the type check accepts the record

#### Scenario: A value that is not a whole number is refused
- **WHEN** an `artifact` record holds `size` `"2048"`, 1.5 or true
- **THEN** the type check refuses the record and names the field `size`

### Requirement: The thread and the part of a run are events
The thread of a run SHALL be an `event` of the kind `thread`, with its name and its thread id, each optional. The part of a run cut into several changes SHALL be an `event` of the kind `part`, with `number` and `of` as whole numbers and `after` naming the change before it. `context-record add` SHALL refuse a `part` with a total below 2, a number outside 1 to the total, or a number above 1 with no `after`, with exit 1, and SHALL write nothing then. The newest event of each kind SHALL hold.

#### Scenario: The thread is recorded
- **WHEN** a session runs `context-record add event --kind thread --name "PR Rewrite" --thread msg_01` on a run folder whose log holds two events
- **THEN** the log holds a third `event`, of the kind `thread`, with the name `PR Rewrite` and the thread `msg_01`, and the two events before it are unchanged

#### Scenario: The part is recorded
- **WHEN** a session runs `context-record add event --kind part --number 4 --of 6 --after context-artifacts`
- **THEN** the log holds an `event` of the kind `part` with the number 4, the total 6 and `after` `context-artifacts`

#### Scenario: A part out of range
- **WHEN** a session runs `context-record add event --kind part --number 7 --of 6 --after context-leads`
- **THEN** the exit code is 1, and the log is unchanged

#### Scenario: A later part with no part before it
- **WHEN** a session runs `context-record add event --kind part --number 2 --of 6` with no `--after`
- **THEN** the exit code is 1, and the log is unchanged

#### Scenario: A total below two
- **WHEN** a session runs `context-record add event --kind part --number 1 --of 1`
- **THEN** the exit code is 1, and the log is unchanged

### Requirement: The second look reads the picks of a card
The replay SHALL compare two answers of a card by the set of their picks. A card that replaces a card and is settled with another set SHALL mark each decision that the old card opened for a second look; the same set in another order SHALL mark nothing.

#### Scenario: A card settled again with other picks
- **WHEN** a card that replaces a settled card is settled with another set of picks, and a decision names the old card as its `opened_by`
- **THEN** `context-record check --settled` lists that decision as waiting for a second look

#### Scenario: A card settled again with the same picks
- **WHEN** the replacing card is settled with the same labels in another order
- **THEN** `context-record check --settled` lists no second look for that decision

### Requirement: An answer keeps the owner's note
The type `answer` SHALL hold the field `note`: the owner's note from the Inbox, in the owner's words, on an answer of any kind of question (single, multi or text). The field `why` SHALL stay the reason of an answer: the reason the owner gave in the chat, or the reason of a delegated answer or of a rule. An owner answer that picks another label than the recommended one SHALL need no why when it holds a why or a note.

#### Scenario: A note on an answer
- **WHEN** a log holds an owner answer with a `note` and no `why`
- **THEN** `context-record check` passes, and the replayed answer holds the note

#### Scenario: A note meets the need of a why
- **WHEN** an owner answer picks a label other than the recommended one and holds a note and no why
- **THEN** the question is settled and is not listed as needing a why

### Requirement: An answer of the agent keeps its doubt apart from the owner's note
The type `answer` SHALL hold the optional field `doubt`: the agent's doubt about an answer that the agent gave, as on a `decision`. The field `note` SHALL hold only the owner's words. The decisions print SHALL list a question that an answer of the agent with a doubt settled under Least confident, with that doubt, as it lists a decision of the agent with a doubt, a card included. Such a doubt SHALL also count for the refusal of the decisions print when no doubt of the agent stands: a log whose only doubt of the agent stands on an answer is not refused.

#### Scenario: A doubt on an answer of the agent
- **WHEN** a log holds an answer by `agent` with a `doubt` and no `note`
- **THEN** `context-record check` passes, the replayed answer holds the doubt, and `context-print decisions` shows it as no note of the owner

#### Scenario: Least confident lists the doubt of an answer of the agent
- **WHEN** a log holds a question settled by an answer by `agent` with a `doubt`
- **THEN** `context-print decisions` lists that question with its doubt under Least confident

#### Scenario: A doubt on an answer meets the refusal of no doubt
- **WHEN** a log holds a decision of the agent with no doubt and a question settled by an answer by `agent` with a `doubt`
- **THEN** `context-print decisions` exits 0 and lists that question under Least confident

### Requirement: The stage of a run is a record of its own type
The log SHALL hold the stage of a run as a record of the type `stage`, loaded from a type file as every type is, with the name of the stage, the slice that the stage works on when it has one, and the session. The type file SHALL hold the stage names of each phase as data, and a record SHALL be refused when the phase of its envelope does not hold its name. The stage of a run SHALL be the newest `stage` record.

#### Scenario: A stage record is written
- **WHEN** a session runs `context-record add stage --name "Program design"` in a run whose phase is `idea`
- **THEN** the exit code is 0 and the log holds one `stage` record with that name

#### Scenario: A name that the phase does not hold is refused
- **WHEN** a session runs `context-record add stage --name "Fix round"` in a run whose phase is `idea`
- **THEN** the exit code is 1, standard error names the field, and the log is unchanged

#### Scenario: The newest stage is the stage of the run
- **WHEN** the log holds a `stage` record `Facts` and a later one `Product design`
- **THEN** the replayed state of the run gives `Product design` as its stage

#### Scenario: The stage names are those of the reference docs
- **WHEN** the tests of the reference docs run
- **THEN** one test fails when the stage names of a phase in the type file differ from the stage names of that phase in the reference docs

### Requirement: A stage record is no event
A `stage` record SHALL be no `event`. The newest event of a run, the run of a session and the last event of the resume print SHALL be the same with a `stage` record and without it.

#### Scenario: A stage record after a started event
- **WHEN** a `stage` record with no session is written after the `started` event of a session
- **THEN** the run of that session is still found from the log, and the resume print shows the `started` event as the last event
