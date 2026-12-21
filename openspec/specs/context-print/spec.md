# context-print Specification

## Purpose

TBD - created by archiving change context-core. Update Purpose after archive.

## Requirements

### Requirement: The resume print gives a resumed session what it needs
`context-print resume --run <run folder>` SHALL print, by replaying the log: the idea of the run (the newest `want` with `idea` true); the last event, with its note; the autonomy, in the form `<value> (<source>)` of the autonomy print; the linked threads; the open questions, with where each was sent; the decisions that wait for a second look; the decisions with their why. It SHALL write nothing to the log.

#### Scenario: The resume print shows the idea
- **WHEN** a log holds one `want` with `idea` true and a session runs `resume`
- **THEN** the exit code is 0 and the output holds the words of the idea

#### Scenario: The resume print shows the autonomy
- **WHEN** the run holds an `autonomy` event of value `chief` and a session runs `resume`
- **THEN** the output holds `chief (run)`

#### Scenario: A later wording of the idea replaces the earlier
- **WHEN** a second `want` with `idea` true names the first in `about`
- **THEN** `resume` shows the second wording as the idea

#### Scenario: The last event and its note
- **WHEN** the newest `event` is a `stopped` with the note "waiting for the owner's answer to the seam"
- **THEN** `resume` shows the kind, the step and that note

#### Scenario: Open questions with where each was sent
- **WHEN** one open question has a status `sent` with a ref and another has none
- **THEN** `resume` lists both, and shows the ref for the first and "not sent" for the second

#### Scenario: Decisions with their why and the second looks
- **WHEN** the log holds two decisions, one of which waits for a second look
- **THEN** `resume` lists both with their pick and reason, and marks the second look

#### Scenario: Linked threads
- **WHEN** the log holds an `event` of kind `thread` with a thread id and a name
- **THEN** `resume` lists the thread id and the name

#### Scenario: A resume of an empty run
- **WHEN** a run folder holds no log
- **THEN** `resume` exits 0 and says that the run holds no record

#### Scenario: A resume leaves the log unchanged
- **WHEN** a session runs `resume`
- **THEN** `log.jsonl` is byte for byte as it was

### Requirement: The autonomy print gives the autonomy and its source
`context-print autonomy --run <run folder> [--repo <folder>]` SHALL print `<value> (<source>)`: the run's newest `event` of kind `autonomy`, then the workspace `i2c.yaml` above the repo's primary checkout, then the repo's `i2c.yaml`, then `step`. The workspace file SHALL count only when it holds the block `workspace`. The repo file SHALL count whatever blocks it holds.

#### Scenario: The run wins
- **WHEN** the run holds an `autonomy` event of value `run`, and both `i2c.yaml` files give another value
- **THEN** the output is `run (run)`

#### Scenario: The workspace file wins over the repo file
- **WHEN** the run holds no autonomy event, the workspace file gives `chief` and the repo file gives `run`
- **THEN** the output is `chief (workspace)`

#### Scenario: The repo file
- **WHEN** only the repo `i2c.yaml` gives `global.autonomy`
- **THEN** the output is that value with the source `repo`

#### Scenario: A repo file with no repo block
- **WHEN** the run holds no autonomy event, no workspace file gives an autonomy, and the repo `i2c.yaml` holds `global.autonomy` `run` and no block `repo`
- **THEN** the output is `run (repo)`

#### Scenario: The default
- **WHEN** no event and no file gives an autonomy
- **THEN** the output is `step (default)`

#### Scenario: A file above that is another repo
- **WHEN** the `i2c.yaml` above the checkout holds the block `repo`
- **THEN** it does not count

### Requirement: The decisions print keeps the sections and columns of today
`context-print decisions --run <run folder> [--out <file>]` SHALL print `decisions.md` with the sections Least confident, Changed in the build, Product design, Architecture design, Program design and Slices and tests, and the columns Decision, Decided and By. A settled question and a decision SHALL stand under the heading of its scope. The print SHALL show no record id, and SHALL refuse with exit 1 when agent decisions hold no doubt.

#### Scenario: A settled question under its scope
- **WHEN** a question of scope `architecture` is answered by the owner with a why
- **THEN** the print holds the ask, the chosen label and the why in the section Architecture design, with the by `owner`

