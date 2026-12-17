# How the Inbox returns the picks of a multi-choice card

A runnable check against the real Plannotator Inbox, made on 2026-12-17 in the run of this change.

## What was done

The session sent one message with two `:::question-multi` blocks: a card with one box, and a card with two boxes that were both recommended. The owner ticked boxes and sent the reply. The session then read the thread with `plannotator inbox call read_thread` and `"format": "full"`. `questions.json` beside this file holds the two question records of that read, as the Inbox returned them.

## What it shows

- The question record holds `"kind": "multi"`, at its top level and in `answer`.
- `answer.selected` is a list that holds each ticked label, in the order of the choices. One tick gives a list of one label, and two ticks give a list of two.
- A label comes back in the words of the block, with its leading mark: `✅ ADR card`, `❌ Ledger tool learns the card`. The label is the text before ` — ` on the choice line; the text after it comes back as `description` of the choice, never in `selected`.
- `answer.note` holds the owner's note, and is absent when the owner wrote none.
- Each choice holds `recommended`, true or false, from the `Recommended:` line of the block. A block with no `Recommended:` line gives `"recommendation": null` and no recommended choice.
- `picked_at` holds the time of the pick, as it does on a single-pick question.

## What it does not show

- A card that the owner sent with no tick at all. The single-pick reader of the ledger tool treats an empty `selected` with no words as a skip (`answer_args` in `skills/ledger/ledger.py`), and this check holds no case of it.
- An answer in the owner's own words in place of ticks (`other` or `text`).
