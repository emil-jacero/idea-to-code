## MODIFIED Requirements

### Requirement: The skill idea-to-code:context is the one home of the rules
The skill `skills/context/SKILL.md` SHALL hold the nine rules of the log, each with its command: a round asked with `context-send ask`, a decision for every choice, an owner answer typed in the chat, a plain want, like or correction, a note for each lead of Verify, the start and the end of a step, the start of a stage with `context-send stage`, the link of the thread, and the read of the Inbox before a reply. The prose files of the grill SHALL point at it and restate no form of the old ledger.

#### Scenario: The skill names each rule
- **WHEN** the text of `skills/context/SKILL.md` is read
- **THEN** it names each of the nine rules with the command that follows it

#### Scenario: The prose files of the grill restate no form
- **WHEN** `skills/grilling/LEDGER.md`, if it stands, and `skills/grilling/RUN.md` are read
- **THEN** neither holds the form of `questions.yaml`, and neither holds `run.yaml`, and each names `idea-to-code:context` where it speaks of the record of a run

## REMOVED Requirements

### Requirement: The Inbox skill uses the card print and the reader
**Reason**: A session no longer sends the output of the card print with the Inbox tool. The send command writes, sends and records a round in one call.
**Migration**: The requirement "The Inbox skill asks through the send command and reads with the reader" takes its place, with both of its scenarios.

## ADDED Requirements

### Requirement: The Inbox skill asks through the send command and reads with the reader
The text of `skills/inbox/SKILL.md` SHALL ask a round with `context-send ask`, and SHALL name no send of the output of `context-print cards`. It SHALL link the thread of the run with an `event` of the kind `thread` on the first send, which the session makes itself, and SHALL name `context-inbox read` as the read of the owner's answers.

#### Scenario: A round of questions
- **WHEN** the text of `skills/inbox/SKILL.md` is read
- **THEN** it runs `context-send ask` for a round, and names no send of the output of `context-print cards` and no `ledger.py cards`, `place` or `pull`

#### Scenario: The thread is linked
- **WHEN** the same text is read for the first send of a run
- **THEN** it writes `context-record add event --kind thread` with the thread id and the name, before the first `context-send` of the run
