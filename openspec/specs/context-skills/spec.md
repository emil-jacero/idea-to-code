# context-skills Specification

## Purpose

TBD - created by archiving change context-reconcile. Update Purpose after archive.

## Requirements

### Requirement: The skill idea-to-code:context is the one home of the rules
The skill `skills/context/SKILL.md` SHALL hold the nine rules of the log, each with its command: a round asked with `context-send ask`, a decision for every choice, an owner answer typed in the chat, a plain want, like or correction, a note for each lead of Verify, the start and the end of a step, the start of a stage with `context-send stage`, the link of the thread, and the read of the Inbox before a reply. The prose files of the grill SHALL point at it and restate no form of the old ledger.

#### Scenario: The skill names each rule
- **WHEN** the text of `skills/context/SKILL.md` is read
- **THEN** it names each of the nine rules with the command that follows it

#### Scenario: The prose files of the grill restate no form
- **WHEN** `skills/grilling/LEDGER.md`, if it stands, and `skills/grilling/RUN.md` are read
- **THEN** neither holds the form of `questions.yaml`, and neither holds `run.yaml`, and each names `idea-to-code:context` where it speaks of the record of a run

### Requirement: A step records its start and its end as events
Each step command (idea, build and verify) SHALL start with `context-print resume` and a `started` event, SHALL end with an `ended` event, and SHALL stop with a `stopped` event that holds its note. The text of each step SHALL name these calls.

#### Scenario: A step starts
- **WHEN** the text of the idea, build and verify commands is read
- **THEN** each names `context-print resume` and `context-record add event` with the kind `started` before its first action

#### Scenario: A step ends
- **WHEN** the text of each step command is read
- **THEN** each names the `ended` event as its last record

#### Scenario: A step stops
- **WHEN** the text of each step that can stop for the owner is read
- **THEN** it names the `stopped` event with its note, written before the turn ends

### Requirement: The grill records questions, answers and decisions through the record command
The text of the grill SHALL tell the agent to write each question with `context-record add question` before it is shown, each choice of its own with `context-record add decision`, each answer typed in the chat with `context-record answer`, and each want, like or correction that the owner says plainly with `context-record add`, by `owner`.

#### Scenario: A question is written before it is shown
- **WHEN** the text of the grill is read
- **THEN** it says to write the `question` first and to ask it from `context-print cards`

#### Scenario: A choice of the agent is a decision
- **WHEN** the text of the levels is read
- **THEN** it says to write a `decision` with its reason, and, for a choice of the agent, its doubt

#### Scenario: An answer typed in the chat
- **WHEN** the text of the grill is read
- **THEN** it says to record an owner answer typed in the chat with `context-record answer`, by `owner`, with the why and the quote in the owner's words

#### Scenario: A want or a correction said plainly
- **WHEN** the text of the grill is read
- **THEN** it says to record a want, a like or a correction that the owner says plainly, by `owner`, with the quote, and that the proposer is the net for what the agent misses

### Requirement: The write stage checks the log, prints the decisions and renames the run
The write stage SHALL run `context-record check --settled` and `context-record check --claims` before it writes, `context-print decisions --out openspec/changes/<change>/decisions.md` after it has written the change folder, and `context-record check --change openspec/changes/<change>` after that. It SHALL rename the run folder to the name of the change and write an `event` of the kind `rename`. It SHALL move no log and no ledger file, and SHALL move `evidence/` into the change folder, as today.

#### Scenario: The write stage checks first
- **WHEN** the text of `skills/idea/WRITE.md` is read
- **THEN** its first step runs `context-record check --settled` and then `context-record check --claims`, and sends the run back to the grill on exit 1

#### Scenario: The write stage prints the decisions
- **WHEN** the text of `skills/idea/WRITE.md` is read
- **THEN** it runs `context-print decisions` with `--out` into the change folder, and runs it again when it exits 1 because no decision of the agent holds a doubt, after a `doubt` was written

#### Scenario: The write stage checks the change folder
- **WHEN** the text of `skills/idea/WRITE.md` is read
- **THEN** it runs `context-record check --change` on the change folder and corrects each finding

#### Scenario: The log stays in the run folder
- **WHEN** the text of `skills/idea/WRITE.md` is read
- **THEN** it moves no ledger or log into the change folder, names the `rename` event for the new name of the run folder, and says that `evidence/` is moved as before

### Requirement: The build checks the claims of the change before its first slice
The text of the build and of the slice build SHALL run `context-record check --claims` before the first slice, and SHALL send the change to a refine when a claim changed its mark.

