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
`init` SHALL create `questions.yaml` in the run folder with the idea, an empty `idea_history`, an empty `claims` list, an empty `critical` list and an empty `entries` list. It SHALL refuse when the file exists.

#### Scenario: A new ledger
- **WHEN** a session runs `init` with an idea on a run folder that holds no ledger
- **THEN** `questions.yaml` and `questions.yaml.sha256` exist, and `check` exits 0

#### Scenario: A ledger exists
- **WHEN** a session runs `init` on a run folder that holds a ledger
- **THEN** the exit code is 1, and the ledger is not changed

#### Scenario: A new ledger holds an empty list of marks
- **WHEN** a session runs `init` and then `decisions` on a run folder
- **THEN** the ledger holds an empty list `critical`, and the decisions file says that no behaviour of the change is marked as critical

### Requirement: A question is written before it is shown, with both predictions
`ask` SHALL write the entry with the status `open` and SHALL print the question only after the write. It SHALL print the question in the form of the grilling skill, with the options in the same order and the same recommendation as the entry. It SHALL refuse a question that lacks the predicted answer or the predicted outcome. The predicted outcome MAY be `none`. An entry of the phase `build` or `verify` that replaces another entry MAY hold no prediction.

#### Scenario: A question with both predictions
- **WHEN** a session runs `ask` with a question, its parent, its options, a recommendation, a reason and both predictions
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
`answer` SHALL take the time from the clock and SHALL set the status `settled`. It SHALL refuse a second answer. An answer with `--by owner` SHALL hold a why, except on a multi-choice card. When the owner picked the recommended option with no note, the why SHALL be the reason of the entry, marked as taken from the recommendation. `answer --by owner` SHALL refuse any other owner answer with no why. An answer with `--by delegated` MAY hold no why.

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
- **WHEN** a session runs `choice` with its parent, two options, a pick, a reason for the option that was not picked, and a predicted outcome
- **THEN** the entry is settled with `by: agent` and its predicted answer is `null`

#### Scenario: A choice by a rule with no rule file
- **WHEN** a session runs `choice --by rule` with no rule file
- **THEN** the exit code is 1 and the ledger holds no new entry

### Requirement: An answer writes its thoughts, evidence and outcome document
`answer`, `choice` and `replace` SHALL take the options `--thoughts`, `--evidence` and `--leads-to`, and SHALL write their values to the fields `thoughts`, `evidence` and `leads_to` of the entry that holds the answer. `--leads-to` SHALL take `rule`, for an answer that the owner kept as a rule of the repo, beside the values that it took before. With none of these options, the entry SHALL hold `thoughts: null`, `evidence: null` and `leads_to: none`.

#### Scenario: An answer with thoughts, evidence and a document
- **WHEN** a session runs `answer --by owner` with a choice, a why, `--thoughts`, `--evidence evidence/01-retry-backoff` and `--leads-to adr`
- **THEN** the entry holds the three values, and `check` exits 0

#### Scenario: An answer with none of the three options
- **WHEN** a session runs `answer`, `choice` or `replace` with none of the three options
- **THEN** the entry holds `thoughts: null`, `evidence: null` and `leads_to: none`

#### Scenario: An answer that became a rule
- **WHEN** a session runs `answer --by owner` with `--leads-to rule`
- **THEN** the entry holds `leads_to: rule`, and `check` exits 0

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
`check` SHALL fail on an unknown value of `phase`, `scope`, `kind`, `status`, `type` or `leads_to`, on an id that stands twice, on `replaces` that names no entry, and on `opened_by` that names neither an entry nor the word `idea`. The values of `phase` SHALL be `idea`, `build`, `verify` and `ship`, and `check` SHALL also accept `explore` and `propose` in a ledger written before the Idea phase existed.

#### Scenario: A duplicate id
- **WHEN** `check` runs on a ledger in which two entries hold the id `dup`
- **THEN** the exit code is 1 and the output names `dup`

#### Scenario: An old ledger with the phase explore
- **WHEN** `check` runs on a ledger whose entries hold `phase: explore` and `phase: propose`
- **THEN** the exit code is 0

#### Scenario: A parent that no entry holds
- **WHEN** `check` runs on a ledger in which one entry holds an `opened_by` that is neither the id of an entry nor the word `idea`
- **THEN** the exit code is 1 and the output names the entry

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
`event` SHALL append one event of the step `idea`, `build`, `verify` or `ship` and the kind `started`, `ended` or `stopped` to `run.yaml`, with the time from the clock and a note. It SHALL refuse the step `explore` or `propose` for a new event, and SHALL accept `run.yaml` of an earlier run that holds events of those steps. It SHALL require a note for `stopped`. It SHALL change no earlier event, and it SHALL create `run.yaml` with the name and the creation time when none exists.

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

#### Scenario: Ship starts
- **WHEN** a session runs `event --step ship --event started` on a run folder
- **THEN** `run.yaml` holds one more event `started` of the step `ship`, and the earlier events are the same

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
On an entry of the kind `question`, a selected label with no note SHALL give the marked why when it is the recommended option. For any other option the entry SHALL stay open, and `pull` SHALL list it as needing a why. The rule SHALL NOT hold for an entry of the kind `multi`, which `pull` settles with its picks, with a note or with none.

#### Scenario: The recommendation with no note
- **WHEN** the owner picked the recommended option with no note and `pull` runs
- **THEN** the entry is settled, and its why is the marked reason of the recommendation

#### Scenario: Another option with no note
- **WHEN** the owner picked an option that is not the recommended one, with no note
- **THEN** the entry stays open and the output lists it as needing a why

### Requirement: A lint finds ledger ids in change files
`lint <change folder>` SHALL read the ledger of the change folder and take the id of each entry and each claim. It SHALL search `proposal.md`, `design.md`, `tasks.md`, `decisions.md` and each spec of the change for each id as a whole word. It SHALL exit 1 and list each hit with its file and line when it finds one, and SHALL exit 0 when it finds none. It SHALL NOT read the ledger itself or the folder `evidence/`.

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

#### Scenario: An id in the decisions file
- **WHEN** the reason of an entry names the id of another entry, `decisions` has printed the file, and `lint` runs
- **THEN** the exit code is 1 and the output names `decisions.md` and the line

### Requirement: A question needs its background and a pro and a con per option
`ask` with no `--multi` SHALL take the background of the question, a pro and a con for each option, and optionally the stakes with what the question stops or holds up. It SHALL refuse a question with no background, an option with no pro or no con, and a stop or a hold-up with no stakes, SHALL exit 1 and SHALL write nothing. `ask` SHALL print the chat form of the question with the background and the pro and the con of each option. `ask --multi` SHALL take no pro and no con.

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
`ask`, `choice` and `replace` SHALL take `idea`, `build`, `verify` or `ship` as `--phase`. They SHALL refuse `explore` and `propose` for a new write, SHALL exit 2 and SHALL write nothing. A ledger that holds an entry of the phase `explore` or `propose` SHALL stay valid, and its entries SHALL be read as entries of the Idea phase.

#### Scenario: A question in the Idea phase
- **WHEN** a session runs `ask --phase idea` with a complete question
- **THEN** the ledger holds an open entry with `phase: idea`

#### Scenario: An old phase for a new write
- **WHEN** a session runs `ask --phase explore` with a complete question
- **THEN** the exit code is 2, the output names the phase, and the ledger holds no new entry

#### Scenario: A question in Ship
- **WHEN** a session runs `ask --phase ship` with a complete question
- **THEN** the ledger holds an open entry with `phase: ship`

