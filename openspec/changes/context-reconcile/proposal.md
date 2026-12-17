## Why

The context system is built beside the old question ledger, and nothing calls it yet: changes 1 to 5 hold the core, the commands, the Inbox reader, the hooks, the proposer, the search and the outputs. Until every skill, hook and doc moves to them, runs still write `questions.yaml` and `run.yaml`, the owner's Inbox activity and the agent's choices are still lost, and two tools do one job. This change is the reconcile pass. It runs once the Ship change is released, because the Build, Verify and Ship changes add features to the old tool in the meantime, and those have to be carried over.

## What Changes

- **BREAKING** The old tool `skills/ledger/` and its tests are removed. `ledger.py`, `questions.yaml` and `run.yaml` are no longer written; a run keeps `log.jsonl` in its run folder.
- A converter, `context-convert`, turns the old ledger of each run at work into a log, once. Archived ledgers and the Inbox saves are not converted, and the old files stay as they were.
- Every skill, command text, hook and doc moves to the new commands: the grilling and Idea files, the build and slice build, the owner gates, the Inbox skill, the chief of staff, research, prototype and domain modeling, and the reference docs. The ledger skill gives way to `idea-to-code:context`.
- Verify keeps its finding records and the debt log as the Verify change built them: the debt log is the one list of leads. For each lead and each item outside the change that gets a debt entry, the session writes a note in the run's log, a `lead` record that names the entry, so that a resumed session and a later Analyse-and-Learn skill see it. The note has no state.
- The lead list of change 5 goes: `context-print leads` with its cards and `docs/leads.md`, the states of a lead, the match of a lead card in the Inbox reader, and `context-output issue`. The resume print lists the notes.
- `hooks/compaction.py` finds the run of a session by the log, and the text after a compaction names the resume print.
- The features that the Build, Verify and Ship changes (and the workspace and reporting changes) added to the old tool are ported to the log.
- The specs `ledger-tool` and the ledger parts of `question-ledger` are removed; the specs of the Idea phase, the run folder, the side steps, the unknowns, the evidence for writers, the slice build, the compaction hooks, the chief of staff, the run autonomy and the plugin release are modified to say the log.
- The check script accepts `global.capture.proposals` (moved here from change 4, so that the key and its version land together), and the config version is raised to the next free one for it, with a step of the migration program, a section of the migration guide and a record of the version.
- One live trial of a whole run on the new commands.

Out of scope: any new record type, command or hook; the conversion of archived ledgers; the merge and the release of the six changes.

## User stories

- As the owner, I want every run I have at work to keep its questions, answers and decisions after the move, so that no session starts from nothing.
- As the owner, I want the Verify end report to list every finding that was not acted on, so that I choose what to do with each.
- As an agent, I want one skill and one set of commands for the record of a run, so that I write and read it the same way in every phase.
- As a maintainer, I want the old ledger, its tests and its specs gone, so that one tool holds the rule of the record.

## Capabilities

### New Capabilities

- `context-convert`: the converter that turns the old ledger and run file of a run at work into a log.
- `context-skills`: what the skills and docs say once they use the context commands: the one skill, the events of a step, the rules of the grill and the write stage, the gates, the Inbox, the lead notes of Verify, the ported features, the removal of the old tool, the docs and the live trial.

### Modified Capabilities

- `ledger-tool`: every requirement removed.
- `question-ledger`: the requirements that name the ledger removed and added again for the log; the others modified.
- `idea-phase`, `run-folder`, `side-steps`, `unknowns`, `evidence-for-writers`, `slice-build`, `compaction-hooks`, `chief-of-staff`, `plugin-release`: requirements modified to say the log.
- `run-autonomy`: the tool requirement removed and the rule text added.
- `context-leads` (change 5): a lead becomes a note with an optional debt id and no state; the requirements of the list, the cards, the card match and the open leads removed; the resume print lists the notes.
- `context-output` (change 5): the two requirements of the issue text removed.
- `config-migration`: a requirement for the capture step.
- `project-config`: ADDED the key `global.capture.proposals`.

## Impact

- Files: `skills/ledger/` removed; `skills/context/` gains the converter and loses the lead list, the lead cards, their match in the Inbox reader and the issue text (`context-print.py`, `context-inbox.py`, `context-output.py`, the core and the type file `lead`); the files under `skills/grilling/`, `skills/idea/`, `skills/build/`, `skills/slice-build/`, `skills/verify/`, `skills/owner-gate/`, `skills/inbox/`, `skills/chief-of-staff/`, `skills/research/`, `skills/prototype/` and `skills/domain-modeling/`; `hooks/compaction.py`; `skills/setup/` (step, guide section); `maintainer/check_tree.py`; the tests under `maintainer/`; the docs under `docs/reference/`, `GLOSSARY.md` and `README.md`.
- Config: a new config version and a record under `maintainer/fixtures/setup-version/`, as `AGENTS.md` asks.
- Systems: the runs at work on the owner's machine get a `log.jsonl` in their run folders.
