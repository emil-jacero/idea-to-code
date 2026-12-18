## ADDED Requirements

### Requirement: A multi-choice card is a question of the kind multi
`context-record add question --kind multi` SHALL write a card: a question that the owner answers by ticking none, one or several boxes. Each `--choice` SHALL be a box, with an optional one-line `--detail`. `recommended_picks` SHALL hold each recommended label, or `None of these` alone when the card recommends no box, and `predicted_picks` MAY hold the labels that the agent expects, in the same form. A card SHALL need its background and its `recommended_picks`.

#### Scenario: A card with three boxes
- **WHEN** a session runs `context-record add question --kind multi` with an ask, a background, three choices, a detail for the first choice, and the first and the third label as `--recommended-picks`
- **THEN** the exit code is 0, and the log holds one open `question` of the kind `multi` with the three labels in their order, the detail of the first, and the two recommended labels as a list

#### Scenario: A card that recommends no box
- **WHEN** a session writes a card of two boxes with `--recommended-picks "None of these"`
- **THEN** the exit code is 0, and the `recommended_picks` of the card hold `None of these` alone

#### Scenario: A card with no recommendation
- **WHEN** a session writes a card of two boxes with no `--recommended-picks`
- **THEN** the exit code is 1, standard error names `recommended_picks`, and the log is unchanged

### Requirement: A malformed card is refused
`context-record add question` SHALL refuse a card with a `pro`, a `con`, a `recommended` or a `predicted`; a box labelled `None of these` in any case; a label that holds a dash with a space on each side; two boxes with one label; a pick that is no label; and `None of these` beside another label. It SHALL refuse a `detail`, `recommended_picks` or `predicted_picks` on a question of another kind. A refusal SHALL exit 1, name each cause on standard error and write nothing.

#### Scenario: A card with a pro
- **WHEN** a session writes a card of two boxes with a `--pro` for one of them
- **THEN** the exit code is 1, standard error names `pro`, and the log is unchanged

#### Scenario: A box for none
- **WHEN** a session writes a card with a box labelled `none of these`
- **THEN** the exit code is 1, standard error names the label, and the log is unchanged

#### Scenario: Two boxes with one label
- **WHEN** a session writes a card whose two boxes hold the same label
- **THEN** the exit code is 1, standard error names the label, and the log is unchanged

#### Scenario: A label with the dash of a detail
- **WHEN** a session writes a card with a box labelled `Retries — in the config`
- **THEN** the exit code is 1, standard error names the label, and the log is unchanged

#### Scenario: A recommended pick that is no box
- **WHEN** a session writes a card of the boxes `Queue` and `Gateway` with `--recommended-picks Cache`
- **THEN** the exit code is 1, standard error names `Cache`, and the log is unchanged

#### Scenario: None beside a box
- **WHEN** a session writes a card with `--recommended-picks "None of these"` and `--recommended-picks Queue`
- **THEN** the exit code is 1, standard error names `None of these`, and the log is unchanged

#### Scenario: A detail on a question of one pick
- **WHEN** a session writes a question with no `--kind multi` and a `--detail` on a choice
- **THEN** the exit code is 1, standard error names `detail`, and the log is unchanged

### Requirement: A card is answered with its picks
`context-record answer` on a card SHALL take `--pick` once for each ticked box, as a label or a letter, or `--pick none` alone for no box, or `--other` with the owner's words. It SHALL write an `answer` whose `picks` hold the labels in the order of the boxes, or `None of these` alone. Only an answer by `owner` or a delegated answer SHALL settle a card. A card SHALL need no why. `context-record answer` SHALL take no `--note`: the owner's note comes from the Inbox, and the reader writes it.

#### Scenario: Two picks by letter
- **WHEN** the owner ticks the third and the first box of an open card of three boxes, and the session runs `context-record answer` with `--pick c --pick a --by owner` and the owner's words as `--quote`
- **THEN** the log holds an `answer` whose `picks` are the first and the third label in that order, the card is no longer open, and `context-record check --settled` lists nothing for it

#### Scenario: No box
- **WHEN** the session answers an open card with `--pick none --by owner` and a quote
- **THEN** the `picks` of the answer hold `None of these` alone

#### Scenario: A delegated answer of a card
- **WHEN** the session answers an open card with `--delegated --pick b`
- **THEN** the answer is by `agent`, its `delegated` is true, and its `picks` hold the second label

#### Scenario: An answer of the agent on a card
- **WHEN** the session answers an open card with `--by agent --pick a`, and again with `--by rule --rule AGENTS.md --pick a`
- **THEN** each call exits 1, standard error names the owner and the delegated answer, and the log is unchanged

#### Scenario: A choice on a card
- **WHEN** the session answers an open card with `--choice a`
- **THEN** the exit code is 1, standard error names `--pick`, and the log is unchanged

#### Scenario: A pick on a question of one pick
- **WHEN** the session answers an open question of the kind `single` with `--pick a`
- **THEN** the exit code is 1, standard error names `--choice`, and the log is unchanged

#### Scenario: None beside a box in an answer
- **WHEN** the session answers an open card with `--pick none --pick a`
- **THEN** the exit code is 1, standard error names `None of these`, and the log is unchanged

#### Scenario: A pick that names no box
- **WHEN** the session answers an open card of three boxes with `--pick d`
- **THEN** the exit code is 1, standard error lists the labels of the card, and the log is unchanged
