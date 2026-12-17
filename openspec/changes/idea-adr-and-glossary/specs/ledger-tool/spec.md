## ADDED Requirements

### Requirement: A multi-choice card is an entry of the ledger
`ask --multi` SHALL write one open entry of the kind `multi` before it prints the card. The entry SHALL hold each box as an option under its letter, the detail of a box that `--detail <letter>=<text>` gives, and the recommended and the predicted letters as lists. `--recommended` and `--predicted-answer` SHALL take letters with commas between them, or the word `none` for an empty list. The call SHALL need the background, the reason, the parent and both predictions.

#### Scenario: A card with three boxes
- **WHEN** a session runs `ask --multi` with a question, a background, three boxes, a detail for the first box, `--recommended a,c`, a reason, a parent and both predictions
- **THEN** the ledger holds one open entry of the kind `multi` with the three boxes in their order, the detail of the first box, the recommended letters `a` and `c` as a list, and a time from the clock
- **AND** the output holds the same question and the same three labels

#### Scenario: A card that recommends no box
- **WHEN** a session runs `ask --multi` with two boxes and `--recommended none`
- **THEN** the entry holds an empty list of recommended letters

#### Scenario: A card with no background
- **WHEN** a session runs `ask --multi` with two boxes and no background
- **THEN** the exit code is 1, the output names the background, and the ledger holds no new entry

### Requirement: A malformed multi-choice card is refused
`ask --multi` SHALL refuse a call with `--pro` or `--con`, a box with the label `None of these`, a label that holds a dash with a space on each side of it, two boxes with one label, and a letter that names no box. A refused call SHALL exit 1 and write nothing.

#### Scenario: A card with a pro
- **WHEN** a session runs `ask --multi` with two boxes and a `--pro` for one of them
- **THEN** the exit code is 1, the output names `--pro`, and the ledger holds no new entry

#### Scenario: A box named None of these
- **WHEN** a session runs `ask --multi` with a box whose label is `None of these`
- **THEN** the exit code is 1, the output names the label, and the ledger holds no new entry

#### Scenario: Two boxes with one label
- **WHEN** a session runs `ask --multi` with two boxes that hold the same label
- **THEN** the exit code is 1, the output names the label, and the ledger holds no new entry

#### Scenario: A label that holds the dash of the detail
- **WHEN** a session runs `ask --multi` with a box whose label holds a dash with a space on each side of it
- **THEN** the exit code is 1, the output names the label, and the ledger holds no new entry

#### Scenario: A recommended letter that names no box
- **WHEN** a session runs `ask --multi` with the boxes `a` and `b` and `--recommended a,d`
- **THEN** the exit code is 1, the output names the letter `d`, and the ledger holds no new entry

### Requirement: A multi-choice card prints a box for none
The printed card SHALL hold the boxes in the order of the entry, each with its plain label and its detail, and then a last box `None of these`, which no option of the entry holds. No label SHALL hold a mark of the recommendation. When the entry recommends no box, the card SHALL recommend `None of these`.

#### Scenario: A card that recommends none names the box for none
- **WHEN** a session runs `ask --multi --format inbox` with two boxes and `--recommended none`
- **THEN** the block holds three choice lines, the last of them `None of these`, and its `Recommended:` line is `Recommended: None of these`

### Requirement: The Inbox form of a multi-choice card
With `--format inbox`, `ask --multi` SHALL print one `:::question-multi` block: the question, the background, one choice line for each box with the detail after the label, one `Recommended:` line that names each recommended label, a `Why:` line with the reason, and the `Stakes:`, `Stopped:` and `Holds up:` lines of the entry. `cards` SHALL print that block for an open card that is not yet sent, in its place among the other blocks.

#### Scenario: The Inbox form of a card
- **WHEN** a session runs `ask --multi --format inbox` with three boxes, a detail for the first box and `--recommended a,c`
- **THEN** the output is one `:::question-multi` block with four choice lines, the last of them `None of these`, the detail of the first box after its label, and one `Recommended:` line that names the first and the third label
- **AND** the block holds no `Pros:` line, no `Cons:` line, and no label with a mark of the recommendation

