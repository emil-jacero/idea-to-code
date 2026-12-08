# Design

## Context

The build runs `openspec instructions apply --change <change> --json` in its step 2 and reads only `state`. The answer also holds `context` (the `context:` block of `openspec/config.yaml`), `contextFiles` (the planning files per artifact), `operationGuidance` (the `operations.apply.guidance` lines) and each task with `sourcePath`, `line` and `done` (checked on OpenSpec 2.1.1). The writers get fixed paths of the change folder, and hand back only for five kinds of owner decision. Step (g) ticks every box of a slice on a green test run.

A refine (`/idea-to-code:idea <change>`) works only until the first tests commit. This rule and the Idea phase come from the change `merge-explore-propose`, which is not archived yet; this change is written on its branch and must be archived after it.

Setup sets all twelve OpenSpec workflows in the global OpenSpec config, so `openspec init` and `openspec update` generate twelve skills into the repo, apply among them. The workflow list has no per-repo form. A test with an isolated config showed that `openspec update` removes skills the list leaves out, from the repo and from the machine-wide `<home>/.agents/skills`.

## Goals / Non-Goals

**Goals:**
- A design flaw found during the build goes back to the Idea phase, and the closed slices stay.
- A ticked task is a done task, by the writer's report and by the CLI.
- The writers follow the project context of OpenSpec.
- The owner sees each closed slice on the checklist.
- Apply is not in the skill list of a set-up repo, and no other repo changes.

**Non-Goals:**
- Copying OpenSpec's skills into the plugin.
- Changing the global OpenSpec workflow list.
- A lighter build for small changes.

## Decisions

### A design flaw is a sixth hand-back, in four cases

A writer hands back a design flaw when the Seam does not exist or cannot hold the tests, when two requirements or scenarios contradict, when a task needs a requirement changed, or when the slice needs code from a later slice. Four checkable cases keep the writer from handing back on taste. The other way, any doubt judged by the writer, was not chosen: it would stop builds on style.

### A refine works on a part-built change

The build stops on the flaw with the event `stopped`, and the refine of the Idea phase takes the change from there. A slice with a code commit is closed: the refine keeps its block, its tasks and its commits, and a change it needs becomes a fix slice. The refine rewrites the open slices and applies the plan gate again; the build then resumes at the first open slice. Two other ways were weighed. A fix inside the build (one question, an in-place edit of the plan) has no grill, no claim check and no plan gate. A restart that reverts the open slice's tests commit reverts history, and the closed slices would still need the rule.

### A Refine-Of trailer voids the old tests of an open slice

The refine's plan commit carries the trailer `Refine-Of: S<n>`, the slice where the flaw stopped the build. Resume (`CHECKS.md`) reads trailers only. It treats each tests commit of an open slice below the newest `Refine-Of` commit as void, and starts that slice at the test writer. The test writer gets the old test paths of that slice, and replaces or deletes those tests, so the old red tests do not stay in the tree. Comparing commit dates was not chosen: Resume never reads anything but trailers.

### At run the refine and the resumed build start by themselves

At the autonomy `run`, the session starts the refine after a design-flaw stop, and resumes the build after the plan gate, with no word of the owner. The grill and the plan gate still wait for the owner. At `step`, the session names `/idea-to-code:idea <change>` and stops. This is the owner's rule for `run`, written into `AUTONOMY.md`. Waiting for the owner to type the command at `run` was not chosen: the owner asked the session to go on by itself.

### No silent narrowing, and a place for each task

The code-writer brief forbids dropping, narrowing or deferring a task or a specified behaviour; such a need is a scope hand-back. Its report already says where each task is done. At (g), the session ticks only a task whose place it finds in the report; a missing place goes to one fresh code writer, and a second miss stops the build, as the other failures of `FAILURES.md` do. A ban in the brief with no check at (g) was not chosen: the tests do not cover a task such as a doc or a config line.

### The CLI checks the ticks before the code commit

After the ticks and before the code commit, in a shell call of its own, the session runs `openspec instructions apply --change <change> --json` and checks that each task of the slice reads `done`. On a task that does not, it corrects the box at `sourcePath` and `line` once, then stops with a question. The owner asked for the check after each code commit; it runs before the commit instead, so that a bad tick never lands in a commit, because the flow never amends.

### The writers get the context of the CLI; the guidance stays with the session

Each brief holds the `context` text and the `contextFiles` paths of the CLI in place of fixed paths, so a repo with another schema or an OpenSpec store builds too. `operationGuidance` is about the branch, the commits and the push, which only the session does, so it stays with the session. The apply guidance of `examples/openspec-config.yaml` and of this repo's config spoke to OpenSpec's apply skill, which setup now deletes; it becomes guidance for the build.

### Setup deletes seven skills in the repo only

After `openspec init` or `openspec update`, setup deletes `openspec-apply-change`, `openspec-ff-change`, `openspec-onboard`, `openspec-bulk-archive-change`, `openspec-new-change`, `openspec-continue-change` and `openspec-update-change` from `.agents/skills/` and `.claude/skills/`. It keeps explore, propose, verify-change and archive-change, which the flow loads, and sync-specs, which archive uses. Setup commits nothing, so it lists the deleted folders for the owner. The guard line of the build stays in the repo guide. Cutting the global workflow list was not chosen: it removes the skills from every repo on the machine and from `<home>/.agents/skills`. Doing nothing was not chosen: apply would stay next to build.

