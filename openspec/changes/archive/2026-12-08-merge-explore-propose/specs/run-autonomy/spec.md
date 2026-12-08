## ADDED Requirements

### Requirement: The three values of the autonomy
The autonomy SHALL be `step`, `run` or `chief`. The value of one run SHALL be `step` or `run`. At `step`, a step command SHALL end by naming the next command, and SHALL start no other step command. At `step`, the Idea phase SHALL end by naming `/idea-to-code:build <change>` and SHALL start no build.

#### Scenario: Idea ends at step
- **WHEN** the Idea phase ends at its plan gate in a run whose autonomy is `step`
- **THEN** the session names `/idea-to-code:build <change>` and starts no build
- **AND** the change waits until the owner starts the build

### Requirement: At run the session walks the run to the ready pull request
At `run`, the session SHALL start the next phase by itself: from the plan gate into the build, unless the owner parked the change, from the build into verify, and after verify has passed and the result gate has its outcome, into Ship: the archive, the push and the mark of the draft as ready for review. The run SHALL end when the pull request is marked ready for review. The session SHALL stop at each owner gate that waits for the owner and at each decision of the owner.

#### Scenario: The plan gate ends at run
- **WHEN** the plan gate gets its outcome in a run whose autonomy is `run`, and the owner did not park the change
- **THEN** the session starts the build with no word of the owner

#### Scenario: The build ends at run
- **WHEN** the build ends in a run whose autonomy is `run`
- **THEN** the session starts verify with no word of the owner

#### Scenario: Verify passes at run
- **WHEN** verify has passed and the result gate has its outcome in a run whose autonomy is `run`
- **THEN** the session archives the change, pushes the working branch and marks the draft pull request ready for review, with no word of the owner between them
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
After the plan gate has its outcome (approve, approve with changes, passed, off or skipped), the session SHALL push the change's branch and open a draft pull request, at every autonomy. The pull request SHALL stay a draft until Ship marks it ready for review.

#### Scenario: The plan gate ends at step
- **WHEN** the plan gate gets its outcome in a run whose autonomy is `step`
- **THEN** the session pushes the branch and opens a draft pull request, and starts no build

#### Scenario: The plan gate is off
- **WHEN** `gates.plan` is `off`
- **THEN** the session pushes the branch and opens a draft pull request after the plan gate has the outcome `off`

### Requirement: One run in write work: the write stage, build or verify
A session SHALL hold at most one run in write work: the write stage of the Idea phase, build or verify. A grill SHALL write only the run folder, so a session MAY hold more grills beside its write work, and MAY take more threads for reading. A new run in write work SHALL go to another session, which the session names to the owner, or at `chief` to a new worker.

#### Scenario: A grill beside a build
- **WHEN** a session builds one run and the owner starts a second thread to it that asks to grill an idea
- **THEN** the session grills the idea in that thread, and writes only the run folder of that run

#### Scenario: A second run in write work
- **WHEN** a session builds one run and the owner asks it to write a plan for a second change
- **THEN** the session writes no change folder for it, and names the idea command for another session

## MODIFIED Requirements

### Requirement: At chief the chief of staff starts the runs
At `chief`, the chief of staff SHALL start one worker session per run, and the run of each worker SHALL be at `run`. A run that a session other than a worker starts in a repo at `chief` SHALL be at `run` too. In `agy`, and with Plannotator off, `chief` SHALL act as `run`.

#### Scenario: A run in a repo at chief
- **WHEN** the owner starts the Idea phase by hand in a repo whose `i2c.yaml` holds `agents.autonomy: chief`
- **THEN** the first answer of the Idea phase names `run` and says that it comes from `chief` in `i2c.yaml`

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
- **WHEN** verify needed a fix round in a run whose autonomy is `run`
- **THEN** the session shows the result to the owner at the result gate, and pushes no code of the build and marks the pull request ready for review before the owner's answer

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

## REMOVED Requirements

### Requirement: The autonomy has three values
**Reason**: Its scenario names explore and propose, which are now one Idea phase.
**Migration**: Use "The three values of the autonomy".

### Requirement: At run the session goes on to the open pull request
**Reason**: Explore no longer starts propose, and the pull request is a draft from the plan gate on; the run ends when Ship marks it ready.
**Migration**: Use "At run the session walks the run to the ready pull request".

### Requirement: One run in write work per session
**Reason**: Propose is no longer a step; its work is the write stage of the Idea phase, and the scenarios name explore and propose.
**Migration**: Use "One run in write work: the write stage, build or verify".
