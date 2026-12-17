# How the Inbox marks a recommended choice on a multi-choice card

A runnable check against the real `plannotator` 0.29.30 and a scratch Inbox (a temp data folder and a temp HOME), made on 2026-12-17. `check.py` is the check, and `result.json` holds what it printed.

## The native mark

The guide of the Inbox (`plannotator inbox --help`, Asking the reviewer questions) gives one way to mark a recommendation: the line `Recommended: <label>` after the choices, and `Recommended: A, B and C` on a `:::question-multi` block. It says to keep the labels plain and to mark the pick only with that line. The `Why:` line is shown under the recommended choice.

## What the check shows

- A `Recommended:` line that names two of three plain labels gives `recommended: true` on those two choices and `false` on the third. No mark in a label is needed.
- A label that holds a comma, and a label that holds the word `and`, are both matched when the line names them: all three choices of that card came back with `recommended: true`, and the send named no label as unmatched.
- A box `None of these` that the line names alone comes back with `recommended: true`, and the other box with `false`. So a card on which the agent recommends no pick still has one native mark.
- A card with no `Recommended:` line gives `recommendation: null` and `recommended: false` on every choice.
- A pick with an empty list of ticks, sent through the internal endpoint that the scratch tests of the repo use, is stored as an answer record with `selected: []` and the state `picked`. It has the form of a skipped question, so the tool cannot tell the two apart.

## What it does not show

- How the window draws the tag of a recommended box: the check reads records, and opens no window.
- Whether the window lets a person send a multi-choice card with no tick. The endpoint takes it, and the window was not opened.