### Requirement: The settled command finds the open entries
`settled --run <run folder>` SHALL read the ledger of the run folder and exit 0 when no entry holds the status `open` and no settled entry holds a `second_look`. It SHALL exit 1 and list each such entry otherwise, and SHALL say for each whether it is open or waits for a second look. It SHALL write nothing. It SHALL exit 2 and name the missing file when the run folder holds no `questions.yaml`.

#### Scenario: No entry is open
- **WHEN** a session runs `settled --run <run folder>` on a temporary run folder whose entries are all settled, dropped or replaced, and none holds a `second_look`
- **THEN** the exit code is 0

#### Scenario: Two entries are open
- **WHEN** a session runs `settled --run <run folder>` on a run folder with two open entries
- **THEN** the exit code is 1 and the output lists both entries
- **AND** `questions.yaml` and its hash file are byte for byte the same

#### Scenario: No ledger
- **WHEN** a session runs `settled --run <run folder>` on a run folder with no `questions.yaml`
- **THEN** the exit code is 2 and the output names the missing file

#### Scenario: An entry waits for a second look
- **WHEN** a session runs `settled --run <run folder>` on a run folder with no open entry and one settled entry that holds a `second_look`
- **THEN** the exit code is 1 and the output lists that entry as waiting for a second look

#### Scenario: A kept entry no longer waits
- **WHEN** a session runs `keep` on the one marked entry of a run folder and then `settled`
- **THEN** the exit code is 0

### Requirement: Every new entry names its parent
`ask` and `choice` SHALL take the option `--opened-by`, with the id of an entry of the ledger or the word `idea`, and SHALL write its value to the field `opened_by` of the new entry. The word `idea` SHALL stand for an entry that the idea itself opened. `choice`, and `ask` with no `--replaces`, SHALL exit 1 and write nothing when the option is missing.

#### Scenario: A question with no parent is refused
- **WHEN** a session runs `ask` with every other option that it needs and no `--opened-by`
- **THEN** the exit code is 1 and the output names `--opened-by`
- **AND** `questions.yaml` and its hash file are byte for byte the same

#### Scenario: A first question names the idea
- **WHEN** a session runs `ask --opened-by idea` on a ledger with no entry
- **THEN** the new entry holds `opened_by: idea`

#### Scenario: A choice names its parent
- **WHEN** a session runs `choice --opened-by` with the id of a settled entry
- **THEN** the new entry holds that id in `opened_by`

#### Scenario: A choice with no parent is refused
- **WHEN** a session runs `choice` with every other option that it needs and no `--opened-by`
- **THEN** the exit code is 1 and the ledger holds no new entry

#### Scenario: A parent that is no entry
- **WHEN** a session runs `choice --opened-by` with an id that no entry of the ledger holds
- **THEN** the exit code is 1 and the output names the id

### Requirement: A replacing entry takes the parent of the old entry
`replace` SHALL take the option `--opened-by` in the same form. An entry that replaces another, written by `replace` or by `ask` with `--replaces`, SHALL take the `opened_by` of the entry that it replaces when no `--opened-by` is given, also when that entry holds none.

#### Scenario: A replace with no parent named
- **WHEN** a session runs `replace` with no `--opened-by` on a settled entry whose `opened_by` names another entry
- **THEN** the new entry holds the same `opened_by` as the entry that it replaces

#### Scenario: A replace with a parent of its own
- **WHEN** a session runs `replace --opened-by` with the id of a third entry
- **THEN** the new entry holds the id of the third entry in `opened_by`

#### Scenario: A question asked again takes the parent
- **WHEN** a session runs `ask` with the phase `build`, `--replaces` with the id of a settled entry, and no `--opened-by`
- **THEN** the new entry holds the same `opened_by` as the entry that it names in `replaces`

### Requirement: A ledger from before stays valid
`check` SHALL accept the word `idea` as a value of `opened_by`. It SHALL accept an entry that holds no `opened_by`, as the entries of a ledger from before hold none.

#### Scenario: A ledger from before still passes the check
- **WHEN** `check` runs on a ledger whose entries hold no `opened_by`
- **THEN** the exit code is 0

#### Scenario: A ledger whose first entry names the idea
- **WHEN** `check` runs on a ledger whose first entry holds `opened_by: idea`
- **THEN** the exit code is 0

### Requirement: A replaced decision marks what it opened
When an entry that replaces another entry is settled with another answer than the replaced entry held, the tool SHALL write the id of the replacing entry to the field `second_look` of each settled entry whose `opened_by` names the replaced entry, or names an entry that the replaced entry itself replaced, back through every earlier replacement of the same decision. It SHALL NOT change the status or the answer of a marked entry.

#### Scenario: Another answer marks the entries below
- **WHEN** a settled entry has opened two settled entries, and a session replaces it with an entry that is settled with another answer
- **THEN** each of the two entries holds `second_look` with the id of the replacing entry
- **AND** the status and the answer of each are unchanged

#### Scenario: Only the entries that the replaced entry opened are marked
- **WHEN** a settled entry is replaced by another answer, and a third entry names one of its marked children in `opened_by`
- **THEN** the third entry holds no `second_look`

#### Scenario: A decision replaced twice marks what its first entry opened
- **WHEN** a settled entry has opened one settled entry, a session replaces it with an entry that is settled with the same answer, and then replaces that entry with an entry that is settled with another answer
- **THEN** the entry that the first entry opened holds `second_look` with the id of the last replacing entry

### Requirement: The same answer marks nothing
When the replacing entry is settled with the same choice in the same words as the replaced entry held, the tool SHALL mark no entry. The tool SHALL write the marks in the call that settles the replacing entry: `replace` with an answer, `answer` or `pull`.

#### Scenario: The same answer marks nothing
- **WHEN** a session replaces a settled entry that has opened one settled entry, and the replacing entry is settled with the same choice in the same words
- **THEN** no entry holds a `second_look`

#### Scenario: The mark comes with the answer
- **WHEN** a session runs `replace` with no answer on a settled entry that has opened one settled entry, and then runs `answer` on the replacing entry with another choice
- **THEN** the entry below holds no `second_look` after `replace`, and holds it after `answer`

### Requirement: The agent keeps a marked choice with a reason
`keep --run <run folder> --id <id> --why <text>` SHALL take the mark off a settled entry that waits for a second look, and SHALL add to the list `kept` of the entry a record with the id of the replacing entry, the reason and the time. It SHALL exit 1 and write nothing for an entry that holds no mark, for a call with no `--why`, and for an entry whose answer is `by: owner`.

#### Scenario: A marked choice is kept
- **WHEN** a session runs `keep` with a reason on a marked choice of the agent
- **THEN** the entry holds no `second_look`, and `kept` holds one record with the id of the replacing entry and the reason
- **AND** its answer is unchanged

#### Scenario: A keep with no mark
- **WHEN** a session runs `keep` on a settled entry that holds no mark
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: A keep of an answer of the owner
- **WHEN** a session runs `keep` on a marked entry whose answer is `by: owner`
- **THEN** the exit code is 1, the output says that the owner answers the entry again, and the ledger is not changed

### Requirement: Every keep of an entry stays on record
An entry that was kept SHALL hold in `kept` a list with one record for each keep, the oldest first. A new mark on an entry SHALL leave each record of `kept` as it is, and a later `keep` SHALL add its record after them.

