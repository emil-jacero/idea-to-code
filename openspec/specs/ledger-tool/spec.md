# ledger-tool Specification

## Purpose

Defines the script that writes and checks the question ledger and the events of a run, so that the form holds by construction, each decision carries its prediction and its why, and a question can go to the Plannotator Inbox and its answer come back with no copy by hand.

## Requirements

### Requirement: The tool is one script run by its path
The plugin SHALL hold the script `skills/ledger/ledger.py` and the skill `skills/ledger/SKILL.md` that names it. The script SHALL need only `python3` and a YAML parser. A skill SHALL run it by its path in the plugin folder, and no harness SHALL need a hook, a server or a placeholder to run it. The script SHALL exit 0 when the command did its work, 1 when it refused the command or found a failure in the ledger, and 2 when the call is wrong or the file it needs is missing.

#### Scenario: The tool runs by its path
- **WHEN** a session runs `python3 skills/ledger/ledger.py check --run <folder>` on a run folder that holds a ledger made by the tool
- **THEN** the exit code is 0 and the output says that the ledger is sound

#### Scenario: A wrong call
- **WHEN** a session runs a command with an option that the command does not have
- **THEN** the exit code is 2, the output names the option, and no file changes

#### Scenario: No run folder
- **WHEN** a session runs `check` on a folder that holds no ledger
- **THEN** the exit code is 2 and the output names the missing file

### Requirement: Every write is in the strict form
Each write of the tool SHALL write each text value in double quotes, SHALL write the whole file to a temporary file and rename it, and SHALL parse the file again before it reports success. A write that fails SHALL leave the earlier file as it was.

#### Scenario: A value with a colon and a quote
- **WHEN** `ask` gets a question that holds `: `, ` #` and a double quote
- **THEN** the ledger parses, and the entry holds the question word for word

#### Scenario: A write that fails
- **WHEN** a command is refused
- **THEN** the ledger and its hash file are byte for byte the same as before the command

### Requirement: A ledger starts with init
`init` SHALL create `questions.yaml` in the run folder with the idea, an empty `idea_history`, an empty `claims` list and an empty `entries` list. It SHALL refuse when the file exists.

#### Scenario: A new ledger
- **WHEN** a session runs `init` with an idea on a run folder that holds no ledger
- **THEN** `questions.yaml` and `questions.yaml.sha256` exist, and `check` exits 0

#### Scenario: A ledger exists
- **WHEN** a session runs `init` on a run folder that holds a ledger
- **THEN** the exit code is 1, and the ledger is not changed

### Requirement: A question is written before it is shown, with both predictions
`ask` SHALL write the entry with the status `open` and SHALL print the question only after the write. It SHALL print the question in the form of the grilling skill, with the options in the same order and the same recommendation as the entry. It SHALL refuse a question that lacks the predicted answer or the predicted outcome. The predicted outcome MAY be `none`. An entry of the phase `build` or `verify` that replaces another entry MAY hold no prediction.

#### Scenario: A question with both predictions
- **WHEN** a session runs `ask` with a question, its options, a recommendation, a reason and both predictions
- **THEN** the ledger holds an open entry with those values and a time from the clock
- **AND** the output holds the same question and the same options

#### Scenario: A question with no prediction
- **WHEN** a session runs `ask` with no predicted answer
- **THEN** the exit code is 1, the output names the missing prediction, and the ledger holds no new entry

#### Scenario: The outcome is none
- **WHEN** a session runs `ask` with the predicted outcome `none` and a predicted answer
- **THEN** the ledger holds the entry

#### Scenario: A replacing entry in build
- **WHEN** a session runs `ask` with the phase `build`, `--replaces` and no prediction
- **THEN** the ledger holds the entry with both predictions `null`

### Requirement: Each entry holds a type
Each entry written by the tool SHALL hold `type: decision`. `check` SHALL accept no other type.

#### Scenario: A new entry
- **WHEN** `ask` or `choice` writes an entry
- **THEN** the entry holds `type: decision`

#### Scenario: Another type
- **WHEN** `check` runs on a ledger with an entry of `type: want`
- **THEN** the exit code is 1 and the output names the entry and the accepted type

