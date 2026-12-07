# Spec Delta

## ADDED Requirements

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
