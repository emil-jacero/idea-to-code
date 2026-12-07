# The Coordinator of Plannotator

Date: 2026-12-06. Installed here: Plannotator 0.29.17, which does not have it. Newest release: v0.29.21, of 2026-12-06.

## The question

The owner saw that Plannotator is adding a "Coordinator". What is it, and what does it mean for the chief of staff of this run?

## Sources

All from backnotprop/plannotator, read with `gh`:

- The release notes of v0.29.20 and v0.29.21, the sections "Coordinator (Experimental, off by default)".
- The bodies of the pull requests #4495, #4504, #4547, #4657 (merged) and #4661 (open).
- The titles of the other pull requests that a search for "coordinator" lists: 14 merged from 2026-12-03 to 2026-12-06, and 3 open.

Not read: the guide that #4657 names, `docs/agent-guides/inbox-coordinator.md`, and the text of `plannotator inbox coordinator --help`. Nothing was run: the installed version is older, and the switch is off by default.

## What it is

v0.29.20: "The Coordinator is an orchestrator for your agents: one chat starts and manages threads across your projects and brings you only what needs you. Turn it on in Settings → Capabilities → Experimental → Coordinator, then pick \"Make this a coordinator\" in a chat's \"…\" menu. With it off, nothing changes."

v0.29.21 adds a button: "\"New coordinator\" sits under Inbox in the sidebar until you have one ... It opens New message with a Coordinator chip pressed."

So a coordinator is one agent session whose chat the person marked as a coordinator. The Inbox then gives that session commands that no other agent has.

## What the coordinator session can do

The commands are `plannotator inbox coordinator <verb>`, callable only by "the session that currently owns a live coordinator's chat" (#4495).

| Verb | What it does | Source |
| --- | --- | --- |
| `start` | Starts a new agent session with a new thread, "through New message's own start". "Where the agent starts and its permission mode stay the person's settings." Capped by the person's "At most open at once", plus 30 starts in 24 hours | #4504 |
| `tell` | "writes an Inbox note to the thread's agent". The note is marked, "so the agent's wake says they are the coordinator's words and the window names the coordinator, not \"You\"" | #4504 |
| `adopt`, `release`, `done` | Take a thread that exists under the coordinator, let it go, close it | #4504 |
| `list`, `show`, `person`, `agent`, `status`, `summary`, `flag`, `unflag`, `point` | Read the state of its threads and mark what needs the person. "computed from what the Inbox already keeps" | #4495 |
| `wait`, `remind` | Wait for an event of a thread, or set a reminder | #4547 |
| `agents`, `send` | List running sessions in the projects it looks after, and open a new thread to one. Not merged yet | #4661, open |
| stop, restart | Titled "pass marks, stop and restart (hidden)" | #4531, body not read |

## What the Inbox does for it

- **It watches the threads the coordinator holds** and wakes the coordinator "when a thread starts waiting on you, fails, stops, finishes, or has not moved for three hours, at most four times an hour" (v0.29.20).
- **It restarts an ended coordinator** when something needs it: "the Inbox starts it again, the way your reply would; it never restarts a session you stopped" (v0.29.20).
- **It recaps:** "The person's messages in a coordinator's chat carry a short recap of its threads" (#4547).
- **It shows coordinators in the window:** a Coordinators heading in the sidebar (v0.29.21), and an open pull request for "one folded row per coordinator in the Inbox list" (#4660).

## What it means for this run

**It is the same shape as the wiring the owner picked.** One session that the owner talks to, one agent session per piece of work, each in its own thread, and the owner's replies go to the worker.

**It replaces mechanisms that this run planned to build or could not build:**

| Point of this run | With the Coordinator |
| --- | --- |
| The chief of staff starts a worker from its own shell with `claude --bg` (notes 04, 05, 07) | `coordinator start`, through the same start as the New message dialog |
| "No agent call can start a session" (note 02, true for 0.29.17) | No longer true for a coordinator session, from 0.29.20 with the switch on |
| The session name is not shown in the Inbox (note 06) | A session that the Inbox starts is named after its thread, so the gap does not arise |
| The chief of staff learns that a worker is done only through `notify_when_idle` (note 03) | The Inbox wakes the coordinator on waiting, failed, stopped, finished and idle for three hours |
| The chief of staff steers a worker with a session message that reads as plain text (note 03) | `coordinator tell`, shown as the coordinator's words |
| No cap on workers, by this session's choice | The person's "At most open at once" setting, and 30 starts a day |
| The chief of staff keeps no file of its own and reads three records | The Inbox holds the record: `coordinator list`, `show`, `status` |

**It does not cover what is specific to the flow:** telling a run of the flow from plain work, the rules of a worker (thread first, steps go on to the next gate), a run folder that a worker can write, the switch in `i2c.yaml`, and the owner's rule that each worker has Remote Control on. A start through the Inbox uses the person's start settings, so Remote Control rests on the untested settings lead of note 08.

## Risks

- **Experimental and moving daily.** The first pull request is of 2026-12-03. Four merged on 2026-12-06, and three are open. The verbs and their words can change.
- **Off by default,** and "Bun server only" in two pull request bodies. What that excludes was not looked up.
- **Hidden from other agents:** "no tool, skill or `plannotator inbox --help` line names these commands" (#4495). A skill of this plugin that names them rests on text that Plannotator does not promise.
- **Not run here.** Every line above is from release notes and pull request bodies.

## Not settled

1. What `plannotator inbox coordinator --help` and the guide say in full: the limits, the refusals and the settings page.
2. Whether a session started by `coordinator start` can have Remote Control on.
3. Whether a coordinator's started thread can carry a name of the owner's scheme, and what the session is then called.
4. Whether a coordinator can look after one project only ("Looks after" in #4661).
5. How it behaves with Claude Code sessions in the background on this machine: one real run settles it.
