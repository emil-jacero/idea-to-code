## MODIFIED Requirements

### Requirement: Each print refuses a home path
Every print SHALL check its output for a home path before it writes, and a print that finds one SHALL write nothing and exit 1. A committed print SHALL show no message text beyond the owner quotes it is meant to show: the why and the note of an owner answer and the quote of a record that the print names.

#### Scenario: A print that would hold a home path
- **WHEN** a record holds a home path that was written by hand into the log
- **THEN** each of `resume`, `decisions` and `cards` that would show it exits 1 and writes nothing, also with `--out`

#### Scenario: No message text beyond the quotes
- **WHEN** a log holds an owner answer with a why, a note and a quote, and a `want` with a text and a quote
- **THEN** the decisions print holds the why and the note of the answer, and holds neither the quote of the answer nor any text of the `want`

## ADDED Requirements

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