### Requirement: An owner answer holds its why
`answer` SHALL take the time from the clock and SHALL set the status `settled`. It SHALL refuse a second answer. An answer with `--by owner` SHALL hold a why. When the owner picked the recommended option with no note, the why SHALL be the reason of the entry, marked as taken from the recommendation. `answer --by owner` SHALL refuse any other owner answer with no why. An answer with `--by delegated` MAY hold no why.

#### Scenario: An owner answer with a why
- **WHEN** a session runs `answer --by owner` with a choice and a why
- **THEN** the entry is settled, and its answer holds the choice, the why and the time

#### Scenario: The recommendation with no note
- **WHEN** a session runs `answer --by owner` with the recommended choice and no why, and says that the owner gave no note
- **THEN** the why of the answer is the reason of the entry, marked as taken from the recommendation

#### Scenario: Another option with no why
- **WHEN** a session runs `answer --by owner` with a choice that is not the recommended one and no why
- **THEN** the exit code is 1, the output asks for the why, and the entry stays open

#### Scenario: A second answer
- **WHEN** a session runs `answer` on a settled entry
- **THEN** the exit code is 1 and the entry is not changed

#### Scenario: The owner answers in words
- **WHEN** a session runs `answer` with the choice `other`, the words of the owner and a why
- **THEN** the answer holds the choice `other` and the words

### Requirement: A choice of the agent is an entry
`choice` SHALL write a settled entry of `kind: choice`, with the options weighed, the pick, and `by: agent`. With `--by rule` it SHALL require the file that holds the rule. It SHALL write no predicted answer, and SHALL require the predicted outcome.

#### Scenario: A choice of the agent
- **WHEN** a session runs `choice` with options, a pick and a predicted outcome
- **THEN** the entry is settled with `by: agent` and its predicted answer is `null`

#### Scenario: A choice by a rule with no rule file
- **WHEN** a session runs `choice --by rule` with no rule file
- **THEN** the exit code is 1 and the ledger holds no new entry

### Requirement: An answer writes its thoughts, evidence and outcome document
`answer`, `choice` and `replace` SHALL take the options `--thoughts`, `--evidence` and `--leads-to`, and SHALL write their values to the fields `thoughts`, `evidence` and `leads_to` of the entry that holds the answer. With none of these options, the entry SHALL hold `thoughts: null`, `evidence: null` and `leads_to: none`.

#### Scenario: An answer with thoughts, evidence and a document
- **WHEN** a session runs `answer --by owner` with a choice, a why, `--thoughts`, `--evidence evidence/01-retry-backoff` and `--leads-to adr`
- **THEN** the entry holds the three values, and `check` exits 0

#### Scenario: An answer with none of the three options
- **WHEN** a session runs `answer`, `choice` or `replace` with none of the three options
- **THEN** the entry holds `thoughts: null`, `evidence: null` and `leads_to: none`

### Requirement: An evidence path is relative to the ledger
`--evidence` SHALL be a path relative to the folder that holds the ledger. The tool SHALL refuse an absolute path and change no file. `--leads-to` SHALL take only a value that `check` accepts for `leads_to`.

#### Scenario: An absolute evidence path
- **WHEN** a session runs `answer` or `choice` with `--evidence` set to an absolute path
- **THEN** the exit code is 1, and the ledger and its hash file are byte for byte the same

### Requirement: The idea changes with its history
`idea` SHALL set the idea of the ledger to the new wording, and SHALL append the old wording as the last item of `idea_history`. It SHALL change no entry and no claim, and SHALL refuse an empty wording.

#### Scenario: The idea changes
- **WHEN** a session runs `idea` with a new wording
- **THEN** the ledger holds the new wording as its idea, and the old wording is the last item of `idea_history`

#### Scenario: An empty idea
- **WHEN** a session runs `idea` with an empty wording
- **THEN** the exit code is 1 and the ledger is not changed

### Requirement: A run takes a new name
`rename` SHALL set `name` in `run.yaml` to the new name, word for word. It SHALL keep `created` and every event as they were, and SHALL append no event. `event` SHALL append after a rename as before.

