## ADDED Requirements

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

## MODIFIED Requirements

### Requirement: The progress of the build
When a slice closes, the session SHALL send the message of the finished slice with `context-send slice S<n>`, after the drafter has written its summary. The message SHALL carry a progress line in the form `S<n> of <total> done · <done>/<all> tasks`, with the counts of the ticked boxes of the task file.

#### Scenario: The second of four slices closes
- **WHEN** the code commit of S2 of a change with four slices and sixteen tasks is made, and seven tasks are done
- **THEN** the message of the closed slice holds `S2 of 4 done · 7/16 tasks`
