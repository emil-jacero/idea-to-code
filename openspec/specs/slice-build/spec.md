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
When a slice closes, the session SHALL send the message of the finished slice with `context-send slice S<n>`, after the drafter has written its summary. The message SHALL carry a progress line in the form `S<n> of <total> done · <done>/<all> tasks`, with the counts of the ticked boxes of the task file.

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
When the build writes the question for a design flaw, it SHALL name in `opened_by` the decision of the plan that the flaw puts in question, or the record of the idea when the flaw names no decision.

#### Scenario: A flaw in a decision of the plan
- **WHEN** a writer hands back a design flaw that puts a decision of the plan in question, and the build writes its entry
- **THEN** the question names that decision in `opened_by`

#### Scenario: A flaw that names no decision
- **WHEN** a writer hands back a design flaw that no decision of the log covers
- **THEN** the question names the record of the idea in `opened_by`

### Requirement: The test writer gets the tests that a slice may affect
Where the slice block holds a field `May affect`, the brief of the test writer SHALL hold that field with the other fields of the block. The report of the test writer MAY name more tests that the slice may affect, as the requirement on a test that the test writer adds says.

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

### Requirement: The build runs in six stages
The build SHALL run in six stages, in this order: Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off. The steps (a) to (g) of a slice SHALL be its parts. Trouble SHALL be no stage: it is the branch that any stage takes when a step fails, and the failures file of the slice-build skill SHALL hold it.

#### Scenario: The text of the build names the six stages
- **WHEN** the text of the slice-build skill is read
- **THEN** it names the six stages in order, calls the steps (a) to (g) of a slice its parts, and names Trouble as a branch and not as a stage

#### Scenario: The stage of each run of a command
- **WHEN** the build runs the whole suite after the last slice
- **THEN** its line in the log of the runner names the stage `Whole suite and docs`

### Requirement: A slice runs its test list
At each slice, the build SHALL run the test list of the slice through the runner, and not the whole suite. The red check SHALL run the new tests of the slice with `runner.py run test_scope --tests`. Both writer briefs SHALL give the runner line of the slice as the test command. The code commit of a slice SHALL wait for a pass of its test list.

#### Scenario: The code commit of a slice
- **WHEN** the code writer of S2 reports that the tests pass
- **THEN** the session runs `runner.py run test_scope` for S2 and makes the code commit only after it exits 0, and the whole suite does not run at that slice

#### Scenario: The briefs name the runner line
- **WHEN** the test writer and the code writer briefs of a slice are filled
- **THEN** each gives the runner line of the slice, with the change, the slice and the base, as its test command

#### Scenario: A repo with no test list
- **WHEN** `i2c.yaml` holds no `repo.commands.test_scope`
- **THEN** the runner line of each slice runs the whole suite, as the build does today

### Requirement: The whole suite runs before the first slice and at the end
The build SHALL run the whole suite through the runner three times: before the first slice, after the last slice, and after the docs pass. A run before the first slice that fails SHALL go to the owner as a failure of the base, as today.

#### Scenario: A build of three slices
- **WHEN** a build of three slices ends with a docs commit
- **THEN** the log of the runner holds three runs of `test` with the stages Set-up, Whole suite and docs, and Whole suite and docs, and no run of `test` at a slice

### Requirement: A failed whole suite after the last slice adds a fix slice
When the whole suite fails after the last slice, the session SHALL run `runner.py find` with the failing tests. When find names a commit, the session SHALL add a fix slice at the next free number, which depends on the slice that find names and is done when the failing tests pass, and SHALL build it next. When find names no commit, or the repo has no `repo.commands.test_scope`, the session SHALL ask the owner one question.

#### Scenario: A test that S2 broke
- **WHEN** the whole suite fails after S4 on a test that `runner.py find` traces to the code commit of S2
- **THEN** the design holds a block S5 that depends on S2, with the failing test in its Done when line, S5 is built next, and the build report counts S5 as a miss of the test list

#### Scenario: Find names no commit
- **WHEN** the whole suite fails after the last slice and `runner.py find` exits 1
- **THEN** the session asks the owner one question with the failing tests and their output, and adds no fix slice before the answer

### Requirement: The test writer adds a test to the list of its slice
When the test writer finds an existing test that the slice may break and that the list of the slice does not hold, its report SHALL name the test file. The session SHALL pass each such file to the runner with `--add` for the rest of the slice, and SHALL keep it in the record of the build, so that a resume passes it again.

#### Scenario: A test of the store that the slice may break
- **WHEN** the report of the test writer of S3 names `tests/test_store.py` as a test that the slice may break
- **THEN** each run of the test list of S3 passes `--add tests/test_store.py`, and the record of the build names it under S3

### Requirement: The owner's answers bind the writers
A decision of `decisions.md` that the owner answered SHALL bind the writers. A writer that cannot keep such an answer SHALL stop and hand it back as an owner decision, and the session SHALL ask the owner. An answer that changes the decision SHALL be a `question` record of the log, with the owner's answer, that replaces the earlier record. A choice of the agent SHALL be a default that a writer may depart from.