#### Scenario: A decision of the agent under its scope
- **WHEN** a decision of scope `program-design` with a doubt is recorded
- **THEN** the print holds its ask, its pick and its reason in the section Program design, with the by `agent`

#### Scenario: Least confident lists the doubts
- **WHEN** a decision holds a doubt
- **THEN** the section Least confident holds that decision with its doubt

#### Scenario: A replaced question is not printed as a decision
- **WHEN** a question was replaced by a later question that was answered
- **THEN** the print holds the later answer and not the replaced question

#### Scenario: A question that replaces a decision
- **WHEN** a decision of the agent was replaced by a later question that the owner answered
- **THEN** the print holds the answer of the owner and not the replaced decision

#### Scenario: Agent decisions with no doubt
- **WHEN** the run holds a decision of the agent with no doubt
- **THEN** the exit code is 1, standard error says that a doubt is missing, and no file is written

#### Scenario: The print shows no record id
- **WHEN** the print is made from a log with questions, answers and decisions
- **THEN** the output holds no id of the form `r-` and 12 characters

#### Scenario: The print goes to a file
- **WHEN** a session runs `decisions --out <file>` in a folder that exists
- **THEN** the file holds the print and standard output is empty; when the folder of `--out` does not exist, the exit code is 2

### Requirement: Least confident says when the agent made no decision
When no decision of the agent stands, the section Least confident of the decisions print SHALL hold the line `The agent made no decision of its own.`

#### Scenario: Least confident when the agent made no decision
- **WHEN** the agent's only settled items are delegated answers
- **THEN** the section Least confident holds the line `The agent made no decision of its own.`

### Requirement: The decisions print holds the critical behaviours under Product design
The critical behaviours SHALL stand in the block `### Critical behaviours` at the end of the section Product design of the decisions print.

#### Scenario: Critical behaviours
- **WHEN** the log holds two critical marks and a status `dropped` on one of them
- **THEN** the block `### Critical behaviours` at the end of the section Product design holds a table with only the other one, with its criterion and why

### Requirement: The decisions print shows the second look
A decision or a question that a status `kept` with a why names SHALL carry the line `**Kept:** <why>` after its `**Why:**` line in the decisions print, with the why of the newest such status.

#### Scenario: The Kept line
- **WHEN** a decision waits for a second look and a status `kept` with the why "still right" names it
- **THEN** the print holds the line `**Kept:** still right` after the `**Why:**` line of that decision; a decision with no such status has no `**Kept:**` line

#### Scenario: The Kept line of a question
- **WHEN** a status `kept` with the why "still right" names a settled question
- **THEN** the print holds the line `**Kept:** still right` after the `**Why:**` line of that question

### Requirement: Each print refuses a home path
Every print SHALL check its output for a home path before it writes, and a print that finds one SHALL write nothing and exit 1. A committed print SHALL show no message text beyond the owner quotes it is meant to show: the why and the note of an owner answer and the quote of a record that the print names.

#### Scenario: A print that would hold a home path
- **WHEN** a record holds a home path that was written by hand into the log
- **THEN** each of `resume`, `decisions` and `cards` that would show it exits 1 and writes nothing, also with `--out`

#### Scenario: No message text beyond the quotes
- **WHEN** a log holds an owner answer with a why, a note and a quote, and a `want` with a text and a quote
- **THEN** the decisions print holds the why and the note of the answer, and holds neither the quote of the answer nor any text of the `want`

### Requirement: The cards print gives the question round
`context-print cards --run <run folder> [--chat]` SHALL print one Inbox message body with a question block, in the form of the `idea-to-code:inbox` skill, for each open question that has no status `sent`. The first line of each card SHALL be the ask of the record. Standard error SHALL hold one line `idempotency_key: <key>`, the same for the same set of questions. With `--chat` it SHALL print the lettered chat form. It SHALL print nothing when no question waits.

#### Scenario: One block for each open question not yet sent
- **WHEN** three questions are open, one of which has a status `sent`
- **THEN** the body holds two blocks, each starting with the ask of its question