#### Scenario: The cards of a round hold a multi-choice card
- **WHEN** a session runs `cards` on a ledger with one open question and one open multi-choice card, neither of them sent
- **THEN** the output holds one `:::question` block and one `:::question-multi` block, in the order of the entries, and the ledger is not changed

### Requirement: The chat form of a multi-choice card
With no `--format`, `ask --multi` SHALL print the card for the chat: each box with its letter and its plain label, the box `None of these` last, one recommendation line that names the recommended letters, and a last line that asks for the letters of the boxes to tick, or for none. No label of a box SHALL hold a mark of the recommendation.

#### Scenario: The chat form of a card
- **WHEN** a session runs `ask --multi` with three boxes, `--recommended a,c` and no `--format`
- **THEN** the output lists the three boxes with the letters A, B and C, each with its plain label
- **AND** one recommendation line names A and C
- **AND** no line of a box holds a mark of the recommendation
- **AND** the output ends with a line that asks for the letters of the boxes to tick, or for none

### Requirement: A multi-choice card is settled with its picks
`answer` on an entry of the kind `multi` SHALL take `--choice` as letters with commas between them, as `none`, or as `other` with `--text`. The answer SHALL hold the picked letters as a list, empty for `none`, and the note of the owner as its why; with no `--why` it SHALL hold no why. `answer` SHALL accept `--by owner` and `--by delegated`, and SHALL refuse `--by agent`, `--by rule` and a letter that names no box, with exit 1 and the entry left open.

#### Scenario: Two boxes are picked
- **WHEN** a session runs `answer --choice a,c --by owner --why` with a note on an open multi-choice card of three boxes
- **THEN** the entry is settled, and its answer holds the letters `a` and `c` as a list, the note as the why and the time

#### Scenario: No box is picked
- **WHEN** a session runs `answer --choice none --by owner` on an open multi-choice card
- **THEN** the entry is settled, and its answer holds an empty list of letters

#### Scenario: A pick with no why
- **WHEN** a session runs `answer --choice b --by owner` with no why on a multi-choice card that recommends the box `a`
- **THEN** the entry is settled with the letter `b`, and its answer holds no why

#### Scenario: A picked letter that names no box
- **WHEN** a session runs `answer --choice a,d --by owner` on a multi-choice card with the boxes `a` and `b`
- **THEN** the exit code is 1, the output names the letter `d`, and the entry stays open

#### Scenario: A card answered by the agent
- **WHEN** a session runs `answer --choice a --by agent` on a multi-choice card
- **THEN** the exit code is 1, and the entry stays open

#### Scenario: The owner answers a card in words
- **WHEN** a session runs `answer --choice other --text` with the words of the owner on a multi-choice card
- **THEN** the answer holds the choice `other` and the words

### Requirement: A pull reads the picks of a multi-choice card
`pull` SHALL settle an open multi-choice card whose question has the state `sent`. Each selected label SHALL map back to the letter of its box, the label `None of these` alone SHALL give an empty list of letters, and a note SHALL be the why. A card with picks and no note SHALL be settled with no why, whatever the entry recommends. An "Other" or text answer SHALL give the choice `other` with the words.

#### Scenario: Two boxes ticked in the Inbox
- **WHEN** the owner ticked the first and the third box of a sent card of three boxes, with a note, and `pull` runs
- **THEN** the entry is settled with the letters `a` and `c`, the note as the why, and the time that Plannotator gives

#### Scenario: The box for none ticked
- **WHEN** the owner ticked only `None of these` and `pull` runs
- **THEN** the entry is settled with an empty list of letters

#### Scenario: Picks with no note
- **WHEN** the owner ticked a box that the card does not recommend, wrote no note, and `pull` runs
- **THEN** the entry is settled with that box and no why, and the output does not list it as needing a why

