# run-autonomy Specification

## Purpose

Defines the autonomy of a run of the flow: how much of a run the session drives by itself, where the value of a run comes from, what stays with the owner at every value, and how verify keeps a clean context.

## Requirements

### Requirement: At chief the chief of staff starts the runs
At `chief`, the chief of staff SHALL start one worker session per run, and the run of each worker SHALL be at `run`. A run that a session other than a worker starts in a repo at `chief` SHALL be at `run` too. In `agy`, and with Plannotator off, `chief` SHALL act as `run`.

#### Scenario: A run in a repo at chief
- **WHEN** the owner starts the Idea phase by hand in a repo whose `i2c.yaml` holds `global.autonomy: chief`
- **THEN** the first answer of the Idea phase names `run` and says that it comes from `chief` in `i2c.yaml`

### Requirement: Where the value of a run comes from
The value of a run SHALL be, in this order: the value that its run file holds, written from the owner's words; else `run`, written into the run file when the owner started the run as a new Inbox thread; else the default of the workspace, `global.autonomy` in the workspace file; else the default of the project, `global.autonomy` in the `i2c.yaml` of the repo; else `step`. In both files `chief` SHALL be read as `run`.

#### Scenario: No value anywhere
- **WHEN** the print command runs for a run with no autonomy in its run file, in a repo whose `i2c.yaml` holds no `global.autonomy` and that has no workspace file
- **THEN** it prints `step` and says that the value is the default of the flow

#### Scenario: The default of the project
- **WHEN** the print command runs for a run with no autonomy in its run file, in a repo whose `i2c.yaml` holds `global.autonomy: run`
- **THEN** it prints `run` and names `i2c.yaml` as the place

#### Scenario: Both places hold a value
- **WHEN** the run file holds `step` from the owner's words and `i2c.yaml` holds `global.autonomy: run`
- **THEN** the print command prints `step` and names the run file and the owner's words as the place

#### Scenario: A run started as a new Inbox thread
- **WHEN** the owner starts a run with a new Inbox thread to a session, in a repo whose `i2c.yaml` holds no `global.autonomy`
- **THEN** the run file holds `run` with the source `thread`, and the print command names the new thread as the place

#### Scenario: A default of chief
- **WHEN** the print command runs for a run with no autonomy in its run file, in a repo whose `i2c.yaml` holds `global.autonomy: chief`
- **THEN** it prints `run` and names `chief` in `i2c.yaml` as the place

#### Scenario: The workspace file states a value
- **WHEN** the print command runs for a run with no autonomy in its run file, the workspace file holds `global.autonomy: run` and the `i2c.yaml` of the repo holds `global.autonomy: step`
- **THEN** it prints `run` and names the workspace file as the place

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
- **WHEN** the owner starts the Idea phase with an idea and the words "go on to the pull request"
- **THEN** the run file holds `run` with the source `owner`
- **AND** the first answer of the Idea phase names `run` and the owner's words

#### Scenario: A later session of the same run
- **WHEN** a second session starts the build of a run whose run file holds `run`
- **THEN** its first answer names `run`, with no word of the owner in that session

#### Scenario: The owner changes the value in a run
- **WHEN** the owner writes "go on step by step" during a build whose autonomy is `run`
- **THEN** the run file holds `step`, and the build ends by naming the verify command

### Requirement: The decisions of the owner stay with the owner
At every autonomy, a decision of the owner SHALL stop the run until the owner has answered: scope, a public contract, a breaking change, a security trade-off or a new dependency. The session SHALL never give an outcome to an owner gate in place of the owner. Before the result gate has its outcome, nothing but the plan commits SHALL be pushed, and the draft pull request SHALL NOT be marked ready. The merge of the pull request SHALL follow the merge rule of the repo.

#### Scenario: A writer hands back a new dependency at run
- **WHEN** a writer of the build hands back the choice of a new dependency in a run whose autonomy is `run`
- **THEN** the session puts that one question to the owner and builds no further slice before the answer

#### Scenario: A criterion of the result gate holds at run
- **WHEN** verify has passed in a run whose autonomy is `run`, in a repo whose result gate is on
- **THEN** the final review of Ship shows the result to the owner, and the session pushes no code of the build and marks no pull request ready for review before the owner's answer

#### Scenario: The merge rule says that the owner merges
- **WHEN** the session has marked the pull request ready for review in a run whose autonomy is `run`, in a repo whose merge rule says that the owner merges
- **THEN** the session merges nothing

### Requirement: At run the owner sees the plan
In a run whose autonomy is `run`, a plan gate that is on SHALL show the plan to the owner also when none of its criteria holds, and its record SHALL name the autonomy as what set the outcome. A plan gate that is off SHALL stay off.

