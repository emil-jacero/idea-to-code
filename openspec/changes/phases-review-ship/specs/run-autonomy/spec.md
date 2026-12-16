## MODIFIED Requirements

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

## ADDED Requirements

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

## REMOVED Requirements

### Requirement: The session keeps the fix round and the result gate
**Reason**: The result gate leaves verify and becomes the first stage of Ship, so the session no longer applies it at the end of verify.
**Migration**: Use the requirement "The session keeps the fix round and starts Ship".

### Requirement: One run in write work: the write stage, build or verify
**Reason**: Ship also holds write work: the push, the archive and the merge round.
**Migration**: Use the requirement "One run in write work: the write stage, build, verify or Ship".
