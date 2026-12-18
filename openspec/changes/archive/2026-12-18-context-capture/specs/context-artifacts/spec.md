## ADDED Requirements

### Requirement: The stamp keeps to a budget
`context-artifacts stamp` SHALL take `--budget <seconds>`. With it, the stamp SHALL check the time left before each `gh` call and start no call past the budget. A mention it did not reach SHALL stay pending, for the next stamp. Without `--budget`, the stamp SHALL have no limit, as before.

#### Scenario: The stamp stops at its budget
- **WHEN** `context-artifacts stamp --budget 5` runs on a run with three pending pull request mentions and a stub `gh` that takes 2 seconds per call
- **THEN** it exits 0 within 7 seconds, the mentions it reached have a later artifact record with their state, and the rest stay pending
