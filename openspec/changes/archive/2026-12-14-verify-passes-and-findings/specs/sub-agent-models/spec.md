## ADDED Requirements

### Requirement: The mechanical sub-agent of verify is medium
The mechanical sub-agent of verify SHALL have the size `medium`, because it runs commands and compares lines, and each reader of verify SHALL have the size `large`.

#### Scenario: The sub-agents of a pass of verify
- **WHEN** a pass of verify starts its sub-agents
- **THEN** the mechanical sub-agent is started at the size `medium`, and each reader at the size `large`

## MODIFIED Requirements

### Requirement: Each sub-agent of the flow has a size
Each sub-agent that a skill of the flow starts SHALL have one of three sizes, and one table of the plugin SHALL give each role its size: `small` for a lookup and a research run; `medium` for the code writer, the docs writer, a runnable check, the reader of a library check and the writer of the result-gate guide; `large` for the test writer, the code review, each reader of verify and the check of a research note. A fix-round writer SHALL have the size of its role in the build.

#### Scenario: The writers of a slice
- **WHEN** a build starts the test writer and then the code writer of a slice
- **THEN** the test writer is started at the size `large` and the code writer at the size `medium`

#### Scenario: A research run
- **WHEN** a step command starts a research run
- **THEN** the research agent is started at the size `small`

#### Scenario: The writer of the result-gate guide
- **WHEN** the result gate starts the sub-agent that writes its guide
- **THEN** that sub-agent is started at the size `medium`

#### Scenario: The reader of a library check
- **WHEN** the Idea phase starts the reader of a library check
- **THEN** the reader is started at the size `medium`

#### Scenario: The check of a research note
- **WHEN** the write stage starts the sub-agent that checks a research note
- **THEN** that sub-agent is started at the size `large`
