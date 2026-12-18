# context-convert Specification

## Purpose

TBD - created by archiving change context-reconcile. Update Purpose after archive.

## Requirements

### Requirement: A run at work is converted into a log
`context-convert --run <run folder>` SHALL read the old ledger of the run and its `run.yaml`, and SHALL write `<run folder>/log.jsonl`, once. It SHALL write only records that the context system's type files allow. It SHALL print the count of the records it wrote for each type, and exit 0.

#### Scenario: A run with a ledger and a run file
- **WHEN** the converter runs on a run folder that holds `questions.yaml` and `run.yaml` and no `log.jsonl`
- **THEN** `log.jsonl` holds one record for each old record that the map covers, and the converter exits 0 and prints the count for each type

#### Scenario: A converted log passes the check
- **WHEN** `context-record check` runs on the run folder after the conversion
- **THEN** it exits 0 and prints nothing

#### Scenario: A converted run resumes
- **WHEN** `context-print resume` runs on the converted run folder
- **THEN** it prints the idea, the newest event with its note, the open questions and the decisions with their why

### Requirement: The converter keeps every entry of an old ledger
The converter SHALL write a record for every idea wording, entry, claim, mark and keep of the old ledger and for every event and the autonomy of the run file, or SHALL refuse the run and write nothing. It SHALL never drop an old entry in silence.

#### Scenario: Every old entry has its record
- **WHEN** the converter runs on a fixture ledger with an idea, three entries, two claims, a mark and a run file with three events
- **THEN** each old item is named by the `source.ref` of at least one record of the log, and the counts it prints add up to the records of the log

### Requirement: An old step maps to the Idea phase or is refused
An event of the old steps `explore` and `propose` SHALL become an event of the step `idea`. An event of any other step that the `event` type does not list SHALL make the converter exit 1 with the list of the steps it found, and write nothing for that run.

#### Scenario: An event of an old step
- **WHEN** a run file holds a `started` event of the step `explore` and one of the step `propose`
- **THEN** the log holds two `event` records of the step `idea`

#### Scenario: An event of a step it cannot map
- **WHEN** a run file holds an event of the step `runbook-run`
- **THEN** the converter exits 1, standard error lists the steps it found in the run file, and no `log.jsonl` exists

### Requirement: The idea becomes a want
The converter SHALL write the idea of the ledger as a `want` record with `idea` true. It SHALL write one later `want` record for each older wording in `idea_history`.

#### Scenario: The idea of a ledger
- **WHEN** the converter runs on a ledger whose `idea` holds one wording and whose `idea_history` is empty
- **THEN** the log holds one `want` record with `idea` true that holds that wording

#### Scenario: A ledger with older wordings
- **WHEN** the converter runs on a ledger whose `idea_history` holds two older wordings
- **THEN** the log holds the `want` with `idea` true and two later `want` records, one for each older wording

### Requirement: An old question becomes a question, and an answer when it was settled
The converter SHALL write each entry of the kind `question` as a `question` record, and a settled entry also as an `answer` record that names the question. It SHALL keep the fields that a reader used and SHALL drop `predicted_outcome`, `observed` and `leads_to`.

#### Scenario: An open question
- **WHEN** the converter runs on a ledger with one entry of the kind `question` whose status is `open`
- **THEN** the log holds one `question` record and no `answer` record for it

#### Scenario: A settled question
- **WHEN** the converter runs on an entry of the kind `question` that the owner settled with a letter and a why
- **THEN** the log holds a `question` record and an `answer` record by `owner` that names it, with the label of that letter as `choice` and the why

#### Scenario: An answer in the owner's words
- **WHEN** an old answer holds the letter `other` and the owner's words as `text`
- **THEN** the `answer` record holds those words as `other` and no `choice`

#### Scenario: A delegated answer
- **WHEN** an old answer holds `by: delegated`
- **THEN** the `answer` record is by `agent` with `delegated` true