#### Scenario: A kept entry is marked again
- **WHEN** an entry was kept after a replacement of the decision that opened it, and that decision is replaced once more with another answer
- **THEN** the entry holds `second_look` with the id of the newest replacing entry, and `kept` still holds the record of the first keep, with its id and its reason

#### Scenario: A second keep adds a record
- **WHEN** a session runs `keep` with a reason on an entry that was kept once and is marked again
- **THEN** `kept` holds two records, the first keep first, each with the id of its replacing entry and its own reason

### Requirement: An answer of the owner is replaced only by the owner
An entry that replaces an entry whose answer is `by: owner` SHALL be settled only with `by: owner` or `by: delegated`. `replace` with an answer and `answer` SHALL exit 1 and write nothing when they settle such an entry with `by: agent` or `by: rule`.

#### Scenario: The agent settles the replacement of an owner's answer
- **WHEN** a session runs `replace` with a choice and `--by agent` on an entry whose answer is `by: owner`
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: The owner answers again
- **WHEN** a session runs `replace` with no answer on an entry whose answer is `by: owner`, and then `answer --by owner` on the replacing entry
- **THEN** the replacing entry is settled, and the old entry holds the status `replaced`

#### Scenario: The owner delegates the answer
- **WHEN** a session runs `answer --by delegated` on an entry that replaces an entry whose answer is `by: owner`
- **THEN** the replacing entry is settled

### Requirement: A choice holds the reason for each option not picked
`choice` SHALL take the option `--con <letter>=<text>` for an option, and SHALL write each to the field `cons` of the entry. A `choice` with more than one option SHALL exit 1 and write nothing when an option that was not picked holds no `--con`. A `choice` with one option SHALL need no `--con`. `choice` SHALL exit 1 and write nothing for a `--con` that names the picked option, and for two `--con` that name the same option.

#### Scenario: A choice with its reasons
- **WHEN** a session runs `choice` with three options, a pick, and a `--con` for each of the two options that were not picked
- **THEN** the entry is settled, and `cons` holds the two texts under their letters

#### Scenario: A choice with no reason for an option not picked
- **WHEN** a session runs `choice` with two options and no `--con` for the option that was not picked
- **THEN** the exit code is 1, the output names the letter of that option, and the ledger holds no new entry

#### Scenario: A choice of one option by a rule
- **WHEN** a session runs `choice --by rule` with one option, its rule file and no `--con`
- **THEN** the entry is settled

#### Scenario: A reason against the picked option
- **WHEN** a session runs `choice` with two options, a pick, a `--con` for the option that was not picked and a `--con` for the picked option
- **THEN** the exit code is 1, the output names the letter of the picked option, and the ledger holds no new entry

#### Scenario: Two reasons against one option
- **WHEN** a session runs `choice` with two options, a pick and two `--con` for the option that was not picked
- **THEN** the exit code is 1, the output names the letter of that option, and the ledger holds no new entry

### Requirement: The agent marks a choice with a doubt
`doubt --run <run folder> --id <id> --text <text>` SHALL write the text to the field `doubt` of a choice of the agent: a settled entry whose answer is `by: agent`, whichever command wrote the entry. It SHALL exit 1 and write nothing for another entry and for an empty text. An entry with no doubt SHALL hold `doubt: null`.

#### Scenario: A doubt on a choice of the agent
- **WHEN** a session runs `doubt` with a text on a settled choice of the agent
- **THEN** the entry holds the text in `doubt`, and its answer is unchanged

#### Scenario: A doubt on a question that the agent answered
- **WHEN** a session runs `doubt` with a text on an entry that `ask` wrote and `answer` settled with `by: agent`
- **THEN** the entry holds the text in `doubt`, and its answer is unchanged

#### Scenario: A doubt on an answer of the owner
- **WHEN** a session runs `doubt` on an entry whose answer is `by: owner`
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: A doubt on a choice by a rule
- **WHEN** a session runs `doubt` on a choice whose answer is `by: rule`
- **THEN** the exit code is 1 and the ledger is not changed

### Requirement: The level Slices and tests has a scope
`ask`, `choice` and `replace` SHALL take `slices` as a value of `--scope`, beside `product`, `architecture`, `program-design` and `flow`. `check` SHALL accept an entry with the scope `slices`.

#### Scenario: A seam with the scope of the slices
- **WHEN** a session runs `ask --scope slices`
- **THEN** the new entry holds `scope: slices`, and `check` exits 0

#### Scenario: An unknown scope
- **WHEN** a session runs `ask --scope tests`
- **THEN** the exit code is 2 and the ledger holds no new entry

### Requirement: The tool prints the decisions file
`decisions --run <folder>` SHALL write the file `decisions.md` beside the ledger, from the settled entries of the scopes `product`, `architecture`, `program-design` and `slices`, in the order of the ledger. It SHALL print no entry of the scope `flow`, no entry that is open, dropped or replaced, and no entry that a settled entry replaces. The file SHALL say in its first lines that the tool printed it from the ledger, and SHALL name no id of the ledger.

#### Scenario: Every settled decision stands in the file
- **WHEN** `decisions` runs on a ledger with settled entries of the four scopes, one entry of the scope `flow`, one dropped entry and one replaced entry
- **THEN** `decisions.md` holds each settled entry of the four scopes once, in the order of the ledger
- **AND** it holds no line of the `flow` entry, of the dropped entry or of the replaced entry

#### Scenario: The file names no id
- **WHEN** `decisions` runs on a ledger whose texts name no id
- **THEN** `decisions.md` holds no id of an entry and no id of a claim

#### Scenario: A decision that was asked again
- **WHEN** `decisions` runs on a ledger in which a settled entry, written by `ask` with `--replaces`, names a settled entry
- **THEN** `decisions.md` holds the new decision, and not the decision that it replaces

### Requirement: The decisions command refuses an archived change
`decisions` SHALL exit 1 and write nothing for a change folder inside `openspec/changes/archive/`.

#### Scenario: An archived change folder
- **WHEN** `decisions` runs on a ledger inside `openspec/changes/archive/`
- **THEN** the exit code is 1, and the folder holds no `decisions.md`

### Requirement: Each level of the decisions file opens with a table
The file SHALL hold the sections `## Product design`, `## Architecture design`, `## Program design` and `## Slices and tests`, in that order, for the scopes `product`, `architecture`, `program-design` and `slices`, and each decision SHALL stand in the section of its scope. Each section SHALL open with a table of the columns Decision, Decided and By. A section with no decision SHALL hold its heading and one line that says so.

#### Scenario: A level opens with its table
- **WHEN** `decisions` runs on a ledger with two settled product decisions, one by the owner and one by the agent
- **THEN** the section `## Product design` holds a table with the header Decision, Decided, By and one row for each decision, with `owner` and `agent` in the last column

#### Scenario: A seam stands under Slices and tests
- **WHEN** `decisions` runs on a ledger with a settled entry of the scope `slices`
- **THEN** that decision stands in the section `## Slices and tests`, after the section `## Program design`

#### Scenario: A level with no decision
- **WHEN** `decisions` runs on a ledger with no settled entry of the scope `slices`
- **THEN** the section `## Slices and tests` holds its heading and one line that says that the level holds no decision

### Requirement: A decision shows its answer, its why and what was not chosen
Below the table of its level, each decision SHALL stand under a `###` title of its question, with what was decided as a quoted line, a `**Why:**` line, and a `**Not chosen:**` list of each option that was not picked with its reason. A `---` line SHALL stand between two decisions of a level. A decision that was kept after a second look SHALL show the reason of its newest keep.

