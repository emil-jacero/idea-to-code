# Proposal

## Why

One session cannot hold several pieces of work: a single explore filled its session past 300,000 tokens. The owner wants to run several pieces of work side by side, each in its own session, and still talk to one place and see everything in the Plannotator Inbox and on its Board. Today nothing in the flow starts such sessions, names them, or tells them how to report.

A second fault blocks any such session. A background session of Claude Code cannot write under the main checkout, and the run folder of every run stands there.

## What Changes

- A new optional part, the chief of staff: one session that the owner talks to. It judges each request, answers small things itself, and starts one named worker session for everything else.
- A worker skill: the rules of a worker session. It opens its Inbox thread first, under the name of its session, keeps a Board card, talks to the owner itself, goes on to the next owner gate by itself, and tells its starter when it stops or ends.
- A start script that builds the start line of a worker session: the name first, Remote Control on, the model, the effort and the path of a brief. With a print flag it starts nothing.
- **BREAKING**: a new required switch, `parts.chief_of_staff`, in `i2c.yaml`. A repo whose file lacks the key stops at the start of each step command until setup has asked that one key.
- **BREAKING**: every run folder moves out of the repo, to `<home>/.i2c/runs/<project>/<name>/`. A run folder in the old place is moved, or copied, at the first step command that finds it. The research folder of work with no run moves the same way.
- The chief of staff and the worker skill work in Claude Code only. Every other skill stays in both harnesses.

Not in this change: the wider rule that explore and propose research every assumption (a run of its own), any change to how a build works inside a session, and any use of the experimental Coordinator of Plannotator.

## Capabilities

### New Capabilities
- `chief-of-staff`: the chief of staff session, the worker sessions it starts, the start script, and the rules by which a worker reports to the owner and to its starter.

### Modified Capabilities
- `project-config`: the list of required switches gains `parts.chief_of_staff`.
- `run-folder`: the run folder stands in the home folder, a run folder in the old place is brought over, and the rule on the ignore file of `.i2c/` is removed.
- `question-ledger`: the two requirements that name the place of the ledger name the run folder in place of a path in the repo.
- `side-steps`: the two requirements that name the evidence, scratch and research folders name the run folder and the research folder in place of paths in the repo.
- `harness-support`: an optional part may be bound to one harness, and says so.

## Impact

- New: `skills/chief-of-staff/` (the skill and the start script) and `skills/worker/`.
- Changed: `skills/setup/check_config.py`, `skills/setup/CONFIG.md`, `skills/setup/SKILL.md`, `examples/i2c.yaml`, `skills/grilling/RUN.md`, the four step command skills (the go-on rule, behind the worker skill), `README.md` and `docs/reference/`.
- Tests: `maintainer/test_check_config.py` (the switch, the run folder lines) and new text tests for the two skills and the start script.
- Every repo that uses the plugin: one run of `/idea-to-code:setup` after the update, and its run folders move to the home folder.
- The active change `decision-log-tool` changes one requirement of `question-ledger` that this change also changes. The delta here is written on top of its text, so that change is archived first.
- No new dependency. The start script needs `python3` and the `claude` program on the PATH.
