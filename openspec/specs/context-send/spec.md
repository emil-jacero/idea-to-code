# context-send Specification

## Purpose

The command `context-send` builds, sends and records each message of a run to its owner: a round of questions, a stage with its opener, a free message, and the checklist of the thread.

## Requirements

### Requirement: The send command and its exit codes
The command SHALL be `skills/context/context-send.py`, with the words `ask`, `stage` and `say`, each taking `--run <run folder>`. It SHALL exit 0 when the message was sent or printed, 1 when it refused or the send failed, and 2 for a wrong call, a missing file or folder, or a file that does not parse. For each message sent it SHALL print one line: the word, the message id and the id of each record written. The words, the options and the exit codes are a public contract.

#### Scenario: An unknown word
- **WHEN** a session runs `context-send frobnicate --run <run folder>`
- **THEN** the exit code is 2, the log is unchanged and Plannotator is not called

#### Scenario: No run folder
- **WHEN** a session runs `context-send ask` with a `--run` folder that does not exist
- **THEN** the exit code is 2 and standard error names the folder

#### Scenario: A run with no thread
- **WHEN** a session runs `context-send ask` with a file of one question on a run whose log holds no `event` of the kind `thread`, with Plannotator on
- **THEN** the exit code is 1, standard error says that the run has no thread, the log holds no new question and Plannotator is not called

### Requirement: ask writes a round, sends it as one message and records the send
`context-send ask --run <run folder> --file <JSON file>` SHALL write one `question` record for each item of the file, and SHALL then send every open question of the run that has no status `sent` as one message, one block each, in the form of the cards print. For each question sent it SHALL write one `status` `sent` with `<message id>/<key>` in `ref`. `--file -` SHALL read standard input. With no `--file` it SHALL send what waits and write no question.

#### Scenario: A round of one question
- **WHEN** a session runs `ask` with a file that holds one question of one pick, in a run with a thread and Plannotator on
- **THEN** the log holds one new `question`, Plannotator received one message that holds one question block whose first line is the ask, and the log holds one `status` `sent` that names the question with `<message id>/<key>` in `ref`
- **AND** the exit code is 0 and standard output holds one line with the word `ask`, the message id and the id of the question

#### Scenario: A second call posts nothing new
- **WHEN** a session runs `ask` with no `--file` after every open question was sent
- **THEN** the exit code is 0, standard output is empty, Plannotator is not called and the log is unchanged

#### Scenario: A round of three questions
- **WHEN** a session runs `ask` with a file that holds three questions
- **THEN** Plannotator received one message that holds three question blocks in the order of the file, and the log holds three `status` `sent`, one for each question

#### Scenario: A card of several picks
- **WHEN** an item of the file has the kind `multi`, with three boxes and two recommended picks
- **THEN** its block in the message is the `:::question-multi` block that the cards print gives for that question

#### Scenario: A text question
- **WHEN** an item of the file has the kind `text`
- **THEN** its block in the message holds the ask and the background and no choice

#### Scenario: The words before the cards
- **WHEN** a session runs `ask` with `--intro-file <text file>`
- **THEN** the body of the message holds the text of that file before the first question block

#### Scenario: An answer that names no card
- **WHEN** Plannotator takes a round of two questions and its answer names a card for the first question only
- **THEN** the log holds a `status` `sent` for the first question and none for the second, standard output holds the line of the round, standard error says that one question was sent and not recorded, and the exit code is 1

### Requirement: ask checks a round before it writes or sends
`ask` SHALL make the checks of `context-record add question` on every item of the file before it writes one, and SHALL write none when one fails. It SHALL refuse to send a round whose blocks hold a path under the home folder of the user, as the cards print refuses to print it.

#### Scenario: An item that the checks refuse
- **WHEN** the second of two items of the file holds no background
- **THEN** the exit code is 1, standard error names the item and the field, the log holds neither question and Plannotator is not called

#### Scenario: A round that holds a home path
- **WHEN** the log holds an open question that is not sent, whose background holds a path under the home folder of the user, and a session runs `ask` with no `--file`
- **THEN** the exit code is 1, standard error says that the message would hold a home path, Plannotator is not called and the log is unchanged

#### Scenario: A file that does not parse
- **WHEN** the file of `--file` is no JSON list
- **THEN** the exit code is 2 and the log is unchanged

### Requirement: A message goes to the thread of the run under one key
Each message SHALL go to the thread that the newest `event` of the kind `thread` of the run names. The message of a round SHALL carry the idempotency key that the cards print gives for the same questions, so that a round that is sent twice is one message. `--reply-to <message id>`, `--attach <file>` and `--pull <ref>` SHALL be passed on to Plannotator, each as often as it is given.

#### Scenario: The thread and the key of a round
- **WHEN** a session runs `ask` in a run whose newest `thread` event names the thread T
- **THEN** the send that Plannotator received names T, and its idempotency key equals the key that `context-print cards` printed for the same questions

#### Scenario: A reply, an attachment and a pull request
- **WHEN** a session runs `say` with `--reply-to M`, `--attach plan.md` and `--pull owner/repo#12`
- **THEN** the send that Plannotator received holds M as the message it replies to, `plan.md` among its attachments and `owner/repo#12` among its pull requests