#### Scenario: A decision shows what was not chosen
- **WHEN** `decisions` runs on a ledger with a question of three options that the owner answered
- **THEN** the decision holds what was decided as a quoted line, a `**Why:**` line, and a `**Not chosen:**` list with the two other options and the con of each

#### Scenario: A choice of the agent shows its reasons
- **WHEN** `decisions` runs on a ledger with a choice of the agent of two options
- **THEN** the decision holds the reason of the choice on its `**Why:**` line, and the option that was not picked with its con under `**Not chosen:**`

#### Scenario: A kept decision shows why it was kept
- **WHEN** `decisions` runs on a ledger with a choice that was kept after a second look
- **THEN** the decision holds the reason of the keep

#### Scenario: A decision kept twice shows its newest reason
- **WHEN** `decisions` runs on a ledger with a choice that was kept twice
- **THEN** the decision holds the reason of the second keep, and not the reason of the first

### Requirement: The least-confident choices stand first
Before the sections of the levels, the file SHALL hold a section `## Least confident` with each choice of the agent that holds a doubt: its question, what was decided and the doubt. `decisions` SHALL exit 1 and write nothing when the ledger holds a settled choice of the agent at one of the four scopes and none of those choices holds a doubt.

#### Scenario: The least-confident choices come first
- **WHEN** `decisions` runs on a ledger in which one of three choices of the agent holds a doubt
- **THEN** the section `## Least confident` stands before `## Product design` and holds that choice with its doubt, and neither of the other two choices

#### Scenario: A question that the agent answered is on the list
- **WHEN** `decisions` runs on a ledger in which a question that `ask` wrote and the agent answered holds a doubt
- **THEN** the section `## Least confident` holds that decision with its doubt

#### Scenario: Choices with no doubt
- **WHEN** `decisions` runs on a ledger with two settled choices of the agent at the scope `program-design` and no doubt
- **THEN** the exit code is 1, the output says that no choice holds a doubt, and no `decisions.md` is written

#### Scenario: A ledger with no choice of the agent
- **WHEN** `decisions` runs on a ledger whose settled entries are all answers of the owner
- **THEN** the exit code is 0, and the section `## Least confident` says that the agent made no choice of its own

### Requirement: A decision changed in the build stands in its own section
When a settled entry of the phase `build` or `verify` replaces an entry, the file SHALL hold a section `## Changed in the build` after `## Least confident`: the question, what was decided before, what is decided now and by whom. A file with no such entry SHALL hold no such section.

#### Scenario: A decision changed in the build
- **WHEN** `decisions` runs on a ledger in which a settled entry of the phase `build` replaces a product decision
- **THEN** the section `## Changed in the build` names the question, the decision before and the decision now
- **AND** the section `## Product design` holds the new decision and not the replaced one

#### Scenario: No section for the build in a plan
- **WHEN** `decisions` runs on a ledger whose entries all hold the phase `idea`
- **THEN** the file holds no section `## Changed in the build`

### Requirement: The decisions file follows the ledger
When a `decisions.md` stands beside the ledger, each command that writes the ledger SHALL print the file again in the same call. The print at a write SHALL NOT refuse for a missing doubt. `check` SHALL fail when a `decisions.md` beside the ledger differs from what the tool prints from the ledger, and SHALL pass on a ledger with no `decisions.md` beside it.

#### Scenario: A write prints the file again
- **WHEN** a folder holds a ledger and its `decisions.md`, and a session runs `replace` with an answer on a product decision
- **THEN** `decisions.md` holds the new decision after the call

#### Scenario: A write that leaves no doubt
- **WHEN** a folder holds a ledger and its `decisions.md`, and a session replaces the one choice that holds a doubt with a choice that holds none
- **THEN** the exit code is 0, and `decisions.md` holds the new decision and a section `## Least confident` that says that no choice holds a doubt

#### Scenario: A hand edit of the decisions file
- **WHEN** a person changes one word of `decisions.md` with an editor and `check` runs
- **THEN** the exit code is 1 and the output names `decisions.md`

#### Scenario: A ledger with no decisions file
- **WHEN** `check` runs on a sound ledger in a folder with no `decisions.md`
- **THEN** the exit code is 0, and no `decisions.md` is written

### Requirement: A critical mark is a record of the ledger
`critical add` SHALL add one record to the list `critical` of the ledger: a behaviour, a criterion, a why, who marked it and the time. The criterion SHALL be one of `money`, `lost-data`, `security` and `public-contract`, or a criterion of the project, and a record with a criterion of the project SHALL also hold `criterion_from`, the path of its document. It SHALL hold `by: agent`, or `by: owner` with `--by owner`. On a ledger with no list `critical`, the command SHALL create it.

#### Scenario: A mark is added
- **WHEN** a session runs `critical add` with a behaviour, the criterion `security` and a why
- **THEN** the ledger holds one record in `critical` with those values and `by: agent`, and `check` exits 0

#### Scenario: A mark of the owner
- **WHEN** a session runs `critical add` with `--by owner`
- **THEN** the record holds `by: owner`

#### Scenario: An unknown criterion
- **WHEN** a session runs `critical add --criterion important` in a repo whose test strategy document lists no criterion `important`
- **THEN** the exit code is 1, the output lists the criteria that the command accepts, and the ledger holds no new record

#### Scenario: A mark on a ledger from before
- **WHEN** a session runs `critical add` on a ledger that holds no list `critical`
- **THEN** the ledger holds the list `critical` with one record, and `check` exits 0

### Requirement: An empty or doubled mark is refused
`critical add` SHALL exit 1 and write nothing for an empty behaviour, for an empty why, and for a behaviour that already holds a mark that is not dropped.

#### Scenario: A second mark on one behaviour
- **WHEN** a session runs `critical add` on a behaviour that already holds a mark that is not dropped
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: A mark with no why
- **WHEN** a session runs `critical add` with an empty why
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: An add with an empty behaviour
- **WHEN** a session runs `critical add` with an empty `--behaviour`
- **THEN** the exit code is 1 and the ledger is not changed

### Requirement: A mark is dropped and not deleted
`critical drop` SHALL take the name of a behaviour and a why, and SHALL set the mark of that behaviour that is not dropped to dropped, with the why, who dropped it and the time. The record SHALL stay in the ledger. The command SHALL exit 1 and write nothing when no mark that is not dropped names the behaviour, and for an empty why.

#### Scenario: The owner drops a mark
- **WHEN** a session runs `critical drop --by owner` with the behaviour of a mark and a why
- **THEN** the record of that mark holds that the owner dropped it, with the why, and its behaviour and criterion are unchanged

#### Scenario: A mark that is dropped already
- **WHEN** a session runs `critical drop` on a behaviour whose only mark is dropped
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: A behaviour that holds no mark
- **WHEN** a session runs `critical drop` with a behaviour that no mark names
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: A drop with no why
- **WHEN** a session runs `critical drop` with an empty why
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: A behaviour is marked again after a drop
- **WHEN** a session runs `critical add` on a behaviour whose only mark is dropped
- **THEN** the ledger holds a second record for that behaviour, and the first record stays dropped

### Requirement: The decisions file prints the critical behaviours
For a ledger that holds the list `critical`, the section `## Product design` of the decisions file SHALL end with a block `### Critical behaviours`: a table with the columns Behaviour, Criterion, Why and Marked by, one row for each mark that is not dropped. With no such mark, the block SHALL say that no behaviour of the change is marked as critical.

