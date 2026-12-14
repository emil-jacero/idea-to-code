## ADDED Requirements

### Requirement: The batch print gives one card per waiting proposal
`context-print batch` SHALL print one card for each proposal of the phase that no confirm names. The first line of a card SHALL read `Keep this as a <type>: <summary>?`, built from the record, with the owner's quote as its background. A proposal that a confirm names SHALL get no card. `--phase` SHALL pick the phase, and the default SHALL be the step of the run's newest `started` event.

#### Scenario: A waiting proposal gets one card
- **WHEN** the log holds one waiting proposal of type `like` with a summary and a quote
- **THEN** the output is one message body with one card whose first line is `Keep this as a like: <summary>?`
- **AND** the background of the card holds the quote

#### Scenario: A confirmed proposal gets no card
- **WHEN** a confirm names the proposal
- **THEN** the output holds no card for it

#### Scenario: Only the phase asked for
- **WHEN** the log holds a waiting proposal of the phase `idea` and one of the phase `build`, and `--phase build` is given
- **THEN** the output holds the card of the `build` proposal only

### Requirement: A batch card holds the six choices
Each batch card SHALL hold these choices in this order: keep as it is; keep, and make it a rule; keep, and make it a check; keep, and make it a decision record; keep, and make it a glossary term; drop. A card SHALL show no record id. The card of an `unsure` proposal SHALL also say that the owner's own words set its type, since no choice does.

#### Scenario: The choices of a card
- **WHEN** the batch is printed for one waiting proposal
- **THEN** the card holds the six choices in the order above and no id of a record

#### Scenario: The card of an unsure proposal
- **WHEN** the batch is printed for one waiting proposal of type `unsure`
- **THEN** the card holds the six choices and one line that says the owner's own words set the type

### Requirement: The batch print prints nothing when nothing waits
`context-print batch` SHALL print nothing and exit 0 when no proposal of the phase waits, which includes a run in which every proposal counts at once because the key is `direct`.

#### Scenario: Nothing waits
- **WHEN** every proposal of the phase has a confirm
- **THEN** the output is empty and the exit code is 0

#### Scenario: Direct mode leaves no batch
- **WHEN** the run holds records by `model` written in `direct` mode and no proposal
- **THEN** the output is empty

### Requirement: The batch print gives an idempotency key and a chat form
In the Inbox form, `context-print batch` SHALL write the message body to standard output and one line `idempotency_key: <key>` to standard error, and the same waiting proposals SHALL give the same key. With `--chat` it SHALL print the lettered chat form.

#### Scenario: The same key for the same batch
- **WHEN** the batch is printed twice with no change of the log
- **THEN** both runs write the same key on standard error

#### Scenario: A new proposal changes the key
- **WHEN** a proposal is added between two prints
- **THEN** the second key differs from the first

#### Scenario: The chat form
- **WHEN** `--chat` is given for two waiting proposals
- **THEN** each card is lettered and the output holds no `idempotency_key` line

### Requirement: The resume print lists the proposals that wait
`context-print resume` SHALL list each proposal that waits, with its type and summary.

#### Scenario: The resume print lists the proposals that wait
- **WHEN** the log holds two proposals and a confirm that names one of them
- **THEN** `resume` lists the other proposal with its type and summary, and not the confirmed one

### Requirement: The batch print holds no home path
`context-print batch` SHALL check its output for a home path before it writes, and when it finds one it SHALL write nothing and exit 1.

#### Scenario: A home path in a quote
- **WHEN** the quote of a waiting proposal holds the home folder path
- **THEN** the exit code is 1 and the output is empty