#### Scenario: The block holds the form of the inbox skill
- **WHEN** a question has two choices with pros and cons, a recommended label and a why
- **THEN** its block holds the background, each label with its `Pros:` and `Cons:` lines, `Recommended:` after the choices, and `Why:`, and no label holds "(recommended)"

#### Scenario: The idempotency key
- **WHEN** `cards` runs twice on the same log
- **THEN** standard error holds the same `idempotency_key:` line both times, and after a new question is added it holds another

#### Scenario: The chat form
- **WHEN** a session runs `cards --chat`
- **THEN** each question prints with lettered choices, `a` for the first, and no `idempotency_key` line

#### Scenario: Nothing waits
- **WHEN** every question is answered or sent
- **THEN** the exit code is 0 and standard output is empty

#### Scenario: A text question
- **WHEN** an open question has `kind` `text`
- **THEN** its block holds the ask and the background and no choices

### Requirement: The resume print shows what the Inbox brought
`context-print resume` SHALL list the records whose source kind is `inbox` and that were written after the run's newest `event` before the resume, by type and kind (a `status` by its state, and a fault with its `why`), and the last Plannotator `seq` that the reader consumed, from `inbox-cursor.json`. With no cursor file it SHALL say that the Inbox was not read.

#### Scenario: The Inbox brought an answer and a reaction
- **WHEN** after the newest `event` the reader wrote an `answer` and an `interaction` of kind `reaction`, and `inbox-cursor.json` holds the `seq` 41
- **THEN** `resume` lists the answer with its question and the reaction, and shows the `seq` 41

#### Scenario: A status from the Inbox shows its state
- **WHEN** after the newest `event` the reader wrote a `status` `sent` and a `status` `fault` with a `why`
- **THEN** `resume` lists each with its state, `sent` or `fault`, and the fault with its `why`

#### Scenario: The Inbox was not read
- **WHEN** the run folder holds no `inbox-cursor.json`
- **THEN** `resume` says that the Inbox was not read, and exits 0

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

### Requirement: The name print checks a run name and gives its kebab form
`context-print name --title "<title>"` SHALL accept a title of at most 3 words, split on white space, and at most 24 characters after trimming. For a title that passes, it SHALL print its kebab form and exit 0: folded to ASCII, in lower case, each run of other characters turned into one dash, no dash at either end. For a title that fails, or whose kebab form is empty, it SHALL exit 1, name the limit that it breaks, and print no kebab form. It SHALL read no log.

#### Scenario: A short run name
- **WHEN** a session runs `context-print name --title "PR Rewrite"`
- **THEN** the print is `pr-rewrite` and the exit code is 0

#### Scenario: A run name with other characters
- **WHEN** a session runs `context-print name --title "Ledger/Capture system"`
- **THEN** the print is `ledger-capture-system` and the exit code is 0

#### Scenario: A run name of four words
- **WHEN** a session runs `context-print name --title "Upload retries with backoff"`
- **THEN** the exit code is 1, and the output names the limit of 3 words

#### Scenario: A run name too long
- **WHEN** a session runs `context-print name --title "Verification passes everywhere"`, which has 30 characters
- **THEN** the exit code is 1, and the output names the limit of 24 characters

#### Scenario: A run name with no letter or digit
- **WHEN** a session runs `context-print name --title "!!!"`
- **THEN** the exit code is 1, and the output says that the title gives no name

### Requirement: A new name is checked against the names taken
With `--new`, `context-print name` SHALL also refuse a kebab form that a local or remote branch, an active change folder or a run folder of the project already holds. The refusal SHALL exit 1 and name the place that holds the name, a run folder with `<home>/` for the home folder. A change folder in the archive SHALL NOT count as taken. `--root` SHALL name the checkout, by default the current folder.

#### Scenario: The name of a branch
- **WHEN** a session runs `context-print name --title "PR Rewrite" --new` in a repo with a branch `pr-rewrite`
- **THEN** the exit code is 1, and the output names the branch `pr-rewrite`

#### Scenario: The name of a run folder
- **WHEN** a session runs `context-print name --title "PR Rewrite" --new`, and the project holds a run folder `pr-rewrite`
- **THEN** the exit code is 1, and the output names that run folder from `<home>/`