#### Scenario: Two marks
- **WHEN** `decisions` runs on a ledger with two marks that are not dropped
- **THEN** the section `## Product design` ends with the block `### Critical behaviours`, and its table holds one row for each mark with its criterion

#### Scenario: A dropped mark
- **WHEN** `decisions` runs on a ledger whose one mark is dropped
- **THEN** the block holds no row for that mark, and says that no behaviour of the change is marked as critical

#### Scenario: A mark prints the file again
- **WHEN** a folder holds a ledger and its decisions file, and a session runs `critical add`
- **THEN** the decisions file holds the new mark after the call

### Requirement: A ledger from before prints no block of marks
For a ledger with no list `critical`, the decisions file SHALL hold no block `### Critical behaviours`, and SHALL be the same as an earlier version of the tool printed it.

#### Scenario: A ledger from before
- **WHEN** a folder holds a ledger with no list `critical` and the decisions file that an earlier version printed, and `check` runs
- **THEN** the exit code is 0, and the file holds no block `### Critical behaviours`

### Requirement: The check reads the list of marks
`check` SHALL fail on a mark with no behaviour, with a criterion that is none of the four and holds no `criterion_from`, or with a `by` that is neither `agent` nor `owner`. It SHALL read no test strategy document. It SHALL pass on a ledger with no list `critical`.

#### Scenario: A mark with a broken criterion
- **WHEN** a ledger holds a mark whose criterion was changed to another word, with a hash that matches, and `check` runs
- **THEN** the exit code is 1 and the output names the mark

#### Scenario: A mark with no behaviour
- **WHEN** a ledger holds a mark with an empty behaviour, with a hash that matches, and `check` runs
- **THEN** the exit code is 1 and the output names the mark

#### Scenario: A mark by an unknown name
- **WHEN** a ledger holds a mark whose `by` is neither `agent` nor `owner`, with a hash that matches, and `check` runs
- **THEN** the exit code is 1 and the output names the mark

#### Scenario: A mark of the project after its document changed
- **WHEN** a ledger holds a mark with the criterion `destructive operation` and its `criterion_from`, and the document no longer lists that criterion
- **THEN** `check` exits 0

### Requirement: The lint finds a mark that names no requirement
`lint <change folder>` SHALL list each mark that is not dropped and whose behaviour is not the name of a requirement in a spec of the change folder, and SHALL exit 1 when it lists one.

#### Scenario: A mark on a requirement of the change
- **WHEN** each mark of the ledger names a requirement that a spec of the change folder holds, no change file names an id, and `lint` runs
- **THEN** the exit code is 0

#### Scenario: A mark on a name that no spec holds
- **WHEN** a mark names a behaviour that no spec of the change folder holds as a requirement, and `lint` runs
- **THEN** the exit code is 1 and the output names the behaviour of the mark

#### Scenario: A dropped mark on a name that no spec holds
- **WHEN** the only mark that names no requirement of the change folder is dropped, and `lint` runs
- **THEN** the exit code is 0

### Requirement: The lint checks the Seam lines against the seam map
Where the `design.md` of the change folder holds a section `## Seam map`, `lint` SHALL list each name on a `Seam:` line of a slice block that is not the name of a row of the map, and SHALL exit 1 when it lists one. A semicolon SHALL divide two names on one line. Where the design holds no such section, `lint` SHALL NOT read the `Seam:` lines.

#### Scenario: A Seam line that names a row
- **WHEN** each name on each `Seam:` line of `design.md` equals the first cell of a row of its seam map, and `lint` runs
- **THEN** the exit code is 0

#### Scenario: A Seam line that names no row
- **WHEN** the `Seam:` line of one slice holds a name that no row of the seam map holds, and `lint` runs
- **THEN** the exit code is 1 and the output names the slice and the name

#### Scenario: A Seam line with two rows
- **WHEN** a `Seam:` line holds the names of two rows of the seam map with a semicolon between them, and `lint` runs
- **THEN** the exit code is 0

#### Scenario: A design with no seam map is not checked
- **WHEN** `design.md` holds no section `## Seam map` and a `Seam:` line in plain words, and `lint` runs
- **THEN** the exit code is 0

### Requirement: The lint checks the four sections of a new plan
For a ledger that holds the list `critical`, where the change folder holds a `design.md` with a section `## Slices`, `lint` SHALL list each of the sections `## Seam map`, `## Interface sheet`, `## Libraries` and `## Docs` that is missing, out of order or after `## Slices`, and SHALL exit 1 when it lists one. For a ledger with no list `critical`, and for a change folder with no `design.md`, `lint` SHALL NOT check the sections.

#### Scenario: A new plan with the four sections
- **WHEN** the ledger holds the list `critical`, `design.md` holds the four sections in order before `## Slices`, and `lint` runs
- **THEN** the exit code is 0

#### Scenario: A new plan with a section missing
- **WHEN** the ledger holds the list `critical`, `design.md` holds `## Slices` and no section `## Libraries`, and `lint` runs
- **THEN** the exit code is 1 and the output names the section `## Libraries`

#### Scenario: A plan from before is not checked
- **WHEN** the ledger holds no list `critical`, `design.md` holds `## Slices` and none of the four sections, and `lint` runs
- **THEN** the exit code is 0

#### Scenario: A small change with no design is not checked
- **WHEN** the ledger holds the list `critical`, the change folder holds no `design.md`, and `lint` runs
- **THEN** the exit code is 0

### Requirement: The lint reads no line inside a code block of the design
`lint` SHALL NOT read a line of `design.md` that stands inside a fenced code block. Such a line SHALL be no heading of a section, no heading of a slice block, no `Seam:` line and no row of the seam map. A fenced code block runs from a line that starts with three backticks or three tildes, after any spaces, to the next line that starts with the same mark.

#### Scenario: A section heading inside a code block
- **WHEN** the ledger holds the list `critical`, `design.md` holds `## Slices`, the line `## Libraries` stands only inside a fenced code block of the design, and `lint` runs
- **THEN** the exit code is 1 and the output names the section `## Libraries`

#### Scenario: A seam map inside a code block
- **WHEN** the line `## Seam map` stands only inside a fenced code block of `design.md`, a `Seam:` line of a slice block holds plain words, and `lint` runs
- **THEN** the exit code is 0

#### Scenario: A row inside a code block
- **WHEN** `design.md` holds a section `## Seam map`, a table row with the name `The old tool` stands only inside a fenced code block of that section, the `Seam:` line of one slice holds that name, and `lint` runs
- **THEN** the exit code is 1 and the output names the slice and the name

### Requirement: A criterion of the project comes from the test strategy document
`critical add` SHALL accept as a criterion of the project a name that the document of `repo.test_strategy`, in the `i2c.yaml` at the root of the repo that it runs in, lists under `## Criteria of a critical behaviour`. With no such key or no such file, only the four criteria SHALL count. For any other criterion, the command SHALL exit 1, print the criteria that it accepts, and write nothing.

#### Scenario: A criterion of the project
- **WHEN** the test strategy document that `repo.test_strategy` names lists `- destructive operation: a command that deletes resources outside the repo`, and a session runs `critical add --criterion "destructive operation"`
- **THEN** the ledger holds one record with the criterion `destructive operation` and `criterion_from: docs/test-strategy.md`, and `check` exits 0

#### Scenario: A repo with no document
- **WHEN** a session runs `critical add --criterion "destructive operation"` in a repo with no `repo.test_strategy`
- **THEN** the exit code is 1, and the output lists the four criteria

