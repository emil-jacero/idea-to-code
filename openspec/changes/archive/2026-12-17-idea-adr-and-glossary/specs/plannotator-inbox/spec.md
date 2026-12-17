## ADDED Requirements

### Requirement: The form of a multi-choice card
A question of several picks that a run puts to the owner SHALL be one `:::question-multi` block that the ledger tool printed: the question, a background of one to three sentences, each box as a plain label with its detail, a last box `None of these`, one `Recommended:` line that names each recommended label, a `Why:` line, and a `Stakes:` line with each `Stopped:` or `Holds up:` line. It SHALL hold no `Pros:` or `Cons:` line, and no mark of the recommendation in a label.

#### Scenario: A built multi-choice card
- **WHEN** the session sends a card with three boxes, the first and the third of them recommended
- **THEN** the block is a `:::question-multi` block with four plain labels, the last of them `None of these`, and one `Recommended:` line that names the first and the third label

### Requirement: The cards of one level go in one message
The cards that one level of the design ends with SHALL go in one Inbox message, one block each.

#### Scenario: Two cards of one level
- **WHEN** the end of Architecture design holds an ADR card and a glossary card
- **THEN** the thread of the run gets one message that holds both blocks

## MODIFIED Requirements

### Requirement: The form of a question block
Each question block of one pick SHALL hold the question, a background of one to three sentences, each choice as a plain label with no letter, a `Pros:` line and a `Cons:` line under each choice, then a `Recommended: <label>` line and a `Why:` line, and a `Stakes:` line with each `Stopped:` or `Holds up:` line. No label SHALL hold "(recommended)", and the recommended choice SHALL keep its place in the natural order. A question of several picks has the form of a multi-choice card.

#### Scenario: A built question block
- **WHEN** the session sends a question with three choices, the second of them recommended, that stops the run
- **THEN** the block holds three labels with no letter in their order, a `Pros:` and a `Cons:` line under each, `Recommended:` with the second label, a `Why:` line, a `Stopped:` line and a `Stakes:` line
