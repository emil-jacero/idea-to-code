## ADDED Requirements

### Requirement: A slice of text only is built with no tests commit
A slice SHALL count as text-only when every row that its `Seam` line names says `Not proven by a test` in the seam map. The build SHALL build it by the path of a repo without specs: one fresh code writer, the check command, no test writer, no tests commit and no `Tests-For` trailer. It SHALL close with its one commit, which carries the trailer `Text-Only: S<n>`, where `S<n>` names the slice, and verify's reader SHALL check its text against the spec. Any other slice SHALL be built tests first.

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

#### Scenario: The commit of a text-only slice carries the Text-Only trailer
- **WHEN** the build closes a text-only slice S4
- **THEN** the one commit of the slice carries the trailer `Text-Only: S4` and no `Tests-For` trailer

### Requirement: The test lock accepts the commit of a text-only slice
The test lock at verify SHALL accept a commit with a `Text-Only: S<n>` trailer as it accepts a tests commit, so that such a commit may add, change or delete test files. A commit with neither a `Tests-For` nor a `Text-Only` trailer SHALL stay under the lock.

#### Scenario: The test lock accepts a commit with the Text-Only trailer
- **GIVEN** a branch with a commit that carries `Text-Only: S4` and deletes test files
- **WHEN** the test lock runs at verify
- **THEN** it reports no offence for that commit

#### Scenario: The test lock still reports a commit with neither trailer
- **GIVEN** a branch with a commit that carries no `Tests-For` trailer and no `Text-Only` trailer and deletes test files
- **WHEN** the test lock runs at verify
- **THEN** it reports an offence for that commit