### Requirement: A send that fails leaves the round to send again
When Plannotator refuses or fails a send, the command SHALL exit 1, SHALL write the code and the message of Plannotator on standard error, SHALL print the round in the lettered chat form on standard output, and SHALL write no status `sent`. The questions SHALL stay in the log, so that `ask` with no `--file` sends the same round under the same key. A send that Plannotator names as a replay of an earlier one SHALL give no second status for a question that holds one.

#### Scenario: Plannotator refuses the send
- **WHEN** Plannotator exits 1 on the send of a round of two questions
- **THEN** the exit code is 1, standard error holds the message of Plannotator, standard output holds both questions with lettered choices, and the log holds both questions and no `status` `sent`

#### Scenario: The round is sent again
- **WHEN** a session runs `ask` with no `--file` after that failure, and Plannotator takes the send
- **THEN** Plannotator received the same two blocks under the same idempotency key, and the log holds one `status` `sent` for each question

#### Scenario: A replayed send is recorded once
- **WHEN** Plannotator answers a send with `replayed` true, and each question of the round holds a `status` `sent` already
- **THEN** the log gets no new `status`, and the exit code is 0

### Requirement: With the switch off or with no session the command prints
With `global.plannotator` off, the command SHALL print the message for the chat. In a shell that names no session (no `CLAUDE_CODE_SESSION_ID`), and with `--print`, it SHALL print the body of the Inbox message, with the line `idempotency_key: <key>` on standard error for a round. In each case it SHALL exit 0, SHALL not call Plannotator, SHALL write the records of the call, and SHALL write no status `sent`.

#### Scenario: A round with Plannotator off
- **WHEN** a session runs `ask` with a file of one question in a repo with `global.plannotator: off`
- **THEN** standard output holds the question with lettered choices, the exit code is 0, Plannotator is not called, and the log holds the question and no `status` `sent`

#### Scenario: The shell names no session
- **WHEN** a session runs `ask` with a file of one question, with Plannotator on and no `CLAUDE_CODE_SESSION_ID` in the environment
- **THEN** standard output holds the question block, standard error holds the `idempotency_key:` line, the exit code is 0, Plannotator is not called, and the log holds no `status` `sent`

#### Scenario: The print option
- **WHEN** a session runs `say --file note.md --print` in a shell that names a session
- **THEN** standard output holds the text of `note.md`, the exit code is 0 and Plannotator is not called

### Requirement: The command calls Plannotator with no shell
The command SHALL run the script command of Plannotator as a list of arguments, with no shell, and SHALL give it the message as JSON on standard input. The text of a question, of a file or of an option SHALL never be part of a command line that a shell reads. The program SHALL be the value of the variable `CONTEXT_PLANNOTATOR`, split into arguments, and `plannotator` when the variable is not set.

#### Scenario: Shell characters in a question
- **WHEN** the ask of a question holds `$(touch pwned)` and a backtick
- **THEN** Plannotator received the ask with the same characters on standard input, and no file `pwned` exists

#### Scenario: The program is named by the environment
- **WHEN** `CONTEXT_PLANNOTATOR` names a stand-in program and a session runs `ask`
- **THEN** the stand-in was run with the arguments `inbox call` and `send_message`, and the program `plannotator` of the search path was not run

### Requirement: The command names the session of the shell to Plannotator
On every call the command SHALL name the session of the shell to Plannotator, with the option `--session` and the value of `CLAUDE_CODE_SESSION_ID`, because Plannotator files a checklist only under a session that the call names.

#### Scenario: The call names the session
- **WHEN** a session runs `ask` with a file of one question in a shell whose `CLAUDE_CODE_SESSION_ID` is `s-1`
- **THEN** the stand-in was run with the arguments `inbox call --session s-1 send_message -`

### Requirement: say sends a free message
`context-send say --run <run folder> --file <text file>` SHALL send the text of the file as the body of one message, unchanged, and SHALL write no record. A free message is the road of each message whose words the agent writes itself, an action item included. `--done <message id>/<key>` and `--supersedes <message id>/<key>`, each as often as needed, SHALL reach Plannotator as the lists `done` and `supersedes` of the message.

#### Scenario: A free message
- **WHEN** a session runs `say --file note.md` in a run with a thread and Plannotator on
- **THEN** Plannotator received one message in the thread of the run whose body is the text of `note.md`, standard output holds one line with the word `say` and the message id, and the log is unchanged

#### Scenario: A free message with an action item
- **WHEN** the file holds an `:::action` block
- **THEN** the body that Plannotator received holds that block unchanged

#### Scenario: A missing file
- **WHEN** the file of `--file` does not exist
- **THEN** the exit code is 2 and Plannotator is not called

#### Scenario: A free message with Plannotator off
- **WHEN** a session runs `say --file note.md` in a repo with `global.plannotator: off`
- **THEN** standard output holds the text of `note.md` and the exit code is 0

