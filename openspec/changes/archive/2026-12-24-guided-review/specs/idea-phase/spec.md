## ADDED Requirements

### Requirement: The plan gate's guided review shows its chapters in a fixed order
The guided review of the plan gate SHALL follow the form of a guided review. Its chapters SHALL stand in this order: the proposal and the design, the proposal first; one chapter per folder under `specs/`, in the order of the first slice that delivers a scenario of it, its text naming the slice of each requirement; the decisions, with each file that a capture of the Idea phase wrote; the tasks and the evidence last.

#### Scenario: A plan with three spec folders
- **WHEN** the plan gate shows a change whose specs stand in the folders `upload`, `storage` and `audit`, and slice S1 delivers a scenario of `storage`, S2 one of `upload` and S3 one of `audit`
- **THEN** the chapters are the proposal and design, then `storage`, `upload` and `audit` in that order, then the decisions, then the tasks and the evidence

#### Scenario: A requirement named by its slice
- **WHEN** the chapter of the spec folder `upload` holds two requirements, one delivered by S2 and one by S4
- **THEN** the chapter text names S2 for the first requirement and S4 for the second

### Requirement: Neighbouring specs share a chapter at the plan gate
When the guided review of the plan gate would need more than ten chapters, neighbouring spec folders SHALL share a chapter, so that the guide holds at most ten.

#### Scenario: Too many spec folders
- **WHEN** a plan has nine spec folders, so the chapters would number twelve
- **THEN** neighbouring spec folders share a chapter until the guide holds ten chapters
