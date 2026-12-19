# ADR-003: The log of a run holds the stage of the run

Status: Accepted
Date: 2026-12-18

In the context of the log of a run and the command that sends its messages, facing messages that must show where a run stands with no tokens spent on it, we decided for a record of each stage in the log, written by one short call as the stage starts, and neglected a stage that the agent names in each message, to achieve diagrams and checklists that the command builds by itself and a run whose place survives a restart, accepting one more record type and a call that a session can forget.

## Context and Problem Statement

A phase of the flow runs in named stages: the Idea phase in eight, the build in six, verify in five, ship in four. The log of a run holds its phase, as the step of its newest started event, and nothing on the stage inside the phase. The owner wants a diagram of the stages, with the current one marked, at the start of each design level of the Idea phase, of each pass of verify, of the build and of Ship, and a checklist that follows the run. The command that sends, the resume print and the hooks all read the log. Where does the knowledge of the current stage live?

## Decision Drivers

* Cost: a diagram or a checklist must cost the session no tokens beyond one short call.
* Recoverability: a session that resumes after a compaction or a restart can tell the stage of the run from its record.
* The readers of the events (the hooks that find the run of a session, the resume print, the check of a run in work) keep working unchanged.

## Considered Options

* The log holds the stage: a record of its own type for each stage that starts
* The agent names the stage in each message that needs it
* A new kind of the record event holds the stage

## Decision Outcome

Chosen option: "The log holds the stage: a record of its own type for each stage that starts", because the command can then draw the diagram and build the checklist from the log alone, and a resumed session reads the stage where it reads everything else. A stage that the agent names in each message costs tokens each time and is lost at a restart. A new kind of event would become the newest event of the run, which the hooks and the resume print read as its state.

### Consequences

* Good, because the opener of a stage and the checklist of the thread are built with no words from the agent.
* Good, because the stage of a run is a fact of its log, which a later session and a reviewer can read.
* Good, because no reader of the events changes.
* Bad, because the names of the stages now stand in the type file as well as in the docs and the runner, and they must be kept the same.
* Bad, because the record is only as true as the session: a session that skips the call leaves the log at the stage before.

### Confirmation

The tests of the record command write a stage and refuse a name that the phase does not hold, and the tests of the core read the newest stage of a run from the replay. A review checks that each step skill calls the command at the start of each stage that the docs name.