#### Scenario: A free message that closes an item
- **WHEN** a session runs `say --file note.md --done msg_1/a-1 --supersedes msg_1/q-2 --supersedes msg_2`
- **THEN** Plannotator received one message whose `done` is the list of `msg_1/a-1` and whose `supersedes` is the list of `msg_1/q-2` and `msg_2`, in that order

### Requirement: stage records the stage of a run
`context-send stage <stage name> --run <run folder>` SHALL write one `stage` record with that name, in the phase of the newest `started` event of the run. It SHALL refuse a name that the phase does not hold, before it writes. On a run with no `started` event, which has no phase, it SHALL write nothing and exit 1. A stage that has no opener SHALL send no message.

#### Scenario: A stage with no opener
- **WHEN** a session runs `stage Facts` in the Idea phase of a run with no thread
- **THEN** the log holds one new `stage` record, Plannotator is not called, standard output holds one line with the word `stage` and the id of the record, and the exit code is 0

#### Scenario: A name that the phase does not hold
- **WHEN** a session runs `stage "Fix round"` in a run whose newest `started` event has the step `idea`
- **THEN** the exit code is 2, standard error names the stages of the Idea phase, and the log is unchanged

#### Scenario: A run with no started event
- **WHEN** a session runs `stage Facts` on a run whose log holds no `started` event
- **THEN** the exit code is 1, standard error says that the run has no phase and names the `started` event, and the log is unchanged

### Requirement: A stage opener goes out where the phase has one
At a stage that has an opener, `context-send stage` SHALL send one message after the record: a Mermaid diagram of the stages of the phase, the earlier stages marked as done and the named one as current, then what the level before settled, then the text of `--file`. The opener of a build SHALL draw the slice diagram in place of the stages. The openers SHALL be the four design levels of Idea, Intake of the build, Mechanical checks of verify and Final review of Ship. An opener SHALL stop nothing.

#### Scenario: A design level opens
- **WHEN** a session runs `stage "Architecture design"` in a run whose newest `started` event has the step `idea`
- **THEN** the log holds one new `stage` record with that name, and Plannotator received one message whose body holds a Mermaid diagram with the eight stages of the Idea phase, Intake, Facts and Product design marked as done and Architecture design marked as current
- **AND** standard output holds one line with the word `stage`, the message id and the id of the record

#### Scenario: Words after the diagram
- **WHEN** a session runs `stage "Program design" --file words.md`
- **THEN** the body of the opener holds the diagram first and the text of `words.md` after it

#### Scenario: An opener with Plannotator off
- **WHEN** a session runs `stage "Product design"` in a repo with `global.plannotator: off`
- **THEN** the log holds the `stage` record, and standard output holds one line that names the stages of the phase in order with the current one in square brackets

#### Scenario: The build opens
- **WHEN** a session runs `stage Intake` in a run whose newest `started` event has the step `build`, for a change whose design holds three slices and whose `tasks.md` has no ticked box
- **THEN** Plannotator received one opener whose diagram holds the three slices of the change, each with its number and its name, and none of them marked

#### Scenario: A build that resumes opens
- **WHEN** a session runs `stage Intake` in a build run for a change of three slices, with every box of S1 ticked
- **THEN** Plannotator received one opener whose diagram marks S1 as done and leaves S2 and S3 with no mark

#### Scenario: The build of a change with no Slices section opens
- **WHEN** a session runs `stage Intake` in a build run for a change whose design holds no `## Slices` section
- **THEN** Plannotator received one opener whose diagram holds the six stages of the build with Intake marked as current

#### Scenario: A pass of verify opens
- **WHEN** a session runs `stage "Mechanical checks"` twice in one verify run, once for each pass
- **THEN** Plannotator received two openers, each with the five stages of verify and Mechanical checks marked as current

#### Scenario: Ship opens
- **WHEN** a session runs `stage "Final review"` in a run whose newest `started` event has the step `ship`
- **THEN** Plannotator received one opener whose diagram holds the four stages of Ship with Final review marked as current

### Requirement: A stage of the build names its slice
`context-send stage` SHALL take `--slice S<n>` and SHALL write it into the `stage` record, so that the log says which slice a stage of the build works on.

#### Scenario: A stage of a slice
- **WHEN** a session runs `stage "Tests first" --slice S2` in a run of the build
- **THEN** the new `stage` record holds the name `Tests first` and the slice `S2`

#### Scenario: A slice in another form
- **WHEN** a session runs `stage Code --slice two`
- **THEN** the exit code is 2 and the log is unchanged

### Requirement: The command builds the checklist of the thread
Every message that the command sends SHALL carry the whole checklist of the thread. Before the first stage of the build it SHALL hold the steps `Idea`, `Build`, `Verify` and `Ship`. From the first stage of the build it SHALL hold `Idea`, one step `Build: S<n>` for each slice of `design.md`, `Verify` and `Ship`. A step of a phase SHALL be `doing` from the `started` event of its step and `done` from its `ended` event. In a cut run these SHALL be the steps of the part in work.

#### Scenario: Before the build
- **WHEN** the command sends a message in a run whose only `started` event has the step `idea`
- **THEN** the send holds four steps, `Idea` as `doing` and `Build`, `Verify` and `Ship` as `todo`

