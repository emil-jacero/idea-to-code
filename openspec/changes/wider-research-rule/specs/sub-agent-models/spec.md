# Spec Delta

## MODIFIED Requirements

### Requirement: Each sub-agent of the flow has a size
Each sub-agent that a skill of the flow starts SHALL have one of three sizes: `small`, `medium` or `large`. One table of the plugin SHALL give each role its size: a lookup and a research run are small; the code writer, the docs writer, a runnable check, the reader of a library check and the writer of the result-gate guide are medium; the test writer, the code review, the sub-agent that runs verify and the check of a research note are large. A writer of a fix round SHALL have the size of its role in the build.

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
