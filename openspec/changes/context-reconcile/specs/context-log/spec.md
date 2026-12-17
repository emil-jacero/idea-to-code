## ADDED Requirements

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
