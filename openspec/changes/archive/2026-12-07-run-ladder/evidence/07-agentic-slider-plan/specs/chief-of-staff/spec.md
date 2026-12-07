# Spec Delta

## ADDED Requirements

### Requirement: A worker follows the autonomy of its run
A worker session that runs the flow SHALL start the next step command as the autonomy of its run says, like every other session, and SHALL hold no rule of its own on which step it starts. When the owner named an autonomy for a piece of work, the chief of staff SHALL pass that value on to the worker in the owner's words. A worker SHALL NOT pass a gate for the owner.

#### Scenario: Explore ends in a worker at gate
- **WHEN** explore ends in a worker session whose run has the autonomy `gate`
- **THEN** the worker starts propose with no word of the owner
- **AND** it stops at the plan gate

#### Scenario: Explore ends in a worker at step
- **WHEN** explore ends in a worker session whose run has the autonomy `step`
- **THEN** the worker names the propose command in its thread and starts no propose

#### Scenario: The owner names plan to the chief of staff
- **WHEN** the owner asks the chief of staff for a change "at plan autonomy"
- **THEN** the brief of the worker holds those words
- **AND** the run file of the worker's run holds `plan`

## REMOVED Requirements

### Requirement: A worker goes on to the next owner gate
**Reason**: Who starts the next step is now one rule for every session, the autonomy of the run. A second rule for worker sessions could disagree with it.
**Migration**: A repo whose workers shall go on to the next owner gate sets `agents.autonomy: gate` in its `i2c.yaml`. The requirement "A worker follows the autonomy of its run" holds the rest.