#### Scenario: A free name
- **WHEN** no branch, no active change folder and no run folder holds `pr-rewrite`
- **THEN** `context-print name --title "PR Rewrite" --new` prints `pr-rewrite` and exits 0

#### Scenario: The form only
- **WHEN** a session runs `context-print name --title "PR Rewrite"` without `--new` in a repo with a branch `pr-rewrite`
- **THEN** the print is `pr-rewrite` and the exit code is 0

#### Scenario: An archived change folder
- **WHEN** the only folder that holds `pr-rewrite` is a change folder under `openspec/changes/archive/`
- **THEN** `context-print name --title "PR Rewrite" --new` prints `pr-rewrite` and exits 0

### Requirement: The block print gives the box of a pull request
`context-print block --run <run folder> [--after-pr <number>]` SHALL print the note box of the pull request of the run: `> [!NOTE]`, then one line with the thread named by the newest `thread` event that holds a name, else the run by the name of its run folder, and after it the part of the newest `part` event, with `after #<number>` from `--after-pr`. A part above 1 with no `--after-pr` SHALL exit 1 and print nothing.

#### Scenario: A run with a thread
- **WHEN** a session runs `context-print block` on a run whose log holds a `thread` event with the name `PR Rewrite` and no `part` event
- **THEN** the print is `> [!NOTE]` and `> **Thread:** PR Rewrite`

#### Scenario: A part after the first
- **WHEN** a session runs `context-print block --after-pr 58` on a run whose thread is `Ledger/Capture system` and whose `part` event holds 4 of 6
- **THEN** the second line is `> **Thread:** Ledger/Capture system · **Part:** 4 of 6, after #58`

#### Scenario: The first part
- **WHEN** a session runs `context-print block` on a run whose `part` event holds 1 of 6
- **THEN** the second line ends with `**Part:** 1 of 6`, with no `after`

#### Scenario: No thread
- **WHEN** a session runs `context-print block` on the run folder `upload-retries`, whose log holds no `thread` event
- **THEN** the second line is `> **Run:** upload-retries`

#### Scenario: A thread with no name
- **WHEN** the newest `thread` event of a run holds a thread id and no name, and an older one holds the name `PR Rewrite`
- **THEN** the second line is `> **Thread:** PR Rewrite`

#### Scenario: A part with no number before it
- **WHEN** a session runs `context-print block` without `--after-pr` on a run whose part is 4 of 6
- **THEN** the exit code is 1, and nothing is printed

#### Scenario: No run folder for the box
- **WHEN** a session runs `context-print block` on a folder that does not exist
- **THEN** the exit code is 2, and nothing is printed

### Requirement: The cards print gives a card as a multi-choice block
For an open card with no status `sent`, `context-print cards` SHALL print one `:::question-multi` block in its place among the other blocks: the ask, the background, a `- [ ] <label>` line for each box with ` — <detail>` after a label that has one, a last line `- [ ] None of these`, one `Recommended:` line that names each recommended label, then the `Why:`, `Stakes:`, `Stopped:` and `Holds up:` lines. The block SHALL hold no `Pros:` or `Cons:` line, and no mark of the recommendation in a label.

#### Scenario: A card among the questions
- **WHEN** one question and one card are open, neither of them sent, and a session runs `context-print cards`
- **THEN** the body holds one `:::question` block and one `:::question-multi` block, in the order of the log, and the `idempotency_key` line covers both

#### Scenario: The block of a card
- **WHEN** an open card holds three boxes, a detail for the first, and the first and the third label as its recommended picks
- **THEN** its block holds four `- [ ]` lines, the last of them `None of these`, the detail after the first label with a dash and a space on each side, one `Recommended:` line that names the first and the third label, and no `Pros:` or `Cons:` line

#### Scenario: A card that recommends no box is printed
- **WHEN** an open card recommends `None of these`
- **THEN** its block holds the line `Recommended: None of these`

### Requirement: The chat form of a card
With `--chat`, `context-print cards` SHALL print a card with each box lettered, `a` for the first, its detail on the line under it, the box `None of these` last with no letter, a `Recommended:` line that names the recommended labels, a `Why:` line, and a last line that asks for the letters of the boxes to tick, or for none.

