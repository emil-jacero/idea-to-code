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