#### Scenario: The first stage of a build
- **WHEN** the command sends the opener of a build of a change with four slices
- **THEN** the send holds seven steps: `Idea` done, `Build: S1` to `Build: S4` to do, and `Verify` and `Ship` to do

### Requirement: A refused checklist never stops a message
When Plannotator refuses a message that carries the list with a `validation_error`, or with an `invalid_arguments` that names `steps`, the command SHALL send it again with no list. When Plannotator takes that send, the command SHALL write one line on standard error that says the checklist was refused, and SHALL treat the message as sent. When Plannotator refuses that send too, the send has failed. A refusal of another kind SHALL not be sent again.

#### Scenario: Plannotator refuses the checklist of a message
- **WHEN** the command sends a free message and Plannotator answers the call that holds `steps` with an error that names `agent_session`
- **THEN** Plannotator received a second call with the same message and no `steps`, standard error says that the checklist was refused, standard output holds the line of the message, and the exit code is 0

#### Scenario: Plannotator refuses a list for its size
- **WHEN** the command sends a free message and Plannotator answers the call that holds `steps` with a `validation_error` that names a step
- **THEN** Plannotator received a second call with the same message and no `steps`, standard error says that the checklist was refused, and the exit code is 0

#### Scenario: The inbox call command refuses a list for its size
- **WHEN** the command sends a free message and Plannotator answers the call that holds `steps` with `invalid_arguments: Input validation error: Invalid arguments for tool send_message: steps: Too big: expected array to have <=12 items`
- **THEN** Plannotator received a second call with the same message and no `steps`, standard error says that the checklist was refused, and the exit code is 0

#### Scenario: The message is refused with and without the list
- **WHEN** Plannotator answers the call that holds `steps` and the call with no `steps` each with a `validation_error`
- **THEN** Plannotator received two calls, standard error holds the error of the second call and no line on a refused checklist, and the exit code is 1

#### Scenario: A refusal of another kind
- **WHEN** Plannotator answers the call that holds `steps` with an error whose code is not `validation_error`, or with an `invalid_arguments` whose message does not name `steps`
- **THEN** Plannotator received one call and the exit code is 1

### Requirement: stage updates the checklist of the thread
At a stage that has no opener, `stage` SHALL replace the checklist of the thread with the list that the command builds, with the action `steps` of Plannotator and no message, after it writes the record. It SHALL do so only with Plannotator on, a session in the shell, a thread of the run and no `--print`. A refused or failed update SHALL not fail the call: the command SHALL write one line on standard error and exit 0.

#### Scenario: A stage of a slice turns its step to in work
- **WHEN** a session runs `stage "Tests first" --slice S3` in a build of four slices whose run has a thread
- **THEN** Plannotator received one call of the action `steps` for the thread of the run, whose list holds `Build: S3` as `doing`, no message was sent, and the exit code is 0

#### Scenario: The update of the checklist is refused
- **WHEN** a session runs `stage Facts` in a run with a thread and Plannotator refuses the call of the action `steps`
- **THEN** the log holds the new `stage` record, standard error names the refusal, standard output holds the line of the stage, and the exit code is 0

#### Scenario: A printed stage updates no checklist
- **WHEN** a session runs `stage Facts --print` in a run with a thread
- **THEN** the log holds the new `stage` record and Plannotator is not called

### Requirement: A step of a slice follows the log and the task file
The command SHALL read the slices from the change folder `openspec/changes/<name of the run folder>/` of the current checkout. A step of a slice SHALL be `doing` when the newest `stage` record names the slice, and `done` when every box of its section of `tasks.md` is ticked. With no such change folder, it SHALL hold the steps of the phases alone.

#### Scenario: A build of four slices
- **WHEN** the command sends a message in a build of a change with four slices, the newest `stage` record names `S2`, and every box of section 1 of `tasks.md` is ticked
- **THEN** the send holds `Build: S1` done, `Build: S2` doing, and `Build: S3` and `Build: S4` to do

#### Scenario: No change folder
- **WHEN** the checkout holds no change folder of the name of the run folder
- **THEN** the send holds the steps of the phases alone, and the exit code is 0

### Requirement: A checklist past twelve steps folds around the open slices
When the steps would pass twelve, the command SHALL fold them in this order, and stop when twelve hold them: `Verify` and `Ship` into one step `Verify and ship`; each run of two or more done slices in a row into one step `Build: S<first> to S<last>`, with the progress line of the build in the note of the last such step; the open slices furthest ahead into one last step of that form. The slice in work and the open slice right after it SHALL each keep a step of their own.

#### Scenario: A build of eleven slices
- **WHEN** the command sends a message in a build of a change with eleven slices and forty tasks, the first three slices done with nine ticked boxes, and the newest `stage` record names `S4`
- **THEN** the send holds eleven steps: `Idea` done, `Build: S1 to S3` done with `S3 of 11 done · 9/40 tasks` in its note, `Build: S4` doing, `Build: S5` to `Build: S11` to do, and `Verify and ship` to do
- **AND** it holds no step `Build` and no step `Build: S1`

