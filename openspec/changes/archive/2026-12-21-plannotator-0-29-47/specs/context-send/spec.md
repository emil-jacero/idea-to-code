## MODIFIED Requirements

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

## ADDED Requirements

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
