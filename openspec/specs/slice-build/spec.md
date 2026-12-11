# slice-build Specification

## Purpose

Defines the build of a change, slice by slice: what the writers get, when a writer hands back, how a task is ticked, and how the build shows its progress.

## Requirements

### Requirement: A writer hands back a design flaw
A test writer or a code writer SHALL stop and hand back a design flaw, as a sixth kind of hand-back beside scope, a public contract, a breaking change, a security trade-off and a new dependency. A writer SHALL NOT record a design flaw as an assumption.

#### Scenario: The seam does not exist
- **WHEN** a test writer finds that the Seam of its slice names an interface that the repo does not hold and the slice does not create
- **THEN** the writer stops and hands back the flaw with a drafted question, and writes no test

#### Scenario: Two scenarios contradict
- **WHEN** a code writer finds that two scenarios of the change ask for opposite results on the same input
- **THEN** the writer stops and hands back the flaw, and its report lists no assumption for it

### Requirement: The four cases of a design flaw
A design flaw SHALL be one of four cases: the Seam of the slice does not exist or cannot hold its tests; two requirements or scenarios of the change contradict each other; a task cannot be done without a change of a requirement; the slice needs code that a later slice delivers.

#### Scenario: A slice needs later code
- **WHEN** the code writer of S2 finds that its tests can pass only with code that S3 delivers
- **THEN** the writer hands back a design flaw, and writes no code of S3

### Requirement: A design flaw stops the build
When a writer hands back a design flaw, the session SHALL write no further test and no further code for the change, SHALL append the event `stopped` with a note that names the flaw, and SHALL name `/idea-to-code:idea <change>` as the road. Each slice closed before the flaw SHALL keep its commits.

#### Scenario: A flaw in the second slice
- **WHEN** the code writer of S2 hands back a design flaw after S1 is closed
- **THEN** the build stops with the event `stopped` and names `/idea-to-code:idea <change>`
- **AND** the tests commit and the code commit of S1 stay on the branch

### Requirement: No specified behaviour is narrowed in silence
The code writer SHALL NOT drop, narrow or defer a task or a behaviour that the change specifies, to make the slice fit. Such a need SHALL be a scope hand-back. The report of the code writer SHALL say, for each task of the slice, where it is done. The session SHALL tick only a task whose place in the report it can find. A task with no place SHALL go to one fresh code writer, and a second miss SHALL stop the build.

#### Scenario: A task with no place in the report
- **WHEN** the report of a code writer gives no place for task 2.3
- **THEN** the session ticks no box of the slice and starts one fresh code writer with the missing task

#### Scenario: The second miss
- **WHEN** the second code writer of the slice also gives no place for a task
- **THEN** the build stops with a question to the owner

### Requirement: The CLI confirms the ticks before the code commit
After the session ticks the boxes of a slice and before the code commit, it SHALL run `openspec instructions apply --change <change> --json` in a shell call of its own, and SHALL check that each task of the slice reads `done`. On a task that does not, it SHALL correct the box at the `sourcePath` and `line` that the CLI gives, once, and check again. When a task still does not read `done`, the build SHALL stop with a question to the owner, and SHALL make no code commit.

#### Scenario: The CLI cannot read a tick
- **WHEN** a ticked box of the slice is written in a form that the CLI does not read as done
- **THEN** the session corrects the box at its source line, checks again, and only then commits

### Requirement: The writers get the context of the CLI
The session SHALL give each writer the `context` text and the `contextFiles` paths that `openspec instructions apply --change <change> --json` returns, in place of fixed paths of the files that the CLI returns. The `operationGuidance` SHALL stay with the session.

#### Scenario: The brief of a writer
- **WHEN** the session starts a test writer for a slice
- **THEN** the brief holds the project context of `openspec/config.yaml` and each path of `contextFiles`

### Requirement: The progress of the build
When a slice closes, the session SHALL report a progress line in the form `S<n> of <total> done · <done>/<all> tasks`, with the counts of the CLI.

#### Scenario: The second of four slices closes
- **WHEN** the code commit of S2 of a change with four slices and sixteen tasks is made, and seven tasks are done
- **THEN** the message of the closed slice holds `S2 of 4 done · 7/16 tasks`

### Requirement: The briefs of the writers name the decisions file
Where the change folder holds a file `decisions.md`, the brief of each writer SHALL hold the path of that file beside the paths of `contextFiles`, because the CLI does not return it. Where the change folder holds no such file, the brief SHALL name none.

#### Scenario: A change folder with a decisions file
- **WHEN** the session starts a code writer for a slice of a change whose folder holds `decisions.md`
- **THEN** the brief holds the path of `decisions.md` beside the paths of `contextFiles`

#### Scenario: A change folder from before
- **WHEN** the session starts a writer for a slice of a change whose folder holds no `decisions.md`
- **THEN** the brief names no decisions file

### Requirement: The entry of a design flaw names its parent
When the build writes the open entry of a design flaw, it SHALL name as the parent of the entry the decision of the plan that the flaw puts in question, or the idea when the flaw names no decision.

#### Scenario: A flaw in a decision of the plan
- **WHEN** a writer hands back a design flaw that puts a decision of the plan in question, and the build writes its entry
- **THEN** the entry names that decision as its parent

#### Scenario: A flaw that names no decision
- **WHEN** a writer hands back a design flaw that no decision of the ledger covers
- **THEN** the entry names the idea as its parent

### Requirement: The test writer gets the tests that a slice may affect
Where the slice block holds a field `May affect`, the brief of the test writer SHALL hold that field with the other fields of the block.

#### Scenario: A slice with the field
- **WHEN** the session starts a test writer for a slice whose block holds a line `May affect:`
- **THEN** the brief holds that line with the Delivers, Seam and Done when of the slice

#### Scenario: A slice without the field
- **WHEN** the session starts a test writer for a slice whose block holds four fields
- **THEN** the brief holds the Delivers, Seam and Done when of the slice, and no line `May affect:`

### Requirement: The writers build from the seam map and the interface sheet
Where the design of a change holds a seam map, the brief of the test writer SHALL say that the `Seam` line of the slice names one or more rows of the seam map, and that the tests are built from the block of each such row in the interface sheet. The brief of the code writer SHALL say that the names on the sheet are the names of the code. Where the design holds no seam map, the briefs SHALL say neither.

#### Scenario: A change with a seam map
- **WHEN** the session starts a test writer for a slice of a change whose design holds a seam map and an interface sheet
- **THEN** the brief says that the `Seam` line names one or more rows of the seam map, and that the tests are built from the block of each such row in the interface sheet

#### Scenario: The code writer keeps the names of the sheet
- **WHEN** the session starts a code writer for a slice of a change whose design holds an interface sheet
- **THEN** the brief says that the names on the sheet are the names of the code

#### Scenario: A design with no seam map
- **WHEN** the session starts a writer for a slice of a change whose design holds no seam map
- **THEN** the brief names no seam map and no interface sheet, and holds the `Seam` line of the slice as an interface in words
