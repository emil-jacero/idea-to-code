## ADDED Requirements

### Requirement: The resume print shows what the Inbox brought
`context-print resume` SHALL list the records whose source kind is `inbox` and that were written after the run's newest `event` before the resume, by type and kind (a `status` by its state, and a fault with its `why`), and the last Plannotator `seq` that the reader consumed, from `inbox-cursor.json`. With no cursor file it SHALL say that the Inbox was not read.

#### Scenario: The Inbox brought an answer and a reaction
- **WHEN** after the newest `event` the reader wrote an `answer` and an `interaction` of kind `reaction`, and `inbox-cursor.json` holds the `seq` 41
- **THEN** `resume` lists the answer with its question and the reaction, and shows the `seq` 41

#### Scenario: A status from the Inbox shows its state
- **WHEN** after the newest `event` the reader wrote a `status` `sent` and a `status` `fault` with a `why`
- **THEN** `resume` lists each with its state, `sent` or `fault`, and the fault with its `why`

#### Scenario: The Inbox was not read
- **WHEN** the run folder holds no `inbox-cursor.json`
- **THEN** `resume` says that the Inbox was not read, and exits 0
