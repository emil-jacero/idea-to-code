## ADDED Requirements

### Requirement: The word slice sends the summary of a finished slice
`context-send slice S<n> --run <run folder>` SHALL read the slice summary from `slices/S<n>.md` in the change folder of the run and send one message to the thread of the run: a first line that names the slice, the slice diagram, the summary, and the progress line `S<n> of <total> done · <done>/<all> tasks`. It SHALL print the word `slice` and the message id. The message SHALL carry a key made from the run, the slice and the summary.

#### Scenario: The second of four slices is finished
- **WHEN** a session runs `slice S2` in a run whose change has four slices and sixteen tasks, seven of them ticked, every box of the section of S2 ticked, and a summary in `slices/S2.md`
- **THEN** Plannotator received one message whose body holds a first line that names S2, the text of the summary and the line `S2 of 4 done · 7/16 tasks`
- **AND** standard output holds one line with the word `slice` and the message id

#### Scenario: A second run posts no second message
- **WHEN** a session runs the same `slice S2` twice with the same summary
- **THEN** both calls gave Plannotator the same idempotency key

#### Scenario: The print mode sends nothing
- **WHEN** a session runs `slice S2 --print`
- **THEN** standard output holds the body of the message, and Plannotator received nothing

#### Scenario: A summary with Plannotator off
- **WHEN** a session runs `slice S2` in a repo with `global.plannotator: off`
- **THEN** standard output holds the body of the message, Plannotator received nothing, and the exit is 0

#### Scenario: No summary file
- **WHEN** a session runs `slice S2` and the change folder holds no `slices/S2.md`
- **THEN** the command names the missing file on standard error, sends nothing and exits 1

#### Scenario: A name that is no slice of the change
- **WHEN** a session runs `slice S9` in a run whose change has four slices
- **THEN** the command names the slices of the change on standard error, sends nothing and exits 1

#### Scenario: A slice with an open task
- **WHEN** a session runs `slice S2` while the section of S2 in `tasks.md` holds an open box
- **THEN** the command says on standard error that the slice is not finished, sends nothing and exits 1

#### Scenario: A slice with no task box
- **WHEN** a session runs `slice S2` while the section of S2 in `tasks.md` holds no box, or `tasks.md` has no section for S2
- **THEN** the command says on standard error that the slice is not finished, sends nothing and exits 1

#### Scenario: A name that has not the form of a slice
- **WHEN** a session runs `slice two` or `slice S0`
- **THEN** the command names the form `S<n>` on standard error, sends nothing and exits 2

#### Scenario: A shell that names no session
- **WHEN** a session runs `slice S2` in a shell with no `CLAUDE_CODE_SESSION_ID`
- **THEN** standard output holds the body of the message, and Plannotator received nothing

#### Scenario: Plannotator refuses the message of a slice
- **WHEN** a session runs `slice S2` and Plannotator refuses the send
- **THEN** standard error holds the refusal of Plannotator, standard output holds no line with the word `slice`, and the exit is 1

### Requirement: A summary that breaks a limit is refused
The word `slice` SHALL refuse a summary that holds more than 250 words of prose, more than one diagram, more than one snippet, a snippet of more than 15 lines, or no line that starts with `Departures:`. Prose SHALL be every line outside a fenced block; a diagram SHALL be a block fenced as `mermaid`, and a snippet any other fenced block. A refusal SHALL write one line for each cause on standard error, send nothing and exit 1, also with `--print`.

#### Scenario: A summary of 251 words of prose
- **WHEN** a session runs `slice S1` on a summary whose lines outside a fenced block hold 251 words
- **THEN** standard error holds one line that names the limit of 250 words and the count 251, Plannotator received nothing, and the exit is 1

#### Scenario: A diagram and a snippet are not counted
- **WHEN** a session runs `slice S1` on a summary of 250 words of prose, one block fenced as `mermaid` and one other fenced block of 15 lines
- **THEN** the message is sent, and its body holds both blocks

#### Scenario: Two diagrams
- **WHEN** a session runs `slice S1` on a summary with two blocks fenced as `mermaid`
- **THEN** standard error holds one line that names the limit of one diagram, and the exit is 1

#### Scenario: Two snippets
- **WHEN** a session runs `slice S1` on a summary with two fenced blocks that are no diagram
- **THEN** standard error holds one line that names the limit of one snippet, and the exit is 1

