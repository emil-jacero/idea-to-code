## Why

The context system is built beside the old question ledger, and nothing calls it yet: changes 1 to 5 hold the core, the commands, the Inbox reader, the hooks, the proposer, the search and the outputs. Until every skill, hook and doc moves to them, runs still write `questions.yaml` and `run.yaml`, the owner's Inbox activity and the agent's choices are still lost, and two tools do one job. This change is the reconcile pass. It runs once the Ship change is released, because the Build, Verify and Ship changes add features to the old tool in the meantime, and those have to be carried over.

## What Changes

- **BREAKING** The old tool `skills/ledger/` and its tests are removed. `ledger.py`, `questions.yaml` and `run.yaml` are no longer written; a run keeps `log.jsonl` in its run folder.
- A converter, `context-convert`, turns an old ledger into a log, once; it is proven on copies and in a live trial in a scratch repo, and no run at work is converted in this change. Archived ledgers and the Inbox saves are not converted, and the old files stay as they were.
- Every skill, command text, hook and doc moves to the new commands: the grilling and Idea files, the build and slice build, the owner gates, the Inbox skill, the chief of staff, research, prototype and domain modeling, and the reference docs. The ledger skill gives way to `idea-to-code:context`.
- Verify keeps its finding records and the debt log as the Verify change built them: the debt log is the one list of leads. For each lead and each item outside the change that gets a debt entry, the session writes a note in the run's log, a `lead` record that names the entry, so that a resumed session and a later Analyse-and-Learn skill see it. The note has no state.
- The lead list of change 5 goes: `context-print leads` with its cards and `docs/leads.md`, the states of a lead, the match of a lead card in the Inbox reader, and `context-output issue`. The resume print lists the notes.
- `hooks/compaction.py` finds the run of a session by the log, and the text after a compaction names the resume print.
- The features that the Build, Verify and Ship changes (and the workspace and reporting changes) added to the old tool are ported to the log. The four commands that the PR rewrite added move into the context commands: `context-print name` checks a run name, `context-print block` prints the box of a pull request, and the thread and the part of a run are `event` records of the kinds `thread` and `part`. `context-record add critical` takes a criterion of the project's test strategy, as `ledger.py critical add` does.
- The multi-choice card that #73 added to the old tool (`ask --multi`) moves into the context commands: a card is a `question` of the kind `multi`, answered with its picks, printed as a `:::question-multi` block and in the decisions print, read from the Inbox and converted from an old ledger. A one-call ask command (emil-jacero/idea-to-code#78) is out of scope.
- The capture hooks take a test setting, `CONTEXT_BUDGET_FACTOR`, that widens their budgets, so the tests that check what a hook records do not fail on a busy machine; the budget tests keep the real budgets, and the timeouts of the hook config stay.
- No test reads the prose of a skill: the skill text is checked by verify's reader and the live trial, and a new check of the tree check fails any skill, hook, reference doc or `README.md` that names `ledger.py`, `questions.yaml`, `run.yaml` or `idea-to-code:ledger`. The word test that the build wrote before it stopped, `maintainer/test_context_skill_text.py`, is removed.
- The specs `ledger-tool` and the ledger parts of `question-ledger` are removed; the specs of the Idea phase, the run folder, the side steps, the unknowns, the evidence for writers, the slice build, the compaction hooks, the chief of staff, the run autonomy and the plugin release are modified to say the log.
- The check script accepts `global.capture.proposals` (moved here from change 4, so that the key and its version land together), and the config version is raised to the next free one for it, with a step of the migration program, a section of the migration guide and a record of the version.
- One live trial of a whole run on the new commands.

Out of scope: any new record type or hook, and any command beyond what the old tool already did; the conversion of archived ledgers; the merge and the release of the six changes.

## User stories

- As the owner, I want every run I have at work to keep its questions, answers and decisions after the move, so that no session starts from nothing.
- As the owner, I want the Verify end report to list every finding that was not acted on, so that I choose what to do with each.
- As an agent, I want one skill and one set of commands for the record of a run, so that I write and read it the same way in every phase.
- As a maintainer, I want the old ledger, its tests and its specs gone, so that one tool holds the rule of the record.

## Capabilities

### New Capabilities

- `context-convert`: the converter that turns the old ledger and run file of a run at work into a log, the part of a cut run included.
- `context-skills`: what the skills and docs say once they use the context commands: the one skill, the events of a step, the rules of the grill and the write stage, the gates, the Inbox, the lead notes of Verify, the ported features, the removal of the old tool, the docs and the live trial.

### Modified Capabilities

- `ledger-tool`: every requirement removed.
- `question-ledger`: the requirements that name the ledger removed and added again for the log; the others modified.
- `idea-phase`, `run-folder`, `side-steps`, `unknowns`, `evidence-for-writers`, `slice-build`, `compaction-hooks`, `chief-of-staff`, `plugin-release`: requirements modified to say the log.
- `run-autonomy`: the tool requirement removed and the rule text added.
- `context-leads` (change 5): a lead becomes a note with an optional debt id and no state; the requirements of the list, the cards, the card match and the open leads removed; the resume print lists the notes.
- `context-output` (change 5): the two requirements of the issue text removed.
- `config-migration`: a requirement for the capture step.
- `tree-check`: the check of the old ledger tool added, and the list of what the tree check fails on modified.
- `plannotator-inbox`, `pull-request`: the thread and the box of a pull request come from the log and `context-print block`, and `context-print cards` prints the `:::question-multi` block.
- `context-print` (change 1): ADDED the prints `name` and `block`, and the card in `cards` and `decisions`.
- `context-log` (change 1): ADDED the `event` kinds `thread` and `part`, and the second look on the picks of a card.
- `context-record` (change 1): ADDED the multi-choice card and its answer with picks.
- `context-inbox` (change 2): ADDED the match of a ticked card and the fault of an unclear card.
- `context-capture` (change 4): ADDED the test setting that widens the budgets.
- `context-convert` (this change): an old card becomes a card.
- `project-config`: ADDED the key `global.capture.proposals`.

## Impact

- Files: `skills/ledger/` removed; `skills/context/` gains the converter and loses the lead list, the lead cards, their match in the Inbox reader and the issue text (`context-print.py`, `context-inbox.py`, `context-output.py`, the core and the type file `lead`); the files under `skills/grilling/`, `skills/idea/`, `skills/build/`, `skills/slice-build/`, `skills/verify/`, `skills/owner-gate/`, `skills/inbox/`, `skills/chief-of-staff/`, `skills/research/`, `skills/prototype/` and `skills/domain-modeling/`; the files under `skills/pr/`, `skills/debt/` and `skills/ship/`, and `skills/chief-of-staff/start_worker.py`; `hooks/compaction.py`; `skills/setup/` (step, guide section); `maintainer/check_tree.py` (the check of the old ledger tool); the tests under `maintainer/`; the docs under `docs/reference/`, `GLOSSARY.md` and `README.md`.
- Config: a new config version and a record under `maintainer/fixtures/setup-version/`, as `AGENTS.md` asks.
- Systems: no run at work on the owner's machine is converted now; a run gets its `log.jsonl` later, when it resumes on the released plugin.
