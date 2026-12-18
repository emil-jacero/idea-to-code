## ADDED Requirements

### Requirement: Capture hooks pass message text to a model without running it
Each capture hook SHALL hand message text to a subprocess only on its standard input. The argument list of every subprocess SHALL be fixed in code and SHALL hold no message text, and no subprocess SHALL run through a shell. A hook SHALL never run, evaluate or expand text that came from a message.

#### Scenario: Shell characters in a message reach the model on standard input
- **WHEN** the `propose` event gets a prompt that holds `$(touch marker)`, backticks, quotes, a semicolon and a newline
- **THEN** the standard input of the stub model command holds the text unchanged
- **AND** the argument list of the stub model command is the one that `CONTEXT_MODEL` names, with no text of the prompt in it
- **AND** no file named `marker` exists

### Requirement: The hook config registers the capture events
The plugin hook config SHALL call `context-capture` with the event name for five events: `UserPromptSubmit` calls `prompt` and, as an `async` hook, `propose`; `Stop` calls `stop`; `PreCompact` calls `compact`; `SessionEnd` calls `end`. The compaction hooks that stood in the config before SHALL stay registered and unchanged.

#### Scenario: The five events are registered
- **WHEN** the plugin hook config is read
- **THEN** `UserPromptSubmit` holds one hook for `prompt` that waits and one hook for `propose` with `async` set to true
- **AND** `Stop`, `PreCompact` and `SessionEnd` each hold a hook for `stop`, `compact` and `end`
- **AND** each command runs `context-capture` through `python3` and `CLAUDE_PLUGIN_ROOT`

#### Scenario: The compaction hooks stay registered
- **WHEN** the plugin hook config is read
- **THEN** the `PreCompact`, `PostCompact` and `SessionStart` entries of `hooks/compaction.py` are still there with their commands unchanged

### Requirement: Each capture hook has a timeout and appends whole records
Each waiting capture hook entry SHALL hold a `timeout` in seconds: `prompt` 5, `stop` 10, `compact` 10 and `end` 2. Each event SHALL keep its own budget below its timeout (`end` 1.5 seconds), counted from the start of its process, pass what is left of it to each call that takes a budget, and start no new call past it, so that it writes nothing partial: each record is appended whole or not at all, and a read cut short goes on at the next event.

#### Scenario: Each hook entry has its timeout
- **WHEN** the plugin hook config is read
- **THEN** the entries of `prompt`, `stop`, `compact` and `end` hold the timeouts 5, 10, 10 and 2

#### Scenario: A hook stops at its budget and writes nothing partial
- **WHEN** the `end` event runs while the Inbox reader is slowed past the budget by a fixture with many new lines
- **THEN** the hook exits 0 within 2 seconds, every line of the log parses as a whole record, and the next `stop` event writes the records that were left

#### Scenario: A slow gh at the stop event
- **WHEN** the `stop` event runs on a run with three pending pull request mentions and a stub `gh` that takes 4.5 seconds per call
- **THEN** the hook exits 0 within 10 seconds, every line of the log parses as a whole record, and the mentions left are still pending

### Requirement: The propose event hands the owner's text to the proposer
The `propose` event SHALL give the text of an owner prompt to `context-propose message` with the session as its source. For an Inbox reply, a prompt that starts with `Plannotator Inbox:`, it SHALL give the owner's words only, with the Plannotator message id as the source. With `global.capture.proposals` set to `off`, it SHALL not call the proposer.

#### Scenario: A typed prompt goes to the proposer
- **WHEN** the `propose` event gets a typed prompt of a session that a run names, with a stub model command
- **THEN** one `proposal` record is written to the log of that run
- **AND** the source of the record is the kind `hook` with the event and the session id

#### Scenario: An Inbox reply goes to the proposer with its message id
- **WHEN** the `propose` event gets a prompt that starts with `Plannotator Inbox:` and holds the owner's words and a message id
- **THEN** the proposer gets the owner's words and not the first line of the wake
- **AND** the source of the proposal names the message id