#### Scenario: A snippet of 16 lines
- **WHEN** a session runs `slice S1` on a summary whose snippet holds 16 lines between its fences
- **THEN** standard error holds one line that names the limit of 15 lines and the count 16, and the exit is 1

#### Scenario: No line on departures
- **WHEN** a session runs `slice S1` on a summary with no line that starts with `Departures:`
- **THEN** standard error holds one line that asks for the line on departures, and the exit is 1

#### Scenario: Two causes at once
- **WHEN** a session runs `slice S1 --print` on a summary of 300 words of prose with no line on departures
- **THEN** standard error holds two lines, one for each cause, standard output holds no message, and the exit is 1

### Requirement: The command draws the slices of a change
The slice diagram SHALL be one Mermaid flowchart with one box for each slice of the `## Slices` section of `design.md`, in order, each with its number and its name. A slice whose section of `tasks.md` has a box and every box ticked SHALL be marked as done. In the message of a finished slice, that slice SHALL be marked as current in place of done. A change whose design holds no Slices section SHALL get no slice diagram, and its message of a finished slice SHALL hold none.

#### Scenario: The second of three slices is finished
- **WHEN** a session runs `slice S2` in a run whose change has three slices, with every box of S1 and of S2 ticked
- **THEN** the body of the message holds one Mermaid diagram with a box for each of the three slices, each with its number and its name, S1 marked as done, S2 marked as current and S3 with no mark

#### Scenario: A change with no Slices section
- **WHEN** a session runs `slice S1` in a run whose change has a `tasks.md` with two sections and no `## Slices` section in a design
- **THEN** the message is sent with the summary and the progress line, and its body holds no slice diagram

## MODIFIED Requirements

### Requirement: A stage opener goes out where the phase has one
At a stage that has an opener, `context-send stage` SHALL send one message after the record: a Mermaid diagram of the stages of the phase, the earlier stages marked as done and the named one as current, then what the level before settled, then the text of `--file`. The opener of a build SHALL draw the slice diagram in place of the stages. The openers SHALL be the four design levels of Idea, Intake of the build, Mechanical checks of verify and Final review of Ship. An opener SHALL stop nothing.

#### Scenario: A design level opens
- **WHEN** a session runs `stage "Architecture design"` in a run whose newest `started` event has the step `idea`
- **THEN** the log holds one new `stage` record with that name, and Plannotator received one message whose body holds a Mermaid diagram with the eight stages of the Idea phase, Intake, Facts and Product design marked as done and Architecture design marked as current
- **AND** standard output holds one line with the word `stage`, the message id and the id of the record

#### Scenario: Words after the diagram
- **WHEN** a session runs `stage "Program design" --file words.md`
- **THEN** the body of the opener holds the diagram first and the text of `words.md` after it

#### Scenario: An opener with Plannotator off
- **WHEN** a session runs `stage "Product design"` in a repo with `global.plannotator: off`
- **THEN** the log holds the `stage` record, and standard output holds one line that names the stages of the phase in order with the current one in square brackets

#### Scenario: The build opens
- **WHEN** a session runs `stage Intake` in a run whose newest `started` event has the step `build`, for a change whose design holds three slices and whose `tasks.md` has no ticked box
- **THEN** Plannotator received one opener whose diagram holds the three slices of the change, each with its number and its name, and none of them marked

#### Scenario: A build that resumes opens
- **WHEN** a session runs `stage Intake` in a build run for a change of three slices, with every box of S1 ticked
- **THEN** Plannotator received one opener whose diagram marks S1 as done and leaves S2 and S3 with no mark

#### Scenario: The build of a change with no Slices section opens
- **WHEN** a session runs `stage Intake` in a build run for a change whose design holds no `## Slices` section
- **THEN** Plannotator received one opener whose diagram holds the six stages of the build with Intake marked as current

#### Scenario: A pass of verify opens
- **WHEN** a session runs `stage "Mechanical checks"` twice in one verify run, once for each pass
- **THEN** Plannotator received two openers, each with the five stages of verify and Mechanical checks marked as current

#### Scenario: Ship opens
- **WHEN** a session runs `stage "Final review"` in a run whose newest `started` event has the step `ship`
- **THEN** Plannotator received one opener whose diagram holds the four stages of Ship with Final review marked as current
