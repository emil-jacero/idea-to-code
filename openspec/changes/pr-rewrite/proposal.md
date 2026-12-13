## Why

The owner keeps many pull requests open at once, and no pull request says which run or which Inbox thread it belongs to. Before each review or merge, the owner has to find the thread by hand. The cause is that names drift. The spec names a thread `<project>/<run>`, but the owner names threads by topic. One thread can hold several runs. The write stage then gives the change a third name, and the branch takes that one.

## What Changes

- Every pull request of a run starts with a GitHub note box that names its thread. When the run was cut into several changes, the box also names the part, for example `Part 4 of 6, after #58`. The box stands above everything else in the body, is not counted against the word cap, and stays in place at Ship. With Plannotator off, the box names the run.
- The thread of a run lists its pull requests. The message that opens the draft passes the pull request to the thread.
- A new naming standard. The owner may give a name, or the Idea phase asks one question in the chat before it creates the thread, with three short suggestions drawn from the idea. A name is a short title of at most 3 words and 24 characters. The thread carries the title, and the run folder, the change and the branch carry its kebab form: `PR Rewrite` becomes `pr-rewrite`. The thread name has no project prefix.
- The change takes the run name. Only a run cut into several changes gives each change a name of its own, and each change records its part.
- The run records its thread and its part in `run.yaml`, so a later session can write the box. `ledger.py` gains the commands `name`, `thread`, `part` and `block`.
- The chief of staff names each worker session by the same standard, and its start script checks the name through `ledger.py name`.
- The start script refuses an old `<project>/<run>` name that is longer than the limit, such as `idea-to-code/feat-example`. The chief of staff skill changes in the same release, so the change is not breaking.

Out of scope:

- Commit messages. They do not change: the squash commit of a pull request carries its number, and the pull request names the thread.
- The PR title. A run name in the title would reach the changelog.
- A step that writes several changes from one run. The flow has none; this change only records the part when a run is cut by hand.
- The planned context system (#56 to #61). It plans a thread event of its own, and its conversion can take the new `thread` record.
- Renaming threads that exist today.

## User stories

- As the owner, I want each pull request to name its thread at the top, so that I know where to talk about it before I review or merge it.
- As the owner, I want each thread to list its pull requests, so that I see their state from the Inbox.
- As the owner, I want to start an idea without a name and pick one of three short names, so that I do not have to invent one.
- As the owner, I want the thread, the run folder and the branch to carry one name, so that I never look one up from another.
- As the owner, I want a stacked pull request to say which part it is and which pull request comes before it, so that I merge them in order.

## Capabilities

### New Capabilities

- `pull-request`: the box at the top of the body of a run's pull request, and its place at the draft and at Ship.

### Modified Capabilities

- `plannotator-inbox`: the thread takes the short title of the run, and the thread lists the pull requests of its run.
- `idea-phase`: the name of a run is optional, three suggestions come before the thread, a name is checked against its limit, and the change takes the run name.
- `run-folder`: the run folder keeps the run name, `run.yaml` holds the thread and the part, and the thread of a run of the workspace takes the short title.
- `ledger-tool`: the commands `name`, `thread`, `part` and `block`.
- `chief-of-staff`: the name of a worker session is a short title, and the worker's thread takes it.

## Impact

- Code: `skills/ledger/ledger.py`, `skills/chief-of-staff/start_worker.py` and their tests.
- Skill texts: `skills/idea/SKILL.md`, `skills/idea/WRITE.md`, `skills/inbox/SKILL.md`, `skills/pr/SKILL.md`, `skills/grilling/RUN.md`, `skills/ledger/SKILL.md`, `skills/chief-of-staff/SKILL.md`, `skills/worker/SKILL.md`.
- The build starts at the plan gate, before the Testing optimization change (#64); later PRs resolve conflicts with this one. The skill texts get no word tests: verify reads them.
- No library, and no key of `i2c.yaml`.
