# Design

## Context

See proposal.md, Why. The state today:

- Two step commands, `skills/explore/SKILL.md` and `skills/propose/SKILL.md`, hold about 4,300 words together. Propose repeats parts of explore: it asks seams and owner decisions, runs side steps and writes ledger entries.
- A claim whose mark changed stops propose before it writes (`openspec/specs/question-ledger/spec.md`, "A claim whose source changed is looked up again"). In 3 of 9 runs this sent the run back to explore.
- The change folder stays uncommitted until the first commit of the build (`skills/slice-build/SKILL.md`). The build creates the working branch. Nothing is pushed before the result gate (`skills/grilling/AUTONOMY.md`, `skills/owner-gate/SKILL.md`, the `run-autonomy` spec).
- Build and verify check no claim.
- The reference holds nine documents with five phase documents; `maintainer/check_tree.py`, `maintainer/check_page.py` and `maintainer/build_site.py` hold the phase names, the document list and the screen ids in constants. 29 files under `maintainer/` name explore or propose.
- The autonomy ladder (`skills/grilling/AUTONOMY.md`) starts propose after explore at `run`, and the build after the plan gate.

## Goals / Non-Goals

**Goals:**

- One step command from the idea to a reviewed, committed change.
- A plan that can wait, on its own pushed branch, and be refined.
- Docs, diagrams, walkthrough and glossary that name four phases: Idea, Build, Verify, Ship.

**Non-Goals:**

- A pointer for the removed commands.
- A command for Ship.
- The refresh of the change `runbook-road`, and the research rule of the run `wider-research-rule`.
- A test of a resume across plugin versions beyond one old run in the trial.

## Decisions

### One phase named Idea, with one command

Explore and propose become the Idea phase, started by `/idea-to-code:idea`. The flow then reads Idea, Build, Verify, Ship, as the plugin's name begins. Not chosen: keeping the name explore, because the phase now writes the change, which explore never did. The cost of the name: the command reads `/idea-to-code:idea`, and `ledger.py idea` already names the rewrite of the idea text; the two meet in no command line.

### Three step commands, and no pointer for the old ones

The step commands are idea, build and verify. `/idea-to-code:explore` and `/idea-to-code:propose` are removed with no pointer; the owner saw no need for one. Not chosen: a pointer command for one release. The release is a major one.

### The grill, then the write, with no stop between

The grill runs as explore's did. When its stop rule ends the questions, the write stage starts in the same session. The plan gate is the only stop after the grill. Not chosen: a stop to read the decisions before the write; it costs 4 to 16 minutes of waiting per run, and a wrong decision caught at the plan gate costs 3 to 11 minutes of rework. The stop for a design question before the grill stays: four runs used it.

### The write stage in its own file

`skills/idea/SKILL.md` holds the start, the facts and the grill. `skills/idea/WRITE.md` holds the write stage, read when the grill ends. Not chosen: one long file; a file read at its stage keeps the start short, as `SEAM.md` does for the seams.

### A ledger command guards the write stage

`ledger.py settled --run <run folder>` exits 0 when no entry is open, and exits 1 with a list of the open entries. It writes nothing. The write stage runs it first, and goes back to the grill on exit 1. Not chosen: a rule in prose only; an agent holds a hard stop better than a not-yet, and the tool already reads every entry.

### The fast path is a grill with no question

A small decided change goes through the same phase. Its grill asks no question; the facts, the claims and the seams are still written. The four checks of the fast path go. Not chosen: a second road for small changes; propose already asked seams and owner decisions on the fast path.

### A changed claim opens a grill entry

A claim whose mark changed opens one entry in the grill of the same session: what the changed fact means for the entries that rest on it. Not chosen: the stop of today; in one run the stop cost 30 minutes for a 12-second check.

### One claim per modified requirement

The write stage adds one claim for each requirement that the change modifies, with the spec file as its source. A modified requirement replaces the whole text at the archive, so a delta written on old text would drop what another change added. The claim check already lists a claim whose source file changed.

### The change's own branch, from the write stage on

