# Spec Delta

## Purpose

Defines the autonomy of a run of the flow: how much of a run the session moves through by itself, where that value comes from, and what stays with the owner at every value.

## ADDED Requirements

### Requirement: A run has one of three autonomy values
The autonomy of a run SHALL be `step`, `gate` or `plan`. At `step`, a step command SHALL end by naming the next command, and SHALL start no other step command.

#### Scenario: Explore ends at step
- **WHEN** explore ends in a run whose autonomy is `step`
- **THEN** the session names the propose command and starts no propose

### Requirement: At gate the session goes on to the next owner gate
At `gate`, the session SHALL start the next step command by itself up to the next owner gate: from explore into propose up to the plan gate, and from build into verify up to the result gate. After a gate has its outcome, the session SHALL name what follows and SHALL start nothing.

#### Scenario: Explore ends at gate
- **WHEN** explore ends in a run whose autonomy is `gate`
- **THEN** the session starts propose with no word of the owner
- **AND** after the plan gate has its outcome it names the build command and starts no build

#### Scenario: Verify passes at gate
- **WHEN** verify has passed and the result gate has its outcome in a run whose autonomy is `gate`
- **THEN** the session names the archive and the pull request, and pushes nothing

### Requirement: At plan the session goes on to the open pull request
At `plan`, the session SHALL start the next step command by itself as it does at `gate`. After the plan gate has its outcome, it SHALL also go on by itself through the build, verify, the archive of the change, the push of the working branch and the open pull request.

#### Scenario: The plan gate ends at plan
- **WHEN** the plan gate gets its outcome in a run whose autonomy is `plan`
- **THEN** the session starts the build with no word of the owner

#### Scenario: Verify passes at plan
- **WHEN** verify has passed and the result gate has its outcome in a run whose autonomy is `plan`
- **THEN** the session archives the change, pushes the working branch and opens the pull request, with no word of the owner between them

### Requirement: The run file wins over the default of the project
The autonomy of a run SHALL be the value that its run file holds. When the run file holds none, it SHALL be the default of the project, `agents.autonomy` in `i2c.yaml`. When neither holds a value, it SHALL be `step`. The ledger tool SHALL hold one command that writes the autonomy of a run into its run file, and one command that prints the autonomy that holds for a run together with the place it came from. A value that is none of the three SHALL be refused, and the run file SHALL stay as it was.

#### Scenario: No value anywhere
- **WHEN** the print command runs for a run with no autonomy in its run file, in a repo whose `i2c.yaml` holds no `agents` block
- **THEN** it prints `step` and says that the value is the default of the flow

#### Scenario: The default of the project
- **WHEN** the print command runs for a run with no autonomy in its run file, in a repo whose `i2c.yaml` holds `agents.autonomy: gate`
- **THEN** it prints `gate` and names `i2c.yaml` as the place

#### Scenario: Both places hold a value
- **WHEN** the run file holds `plan` and `i2c.yaml` holds `agents.autonomy: gate`
- **THEN** the print command prints `plan` and names the run file as the place

#### Scenario: A value that is none of the three
- **WHEN** the write command gets the value `full`
- **THEN** it exits 1, names the three values, and the run file is not changed

#### Scenario: The value is changed
- **WHEN** the write command sets `step` on a run whose run file holds `plan`
- **THEN** the run file holds `step`, and every event of the run file is unchanged

### Requirement: The owner sets the autonomy of a run in words
When the owner names an autonomy for a run in words, at the start of a step command or later, the session SHALL write that value into the run file before its next act. Each step command SHALL name, in its first answer, the autonomy that holds for the run and the place it came from.

#### Scenario: The owner names a value at the start
- **WHEN** the owner starts explore with an idea and the words "at plan autonomy"
- **THEN** the run file holds `plan`
- **AND** the first answer of explore names `plan` and the run file

#### Scenario: A later session of the same run
- **WHEN** a second session starts the build of a run whose run file holds `plan`
- **THEN** its first answer names `plan`, with no word of the owner in that session

#### Scenario: The owner changes the value in a run
- **WHEN** the owner writes "go on step by step" during a build whose autonomy is `plan`
- **THEN** the run file holds `step`, and the build ends by naming the verify command

### Requirement: The decisions of the owner stay with the owner
At every autonomy, a decision of the owner SHALL stop the run until the owner has answered: a choice of scope, a public contract, a breaking change, a security trade-off or a new dependency. The session SHALL never give an outcome to an owner gate in place of the owner. Nothing SHALL be pushed before the result gate has its outcome. The merge of the pull request SHALL follow the merge rule of the repo.