#### Scenario: A build of ten slices with none done
- **WHEN** the command sends a message in a build of a change with ten slices, none of them done
- **THEN** the send holds twelve steps: `Idea`, `Build: S1` to `Build: S10`, and `Verify and ship`

#### Scenario: A build of fourteen slices with none done
- **WHEN** the command sends a message in a build of a change with fourteen slices, none of them done
- **THEN** the send holds twelve steps: `Idea`, `Build: S1` to `Build: S9`, `Build: S10 to S14` to do, and `Verify and ship`

#### Scenario: Done slices after an open slice
- **WHEN** the command sends a message in a build of a change with fourteen slices, `S1` open, `S2` to `S12` done, and the newest `stage` record names `S13`
- **THEN** the send holds six steps: `Idea`, `Build: S1` to do, `Build: S2 to S12` done, `Build: S13` doing, `Build: S14` to do, and `Verify and ship`

#### Scenario: The open slice after the slice in work
- **WHEN** the command builds the list of a build of a change with fourteen slices, none of them done, and the newest `stage` record names `S9`
- **THEN** the list holds `Build: S9` doing, `Build: S10` to do as a step of its own, and `Build: S11 to S14` to do

### Requirement: The tests of the send command run with and without plannotator
The tests of the send command SHALL run its command line on a temporary run folder with a stand-in program for Plannotator, named by `CONTEXT_PLANNOTATOR`, in every environment. On a machine where the real `plannotator` is installed, one test SHALL also send a round into a scratch Inbox of the real `plannotator` and read it back with `context-inbox read`, and SHALL write nothing to the Inbox of the person.

#### Scenario: CI has no plannotator
- **WHEN** the CI workflow runs the unit tests
- **THEN** the tests with the stand-in program pass, and the test of the real `plannotator` is reported as skipped

#### Scenario: A round through the real plannotator
- **WHEN** a maintainer runs the unit tests on a machine where `plannotator` is installed
- **THEN** a round that the command sent into the scratch Inbox is read back by `context-inbox read` with no second `status` `sent`, and the Inbox of the maintainer holds no new message

### Requirement: The reference of the context commands describes the send command
`skills/context/REFERENCE.md` SHALL describe `context-send` as it describes each other command: the three words, each option, the form of an item of a round, the line it prints, each exit code with its cause, the variable `CONTEXT_PLANNOTATOR`, and the stages that have an opener. Its count of the commands SHALL include the send command.

#### Scenario: The reference names each word and each exit code
- **WHEN** `skills/context/REFERENCE.md` is read
- **THEN** it holds a section for `context-send` that names `ask`, `stage` and `say`, each option, and the exit codes 0, 1 and 2 with their causes, and its opening counts nine commands

### Requirement: Refused supersedes refs never stop a message
When Plannotator refuses a message that carries `supersedes` with `invalid_supersedes`, the command SHALL send it again with no `supersedes` and the rest unchanged. When Plannotator takes that send, the command SHALL write one line on standard error that names the refs not withdrawn, and SHALL treat the message as sent. When Plannotator refuses that send too, the send has failed. The command SHALL never replace a card that the owner ticked.

#### Scenario: The owner ticked the card that a message withdraws
- **WHEN** a session runs `say --file note.md --done msg_1/a-1 --supersedes msg_1/q-2` and Plannotator answers the first call with `invalid_supersedes: supersedes msg_1/q-2: the person has picked "Build" on msg_1/q-2 and it may still be sent, so it was not replaced.`
- **THEN** Plannotator received a second call with the same body and `done` and no `supersedes`, standard error names `msg_1/q-2` as not withdrawn, standard output holds the line of the message, and the exit code is 0

#### Scenario: The message is refused with and without the refs
- **WHEN** Plannotator answers the call that holds `supersedes` with `invalid_supersedes` and the call with no `supersedes` with another error
- **THEN** Plannotator received two calls, standard error holds the error of the second call, and the exit code is 1

#### Scenario: The list and the refs are both refused
- **WHEN** Plannotator answers the call that holds `steps` and `supersedes` with `invalid_arguments` that names `steps`, and the call with no `steps` with `invalid_supersedes`
- **THEN** Plannotator received three calls, the last with neither `steps` nor `supersedes`, standard error holds one line for the checklist and one for the refs, and the exit code is 0

### Requirement: ask asks the four tests of each item
`context-send ask` SHALL take, in each item of its file, the answers of the four tests as `tests`, an object with the keys `new`, `shape`, `weight` and `fork`, and the parts as `topic`, `shows_file` (the path of a file that holds one fenced block), `cost`, and `leads` on each choice. It SHALL refuse a round with an item that the checks of a question refuse, an item with no `tests` among them, before it writes or sends, and SHALL name the item and the test on standard error.

#### Scenario: An item with no answers is refused
- **WHEN** a session runs `ask --file round.json` and the second item of the file holds no `tests`
- **THEN** the exit code is 1, the log holds no new question, Plannotator received no call, and standard error names `item 2` and the four tests