#### Scenario: An answer of the agent
- **WHEN** an old answer holds `by: agent`, and the entry holds a `doubt`
- **THEN** the `answer` record is by `agent`, holds no `delegated` mark, holds the words of the doubt as `doubt` and no `note`

#### Scenario: A rule answer
- **WHEN** an old answer holds `by: rule` and the file of the rule
- **THEN** the `answer` record is by `rule` and holds the file as `rule`

#### Scenario: The fields that no reader used
- **WHEN** an old entry holds `thoughts`, `predicted_outcome`, `observed` and `leads_to`
- **THEN** the `question` record holds the words of `thoughts` in `background` and no field for the other three

### Requirement: An old choice becomes a decision
The converter SHALL write each entry of the kind `choice` as a `decision` record: the old question as `ask`, the options as the choices with a `con` for each option that was not picked, the pick as `pick`, the reason as `reason`, `doubt`, `scope`, `opened_by` and `evidence`. A choice by a rule SHALL hold the file of the rule as `rule` and be by `rule`. The fields of an old choice that a decision has no field for SHALL stay as paragraphs of the reason, after the old reason and the why of the answer: each pro as `Pro of <label>: <text>`, the con of the pick as `Con of the pick: <text>`, the recommended and the predicted option by their labels, the other words of the entry that a reader used, and the Inbox question it was asked in as `Asked in the Inbox: <message>/<key>.`

#### Scenario: A choice of the agent
- **WHEN** the converter runs on an entry of the kind `choice` by the agent with a doubt
- **THEN** the log holds a `decision` record by `agent` with the pick, the reason, the doubt and a `con` for each option that was not picked

#### Scenario: A choice by a rule
- **WHEN** the converter runs on an entry of the kind `choice` by a rule
- **THEN** the log holds a `decision` record by `rule` that holds the file of the rule as `rule`

#### Scenario: The fields of a choice with no field in a decision
- **WHEN** the converter runs on an entry of the kind `choice` with a pro for each option, a recommended and a predicted letter and a background
- **THEN** the `decision` record holds each of them as a paragraph of its reason, after the old reason, and no field outside the decision type

### Requirement: The links of an old entry stay links
The converter SHALL write `asked_in` of an entry as a `status` `sent` on its record, `replaces` as `replaces` of the new record, `opened_by` as `opened_by`, a dropped entry as a `status` `dropped`, and each keep of an entry as a `status` `kept` that holds the why of that keep. The second look SHALL be written as no mark: the replay finds it from the links.

#### Scenario: A sent question
- **WHEN** an old entry holds the message id and the key of an Inbox send in `asked_in`
- **THEN** the log holds a `status` `sent` on its `question`, with the message id and the key in `ref`

#### Scenario: A replaced entry
- **WHEN** an old entry replaces another one
- **THEN** its new record holds the id of the new record of the other one in `replaces`

#### Scenario: A choice that an entry in question form replaced
- **WHEN** an old entry of the kind `question`, settled by the agent, replaces an old entry of the kind `choice`
- **THEN** the `question` holds the id of the `decision` in `replaces`, and the decisions print shows the answer of the question and not the pick of the replaced decision

#### Scenario: A dropped entry
- **WHEN** an old entry has the status `dropped`
- **THEN** the log holds its record and a `status` `dropped` that names it

#### Scenario: A kept entry
- **WHEN** an old entry holds two keeps in `kept`
- **THEN** the log holds two `status` `kept` records on its `decision`, one for each keep, with the why of each

#### Scenario: A kept question
- **WHEN** an old entry of the kind `question` holds a keep in `kept`
- **THEN** the log holds a `status` `kept` on its `question` with the why of the keep, and the decisions print shows that why on a `**Kept:**` line of the question

#### Scenario: An entry that waits for a second look
- **WHEN** an old entry holds a `second_look` mark
- **THEN** the log holds no record for the mark, and `context-record check --settled` finds the second look from the links

### Requirement: A claim becomes a claim
The converter SHALL write each claim of the ledger as a `claim` record with its mark, its source and its `read_at` commit.

