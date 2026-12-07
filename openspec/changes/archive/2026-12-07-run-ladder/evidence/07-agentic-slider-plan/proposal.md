# Proposal

## Why

Today the owner starts every step of a run: each step command ends by naming the next command, and stops. The owner wants to choose how much of a run the session moves through by itself, from "I type each command" to "I approve the plan and get a pull request". The owner also wants each sub-agent on a model that fits its work, and docs that follow the code without a task for each one.

The chief-of-staff change adds one fixed rule of this kind, for worker sessions only. It leaves one gap: a session that goes from build into verify breaks the written rule that verify runs in a fresh session.

## What Changes

- A new setting, the autonomy of a run, with three values. `step`: the owner starts each step command, as today. `gate`: the session goes on by itself to the next owner gate. `plan`: after the plan gate has its outcome, the session goes on through the build, verify, the archive, the push and the open pull request.
- The autonomy has a default for the project in `i2c.yaml` and a value for one run in its run file. The owner sets the value of a run in words. Two new commands of the ledger tool set it and print the value that holds.
- One file holds the rule of the autonomy, and each of the four step commands points at it. The rule "a worker goes on to the next owner gate" of the chief-of-staff change is replaced: a worker follows the autonomy of its run, like every session.
- When the session that built starts verify by itself, a fresh sub-agent runs the checks of verify and writes its report. The session applies the result gate. At `step`, the build still names verify for a fresh session.
- At `plan`, the plan gate shows the plan to the owner also when none of its criteria holds.
- Each sub-agent of the flow has a size: small, medium or large. One table of the plugin gives each role its size and each size its model in Claude Code. A project can change the model of a size in `i2c.yaml`. In `agy` every sub-agent runs on the model of the session.
- The build ends with a docs pass: one fresh sub-agent corrects each doc that the change made false or incomplete. Verify checks the docs.
- A new optional block of `i2c.yaml`, `agents`, holds `agents.autonomy` and `agents.models`. A repo without the block runs as today. Not breaking.

Not in this change: adversarial reviewers (research first, then a change of their own), any workflow script for the build, the model sizes in `agy`, and how a session uses the Plannotator Inbox, the Board and the reviews (the run `plannotator-usage` settles that for every run).

## User stories

- As an owner, I want to set how far a run goes by itself, so that I am asked only where I decide.
- As an owner, I want to set that for one run in words, so that I can walk one run by hand without a change of the config.
- As an owner, I want verify to read the work with a clean context also when the session starts it, so that a run I do not watch is checked as well as one I do.
- As an owner, I want to see the plan before a run goes on by itself to a pull request, so that nothing is built from a plan I did not see.
- As an owner, I want each sub-agent on a model that fits its work, so that reading is cheap and judging is strong.
- As a reader of a repo, I want the docs to follow each change, so that a doc does not describe behaviour that is gone.

## Capabilities

### New Capabilities
- `run-autonomy`: the three values of the autonomy of a run, where the value comes from, what the session starts by itself at each value, what stays with the owner, and how verify keeps a clean context.
- `sub-agent-models`: the size of each sub-agent of the flow, and the model that a size means in each harness.
- `docs-pass`: the docs pass at the end of a build, and the docs check of verify.

### Modified Capabilities
- `project-config`: the config file gains a sixth block, `agents`, with optional keys.
- `setup-command`: setup asks the default autonomy of the project.
- `chief-of-staff`: the requirement that a worker goes on to the next owner gate is replaced by one that points at the autonomy of the run. This capability comes from the chief-of-staff change, which is not on the default branch yet: the delta is written on top of its text, and that change is merged and archived first.

## Impact

- New: `skills/grilling/AUTONOMY.md` (the rule of the autonomy) and `skills/grilling/MODELS.md` (the table of sizes and models).
- Changed: `skills/setup/check_config.py`, `skills/setup/CONFIG.md`, `skills/setup/SKILL.md`, `examples/i2c.yaml`, `skills/ledger/ledger.py`, `skills/ledger/SKILL.md`, the four step command skills, `skills/slice-build/SKILL.md` and its `BRIEFS.md`, `skills/owner-gate/SKILL.md`, `skills/code-review/SKILL.md`, `skills/research/SKILL.md`, `skills/prototype/SKILL.md`, `skills/worker/SKILL.md`, `skills/chief-of-staff/SKILL.md`, `maintainer/check_tree.py`, `README.md`, `docs/reference/` and `workflow.html`.
- Tests: `maintainer/test_check_config.py`, `maintainer/test_ledger.py`, and new text tests for the autonomy, the models and the docs pass.
- New: `GLOSSARY.md` at the root of the repo, written by propose, with the terms Autonomy, Size and Docs pass.
- The build of this change starts after the chief-of-staff change is merged and archived: this change edits files that it adds, and replaces one of its requirements. After that merge and before the build, the plan is read again against the merged text, and changed where the two differ.
- The `i2c.yaml` of this repo is not tracked by git, so no commit of the build changes it. After the merge the owner adds `agents.autonomy: gate` to it by hand, so that a worker session of this repo still goes on to the next owner gate.
- The run `plannotator-usage` changes the owner gate skill too. Whichever of the two is built second starts from the text of the first.
- No new dependency.