#### Scenario: The run is renamed
- **WHEN** a session runs `rename` with a new name on a run folder that holds `run.yaml`
- **THEN** `name` holds the new name, and `created` and every event are the same as before

### Requirement: Nothing is deleted
`replace` SHALL write a new entry with `replaces`, and SHALL set the status of the old entry to `replaced`. `drop` SHALL set the status of an open entry to `dropped`. No command SHALL delete an entry, and no command SHALL change the answer of a settled entry.

#### Scenario: An answer is replaced
- **WHEN** a session runs `replace` on a settled entry with a new question
- **THEN** the old entry has the status `replaced` and its answer is unchanged
- **AND** the new entry holds `replaces` with the id of the old entry

#### Scenario: A question is dropped
- **WHEN** a session runs `drop` on an open entry
- **THEN** its status is `dropped`

#### Scenario: A drop of a settled entry
- **WHEN** a session runs `drop` on a settled entry
- **THEN** the exit code is 1 and the entry is not changed

### Requirement: A hand edit of the ledger is found
After each write the tool SHALL write the SHA-256 of the ledger to `questions.yaml.sha256` beside it. `check` SHALL fail when the file does not match the hash.

#### Scenario: The ledger is as the tool left it
- **WHEN** `check` runs on a ledger that no command has changed since its last write
- **THEN** the exit code is 0

#### Scenario: The ledger was edited by hand
- **WHEN** a person changes one word of the ledger with an editor and `check` runs
- **THEN** the exit code is 1 and the output says that the file changed outside the tool

#### Scenario: The hash file is missing
- **WHEN** `check` runs on a ledger in the strict form with no hash file
- **THEN** the exit code is 1 and the output names the hash file

### Requirement: The check finds a broken ledger
`check` SHALL fail on an unknown value of `phase`, `scope`, `kind`, `status`, `type` or `leads_to`, on an id that stands twice, and on `opened_by` or `replaces` that names no entry. The values of `phase` SHALL be `idea`, `build` and `verify`, and `check` SHALL also accept `explore` and `propose` in a ledger written before the Idea phase existed.

#### Scenario: A duplicate id
- **WHEN** `check` runs on a ledger in which two entries hold the id `dup`
- **THEN** the exit code is 1 and the output names `dup`

#### Scenario: An old ledger with the phase explore
- **WHEN** `check` runs on a ledger whose entries hold `phase: explore` and `phase: propose`
- **THEN** the exit code is 0

### Requirement: The check finds a broken history
`check` SHALL fail on a replaced entry with no successor, on a status move other than open to settled, dropped or replaced, on an answer time earlier than the time asked, and on `by: rule` with no `rule`. A missing prediction, a missing why or a missing `evidence` key on an entry from the old form SHALL be a warning that leaves the exit code 0.

#### Scenario: A replaced entry with no successor
- **WHEN** an entry has the status `replaced` and no entry holds `replaces` with its id
- **THEN** the exit code is 1 and the output names the entry

#### Scenario: An old entry with no prediction
- **WHEN** `check` runs on a ledger rewritten from the old form that holds a question with no prediction
- **THEN** the exit code is 0 and the output holds a warning that names the entry

### Requirement: Claims are written with git facts
`claim add` SHALL write a claim with its text, its mark, its source and the commit of the checkout as `read_at`. `claim update` SHALL record a new lookup of a claim, and SHALL report a changed mark.

#### Scenario: The mark changes
- **WHEN** a session runs `claim update` with a mark that differs from the old one
- **THEN** the output names the claim with its old and its new mark

### Requirement: Claims are checked with git
`claims check` SHALL run `git ls-files --error-unmatch` and then `git diff --quiet <read_at>` on the file of each claim, and SHALL list each claim that needs a new lookup: an untracked file, a changed file, and a `read_at` that the repo does not hold. A claim whose source is the folder of a side step SHALL keep its mark.

#### Scenario: A tracked file is unchanged
- **WHEN** the source file of a claim is tracked and equals the file at `read_at`
- **THEN** `claims check` lists no claim

#### Scenario: A tracked file changed
- **WHEN** the source file of a claim differs from the file at `read_at`
- **THEN** `claims check` exits 1 and lists the claim