#### Scenario: A claim of each mark
- **WHEN** the converter runs on a ledger with three claims, marked `true`, `false` and `open`
- **THEN** the log holds three `claim` records with those three marks, each with its source and its commit

### Requirement: A critical mark becomes a critical record
The converter SHALL write each mark of the list `critical` as a `critical` record with its behaviour, criterion and why, and the `criterion_from` of a mark whose criterion comes from the project's test strategy, by the party that marked it. For a mark that was dropped it SHALL also write a `status` `dropped` that names the mark and holds the why of the drop.

#### Scenario: A mark that stands
- **WHEN** the converter runs on a ledger whose list `critical` holds one mark by `agent`
- **THEN** the log holds one `critical` record by `agent` with the behaviour, the criterion and the why

#### Scenario: A mark that the owner dropped
- **WHEN** a mark holds `dropped_by: owner` and a `dropped_why`
- **THEN** the log holds the `critical` record and a `status` `dropped` by `owner` that names it and holds the why

#### Scenario: A mark by a criterion of the project
- **WHEN** the converter runs on a mark whose criterion is none of the four built-in ones and that holds `criterion_from`
- **THEN** the log holds one `critical` record with that criterion and that `criterion_from`, and the converter exits 0

### Requirement: An event of the run file becomes an event
The converter SHALL write each event of `run.yaml` as an `event` record with its kind, its step, its note and its session, and SHALL keep the old time of the event in `at`.

#### Scenario: A started and an ended event
- **WHEN** a run file holds a `started` and an `ended` event of the step `idea`
- **THEN** the log holds two `event` records of the kinds `started` and `ended` with the step `idea`, in the order of the old times

#### Scenario: A stopped event with its note
- **WHEN** a run file holds a `stopped` event with the note `plan gate`
- **THEN** the log holds an `event` of the kind `stopped` that holds that note

#### Scenario: The session of an event
- **WHEN** an old event holds the id of a session
- **THEN** the `event` record holds that id as `session`

### Requirement: The autonomy of the run becomes an event
The converter SHALL write the `autonomy` block of `run.yaml` as an `event` of the kind `autonomy` with its value.

#### Scenario: A run with an autonomy
- **WHEN** a run file holds an `autonomy` block with the value `run`
- **THEN** the log holds one `event` of the kind `autonomy` with the value `run`, and `context-print autonomy` prints `run`

#### Scenario: A run with no autonomy
- **WHEN** a run file holds no `autonomy` block
- **THEN** the log holds no `event` of the kind `autonomy`

### Requirement: The part of a cut run becomes an event
The converter SHALL write the `part` block of `run.yaml` as an `event` of the kind `part` with its number, its total and the change before it. It SHALL refuse, by its name, a block of `run.yaml` that no record type holds.

#### Scenario: A part of a cut run
- **WHEN** a run file holds a `part` block with the number 4, the total 6 and `after` `context-artifacts`
- **THEN** the log holds one `event` of the kind `part` with the number 4, the total 6 and `after` `context-artifacts`, and its `source.ref` names the `part` block of `run.yaml`

#### Scenario: A block that no type holds
- **WHEN** a run file holds a block whose name no record type holds
- **THEN** the converter exits 1, names that block on standard error, and writes no `log.jsonl`

### Requirement: Each record keeps the old id and the old time
Each record that the converter writes SHALL hold the old id in its `source.ref`, as `questions.yaml#` and the id, and the time of the old record in `at`. The source kind SHALL be `tool`.

#### Scenario: The old id in the source
- **WHEN** the converter converts an entry that holds an old id
- **THEN** the new record holds `questions.yaml#` and that id in `source.ref`

#### Scenario: The old time in at
- **WHEN** an old entry was asked at a time and answered at a later time
- **THEN** the `question` record holds the first time in `at` and the `answer` record holds the later one

### Requirement: The converter changes no old file and reads no Inbox save
The converter SHALL change no old file: `questions.yaml`, its hash file and `run.yaml` stay as they were. It SHALL NOT convert the Inbox saves under `inbox/` and SHALL NOT convert an archived ledger.

