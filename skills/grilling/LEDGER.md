# The record of the grill

The **log** of a run holds every question put to the owner, every choice you make yourself and every fact that the design rests on. Read this file when the calling command or skill names the log. The log is then the record of decisions: the list at the end of the grill is printed from it, and nothing is recorded in the chat alone.

The `idea-to-code:context` skill holds the rules that write it and the commands that carry them out; [its reference](../context/REFERENCE.md) holds the fields of each record. This file holds what the grill puts into a record and what the record means. Write every change through the commands, and edit no file of the log by hand.

## Where it lives

The log starts in the run folder, at `<run folder>/log.jsonl`, outside the repo, and stays there. `RUN.md` gives the command that finds the run folder. The write stage moves no log: the change folder holds `decisions.md`, which `context-print decisions` prints from the log. Work with no OpenSpec folder keeps its log in its run folder.

## A question

1. Check the facts of the question first (SKILL.md, Facts are yours, decisions are the owner's): each fact that an option or the reason rests on has a source that you read.
2. Write the record with `context-send ask --run <run folder> --file <JSON file>`, which writes it before the question is shown and sends it in step 3. Each item of the file holds:
   - `ask`, the question; its first line is the key that matches a card to it.
   - `background`, one to three sentences in plain English. A question with no background exits 1.
   - `tests`, the answers of the four tests `new`, `shape`, `weight` and `fork`, an object with those four keys, each `yes` or `no`. An item with fewer than four answers exits 1. A `yes` for `new` needs `topic`, the text of what the question is about, and a `topic` beside a `no` is refused. An item that the checks refuse exits 1 with the item and the test on standard error, and nothing is written or sent. A `yes` for `shape` needs `shows_file`, the path of a file that holds one fenced block (the item holds no path in the record; a path that names no file exits 2). A `yes` for `weight` needs `cost`, what a wrong pick costs. A `yes` for `fork` needs `leads` on each choice, what it leads to, and only on a question of one pick. A part of a question beside a `no` is refused.
   - `choice`, the options, a list of objects with `label`, `pro` and `con`; `recommended`, one label, and `why`, the reason with its source. `kind` text takes no choices.
   - `stakes`, `stopped` and `holds_up`, when the question stops the run or holds up work: what is at stake, what it stops, what it holds up.
   - `scope`, one of The scopes; `opened_by`, the id of the record whose answer opened it, or of the idea; `evidence`, the folder of the side step that informs it.
   - `predicted`, the label you expect, when you expect one.
3. The same call asks the question (the card, with Plannotator on, or the lettered text of `context-print cards --chat` that the command prints with it off), in the form of The question in SKILL.md: the same options in the same order and the same recommendation. The record and the question never differ.
4. Record the answer with `context-record answer <question id> --by owner --choice <label or letter> --why "<reason>" --quote "<the owner's words>"`. The owner's words that pick no label go in `--other`. "You decide" is `--delegated` with your choice. An answer on the Inbox is read by `context-inbox read`.
5. An owner answer needs a why or a note. When the owner picked another option than the recommended one and gave neither, the command prints a line that says so: ask the owner for the why, and record it with a later answer. The owner's note from the Inbox is kept in `note` on every kind of question, with the owner's words in `quote`, and it meets the need of a why: the reader of the Inbox writes it, and `context-record answer` takes no `--note`. `why` stays the reason: the reason of a chat answer, of a delegated answer or of a rule.
6. Write each question that the answer opens as an item of the file of `context-send ask` with `opened_by` the id of the answer's question, and retire each open question that the answer makes pointless with `context-record add status --about <id> --state dropped`.

Thoughts that the answer taught you, and the document that an offer of the `idea-to-code:domain-modeling` skill wrote for it (`KEEP.md`, `ADR-FORMAT.md`), go into the `--why` of the answer or the `evidence` of the record that they inform. An answer that changes the idea is a `want` with `--idea`, by `owner`, that holds the new wording and the quote.

### A card

A card is a question of the kind `multi`: the owner ticks none, one or several boxes. Write it as an item of the file of `context-send ask --run <run folder> --file <JSON file>`, which holds the fields of a `question` record (see the section on `context-send` in `skills/context/REFERENCE.md`), with `"kind": "multi"` and these differences from a question of one pick:

- Each object of `choice` is a box, with a `label` and an optional one-line `detail`. No box holds a `pro` or a `con`, and the card holds no `recommended` and no `predicted`.
- No box is labelled `None of these` (in any case): the prints add that box last on every card. No label holds a dash with a space on each side, which the Inbox reads as the start of the detail, and no two boxes hold one label.
- `recommended_picks` is a list of the recommended labels, and a card needs it: `None of these` alone when no box is recommended. `predicted_picks` takes the labels you expect, in the same form. A pick that is no label, or `None of these` beside another label, is refused.
- `detail`, `recommended_picks` and `predicted_picks` on a question of another kind are refused. A refusal exits 1 and writes nothing.
- Ask the card with `context-send ask`, as the `:::question-multi` block, or in the form of `context-print cards --chat` with Plannotator off: the boxes lettered, then `None of these`, and the line that asks for letters or none.
- Record the answer with `context-record answer <card id> --by owner --pick <label or letter> ... --quote "<the owner's words>"`, one `--pick` for each ticked box, or `--pick none` alone, or `--other` for words that tick nothing. The answer holds `picks` in the order of the boxes. A card needs no why, and the answer of a card from the Inbox holds the owner's note in `note`. `--choice` on a card, `--pick` on a question of one pick, `none` beside a box and a pick that names no box are refused.
- Only an answer by the owner or a delegated answer (`--delegated --pick ...`) settles a card; an answer by the agent or by a rule is refused.
- A card is asked again as a question with `replaces`, written as a card again: the old card stays in the log and `decisions.md` shows the new card alone. A card settled with another set of picks marks the decisions that the old card opened for a second look; the same set in another order marks nothing.

## Your own choice

A choice that you make yourself is a `decision` when the files of the change will state it: a choice that the owner would meet as an assumption, or a point of program design.

- Write it with `context-record add decision`: `ask`, the options as `--choice <label>` with a `--con` for each option you did not pick (why it lost), `pick`, `reason`, `scope` and `opened_by`.
- Add `--doubt "<what could make the choice wrong>"`, in one sentence. `context-print decisions` exits 1 when the agent has decisions and none holds a doubt: then write a decision that `replaces` the least sure one, with its doubt.
- When a written rule settles the choice (a rules file of the repo, a decision record, the glossary, a spec), write it `--by rule --rule <file>`. One option is then enough.
- A choice rests on facts as a question does: look them up before you write it (A question, step 1). When a fact has no source, the choice is an assumption: say so in `reason`, with what settles it.

## The scopes

- `product`: what the work does for its user, and how anyone can tell that it works. No technical detail.
- `architecture`: the parts and how they talk: a service, a flow, an endpoint, a stored format, a public contract, a dependency, and the seam of each part.
- `program-design`: how the code is laid out: the file or package that holds a part, a type and its fields, a function signature, the call path.
- `flow`: a question about the work itself, such as a track question, a capture offer or a gate.
- `slices`: how the work is cut into slices.

## Claims

A claim is a fact that the design rests on, with the mark that a lookup gave it: `true`, `false` or `open`. Each line of the `Unknowns:` list is a claim with the mark `open`, worded as a guess. The Idea phase writes each claim of its `Checked claims:` list before the first question, and each later fact that the design rests on when it looks the fact up.

Write a claim with `context-record add claim --body-file -`: the body holds `claim`, `mark`, `source` (the file and the line that you read, or the folder of the side step that settled it) and `read_at`, the commit of the checkout at the read (`git rev-parse HEAD`). The `source` of a claim collides with an option of the command, so the body file carries it. A new mark is a later `claim` that names the first with `--about`.

### Check the claims again

The calling step says when to check. Run `context-record check --claims --run <run folder>`. For each file that git tracks, it lists the claim when the file changed since `read_at`. Where git does not track the file, git cannot show that it is unchanged, so look the claim up again at every check. A claim whose source is the folder of a side step keeps its mark.

To look a claim up again, read the file as it is now and compare the new mark with the old one. Write a later `claim` with the new mark, the new source and the new `read_at`. Report each claim whose mark changed, with its old and its new mark. The calling step says what a changed mark does. Done when the check lists no claim, or each claim it listed was looked up again in this check.

## Nothing is deleted

No record is deleted, and no answer is overwritten. A question that is asked again, for another answer or with a new option, is a new `question` (an item with `replaces`) naming the old one. A choice of your own that you change is a `decision` with `replaces`. Every new question and decision names its parent (`opened_by` of an item of `context-send ask`, `--opened-by` of `context-record add decision`): the id of the record whose answer opened it, or of the `want` of the idea.

## A second look

When a record that replaces another is settled with another answer than the old one held, each decision that the old record opened waits for a second look, back through every earlier replacement. `context-record check --settled` lists it as `decision waits for a second look` and exits 1 until it is kept or replaced. A mark reaches only the decisions that the replaced record opened, not those below them.

- Keep a decision of the agent, of a rule or a delegated one with `context-record add status --about <decision id> --state kept --why "<one sentence>"`. The decision stays as it was.
- An answer of the owner is not kept by the agent. Ask the question again with `replaces`, with the same options and the owner's earlier answer as the recommendation. The owner's same answer ends the second look.
- A question that replaces an answer of the owner is settled only `--by owner` or `--delegated`.

## The decisions print

`context-print decisions --run <run folder> --out <file>` writes `decisions.md` from the questions with an answer and the decisions, in the scopes `product`, `architecture`, `program-design` and `slices`. It prints no `flow` record, no open or dropped question, and no record that a later one replaces. No one edits the file: `context-record check --change` fails when it differs from the print.

The sections stand in this order: `## Least confident`, `## Changed in the build`, `## Product design`, `## Architecture design`, `## Program design`, `## Slices and tests`.

- `## Least confident`: each decision of the agent that holds a doubt, and each question whose newest answer is by the agent and holds a doubt, with its question, what was decided and the doubt, or a line that says the agent made no decision of its own.
- `## Changed in the build`: stands only when a record of the phase `build` or `verify` replaces another. It names the decision before, the decision now and who decided.
- A level section opens with the table `| Decision | Decided | By |` and holds a line that says so when the level has no decision. Below the table each decision stands under a `###` title with its decided label, a `**Why:**` line, a `**Kept:**` line after a second look, and the options that were not chosen with their cons.
- A decision whose answer holds the owner's note carries a `**Note:**` line after its `**Why:**` line.
- A settled card stands as a decision too. The cell Decided and the quoted line hold the picked labels with `; ` between two, or `None of these`, or the owner's words. The `**Note:**` line holds the note of the owner, or says that the owner gave no note, and a `**Why:**` line stands only when the answer holds a why. A `**Not picked:**` list takes the place of `**Not chosen:**` and holds each box that was not picked, with no con. A card stands under `## Least confident` only when its newest answer is by the agent and holds a doubt, which only a converted old run holds.
- `## Product design` ends with `### Critical behaviours`: the table `| Behaviour | Criterion | Why | Marked by |`, or the line that says no behaviour is marked as critical. A critical mark is `context-record add critical` with `behaviour` (a requirement name of the change), `criterion` and `why`; an owner correction of a mark is a `status` `dropped` on it.

## After the plan

The build writes to the log in three cases: a later `claim` at the claim check of `BEFORE-FIRST-SLICE.md` of the `idea-to-code:slice-build` skill, a departure of a writer from a choice of the agent (a `decision` with `replaces`), and an answer of the owner in the build or the fix round that changes what a record settled. In the last case the owner picks another option than the log holds, or overrules a choice of yours. An answer that makes you edit the spec, the design or the tasks of the change is the sign: read the log of the run, and `decisions.md` of the change.

Write a `question` with `replaces`, as Nothing is deleted says, with its options, your recommendation and the owner's answer; the phase of the record is the step that runs. Put what the earlier record rested on, and what proved it wrong, in the `why` of the answer. Print `decisions.md` again, and the commit that carries the edit of the change's files carries it too. Every other answer of the build and of the fix round stays in `build-report.md`.
