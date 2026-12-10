## ADDED Requirements

### Requirement: A critical mark is a record of the ledger
`critical add` SHALL add one record to the list `critical` of the ledger: a behaviour, a criterion, a why, who marked it and the time. The criterion SHALL be one of `money`, `lost-data`, `security` and `public-contract`. The record SHALL hold `by: agent`, or `by: owner` when the call passes `--by owner`. On a ledger with no list `critical`, the command SHALL create the list.

#### Scenario: A mark is added
- **WHEN** a session runs `critical add` with a behaviour, the criterion `security` and a why
- **THEN** the ledger holds one record in `critical` with those values and `by: agent`, and `check` exits 0

#### Scenario: A mark of the owner
- **WHEN** a session runs `critical add` with `--by owner`
- **THEN** the record holds `by: owner`

#### Scenario: An unknown criterion
- **WHEN** a session runs `critical add --criterion important`
- **THEN** the exit code is 2 and the ledger holds no new record

#### Scenario: A mark on a ledger from before
- **WHEN** a session runs `critical add` on a ledger that holds no list `critical`
- **THEN** the ledger holds the list `critical` with one record, and `check` exits 0

### Requirement: An empty or doubled mark is refused
`critical add` SHALL exit 1 and write nothing for an empty behaviour, for an empty why, and for a behaviour that already holds a mark that is not dropped.

#### Scenario: A second mark on one behaviour
- **WHEN** a session runs `critical add` on a behaviour that already holds a mark that is not dropped
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: A mark with no why
- **WHEN** a session runs `critical add` with an empty why
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: An add with an empty behaviour
- **WHEN** a session runs `critical add` with an empty `--behaviour`
- **THEN** the exit code is 1 and the ledger is not changed

### Requirement: A mark is dropped and not deleted
`critical drop` SHALL take the name of a behaviour and a why, and SHALL set the mark of that behaviour that is not dropped to dropped, with the why, who dropped it and the time. The record SHALL stay in the ledger. The command SHALL exit 1 and write nothing when no mark that is not dropped names the behaviour, and for an empty why.

#### Scenario: The owner drops a mark
- **WHEN** a session runs `critical drop --by owner` with the behaviour of a mark and a why
- **THEN** the record of that mark holds that the owner dropped it, with the why, and its behaviour and criterion are unchanged

#### Scenario: A mark that is dropped already
- **WHEN** a session runs `critical drop` on a behaviour whose only mark is dropped
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: A behaviour that holds no mark
- **WHEN** a session runs `critical drop` with a behaviour that no mark names
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: A drop with no why
- **WHEN** a session runs `critical drop` with an empty why
- **THEN** the exit code is 1 and the ledger is not changed

#### Scenario: A behaviour is marked again after a drop
- **WHEN** a session runs `critical add` on a behaviour whose only mark is dropped
- **THEN** the ledger holds a second record for that behaviour, and the first record stays dropped

### Requirement: The decisions file prints the critical behaviours
For a ledger that holds the list `critical`, the section `## Product design` of the decisions file SHALL end with a block `### Critical behaviours`: a table with the columns Behaviour, Criterion, Why and Marked by, one row for each mark that is not dropped. With no such mark, the block SHALL say that no behaviour of the change is marked as critical.

#### Scenario: Two marks
- **WHEN** `decisions` runs on a ledger with two marks that are not dropped
- **THEN** the section `## Product design` ends with the block `### Critical behaviours`, and its table holds one row for each mark with its criterion

#### Scenario: A dropped mark
- **WHEN** `decisions` runs on a ledger whose one mark is dropped
- **THEN** the block holds no row for that mark, and says that no behaviour of the change is marked as critical

#### Scenario: A mark prints the file again
- **WHEN** a folder holds a ledger and its decisions file, and a session runs `critical add`
- **THEN** the decisions file holds the new mark after the call

