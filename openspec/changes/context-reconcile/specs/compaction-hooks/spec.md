## MODIFIED Requirements

### Requirement: The agent is told what to read again after a compaction
At the start of the session that goes on after a compaction, the plugin SHALL print a text for the agent. The text SHALL say that the summary is a lossy copy, and SHALL name four acts before the next action: read `Session state`, read the resume print of the run that it names (`context-print resume`), load again each skill whose rules the next action needs, and read the Inbox thread. It SHALL end by telling the agent to continue with the next action.

#### Scenario: The text after a compaction
- **WHEN** the hook at the start of a session runs after a compaction
- **THEN** its output names `Session state`, `context-print resume` and the Inbox thread
- **AND** its output tells the agent to continue with the next action that `Session state` names

#### Scenario: A worker loads its rules first
- **WHEN** the hook at the start of a session runs after a compaction
- **THEN** its output names `idea-to-code:worker` and `idea-to-code:inbox` as the skills that a worker loads first

#### Scenario: The session has a name
- **WHEN** the input of the hook holds the title of the session
- **THEN** the last line of the output names that title

#### Scenario: The session has no name
- **WHEN** the input of the hook holds no title
- **THEN** no line of the output names a session

### Requirement: Each summary of a run is saved in its run folder
After a compaction, the plugin SHALL save the summary as a new file in the folder `compactions` of the run folder of the run that the session works on. That run is the run of the project whose newest `event` record in its log names the id of the session. The name of the file SHALL hold the time in UTC and the trigger, `manual` or `auto`. The plugin SHALL remove no saved summary and SHALL write over none.

#### Scenario: A session of a run is compacted
- **GIVEN** a run of the project whose log holds an `event` with the id of the session
- **WHEN** the hook after a compaction runs with a summary and the trigger `auto`
- **THEN** the folder `compactions` of that run folder holds one new file, and its text is the summary
- **AND** the name of the file holds the time in UTC and the word `auto`

#### Scenario: Two compactions of one session
- **WHEN** the hook after a compaction runs twice for one session
- **THEN** the folder `compactions` of the run folder holds two files

#### Scenario: Several runs name the session
- **GIVEN** two runs of the project whose logs each hold an `event` with the id of the session
- **WHEN** the hook after a compaction runs
- **THEN** the new file stands in the run folder of the run whose `event` with that id is the later one

#### Scenario: A session with no run
- **GIVEN** no log of the project holds an `event` with the id of the session
- **WHEN** the hook after a compaction runs
- **THEN** no file is written

#### Scenario: A run from before the session field
- **GIVEN** a run of the project whose `event` records hold no session
- **WHEN** the hook after a compaction runs
- **THEN** no file is written into that run folder
