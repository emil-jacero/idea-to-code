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

### Requirement: The second look reads the picks of a card
The replay SHALL compare two answers of a card by the set of their picks. A card that replaces a card and is settled with another set SHALL mark each decision that the old card opened for a second look; the same set in another order SHALL mark nothing.

#### Scenario: A card settled again with other picks
- **WHEN** a card that replaces a settled card is settled with another set of picks, and a decision names the old card as its `opened_by`
- **THEN** `context-record check --settled` lists that decision as waiting for a second look

#### Scenario: A card settled again with the same picks
- **WHEN** the replacing card is settled with the same labels in another order
- **THEN** `context-record check --settled` lists no second look for that decision

### Requirement: An answer keeps the owner's note
The type `answer` SHALL hold the field `note`: the owner's note from the Inbox, in the owner's words, on an answer of any kind of question (single, multi or text). The field `why` SHALL stay the reason of an answer: the reason the owner gave in the chat, or the reason of a delegated answer or of a rule. An owner answer that picks another label than the recommended one SHALL need no why when it holds a why or a note.

#### Scenario: A note on an answer
- **WHEN** a log holds an owner answer with a `note` and no `why`
- **THEN** `context-record check` passes, and the replayed answer holds the note

#### Scenario: A note meets the need of a why
- **WHEN** an owner answer picks a label other than the recommended one and holds a note and no why
- **THEN** the question is settled and is not listed as needing a why

### Requirement: An answer of the agent keeps its doubt apart from the owner's note
The type `answer` SHALL hold the optional field `doubt`: the agent's doubt about an answer that the agent gave, as on a `decision`. The field `note` SHALL hold only the owner's words. The decisions print SHALL list a question that an answer of the agent with a doubt settled under Least confident, with that doubt, as it lists a decision of the agent with a doubt, a card included. Such a doubt SHALL also count for the refusal of the decisions print when no doubt of the agent stands: a log whose only doubt of the agent stands on an answer is not refused.

#### Scenario: A doubt on an answer of the agent
- **WHEN** a log holds an answer by `agent` with a `doubt` and no `note`
- **THEN** `context-record check` passes, the replayed answer holds the doubt, and `context-print decisions` shows it as no note of the owner

#### Scenario: Least confident lists the doubt of an answer of the agent
- **WHEN** a log holds a question settled by an answer by `agent` with a `doubt`
- **THEN** `context-print decisions` lists that question with its doubt under Least confident

#### Scenario: A doubt on an answer meets the refusal of no doubt
- **WHEN** a log holds a decision of the agent with no doubt and a question settled by an answer by `agent` with a `doubt`
- **THEN** `context-print decisions` exits 0 and lists that question under Least confident