#### Scenario: The first slice waits for the check
- **WHEN** the text of `skills/slice-build/BEFORE-FIRST-SLICE.md` is read
- **THEN** it runs `context-record check --claims` before the first slice and names no `claims check` of `ledger.py`

#### Scenario: A claim that changed
- **WHEN** the same text is read for the case of a claim whose mark changed
- **THEN** it writes a later `claim` record for the new mark, writes no test, and names `/idea-to-code:idea <change>`

### Requirement: The build and the fix round ask through the record command
A design flaw that stops the build SHALL be a `question` written with `context-record add question` and a `stopped` event. An owner answer in the fix round that replaces a decision SHALL be a `question` with `replaces`.

#### Scenario: A design flaw stops the build
- **WHEN** the text of `skills/slice-build/FAILURES.md` is read
- **THEN** it writes the `question` for the flaw with `opened_by` naming the decision or the idea, and writes the `stopped` event

#### Scenario: The fix round asks its question
- **WHEN** the text of `skills/slice-build/FIX-ROUND.md` is read
- **THEN** it writes a `question` that names the replaced decision in `replaces`, and no call of `ledger.py replace`

### Requirement: The owner gates read the prints
The owner gates SHALL read the decisions of a change from `decisions.md` and the autonomy from `context-print autonomy`. An owner correction of a critical mark at the plan gate SHALL be a `critical` record or a `status` `dropped` written through `context-record`.

#### Scenario: The plan gate reads the decisions print
- **WHEN** the text of `skills/owner-gate/PLAN-GATE.md` is read
- **THEN** it opens the overview with `## Least confident` and the critical behaviours from `decisions.md`, and reads the autonomy with `context-print autonomy`

#### Scenario: The owner corrects a critical mark
- **WHEN** the same text is read for an owner correction at the plan gate
- **THEN** it writes the correction through `context-record add`, and prints `decisions.md` again in the same plan commit

### Requirement: Verify notes each lead of the debt log in the run's log
The text of the verify skill SHALL keep `findings.py`, `findings.yaml` and the debt log as the Verify change built them: a record of the kind lead or outside gets its debt entry from `findings.py`. For each debt entry that the report of a pass names under `## Leads` or `## Outside the change`, the text SHALL tell the agent to write one `lead` record in the run's log with `context-record add lead`, holding the why of the record as its text, its place as its file, its check as its `found_by`, the id of the debt entry in `debt`, and, when its place names a line, the commit of the pass as `read_at`. The same SHALL hold for a finding that the owner keeps after the third fix round, which gets its debt entry from `findings.py set --outcome kept`: every debt entry that Verify makes gets one note. A lead note SHALL take no status: the debt log holds the state of the lead.

#### Scenario: A lead with a debt entry
- **WHEN** the text of `skills/verify/SKILL.md` is read
- **THEN** it says to write a `lead` with `--debt` for each debt entry that the report of a pass names under `## Leads` or `## Outside the change`, and names the four fields

#### Scenario: A finding that the run fixes
- **WHEN** the same text is read for a finding that a fix round fixes
- **THEN** it writes no `lead` for it and no `status` on a lead

#### Scenario: A lead names its file and its finder
- **WHEN** a lead is written
- **THEN** the call holds `--file`, `--found-by`, `--debt` and, when the file names a line, `--read-at`, and `context-record add lead` exits 1 when `--file` or `--found-by` is missing, or when the file names a line and `--read-at` is missing

#### Scenario: A note is written once
- **WHEN** the same text is read for a debt id that a `Leads:` line of `context-print resume` names already
- **THEN** it writes no second note for it

### Requirement: The Verify end report lists the leads as findings.py prints them
The end report of Verify SHALL list the leads as `findings.py report` prints them, under `## Leads` and `## Outside the change`, each with its debt entry. It SHALL hold no lead card, run no `context-print leads` and commit no `docs/leads.md`: the owner picks up a lead from the debt log.

#### Scenario: A report with leads
- **WHEN** a verify pass ends with three leads
- **THEN** its report lists the three under `## Leads`, each with `Debt entry: D<n>`, and the end report holds no lead card

#### Scenario: A report with no lead
- **WHEN** a verify pass ends with no lead
- **THEN** the section `## Leads` of its report says `None.`, and the end report holds no lead card

#### Scenario: No list in the repo
- **WHEN** the text of `skills/verify/SKILL.md` is read
- **THEN** it names no `context-print leads`, no `context-output issue` and no `docs/leads.md`

### Requirement: The features of the changes released meanwhile run on the log
Each feature that the Build, Verify and Ship changes, and any other change released before this one, added on the old ledger SHALL work on the log, with no call of the old tool. The finding records of Verify and the debt log are no feature of the old ledger, and SHALL stay as the Verify change built them.

