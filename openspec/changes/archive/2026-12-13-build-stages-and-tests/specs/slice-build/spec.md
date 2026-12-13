## ADDED Requirements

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
A decision of `decisions.md` that the owner answered SHALL bind the writers. A writer that cannot keep such an answer SHALL stop and hand it back as an owner decision, and the session SHALL ask the owner. An answer that changes the decision SHALL replace the entry of the ledger, by the owner. A choice of the agent SHALL be a default that a writer may depart from.

#### Scenario: An answer that the code cannot keep
- **WHEN** a code writer finds that it cannot keep an answer of the owner in `decisions.md`
- **THEN** it hands back a question in the form of the grilling skill, and writes no code that departs from the answer

#### Scenario: The briefs say which decisions bind
- **WHEN** the two writer briefs are read
- **THEN** each says that the owner's answers bind and that a choice of the agent is a default

### Requirement: A departure from a choice of the agent is recorded
The report of a writer SHALL hold a section `Departures`: for each choice of the agent that it departed from, the decision in the words of `decisions.md`, the new choice and why. For each departure, the session SHALL run `ledger.py replace` on the entry, with `--phase build` and `--by agent`, SHALL print `decisions.md` again, and the code commit of the slice SHALL carry both files.

#### Scenario: A writer keeps the runner in another file
- **WHEN** the report of a code writer holds a departure from the choice of the agent on the file of a function
- **THEN** the ledger in the change folder holds a new entry that replaces that choice with `phase: build`, `decisions.md` names it under its section of what changed in the build, and the code commit of the slice holds both files

#### Scenario: A report with no departure
- **WHEN** the report of a writer holds no departure
- **THEN** the session writes no entry for a departure, and its section `Departures` says none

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

## MODIFIED Requirements

### Requirement: The test writer gets the tests that a slice may affect
Where the slice block holds a field `May affect`, the brief of the test writer SHALL hold that field with the other fields of the block. The report of the test writer MAY name more tests that the slice may affect, as the requirement on a test that the test writer adds says.

#### Scenario: A slice with the field
- **WHEN** the session starts a test writer for a slice whose block holds a line `May affect:`
- **THEN** the brief holds that line with the Delivers, Seam and Done when of the slice

#### Scenario: A slice without the field
- **WHEN** the session starts a test writer for a slice whose block holds four fields
- **THEN** the brief holds the Delivers, Seam and Done when of the slice, and no line `May affect:`
