# Design

## Context

Today the offer to write a term or a decision record is a single question, asked the moment a term is settled or the owner answers an architecture question. The domain-modeling skill holds the rule (`skills/domain-modeling/SKILL.md`, Write a settled term at once, and Put ADRs to the owner sparingly). For a decision record it is a gate: five tests must all hold, or the owner sees no question.

The grilling skill allows one question per message, with three named exceptions. The Inbox has a block for a question of several picks, `:::question-multi`, and the tidy question of the debt skill already uses it. That question belongs to no run and goes through no ledger.

The ledger tool `skills/ledger/ledger.py` writes each question of a run before it is asked. It knows two kinds of entry, `question` and `choice`. Its print, its answer and its read from the Inbox all assume one pick: `pull` takes the first selected label and drops the rest.

Two checks against the real Inbox ran in the Idea phase of this change:

- `evidence/01-multi-answer-shape/README.md`: the session sent two multi-choice cards in the thread of the run, and the owner answered them. A full read of the thread returns the kind `multi` and every ticked label in the list `answer.selected`, in the words of the label. The note of the owner is in `answer.note`.
- `evidence/02-recommended-mark/README.md`: in a scratch Inbox, the `Recommended:` line alone marks each choice that it names as recommended, also a label that holds a comma or the word `and`. A card on which the line names a box `None of these` marks that box. A pick with no tick is stored in the form of a skipped question, so the tool cannot tell the two apart.

One fact stayed open and the design does not rest on it: whether the window of the Inbox lets a person send a card with no tick. The box `None of these` gives an answer of none a form that the tool can read either way.

The repo names an ADR folder, `docs/adr`, which holds no record and no template, so the first record takes the built-in template of `skills/domain-modeling/ADR-FORMAT.md`.

## Goals / Non-Goals

**Goals:**

- The owner sees every answer of Architecture design on one card and ticks the ones that become decision records.
- The owner sees the new terms of a level on one card and ticks the ones that go into the glossary.
- A card is recorded in the ledger like every other question: the boxes, the recommendation, the picks and what was left unticked.
- The tool prints the card, so every session sends the same form.

**Non-Goals:**

- The offer of a term or a decision in build, in verify and outside a run stays a single question.
- The offer to keep an answer as a rule, the gap questions of the test strategy document and the tidy question of the debt skill keep their forms.
- The template of a decision record, the format of the glossary and the keys of `i2c.yaml` do not change.
- The command `replace` does not learn the card.

## Decisions

The decisions of this change, with their reasons and what was not chosen, are in `decisions.md`.

## Risks / Trade-offs

- **An older ledger tool fails on a new ledger.** A ledger that holds an entry of the kind `multi` fails the check of a plugin version from before this change. A run that started on the new version must go on with it.
- **A card adds a stop.** A level that needed no answer of the owner now stops when it brought a new term. The owner chose the end of a level over one card at the end of the grill, so that a wrong word is corrected before the next level uses it.
- **A tick on none together with a box.** The owner can tick `None of these` and a box. The tool keeps such a card open and names it, and the session asks again.
- **A label inside another label.** The `Recommended:` line names labels in a list. A label that is a part of another label of the same card, such as `Retries` beside `Retries with backoff`, was not checked. The session writes labels that do not hold one another.
- **An owner answer with no reason.** A card settled against the recommendation with no note leaves no why in the ledger. The owner writes a note when there is something to say.
- **No test proves the rules of the cards.** When a card comes and what stands on it is skill text. Verify's readers check each rule against its spec.
- **The fake Inbox follows one real read.** The new reply modes of the fake `plannotator` are shaped after the read in `evidence/01-multi-answer-shape/`. A change in what the real Inbox returns is found only by the scratch tests that run the real tool.
- **Two changes in work touch the same files.** The plans on the branches `context-leads` and `phases-review-ship` write into `captures/` of the run folder, into `skills/domain-modeling/SKILL.md` and into `GLOSSARY.md`. The change that merges second resolves the overlap.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The multi-choice entry of the ledger tool | the command line of `skills/ledger/ledger.py`, called as a process on a temporary run folder, as the tests of the ledger tool call it now | the entry that `ask --multi` writes, each refusal with its exit code, the printed block in the Inbox form and in the chat form with the box for none, the answer with its picks, the read of several ticked labels from the Inbox, a card that stays open, the check of a card, and the card in the decisions file | whether the real Inbox draws the block as a card with several boxes, and a change in the form in which it returns the picks | the Plannotator Inbox: the fake `maintainer/fixtures/plannotator_fake/plannotator`, first on the path, with reply modes shaped after `evidence/01-multi-answer-shape/`; the file system, real, in a temporary folder |
| The rules of the two cards | Not proven by a test | nothing | When a card comes, what stands on it, which boxes it recommends, the capture of a ticked box and the review of a ticked record are text that a session carries out, and the suite holds no word test; verify's readers check each rule against its spec | none |

