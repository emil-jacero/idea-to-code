# Proposal

## Why

Ship is the last phase of the flow, and it has no command, no skill and no stages of its own: it is a section of the pull request skill and the last stage of verify. The owner reviews the built result at the end of verify, and that review is shown only when a criterion holds. An approval there is bound to no commit, so a later commit can ride on it unseen. The session archives the change before it pushes, so a red check of the host meets a change that is already archived. And nothing looks at a default branch that moved under the change: the last two changes each needed a merge of main, made by hand, after the owner had approved.

This change is the last of the five that came out of the review of the phases. The owner decided its shape in the thread "Phases review: Ship".

## What Changes

- **A fourth step command**, `/idea-to-code:ship <change>`, with a skill of its own that holds four stages: Final review, Push and checks, Archive, Ready and merge. At the autonomy `run` the session starts it by itself after a passed verify. At `step` verify names it.
- **The result gate moves to Ship.** It keeps its name, its switch `repo.gates.result` and its record in `gates.json`, and becomes the first stage of Ship, the final review. Verify then has five stages and ends at its verdict.
- **The owner sees the final review for every change** whose gate is on. The criteria of the gate no longer decide whether the owner looks. They decide what the overview puts first.
- **An approval covers one commit.** The record of the gate names the commit that the review showed. A later commit brings a review of the new commits only. The commits that Ship makes itself (the record of the gate and the archive commit) and a merge of the default branch with no conflict need no review.
- **A comment of the final review takes one of three roads.** A change to code, a test or a doc goes back to verify as a finding. A new or changed requirement goes back to the Idea phase as a refine of the built change, and the changed plan passes the plan gate. A requirement that the owner puts off becomes a card on the Board.
- **Ship pushes, then waits for the checks of the host, then archives.** A red check sends the change back to verify as a finding, while the change is still active. With no check, Ship says so and goes on. Ship waits again after the push of the archive commit, and marks the draft ready only then.
- **Ship tests the merge with the default branch** before the push and before the archive. A conflict becomes a finding: one writer resolves the conflicted files in a round of its own, a pass of verify checks the merge, and the owner reviews only the resolution. A branch that is only behind needs nothing.
- **A new tool, the ship tool**, answers four questions by its exit code: did verify pass on what the branch holds, what is unseen since a commit, does the branch merge with the default branch, and what do the checks of the host say.
- **The record tool takes two new checks**, `host_check` and `merge`, whose records need no place. The runner takes the four stages of Ship. The ledger tool takes the step `ship`. The tree check takes a fourth step command.
- **The word number of a pull request body is an indicator.** Over it, the session says so with the count and goes on. The session writes the body by the template of the pull request skill, apart from the review.

Out of scope:

- The form of the final review: its chapters, their order and its pictures. The review is written as the result gate is written today, and the run "Guided Review" gives it its form later, as a change of its own.
- A key of `i2c.yaml` for the wait on the checks. The wait is fixed, and Ship stops and tells the owner when the checks still run.
- A host other than GitHub. In such a repo Ship asks the owner whether the checks are green.
- A merge of the default branch into a branch that is only behind.

## User stories

- As the owner, I want one command that takes a verified change to a pull request that is ready, so that I can start the last phase as I start the others.
- As the owner, I want to review the result of every change, so that no change reaches a ready pull request on the judgement of a criterion.
- As the owner, I want my approval bound to the commit that I saw, so that nothing that came later is marked ready on it.
- As the owner, I want a red check of the host to send the change back to verify before the archive, so that the fix is made on a change that is still active.
- As the owner, I want a conflict with the default branch resolved by a writer and shown to me as the resolution only, so that I do not review the default branch again.
- As the owner, I want a requirement that I add in the final review to pass the plan gate, so that I read the changed plan before it is built.

## Capabilities

### New Capabilities

- `ship-phase`: the step command of Ship with its four stages, the final review and the commit that an approval covers, the roads of a comment, the wait for the checks of the host, the merge test, and the ship tool.

### Modified Capabilities

- `verify-passes`: verify has five stages and ends at its verdict; a scoped pass reads the diff that the ship tool gives.
- `fix-rounds`: a finding of Ship starts a round of its own; the route for a merge; a doc comment of the owner takes the route of the docs.
- `finding-records`: two new checks, whose records need no place.
- `run-autonomy`: what the session does after a passed verify, where the result gate is applied, and the step that holds write work.
- `plannotator-inbox`: the result gate is applied by Ship; four step commands.
- `idea-phase`: a requirement of the final review is a road into a refine.
- `pull-request`: the order of Ship, the word number as an indicator, and the merge by the agent.
- `command-runner`: the stages that the runner takes.
- `ledger-tool`: the step and the phase `ship`.
- `run-folder`: the events of a fourth step.
- `tree-check`: a fourth step command, and one more folder under `skills/`.
- `project-config`: the result gate at Ship, the word number, and four step commands.
- `chief-of-staff`: four step commands, and what a worker does at the end of a run.
- `sub-agent-models`: the size of the writer that resolves a merge.
- `workflow-docs`: the reference of verify in five stages and of Ship in four, with their stage maps.

## Impact

- New: `skills/ship/SKILL.md`, `skills/slice-build/ship.py`, `maintainer/test_ship_tool.py`.
- Changed tools: `skills/slice-build/findings.py`, `skills/slice-build/runner.py`, `skills/ledger/ledger.py`, `maintainer/check_tree.py`.
- Changed skill texts: verify, owner-gate, pr, the fix round and the briefs of the readers in slice-build, the autonomy and the run rules in grilling, idea, inbox, ledger, and each skill that names the three step commands.
- Changed documents: the reference of verify, of Ship and of setup, the overview, the README, the glossary, the walkthrough page and three diagrams.
- No key of `i2c.yaml` changes, and the version of the config stays.
- A change that is verified and not shipped when this change is merged is shipped with the new command. A record of the result gate from before, which names no commit, still counts as an outcome.