#### Scenario: A card answered in words
- **WHEN** the owner answered the card in words that tick no box, and `pull` runs
- **THEN** the entry holds the choice `other` and the words

#### Scenario: A pick on a card saved and not sent
- **WHEN** the owner ticked a box of a sent card and did not send the reply, and `pull` runs
- **THEN** the entry stays open

### Requirement: A multi-choice card can go to the Inbox
`ask --multi --via inbox` SHALL write the entry first and SHALL then send its `:::question-multi` block. After the send the entry SHALL hold `asked_in` with `via: inbox`, the message id and the key.

#### Scenario: A card goes to the Inbox
- **WHEN** a session runs `ask --multi --via inbox` with a plannotator that accepts the send
- **THEN** the message holds one `:::question-multi` block with the boxes of the entry and the box `None of these`, and the entry holds `asked_in` with `via: inbox`, the message id and the key

### Requirement: A pull leaves an unclear card open
A card whose selected labels hold `None of these` together with a box SHALL stay open, and `pull` SHALL list it as a pick that contradicts itself and exit 1. A card with no selected label, no words and no note SHALL stay open, as a skipped question does. A selected label that names no box SHALL exit 1 with the label in the output, and no entry SHALL change.

#### Scenario: The box for none ticked with another box
- **WHEN** the owner ticked `None of these` and the first box, and `pull` runs
- **THEN** the entry stays open, the output lists it as a pick that contradicts itself, and the exit code is 1

#### Scenario: A card that is skipped
- **WHEN** the answer of the card holds no selected label, no words and no note, and `pull` runs
- **THEN** the entry stays open

#### Scenario: A ticked label that names no box
- **WHEN** the answer of the card holds a selected label that is no box of the entry and not `None of these`, and `pull` runs
- **THEN** the exit code is 1, the output names the label, and no entry changes

### Requirement: The check reads a multi-choice card
`check` SHALL accept an entry of the kind `multi`. It SHALL fail when the recommended letters, the predicted letters or the picked letters of such an entry are not a list of letters of its boxes, where the choice of its answer may also be `other`. It SHALL print no warning for an owner answer with no why on such an entry.

#### Scenario: A sound card passes the check
- **WHEN** `check` runs on a ledger with one multi-choice card that the owner settled with two picks and no why
- **THEN** the exit code is 0, and the output holds no warning on that entry

#### Scenario: A picked letter outside the boxes fails the check
- **WHEN** `check` runs on a ledger in which the answer of a multi-choice card with the boxes `a` and `b` holds the letter `d`, with a hash that matches the file
- **THEN** the exit code is 1, and the output names the entry and the letter

### Requirement: The decisions file shows a multi-choice card
`decisions` SHALL print a settled entry of the kind `multi` in the section of its scope. Its row in the table of the level SHALL hold the picked labels in the cell Decided, or `None of these` when no box was picked. Under the `###` title of its question it SHALL hold the picked labels as a quoted line, a `**Why:**` line with the note of the owner, or with the words that the owner gave no note, and a `**Not picked:**` list of each box that was not picked.

#### Scenario: A card with two picks in the decisions file
- **WHEN** `decisions` runs on a ledger with a multi-choice card of three boxes that the owner settled with the first and the third box and a note
- **THEN** the row of the card holds the two picked labels, and its block holds them as a quoted line, the note on the `**Why:**` line, and the second label under `**Not picked:**`

#### Scenario: A card with no pick in the decisions file
- **WHEN** `decisions` runs on a ledger with a multi-choice card that the owner settled with `none` and no note
- **THEN** the row of the card holds `None of these`, the `**Why:**` line says that the owner gave no note, and each box stands under `**Not picked:**`

### Requirement: A multi-choice card is asked again with ask
`ask --multi --replaces <id>` SHALL write a new card that replaces the settled card of that id, and the decisions file SHALL then hold the new card and not the card that it replaces. `replace` SHALL refuse an entry of the kind `multi`: it SHALL exit 1, name `ask --multi --replaces` in its output and change no file.