#### Scenario: Propose does nothing when proposals are off
- **WHEN** `global.capture.proposals` is `off` and the `propose` event gets a prompt
- **THEN** the proposer is not called and the log holds no new record

### Requirement: The prompt event records what the owner did and says so
The `prompt` event SHALL find the run of the session from the `cwd` of its input, run the Inbox reader, and run the artifact extractor with no stamp on the owner's text, which it gives on standard input. When it recorded something, or the reader stopped on a format break or wrote a card fault, it SHALL answer with a `hookSpecificOutput` that holds one `additionalContext` line that names it. Otherwise it SHALL print nothing.

#### Scenario: The prompt event reports what it recorded
- **WHEN** the owner's prompt names a path and the linked thread holds a new answer
- **THEN** the log holds the artifact record and the answer record
- **AND** the output holds one `additionalContext` line that names what was recorded

#### Scenario: A format break shows as one line
- **WHEN** the reader finds a line of another version in the Plannotator files
- **THEN** the output holds one `additionalContext` line that names the format break
- **AND** the hook exits 0

#### Scenario: A card fault shows as one line
- **WHEN** an answered card of the linked thread matches no question of the run
- **THEN** the output holds one `additionalContext` line that names the card

#### Scenario: The prompt event runs no gh
- **WHEN** the owner's prompt names `acme/tools#42` and `CONTEXT_GH` names a stub that records its calls
- **THEN** the artifact record holds the `state` `pending` and the stub was not called

#### Scenario: The extractor gets the owner's text on standard input
- **WHEN** the owner's prompt holds `$(touch marker)` and a path
- **THEN** the extractor records the path
- **AND** no file named `marker` exists

### Requirement: A prompt that the harness made is not an owner message
The `prompt` and `propose` events SHALL skip a prompt that the harness made, one that starts with `<task-notification>`. A skipped prompt SHALL cause no record, no reader run and no model call.

#### Scenario: A task notification is skipped
- **WHEN** the `prompt` event and the `propose` event get a prompt that starts with `<task-notification>`
- **THEN** the log holds no new record and the output is empty

### Requirement: The other events run the Inbox reader
The `stop` event and the `end` event SHALL run the Inbox reader once, so a reaction or a comment that started no turn is recorded. The `stop` event and the `propose` event SHALL then run the stamp of the pull requests and issues that wait. The `compact` event SHALL run the reader and print one line on standard output that names the resume print for the session after the compaction.

#### Scenario: The stop event runs the reader
- **WHEN** a reaction of the linked thread started no turn and the `stop` event runs
- **THEN** the log holds an `interaction` record for the reaction

#### Scenario: The stop event stamps the pending mentions
- **WHEN** the log holds a pending `pr_or_issue` record and the `stop` event runs with a stub `gh` that prints a state
- **THEN** the log holds one later `artifact` record of that place with the state

#### Scenario: The end event runs the reader
- **WHEN** a comment of the linked thread is new and the `end` event runs
- **THEN** the log holds an `interaction` record for the comment

#### Scenario: The compact event runs the reader and names the resume print
- **WHEN** the `compact` event runs for a session that a run names
- **THEN** the reader has run
- **AND** standard output holds one line that names `context-print resume`

### Requirement: A hook exits 0 on every fault
`context-capture` SHALL exit 0 on every fault, because a hook that exits 2 blocks the prompt. A fault that it can write down SHALL become one `status` record with `part` set to `capture` and `state` set to `fault`. With no run whose newest `event` names the session, it SHALL write nothing.

#### Scenario: A failing proposer becomes a fault record
- **WHEN** the `propose` event runs and the stub model command exits with an error
- **THEN** the hook exits 0
- **AND** the log holds one `status` record with `part` `capture` and `state` `fault`

#### Scenario: A session with no run writes nothing
- **WHEN** any event runs for a session that no run names
- **THEN** the log of every run is unchanged and the hook exits 0

#### Scenario: Unreadable input exits 0
- **WHEN** an event gets standard input that is not JSON
- **THEN** the hook exits 0 and writes nothing