#### Scenario: The old files stay
- **WHEN** the converter has run on a run folder
- **THEN** `questions.yaml`, `questions.yaml.sha256` and `run.yaml` hold the same bytes as before

#### Scenario: The Inbox saves are left out
- **WHEN** the run folder holds `inbox/<thread>.json`
- **THEN** the log holds no record that came from that file

### Requirement: A run that already has a log is refused
The converter SHALL refuse a run folder that already holds a `log.jsonl`. It SHALL exit 1, write nothing and name the file.

#### Scenario: A second conversion
- **WHEN** the converter runs twice on one run folder
- **THEN** the second run exits 1 and names `log.jsonl`, and the log holds the bytes that the first run wrote

### Requirement: An old ledger that does not convert is refused
The converter SHALL exit 1 and write nothing when the old ledger does not parse or when an old record maps to no type. It SHALL name the cause on standard error.

#### Scenario: A ledger that does not parse
- **WHEN** the converter runs on a `questions.yaml` that is not valid YAML
- **THEN** it exits 1, names the file, and no `log.jsonl` exists

#### Scenario: A record that maps to no type
- **WHEN** an old entry holds a kind that the map does not cover
- **THEN** the converter exits 1, names the entry, and writes no record at all

### Requirement: A dry run writes nothing
`--dry-run` SHALL print the count of the records for each type that a conversion would write, and SHALL write no file.

#### Scenario: A dry run
- **WHEN** the converter runs with `--dry-run` on a run folder that holds a ledger
- **THEN** the output holds a count for each record type, and the run folder holds no `log.jsonl`

### Requirement: A wrong call and a missing file are exit 2
The converter SHALL exit 2 when there is no run folder or no old ledger, and when the call is wrong.

#### Scenario: No run folder
- **WHEN** the converter runs with a `--run` that names no folder
- **THEN** it exits 2

#### Scenario: No ledger
- **WHEN** the converter runs on a run folder that holds no `questions.yaml` and no `--ledger` is given
- **THEN** it exits 2 and names the missing file

### Requirement: A ledger of a change folder can be named
`--ledger <file>` SHALL name the old ledger when it does not stand in the run folder, as for a run whose write stage moved the ledger into the change folder. The log SHALL be written into the run folder.

#### Scenario: A ledger in the change folder
- **WHEN** the converter runs with `--ledger openspec/changes/<change>/questions.yaml` on a run folder that holds only `run.yaml`
- **THEN** the log in the run folder holds the records of that ledger and of that run file

### Requirement: No home path stands in a converted log
The converter SHALL write every absolute path under the home folder as `<home>/...`, in every field of every record.

#### Scenario: A path in an old field
- **WHEN** an old entry holds the absolute path of an evidence folder under the home folder
- **THEN** the new record holds that path with `<home>/` in place of the home folder, and no line of the log holds the home folder

### Requirement: An old card becomes a card
An old entry of the kind `multi` SHALL become a `question` of the kind `multi`: each option a box with its detail, and the recommended and the predicted letters the labels of `recommended_picks` and `predicted_picks`, `None of these` for an empty list. A settled card SHALL also become an `answer` whose `picks` hold the labels of its letters, `None of these` for an empty list, or whose `other` holds its words.

#### Scenario: A card settled with two picks is converted
- **WHEN** the converter runs on a ledger with a card of three boxes, a detail on the first, the recommended letters `a` and `c`, and the answer `[a, c]` by the owner with a note
- **THEN** the log holds a `question` of the kind `multi` with the three boxes and the detail, the first and the third label as its recommended picks, and an `answer` with those two labels as its picks and the note as its why, and `context-record check` passes

#### Scenario: A card settled with none is converted
- **WHEN** the old card holds the recommended letters `[]` and the answer `[]`
- **THEN** its `recommended_picks` and the `picks` of its answer hold `None of these` alone

#### Scenario: An open card is converted
- **WHEN** the old card is open
- **THEN** the log holds the card with no answer, and `context-print resume` counts it as an open question