#### Scenario: A plain change at run
- **WHEN** the write stage of the Idea phase has written a change that rests on no assumption and touches no public contract, in a run whose autonomy is `run`, with `gates.plan` on
- **THEN** the plan gate shows the plan to the owner with the question approve and build or approve and park, and the build starts only after the owner's answer, or when the question stays unanswered
- **AND** the record of the plan gate holds the outcome `reviewed` and the source `autonomy`

#### Scenario: The same change at step
- **WHEN** the write stage of the Idea phase has written the same change in a run whose autonomy is `step`, with `gates.plan` on
- **THEN** the plan gate has the outcome `passed`, as today

#### Scenario: The plan gate is off at run
- **WHEN** `gates.plan` is `off` in a run whose autonomy is `run`
- **THEN** the plan gate has the outcome `off`, and the session starts the build

### Requirement: Verify keeps a clean context when a session starts it
On every pass of verify, the session SHALL start fresh sub-agents for every check: one for the mechanical checks and one reader for each reading check. Their briefs SHALL hold the name of the change, the working branch and the pass, and no report, assumption or reasoning of the build. The session SHALL run no check of verify itself, and SHALL show the report that the record tool prints word for word.

#### Scenario: The build ends at run
- **WHEN** a build ends in a run whose autonomy is `run`
- **THEN** the session starts the sub-agents of the first pass, and runs no check of verify itself
- **AND** the session shows the report that the record tool prints to the owner word for word

#### Scenario: A worker starts verify
- **WHEN** the build of a worker's run ends
- **THEN** the worker starts the sub-agents of verify, and runs no check of verify in its own session

#### Scenario: Verify in a session that did not build
- **WHEN** the owner starts verify in a fresh session
- **THEN** that session starts the same sub-agents, and runs no check of verify itself

### Requirement: At step the build starts no verify
At `step`, the build SHALL name the verify command for a fresh session and SHALL start no verify.

#### Scenario: The build ends at step
- **WHEN** a build ends in a run whose autonomy is `step`
- **THEN** the session names the verify command for a fresh session and starts no verify

### Requirement: The three values of the autonomy
The autonomy SHALL be `step`, `run` or `chief`. The value of one run SHALL be `step` or `run`. At `step`, a step command SHALL end by naming the next command, and SHALL start no other step command. At `step`, the Idea phase SHALL end by naming `/idea-to-code:build <change>` and SHALL start no build.

#### Scenario: Idea ends at step
- **WHEN** the Idea phase ends at its plan gate in a run whose autonomy is `step`
- **THEN** the session names `/idea-to-code:build <change>` and starts no build
- **AND** the change waits until the owner starts the build

### Requirement: At run the session walks the run to the ready pull request
At `run`, the session SHALL start the next phase by itself: from the plan gate into the build, unless the owner parked the change, from the build into verify, and after a passed verify into Ship, in the same session. Ship SHALL run its four stages in one go. The run SHALL end when the pull request is marked ready for review. The session SHALL stop at each owner gate that waits for the owner and at each decision of the owner.

#### Scenario: The plan gate ends at run
- **WHEN** the plan gate gets its outcome in a run whose autonomy is `run`, and the owner did not park the change
- **THEN** the session starts the build with no word of the owner

#### Scenario: The build ends at run
- **WHEN** the build ends in a run whose autonomy is `run`
- **THEN** the session starts verify with no word of the owner

#### Scenario: Verify passes at run
- **WHEN** verify has passed in a run whose autonomy is `run`
- **THEN** the session starts Ship in the same session, with no word of the owner
- **AND** after the final review has its outcome, Ship pushes the working branch, waits for the checks of the host, archives the change and marks the draft pull request ready for review, with no word of the owner between them
- **AND** the run ends

### Requirement: The plan gate answer is approve and build or approve and park
At `run`, when the owner looks at the plan gate, the gate SHALL ask one question with two answers: approve and build, or approve and park. An unanswered question SHALL count as approve and build. At every autonomy, approve and park SHALL end the walk: the session starts no build. A plan gate that is off at `run` SHALL start the build.

#### Scenario: The owner answers approve and park at run
- **WHEN** the owner answers the plan gate with approve and park in a run whose autonomy is `run`
- **THEN** the session starts no build and the walk ends
- **AND** the change stays committed on its pushed branch with its draft pull request

#### Scenario: The owner does not answer the question
- **WHEN** the owner approves the plan gate in a run whose autonomy is `run` and does not answer the build-or-park question
- **THEN** the session starts the build

#### Scenario: The owner parks at step
- **WHEN** the owner answers the plan gate with approve and park in a run whose autonomy is `step`
- **THEN** the session starts no build, as it would not at `step` anyway, and the change waits for any session to pick it up