#### Scenario: An answer that the code cannot keep
- **WHEN** a code writer finds that it cannot keep an answer of the owner in `decisions.md`
- **THEN** it hands back a question in the form of the grilling skill, and writes no code that departs from the answer

#### Scenario: The briefs say which decisions bind
- **WHEN** the two writer briefs are read
- **THEN** each says that the owner's answers bind and that a choice of the agent is a default

### Requirement: A departure from a choice of the agent is recorded
The report of a writer SHALL hold a section `Departures`: for each choice of the agent that it departed from, the decision in the words of `decisions.md`, the new choice and why. For each departure, the session SHALL write a `decision` record with `context-record add decision`, with `--phase build`, `--by agent` and `--replaces` the id of that choice, SHALL print `decisions.md` again with `context-print decisions`, and the code commit of the slice SHALL carry `decisions.md`.

#### Scenario: A writer keeps the runner in another file
- **WHEN** the report of a code writer holds a departure from the choice of the agent on the file of a function
- **THEN** the log of the run holds a new `decision` record of the phase `build` that replaces that choice, `decisions.md` names it under its section of what changed in the build, and the code commit of the slice holds `decisions.md`

#### Scenario: A report with no departure
- **WHEN** the report of a writer holds no departure
- **THEN** the session writes no record for a departure, and its section `Departures` says none

### Requirement: The build adds no library
A writer SHALL add no library, and change the version of none, that the Libraries section of the design does not name; a writer that needs one SHALL hand it back. The session SHALL run the library check on it and ask the owner one question with its sheet, and on a yes SHALL add it to the Libraries section before a fresh writer goes on. Verify SHALL report a library that the change adds and that the Libraries section does not name.

#### Scenario: A writer needs a library
- **WHEN** a code writer reports that the slice needs a library for dates that the plan does not name
- **THEN** the session runs the library check, asks the owner one question with its sheet, and starts no fresh code writer before the answer

#### Scenario: The owner says yes
- **WHEN** the owner answers yes to a library that a writer handed back
- **THEN** the Libraries section of the design names the library with its version and its sheet before the next writer starts

#### Scenario: A library that the plan does not name
- **WHEN** the dependency files of a built change add a library that the Libraries section does not name
- **THEN** the verify report holds a finding that names the library

### Requirement: The build keeps a record in the run folder
The session SHALL keep `build-record.md` in the run folder of the build, under the headings of the build report, and SHALL add each item as it happens: after each part of a slice and at each stop. A build that stops SHALL leave its record. A build that resumes SHALL read the record, and its report SHALL hold the items of the earlier run. The session SHALL write `build-report.md` from the record and from the numbers of the runner.

#### Scenario: A build that stops at S3 and resumes
- **WHEN** a build stops at S3 with assumptions of S1 and S2 in its record, and a later run resumes it
- **THEN** the final `build-report.md` holds the assumptions of S1 and S2

#### Scenario: The record after a part
- **WHEN** the red check of S2 fails once and passes on the second test writer
- **THEN** `build-report.md` and the record name the failed red check of S2 with its round

### Requirement: The build report holds the numbers
`build-report.md` SHALL hold a section `## Numbers` with the output of `runner.py numbers`: for each slice its scenarios, its tests and the time of its test list, and the time of each run of the whole suite.

#### Scenario: The numbers of a build
- **WHEN** a build of two slices ends
- **THEN** `build-report.md` holds the section `## Numbers` with one row per slice and the runs of the whole suite with their seconds

### Requirement: A slice of text only is built with no tests commit
A slice SHALL count as text-only when every row that its `Seam` line names says `Not proven by a test` in the seam map. The build SHALL build it by the path of a repo without specs: one fresh code writer, the check command, no test writer, no tests commit and no `Tests-For` trailer. It SHALL close with its one commit, which carries the trailer `Text-Only: S<n>`, where `S<n>` names the slice, and verify's reader SHALL check its text against the spec. Any other slice SHALL be built tests first.

#### Scenario: A slice that names only rows no test proves
- **WHEN** the build starts a slice whose `Seam` line names one row, and the seam map says `Not proven by a test` in that row
- **THEN** one code writer builds the slice, the check command runs, and the branch holds no tests commit for the slice
- **AND** the code commit of the slice has no `Tests-For` trailer

#### Scenario: A slice that names a row that a test proves
- **WHEN** the build starts a slice whose `Seam` line names `The tree check` and a row that says `Not proven by a test`
- **THEN** a test writer writes the tests first, and the slice has a tests commit with the `Tests-For` trailer

#### Scenario: A repo with a seam map and a text-only slice
- **WHEN** a slice is text-only in a repo whose schema has a `specs` artifact
- **THEN** the build skips the test steps for that slice only, and builds the other slices tests first

#### Scenario: The commit of a text-only slice carries the Text-Only trailer
- **WHEN** the build closes a text-only slice S4
- **THEN** the one commit of the slice carries the trailer `Text-Only: S4` and no `Tests-For` trailer