The write stage creates or switches to the branch named after the change, unless the repo's apply guidance names another form. The rule that the build holds today moves here unchanged; the build then finds the branch. Not chosen: the build creates the branch; the plan commit needs it first.

### The plan commit before the gate, the push and the draft after it

The write stage commits the change folder on the branch, and the plan gate reviews the diff of that commit. Changes asked at the gate are further commits. When the gate has its outcome, the session pushes the branch and opens a draft pull request, at every autonomy. The push rule becomes: nothing but the plan commits is pushed before the result gate has its outcome. Not chosen: a pull request on main for the plan (two merges per change, and terms and decision records would reach main before their code), or a local branch only (the parked plans exist on one computer only).

### Approve and build, or approve and park

At `run`, when the owner looks at the plan gate, the gate carries one question beside its review: build now, or park. An unanswered question counts as build now. Park ends the walk at every autonomy. At `step` the Idea phase ends by naming `/idea-to-code:build <change>` and starts nothing, so the change waits anyway. A plan gate that is off at `run` starts the build. Not chosen: a second question after the gate, which would be a second stop. This is an assumption for the plan gate: the owner has not seen the form of the question.

### The build checks the claims at pick-up

Before its first slice, the build runs `claims check` on the ledger in the change folder and looks each listed claim up again. A changed mark sends the change to a refine: the build writes no test and names `/idea-to-code:idea <change>`. Not chosen: the check in Idea only; a parked change can wait for weeks. An assumption: the owner was told and did not object.

### Refine with the Idea command

`/idea-to-code:idea <change>` on a written change reads the ledger in the change folder, reopens the grill for what changed, rewrites the files, commits them and applies the plan gate again. It holds until the first tests commit; after that the fix round of the build is the road. An assumption: the owner was told and did not object.

### The step name idea, and old runs resume

The ledger tool writes the step and the phase `idea`. It still reads `explore` and `propose` in old ledgers and old `run.yaml` files, and refuses them on a new write. A run started under the two phases resumes in the Idea phase from its ledger. An assumption: no test of a resume across versions exists yet; the trial runs one.

### Ship marks the draft ready

The last phase is named Ship. It archives the change, pushes the branch and marks the draft pull request ready for review. The `pr` skill opens the draft after the plan gate and writes its body; at Ship it updates the body and marks it ready. A run at `run` ends at the pull request marked ready. Not chosen: Publish (the word already names release publishing in the commit skill and the publish of the docs site) and Land. The name Ship meets the `/ship` command of the owner's setup in words only; Ship has no command.

### The reference in four phases

`docs/reference/` holds eight documents: `README.md`, `idea.md`, `build.md`, `verify.md`, `ship.md`, `other-roads.md`, `optional-parts.md` and `setup.md`. `idea.md` holds the stages of explore, then the write stages, with one `Test design` stage and its one `**Open:**` note. The stage maps become `idea-stages.svg` and `ship-stages.svg`; the path diagrams show four phases. The walkthrough has the screens `idea`, `build`, `verify` and `ship`. The site has 12 pages. The constants in `maintainer/check_tree.py`, `maintainer/check_page.py` and `maintainer/build_site.py` follow.

### The new words in the glossary

`GLOSSARY.md` defines Idea, Parked change, Refine and Ship, and `check_tree.py` checks that each stands there.

## Risks / Trade-offs

- [An agent writes the change before the grill ends] → `ledger.py settled` refuses while an entry is open, and the trial runs a real session through the grill.
- [A parked branch ages behind main] → the build checks the claims at pick-up, and one claim per modified requirement catches a spec that changed under it.
- [The draft pull request is visible before the plan is built] → it is a draft, its diff holds only the change folder and the files written from captures, and the owner reviewed it at the plan gate.
- [The breadth: 13 specs, about 30 skill files, 29 maintainer files, the docs and the page] → seven slices, each with its own seam; the slices of the skills come before the slices of the docs.
- [`runbook-road` names explore and propose in its deltas] → it is refreshed when it is picked up; its claims show the change.
- [The word count cap of the reference, 19,166 words] → `idea.md` replaces two documents and drops their repeats.