### Requirement: A ledger from before prints no block of marks
For a ledger with no list `critical`, the decisions file SHALL hold no block `### Critical behaviours`, and SHALL be the same as an earlier version of the tool printed it.

#### Scenario: A ledger from before
- **WHEN** a folder holds a ledger with no list `critical` and the decisions file that an earlier version printed, and `check` runs
- **THEN** the exit code is 0, and the file holds no block `### Critical behaviours`

### Requirement: The check reads the list of marks
`check` SHALL fail on a mark with no behaviour, with a criterion that is none of the four, or with a `by` that is neither `agent` nor `owner`. It SHALL pass on a ledger with no list `critical`.

#### Scenario: A mark with a broken criterion
- **WHEN** a ledger holds a mark whose criterion was changed to another word, with a hash that matches, and `check` runs
- **THEN** the exit code is 1 and the output names the mark

#### Scenario: A mark with no behaviour
- **WHEN** a ledger holds a mark with an empty behaviour, with a hash that matches, and `check` runs
- **THEN** the exit code is 1 and the output names the mark

#### Scenario: A mark by an unknown name
- **WHEN** a ledger holds a mark whose `by` is neither `agent` nor `owner`, with a hash that matches, and `check` runs
- **THEN** the exit code is 1 and the output names the mark

### Requirement: The lint finds a mark that names no requirement
`lint <change folder>` SHALL list each mark that is not dropped and whose behaviour is not the name of a requirement in a spec of the change folder, and SHALL exit 1 when it lists one.

#### Scenario: A mark on a requirement of the change
- **WHEN** each mark of the ledger names a requirement that a spec of the change folder holds, no change file names an id, and `lint` runs
- **THEN** the exit code is 0

#### Scenario: A mark on a name that no spec holds
- **WHEN** a mark names a behaviour that no spec of the change folder holds as a requirement, and `lint` runs
- **THEN** the exit code is 1 and the output names the behaviour of the mark

#### Scenario: A dropped mark on a name that no spec holds
- **WHEN** the only mark that names no requirement of the change folder is dropped, and `lint` runs
- **THEN** the exit code is 0

### Requirement: The lint checks the Seam lines against the seam map
Where the `design.md` of the change folder holds a section `## Seam map`, `lint` SHALL list each name on a `Seam:` line of a slice block that is not the name of a row of the map, and SHALL exit 1 when it lists one. A semicolon SHALL divide two names on one line. Where the design holds no such section, `lint` SHALL NOT read the `Seam:` lines.

#### Scenario: A Seam line that names a row
- **WHEN** each name on each `Seam:` line of `design.md` equals the first cell of a row of its seam map, and `lint` runs
- **THEN** the exit code is 0

#### Scenario: A Seam line that names no row
- **WHEN** the `Seam:` line of one slice holds a name that no row of the seam map holds, and `lint` runs
- **THEN** the exit code is 1 and the output names the slice and the name

#### Scenario: A Seam line with two rows
- **WHEN** a `Seam:` line holds the names of two rows of the seam map with a semicolon between them, and `lint` runs
- **THEN** the exit code is 0

#### Scenario: A design with no seam map is not checked
- **WHEN** `design.md` holds no section `## Seam map` and a `Seam:` line in plain words, and `lint` runs
- **THEN** the exit code is 0

### Requirement: The lint checks the four sections of a new plan
For a ledger that holds the list `critical`, where the change folder holds a `design.md` with a section `## Slices`, `lint` SHALL list each of the sections `## Seam map`, `## Interface sheet`, `## Libraries` and `## Docs` that is missing, out of order or after `## Slices`, and SHALL exit 1 when it lists one. For a ledger with no list `critical`, and for a change folder with no `design.md`, `lint` SHALL NOT check the sections.

#### Scenario: A new plan with the four sections
- **WHEN** the ledger holds the list `critical`, `design.md` holds the four sections in order before `## Slices`, and `lint` runs
- **THEN** the exit code is 0

