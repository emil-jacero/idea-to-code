## ADDED Requirements

### Requirement: A fix round ends with one short message
When a fix round ends, the session SHALL send one short message to the thread of the run: what the round fixed, what stays open and what comes next, with `build-report.md` attached, whose `## Fix round` section holds the full report of the round. With Plannotator off the message SHALL go to the chat.

#### Scenario: A round that fixed two findings
- **WHEN** a fix round of a run with Plannotator on has fixed two findings and left none open
- **THEN** the thread of the run gets one short message that says that two findings are fixed, that none stays open and that the next pass follows, with `build-report.md` attached

#### Scenario: A round with Plannotator off
- **WHEN** a fix round ends in a repo with `global.plannotator: off`
- **THEN** the chat gets the same short message, and the session names the path of `build-report.md`