### The check script warns when a deleted skill is back

`openspec update` brings the seven folders back. `check_config.py`, which every step command runs at its start, prints a warning that names each folder that is back and `/idea-to-code:setup`, and still exits 0. A failure would block every run after an update; a note in setup's report alone relies on memory. The guard line covers the time until setup runs.

### Progress on the checklist

With Plannotator on, the run's checklist holds one step per slice, `Build: S<n>`: doing from its first tests commit, done at its code commit with the hash in the note. The message of a closed slice carries the progress line `S<n> of <total> done · <done>/<all> tasks`, with the counts of the CLI. When the slice steps and the other steps would pass the twelve steps of a checklist, one step `Build` carries the progress line in its note instead. A single `Build` step for every change was not chosen as the default: progress in a note shows no tick per slice.

### The trial

A trial in a scratch repo runs setup, then one small change through idea, build and verify in headless sessions, with a design flaw planted in its second slice. The findings go to `evidence/trial.md` of this change, which `maintainer/test_trial_record.py` reads, as for the change `merge-explore-propose`. A trial of setup alone was not chosen: the loop back and the tick check are behaviour that sentence tests cannot show.

## Risks / Trade-offs

- [The other branch is still rewriting `slice-build`, `build`, `idea` and `inbox`] → the build merges `build/merge-explore-propose` again before its first tests commit.
- [This change removes requirements that `merge-explore-propose` adds] → this change is archived after that one.
- [The refine of a part-built change is the largest edit] → its rules are pinned by sentence tests, and the trial runs it once with a planted flaw.
- [A writer hands back a flaw that is not one] → the four cases are checkable, and the owner answers the grill of the refine.
- [The trial needs Plannotator running for the checklist part] → the trial records which parts ran.

## Slices

### S1: Setup deletes the unused OpenSpec skills

Delivers: the setup-command scenarios A fresh repo and Other repos stay as they are, and the project-config scenario An update brought apply back.
Seam: the skill text of `skills/setup/`, read by unit tests under `maintainer/`, and the command line of `skills/setup/check_config.py`, run on a temporary repo
Depends on: none
Done when: the text tests find the seven deleted skills, the five kept skills, the unchanged global list and the guard line in setup, and `check_config.py` on a temporary repo with `.claude/skills/openspec-apply-change` prints a warning naming that folder and `/idea-to-code:setup` and exits 0

### S2: The writers get the context of the CLI

Delivers: the slice-build scenario The brief of a writer.
Seam: the skill text of `skills/slice-build/` and `skills/build/`, and `examples/openspec-config.yaml`, read by unit tests under `maintainer/`
Depends on: none
Done when: the text tests find `context` and `contextFiles` among the inputs of both briefs, `operationGuidance` with the session, and no line addressed to OpenSpec's apply skill in the example config

### S3: Ticks the CLI confirms, and no silent narrowing

Delivers: the slice-build scenarios A task with no place in the report, The second miss and The CLI cannot read a tick.
Seam: the skill text of `skills/slice-build/` (`SKILL.md`, `BRIEFS.md`, `FAILURES.md`), read by unit tests under `maintainer/`
Depends on: S2
Done when: the text tests find the ban on narrowing in the code-writer brief, the tick of a task only with its place, the one retry and the stop, and the CLI check before the code commit with its one correction and its stop

### S4: A design flaw goes back to the Idea phase

Delivers: the slice-build scenarios The seam does not exist, Two scenarios contradict, A slice needs later code and A flaw in the second slice; the idea-phase scenarios A parked change is refined, A design flaw in the second slice and The flaw touches a closed slice; the question-ledger scenarios A refine after a changed claim and A refine after a design-flaw stop; and the run-autonomy scenarios A flaw at run and A flaw at step.
Seam: the skill text of `skills/slice-build/`, `skills/build/`, `skills/idea/` and `skills/grilling/AUTONOMY.md`, read by unit tests under `maintainer/`
Depends on: S3
Done when: the text tests find the six hand-back kinds with the four cases of a flaw, the stop of the build, the refine of a part-built change that keeps the closed slices, the `Refine-Of` trailer that Resume reads, and the refine that starts by itself at `run`

### S5: Progress on the checklist

Delivers: the slice-build scenario The second of four slices closes, and the plannotator-inbox scenarios A change with four slices and A change with too many slices.
Seam: the skill text of `skills/inbox/` and `skills/slice-build/`, read by unit tests under `maintainer/`
Depends on: S4
Done when: the text tests find the step `Build: S<n>` with its states and its hash, the fallback to one `Build` step past twelve, and the progress line in the message of a closed slice

### S6: The trial

Delivers: a run of every part of this change in a scratch repo: the five kept skills after setup, the warning after an update, a planted flaw in S2 that stops the build, a refine that keeps S1, a resumed build that writes S2's tests again, the CLI tick check, and the checklist steps per slice.
Seam: the trial record `openspec/changes/build-apply-lessons/evidence/trial.md`, read by `maintainer/test_trial_record.py`
Depends on: S1, S5
Done when: `evidence/trial.md` records each part with its outcome, and `maintainer/test_trial_record.py` passes on it
