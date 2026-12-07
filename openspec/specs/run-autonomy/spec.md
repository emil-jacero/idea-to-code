# run-autonomy Specification

## Purpose

Defines the autonomy of a run of the flow: how much of a run the session drives by itself, where the value of a run comes from, what stays with the owner at every value, and how verify keeps a clean context.

## Requirements

### Requirement: The autonomy has three values
The autonomy SHALL be `step`, `run` or `chief`. The value of one run SHALL be `step` or `run`. At `step`, a step command SHALL end by naming the next command, and SHALL start no other step command.

#### Scenario: Explore ends at step
- **WHEN** explore ends in a run whose autonomy is `step`
- **THEN** the session names the propose command and starts no propose

### Requirement: At run the session goes on to the open pull request
At `run`, when a step command ends, the session SHALL start the next step command by itself: from explore into propose, from the plan gate into the build, from the build into verify, and after verify has passed and the result gate has its outcome, through the archive of the change, the push of the working branch and the open pull request. It SHALL stop at each owner gate that waits for the owner and at each decision of the owner.

#### Scenario: Explore ends at run
- **WHEN** explore ends in a run whose autonomy is `run`
- **THEN** the session starts propose with no word of the owner
- **AND** it stops at the plan gate when the gate waits for the owner

#### Scenario: The plan gate ends at run
- **WHEN** the plan gate gets its outcome in a run whose autonomy is `run`
- **THEN** the session starts the build with no word of the owner

#### Scenario: Verify passes at run
- **WHEN** verify has passed and the result gate has its outcome in a run whose autonomy is `run`
- **THEN** the session archives the change, pushes the working branch and opens the pull request, with no word of the owner between them

### Requirement: At chief the chief of staff starts the runs
At `chief`, the chief of staff SHALL start one worker session per run, and the run of each worker SHALL be at `run`. A run that a session other than a worker starts in a repo at `chief` SHALL be at `run` too. In `agy`, and with Plannotator off, `chief` SHALL act as `run`.

#### Scenario: A run in a repo at chief
- **WHEN** the owner starts explore by hand in a repo whose `i2c.yaml` holds `agents.autonomy: chief`
- **THEN** the first answer of explore names `run` and says that it comes from `chief` in `i2c.yaml`

### Requirement: Where the value of a run comes from
The value of a run SHALL be, in this order: the value that its run file holds, written from the owner's words; else `run`, written into the run file when the owner started the run as a new Inbox thread; else the default of the project, `agents.autonomy` in `i2c.yaml`, with `chief` read as `run`; else `step`.

#### Scenario: No value anywhere
- **WHEN** the print command runs for a run with no autonomy in its run file, in a repo whose `i2c.yaml` holds no `agents` block
- **THEN** it prints `step` and says that the value is the default of the flow

#### Scenario: The default of the project
- **WHEN** the print command runs for a run with no autonomy in its run file, in a repo whose `i2c.yaml` holds `agents.autonomy: run`
- **THEN** it prints `run` and names `i2c.yaml` as the place

#### Scenario: Both places hold a value
- **WHEN** the run file holds `step` from the owner's words and `i2c.yaml` holds `agents.autonomy: run`
- **THEN** the print command prints `step` and names the run file and the owner's words as the place

#### Scenario: A run started as a new Inbox thread
- **WHEN** the owner starts a run with a new Inbox thread to a session, in a repo whose `i2c.yaml` holds no `agents` block
- **THEN** the run file holds `run` with the source `thread`, and the print command names the new thread as the place

#### Scenario: A default of chief
- **WHEN** the print command runs for a run with no autonomy in its run file, in a repo whose `i2c.yaml` holds `agents.autonomy: chief`
- **THEN** it prints `run` and names `chief` in `i2c.yaml` as the place

### Requirement: The ledger tool writes and prints the value of a run
The ledger tool SHALL hold one command that writes the value of a run and its source, `owner` or `thread`, into its run file, and one command that prints the value that holds for a run together with the place it came from. The write command SHALL accept only `step` and `run`, SHALL refuse any other value, and the run file SHALL then stay as it was.

#### Scenario: A value that is none of the values
- **WHEN** the write command gets the value `chief`
- **THEN** it exits 1, names `step` and `run`, and the run file is not changed

