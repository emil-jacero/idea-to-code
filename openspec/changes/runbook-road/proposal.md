## Why

The flow builds features, but much of an owner's work is routine operations: a kernel upgrade over four clusters, a certificate renewal, a node replacement. Such work is planned once, run with care, and then planned again from scratch the next time. A good session leaves a plan file and lessons, but nothing turns them into a procedure that the next run can follow, and nothing records what went wrong so that the procedure gets better.

The pains seen in real operations sessions:

- the state of a run is lost when the context is compacted;
- the owner has to step in too often, while each target needs only one go;
- a reply of the owner arrived after a destructive step had run;
- a command that was taken for read-only changed a machine;
- plans start incomplete and are used once.

## What Changes

- A new road beside the four step commands: three runbook commands.
  - `/idea-to-code:runbook-capture` writes a runbook from a good session: its plan file, its transcript, or both.
  - `/idea-to-code:runbook-run` runs a runbook on its targets, with a go of the owner per target and an ask before each destructive command.
  - `/idea-to-code:runbook-learn` reads the records of past runs and turns their findings into fixes of the runbook.
- A runbook is one Markdown file in the operations repo, `runbooks/<name>.md`. Its front matter lists its parameters and its destructive commands.
- Every run is kept: its run plan and its ledger are committed in `runbooks/runs/<date>-<runbook>/`. The ledger holds each go and each stop of the owner with its why, and each deviation, issue or problem as a finding that is open or fixed.
- A new method skill, `runbook`, holds the form of a runbook and of a run plan, and a check script. The script checks both forms, and writes the destructive commands of a runbook as ask rules into the Claude Code settings of the operations repo.
- The ledger tool takes the three runbook steps as events, and a second entry type, `finding`.
- A tenth reference document, `docs/reference/operations.md`, with a raised word cap for the reference documents.
- An empty `runbooks/` folder in the plugin, for generic runbooks later.

Out of scope:

- Runbooks that run on a schedule, with no person in the session. A later change takes them up (emil-jacero/idea-to-code#18).
- Generic runbooks in the plugin. The folder ships empty.
- An automatic scan for secrets in a run plan or a ledger.

## User stories

- As an owner, I want to capture a well-run operation as a runbook, so that the next run does not start from a blank plan.
- As an owner, I want to say go once per target, so that the agent does the rest of the work without me.
- As an owner, I want every destructive command to ask first, also in auto mode, so that a late reply cannot race a destructive step.
- As an owner, I want each run and its problems kept in git, so that the runbook gets better after each run.
- As an agent after a compaction, I want the state of the run in files, so that I can go on where the run stopped.

## Capabilities

### New Capabilities

- `runbook-road`: the three runbook commands, the form of a runbook and of a run plan, the check script, the record of every run and the gates.

### Modified Capabilities

- `run-folder`: the three runbook commands append events to `run.yaml` too.
- `ledger-tool`: the event steps of the runbook road, and the entry type `finding` with its commands.
- `question-ledger`: an entry is of the type `decision` or `finding`.
- `workflow-docs`: ten reference documents and a raised word cap.
- `docs-site`: the site holds a page for the tenth reference document.

## Impact

- New skill folders: `skills/runbook/` (method skill with the check script), `skills/runbook-capture/`, `skills/runbook-run/` and `skills/runbook-learn/`.
- `skills/ledger/ledger.py` and its tests.
- `maintainer/check_tree.py`, `maintainer/build_site.py` and their tests.
- `docs/reference/operations.md` and the links to it, `README.md`, `skills/CREDITS.md` and the two plugin manifests.
- An operations repo that uses the road gets a `runbooks/` folder and ask rules in its `.claude/settings.json`. Both are committed by the owner's runs, not by this change.