#### Scenario: A card is asked again
- **WHEN** a session runs `ask --multi --replaces` with the id of a settled card, settles the new card, and runs `decisions`
- **THEN** the ledger holds both cards, and `decisions.md` holds the new card and not the old one

#### Scenario: The command replace on a card
- **WHEN** a session runs `replace` with the id of a settled multi-choice card
- **THEN** the exit code is 1, the output names `ask --multi --replaces`, and the ledger is not changed

### Requirement: A pull writes what an answer led to
`pull` SHALL take `--leads-to <id>=<value>`, once for each entry that it names. For an entry that the pull settles, the tool SHALL write the value to `leads_to` of that entry. An id that names no entry of the ledger, and a value that `check` refuses for `leads_to`, SHALL exit 1 and change no entry. An entry that the pull does not settle SHALL keep its `leads_to`, and the output SHALL name it.

#### Scenario: A card with a ticked box led to a decision record
- **WHEN** a session runs `pull --leads-to q1=adr`, and the question of the open card q1 has the state `sent` and two ticked labels
- **THEN** the card is settled with the two letters, and its entry holds `leads_to: adr`

#### Scenario: A question led to a rule
- **WHEN** a session runs `pull --leads-to q1=rule`, and the open question q1 has the state `sent` and a picked option
- **THEN** the question is settled, and its entry holds `leads_to: rule`

#### Scenario: A pull with no leads-to
- **WHEN** a session runs `pull` with no `--leads-to`, and it settles a card
- **THEN** the entry of the card holds `leads_to: none`

#### Scenario: A leads-to for a card that stays open
- **WHEN** a session runs `pull --leads-to q1=adr`, and the owner skipped the card q1
- **THEN** the card stays open, its entry holds `leads_to: none`, and the output names q1 as an entry that the pull did not settle

#### Scenario: A leads-to that names no entry
- **WHEN** a session runs `pull --leads-to q9=adr` on a ledger that holds no entry q9
- **THEN** the tool exits 1 and names q9, and no entry is changed

#### Scenario: A leads-to with an unknown value
- **WHEN** a session runs `pull --leads-to q1=paper`
- **THEN** the tool exits 1 and names the value, and no entry is changed

### Requirement: A malformed leads-to of a pull is refused
`pull` SHALL refuse a `--leads-to` that is not `<id>=<value>`, one with no `=` and one with no value after it included, and two `--leads-to` for one id. A refused call SHALL exit 1, read no thread and change no entry.

#### Scenario: A leads-to with no value
- **WHEN** a session runs `pull --leads-to q1`, or `pull --leads-to q1=`
- **THEN** the tool exits 1 and names the item, and no entry is changed

#### Scenario: Two leads-to for one entry
- **WHEN** a session runs `pull --leads-to q1=adr --leads-to q1=glossary`
- **THEN** the tool exits 1 and names q1, and no entry is changed

### Requirement: A malformed detail or list of letters is refused
`ask` SHALL refuse `--detail` with no `--multi`. `ask --multi` SHALL refuse a `--detail` that is not `<letter>=<text>` with one line of text, one given twice for a box, one for a letter that is no box, and a `--recommended` or a `--predicted-answer` that holds `none` beside a letter, or an empty letter. A refused call SHALL exit 1 and write nothing. A letter given twice SHALL count once, on `ask --multi` and on `answer`.

#### Scenario: A detail with no card
- **WHEN** a session runs `ask` with `--detail a=text` and no `--multi`
- **THEN** the tool exits 1 and names `--detail`, and the ledger is not changed

#### Scenario: A detail given twice
- **WHEN** a session runs `ask --multi` with two `--detail` for the box a
- **THEN** the tool exits 1 and names the box, and the ledger is not changed

