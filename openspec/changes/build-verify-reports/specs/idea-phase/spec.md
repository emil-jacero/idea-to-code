## ADDED Requirements

### Requirement: A new design points to the summaries of its slices
The write stage SHALL add one line to the `## Slices` section of each `design.md` that it writes, before the first block of a slice: the summary of each slice stands in `slices/S<n>.md` of the change folder after its build. The build SHALL change no block of the design for a summary.

#### Scenario: A design of three slices
- **WHEN** the write stage writes a `design.md` with three slices
- **THEN** its `## Slices` section holds one line that names `slices/S<n>.md` as the place of each summary, before the block of S1

#### Scenario: The build leaves the design as it is
- **WHEN** a slice of a build closes and its summary is written
- **THEN** `design.md` is the file of the plan commit, and `slices/S<n>.md` holds the summary