#### Scenario: An item names its shows file
- **WHEN** a session runs `ask` with an item that holds `shape` as `yes` and `shows_file` with the path of a file of one Mermaid block
- **THEN** the new question record holds that block as `shows`, and no path of the file

#### Scenario: An item whose shows file does not exist
- **WHEN** a session runs `ask` with an item whose `shows_file` names no file
- **THEN** the exit code is 2, the log holds no new question, and Plannotator received no call

### Requirement: ask sends an explained question as a section above its card
`context-send ask` SHALL send each question of the round in the form that `context-print cards` gives: a question with at least one yes as a section above its card, and the questions with four answers of `no` together under the heading `Quick questions`, after the sections. A round SHALL stay one message under one key, with the words of `--intro-file` first.

#### Scenario: A question with one yes goes out as a section
- **WHEN** a session runs `ask` with one item that answers the four tests, `new` as `yes`, with an `topic` text
- **THEN** Plannotator received one message whose body holds a heading with the first line of the question, a paragraph that opens with the bold words `What this is about.` and holds the `topic` text, and then the `:::question` block
- **AND** the log holds the question and one `status` `sent` for it

#### Scenario: Each yes adds its part to the section
- **WHEN** a session runs `ask` with one item with four answers of `yes`, an `topic` text, a shows file of one fenced block, a `cost` text and a `leads` text on each choice
- **THEN** the body of the message holds, above the card and in this order, the paragraph on what the question is about, the fenced block, the paragraph on what a wrong pick costs, and one line for each choice on what it leads to

#### Scenario: The sections come first and the quick questions together
- **WHEN** a session runs `ask --intro-file intro.md` with three items, the first and the third with four answers of `no` and the second with a yes
- **THEN** Plannotator received one message whose body holds the text of `intro.md`, then the section of the second question, then the heading `Quick questions`, then the cards of the first and the third question

### Requirement: The opener of a design level says what the level before settled
At Architecture design, Program design, and Slices and tests, the opener SHALL hold, after the diagram, the heading `Settled at <level before>` with one line for each decision and each answered question of the scope of that level that the log holds since the newest `stage` record `Intake` of the Idea phase and that no later record replaced: the first line of its question, its pick or answer cut at 160 characters, and who decided. It SHALL then hold one fixed sentence on what the level settles.

#### Scenario: The opener of Architecture design lists what Product design settled
- **WHEN** a session runs `stage "Architecture design"` in a run whose log holds, since its newest `stage` record `Intake` of the Idea phase, one question of the scope `product` that the owner answered and one decision of the agent of that scope
- **THEN** the body of the opener holds the diagram, then the heading `Settled at Product design` with two lines, one that names the owner and one that names the agent, each with the first line of its question and its answer or pick
- **AND** the body then holds the sentence on what Architecture design settles

#### Scenario: What a line of the list holds
- **WHEN** the log holds, since its newest `stage` record `Intake` of the Idea phase and in the scope `product`, a decision that a later decision replaced, a question that is still open, and a card that the owner answered with two picks, and a session runs `stage "Architecture design"`
- **THEN** the list holds one line for the later decision and none for the replaced decision or for the open question, and the line of the card holds both picks with `; ` between them

#### Scenario: A level before that settled nothing new
- **WHEN** a session runs `stage "Program design"` in a run whose log holds no decision and no answered question of the scope `architecture` since its newest `stage` record `Intake` of the Idea phase
- **THEN** the body of the opener holds, after the diagram, one sentence that says that nothing new was settled at Architecture design, and no list

#### Scenario: A list past twelve lines goes into an attached file
- **WHEN** a session runs `stage "Slices and tests"` in a run whose log holds fourteen decisions of the scope `program-design` since its newest `stage` record `Intake` of the Idea phase
- **THEN** the body of the opener says that fourteen decisions were settled and holds no line of the list, and the message carries one attachment, a file under the run folder that holds the fourteen lines

#### Scenario: An opener with Plannotator off prints the list and the words
- **WHEN** a session runs `stage "Architecture design" --file words.md` in a repo with `global.plannotator: off`
- **THEN** standard output holds the line of the stage names with the current one in square brackets, then the list of what Product design settled, then the text of `words.md`

### Requirement: The checklist of a cut run names its parts
In a run whose log holds a `part` event, the checklist SHALL hold one step `Part <n>: <name of the change>`, done, for each part that ended with an `ended` event of the step `ship`, then the steps of the part in work, then one step `Part <n>`, to do, for each part to come. Only the events and the `stage` records after the newest such `ended` event SHALL count for the part in work.

#### Scenario: A later part of a cut run
- **WHEN** the command sends a message in a run whose log holds the `part` event of part 1 of 3 of the change `first-change`, the `started` and `ended` events of the four steps of that part, and then one `started` event of the step `idea`
- **THEN** the send holds six steps: `Part 1: first-change` done, `Idea` doing, `Build`, `Verify` and `Ship` to do, and `Part 3` to do

#### Scenario: A run with no part event keeps its list
- **WHEN** the command sends a message in a run whose log holds no `part` event and one `started` event of the step `idea`
- **THEN** the send holds the four steps `Idea`, `Build`, `Verify` and `Ship`, and no step of a part

