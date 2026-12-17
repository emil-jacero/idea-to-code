# Tasks

## 1. A card is written, printed and answered

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 1.1 Add tests in a new file `maintainer/test_ledger_card.py`, at the command line of `ledger.py` on a temporary run folder, for the scenarios A card with three boxes, A card that recommends no box, A card with no background, A card with a pro, A box named None of these, Two boxes with one label, A label that holds the dash of the detail and A recommended letter that names no box.
- [x] 1.2 Add tests in the same file for the scenarios A card that recommends none names the box for none, The Inbox form of a card and The chat form of a card.
- [x] 1.3 Add tests in the same file for the scenarios Two boxes are picked, No box is picked, A pick with no why, A picked letter that names no box, A card answered by the agent, The owner answers a card in words and A sound card passes the check.
- [x] 1.4 Add `--multi` and `--detail` to `ask` in `skills/ledger/ledger.py`, the kind `multi` with its fields, the lists of `--recommended` and `--predicted-answer`, the refusals, and the Inbox form and the chat form with the box `None of these`, as the block The multi-choice entry of the ledger tool of the interface sheet says; the tests of 1.1 and 1.2 pass.
- [x] 1.5 Let `answer` settle an entry of the kind `multi` with a list of letters, `none` or `other`, with no why needed, and let `check` accept such an entry with no warning on a missing why; the tests of 1.3 pass.
- [x] 1.6 Describe `ask --multi` and the answer of a card in `skills/ledger/SKILL.md`, with one example line for each at the end of its block of example lines, so that the ids of the lines before them stay, and describe the entry of the kind `multi` in `skills/grilling/LEDGER.md`.

## 2. A card goes through the Inbox round

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 2.1 Give the fake `maintainer/fixtures/plannotator_fake/plannotator` reply modes for a question of the kind `multi`, shaped after `evidence/01-multi-answer-shape/questions.json`: two ticked labels with a note, one ticked label with no note, only `None of these`, `None of these` with a box, no ticked label, words in place of ticks, a ticked label that is no box, and a pick with the state `picked`.
- [x] 2.2 Add tests in `maintainer/test_ledger_card.py`, with the fake first on the path, for the scenarios The cards of a round hold a multi-choice card, A card goes to the Inbox, Two boxes ticked in the Inbox, The box for none ticked, Picks with no note, A card answered in words, A pick on a card saved and not sent, The box for none ticked with another box, A card that is skipped and A ticked label that names no box.
- [x] 2.3 Let `cards` and `ask --multi --via inbox` print and send the block of a card, and let `pull` settle a card from its ticked labels, keep an unclear card open and list a pick that contradicts itself, as the interface sheet says; the tests of 2.2 pass.
- [x] 2.4 Describe the Inbox round of a card in `skills/ledger/SKILL.md`, under The Inbox round.

## 3. A card in the decisions file, checked and asked again

A writer that edits a skill loads the `writing-for-agents` skill first.

- [x] 3.1 Add tests in `maintainer/test_ledger_card.py` for the scenarios A picked letter outside the boxes fails the check, A card with two picks in the decisions file, A card with no pick in the decisions file, A card is asked again and The command replace on a card.
- [x] 3.2 Let `decisions` print a settled card with its picked labels, its why and its `**Not picked:**` list, let `check` fail on a letter of a card that is no box, let `ask --multi --replaces` replace a settled card, and let `replace` refuse an entry of the kind `multi`; the tests of 3.1 pass.
- [x] 3.3 Describe the card in the decisions file and `ask --multi --replaces` in `skills/ledger/SKILL.md` and in The decisions file of `skills/grilling/LEDGER.md`.

## 4. The rules of the two cards

A writer that edits a skill loads the `writing-for-agents` skill first.

- [ ] 4.1 Add the section The cards to `skills/idea/LEVELS.md`, as the block The rules of the two cards of the interface sheet says: the ADR card and the glossary card with their moment, their boxes, their recommendation, the ledger call, the one message of a level, the capture of a ticked box, the places, a replaced decision, a refine and the chat form. Change the line on side work there, so that it names a record of a term or of a decision only outside the cards.
- [ ] 4.2 Name the cards in step 4 of `skills/idea/SKILL.md`, with a pointer to that section.
- [ ] 4.3 Change `skills/domain-modeling/SKILL.md`: in the grill of the Idea phase a settled term waits for the glossary card and a decision for the ADR card, the five tests give the recommended boxes there, and the single capture question holds in build, in verify and outside a run. Point to the section The cards for the rest.
- [ ] 4.4 Change Review in `skills/domain-modeling/ADR-FORMAT.md` and the ADRs reader in `skills/slice-build/READERS.md`: the first question passes for a record whose decision the decisions file of the change shows as ticked by the owner on an ADR card, and the reader reads that file.
- [ ] 4.5 Change `skills/grilling/SKILL.md`: name the two cards among the exceptions to one question per message and two to four options, and change the last paragraph of Record so that the Idea phase follows the section The cards.
- [ ] 4.6 Change The question block of `skills/inbox/SKILL.md`: a question of several picks of a run is the block that `ledger.py ask --multi` prints, with plain labels, the box `None of these` and one `Recommended:` line, and the cards of one level go in one message.