#### Scenario: A detail for a letter that is no box
- **WHEN** a session runs `ask --multi` with the boxes a and b and `--detail d=text`
- **THEN** the tool exits 1 and names the detail, and the ledger is not changed

#### Scenario: A detail of two lines
- **WHEN** a session runs `ask --multi` with a `--detail` whose text holds a line break
- **THEN** the tool exits 1, and the ledger is not changed

#### Scenario: A detail with no text
- **WHEN** a session runs `ask --multi` with `--detail a` or `--detail a=`
- **THEN** the tool exits 1, and the ledger is not changed

#### Scenario: None beside a letter on a card that is asked
- **WHEN** a session runs `ask --multi` with `--recommended none,a`
- **THEN** the tool exits 1 and says to give letters, or none alone, and the ledger is not changed

#### Scenario: An empty letter
- **WHEN** a session runs `ask --multi` with `--predicted-answer a,,b`
- **THEN** the tool exits 1, and the ledger is not changed

#### Scenario: A letter given twice
- **WHEN** a session runs `ask --multi` with `--recommended a,a`, and later `answer --choice b,b --by owner` on that card
- **THEN** the entry holds the recommended letters as the list `[a]`, and its answer holds the list `[b]`

## MODIFIED Requirements

### Requirement: A question needs its background and a pro and a con per option
`ask` with no `--multi` SHALL take the background of the question, a pro and a con for each option, and optionally the stakes with what the question stops or holds up. It SHALL refuse a question with no background, an option with no pro or no con, and a stop or a hold-up with no stakes, SHALL exit 1 and SHALL write nothing. `ask` SHALL print the chat form of the question with the background and the pro and the con of each option. `ask --multi` SHALL take no pro and no con.

#### Scenario: A question with no background
- **WHEN** a session runs `ask` with two options, their pros and cons, and no background
- **THEN** the exit code is 1, the output names the background, and the ledger is not changed

### Requirement: An owner answer holds its why
`answer` SHALL take the time from the clock and SHALL set the status `settled`. It SHALL refuse a second answer. An answer with `--by owner` SHALL hold a why, except on a multi-choice card. When the owner picked the recommended option with no note, the why SHALL be the reason of the entry, marked as taken from the recommendation. `answer --by owner` SHALL refuse any other owner answer with no why. An answer with `--by delegated` MAY hold no why.

#### Scenario: An owner answer with a why
- **WHEN** a session runs `answer --by owner` with a choice and a why
- **THEN** the entry is settled, and its answer holds the choice, the why and the time

#### Scenario: The recommendation with no note
- **WHEN** a session runs `answer --by owner` with the recommended choice and no why, and says that the owner gave no note
- **THEN** the why of the answer is the reason of the entry, marked as taken from the recommendation

#### Scenario: Another option with no why
- **WHEN** a session runs `answer --by owner` with a choice that is not the recommended one and no why
- **THEN** the exit code is 1, the output asks for the why, and the entry stays open

#### Scenario: A second answer
- **WHEN** a session runs `answer` on a settled entry
- **THEN** the exit code is 1 and the entry is not changed

#### Scenario: The owner answers in words
- **WHEN** a session runs `answer` with the choice `other`, the words of the owner and a why
- **THEN** the answer holds the choice `other` and the words

### Requirement: A pull keeps the rule of the why
On an entry of the kind `question`, a selected label with no note SHALL give the marked why when it is the recommended option. For any other option the entry SHALL stay open, and `pull` SHALL list it as needing a why. The rule SHALL NOT hold for an entry of the kind `multi`, which `pull` settles with its picks, with a note or with none.

#### Scenario: The recommendation with no note
- **WHEN** the owner picked the recommended option with no note and `pull` runs
- **THEN** the entry is settled, and its why is the marked reason of the recommendation

#### Scenario: Another option with no note
- **WHEN** the owner picked an option that is not the recommended one, with no note
- **THEN** the entry stays open and the output lists it as needing a why