## Interface sheet

Settled at Program design.

### The multi-choice entry of the ledger tool

- Command: `python3 <folder of the ledger skill>/ledger.py ask --multi --run <run folder> ...`. One flag turns a question into a card, and every other option keeps its name.
- Options of `ask --multi`:
  - `--question`, `--background`, `--reason`, `--phase`, `--scope`, `--opened-by`, `--predicted-outcome`, `--stakes`, `--stopped`, `--holds-up`, `--format`, `--via` and `--replaces`, as `ask` takes them.
  - `--option <letter>=<label>`: one box, repeated, in the order to show. At least one.
  - `--detail <letter>=<text>`: the detail of a box, optional, one line.
  - `--recommended <letters>` and `--predicted-answer <letters>`: letters with commas between them (`a,c`), or the word `none`.
  - `--pro` and `--con` are refused.
  - `--detail` is refused with no `--multi`, when it is not `<letter>=<text>` with one line of text, when it is given twice for a box, and for a letter that is no box. `--recommended` and `--predicted-answer` are refused for `none` beside a letter and for an empty letter. A letter given twice counts once, here and on `answer`. Kept in the fix round after verify, on the owner's answer.
- The entry, as the ledger holds it: the fields of a question, with `kind: multi`, `options` as the boxes, `details` as a map of letter to text or `null`, `recommended` and `predicted_answer` as lists of letters, and no `pros` and no `cons`. The answer holds `choice` as a list of letters, empty for none, or the word `other` with `text`; `why` is the note or `null`.
- The box for none: the tool prints `None of these` as the last box of every card. No option of the entry holds it, and a box with that label is refused.
- The Inbox form, with `--format inbox`, from `cards` and in the send of `--via inbox`:

  ```text
  :::question-multi
  <question>

  <background>

  - [ ] <label> — <detail>
  - [ ] <label>
  - [ ] None of these

  Recommended: <label>, <label> and <label>
  Why: <reason>
  Stakes: <stakes>
  Stopped: <stopped>
  Holds up: <holds up>
  :::
  ```

  A box with no detail has no dash. An entry that recommends no box prints `Recommended: None of these`. The labels are plain: no mark of the recommendation stands in a label.