#### Scenario: A departure of a writer
- **WHEN** a writer of the build departs from a decision of the agent
- **THEN** the build writes a `decision` that names the old decision in `replaces`, and `context-print decisions` shows it under `## Changed in the build`

#### Scenario: A critical mark by a criterion of the test strategy
- **WHEN** the test strategy of the project names a criterion beyond the four built in, under `## Criteria of a critical behaviour`
- **THEN** `context-record add critical` accepts that criterion and writes the path of the document as `criterion_from`, and refuses one that neither list holds with exit 1 and the criteria it accepts

#### Scenario: A repo with no test strategy
- **WHEN** a session runs `context-record add critical --criterion "destructive operation"` in a repo whose `i2c.yaml` names no test strategy document
- **THEN** the exit code is 1, the output lists the four criteria, and nothing is written

#### Scenario: A finding record of Verify
- **WHEN** Verify writes a finding record
- **THEN** it writes it with `findings.py` into `findings.yaml`, a record of the kind lead or outside gets its debt entry, and no skill text writes a finding record through `context-record` or names `ledger.py`

#### Scenario: A reader of the decisions print
- **WHEN** the Verify or Ship change added a reader of `decisions.md`
- **THEN** that reader reads the file that `context-print decisions` prints, with the sections and columns of today

#### Scenario: The runbook road
- **WHEN** the change `runbook-road` has been built
- **THEN** its steps `runbook-capture`, `runbook-run` and `runbook-learn` and its finding records are written through `context-record`, and no text names `ledger.py finding`

### Requirement: The old ledger tool is removed
The plugin SHALL hold no `skills/ledger/` folder, no `maintainer/test_ledger*.py`, no `maintainer/test_keep_answer.py`, no `maintainer/fixtures/ledger/` and no `maintainer/fixtures/plannotator_fake/`. No skill, hook, doc, example or test SHALL name `ledger.py`, `questions.yaml` or `run.yaml`, apart from the converter and its tests, and the notes of the migration.

#### Scenario: The skill folder is gone
- **WHEN** the tree check runs on the plugin
- **THEN** it finds no `skills/ledger/` folder, and its list of skill folders names `context` and not `ledger`

#### Scenario: The old tests and fixtures are gone
- **WHEN** the files under `maintainer/` are listed
- **THEN** none of the old ledger tests and none of their fixtures stands there

#### Scenario: The skills hold no old call
- **WHEN** the tree check runs on the plugin
- **THEN** its check of the old ledger tool passes with no allow list, so no file under `skills/` or `hooks/`, no doc under `docs/reference/` and not `README.md` names `ledger.py`, `questions.yaml` or `run.yaml`, apart from the converter and the migration files

### Requirement: The reference docs describe the context system
The docs under `docs/reference/` and the `README.md` SHALL describe the log, the commands, the prints and the note of a lead in place of the question ledger, and SHALL name the key `global.capture.proposals`.

#### Scenario: The reference docs name no old call
- **WHEN** `docs/reference/README.md`, `idea.md`, `build.md` and `verify.md` are read
- **THEN** none names the question ledger, `ledger.py` or `idea-to-code:ledger`

#### Scenario: The reference docs name the commands
- **WHEN** `docs/reference/README.md` is read
- **THEN** it has a section on the log that names `idea-to-code:context`, the prints, the Inbox reader and the note of a lead

### Requirement: A whole run is tried live on the new commands
The change SHALL hold a record of one live trial of a whole run on the new commands, and the record SHALL give each part of the trial its verdict.

#### Scenario: The trial record names each part
- **WHEN** `evidence/trial.md` of the change folder is read
- **THEN** it names each of the six parts of the trial, A grill round, An answer typed in the chat, A resumed session, The write stage prints the decisions, A lead in Verify and The Verify end report, on one line with its verdict

### Requirement: The Inbox skill asks through the send command and reads with the reader
The text of `skills/inbox/SKILL.md` SHALL ask a round with `context-send ask`, and SHALL name no send of the output of `context-print cards`. It SHALL link the thread of the run with an `event` of the kind `thread` on the first send, which the session makes itself, and SHALL name `context-inbox read` as the read of the owner's answers.

#### Scenario: A round of questions
- **WHEN** the text of `skills/inbox/SKILL.md` is read
- **THEN** it runs `context-send ask` for a round, and names no send of the output of `context-print cards` and no `ledger.py cards`, `place` or `pull`

#### Scenario: The thread is linked
- **WHEN** the same text is read for the first send of a run
- **THEN** it writes `context-record add event --kind thread` with the thread id and the name, before the first `context-send` of the run
