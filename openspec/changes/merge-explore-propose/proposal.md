# Proposal

## Why

Explore and propose are two step commands with a boundary that states its rules twice: propose already asks seams and owner decisions, runs side steps and writes ledger entries, so it holds a small explore. In 3 of the 9 runs that went from explore to propose, propose stopped on a changed claim and sent the run back to explore. The owner wants one phase that starts from the idea and ends with a proposal that the owner reviews at the plan gate. The proposal is committed and can wait: the build starts right away or later, and a parked change can be picked up and refined.

The last phase, "Pull request and archive", gets a short name, so the flow reads Idea, Build, Verify, Ship.

## What Changes

- **BREAKING** Explore and propose become one phase, **Idea**, with one step command, `/idea-to-code:idea`. The commands `/idea-to-code:explore` and `/idea-to-code:propose` are removed with no pointer.
- The Idea phase grills, then writes. Its write stage starts when the grill's stop rule ends the questions and no ledger entry is open. There is no stop between the grill and the write: the plan gate is the only stop. The text of the write stage lives in its own file of the idea skill.
- The fast path of propose becomes the same phase with a grill that has no question. Its four checks go. The stop for a design question before the grill stays.
- A claim whose mark changed no longer stops the step. It opens one entry in the grill of the same session.
- The write stage adds one claim per requirement that the change modifies, with the spec file as its source, so a later pick-up sees when another change rewrote that requirement.
- After the plan gate approves, the change folder is committed on the change's own branch, the branch is pushed, and a draft pull request is opened. **BREAKING** The push rule changes: this one plan commit may be pushed before the result gate.
- The plan gate has two approvals: approve and build, or approve and park. A parked change ends the walk at every autonomy.
- The build checks the claims of the change before its first slice. A changed mark sends the change to a refine and starts no slice.
- `/idea-to-code:idea <change>` refines a written change until its first tests commit: it reads the ledger in the change folder, reopens the grill for what changed, rewrites the files and applies the plan gate again.
- The ledger tool gets a command that exits 1 while an entry is open. The write stage runs it first. `event`, `ask`, `choice` and `replace` take the step `idea` in place of `explore` and `propose`; a `run.yaml` with `explore` and `propose` events from earlier runs still parses and resumes.
- **BREAKING** The last phase, "Pull request and archive", is renamed **Ship**. No command starts it. Its pull request stage marks the draft pull request ready for review instead of opening one.
- The reference goes from five phases to four. `explore.md` and `propose.md` become `idea.md`, and `pull-request-and-archive.md` becomes `ship.md`. The stage diagrams and the path diagrams are redrawn, and the walkthrough page `workflow.html` shows one Idea screen and a Ship screen. The README follows.
- `GLOSSARY.md` gains the terms Idea, Parked change, Refine and Ship.

Out of scope: the runbook road of the change `runbook-road`, which still names explore and propose and is refreshed when it is picked up; the wider research rule of the run `wider-research-rule`, which starts after this change is merged; a pointer command for the removed commands.

## User stories

- As an owner, I want one command that takes my idea to a reviewed proposal, so that I am not sent back between two steps.
- As an owner, I want the plan gate to be the only stop after the grill, so that the run does not wait on me twice.
- As an owner, I want to approve a plan and park it, so that I can build it later from any session.
- As an owner, I want a parked change to show me when its facts changed, so that a stale plan is refined before it is built.
- As an owner, I want the docs and the walkthrough to show the four phases, so that they match the commands I type.

## Capabilities

### New Capabilities

- `idea-phase`: the one step command of the Idea phase, the grill before the write, the write stage that waits for a settled ledger, the change's own branch, the plan commit and the draft pull request, the refine of a written change, and the resume of older runs.

### Modified Capabilities

- `workflow-docs`: four phases in place of five; `idea.md` and `ship.md` in place of `explore.md`, `propose.md` and `pull-request-and-archive.md`; the stage diagrams, the path diagrams and the screens of the walkthrough.
- `question-ledger`: a changed claim opens a grill entry in place of a stop; the claim check at pick-up by the build; one claim per modified requirement.
- `ledger-tool`: the command that refuses while an entry is open; the step `idea`; old events still read.
- `run-folder`: the run folder, its rename and the move of the ledger happen in the Idea phase.
- `side-steps`: side steps run in the Idea phase.
- `run-autonomy`: what starts after the Idea phase and after the plan gate; approve and park ends the walk.
- `chief-of-staff`: a worker runs the Idea phase up to the plan gate.
- `docs-site`: the published pages of the four phases.
- `project-config`: the step commands that run the check script and convert the old places.
- `plannotator-inbox`: the name that follows the rename in the write stage, the park question of the plan gate, and the messages of a run that ends at the pull request marked ready.
- `setup-command` and `harness-support`: the command that starts a run.

## Impact

- New: `skills/idea/SKILL.md` and its write-stage file. Removed: `skills/explore/` and `skills/propose/`.
- Changed skills: `skills/slice-build/` (claim check at pick-up, the change folder is already committed), `skills/build/`, `skills/owner-gate/` (two approvals, the plan commit and the draft pull request, the push check), `skills/pr/` (mark the draft ready), `skills/grilling/` (`RUN.md`, `LEDGER.md`, `AUTONOMY.md`), `skills/ledger/` (`ledger.py` and `SKILL.md`), `skills/worker/`, `skills/chief-of-staff/`, `skills/inbox/`, `skills/setup/`, `skills/domain-modeling/`, `skills/research/`, `skills/prototype/`.
- Docs: `docs/reference/`, `diagrams/`, `workflow.html`, `README.md`, `GLOSSARY.md`, `profiles/TEMPLATE.md`.
- Tests and checks: `maintainer/check_tree.py`, `maintainer/test_ledger.py`, the skill text tests under `maintainer/`, and one trial slice in headless sessions on a scratch repo.
- Runs in work that hold `explore` or `propose` events resume in the Idea phase from their ledger.
- A session or a note that types `/idea-to-code:explore` or `/idea-to-code:propose` gets an unknown command. The release is a major one, and the pull request title carries `!`.
