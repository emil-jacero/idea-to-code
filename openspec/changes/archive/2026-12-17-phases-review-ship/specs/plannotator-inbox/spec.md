## MODIFIED Requirements

### Requirement: One skill holds the rules of Plannotator
The plugin SHALL hold one skill, `inbox`, that holds every rule of the flow on Plannotator. Every other skill that asks the owner, applies a gate or reports to the owner SHALL point at it and SHALL hold no rule of its own on Plannotator. The skill SHALL repeat only the forms that the flow fixes (the question block, the gate, the card of a run and the hand-over), and SHALL name Plannotator's own guide, `plannotator inbox --help`, for the rest.

#### Scenario: A skill that asks the owner
- **WHEN** the skill texts of the grilling skill, the owner gate, the worker and the four step commands are read
- **THEN** each names the `inbox` skill where it asks, gates or reports, and none holds a rule on Plannotator beside that pointer

### Requirement: The owner gates are guided reviews with a verdict
With Plannotator on, the plan gate SHALL be a guided review with a verdict of the plan commit, and the result gate one of the diff of the working branch from its base, which Ship applies. At `run`, the guided review of the plan gate SHALL carry the question approve and build or approve and park. The session SHALL write the plan gate's guide; a fresh sub-agent SHALL write the result gate's. While a gate waits, the card of the run SHALL stand in In review with a "You:" line that names the gate.

#### Scenario: The plan gate in the Inbox
- **WHEN** the plan gate shows the plan to the owner with Plannotator on
- **THEN** the thread of the run holds a guided review of the change folder that asks for a verdict
- **AND** the card of the run stands in In review with a "You:" line that names the plan gate

#### Scenario: The result gate in the Inbox
- **WHEN** the stage Final review of Ship shows the result to the owner with Plannotator on
- **THEN** a fresh sub-agent sends a guided review of the diff of the working branch, and the session applies the verdict

#### Scenario: The gate in the chat
- **WHEN** the plan gate shows the plan in a repo with `global.plannotator: off`
- **THEN** the session shows the summary of the gate and asks its one question in the chat

#### Scenario: The plan gate at run carries the build-or-park question
- **WHEN** the plan gate shows the plan in a run whose autonomy is `run`, with Plannotator on
- **THEN** its guided review asks one question with the answers approve and build, and approve and park

#### Scenario: The result gate waits at Ship
- **WHEN** the stage Final review of Ship waits for the owner with Plannotator on
- **THEN** the card of the run stands in In review with a "You:" line that names the result gate
