# compaction-hooks Specification

## Purpose

Defines what the hooks of the plugin do before and after a compaction of a Claude Code session, so that a session of the flow keeps its working state when its conversation is replaced by a summary, and the owner can read what each compaction kept.

## Requirements

### Requirement: The summary of a compaction starts with the state of the session
Before a compaction of a Claude Code session, manual or automatic, the plugin SHALL print an instruction for the summary. The instruction SHALL say: start the summary with a section headed `Session state`, copy each listed fact into it exactly as the conversation gives it, and write `none` for a fact that the conversation does not hold.

#### Scenario: A session is compacted
- **WHEN** the hook before a compaction runs in a checkout that is set up
- **THEN** its output names the heading `Session state`
- **AND** its output says to write `none` for a fact that the conversation does not hold

#### Scenario: The facts of the section
- **WHEN** the hook before a compaction runs
- **THEN** its output lists these facts: the name of the session, its role and the session that started it; the Inbox thread id and name and the Board card id; the working directory, the worktree path and the branch; the run folder path and the name of the OpenSpec change; the step command and the slice or task in progress, and what is finished; each question that waits for the owner, with its message id; each instruction that the owner typed in the conversation and that still applies; the next action

#### Scenario: An automatic compaction
- **WHEN** the hook before a compaction runs with the trigger `auto`
- **THEN** its output is the same as with the trigger `manual`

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

### Requirement: A saved summary is private
A saved summary holds conversation text. The plugin SHALL write it under the home folder of the person, outside every checkout, and SHALL give the right to read the file to that person only.

#### Scenario: The rights of a saved file
- **WHEN** the hook after a compaction has saved a summary
- **THEN** neither the group nor other users have a right on the file

#### Scenario: The checkout stays clean
- **WHEN** the hook after a compaction has saved a summary
- **THEN** no file of the checkout is new or changed

### Requirement: A switch turns the hooks off
The hooks SHALL read `global.compaction_hooks` in `i2c.yaml` at the root of the checkout that the session works in, and in the workspace file, whose value wins. With the switch `off`, each hook SHALL print nothing and save nothing. With the switch `on`, or with no such key, the hooks SHALL run. In a file from before the version, the hooks SHALL read `parts.compaction_hooks`. In a checkout with no `i2c.yaml`, each hook SHALL print nothing and save nothing.

#### Scenario: The switch is off
- **GIVEN** an `i2c.yaml` that holds `global.compaction_hooks: off`
- **WHEN** the hook before a compaction and the hook at the start of a session run
- **THEN** neither hook prints a text

#### Scenario: No summary is saved with the switch off
- **GIVEN** an `i2c.yaml` that holds `global.compaction_hooks: off`, and a run whose run file names the session
- **WHEN** the hook after a compaction runs
- **THEN** no file is written

#### Scenario: The key is absent
- **GIVEN** an `i2c.yaml` with no `global.compaction_hooks`
- **WHEN** the hook before a compaction runs
- **THEN** its output names the heading `Session state`

#### Scenario: A checkout that is not set up
- **GIVEN** a checkout with no `i2c.yaml`
- **WHEN** the hook before a compaction and the hook at the start of a session run
- **THEN** neither hook prints a text

#### Scenario: No summary is saved in a checkout that is not set up
- **GIVEN** a checkout with no `i2c.yaml`, and a run whose run file names the session
- **WHEN** the hook after a compaction runs
- **THEN** no file is written

#### Scenario: A session in a subfolder
- **GIVEN** a session whose working directory is a subfolder of a checkout that is set up
- **WHEN** the hook before a compaction runs
- **THEN** it reads the `i2c.yaml` at the root of that checkout

#### Scenario: The workspace file turns the hooks off
- **GIVEN** a workspace file that holds `global.compaction_hooks: off`, and a repo below it whose `i2c.yaml` holds no such key
- **WHEN** the hook before a compaction runs in the repo
- **THEN** the hook prints no text

#### Scenario: A file from before the version
- **GIVEN** an `i2c.yaml` with no `version` that holds `parts.compaction_hooks: off`
- **WHEN** the hook before a compaction runs
- **THEN** the hook prints no text

### Requirement: The hooks stay silent for a subagent
When a subagent compacts, each hook SHALL print nothing and save nothing. A subagent has no thread, no card and no run of its own.

#### Scenario: A subagent is compacted
- **WHEN** the hook before a compaction or the hook at the start of a session runs with an input that names a subagent
- **THEN** it prints nothing

#### Scenario: No summary is saved for a subagent
- **GIVEN** a run whose run file names the session
- **WHEN** the hook after a compaction runs with an input that names a subagent
- **THEN** no file is written

### Requirement: A hook never stops a compaction
Each hook SHALL end with the exit code 0. On a fault, such as an input that is no JSON, a missing field, a failing `git` or a folder that it cannot write, it SHALL print nothing to its standard output and SHALL still end with 0. Each hook SHALL end before the time limit that the hook config gives it, also when `git` is slow.

#### Scenario: The input is no JSON
- **WHEN** a hook runs with an input that is no JSON
- **THEN** its exit code is 0 and its standard output is empty

#### Scenario: The summary cannot be written
- **GIVEN** a run folder that the hook cannot write into
- **WHEN** the hook after a compaction runs
- **THEN** its exit code is 0

#### Scenario: git is slow
- **GIVEN** a `git` whose every call takes several seconds, so that the calls of one run together take longer than the time limit of the hook config
- **WHEN** the hook after a compaction runs
- **THEN** it ends before that time limit, with the exit code 0 and an empty standard output
