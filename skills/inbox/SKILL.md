---
name: inbox
description: "How a run of the flow reaches the owner through Plannotator: the switch, the tool, the thread, the question block, the Board cards and the messages of a run. Load it whenever you ask the owner, apply an owner gate, report to the owner or name a thread."
---

# Inbox

The one home of the rules on Plannotator. Every other skill points here where it asks, gates or reports. Plannotator's own guide, `plannotator inbox --help`, holds every form that this skill does not repeat.

## The switch

- `global.plannotator` in `i2c.yaml` at the root of the repo is `on` or `off`.
- The file `i2c.yaml` in the folder that holds the main checkout of the repo (the parent of the primary checkout) can hold the workspace block, and the rule of the `CONFIG.md` of the `idea-to-code:setup` skill applies: the workspace file wins for `global.plannotator`.
- With no `i2c.yaml` in the folder above the main checkout, as in a lone clone, the switch is `global.plannotator` of the repo file.
- Before the first message of a run, the session names the file that the switch came from, in one line.

## The tool

- In Claude Code the tool is the Inbox tool of the Plannotator plugin, `plannotator_inbox` (`send_message`, `reply_to`, `read_thread`, `rename_thread`).
- In `agy` the tools are those of the stdio server `plannotator inbox mcp`.
- With the switch `on` and no Inbox tool in the session, the session says that Plannotator is missing in this session, and the question or the gate goes to the chat.
- When the Inbox tool says that an agent that another agent started reports to that agent, a worker that the chief of staff started sets that line aside and reports in its thread.

## Where a run talks

- With the switch `on`, every question, gate and report of a run goes to the thread of the run, also when the owner types in the chat, and the session says in the chat where the question went.
- With the switch `off`, the session asks in the chat, with lettered options in the form of the `idea-to-code:grilling` skill.
- With the switch `off`, the session sends no Inbox message and calls no Inbox tool.
- Setup is no run and has no thread: its questions stay in the chat.

## The question block

- All questions of a round that can be asked now go in one Inbox message, one block each, and a question that waits on running work goes in a later message.
- Each choice has a plain label with no letter in it.
- A block opens with a background of one to three sentences in plain English for a reader who has seen nothing.
- Under each choice stands a `Pros:` line and a `Cons:` line.
- After the choices stand a `Recommended: <label>` line and a `Why:` line.
- A `Stakes:` line follows, with one `Stopped:` line and one `Holds up:` line.
- No label holds "(recommended)", and the recommended choice keeps its place in the natural order of the choices.

## The thread

- The thread of a run is named `<project>/<run>`, where `<project>` is the folder name of the main checkout, and the run folder and the Board card take the same run name.
- The Idea phase starts the thread and a Board card with a link to it.
- When the owner started the thread, the session names it `<project>/<run>` on its first reply.
- When the name does not hold, the session renames the thread with `rename_thread`.
- When the write stage renames the run folder, the session renames the thread and the card with it, so that the three names stay one.

## The Board

- One Board card per run, linked to the thread; the run card goes to In review with a "You:" line while a gate waits.
- The card of a parked run leaves In review and names its draft pull request.
- Each background side step gets a card that the session makes when the side step starts and closes when it reports.
- A side step whose finding needs a decision of the owner puts its card in In review, with a "You:" line.
- Work that runs in parallel stays read-only: research and runnable checks.
- One Board initiative per tracking item, named by the title of the item. The run of the workspace makes the initiative after it writes the item.
- The card of a repo run whose idea names the tracking item (its `Part of` line) names that initiative.

## Who writes

- Only the session writes to the owner; a sub-agent reports to the session and sends nothing to the owner.
- The one exception is the sub-agent that writes the guide of the result gate.
- The skills say "the session" for the agent that starts sub-agents and side steps.

## The messages of a run

With the switch `on` these messages go to the thread of the run, and with it `off` to the chat; each is short.

- One message when a slice closes, with the slice, its commit and the progress line.
- One message when a side step finishes, with its finding and its folder.
- A hand-over when a step command ends, which names what follows: the next command, a park (the branch, the draft pull request and `/idea-to-code:build <change>` for any session), or the end of the run.
- One message when the run waits for the owner, with what it waits for.
- One message when the run ends, with the pull request. A run at `run` ends when the draft pull request is marked ready for review, and the card of the run names the pull request at its end.

### The checklist of a build

With the switch `on`, the checklist of the run holds one step per slice of the build, named `Build: S<n>`.
- A step is `todo` until its slice starts, `doing` from the first tests commit of the slice (from the start of a slice of text only, which has none), and `done` at its code commit.
- The note of a step `done` holds the hash of the code commit.
- A fix slice that the build adds gets its own step, and the total of the progress line grows by one.
- When the slice steps and the other steps of the checklist pass twelve, one step `Build` takes the place of the slice steps, `doing` during the build and `done` after the last code commit.
- The note of the one step `Build` holds the progress line.
- The progress line in the message of a closed slice has the form `S<n> of <total> done · <done>/<all> tasks`, as in `S2 of 4 done · 7/16 tasks`.
- `<n>` and `<total>` come from the slices of the change, and `<done>` and `<all>` from the CLI.
- With the switch `off`, the progress line goes to the chat in the message of the closed slice.
