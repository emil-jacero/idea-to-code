# Spec Delta

## ADDED Requirements

### Requirement: The autonomy gates the chief of staff
The chief of staff skill SHALL read `agents.autonomy` of `i2c.yaml` before any other act. When the value is not `chief`, or the repo has no `i2c.yaml`, it SHALL start no worker session, and SHALL answer with one line that names `agents.autonomy` and `/idea-to-code:setup`. When the value is `chief` and Plannotator is off, it SHALL start no worker session, and SHALL answer with one line that says that `chief` acts as `run` while Plannotator is off.

#### Scenario: The autonomy is not chief
- **WHEN** a session loads the chief of staff skill in a repo with `agents.autonomy: run`
- **THEN** it starts no worker session
- **AND** its answer names `agents.autonomy` and `/idea-to-code:setup`

#### Scenario: Plannotator is off for the chief
- **WHEN** a session loads the chief of staff skill in a repo with `agents.autonomy: chief` and `parts.plannotator: off`
- **THEN** it starts no worker session, and its answer says that `chief` acts as `run` while Plannotator is off

### Requirement: A worker runs at run
A worker session that runs the flow SHALL follow the autonomy of its run, like every other session, and SHALL hold no rule of its own on which step it starts. Its run SHALL be at `run` unless the owner named another value for it. When the owner named a value for a piece of work, the chief of staff SHALL pass the owner's words on in the brief of the worker. A worker SHALL NOT pass a gate for the owner.

#### Scenario: Explore ends in a worker
- **WHEN** explore ends in a worker session whose run is at `run`
- **THEN** the worker starts propose with no word of the owner
- **AND** it stops at the plan gate

#### Scenario: A worker after the plan gate
- **WHEN** the plan gate of a worker's run at `run` has its outcome
- **THEN** the worker starts the build with no word of the owner, and goes on through verify and the result gate to the open pull request

#### Scenario: The owner names step to the chief of staff
- **WHEN** the owner asks the chief of staff for a change "step by step"
- **THEN** the brief of the worker holds those words
- **AND** the run file of the worker's run holds `step`

## REMOVED Requirements

### Requirement: The switch gates the chief of staff
**Reason**: The switch `parts.chief_of_staff` is removed. The value `chief` of `agents.autonomy` turns the chief of staff on.
**Migration**: The requirement "The autonomy gates the chief of staff" holds the same gate on the new key. Setup turns `parts.chief_of_staff: on` into `agents.autonomy: chief`.

### Requirement: A worker goes on to the next owner gate
**Reason**: How far a session goes is now one rule for every session, the autonomy of the run, and a worker's run is at `run`. A second rule for worker sessions could disagree with it, and it stopped a worker after verify.
**Migration**: The requirement "A worker runs at run" holds the rule for a worker. The scenario "A session that is no worker" is held by the scenario "Explore ends at step" of the run autonomy.