- The chat form, with no `--format`: the heading with the id and the question, the background, each box as `**<LETTER>. <label>**` with a plain label and its detail below, the box `None of these` with no letter, a `**Recommendation:**` line with the recommended letters or the word none and the reason, the lines of the stakes, and a last line that asks for the letters of the boxes to tick, or for none.
- `answer --id <id> --choice <letters|none|other> --by <owner|delegated> [--why <note>] [--text <words>]`: settles an open card. `--thoughts`, `--evidence` and `--leads-to` as on a question. No why is needed.
- `pull`: settles an open card that was sent and whose question has the state `sent`. A ticked label gives the letter of its box, `None of these` alone gives none, a note gives the why, and words in place of ticks give `other`.
- `pull --leads-to <id>=<value>`, once for each entry: writes the value to `leads_to` of an entry that this pull settles, a card or a question. An id that names no entry, and a value that `check` refuses, exit 1 and change no entry. An item that is not `<id>=<value>`, and two items for one id, exit 1 the same way (kept in fix round 2, on the owner's answer). An entry that the pull does not settle keeps its `leads_to`, and the output names it. Added in the fix round after verify, on the owner's answer.
- `cards`, `place`, `settled`, `drop` and `lint` treat a card as they treat a question. `doubt` and `keep` refuse it as they refuse any answer of the owner.
- `check`: accepts the kind `multi`, and fails on a recommended, predicted or picked letter that is no box of the entry.
- `decisions`: prints a settled card in the section of its scope. The cell Decided holds the picked labels with a semicolon between two, or `None of these`. The block holds the picked labels as the quoted line, the `**Why:**` line with the note or the words that the owner gave no note, and a `**Not picked:**` list of each box that was not picked.
- A card is asked again with `ask --multi --replaces <id>`. `replace` refuses an entry of the kind `multi`.
- Exit codes: 0 done; 1 a refusal or a failed check, with nothing written; 2 a wrong call or a missing file.
- Refusals of `ask --multi`, each exit 1: `--pro` or `--con`; no background; a missing prediction; a label `None of these`, in any letter case; a label that holds ` — `, the dash with a space on each side that the Inbox reads as the start of the detail; two boxes with one label; a recommended or predicted letter that names no box.
- Refusals of `answer` on a card, each exit 1 with the entry left open: a letter that names no box, which a call of `none` together with a letter also is; `--by agent` or `--by rule`; `other` with no `--text`; an entry that is not open.
- What `pull` leaves open: a card with `None of these` ticked together with a box, which it lists as a pick that contradicts itself, with exit 1; a card with no ticked label, no words and no note; a card whose pick the owner saved and did not send. A ticked label that names no box exits 1, names the label and changes no entry.
- Order: the entry is written before the card is printed or sent, under the lock of the ledger, as for a question.
- It hides: how a label maps back to its letter, the join of the labels on the `Recommended:` line, the YAML of the entry beyond the fields above, and the lock.

### The rules of the two cards

- Home: a new section The cards in `skills/idea/LEVELS.md` holds when a card comes, what stands on it, what it recommends and what a tick does. Every other file points there.
- The ADR card: at the end of Architecture design, after the seam map and its gap check, before Program design. One box for each answer of the owner at that level in this run that no later answer replaced and that no earlier ADR card of the run listed. The label is a short name of the decision, and the detail says which of the five tests it passes or fails. The card recommends the boxes that pass all five and are none of What is never an ADR. A decision of more than one repo gets no box and is named in the message.
- The glossary card: at the end of each of the four levels, when the level brought a term that the glossary does not hold and that no earlier card of the run listed. The label is the term, and the detail is its definition in the form of `GLOSSARY-FORMAT.md`, with the words to avoid. The card recommends the terms that fit the rules of that file.
- Both cards: written with `ledger.py ask --multi`, with the scope of the level and `--opened-by idea`; sent in one message when a level ends with both; an open decision of the level until answered; not sent with no box. With Plannotator off, the chat form of the tool.
- A tick: one capture per ticked box in `captures/` of the run folder, as After a write in `skills/domain-modeling/SKILL.md` says. A note that changes a word or a definition changes the capture. The entry of the card takes `--leads-to adr` or `--leads-to glossary` when a box was ticked: on `answer` for a card answered in the chat, and as `--leads-to <id>=<value>` on `pull` for a card answered in the Inbox.
- The places: no glossary card without `repo.glossary`; no ADR card without `repo.adr_folder` or a decision home; with a decision home and no ADR folder, the capture names the decision home.
- A replaced decision: the session deletes its capture and sends a new ADR card for the replacing answer only.
- A refine: only the answers and the terms of the levels that the refine settles again.
- Verify: Review in `skills/domain-modeling/ADR-FORMAT.md` passes its first question for a record whose decision the decisions file of the change shows as ticked by the owner on an ADR card.
- It leaves as it is: the single capture question in build, in verify and outside a run; a question on what a word means; the offer to keep an answer as a rule.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- The ADR card and the glossary card: what each lists, when it comes, what it recommends and what a tick does. `docs/reference/idea.md`, section Glossary and decision records, and its stage Architecture design.
- The command `ask --multi` and the entry of the kind `multi`, with the box `None of these`: `docs/reference/idea.md`, where it describes the ledger.
- That verify's review of a decision record accepts a record that the owner ticked: `docs/reference/verify.md`, the step on the ADRs.

### Changed

- The offer of a term or a decision record in the Idea phase is a card at the end of a level, no longer a question after each answer: search `capture question`, `asks the *capture question*`, `on the owner's yes`; `docs/reference/idea.md` and `README.md`.
- A question to the owner can take several picks: search `one question per message`, `question form`; `docs/reference/README.md` and `docs/reference/idea.md`.
- A decision record is offered for every answer of the owner at Architecture design, and the five tests give the recommendation: search `is offered` and `only for an owner's answer`; `docs/reference/idea.md`.

### Retired

none

### Removed

none

## Slices

The kept scenarios of the modified requirements hold today, and the tests that exist cover them; the `May affect:` lines name those test files.

### S1: A card is written, printed and answered
Delivers: A card with three boxes; A card that recommends no box; A card with no background; A card with a pro; A box named None of these; Two boxes with one label; A label that holds the dash of the detail; A recommended letter that names no box; A card that recommends none names the box for none; The Inbox form of a card; The chat form of a card; Two boxes are picked; No box is picked; A pick with no why; A picked letter that names no box; A card answered by the agent; The owner answers a card in words; A sound card passes the check
Seam: The multi-choice entry of the ledger tool
May affect: maintainer/test_ledger.py, maintainer/test_ledger_skill.py
Depends on: none
Done when: In a temporary run folder, `ledger.py ask --multi --format inbox` with three boxes and `--recommended a,c` writes one open entry of the kind `multi` and prints a `:::question-multi` block whose last box is `None of these`, `ledger.py answer --choice a,c --by owner` settles it with no why, and `ledger.py check` exits 0.
Evidence: evidence/02-recommended-mark/README.md (outside tool: the `Recommended:` line alone marks each named choice, and a box `None of these` can be recommended)

### S2: A card goes through the Inbox round
Delivers: The cards of a round hold a multi-choice card; A card goes to the Inbox; Two boxes ticked in the Inbox; The box for none ticked; Picks with no note; A card answered in words; A pick on a card saved and not sent; The box for none ticked with another box; A card that is skipped; A ticked label that names no box
Seam: The multi-choice entry of the ledger tool
May affect: maintainer/test_ledger_inbox.py, maintainer/test_ledger.py
Depends on: S1
Done when: With the fake `plannotator` first on the path, `ledger.py ask --multi --via inbox` sends one `:::question-multi` block, and `ledger.py pull` settles the card with the letters of two ticked labels, settles it with no letter when only `None of these` is ticked, and leaves it open with exit 1 when `None of these` is ticked together with a box.
Evidence: evidence/01-multi-answer-shape/README.md (outside tool: the form in which the Inbox returns the ticked labels and the note of a multi-choice card); evidence/02-recommended-mark/README.md (outside tool: a pick with no tick has the form of a skipped question)

### S3: A card in the decisions file, checked and asked again
Delivers: A picked letter outside the boxes fails the check; A card with two picks in the decisions file; A card with no pick in the decisions file; A card is asked again; The command replace on a card
Seam: The multi-choice entry of the ledger tool
May affect: maintainer/test_ledger.py
Depends on: S1
Done when: `ledger.py decisions` prints a settled card with its picked labels in the table of its level and its unticked boxes under `**Not picked:**`, `ledger.py replace` on a card exits 1 and names `ask --multi --replaces`, and `ledger.py check` exits 1 on a card whose answer holds a letter that is no box.
Evidence: none

### S4: The rules of the two cards
Delivers: Two answers at Architecture design; No answer of the owner at Architecture design; One of two answers passes the tests; An answer that fails the tests stands on the card; A decision of several repos; A level with two new terms; A level with no new term; A term that the owner declined; A term that the glossary holds; A word with two meanings; A card is written to the ledger first; The next level waits for a card; A ticked decision; A box left unticked; A ticked term with a changed word; No single offer in the grill; A repo with no glossary; A decision home takes a ticked decision; A repo with no place for a decision; A ticked decision is replaced; A refine at Program design; A card in the chat; A built multi-choice card; Two cards of one level; A record ticked against the recommendation; A ticked record with no bad consequence
Seam: The rules of the two cards
May affect: none
Depends on: S1, S2, S3
Done when: `skills/idea/LEVELS.md` holds the section The cards with the moment, the boxes, the recommendation and the capture of each card, and the domain-modeling, grilling and inbox skills point to it and name no single offer of a term or a decision record in the grill of the Idea phase.
Evidence: evidence/01-multi-answer-shape/README.md (outside tool: the two cards as the owner answered them, a note included); evidence/02-recommended-mark/README.md (outside tool: plain labels with the `Recommended:` line)