#### Scenario: An untracked source
- **WHEN** the source file of a claim is not tracked by git
- **THEN** `claims check` lists the claim at every run

#### Scenario: A commit that the repo does not hold
- **WHEN** the `read_at` of a claim names no commit of the repo
- **THEN** `claims check` lists the claim

### Requirement: An open ledger is rewritten in the strict form
On its first write, the tool SHALL rewrite an open ledger that is not in the strict form in the strict form: the same entries and values, text in double quotes, `type: decision` on each entry and a hash file. The tool SHALL NOT change a ledger inside `openspec/changes/archive/`.

#### Scenario: An open ledger in the old form
- **WHEN** a session runs a write command on a ledger with plain and single-quoted values
- **THEN** every entry and value is the same after the rewrite, each text value is in double quotes, and the hash file exists

#### Scenario: An archived ledger
- **WHEN** a session runs a write command on a ledger inside `openspec/changes/archive/`
- **THEN** the exit code is 1 and the file is byte for byte the same

### Requirement: The tool appends the events of a run
`event` SHALL append one event of the step `idea`, `build` or `verify` and the kind `started`, `ended` or `stopped` to `run.yaml`, with the time from the clock and a note. It SHALL refuse the step `explore` or `propose` for a new event, and SHALL accept `run.yaml` of an earlier run that holds events of those steps. It SHALL require a note for `stopped`. It SHALL change no earlier event, and it SHALL create `run.yaml` with the name and the creation time when none exists.

#### Scenario: A step starts
- **WHEN** a session runs `event --step idea --event started` on a run folder with no `run.yaml`
- **THEN** `run.yaml` holds the name, the creation time and one event `started`

#### Scenario: A step stops without a note
- **WHEN** a session runs `event --event stopped` with no note
- **THEN** the exit code is 1 and `run.yaml` is not changed

#### Scenario: The events stay
- **WHEN** a session appends a second event
- **THEN** the first event is the same, and the new event is the last one

#### Scenario: An old step is refused for a new event
- **WHEN** a session runs `event --step explore --event started`
- **THEN** the exit code is 2 and `run.yaml` is not changed

#### Scenario: An old run.yaml takes a new event
- **WHEN** a session runs `event --step idea --event started` on a run folder whose `run.yaml` holds events of the steps `explore` and `propose`
- **THEN** the old events are the same, and the new event is the last one

### Requirement: A question can go to the Inbox
`ask --via inbox` SHALL write the entry first. It SHALL then send a Plannotator question block built from the same entry, with the options in their natural order and `Recommended: <label>` on its own line after them, by `plannotator inbox call send_message`. The tool SHALL send nothing unless the command asks for it.

#### Scenario: A question goes to the Inbox
- **WHEN** a session runs `ask --via inbox` with a plannotator that accepts the send
- **THEN** the message holds the question and the same options as the entry

#### Scenario: A question asked in the chat
- **WHEN** a session runs `ask` with no `--via`
- **THEN** the entry holds `asked_in` with `via: chat`, and no call to `plannotator` is made

### Requirement: The entry records where it was asked
After a send, the entry SHALL hold `asked_in` with `via: inbox`, the message id and the key that the send returned. When `plannotator` is missing or refuses the send, the tool SHALL exit 1 and leave the entry open with `via: chat`.

#### Scenario: The send is recorded
- **WHEN** the send succeeds
- **THEN** the entry holds `asked_in` with `via: inbox`, the message id and the key

#### Scenario: Plannotator is missing
- **WHEN** a session runs `ask --via inbox` and no `plannotator` is on the PATH
- **THEN** the exit code is 1, the entry is open with `via: chat`, and the output tells the session to ask the question in the chat

### Requirement: A pull reads the answers from the Inbox
`pull` SHALL read, with `plannotator inbox call read_thread`, the thread of each open entry that holds `asked_in` with `via: inbox`, and SHALL match each question by the stored message id and key. A selected label SHALL map back to its letter, and a note on it SHALL be the why. An "Other" or text answer SHALL give the choice `other` with the words. A skipped or unanswered question SHALL stay open. The time of the answer SHALL be the time that Plannotator gives.