#### Scenario: A new plan with a section missing
- **WHEN** the ledger holds the list `critical`, `design.md` holds `## Slices` and no section `## Libraries`, and `lint` runs
- **THEN** the exit code is 1 and the output names the section `## Libraries`

#### Scenario: A plan from before is not checked
- **WHEN** the ledger holds no list `critical`, `design.md` holds `## Slices` and none of the four sections, and `lint` runs
- **THEN** the exit code is 0

#### Scenario: A small change with no design is not checked
- **WHEN** the ledger holds the list `critical`, the change folder holds no `design.md`, and `lint` runs
- **THEN** the exit code is 0

### Requirement: The lint reads no line inside a code block of the design
`lint` SHALL NOT read a line of `design.md` that stands inside a fenced code block. Such a line SHALL be no heading of a section, no heading of a slice block, no `Seam:` line and no row of the seam map. A fenced code block runs from a line that starts with three backticks or three tildes, after any spaces, to the next line that starts with the same mark.

#### Scenario: A section heading inside a code block
- **WHEN** the ledger holds the list `critical`, `design.md` holds `## Slices`, the line `## Libraries` stands only inside a fenced code block of the design, and `lint` runs
- **THEN** the exit code is 1 and the output names the section `## Libraries`

#### Scenario: A seam map inside a code block
- **WHEN** the line `## Seam map` stands only inside a fenced code block of `design.md`, a `Seam:` line of a slice block holds plain words, and `lint` runs
- **THEN** the exit code is 0

#### Scenario: A row inside a code block
- **WHEN** `design.md` holds a section `## Seam map`, a table row with the name `The old tool` stands only inside a fenced code block of that section, the `Seam:` line of one slice holds that name, and `lint` runs
- **THEN** the exit code is 1 and the output names the slice and the name

## MODIFIED Requirements

### Requirement: A ledger starts with init
`init` SHALL create `questions.yaml` in the run folder with the idea, an empty `idea_history`, an empty `claims` list, an empty `critical` list and an empty `entries` list. It SHALL refuse when the file exists.

#### Scenario: A new ledger
- **WHEN** a session runs `init` with an idea on a run folder that holds no ledger
- **THEN** `questions.yaml` and `questions.yaml.sha256` exist, and `check` exits 0

#### Scenario: A ledger exists
- **WHEN** a session runs `init` on a run folder that holds a ledger
- **THEN** the exit code is 1, and the ledger is not changed

#### Scenario: A new ledger holds an empty list of marks
- **WHEN** a session runs `init` and then `decisions` on a run folder
- **THEN** the ledger holds an empty list `critical`, and the decisions file says that no behaviour of the change is marked as critical

### Requirement: An answer writes its thoughts, evidence and outcome document
`answer`, `choice` and `replace` SHALL take the options `--thoughts`, `--evidence` and `--leads-to`, and SHALL write their values to the fields `thoughts`, `evidence` and `leads_to` of the entry that holds the answer. `--leads-to` SHALL take `rule`, for an answer that the owner kept as a rule of the repo, beside the values that it took before. With none of these options, the entry SHALL hold `thoughts: null`, `evidence: null` and `leads_to: none`.

#### Scenario: An answer with thoughts, evidence and a document
- **WHEN** a session runs `answer --by owner` with a choice, a why, `--thoughts`, `--evidence evidence/01-retry-backoff` and `--leads-to adr`
- **THEN** the entry holds the three values, and `check` exits 0

#### Scenario: An answer with none of the three options
- **WHEN** a session runs `answer`, `choice` or `replace` with none of the three options
- **THEN** the entry holds `thoughts: null`, `evidence: null` and `leads_to: none`

#### Scenario: An answer that became a rule
- **WHEN** a session runs `answer --by owner` with `--leads-to rule`
- **THEN** the entry holds `leads_to: rule`, and `check` exits 0