### Requirement: The tool checks a name and gives its kebab form
`name --title "<title>"` SHALL accept a title of at most 3 words, split on white space, and at most 24 characters after trimming. For a title that passes, it SHALL print its kebab form and exit 0: folded to ASCII, in lower case, each run of other characters turned into one dash, no dash at either end. For a title that fails, or whose kebab form is empty, it SHALL exit 1, name the limit that it breaks, and print no kebab form.

#### Scenario: A short title
- **WHEN** a session runs `name --title "PR Rewrite"`
- **THEN** the tool prints `pr-rewrite` and exits 0

#### Scenario: A title with other characters
- **WHEN** a session runs `name --title "Ledger/Capture system"`
- **THEN** the tool prints `ledger-capture-system` and exits 0

#### Scenario: Four words
- **WHEN** a session runs `name --title "Upload retries with backoff"`
- **THEN** the tool exits 1 and names the limit of 3 words

#### Scenario: Too many characters
- **WHEN** a session runs `name --title "Verification passes everywhere"`, which has 30 characters
- **THEN** the tool exits 1 and names the limit of 24 characters

#### Scenario: No letter or digit
- **WHEN** a session runs `name --title "!!!"`
- **THEN** the tool exits 1 and says that the title gives no name

### Requirement: A new name is checked against the names taken
With `--new`, `name` SHALL also refuse a kebab form that a local or remote branch, an active change folder or a run folder of the project already holds. The refusal SHALL exit 1 and name the place that holds the name. A change folder in the archive SHALL NOT count as taken.

#### Scenario: The name of a branch
- **WHEN** a session runs `name --title "PR Rewrite" --new` in a repo with a branch `pr-rewrite`
- **THEN** the tool exits 1 and names the branch `pr-rewrite`

#### Scenario: The name of a run folder
- **WHEN** a session runs `name --title "PR Rewrite" --new`, and the project holds a run folder `pr-rewrite`
- **THEN** the tool exits 1 and names that run folder

#### Scenario: A free name
- **WHEN** no branch, no active change folder and no run folder holds `pr-rewrite`
- **THEN** `name --title "PR Rewrite" --new` prints `pr-rewrite` and exits 0

#### Scenario: The form only
- **WHEN** a session runs `name --title "PR Rewrite"` without `--new` in a repo with a branch `pr-rewrite`
- **THEN** the tool prints `pr-rewrite` and exits 0

### Requirement: The run records its thread and its part
`thread --run <run folder> --name <thread name> [--id <thread id>]` SHALL write the block `thread` into `run.yaml` before `events`, and `part --run <run folder> --number <n> --of <total> [--after <change>]` the block `part`. A second call SHALL replace its block. Each call SHALL keep every other key and every event as they were. A call SHALL exit 1 and write nothing on an empty name, a number out of range, a total below 2, or a later part with no `--after`; with no `run.yaml`, exit 2.

#### Scenario: The thread is recorded
- **WHEN** a session runs `thread --name "PR Rewrite" --id msg_01` on a run folder whose `run.yaml` holds two events
- **THEN** `run.yaml` holds `thread` with the name `PR Rewrite` and the id `msg_01`, before `events`, and the two events are unchanged

#### Scenario: The part is recorded
- **WHEN** a session runs `part --number 4 --of 6 --after context-artifacts`
- **THEN** `run.yaml` holds `part` with the number 4, the total 6 and `after` `context-artifacts`

#### Scenario: A part out of range
- **WHEN** a session runs `part --number 7 --of 6 --after context-leads`
- **THEN** the tool exits 1 and `run.yaml` is unchanged

#### Scenario: A later part with no part before it
- **WHEN** a session runs `part --number 2 --of 6` with no `--after`
- **THEN** the tool exits 1 and `run.yaml` is unchanged

#### Scenario: A second call
- **WHEN** a session runs `thread` a second time with another id
- **THEN** `run.yaml` holds one block `thread`, with the new id

#### Scenario: An empty thread name
- **WHEN** a session runs `thread --name ""`
- **THEN** the tool exits 1 and `run.yaml` is unchanged

#### Scenario: A total below two
- **WHEN** a session runs `part --number 1 --of 1`
- **THEN** the tool exits 1 and `run.yaml` is unchanged

#### Scenario: No run file
- **WHEN** a session runs `thread`, `part` or `block` on a folder that holds no `run.yaml`
- **THEN** the tool exits 2 and writes nothing

### Requirement: The tool prints the box of a pull request
`block --run <run folder>`, with an optional `--after-pr <number>`, SHALL print the note box of the pull request of the run: `> [!NOTE]`, then one line that names the thread from the block `thread`, or the run from `name` when `run.yaml` holds no thread, followed by the part from the block `part` when there is one. `--after-pr` SHALL give the number in `after #<number>`. A part after the first with no `--after-pr`, or a run with no thread and no name, SHALL exit 1 and print nothing.

#### Scenario: A run with a thread
- **WHEN** a session runs `block` on a run whose `run.yaml` holds the thread `PR Rewrite` and no part
- **THEN** the tool prints `> [!NOTE]` and `> **Thread:** PR Rewrite`

#### Scenario: A part
- **WHEN** a session runs `block --after-pr 58` on a run whose thread is `Ledger/Capture system` and whose part is 4 of 6
- **THEN** the second line is `> **Thread:** Ledger/Capture system · **Part:** 4 of 6, after #58`

#### Scenario: No thread
- **WHEN** a session runs `block` on the run `upload-retries`, whose `run.yaml` holds no thread
- **THEN** the second line is `> **Run:** upload-retries`

#### Scenario: A part with no number before it
- **WHEN** a session runs `block` without `--after-pr` on a run whose part is 4 of 6
- **THEN** the tool exits 1 and prints nothing

#### Scenario: No name for the box
- **WHEN** a session runs `block` on a run whose `run.yaml` holds no thread and no `name`
- **THEN** the tool exits 1, prints nothing and names the run file in its refusal

### Requirement: A multi-choice card is an entry of the ledger
`ask --multi` SHALL write one open entry of the kind `multi` before it prints the card. The entry SHALL hold each box as an option under its letter, the detail of a box that `--detail <letter>=<text>` gives, and the recommended and the predicted letters as lists. `--recommended` and `--predicted-answer` SHALL take letters with commas between them, or the word `none` for an empty list. The call SHALL need the background, the reason, the parent and both predictions.

#### Scenario: A card with three boxes
- **WHEN** a session runs `ask --multi` with a question, a background, three boxes, a detail for the first box, `--recommended a,c`, a reason, a parent and both predictions
- **THEN** the ledger holds one open entry of the kind `multi` with the three boxes in their order, the detail of the first box, the recommended letters `a` and `c` as a list, and a time from the clock
- **AND** the output holds the same question and the same three labels

#### Scenario: A card that recommends no box
- **WHEN** a session runs `ask --multi` with two boxes and `--recommended none`
- **THEN** the entry holds an empty list of recommended letters

#### Scenario: A card with no background
- **WHEN** a session runs `ask --multi` with two boxes and no background
- **THEN** the exit code is 1, the output names the background, and the ledger holds no new entry

### Requirement: A malformed multi-choice card is refused
`ask --multi` SHALL refuse a call with `--pro` or `--con`, a box with the label `None of these`, a label that holds a dash with a space on each side of it, two boxes with one label, and a letter that names no box. A refused call SHALL exit 1 and write nothing.

#### Scenario: A card with a pro
- **WHEN** a session runs `ask --multi` with two boxes and a `--pro` for one of them
- **THEN** the exit code is 1, the output names `--pro`, and the ledger holds no new entry