## Slices

### S1: The ledger tool

Delivers: the ledger-tool scenarios of this change: the command `settled`, the step and the phase `idea`, the refusal of `explore` and `propose` on a new write, and an old ledger and `run.yaml` that still pass `check`.
Seam: the command line of `skills/ledger/ledger.py`, run on a temporary run folder
Depends on: none
Done when: `ledger.py settled` exits 0 on a settled ledger and 1 with the open id on a ledger with one open entry, `event --step idea` passes, `event --step propose` exits 2, and the fixtures with old phases still pass `check`

### S2: The Idea skill

Delivers: the idea-phase scenarios The owner starts with an idea, No old command is left, The grill writes no file of the checkout, A design question stops before the grill, An open entry holds the write back, A settled ledger starts the write, The grill ends at step, A small decided change and A run that stopped in explore; and the scenarios of the question-ledger, run-folder, side-steps, project-config, setup-command and harness-support deltas.
Seam: the skill text of `skills/idea/` and of the skills that name the step commands, read by unit tests, plus `maintainer/check_tree.py`
Depends on: S1
Done when: the text tests find each rule of the grill and of the write stage and fail when its sentence is removed, no file under `skills/` names the old commands, and the tree check passes with `COMMANDS` holding build, idea and verify

### S3: The branch, the plan commit, the draft and the park

Delivers: the idea-phase scenarios The run starts on the default branch, The build picks up the branch, The plan gate waits and The plan gate has its outcome; and the scenarios of the run-autonomy, chief-of-staff and plannotator-inbox deltas.
Seam: the skill text of `skills/idea/WRITE.md`, `skills/owner-gate/`, `skills/pr/`, `skills/grilling/AUTONOMY.md`, `skills/worker/`, `skills/chief-of-staff/` and `skills/inbox/`, read by unit tests
Depends on: S2
Done when: the text tests find the plan commit before the gate, the push and the draft after it, the push rule with its one exception, the park question at `run` and its default, Ship marking the draft ready, and the run that ends at a pull request marked ready

### S4: Pick-up and refine

Delivers: the idea-phase scenarios A parked change is refined and The build has started, and the question-ledger scenarios of the claim check by the build.
Seam: the skill text of `skills/slice-build/`, `skills/build/` and `skills/idea/`, read by unit tests
Depends on: S2
Done when: the text tests find the claim check before the first slice, the refine that a changed mark names, and the refine that ends at the first tests commit

### S5: The reference in four phases

Delivers: the workflow-docs scenarios on the reference documents, the phase documents, their stage lists, the Test design note, the fixed sentences and the glossary.
Seam: `maintainer/check_tree.py`, run on the repo and on copies of the tree with one planted fault
Depends on: S3, S4
Done when: the tree check passes on the repo with eight reference documents and four phase documents, and fails on a copy that holds `propose.md`, on a copy whose `idea.md` holds two Test design stages, and on a copy whose `GLOSSARY.md` lacks Refine

### S6: The diagrams, the walkthrough and the site

Delivers: the workflow-docs scenarios on the stage maps, the overview diagram and the walkthrough screens, and the docs-site scenarios.
Seam: `maintainer/check_tree.py`, `maintainer/check_page.py` and the site build, run on the repo and on copies of the tree with one planted fault
Depends on: S5
Done when: the checks pass on the repo with four stage maps, four phase screens and 12 site pages, and fail on a copy that holds a `propose` screen or `propose-stages.svg`

### S7: Trial in headless sessions

Delivers: the idea-phase scenarios The grill writes no file of the checkout, An open entry holds the write back, The plan gate waits, The plan gate has its outcome and A run that stopped in explore, run in real sessions
Seam: headless sessions on a scratch repo with the plugin of this branch
Depends on: S2, S3, S4
Done when: one run goes from an idea through the grill to a plan commit, a push to a local bare remote and a parked change, one old run with explore events resumes, and the findings stand in `evidence/trial.md` of this change folder