#### Scenario: A writer hands back a new dependency at plan
- **WHEN** a writer of the build hands back the choice of a new dependency in a run whose autonomy is `plan`
- **THEN** the session puts that one question to the owner and builds no further slice before the answer

#### Scenario: A criterion of the result gate holds at plan
- **WHEN** verify needed a fix round in a run whose autonomy is `plan`
- **THEN** the session shows the result to the owner at the result gate, and pushes nothing before the owner's answer

#### Scenario: The merge rule says that the owner merges
- **WHEN** the session has opened the pull request in a run whose autonomy is `plan`, in a repo whose merge rule says that the owner merges
- **THEN** the session merges nothing

### Requirement: At plan the owner sees the plan
In a run whose autonomy is `plan`, a plan gate that is on SHALL show the plan to the owner also when none of its criteria holds, and its record SHALL name the autonomy as what set the outcome. A plan gate that is off SHALL stay off.

#### Scenario: A plain change at plan
- **WHEN** propose has written a change that rests on no assumption and touches no public contract, in a run whose autonomy is `plan`, with `gates.plan` on
- **THEN** the plan gate shows the plan to the owner, and the build starts only after the owner's answer
- **AND** the record of the plan gate holds the outcome `reviewed`

#### Scenario: The same change at gate
- **WHEN** propose has written the same change in a run whose autonomy is `gate`, with `gates.plan` on
- **THEN** the plan gate has the outcome `passed`, as today

#### Scenario: The plan gate is off
- **WHEN** `gates.plan` is `off` in a run whose autonomy is `plan`
- **THEN** the plan gate has the outcome `off`, and the session starts the build

### Requirement: Verify keeps a clean context when the session starts it
When the session that built a change starts verify by itself, a fresh sub-agent SHALL run every check of verify and SHALL write the verify report. Its brief SHALL hold the name of the change, the working branch and the verify command, and no report, assumption or reasoning of the build session. The session SHALL run no check of verify itself and SHALL change no word of the report.

#### Scenario: The build ends at gate
- **WHEN** a build ends in a run whose autonomy is `gate`
- **THEN** a fresh sub-agent runs the checks of verify and writes the report
- **AND** the session shows that report to the owner word for word

#### Scenario: Verify in a session that did not build
- **WHEN** the owner starts verify in a fresh session
- **THEN** that session runs the checks of verify itself, as today

### Requirement: The session keeps the fix round and the result gate
After the report of the sub-agent that ran verify, the session SHALL run the fix round, SHALL start a new fresh sub-agent for the second pass of verify, and SHALL apply the result gate itself.

#### Scenario: Verify finds a fault
- **WHEN** the report of that sub-agent holds a finding
- **THEN** the session runs the fix round, and a new fresh sub-agent runs the second pass

#### Scenario: Verify passes
- **WHEN** the report of that sub-agent holds no finding
- **THEN** the session applies the result gate, and no sub-agent gives the gate its outcome

### Requirement: At step the build starts no verify
At `step`, the build SHALL name the verify command for a fresh session and SHALL start no verify.

#### Scenario: The build ends at step
- **WHEN** a build ends in a run whose autonomy is `step`
- **THEN** the session names the verify command for a fresh session and starts no verify

### Requirement: A session that goes on by itself writes to the owner only at a stop and at the end
At `gate` and at `plan`, the session SHALL write to the owner when the run waits for the owner, at an owner gate or with a question, and when the run ends or stops. It SHALL send no message for a step or a slice that ended.

#### Scenario: A run with no stop at plan
- **WHEN** a run at `plan` goes from the approved plan to the open pull request with no question and a result gate that passed
- **THEN** the owner gets one message after the plan gate: the one at the end, with the pull request

### Requirement: The messages go to the Inbox where the session has it
Where the review tool of the project is Plannotator and the session has its Inbox, the messages of a session that goes on by itself SHALL go into the Inbox thread of the run, and the session SHALL keep the checklist of that thread and the Board card of the run up to date. In every other session they SHALL be messages in the chat.

#### Scenario: Progress with no message
- **WHEN** a slice of the build ends in a run at `plan` whose session has the Inbox
- **THEN** the checklist of the thread shows the progress, and no message is sent

#### Scenario: A session with no Inbox
- **WHEN** a run at `gate` reaches the plan gate in a repo whose review tool is `none`
- **THEN** the session writes to the owner in the chat, and sends no Inbox message