#### Scenario: A card in the chat form
- **WHEN** a session runs `context-print cards --chat` on an open card of three boxes that recommends the first and the third
- **THEN** the output holds the boxes lettered `a` to `c`, `None of these` after them with no letter, a `Recommended:` line that names the first and the third label, a last line that asks for letters or none, and no `idempotency_key` line

### Requirement: The decisions print shows a settled card
A settled card with the scope of a level SHALL stand in `context-print decisions` as a decision. The cell Decided and the quoted line SHALL hold the picked labels with a semicolon between two, or `None of these`, or the owner's words. A `**Note:**` line SHALL hold the note of the owner, or say that the owner gave no note, and a `**Why:**` line SHALL stand only when the answer holds a why. A `**Not picked:**` list SHALL take the place of `**Not chosen:**`, with each box that was not picked and no con.

#### Scenario: A card settled with two picks
- **WHEN** the owner settled a card of the scope `architecture` and three boxes with the first and the third box and a note, and a session runs `context-print decisions`
- **THEN** `## Architecture design` holds the card with the first and the third label, a semicolon between them, as its decision, the note on its `**Note:**` line, no `**Why:**` line, and a `**Not picked:**` list that holds the second label alone

#### Scenario: A card settled with none
- **WHEN** the owner settled a card with `None of these` and no note
- **THEN** the decision of the card is `None of these`, its `**Note:**` line says that the owner gave no note, and its `**Not picked:**` list holds every box

#### Scenario: A card asked again
- **WHEN** a card that replaces a settled card is settled, and a session runs `context-print decisions`
- **THEN** the print holds the new card and not the card that it replaces

### Requirement: The decisions print shows the owner's note
A decision in `context-print decisions` whose answer holds a `note` SHALL carry the line `**Note:** <note>` after its `**Why:**` line, on a question of every kind.

#### Scenario: A decision with a note
- **WHEN** the owner settled a question of the kind `single` from the Inbox with a label other than the recommended one and a note, and a session runs `context-print decisions`
- **THEN** the decision holds the label as its decision, by `owner`, and a `**Note:**` line with the note after its `**Why:**` line

### Requirement: The resume print shows the stage of the run
`context-print resume` SHALL print the stage of the run: the name of the newest `stage` record, with its slice when it holds one. For a run that holds no `stage` record it SHALL print no line of a stage.

#### Scenario: The stage of the run
- **WHEN** the newest `stage` record of the run holds the name `Tests first` and the slice `S2`
- **THEN** `resume` shows one line of the stage that holds `Tests first` and `S2`

#### Scenario: A run with no stage
- **WHEN** the log of a run holds no `stage` record, as the log of a run from before this record type
- **THEN** `resume` exits 0 and its output holds no line of a stage

### Requirement: The cards print gives an explained question as a section
`context-print cards` SHALL print a question that holds at least one yes among its four tests as a section: a heading with the first line of the question, then one part for each yes in the order `new`, `shape`, `weight`, `fork`, then the block of the question. The parts SHALL be, in that order: what the question is about, the fenced block of `shows`, what a wrong pick costs, and one line for each choice on what it leads to.

#### Scenario: The cards print gives the section of an explained question
- **WHEN** the run holds one open question with `new` and `fork` as `yes`, an `topic` text and a `leads` text on each of its two choices
- **THEN** the output holds a heading with the first line of the question, a paragraph that opens with the bold words `What this is about.`, a list under the bold line `What each choice leads to.` with two lines, and then the `:::question` block, in that order
- **AND** the output holds no paragraph on what a wrong pick costs and no other fenced block

#### Scenario: Quick questions stand together under one heading
- **WHEN** the run holds three open questions, the second with a yes and the two others with four answers of `no`
- **THEN** the output holds the section of the second question first, then the heading `Quick questions`, then the blocks of the first and the third question in the order of the log

#### Scenario: A round of quick questions alone has no heading
- **WHEN** every open question of the run holds four answers of `no`, or no answer of a test
- **THEN** the output holds the blocks of the questions as it did before, with no heading `Quick questions` and no section

#### Scenario: The chat form of an explained question
- **WHEN** `context-print cards --chat` runs on a run with one open question with `shape` as `yes`
- **THEN** the output holds the heading with the first line of the question, the fenced block, and then the question in the lettered chat form
