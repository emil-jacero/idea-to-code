## ADDED Requirements

### Requirement: A status of the send command counts for its card
A `status` `sent` that the send command wrote for a question, with the `<message id>/<key>` of a card in `ref`, SHALL count as the status of that card. The reader SHALL write no second `status` `sent` for the card, and SHALL write the answer of the card as for any other.

#### Scenario: A card that the send command recorded
- **WHEN** the question holds a `status` `sent` by the send command with the `ref` `<message id>/<key>` of a card, and the reader then reads that card with a sent answer
- **THEN** the reader writes no `status` `sent`, and writes the `answer` that names the question

#### Scenario: A card that no one recorded
- **WHEN** a linked thread holds a card of an open question that has no `status` `sent`
- **THEN** the reader writes the `status` `sent` for it, as before
