## ADDED Requirements

### Requirement: A ticked card becomes an answer with its picks
When the answer of a `:::question-multi` card that matches an open card was sent, `context-inbox read` SHALL write an `answer` by `owner` whose `picks` hold the ticked labels in the order of the boxes, or `None of these` alone when only that box was ticked. The note SHALL be the `why` and the `quote`. Words with no tick SHALL give `other`. A card with ticks and no note SHALL be settled with no why.

#### Scenario: Two ticks and a note
- **WHEN** the owner ticked the third and the first box of a sent card of three boxes, wrote a note, and sent the reply, and the reader runs
- **THEN** the log holds one `answer` whose `picks` are the first and the third label in that order, with the note as its `why` and its `quote`

#### Scenario: Only the box for none
- **WHEN** the owner ticked only `None of these` and sent the reply, and the reader runs
- **THEN** the `picks` of the answer hold `None of these` alone

#### Scenario: Words with no tick
- **WHEN** the owner answered the card in words that tick no box, and the reader runs
- **THEN** the answer holds the words as `other` and no `picks`

#### Scenario: A tick that the card did not recommend, with no note
- **WHEN** the owner ticked a box that the card does not recommend, wrote no note, and sent the reply, and the reader runs
- **THEN** the log holds the answer with no `why`, and `context-record check --settled` lists nothing for the card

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
