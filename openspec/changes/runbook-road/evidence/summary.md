# Evidence summary

The research of this change read two private operations workspaces, the Claude Code sessions of their routine work, and the docs and help of Plannotator and Claude Code. The raw evidence and the ledger stay outside the repo, because they hold the names of private repos and the owner's own words. This file holds what the design rests on, with no private name.

## What the operations work looks like

- Routine work is upgrades of the operating system and the kernel of clusters, version bumps of Kubernetes, backups and restores, certificate and secret rotation, and node replacement.
- One workspace keeps dozens of RUNBOOK files: procedures as prose, with no state and no record of runs.
- The best session was a kernel upgrade over four clusters. Its record is one plan file with the sections Why, Status (a table with one row per cluster), Pre-flight, Rules for every run, one Run section per cluster with Notes, and Out of scope.

## What made the session work

- One plan file per operation, with a status table and a notes log.
- Stop rules for values that must not change ("the image schematic must not change"; "no server replace").
- One go of the owner per cluster.
- Backups proved before each change.
- Lessons written back into the plan: the client must match the minor version of the server; warm the image before the upgrade; a node can come back cordoned; a device can move on reboot.
- One commit per step, and a rehearsal on the least critical cluster first.

## What hurt

- State was lost when the context was compacted; the owner asked "where are we?" again and again.
- The owner had to step in too often.
- A reply of the owner ("check if it is empty first") arrived after the agent had deleted the snapshots.
- A command taken for a dry run changed the machine config.
- A secret was printed into a transcript.
- Plans started incomplete and were used once.

## Facts of the tools

- Plannotator offers Inbox questions, Board cards, reviews with a gate and action items. Its routines are scheduled prompts that run with no person in the session; the capability was off on the machine of the research. An Inbox reply reaches only an idle interactive session.
- Claude Code keeps transcripts as JSON lines under the folder of the project, in a format that may change, and deletes them after 30 days by default.
- Claude Code has permission rules with the kinds allow, ask and deny. A prototype in a scratch repo showed that a committed rule `Bash(touch *)` under `permissions.ask` refuses `touch` in a headless session in auto mode, while the same command runs in a repo without the rule.
- Claude Code has no feature that records a session and replays it as a procedure.