#### Scenario: A box named None of these
- **WHEN** a session runs `ask --multi` with a box whose label is `None of these`
- **THEN** the exit code is 1, the output names the label, and the ledger holds no new entry

#### Scenario: Two boxes with one label
- **WHEN** a session runs `ask --multi` with two boxes that hold the same label
- **THEN** the exit code is 1, the output names the label, and the ledger holds no new entry

#### Scenario: A label that holds the dash of the detail
- **WHEN** a session runs `ask --multi` with a box whose label holds a dash with a space on each side of it
- **THEN** the exit code is 1, the output names the label, and the ledger holds no new entry

#### Scenario: A recommended letter that names no box
- **WHEN** a session runs `ask --multi` with the boxes `a` and `b` and `--recommended a,d`
- **THEN** the exit code is 1, the output names the letter `d`, and the ledger holds no new entry

### Requirement: A multi-choice card prints a box for none
The printed card SHALL hold the boxes in the order of the entry, each with its plain label and its detail, and then a last box `None of these`, which no option of the entry holds. No label SHALL hold a mark of the recommendation. When the entry recommends no box, the card SHALL recommend `None of these`.

#### Scenario: A card that recommends none names the box for none
- **WHEN** a session runs `ask --multi --format inbox` with two boxes and `--recommended none`
- **THEN** the block holds three choice lines, the last of them `None of these`, and its `Recommended:` line is `Recommended: None of these`

### Requirement: The Inbox form of a multi-choice card
With `--format inbox`, `ask --multi` SHALL print one `:::question-multi` block: the question, the background, one choice line for each box with the detail after the label, one `Recommended:` line that names each recommended label, a `Why:` line with the reason, and the `Stakes:`, `Stopped:` and `Holds up:` lines of the entry. `cards` SHALL print that block for an open card that is not yet sent, in its place among the other blocks.

#### Scenario: The Inbox form of a card
- **WHEN** a session runs `ask --multi --format inbox` with three boxes, a detail for the first box and `--recommended a,c`
- **THEN** the output is one `:::question-multi` block with four choice lines, the last of them `None of these`, the detail of the first box after its label, and one `Recommended:` line that names the first and the third label
- **AND** the block holds no `Pros:` line, no `Cons:` line, and no label with a mark of the recommendation

#### Scenario: The cards of a round hold a multi-choice card
- **WHEN** a session runs `cards` on a ledger with one open question and one open multi-choice card, neither of them sent
- **THEN** the output holds one `:::question` block and one `:::question-multi` block, in the order of the entries, and the ledger is not changed

### Requirement: The chat form of a multi-choice card
With no `--format`, `ask --multi` SHALL print the card for the chat: each box with its letter and its plain label, the box `None of these` last, one recommendation line that names the recommended letters, and a last line that asks for the letters of the boxes to tick, or for none. No label of a box SHALL hold a mark of the recommendation.

#### Scenario: The chat form of a card
- **WHEN** a session runs `ask --multi` with three boxes, `--recommended a,c` and no `--format`
- **THEN** the output lists the three boxes with the letters A, B and C, each with its plain label
- **AND** one recommendation line names A and C
- **AND** no line of a box holds a mark of the recommendation
- **AND** the output ends with a line that asks for the letters of the boxes to tick, or for none

### Requirement: A multi-choice card is settled with its picks
`answer` on an entry of the kind `multi` SHALL take `--choice` as letters with commas between them, as `none`, or as `other` with `--text`. The answer SHALL hold the picked letters as a list, empty for `none`, and the note of the owner as its why; with no `--why` it SHALL hold no why. `answer` SHALL accept `--by owner` and `--by delegated`, and SHALL refuse `--by agent`, `--by rule` and a letter that names no box, with exit 1 and the entry left open.

#### Scenario: Two boxes are picked
- **WHEN** a session runs `answer --choice a,c --by owner --why` with a note on an open multi-choice card of three boxes
- **THEN** the entry is settled, and its answer holds the letters `a` and `c` as a list, the note as the why and the time

#### Scenario: No box is picked
- **WHEN** a session runs `answer --choice none --by owner` on an open multi-choice card
- **THEN** the entry is settled, and its answer holds an empty list of letters

#### Scenario: A pick with no why
- **WHEN** a session runs `answer --choice b --by owner` with no why on a multi-choice card that recommends the box `a`
- **THEN** the entry is settled with the letter `b`, and its answer holds no why

#### Scenario: A picked letter that names no box
- **WHEN** a session runs `answer --choice a,d --by owner` on a multi-choice card with the boxes `a` and `b`
- **THEN** the exit code is 1, the output names the letter `d`, and the entry stays open

#### Scenario: A card answered by the agent
- **WHEN** a session runs `answer --choice a --by agent` on a multi-choice card
- **THEN** the exit code is 1, and the entry stays open

#### Scenario: The owner answers a card in words
- **WHEN** a session runs `answer --choice other --text` with the words of the owner on a multi-choice card
- **THEN** the answer holds the choice `other` and the words

### Requirement: A pull reads the picks of a multi-choice card
`pull` SHALL settle an open multi-choice card whose question has the state `sent`. Each selected label SHALL map back to the letter of its box, the label `None of these` alone SHALL give an empty list of letters, and a note SHALL be the why. A card with picks and no note SHALL be settled with no why, whatever the entry recommends. An "Other" or text answer SHALL give the choice `other` with the words.

#### Scenario: Two boxes ticked in the Inbox
- **WHEN** the owner ticked the first and the third box of a sent card of three boxes, with a note, and `pull` runs
- **THEN** the entry is settled with the letters `a` and `c`, the note as the why, and the time that Plannotator gives

#### Scenario: The box for none ticked
- **WHEN** the owner ticked only `None of these` and `pull` runs
- **THEN** the entry is settled with an empty list of letters

#### Scenario: Picks with no note
- **WHEN** the owner ticked a box that the card does not recommend, wrote no note, and `pull` runs
- **THEN** the entry is settled with that box and no why, and the output does not list it as needing a why

#### Scenario: A card answered in words
- **WHEN** the owner answered the card in words that tick no box, and `pull` runs
- **THEN** the entry holds the choice `other` and the words

#### Scenario: A pick on a card saved and not sent
- **WHEN** the owner ticked a box of a sent card and did not send the reply, and `pull` runs
- **THEN** the entry stays open

### Requirement: A multi-choice card can go to the Inbox
`ask --multi --via inbox` SHALL write the entry first and SHALL then send its `:::question-multi` block. After the send the entry SHALL hold `asked_in` with `via: inbox`, the message id and the key.

#### Scenario: A card goes to the Inbox
- **WHEN** a session runs `ask --multi --via inbox` with a plannotator that accepts the send
- **THEN** the message holds one `:::question-multi` block with the boxes of the entry and the box `None of these`, and the entry holds `asked_in` with `via: inbox`, the message id and the key

### Requirement: A pull leaves an unclear card open
A card whose selected labels hold `None of these` together with a box SHALL stay open, and `pull` SHALL list it as a pick that contradicts itself and exit 1. A card with no selected label, no words and no note SHALL stay open, as a skipped question does. A selected label that names no box SHALL exit 1 with the label in the output, and no entry SHALL change.

#### Scenario: The box for none ticked with another box
- **WHEN** the owner ticked `None of these` and the first box, and `pull` runs
- **THEN** the entry stays open, the output lists it as a pick that contradicts itself, and the exit code is 1

