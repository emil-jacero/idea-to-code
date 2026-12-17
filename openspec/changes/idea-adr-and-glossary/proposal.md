# Proposal

## Why

In the Idea phase the agent offers a decision record (an ADR) one decision at a time, and only for a decision that passes five tests. A decision that fails a test gets no question, so the owner never sees what the agent filtered out. A new term is offered the same way, one term per message. The owner wants to see every decision of Architecture design and choose which become ADRs, and to pick the new terms for the glossary on one card with several boxes.

The ledger tool, which records every question of a run before it is asked, knows only questions with one pick. A card with several boxes would be the first question of a run with no record of what the owner declined.

## What Changes

- At the end of Architecture design the session sends one **ADR card**: a multi-choice question with one box for each answer that the owner gave at that level. The five tests of a decision record name the recommended boxes and no longer filter. Each ticked box becomes a decision record in the template of the repo.
- At the end of each design level that brought a new term the session sends one **glossary card**: a multi-choice question with one box for each new term and its definition. Each ticked box goes into the glossary.
- A card is an open decision of its level: the next level starts after its answer. A level with nothing to list sends no card. The cards of one level go in one message.
- In the grill of the Idea phase the session offers the write of a term or of a decision record only on a card. A question on what a word means stays a single question.
- The ledger tool learns the multi-choice card: `ask --multi` writes an entry of the kind `multi`, prints the card with a last box `None of these`, and marks the recommendation with the `Recommended:` line only. `answer`, `pull`, `cards`, `check` and `decisions` read such an entry.
- An answer of the owner on a card needs no why. The note of the owner is the why when there is one.
- Verify's review of a decision record raises no finding on the five tests for a record that the owner ticked on the ADR card.
- The glossary gains the terms ADR card and Glossary card, and the ADR folder gains its first record: the ledger records a multi-choice card as an entry of its own.

Out of scope:

- The offer of a term or a decision in build, in verify and outside a run. It stays one question at a time.
- The offer to keep an answer as a rule of the repo, the questions on the gaps of the test strategy document, and the tidy question of the debt skill.
- The template of a decision record and the format of the glossary.
- The command `replace` for a card: a card is asked again with `ask --multi --replaces`.

## User stories

- As an owner, I want one card with every answer I gave at Architecture design, so that I choose which become decision records and see what the agent would leave out.
- As an owner, I want one card with the new terms of a level, so that I tick the terms for the glossary in one answer.
- As an owner, I want a box that says none of these, so that a card I decline is recorded and not asked again.
- As a session that resumes a run, I want each card and its picks in the ledger, so that I offer no declined term or decision a second time.
- As a reviewer in verify, I want the decisions file to show which decision the owner ticked, so that I raise no finding on a record that the owner chose.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `idea-phase`: the ADR card at the end of Architecture design, the glossary card at the end of a level, the captures of the ticked boxes, and the rule that the grill offers a write only on a card.
- `ledger-tool`: the multi-choice card as an entry of the kind `multi`, with its print, its answer, its Inbox round, its check and its place in the decisions file; three requirements on the pro, the con and the why now except a card.
- `question-ledger`: an answer of the owner on a card may hold no why, and a card holds the detail of a box in place of a pro and a con.
- `plannotator-inbox`: the form of a multi-choice card, and the cards of one level in one message; the form of a question block now names a question of one pick.
- `verify-passes`: the review of a decision record accepts a record that the owner ticked.
- `run-folder`: a capture of the Idea phase is written for a box that the owner ticks on a card, no longer on a yes to a capture question in the grill.

## Impact

- Code: `skills/ledger/ledger.py`, with new tests in `maintainer/test_ledger_card.py` and new reply modes of the fake `plannotator` under `maintainer/fixtures/plannotator_fake/`.
- Skill text: `skills/idea/LEVELS.md`, `skills/idea/SKILL.md`, `skills/domain-modeling/SKILL.md`, `skills/domain-modeling/ADR-FORMAT.md`, `skills/grilling/SKILL.md`, `skills/grilling/LEDGER.md`, `skills/inbox/SKILL.md`, `skills/ledger/SKILL.md` and `skills/slice-build/READERS.md`.
- The ledger file: a new kind of entry. An older version of the ledger tool fails its check on a ledger that holds one.
- Docs: `docs/reference/idea.md`, `docs/reference/verify.md`, `docs/reference/README.md` and `README.md`.
- No key of `i2c.yaml` and no file that setup writes changes, so the version of the config stays.
- No new library.
