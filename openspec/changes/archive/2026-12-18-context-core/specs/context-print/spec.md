## ADDED Requirements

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
A decision that a status `kept` with a why names SHALL carry the line `**Kept:** <why>` after its `**Why:**` line in the decisions print, with the why of the newest such status.

#### Scenario: The Kept line
- **WHEN** a decision waits for a second look and a status `kept` with the why "still right" names it
- **THEN** the print holds the line `**Kept:** still right` after the `**Why:**` line of that decision; a decision with no such status has no `**Kept:**` line

### Requirement: Each print refuses a home path
Every print SHALL check its output for a home path before it writes, and a print that finds one SHALL write nothing and exit 1. A committed print SHALL show no message text beyond the owner quotes it is meant to show: the why of an owner answer and the quote of a record that the print names.

#### Scenario: A print that would hold a home path
- **WHEN** a record holds a home path that was written by hand into the log
- **THEN** each of `resume`, `decisions` and `cards` that would show it exits 1 and writes nothing, also with `--out`

#### Scenario: No message text beyond the quotes
- **WHEN** a log holds an owner answer with a why and a quote, and a `want` with a text and a quote
- **THEN** the decisions print holds the why of the answer, and holds neither the quote of the answer nor any text of the `want`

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
