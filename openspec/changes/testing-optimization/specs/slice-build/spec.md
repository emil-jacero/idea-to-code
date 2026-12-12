## ADDED Requirements

### Requirement: A slice of text only is built with no tests commit
A slice SHALL count as text-only when every row that its `Seam` line names says `Not proven by a test` in the seam map. The build SHALL build it by the path of a repo without specs: one fresh code writer, the check command, no test writer, no tests commit and no `Tests-For` trailer. It SHALL close with its code commit, and verify's reader SHALL check its text against the spec. Any other slice SHALL be built tests first.

#### Scenario: A slice that names only rows no test proves
- **WHEN** the build starts a slice whose `Seam` line names one row, and the seam map says `Not proven by a test` in that row
- **THEN** one code writer builds the slice, the check command runs, and the branch holds no tests commit for the slice
- **AND** the code commit of the slice has no `Tests-For` trailer

#### Scenario: A slice that names a row that a test proves
- **WHEN** the build starts a slice whose `Seam` line names `The tree check` and a row that says `Not proven by a test`
- **THEN** a test writer writes the tests first, and the slice has a tests commit with the `Tests-For` trailer

#### Scenario: A repo with a seam map and a text-only slice
- **WHEN** a slice is text-only in a repo whose schema has a `specs` artifact
- **THEN** the build skips the test steps for that slice only, and builds the other slices tests first
