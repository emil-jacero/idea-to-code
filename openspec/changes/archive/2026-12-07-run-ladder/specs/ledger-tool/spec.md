# Spec Delta

## ADDED Requirements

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
