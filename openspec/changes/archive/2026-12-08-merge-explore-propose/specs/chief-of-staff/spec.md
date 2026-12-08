## ADDED Requirements

### Requirement: A worker runs the run at run
A worker session SHALL follow the autonomy of its run and hold no rule of its own on which step it starts. Its run SHALL be at `run` unless the owner named another value for it. A worker SHALL run the Idea phase up to the plan gate, and SHALL then build, unless the owner parked the change. The chief of staff SHALL pass the owner's words on a value in the brief of the worker. A worker SHALL NOT pass a gate for the owner.

#### Scenario: The Idea phase ends in a worker
- **WHEN** the grill of the Idea phase ends in a worker session whose run is at `run`
- **THEN** the worker goes on to the write stage with no word of the owner
- **AND** it stops at the plan gate

#### Scenario: A worker after the plan gate
- **WHEN** the plan gate of a worker's run at `run` has its outcome, and the owner did not park the change
- **THEN** the worker starts the build with no word of the owner, and goes on through verify and the result gate to Ship, which marks the draft pull request ready

#### Scenario: A worker whose change is parked
- **WHEN** the owner answers the plan gate of a worker's run with approve and park
- **THEN** the worker starts no build, and the change stays committed on its pushed branch with its draft pull request

#### Scenario: The owner names step to the chief of staff
- **WHEN** the owner asks the chief of staff for a change "step by step"
- **THEN** the brief of the worker holds those words
- **AND** the run file of the worker's run holds `step`

## MODIFIED Requirements

### Requirement: The chief of staff names the kind of each request
For each request, the chief of staff SHALL judge whether it is a run of the flow or plain work, and SHALL name the kind it chose in the first line of its answer. A run of the flow is work that changes the repo through the three step commands. Plain work is a question, a research or any other work with no run. The owner corrects the kind with a reply, and the chief of staff SHALL follow the correction.

#### Scenario: A request to change the repo
- **WHEN** the owner asks for a new behaviour of the repo
- **THEN** the first line of the answer says that this is a run of the flow, and names the run

#### Scenario: A loose research
- **WHEN** the owner asks for a research that changes no file of the repo
- **THEN** the first line of the answer says that this is plain work

## REMOVED Requirements

### Requirement: A worker runs at run
**Reason**: Its scenarios name explore and propose, and a worker now runs the Idea phase and then builds unless the change is parked.
**Migration**: Use "A worker runs the run at run".