#### Scenario: The value is changed
- **WHEN** the write command sets `step` on a run whose run file holds `run`
- **THEN** the run file holds `step`, and every event of the run file is unchanged

### Requirement: Each step command names the value of its run
When the owner names a value for a run in words, at the start of a step command or later, the session SHALL write that value into the run file before its next act. Each step command SHALL name, in its first answer, the autonomy that holds for the run and the place it came from.

#### Scenario: The owner names a value at the start
- **WHEN** the owner starts explore with an idea and the words "go on to the pull request"
- **THEN** the run file holds `run` with the source `owner`
- **AND** the first answer of explore names `run` and the owner's words

#### Scenario: A later session of the same run
- **WHEN** a second session starts the build of a run whose run file holds `run`
- **THEN** its first answer names `run`, with no word of the owner in that session

#### Scenario: The owner changes the value in a run
- **WHEN** the owner writes "go on step by step" during a build whose autonomy is `run`
- **THEN** the run file holds `step`, and the build ends by naming the verify command

### Requirement: One run in write work per session
A session SHALL hold at most one run in write work: propose, build or verify. It MAY take more threads for explore and for reading. A new run in write work SHALL go to another session, which the session names to the owner, or at `chief` to a new worker.

#### Scenario: An explore beside a build
- **WHEN** a session builds one run and the owner starts a second thread to it that asks to explore an idea
- **THEN** the session explores the idea in that thread, and writes no file of the repo for it

#### Scenario: A second run in write work
- **WHEN** a session builds one run and the owner asks it to propose a second change
- **THEN** the session writes no change folder for it, and names the propose command for another session

### Requirement: The decisions of the owner stay with the owner
At every autonomy, a decision of the owner SHALL stop the run until the owner has answered: a choice of scope, a public contract, a breaking change, a security trade-off or a new dependency. The session SHALL never give an outcome to an owner gate in place of the owner. Nothing SHALL be pushed before the result gate has its outcome. The merge of the pull request SHALL follow the merge rule of the repo.

#### Scenario: A writer hands back a new dependency at run
- **WHEN** a writer of the build hands back the choice of a new dependency in a run whose autonomy is `run`
- **THEN** the session puts that one question to the owner and builds no further slice before the answer

#### Scenario: A criterion of the result gate holds at run
- **WHEN** verify needed a fix round in a run whose autonomy is `run`
- **THEN** the session shows the result to the owner at the result gate, and pushes nothing before the owner's answer

#### Scenario: The merge rule says that the owner merges
- **WHEN** the session has opened the pull request in a run whose autonomy is `run`, in a repo whose merge rule says that the owner merges
- **THEN** the session merges nothing

### Requirement: At run the owner sees the plan
In a run whose autonomy is `run`, a plan gate that is on SHALL show the plan to the owner also when none of its criteria holds, and its record SHALL name the autonomy as what set the outcome. A plan gate that is off SHALL stay off.

#### Scenario: A plain change at run
- **WHEN** propose has written a change that rests on no assumption and touches no public contract, in a run whose autonomy is `run`, with `gates.plan` on
- **THEN** the plan gate shows the plan to the owner, and the build starts only after the owner's answer
- **AND** the record of the plan gate holds the outcome `reviewed` and the source `autonomy`

#### Scenario: The same change at step
- **WHEN** propose has written the same change in a run whose autonomy is `step`, with `gates.plan` on
- **THEN** the plan gate has the outcome `passed`, as today

#### Scenario: The plan gate is off at run
- **WHEN** `gates.plan` is `off` in a run whose autonomy is `run`
- **THEN** the plan gate has the outcome `off`, and the session starts the build

### Requirement: Verify keeps a clean context when a session starts it
When a session or a worker that built a change starts verify by itself, a fresh sub-agent SHALL run every check of verify and SHALL write the verify report. Its brief SHALL hold the name of the change, the working branch and the verify command, and no report, assumption or reasoning of the build. The session SHALL run no check of verify itself and SHALL change no word of the report.

#### Scenario: The build ends at run
- **WHEN** a build ends in a run whose autonomy is `run`
- **THEN** a fresh sub-agent runs the checks of verify and writes the report
- **AND** the session shows that report to the owner word for word

#### Scenario: A worker starts verify
- **WHEN** the build of a worker's run ends
- **THEN** a fresh sub-agent runs the checks of verify, and the worker runs none of them in its own session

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