#### Scenario: A card that is skipped
- **WHEN** the answer of the card holds no selected label, no words and no note, and `pull` runs
- **THEN** the entry stays open

#### Scenario: A ticked label that names no box
- **WHEN** the answer of the card holds a selected label that is no box of the entry and not `None of these`, and `pull` runs
- **THEN** the exit code is 1, the output names the label, and no entry changes

### Requirement: The check reads a multi-choice card
`check` SHALL accept an entry of the kind `multi`. It SHALL fail when the recommended letters, the predicted letters or the picked letters of such an entry are not a list of letters of its boxes, where the choice of its answer may also be `other`. It SHALL print no warning for an owner answer with no why on such an entry.

#### Scenario: A sound card passes the check
- **WHEN** `check` runs on a ledger with one multi-choice card that the owner settled with two picks and no why
- **THEN** the exit code is 0, and the output holds no warning on that entry

#### Scenario: A picked letter outside the boxes fails the check
- **WHEN** `check` runs on a ledger in which the answer of a multi-choice card with the boxes `a` and `b` holds the letter `d`, with a hash that matches the file
- **THEN** the exit code is 1, and the output names the entry and the letter

### Requirement: The decisions file shows a multi-choice card
`decisions` SHALL print a settled entry of the kind `multi` in the section of its scope. Its row in the table of the level SHALL hold the picked labels in the cell Decided, or `None of these` when no box was picked. Under the `###` title of its question it SHALL hold the picked labels as a quoted line, a `**Why:**` line with the note of the owner, or with the words that the owner gave no note, and a `**Not picked:**` list of each box that was not picked.

#### Scenario: A card with two picks in the decisions file
- **WHEN** `decisions` runs on a ledger with a multi-choice card of three boxes that the owner settled with the first and the third box and a note
- **THEN** the row of the card holds the two picked labels, and its block holds them as a quoted line, the note on the `**Why:**` line, and the second label under `**Not picked:**`

#### Scenario: A card with no pick in the decisions file
- **WHEN** `decisions` runs on a ledger with a multi-choice card that the owner settled with `none` and no note
- **THEN** the row of the card holds `None of these`, the `**Why:**` line says that the owner gave no note, and each box stands under `**Not picked:**`

### Requirement: A multi-choice card is asked again with ask
`ask --multi --replaces <id>` SHALL write a new card that replaces the settled card of that id, and the decisions file SHALL then hold the new card and not the card that it replaces. `replace` SHALL refuse an entry of the kind `multi`: it SHALL exit 1, name `ask --multi --replaces` in its output and change no file.

#### Scenario: A card is asked again
- **WHEN** a session runs `ask --multi --replaces` with the id of a settled card, settles the new card, and runs `decisions`
- **THEN** the ledger holds both cards, and `decisions.md` holds the new card and not the old one

#### Scenario: The command replace on a card
- **WHEN** a session runs `replace` with the id of a settled multi-choice card
- **THEN** the exit code is 1, the output names `ask --multi --replaces`, and the ledger is not changed

### Requirement: A pull writes what an answer led to
`pull` SHALL take `--leads-to <id>=<value>`, once for each entry that it names. For an entry that the pull settles, the tool SHALL write the value to `leads_to` of that entry. An id that names no entry of the ledger, and a value that `check` refuses for `leads_to`, SHALL exit 1 and change no entry. An entry that the pull does not settle SHALL keep its `leads_to`, and the output SHALL name it.

#### Scenario: A card with a ticked box led to a decision record
- **WHEN** a session runs `pull --leads-to q1=adr`, and the question of the open card q1 has the state `sent` and two ticked labels
- **THEN** the card is settled with the two letters, and its entry holds `leads_to: adr`

#### Scenario: A question led to a rule
- **WHEN** a session runs `pull --leads-to q1=rule`, and the open question q1 has the state `sent` and a picked option
- **THEN** the question is settled, and its entry holds `leads_to: rule`

#### Scenario: A pull with no leads-to
- **WHEN** a session runs `pull` with no `--leads-to`, and it settles a card
- **THEN** the entry of the card holds `leads_to: none`

#### Scenario: A leads-to for a card that stays open
- **WHEN** a session runs `pull --leads-to q1=adr`, and the owner skipped the card q1
- **THEN** the card stays open, its entry holds `leads_to: none`, and the output names q1 as an entry that the pull did not settle

#### Scenario: A leads-to that names no entry
- **WHEN** a session runs `pull --leads-to q9=adr` on a ledger that holds no entry q9
- **THEN** the tool exits 1 and names q9, and no entry is changed

#### Scenario: A leads-to with an unknown value
- **WHEN** a session runs `pull --leads-to q1=paper`
- **THEN** the tool exits 1 and names the value, and no entry is changed

### Requirement: A malformed leads-to of a pull is refused
`pull` SHALL refuse a `--leads-to` that is not `<id>=<value>`, one with no `=` and one with no value after it included, and two `--leads-to` for one id. A refused call SHALL exit 1, read no thread and change no entry.

#### Scenario: A leads-to with no value
- **WHEN** a session runs `pull --leads-to q1`, or `pull --leads-to q1=`
- **THEN** the tool exits 1 and names the item, and no entry is changed

#### Scenario: Two leads-to for one entry
- **WHEN** a session runs `pull --leads-to q1=adr --leads-to q1=glossary`
- **THEN** the tool exits 1 and names q1, and no entry is changed

### Requirement: A malformed detail or list of letters is refused
`ask` SHALL refuse `--detail` with no `--multi`. `ask --multi` SHALL refuse a `--detail` that is not `<letter>=<text>` with one line of text, one given twice for a box, one for a letter that is no box, and a `--recommended` or a `--predicted-answer` that holds `none` beside a letter, or an empty letter. A refused call SHALL exit 1 and write nothing. A letter given twice SHALL count once, on `ask --multi` and on `answer`.

#### Scenario: A detail with no card
- **WHEN** a session runs `ask` with `--detail a=text` and no `--multi`
- **THEN** the tool exits 1 and names `--detail`, and the ledger is not changed

#### Scenario: A detail given twice
- **WHEN** a session runs `ask --multi` with two `--detail` for the box a
- **THEN** the tool exits 1 and names the box, and the ledger is not changed

#### Scenario: A detail for a letter that is no box
- **WHEN** a session runs `ask --multi` with the boxes a and b and `--detail d=text`
- **THEN** the tool exits 1 and names the detail, and the ledger is not changed

#### Scenario: A detail of two lines
- **WHEN** a session runs `ask --multi` with a `--detail` whose text holds a line break
- **THEN** the tool exits 1, and the ledger is not changed

#### Scenario: A detail with no text
- **WHEN** a session runs `ask --multi` with `--detail a` or `--detail a=`
- **THEN** the tool exits 1, and the ledger is not changed

#### Scenario: None beside a letter on a card that is asked
- **WHEN** a session runs `ask --multi` with `--recommended none,a`
- **THEN** the tool exits 1 and says to give letters, or none alone, and the ledger is not changed

#### Scenario: An empty letter
- **WHEN** a session runs `ask --multi` with `--predicted-answer a,,b`
- **THEN** the tool exits 1, and the ledger is not changed

#### Scenario: A letter given twice
- **WHEN** a session runs `ask --multi` with `--recommended a,a`, and later `answer --choice b,b --by owner` on that card
- **THEN** the entry holds the recommended letters as the list `[a]`, and its answer holds the list `[b]`