### Requirement: The test lock accepts the commit of a text-only slice
The test lock at verify SHALL accept a commit with a `Text-Only: S<n>` trailer as it accepts a tests commit, so that such a commit may add, change or delete test files. A commit with neither a `Tests-For` nor a `Text-Only` trailer SHALL stay under the lock.

#### Scenario: The test lock accepts a commit with the Text-Only trailer
- **GIVEN** a branch with a commit that carries `Text-Only: S4` and deletes test files
- **WHEN** the test lock runs at verify
- **THEN** it reports no offence for that commit

#### Scenario: The test lock still reports a commit with neither trailer
- **GIVEN** a branch with a commit that carries no `Tests-For` trailer and no `Text-Only` trailer and deletes test files
- **WHEN** the test lock runs at verify
- **THEN** it reports an offence for that commit

### Requirement: The build records each stage with its slice
The slice-build skill SHALL tell the session to run `context-send stage <stage name>` at the start of each of the six stages of the build, and to name the slice with `--slice S<n>` at the stages Tests first and Code. The stage Intake SHALL so open the build with a stage opener in the thread of the run.

#### Scenario: The slice-build skill names the call at each stage
- **WHEN** the text of the slice-build skill is read
- **THEN** each of the six stages names `context-send stage` with its stage name, and the stages Tests first and Code name `--slice`

#### Scenario: The checklist follows the slice
- **WHEN** a build starts the stage Tests first of S3 and runs `context-send stage "Tests first" --slice S3`
- **THEN** the next message of the run shows `Build: S3` as `doing` in the checklist of the thread

### Requirement: A drafter writes the summary of each slice
After the code commit of a slice and before the next slice, the session SHALL start a fresh sub-agent, the drafter, in the foreground. The drafter SHALL read the commits of the slice, its block of the design and its lines of the build record, and SHALL write the slice summary to `slices/S<n>.md` in the change folder, with one line that starts with `Departures:`. A slice of text only SHALL get its summary after its one commit.

#### Scenario: The drafter runs after a code commit
- **WHEN** the code commit of S2 is made
- **THEN** the session starts a fresh drafter before any writer of S3, and the change folder then holds `slices/S2.md`

#### Scenario: A slice that kept to the plan
- **WHEN** the drafter finds no departure from the plan in the commits and the build record of the slice
- **THEN** the summary holds the line `Departures: none`

#### Scenario: A departure is named
- **WHEN** the build record of the slice holds a decision that a writer replaced, a departure
- **THEN** the line on departures of the summary names it, and names no assumption of a writer

#### Scenario: A slice of text only
- **WHEN** the one commit of a slice of text only is made
- **THEN** the session starts the drafter for that slice, as after a code commit

### Requirement: The summary of a slice rides on the next commit of the build
The build SHALL make no commit for a slice summary alone. The next commit that the build makes SHALL carry the file: the first commit of the next slice, or after the last slice the docs commit or the commit of the build report. The build report SHALL name the summary file of each slice.

#### Scenario: The summary of the first slice
- **WHEN** the tests commit of S2 is made after the summary of S1 was sent
- **THEN** that commit holds `slices/S1.md` beside the test files of S2

#### Scenario: The summary of the last slice
- **WHEN** the last slice of a build is finished and no doc changes
- **THEN** the commit of the build report holds the summary file of the last slice, and the build report names the summary file of each slice

### Requirement: A build is quiet
During a build the session SHALL send to the thread of the run only the opener, the message of each finished slice, a question to the owner and the hand-over. A tests commit SHALL send no message, and neither SHALL the start of a writer.

#### Scenario: A tests commit
- **WHEN** the tests commit of S2 is made in a run with Plannotator on
- **THEN** the thread of the run gets no message, and the step of S2 in the checklist of the thread shows as in work

#### Scenario: Between two slices
- **WHEN** a build goes from the finished S1 to the code commit of S2 with no question to the owner
- **THEN** the thread of the run gets no message between the message of the finished S1 and that of the finished S2

### Requirement: A refused summary goes back to a drafter once
The drafter SHALL check its file with `context-send slice S<n> --print` before it reports. When the send command still refuses the summary, the session SHALL start a fresh drafter once, with the lines of the refusal, and after a second refusal SHALL put it to the owner as one question.

#### Scenario: The drafter checks its own file
- **WHEN** the print mode refuses the first draft for 280 words of prose
- **THEN** the drafter shortens the file and runs the print mode again before it reports

#### Scenario: A second refusal
- **WHEN** the send command refuses the summary of the second drafter too
- **THEN** the session sends no summary and puts the refusal to the owner as one question

### Requirement: The build ends with a hand-over of three lines
At the end of a build the session SHALL send one hand-over to the thread of the run, of three lines: what was built, the docs and the tests, and what comes next, with `build-report.md` attached. With Plannotator off the hand-over SHALL go to the chat, after the report.

#### Scenario: A build of four slices ends
- **WHEN** the build report of a build of four slices is committed in a run with Plannotator on
- **THEN** the thread of the run gets one hand-over of three lines with `build-report.md` attached, and no other message for the docs pass or the whole suite
