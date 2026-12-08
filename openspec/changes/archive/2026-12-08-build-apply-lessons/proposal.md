# Proposal

## Why

OpenSpec's apply skill holds five guards that the build of the flow does not have: it stops on a design issue, it never narrows specified behaviour in silence, it reads the project context of the CLI, it checks each tick against the CLI, and it shows progress. The build already fetches the data for these guards (`openspec instructions apply --json`) and uses only its state. Apply itself is still generated into each repo, where it sits in the skill list next to `/idea-to-code:build` and only a guard line in the repo guide keeps a request in words away from it.

## What Changes

- Setup deletes, in the repo only, the seven generated OpenSpec skills that the flow never loads: apply-change, ff-change, onboard, bulk-archive-change, new-change, continue-change and update-change. It keeps explore, propose, verify-change, archive-change and sync-specs. The global OpenSpec config and other repos stay as they are, and the guard line in the repo guide stays as the backup. This repo gets the same delete.
- The check script warns, and still passes, when one of the seven folders is back after an `openspec update`, and names `/idea-to-code:setup`.
- A writer hands back a design flaw, in four checkable cases, as a sixth kind of hand-back. The build then stops, and the change goes back to the Idea phase: a refine now works on a part-built change. It keeps the closed slices, rewrites the open ones, applies the plan gate again, and the build resumes at the next open slice. At the autonomy `run`, the session starts the refine and the resumed build by itself.
- The code writer never drops, narrows or defers a task or a specified behaviour; the session ticks a task only when the writer's report says where it is done.
- Before each code commit, the session checks the ticks with `openspec instructions apply --json`.
- Each writer gets the project context and the context files that the CLI returns, in place of fixed paths. The apply guidance of the example config becomes build guidance.
- The run's checklist in the Inbox holds one step per slice, `Build: S<n>`, and the message of a closed slice carries a progress line.
- A trial in a scratch repo runs setup and one change through idea, build and verify, with a design flaw planted in its second slice.

## User stories

- As the owner, I want a design flaw found during the build to come back to me as a refine, so that the plan stays the one I approved.
- As the owner, I want apply out of the skill list of my repo, so that a request in words cannot start it.
- As the owner, I want other repos that use OpenSpec left as they are, so that setup of one repo changes no other.
- As the owner, I want a ticked task to mean a done task, so that verify and archive count the right work.
- As the owner, I want to see each closed slice on the checklist, so that I know where the build is.

## Capabilities

### New Capabilities

- `slice-build`: the build of a change, slice by slice: the hand-backs of the writers, the inputs of the writers, the ticks of the tasks and the progress of the build.

### Modified Capabilities

- `setup-command`: setup deletes the unused generated OpenSpec skills in the repo.
- `project-config`: the check script warns when an unused OpenSpec skill is back.
- `idea-phase`: a refine works on a part-built change, after a design-flaw stop. This capability is added by the change `merge-explore-propose`, which must be archived first.
- `question-ledger`: the idea command refines a part-built change; also added by `merge-explore-propose`.
- `run-autonomy`: at `run`, the session starts the refine after a design-flaw stop, and the build after its plan gate.
- `plannotator-inbox`: the checklist step per slice and the progress line of a closed slice.

## Out of scope

- Copying OpenSpec's skills into the plugin: their text follows the CLI version, and every template changed between OpenSpec 2.1.1 and 2.3.0.
- Changing OpenSpec's global workflow list.
- A light path for small changes that skips the two writers per slice.

## Impact

- Skills: `setup`, `slice-build` (`SKILL.md`, `BRIEFS.md`, `FAILURES.md`), `build`, `idea`, `grilling/AUTONOMY.md`, `inbox`.
- Script: `skills/setup/check_config.py`.
- Example: `examples/openspec-config.yaml`.
- This repo: the seven skill folders under `.agents/skills/` and `.claude/skills/`, and `openspec/config.yaml`.
- Tests: sentence tests under `maintainer/`, and the trial record read by `maintainer/test_trial_record.py`.
- Docs: the reference documents under `docs/reference/` that describe setup and the build.
