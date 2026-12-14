## ADDED Requirements

### Requirement: The tool checks a name and gives its kebab form
`name --title "<title>"` SHALL accept a title of at most 3 words, split on white space, and at most 24 characters after trimming. For a title that passes, it SHALL print its kebab form and exit 0: folded to ASCII, in lower case, each run of other characters turned into one dash, no dash at either end. For a title that fails, or whose kebab form is empty, it SHALL exit 1, name the limit that it breaks, and print no kebab form.

#### Scenario: A short title
- **WHEN** a session runs `name --title "PR Rewrite"`
- **THEN** the tool prints `pr-rewrite` and exits 0

#### Scenario: A title with other characters
- **WHEN** a session runs `name --title "Ledger/Capture system"`
- **THEN** the tool prints `ledger-capture-system` and exits 0

#### Scenario: Four words
- **WHEN** a session runs `name --title "Upload retries with backoff"`
- **THEN** the tool exits 1 and names the limit of 3 words

#### Scenario: Too many characters
- **WHEN** a session runs `name --title "Verification passes everywhere"`, which has 30 characters
- **THEN** the tool exits 1 and names the limit of 24 characters

#### Scenario: No letter or digit
- **WHEN** a session runs `name --title "!!!"`
- **THEN** the tool exits 1 and says that the title gives no name

### Requirement: A new name is checked against the names taken
With `--new`, `name` SHALL also refuse a kebab form that a local or remote branch, an active change folder or a run folder of the project already holds. The refusal SHALL exit 1 and name the place that holds the name. A change folder in the archive SHALL NOT count as taken.

#### Scenario: The name of a branch
- **WHEN** a session runs `name --title "PR Rewrite" --new` in a repo with a branch `pr-rewrite`
- **THEN** the tool exits 1 and names the branch `pr-rewrite`

#### Scenario: The name of a run folder
- **WHEN** a session runs `name --title "PR Rewrite" --new`, and the project holds a run folder `pr-rewrite`
- **THEN** the tool exits 1 and names that run folder

#### Scenario: A free name
- **WHEN** no branch, no active change folder and no run folder holds `pr-rewrite`
- **THEN** `name --title "PR Rewrite" --new` prints `pr-rewrite` and exits 0

#### Scenario: The form only
- **WHEN** a session runs `name --title "PR Rewrite"` without `--new` in a repo with a branch `pr-rewrite`
- **THEN** the tool prints `pr-rewrite` and exits 0

### Requirement: The run records its thread and its part
`thread --run <run folder> --name <thread name> [--id <thread id>]` SHALL write the block `thread` into `run.yaml` before `events`, and `part --run <run folder> --number <n> --of <total> [--after <change>]` the block `part`. A second call SHALL replace its block. Each call SHALL keep every other key and every event as they were. A call SHALL exit 1 and write nothing on an empty name, a number out of range, a total below 2, or a later part with no `--after`; with no `run.yaml`, exit 2.

#### Scenario: The thread is recorded
- **WHEN** a session runs `thread --name "PR Rewrite" --id msg_01` on a run folder whose `run.yaml` holds two events
- **THEN** `run.yaml` holds `thread` with the name `PR Rewrite` and the id `msg_01`, before `events`, and the two events are unchanged

#### Scenario: The part is recorded
- **WHEN** a session runs `part --number 4 --of 6 --after context-artifacts`
- **THEN** `run.yaml` holds `part` with the number 4, the total 6 and `after` `context-artifacts`

#### Scenario: A part out of range
- **WHEN** a session runs `part --number 7 --of 6 --after context-leads`
- **THEN** the tool exits 1 and `run.yaml` is unchanged

#### Scenario: A later part with no part before it
- **WHEN** a session runs `part --number 2 --of 6` with no `--after`
- **THEN** the tool exits 1 and `run.yaml` is unchanged

#### Scenario: A second call
- **WHEN** a session runs `thread` a second time with another id
- **THEN** `run.yaml` holds one block `thread`, with the new id

#### Scenario: An empty thread name
- **WHEN** a session runs `thread --name ""`
- **THEN** the tool exits 1 and `run.yaml` is unchanged

#### Scenario: A total below two
- **WHEN** a session runs `part --number 1 --of 1`
- **THEN** the tool exits 1 and `run.yaml` is unchanged

#### Scenario: No run file
- **WHEN** a session runs `thread`, `part` or `block` on a folder that holds no `run.yaml`
- **THEN** the tool exits 2 and writes nothing

### Requirement: The tool prints the box of a pull request
`block --run <run folder>`, with an optional `--after-pr <number>`, SHALL print the note box of the pull request of the run: `> [!NOTE]`, then one line that names the thread from the block `thread`, or the run from `name` when `run.yaml` holds no thread, followed by the part from the block `part` when there is one. `--after-pr` SHALL give the number in `after #<number>`. A part after the first with no `--after-pr`, or a run with no thread and no name, SHALL exit 1 and print nothing.

#### Scenario: A run with a thread
- **WHEN** a session runs `block` on a run whose `run.yaml` holds the thread `PR Rewrite` and no part
- **THEN** the tool prints `> [!NOTE]` and `> **Thread:** PR Rewrite`

#### Scenario: A part
- **WHEN** a session runs `block --after-pr 58` on a run whose thread is `Ledger/Capture system` and whose part is 4 of 6
- **THEN** the second line is `> **Thread:** Ledger/Capture system · **Part:** 4 of 6, after #58`

#### Scenario: No thread
- **WHEN** a session runs `block` on the run `upload-retries`, whose `run.yaml` holds no thread
- **THEN** the second line is `> **Run:** upload-retries`

#### Scenario: A part with no number before it
- **WHEN** a session runs `block` without `--after-pr` on a run whose part is 4 of 6
- **THEN** the tool exits 1 and prints nothing

#### Scenario: No name for the box
- **WHEN** a session runs `block` on a run whose `run.yaml` holds no thread and no `name`
- **THEN** the tool exits 1, prints nothing and names the run file in its refusal