### Requirement: After the plan gate the branch is pushed and a draft pull request is opened
After the plan gate has its outcome (approve, approve with changes, passed, off or skipped), the session SHALL push the change's branch and open a draft pull request, at every autonomy. The pull request SHALL stay a draft until Ship marks it ready for review. After the plan gate of a refine on a part-built change, the session SHALL push nothing and open no second pull request: the draft of the first plan gate stays, the build resumes, and Ship pushes the branch after the result gate.

#### Scenario: The plan gate ends at step
- **WHEN** the plan gate gets its outcome in a run whose autonomy is `step`
- **THEN** the session pushes the branch and opens a draft pull request, and starts no build

#### Scenario: The plan gate is off
- **WHEN** `gates.plan` is `off`
- **THEN** the session pushes the branch and opens a draft pull request after the plan gate has the outcome `off`

#### Scenario: The plan gate of a refine on a part-built change
- **WHEN** the plan gate of a refine has its outcome, and the branch holds a tests commit or a code commit
- **THEN** the session pushes nothing and opens no pull request, and the build resumes
- **AND** the remote branch still holds only the plan commits of the first plan gate

### Requirement: At run a design-flaw stop goes back to Idea by itself
At the autonomy `run`, when the build stops on a design flaw, the session SHALL start the refine of the change by itself, with no word of the owner. The grill of the refine SHALL still put each question to the owner, and the plan gate SHALL still wait for the owner. When the plan gate has its outcome and the owner did not park the change, the session SHALL resume the build by itself. At `step`, the session SHALL name `/idea-to-code:idea <change>` and stop.

#### Scenario: A flaw at run
- **WHEN** the build stops on a design flaw in a run whose autonomy is `run`
- **THEN** the session starts the refine with no word of the owner, and asks the owner about the flaw

#### Scenario: A flaw at step
- **WHEN** the build stops on a design flaw in a run whose autonomy is `step`
- **THEN** the session names `/idea-to-code:idea <change>` and starts nothing

### Requirement: The session keeps the fix round and starts Ship
After the report of a pass, the session SHALL run a fix round when the report holds a finding, up to three rounds in a verify run, and SHALL start new fresh sub-agents for each next pass. A round that a finding of the check `merge` or `host_check` starts, or that a comment of the owner at the final review starts, SHALL be a round of its own, outside the count of three. The session SHALL apply no owner gate in verify: the result gate belongs to the final review of Ship.

#### Scenario: Verify finds a fault
- **WHEN** the report of a pass holds a finding
- **THEN** the session runs a fix round, and new fresh sub-agents run the next pass

#### Scenario: Verify passes and Ship follows
- **WHEN** the report of a pass holds no finding
- **THEN** verify applies no result gate and no sub-agent gives a gate its outcome
- **AND** the session starts Ship at `run`, or names `/idea-to-code:ship <change>` at `step`

#### Scenario: A round of its own
- **WHEN** a red check of the host gives a finding of the check `host_check` at Ship
- **THEN** the change goes back to verify for a fix round of its own, outside the count of three

### Requirement: One run in write work: the write stage, build, verify or Ship
A session SHALL hold at most one run in write work: the write stage of the Idea phase, build, verify or Ship. A grill SHALL write only the run folder, so a session MAY hold more grills beside its write work, and MAY take more threads for reading. A new run in write work SHALL go to another session, which the session names to the owner, or at `chief` to a new worker.

#### Scenario: A grill beside a build
- **WHEN** a session builds one run and the owner starts a second thread to it that asks to grill an idea
- **THEN** the session grills the idea in that thread, and writes only the run folder of that run

#### Scenario: A second run in write work
- **WHEN** a session builds one run and the owner asks it to write a plan for a second change
- **THEN** the session writes no change folder for it, and names the idea command for another session

#### Scenario: A second run beside Ship
- **WHEN** a session runs Ship for one change and the owner asks it to build a second change
- **THEN** the session builds nothing for it, and names the build command for another session

### Requirement: The owner kind scope has a definition
The grilling skill SHALL define the owner kind scope in the sentence that lists the five kinds of decision of the owner: a choice of scope is a need to drop, narrow or defer a task or a specified behaviour of the work. A choice that drops, narrows or defers none SHALL be no choice of scope.

#### Scenario: A choice that narrows a behaviour
- **WHEN** a session in a build finds that a specified behaviour can only be delivered for one of its two inputs
- **THEN** it stops and puts the choice to the owner as a choice of scope

#### Scenario: A choice that narrows nothing
- **WHEN** a session picks the file that holds a new helper, and every task and every specified behaviour is delivered in full
- **THEN** it does not stop for the owner on the ground of scope