### Requirement: The parts of a cut run fold before the slices
When the checklist of a cut run passes twelve steps, the command SHALL first fold the parts that ended into one step `Parts <first> to <last>`, done, and the parts to come into one step of that form, to do, and SHALL apply the folds of the slices only while the list still passes twelve.

#### Scenario: A cut run past twelve steps folds its parts
- **WHEN** the command sends a message in the build of part 3 of 5 of a cut run, with nine slices of which none is done
- **THEN** the send holds the step `Parts 1 to 2`, done, and the step `Parts 4 to 5`, to do, and no step for a single other part

### Requirement: The command withdraws the card of a question that was settled outside the Inbox
Every message that the command sends SHALL name, in its list `supersedes`, the card of each question of the run that holds a `status` `sent` with a card of the thread, that an answer from outside the Inbox settled or that was dropped, and that holds no `status` `withdrawn`. After a send that Plannotator took, the command SHALL write one `status` `withdrawn` for each such question.

#### Scenario: A question answered in the chat
- **WHEN** a question of the run holds a `status` `sent` with the card `msg_1/q-1`, an `answer` that the session recorded from the chat, and the session runs `say --file note.md`
- **THEN** the message that Plannotator received holds `msg_1/q-1` in its list `supersedes`, and the log holds one new `status` `withdrawn` for that question

#### Scenario: A dropped question
- **WHEN** a question of the run holds a `status` `sent` with the card `msg_1/q-2` and a `status` `dropped`, and the session sends the opener of a stage
- **THEN** the opener holds `msg_1/q-2` in its list `supersedes`, and the log holds one new `status` `withdrawn` for that question

#### Scenario: The ids of the caller go with the list
- **WHEN** a question that was answered in the chat holds the card `msg_1/q-1`, and the session runs `say --file note.md --supersedes msg_2/q-9`
- **THEN** the message holds both `msg_1/q-1` and `msg_2/q-9` in its list `supersedes`

#### Scenario: A printed message withdraws nothing
- **WHEN** a question that was answered in the chat holds a card, and the session runs `say --file note.md --print`
- **THEN** Plannotator received no call, the log holds no `status` `withdrawn`, and the next message that is sent names the card

#### Scenario: A card is withdrawn only once
- **WHEN** the session then sends a second message with `say`
- **THEN** that message holds no list `supersedes`, and the log holds no second `status` `withdrawn`

#### Scenario: An answer that came from the Inbox withdraws nothing
- **WHEN** a question of the run holds a `status` `sent` and an `answer` that `context-inbox read` wrote from the card, and the session sends a message
- **THEN** the message holds no list `supersedes`, and the log holds no `status` `withdrawn`

### Requirement: A refused withdrawal is not tried again
When Plannotator refuses the list `supersedes` of a message with the code `invalid_supersedes` and takes the message with no list, as the requirement Refused supersedes refs never stop a message says, the command SHALL write for each card that it added to the list itself a `status` `withdrawn` whose `ref` says that the withdrawal was refused, so that no later send names the card again.

#### Scenario: Plannotator refuses the list of withdrawn cards
- **WHEN** Plannotator refuses a message that names a card in `supersedes`, which the command added for a question settled outside the Inbox, with the code `invalid_supersedes`
- **THEN** the command sends the message again with no list, the exit code is 0, one line on standard error says that the withdrawal was refused, and the log holds one `status` `withdrawn` for the question whose `ref` says that it was refused
- **AND** a later send names that card no more

### Requirement: A question that replaces an open question names its card
When an item of `ask` replaces a question of the run that holds a `status` `sent` with a card of the thread and no `status` `withdrawn`, the block of the new question SHALL hold a line `Replaces: <message id>/<key>` with that card, and after a send that Plannotator took the command SHALL write one `status` `withdrawn` for the replaced question.

#### Scenario: The block of a replacing question
- **WHEN** a session runs `ask` with one item whose `replaces` names an open question that was sent as the card `msg_1/q-1`, with the same first line as that question
- **THEN** the exit code is 0, the block of the new question in the message holds the line `Replaces: msg_1/q-1`, and the log holds one `status` `withdrawn` for the replaced question

### Requirement: The word slice sends the summary of a finished slice
`context-send slice S<n> --run <run folder>` SHALL read the slice summary from `slices/S<n>.md` in the change folder of the run and send one message to the thread of the run: a first line that names the slice, the slice diagram, the summary, and the progress line `S<n> of <total> done · <done>/<all> tasks`. It SHALL print the word `slice` and the message id. The message SHALL carry a key made from the run, the slice and the summary.

#### Scenario: The second of four slices is finished
- **WHEN** a session runs `slice S2` in a run whose change has four slices and sixteen tasks, seven of them ticked, every box of the section of S2 ticked, and a summary in `slices/S2.md`
- **THEN** Plannotator received one message whose body holds a first line that names S2, the text of the summary and the line `S2 of 4 done · 7/16 tasks`
- **AND** standard output holds one line with the word `slice` and the message id