#### Scenario: A selected option with a note
- **WHEN** the owner picked a non-recommended option with a note in the Inbox and `pull` runs
- **THEN** the entry is settled with the chosen option and the note as the why

#### Scenario: An Other answer
- **WHEN** the owner answered in words that pick no option
- **THEN** the entry holds the choice `other` and the words

#### Scenario: A question that is skipped
- **WHEN** the owner skipped the question
- **THEN** the entry stays open

#### Scenario: The schema of the Inbox changed
- **WHEN** a reply of `read_thread` holds none of the fields that `pull` reads
- **THEN** the exit code is 1, the output names the missing field, and no entry changes

### Requirement: A pull keeps the rule of the why
A selected label with no note SHALL give the marked why when it is the recommended option. For any other option the entry SHALL stay open, and `pull` SHALL list it as needing a why.

#### Scenario: The recommendation with no note
- **WHEN** the owner picked the recommended option with no note and `pull` runs
- **THEN** the entry is settled, and its why is the marked reason of the recommendation

#### Scenario: Another option with no note
- **WHEN** the owner picked an option that is not the recommended one, with no note
- **THEN** the entry stays open and the output lists it as needing a why

### Requirement: A lint finds ledger ids in change files
`lint <change folder>` SHALL read the ledger of the change folder and take the id of each entry and each claim. It SHALL search `proposal.md`, `design.md`, `tasks.md` and each spec of the change for each id as a whole word. It SHALL exit 1 and list each hit with its file and line when it finds one, and SHALL exit 0 when it finds none. It SHALL NOT read the ledger itself or the folder `evidence/`.

#### Scenario: A clean change folder
- **WHEN** no change file names an id of the ledger and `lint` runs
- **THEN** the exit code is 0

#### Scenario: An id in a change file
- **WHEN** `design.md` names the id of an entry as a word and `lint` runs
- **THEN** the exit code is 1 and the output names `design.md` and the line

#### Scenario: A claim id in a change file
- **WHEN** a spec of the change names the id of a claim and `lint` runs
- **THEN** the exit code is 1 and the output names the spec file and the line

#### Scenario: A change folder with no ledger
- **WHEN** `lint` runs on a folder that holds no ledger
- **THEN** the exit code is 2 and the output names the missing file

### Requirement: A question needs its background and a pro and a con per option
`ask` SHALL take the background of the question, a pro and a con for each option, and optionally the stakes with what the question stops or holds up. It SHALL refuse a question with no background, an option with no pro or no con, and a stop or a hold-up with no stakes, SHALL exit 1 and SHALL write nothing. `ask` SHALL print the chat form of the question with the background and the pro and the con of each option.

#### Scenario: A question with no background
- **WHEN** a session runs `ask` with two options, their pros and cons, and no background
- **THEN** the exit code is 1, the output names the background, and the ledger is not changed

### Requirement: The tool builds the question cards of a round
`cards` SHALL print one message body that holds one question block for each open entry of the ledger that is not yet sent to the Inbox, in the order of the entries. Each block SHALL be built only from the ledger, in the form of a question block that the inbox skill gives. `cards` SHALL send nothing and SHALL change no file.

#### Scenario: The cards of a round
- **WHEN** a session runs `cards` on a ledger with two open entries that are not yet sent
- **THEN** the output holds two question blocks, each with the background, plain labels with no letter, `Pros:` and `Cons:` lines, a `Recommended:` line and a `Why:` line, and no label that holds the word "recommended"
- **AND** no call to `plannotator` is made, and the ledger is not changed

#### Scenario: A round with one sent entry
- **WHEN** a session runs `cards` on a ledger with two open entries, one of which holds `asked_in` with `via: inbox`
- **THEN** the output holds one question block, for the entry that is not yet sent

### Requirement: The place of a question is recorded
`place` SHALL record, for one open entry, the message id and the question key that the send of the session returned, as `asked_in` with `via: inbox`. It SHALL refuse an id that names no entry and an entry that is not open, SHALL exit 1 and SHALL change no file.

