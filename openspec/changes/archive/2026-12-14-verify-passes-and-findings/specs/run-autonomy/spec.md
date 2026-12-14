## MODIFIED Requirements

### Requirement: Verify keeps a clean context when a session starts it
On every pass of verify, the session SHALL start fresh sub-agents for every check: one for the mechanical checks and one reader for each reading check. Their briefs SHALL hold the name of the change, the working branch and the pass, and no report, assumption or reasoning of the build. The session SHALL run no check of verify itself, and SHALL show the report that the record tool prints word for word.

#### Scenario: The build ends at run
- **WHEN** a build ends in a run whose autonomy is `run`
- **THEN** the session starts the sub-agents of the first pass, and runs no check of verify itself
- **AND** the session shows the report that the record tool prints to the owner word for word

#### Scenario: A worker starts verify
- **WHEN** the build of a worker's run ends
- **THEN** the worker starts the sub-agents of verify, and runs no check of verify in its own session

#### Scenario: Verify in a session that did not build
- **WHEN** the owner starts verify in a fresh session
- **THEN** that session starts the same sub-agents, and runs no check of verify itself

### Requirement: The session keeps the fix round and the result gate
After the report of a pass, the session SHALL run a fix round when the report holds a finding, up to three rounds in a verify run, and SHALL start new fresh sub-agents for each next pass. The session SHALL apply the result gate itself.

#### Scenario: Verify finds a fault
- **WHEN** the report of a pass holds a finding
- **THEN** the session runs a fix round, and new fresh sub-agents run the next pass

#### Scenario: Verify passes
- **WHEN** the report of a pass holds no finding
- **THEN** the session applies the result gate, and no sub-agent gives the gate its outcome
