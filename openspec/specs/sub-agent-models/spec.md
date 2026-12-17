# sub-agent-models Specification

## Purpose

Defines the size of each sub-agent that the flow starts, and the model that a size means in each harness, so that reading is done by a small model and judging by a large one.

## Requirements

### Requirement: Each sub-agent of the flow has a size
Each sub-agent that a skill of the flow starts SHALL have one of three sizes, and one table of the plugin SHALL give each role its size: `small` for a lookup and a research run; `medium` for the code writer, the docs writer, a runnable check, the reader of a library check and the writer of the guide of the result gate; `large` for the test writer, the code review, each reader of verify and the check of a research note. A fix-round writer SHALL have the size of its role in the build.

#### Scenario: The writers of a slice
- **WHEN** a build starts the test writer and then the code writer of a slice
- **THEN** the test writer is started at the size `large` and the code writer at the size `medium`

#### Scenario: A research run
- **WHEN** a step command starts a research run
- **THEN** the research agent is started at the size `small`

#### Scenario: The writer of the result-gate guide
- **WHEN** the final review of Ship starts the sub-agent that writes its guide
- **THEN** that sub-agent is started at the size `medium`

#### Scenario: The writer of a merge conflict
- **WHEN** a merge round of the fix round starts the writer that resolves the conflicted files
- **THEN** that writer is started at the size `medium`, as the code writer of a fix round

#### Scenario: The reader of a library check
- **WHEN** the Idea phase starts the reader of a library check
- **THEN** the reader is started at the size `medium`

#### Scenario: The check of a research note
- **WHEN** the write stage starts the sub-agent that checks a research note
- **THEN** that sub-agent is started at the size `large`

### Requirement: Only the table names a model
Each skill text that starts a sub-agent SHALL name the size of that sub-agent, and no skill text other than the table SHALL name the model of a sub-agent. The session itself SHALL keep the model that it was started with.

#### Scenario: A size in each skill that starts a sub-agent
- **WHEN** the skill texts that start a sub-agent are read
- **THEN** each one names `small`, `medium` or `large` for that sub-agent, and names no model for it

### Requirement: A size names a model in Claude Code
In Claude Code, the session SHALL start each sub-agent on the model of its size. The table SHALL give the default model of each size: Haiku for `small`, Sonnet for `medium` and Opus for `large`. A value of `global.models.small`, `global.models.medium` or `global.models.large` in `i2c.yaml` SHALL replace the default of that size.

#### Scenario: No model in the config
- **WHEN** a build starts a code writer in Claude Code, in a repo whose `i2c.yaml` holds no `global.models`
- **THEN** the code writer runs on Sonnet

#### Scenario: The project changes one size
- **WHEN** `i2c.yaml` holds `global.models.medium: opus`
- **THEN** the code writer and the docs writer run on Opus, and the test writer still runs on the default of `large`

### Requirement: In agy a sub-agent runs on the model of the session
In `agy`, a skill SHALL start each sub-agent with no model, and the table SHALL say in one sentence that the sizes hold in Claude Code only.

#### Scenario: A build in agy
- **WHEN** a build starts a test writer in `agy`, in a repo whose `i2c.yaml` holds `global.models.large`
- **THEN** the test writer runs on the model of the session, and the build goes on

### Requirement: The mechanical sub-agent of verify is medium
The mechanical sub-agent of verify SHALL have the size `medium`, because it runs commands and compares lines, and each reader of verify SHALL have the size `large`.

#### Scenario: The sub-agents of a pass of verify
- **WHEN** a pass of verify starts its sub-agents
- **THEN** the mechanical sub-agent is started at the size `medium`, and each reader at the size `large`