#### Scenario: A second run posts no second message
- **WHEN** a session runs the same `slice S2` twice with the same summary
- **THEN** both calls gave Plannotator the same idempotency key

#### Scenario: The print mode sends nothing
- **WHEN** a session runs `slice S2 --print`
- **THEN** standard output holds the body of the message, and Plannotator received nothing

#### Scenario: A summary with Plannotator off
- **WHEN** a session runs `slice S2` in a repo with `global.plannotator: off`
- **THEN** standard output holds the body of the message, Plannotator received nothing, and the exit is 0

#### Scenario: No summary file
- **WHEN** a session runs `slice S2` and the change folder holds no `slices/S2.md`
- **THEN** the command names the missing file on standard error, sends nothing and exits 1

#### Scenario: A name that is no slice of the change
- **WHEN** a session runs `slice S9` in a run whose change has four slices
- **THEN** the command names the slices of the change on standard error, sends nothing and exits 1

#### Scenario: A slice with an open task
- **WHEN** a session runs `slice S2` while the section of S2 in `tasks.md` holds an open box
- **THEN** the command says on standard error that the slice is not finished, sends nothing and exits 1

#### Scenario: A slice with no task box
- **WHEN** a session runs `slice S2` while the section of S2 in `tasks.md` holds no box, or `tasks.md` has no section for S2
- **THEN** the command says on standard error that the slice is not finished, sends nothing and exits 1

#### Scenario: A name that has not the form of a slice
- **WHEN** a session runs `slice two` or `slice S0`
- **THEN** the command names the form `S<n>` on standard error, sends nothing and exits 2

#### Scenario: A shell that names no session
- **WHEN** a session runs `slice S2` in a shell with no `CLAUDE_CODE_SESSION_ID`
- **THEN** standard output holds the body of the message, and Plannotator received nothing

#### Scenario: Plannotator refuses the message of a slice
- **WHEN** a session runs `slice S2` and Plannotator refuses the send
- **THEN** standard error holds the refusal of Plannotator, standard output holds no line with the word `slice`, and the exit is 1

### Requirement: A summary that breaks a limit is refused
The word `slice` SHALL refuse a summary that holds more than 250 words of prose, more than one diagram, more than one snippet, a snippet of more than 15 lines, or no line that starts with `Departures:`. Prose SHALL be every line outside a fenced block; a diagram SHALL be a block fenced as `mermaid`, and a snippet any other fenced block. A refusal SHALL write one line for each cause on standard error, send nothing and exit 1, also with `--print`.

#### Scenario: A summary of 251 words of prose
- **WHEN** a session runs `slice S1` on a summary whose lines outside a fenced block hold 251 words
- **THEN** standard error holds one line that names the limit of 250 words and the count 251, Plannotator received nothing, and the exit is 1

#### Scenario: A diagram and a snippet are not counted
- **WHEN** a session runs `slice S1` on a summary of 250 words of prose, one block fenced as `mermaid` and one other fenced block of 15 lines
- **THEN** the message is sent, and its body holds both blocks

#### Scenario: Two diagrams
- **WHEN** a session runs `slice S1` on a summary with two blocks fenced as `mermaid`
- **THEN** standard error holds one line that names the limit of one diagram, and the exit is 1

#### Scenario: Two snippets
- **WHEN** a session runs `slice S1` on a summary with two fenced blocks that are no diagram
- **THEN** standard error holds one line that names the limit of one snippet, and the exit is 1

#### Scenario: A snippet of 16 lines
- **WHEN** a session runs `slice S1` on a summary whose snippet holds 16 lines between its fences
- **THEN** standard error holds one line that names the limit of 15 lines and the count 16, and the exit is 1

#### Scenario: No line on departures
- **WHEN** a session runs `slice S1` on a summary with no line that starts with `Departures:`
- **THEN** standard error holds one line that asks for the line on departures, and the exit is 1

#### Scenario: Two causes at once
- **WHEN** a session runs `slice S1 --print` on a summary of 300 words of prose with no line on departures
- **THEN** standard error holds two lines, one for each cause, standard output holds no message, and the exit is 1

### Requirement: The command draws the slices of a change
The slice diagram SHALL be one Mermaid flowchart with one box for each slice of the `## Slices` section of `design.md`, in order, each with its number and its name. A slice whose section of `tasks.md` has a box and every box ticked SHALL be marked as done. In the message of a finished slice, that slice SHALL be marked as current in place of done. A change whose design holds no Slices section SHALL get no slice diagram, and its message of a finished slice SHALL hold none.

#### Scenario: The second of three slices is finished
- **WHEN** a session runs `slice S2` in a run whose change has three slices, with every box of S1 and of S2 ticked
- **THEN** the body of the message holds one Mermaid diagram with a box for each of the three slices, each with its number and its name, S1 marked as done, S2 marked as current and S3 with no mark

#### Scenario: A change with no Slices section
- **WHEN** a session runs `slice S1` in a run whose change has a `tasks.md` with two sections and no `## Slices` section in a design
- **THEN** the message is sent with the summary and the progress line, and its body holds no slice diagram