#### Scenario: The place of a question
- **WHEN** a session runs `place` for an open entry with a message id and a key
- **THEN** the entry holds `asked_in` with `via: inbox`, that message id and that key
- **AND** a later `pull` reads the thread of that message

#### Scenario: The place of an unknown entry
- **WHEN** a session runs `place` with an id that names no entry
- **THEN** the exit code is 1, the output names the id, and the ledger is not changed

### Requirement: A pull saves the thread
Each `pull` SHALL save the full read of each thread that it read, as one file per thread under `inbox/` in the run folder, named by the id of the thread, and SHALL replace the file of an earlier pull. It SHALL write no such file into the repo or into the change folder.

#### Scenario: A pull saves the thread
- **WHEN** `pull` reads a thread that holds an answered question
- **THEN** the run folder holds `inbox/<thread id>.json` with the full read of that thread

#### Scenario: The saved thread stays out of the repo
- **WHEN** `pull` runs for a run whose ledger stands in the change folder
- **THEN** the saved thread stands in the run folder, and the checkout holds no new file

### Requirement: A pull settles only a sent answer
`pull` SHALL settle an entry only when its question in the thread has the state `sent`. A pick that the owner saved and did not send SHALL leave the entry open.

#### Scenario: A pick saved and not sent
- **WHEN** the owner picked an option in the Inbox and did not send the reply, and `pull` runs
- **THEN** the entry stays open

#### Scenario: A sent pick
- **WHEN** the owner picked the recommended option and sent the reply, and `pull` runs
- **THEN** the entry is settled with that option

### Requirement: An event names the session that wrote it
`event` SHALL write the id of the session into the event that it appends, as `session`. It SHALL take the id from the environment variable `CLAUDE_CODE_SESSION_ID`, and SHALL write `null` when that variable is not set or is empty. It SHALL append to a run file whose earlier events hold no `session`, and SHALL leave those events as they are.

#### Scenario: An event names its session
- **WHEN** a session runs `event` with `CLAUDE_CODE_SESSION_ID` set to an id
- **THEN** the new event holds that id as `session`

#### Scenario: No session is known
- **WHEN** a session runs `event` with no `CLAUDE_CODE_SESSION_ID`
- **THEN** the new event holds `session: null`

#### Scenario: A run file from before the session field
- **GIVEN** a `run.yaml` whose events hold no `session`
- **WHEN** a session runs `event` with `CLAUDE_CODE_SESSION_ID` set to an id
- **THEN** the earlier events are the same, and the new event holds that id as `session`
- **AND** `rename` and `autonomy set` still work on that file

### Requirement: A new write names the phase idea
`ask`, `choice` and `replace` SHALL take `idea`, `build` or `verify` as `--phase`. They SHALL refuse `explore` and `propose` for a new write, SHALL exit 2 and SHALL write nothing. A ledger that holds an entry of the phase `explore` or `propose` SHALL stay valid, and its entries SHALL be read as entries of the Idea phase.

#### Scenario: A question in the Idea phase
- **WHEN** a session runs `ask --phase idea` with a complete question
- **THEN** the ledger holds an open entry with `phase: idea`

#### Scenario: An old phase for a new write
- **WHEN** a session runs `ask --phase explore` with a complete question
- **THEN** the exit code is 2, the output names the phase, and the ledger holds no new entry

### Requirement: The settled command finds the open entries
`settled --run <run folder>` SHALL read the ledger of the run folder and exit 0 when no entry holds the status `open`. It SHALL exit 1 and list each open entry when one or more are open. It SHALL write nothing. It SHALL exit 2 and name the missing file when the run folder holds no `questions.yaml`.

#### Scenario: No entry is open
- **WHEN** a session runs `settled --run <run folder>` on a temporary run folder whose entries are all settled, dropped or replaced
- **THEN** the exit code is 0

#### Scenario: Two entries are open
- **WHEN** a session runs `settled --run <run folder>` on a run folder with two open entries
- **THEN** the exit code is 1 and the output lists both entries
- **AND** `questions.yaml` and its hash file are byte for byte the same

#### Scenario: No ledger
- **WHEN** a session runs `settled --run <run folder>` on a run folder with no `questions.yaml`
- **THEN** the exit code is 2 and the output names the missing file
