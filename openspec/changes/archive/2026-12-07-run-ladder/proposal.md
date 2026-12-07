# Proposal

## Why

Today the owner starts every step of a run, and the session talks to the owner in three places: the chat, the Plannotator Inbox when a session chooses it, and the old Review page at an owner gate. The owner wants to choose how much of a run the session drives by itself, as a ladder of three steps, and wants the session to reach the owner in one place, the Inbox, whenever Plannotator is on. Sessions of 5 and 6 December wrote Inbox questions by hand in three forms, with 14 warnings from the Inbox on missing lines, and the rules that fixed this live only in memory notes of two projects.

The change agentic-slider planned the first half of this: the autonomy of a run, sub-agents sized by model, verify in a fresh sub-agent and a docs pass. Its plan was approved and never built. This change takes it in whole, with three values in place of its three, and adds the rules of Plannotator.

## What Changes

- **BREAKING** A new optional block of `i2c.yaml`, `agents`, holds `agents.autonomy` and `agents.models`. `agents.autonomy` is `step`, `run` or `chief`, one value per step of the ladder. `step`: the owner starts each step command, as today. `run`: the session walks a run from the step the owner started to the open pull request, and stops at each decision of the owner and each owner gate that is on. `chief`: the chief of staff takes the owner's ideas and starts one worker session per run, and each worker runs at `run`.
- **BREAKING** `chief` replaces the switch `parts.chief_of_staff`. The check script refuses the old key and names `agents.autonomy`. In `agy`, and with Plannotator off, `chief` acts as `run`.
- The value of one run comes from the owner's words for that run, else from a run that the owner started as a new Inbox thread (that run is at `run`), else from `agents.autonomy`, else `step`. Each step command names the value and its source in its first answer. Two new commands of the ledger tool write the value of a run and print the value that holds.
- One session holds one run in write work. More threads on a session are for explore and reading only.
- Wherever a session or a worker starts verify by itself, a fresh sub-agent runs the checks of verify. The session keeps the fix round and the result gate. The worker no longer runs verify in its own session.
- Each sub-agent has a size, `small`, `medium` or `large`, and one table gives each size its model in Claude Code. The build ends with a docs pass, and verify checks the docs. Both are as agentic-slider planned them.
- **BREAKING** Plannotator is one switch, `parts.plannotator: on | off`, which replaces `parts.review_tool`. The workspace override `workspace.review_tool` becomes `workspace.plannotator`. Setup mends an old file.
- **BREAKING** The old Review page (the `annotate` and `review` actions with a gate) is removed from every skill.
- One new skill, `inbox`, holds every rule of Plannotator. With Plannotator on, every question, gate and report of a run goes to the Inbox, also when the owner types in the chat. All askable questions of a round go in one message, in one fixed question form. The thread, the run folder and the Board card share the run name, and the thread is named `<project>/<run>`.
- Both owner gates become guided reviews with a verdict: the plan gate on the diff that adds the change folder, the result gate on the diff of the working branch.
- The Board holds one card per run and one card per background side step. A card goes to In review with a "You:" line when it waits for the owner.
- The session writes one short message per closed slice, one when a side step finishes, a hand-over when a step ends, one when the run waits for the owner, and one when it ends.
- The ledger keeps a background, a pro and a con per option, and the stakes of each question. The ledger tool builds the question cards of a round from it, a new command records where each question went, and each `pull` saves the full read of the thread in the run folder. `pull` no longer settles a pick that the owner saved and did not send.

Out of scope: the send of a whole question round by the ledger tool (emil-jacero/idea-to-code#26), adversarial reviewers, a workflow script for the build, model sizes in `agy`, and records built from the saved threads.

## User stories

- As an owner, I want to set how far a run goes by itself, so that I am asked only where I decide.
- As an owner, I want to start a run by writing a new Inbox thread, so that the run goes on with no further word.
- As an owner, I want every question and gate of a run in my Inbox, so that I answer in one place on any device.
- As an owner, I want to approve a plan and a result as a guided review, so that I read each part with its explanation and comment on lines.
- As an owner, I want verify to read the work with a clean context also when the session starts it, so that a run I do not watch is checked as well as one I do.
- As an owner, I want each sub-agent on a model that fits its work, so that reading is cheap and judging is strong.
- As a reader of a repo, I want the docs to follow each change, so that no doc describes behaviour that is gone.

## Capabilities

### New Capabilities
- `run-autonomy`: the three values of the autonomy, where the value of a run comes from, what a session starts by itself at each value, what stays with the owner, one run per session, and how verify keeps a clean context.
- `plannotator-inbox`: the one skill of Plannotator, where questions, gates and reports go, the question form, the names of thread, run folder and card, the gates as guided reviews, the Board, and the messages of a run.
- `sub-agent-models`: the size of each sub-agent of the flow, and the model that a size means in each harness.
- `docs-pass`: the docs pass at the end of a build, and the docs check of verify.
- `ledger-tool`: the question cards of a round, the command that records where each question went, the saved thread and the pull of a sent answer only.

### Modified Capabilities
- `project-config`: the config file gains the block `agents`; `parts.plannotator` replaces `parts.review_tool` and `parts.chief_of_staff`; `workspace.plannotator` replaces `workspace.review_tool`.
- `setup-command`: setup asks the default autonomy and the switch of Plannotator, and mends a file with the old keys.
- `chief-of-staff`: the chief of staff reads `agents.autonomy` in place of its switch, and a worker runs at `run` in place of its own go-on rule.
- `harness-support`: in `agy` the value `chief` acts as `run`.
- `question-ledger`: each question of the ledger holds a background, a pro and a con per option, and its stakes.

## Impact

- New: `skills/inbox/SKILL.md`, `skills/grilling/AUTONOMY.md` and `skills/grilling/MODELS.md`.
- Changed skills: `skills/owner-gate/SKILL.md`, `skills/grilling/SKILL.md`, `LEDGER.md` and `RUN.md`, `skills/ledger/ledger.py` and `SKILL.md`, `skills/setup/check_config.py`, `CONFIG.md` and `SKILL.md`, `skills/worker/SKILL.md`, `skills/chief-of-staff/SKILL.md`, the four step command skills, `skills/slice-build/SKILL.md`, `BRIEFS.md` and `FIX-ROUND.md`, `skills/code-review/SKILL.md`, `skills/research/SKILL.md`, `skills/prototype/SKILL.md` and `skills/CREDITS.md`.
- Changed config and docs: `examples/i2c.yaml`, the `i2c.yaml` of this repo, `profiles/TEMPLATE.md`, `README.md` and `docs/reference/`. `workflow.html` keeps showing a run at `step`.
- Tests: `maintainer/test_check_config.py` with new fixtures, `maintainer/test_ledger.py`, `maintainer/test_ledger_inbox.py`, the fake plannotator, `maintainer/test_worker_skill.py`, `maintainer/test_chief_of_staff_skill.py`, `maintainer/check_tree.py`, and new text tests for the inbox skill, the owner gates, the autonomy, the models and the docs pass.
- Captures that the session writes after propose: a new `docs/decisions.md` with the decision to drop the old Review, the line of `i2c.yaml` that names it as the home of decisions, and `GLOSSARY.md` with the terms Autonomy, Size and Docs pass.
- A repo with `parts.review_tool` or `parts.chief_of_staff` fails the check script until setup mends it, and every step command stops there. The pull request title carries `!`.
- The ledger tool spec of the change decision-log-tool is not archived yet. That change is archived before this one, so that the new ledger tool requirements join its spec.
- No new dependency. Plannotator stays optional: with the switch off the flow runs in the chat.
