## Why

The owner follows runs in the Plannotator Inbox, often from another device. Today an agent types every message of a run by hand, and sends it with the Inbox tool of its harness. That has three costs.

- Tokens. A message repeats text that a tool already holds: the question card, the checklist, the names of the stages. In three messages of one run the agent typed about 13 KB, and only about 3 KB of it was text that an agent had to write.
- Rules that fade. Where a message goes and what it must hold stand only as words in the skills. Sessions still answer in the chat and in the thread, a round is sent without its record, and a checklist loses steps.
- No sense of place. No message shows where the run is among the stages of its phase.

This is change 1 of 3 of the run Improve reporting. The two later changes are `writing-for-owner` (how a message is worded) and `build-verify-reports` (the messages of a build and of a verify pass). They build on the command of this change.

Closes https://github.com/emil-jacero/idea-to-code/issues/78

## What Changes

- A new command, `context-send`, beside the context commands. It has three words: `ask`, `stage` and `say`. Each builds a message, sends it to the thread of the run through the script command of Plannotator, records what it sent in the log of the run, and prints one line.
- `context-send ask` takes a round of questions as data. It writes each question to the log, sends the round as one message and records the send. A second call posts nothing new, and a failed send leaves the round to send again. This is the command that issue 78 asks for.
- `context-send say` sends a free message: a text file that the agent writes, as it is.
- The log of a run holds its stage, as a record of a new type, `stage`. `context-send stage` records a stage as it starts. Where the rule of the phase asks for it, the same call sends a stage opener: a diagram of the stages of the phase with the current one marked.
- The checklist of the thread is built by the command at every send, from the log and the task file. The agent types no checklist.
- The Inbox reader counts a send that the command recorded, and writes no second status for it.
- A report, a question or a gate goes only to the thread, and the chat gets one line with the link. What the owner types in the chat is answered in the chat. A worker session is exempt, because it answers the owner in its thread.
- With Plannotator off, or in a shell that names no session, the command prints the message and sends nothing. A print option does the same on request.
- The skills that send by hand today name the command: inbox, context, grilling, idea, slice-build, verify, ship, owner-gate and worker.

Out of scope:

- How a message is worded, and how much context a question carries. That is the change `writing-for-owner`.
- The messages of a finished slice, of a verify pass and of a hand-over. That is the change `build-verify-reports`.
- The review of a gate, which stays a guided review that the session submits.
- The first message that starts a thread, and every send of the debt skill, which has no run folder.
- A time estimate in any message, and a config key.

## User stories

- As the owner, I want each design level to open with a diagram that marks where the run is, so that I can place every message.
- As the owner, I want a command to build and send the messages, so that the forms hold and no tokens go to copying.
- As the owner, I want the checklist to follow the run by itself, so that it never loses a step.
- As the owner, I want reports in the Inbox and my chat answered in the chat, so that nothing comes twice.
- As an agent, I want one call that asks, sends and records a round, so that no step between them can be skipped.

## Capabilities

### New Capabilities

- `context-send`: the command that builds, sends and records each message of a run: a round of questions, a stage with its opener, a free message, and the checklist of the thread.

### Modified Capabilities

- `plannotator-inbox`: where a run talks, the send command as the road of a round and of a free message, the sends that stay with the session, and the checklist of a build.
- `context-inbox`: a card whose send the command recorded gets no second status.
- `context-print`: the resume print shows the stage of the run.
- `context-log`: the stage of a run is a record of its own type.
- `context-skills`: the rules of the context skill name the send command, and the Inbox skill asks through it.
- `idea-phase`: the Idea phase records each stage and opens each design level.
- `slice-build`: the build records each stage, with the slice it works on.
- `verify-passes`: verify records each stage and opens each pass.
- `ship-phase`: Ship records each stage and opens with a stage opener.

## Impact

- Code: one new command and one shared module in `skills/context/`, one new type file, and a change of the Inbox reader and of the resume print. No library is added, and `i2c.yaml` gets no key, so the version of the config stays.
- Tests: one new test file with a stand-in program for Plannotator, and new tests in the files of the reader, the prints, the core and the reference docs.
- Skill text: inbox, context (with its reference), grilling, idea, slice-build, verify, ship, owner-gate and worker.
- Docs: the reference docs of the flow and the design document of the context system.
- Outside the repo: the command depends on the script command of Plannotator, `plannotator inbox call`.
