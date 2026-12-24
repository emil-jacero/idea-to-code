## ADDED Requirements

### Requirement: Each gate sends its documents before the review
At the plan gate, one message before the review SHALL attach the proposal, the design, the decisions, the tasks and each spec file of the change, and the link of a spec file SHALL name its capability. At the final review, one message before the docs review SHALL attach each document that the docs review shows.

#### Scenario: The files of a plan with two specs
- **WHEN** the plan gate shows a plan whose specs stand in the folders `upload` and `storage`
- **THEN** the message before the review attaches the proposal, the design, the decisions, the tasks and both spec files, and the links of the spec files read `upload` and `storage`, not `spec.md` twice

#### Scenario: The documents of the docs review
- **WHEN** the final review of a change holds a docs review that shows `docs/reference/ship.md`
- **THEN** the message before the docs review attaches `docs/reference/ship.md` with a labelled link
