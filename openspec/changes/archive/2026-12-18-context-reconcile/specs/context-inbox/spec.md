## MODIFIED Requirements

### Requirement: A sent answer becomes an answer record
When an answer of a matched card is sent (`sent_reply_id` is set), the reader SHALL write an `answer` that names the question, by `owner`, with the picked label in `choice` or the owner's words in `other`, the owner's note in `note` and in `quote`, and source kind `inbox`. The note SHALL be kept on an answer of every kind of question, and SHALL never be written as `why`. A pick that is saved and not sent MUST get no record, and a skipped question MUST stay open. A change of state of one Plannotator record SHALL become one record.

#### Scenario: A sent pick becomes an owner answer
- **WHEN** the owner picks a label of an open question, adds a note and presses Send
- **THEN** an `answer` by `owner` names the question with that label in `choice`, the note in `note` and `quote` and no `why`, and its `source.ref` holds the message id, the key and the `seq`

#### Scenario: A sent answer in the owner's own words becomes an other answer
- **WHEN** the owner sends words that are none of the labels
- **THEN** the `answer` holds them in `other` and no `choice`

#### Scenario: A pick that is saved and not sent is not recorded
- **WHEN** a question has an answer and no `sent_reply_id`
- **THEN** no `answer` is written, and the question is still open

#### Scenario: A skipped question stays open
- **WHEN** a sent reply holds the question as skipped
- **THEN** no `answer` is written and the question is still open

#### Scenario: A pick of another label with no note is written
- **WHEN** the owner sends a label other than the recommended one with no note
- **THEN** the `answer` is written with no `note` and no `why`, the exit code is 0, and the replay of the run shows the question as needing a why

#### Scenario: A pick of another label with a note
- **WHEN** the owner sends a label other than the recommended one with a note
- **THEN** the `answer` holds the note in `note` and no `why`, and the replay of the run does not show the question as needing a why

#### Scenario: Each change of a record is written once
- **WHEN** a question has three lines, a first one unanswered, then answered and saved, then sent
- **THEN** exactly one `status` `sent` and one `answer` are written for it

## ADDED Requirements

### Requirement: A ticked card becomes an answer with its picks
When the answer of a `:::question-multi` card that matches an open card was sent, `context-inbox read` SHALL write an `answer` by `owner` whose `picks` hold the ticked labels in the order of the boxes, or `None of these` alone when only that box was ticked. The ticks SHALL be the answer, and the owner's note SHALL be kept beside them in `note` and in `quote`, with no `why`. Words with no tick SHALL give `other`. A card with ticks and no note SHALL be settled with no note.

#### Scenario: Two ticks and a note
- **WHEN** the owner ticked the third and the first box of a sent card of three boxes, wrote a note, and sent the reply, and the reader runs
- **THEN** the log holds one `answer` whose `picks` are the first and the third label in that order, with the note as its `note` and its `quote`, and no `why`

#### Scenario: Only the box for none
- **WHEN** the owner ticked only `None of these` and sent the reply, and the reader runs
- **THEN** the `picks` of the answer hold `None of these` alone

#### Scenario: Words with no tick
- **WHEN** the owner answered the card in words that tick no box, and the reader runs
- **THEN** the answer holds the words as `other` and no `picks`

#### Scenario: A tick that the card did not recommend, with no note
- **WHEN** the owner ticked a box that the card does not recommend, wrote no note, and sent the reply, and the reader runs
- **THEN** the log holds the answer with no `note` and no `why`, and `context-record check --settled` lists nothing for the card

#### Scenario: A late card with the same ticks
- **WHEN** the owner answers a settled card again with the same boxes ticked in another order, and the reader runs
- **THEN** the log holds an `interaction` `late-answer` for the card and no `status` `fault`

### Requirement: An unclear card stays open
A card whose ticks hold `None of these` beside a box, or a label that is no box of the card, SHALL get no `answer`. The reader SHALL write a `status` `fault` with part `inbox` that names the card and the cause, and SHALL exit 1, and the card SHALL stay open.

#### Scenario: None of these beside a box
- **WHEN** the owner ticked `None of these` and the first box of a sent card, and the reader runs
- **THEN** the exit code is 1, the log holds a `status` `fault` that names the card and no `answer` of it, and the card is still open

#### Scenario: A tick that is no box
- **WHEN** the answer of a sent card holds a ticked label that no box of the card holds, and the reader runs
- **THEN** the exit code is 1, standard error names the label, the log holds a `status` `fault` and no `answer` of the card, and the card is still open
