# The wider idea against two other pieces of work (read-only, 2026-12-07)

Question: the owner wants a mode in which the agent drives a change through the flow by itself, with sub-agents in place of fresh sessions, and comes to the owner through Plannotator for decisions. What have the change `agentic-slider` and the change `chief-of-staff` already decided about this?

A read-only sub-agent read the ledger, the proposal, the design and the specs of both changes, the draft of the worker skill, and the step command skills as they are today. Paths are relative to each change folder. Inferences are marked.

## 1. The change agentic-slider

State: explore and propose have ended, and the plan gate is approved. The owner's comment at that gate: "I think we should wait until chief of staff is implemented, then rebase our work here to work around it because it is heavily related to that feature." No build has started.

It adds one setting, `agents.autonomy`, with one value per run (`specs/run-autonomy/spec.md`):

- `step`: each step command names the next step and starts nothing. This stays the default.
- `gate`: explore goes on into propose up to the plan gate; build goes on into verify up to the result gate.
- `plan`: as `gate`, and after the plan gate the session also runs build, verify, the archive, the push and the open pull request by itself.

At every value the owner keeps the owner decisions, both gates and the merge.

What it decided, with the owner's answers:

- The build is run by the session, which starts each writer and each reviewer as a sub-agent, one after the other. A workflow script was not chosen.
- Verify runs in a fresh sub-agent; the session applies the result gate itself, because a sub-agent cannot wait for the owner.
- Reports: "one message when it waits for you (a gate, a question) and one when the run ends. The checklist of the thread and the Board card show the progress in between, and notify no one". Its spec says: "It SHALL send no message for a step or a slice that ended."
- A session that goes on by itself writes into the Inbox thread of the run and keeps the checklist of that thread and the Board card of the run up to date.
- The form of a gate in the Inbox is left to the run `plannotator-usage`: "This change sets no form of its own".

## 2. The change chief-of-staff

State: plan approved, build stopped in its fourth slice of five.

- It chose worker sessions over sub-agents. The rejected option was "One session does it all: the owner addresses the live orchestrator, the workers are sub-agents inside it". The reason: "One explore filled this session past 300k tokens, so one session cannot hold several grills", and a reply in the Inbox goes to the session that wrote the message, so a worker owns the talk of its thread with no relay.
- A worker holds one piece of work, one thread and one Board card. Its thread is "named exactly like its session".
- A worker goes on to the next owner gate by itself and passes no gate for the owner.
- Its design says: "No parallel work inside a build."
- The draft of the worker skill starts verify in the same session; the change agentic-slider starts it in a fresh sub-agent. The two differ.

## 3. The flow today

- After each step command, the owner starts the next one. Build tells the owner to run verify in a fresh session, "so that verify reads the work without the context that wrote it".
- A build runs its slices one at a time, never in parallel, each with a test writer and then a code writer as sub-agents.
- Only research and runnable checks may run side by side.

## 4. The wider idea, element by element

| Element of the wider idea | Already decided | Contradicted | Open |
| --- | --- | --- | --- |
| The agent goes on from step to step by itself | agentic-slider: the values `gate` and `plan` | none | whether the wider idea is the value `plan`, or more |
| It stops only for owner decisions and gates | agentic-slider and chief-of-staff | none | the form of a gate in the Inbox: this run |
| Sub-agents in place of sessions | agentic-slider, inside one run: build and verify | chief-of-staff rejects sub-agents as the workers of several pieces of work | who passes on a question of a sub-agent |
| Parallel where possible, writing in serial | serial writing: the build skill and both changes; parallel reading: the research skill | none | what else may run in parallel |
| One thread per change | agentic-slider and chief-of-staff | the worker's thread is named after its session, which fails when a session holds two threads | the name when thread and session differ |
| Several threads on one agent | a fact only: one session can own many open threads | the reason of chief-of-staff: one session cannot hold several pieces of work | the context budget; a session stands in one worktree at a time (inferred) |
| Tracked in the thread and on Board cards | agentic-slider and chief-of-staff | none | one card per change, or more |

## 5. Reading (inferred)

Most of the wider idea is the value `plan` of the change agentic-slider, which is planned and approved. Three things are new: several changes on one session, more parallel work inside a change, and a thread name that is not the session name. The first reverses the stated reason of chief-of-staff, so it needs its own answer to the finding on context size.

One answer of this run contradicts the change agentic-slider: this run recorded "a message per slice", and that change's spec says that a session sends no message for a slice that ended.
