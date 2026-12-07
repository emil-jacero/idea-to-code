# Tasks

Load the `writing-for-agents` skill for each task that edits a file under `skills/`. Tests run with `python3 -m unittest`, and the tree check with `python3 -I -B maintainer/check_tree.py`. Each task that edits `docs/reference/` keeps the reference documents under the cap of 19,166 words.

## 1. The ledger tool

- [x] 1.1 In `maintainer/test_ledger.py`, add tests that run `skills/ledger/ledger.py` as a command on a temporary run folder, for the ledger-tool scenarios of this change: `settled` on a settled ledger, on a ledger with one open entry and with no `questions.yaml`; `event --step idea`; `event --step explore` and `--step propose` refused; `ask`, `choice` and `replace` with `--phase idea`, and with `--phase propose` refused; `check` on an old ledger and an old `run.yaml` that hold `explore` and `propose`
- [x] 1.2 In `skills/ledger/ledger.py`, add the command `settled`, take `idea` as the step and the phase of a new write, refuse `explore` and `propose` on a new write, and keep both valid when `check` reads a ledger or a `run.yaml`. Verify with the tests of 1.1, and keep the fixtures under `maintainer/fixtures/ledger/` that hold old phases
- [x] 1.3 In `skills/ledger/SKILL.md` and `examples/questions.yaml`, name the command `settled`, the step `idea` and the old values that still read; update `maintainer/test_ledger_skill.py`. Verify that `python3 -m unittest` passes

## 2. The Idea skill

- [x] 2.1 Add `maintainer/test_idea_skill.py`: text tests of `skills/idea/SKILL.md` and `skills/idea/WRITE.md` for the idea-phase scenarios The owner starts with an idea, The grill writes no file of the checkout, A design question stops before the grill, An open entry holds the write back, A settled ledger starts the write, The grill ends at step, A small decided change and A run that stopped in explore, and for the question-ledger, run-folder and side-steps scenarios of this change; each test fails when the sentence of its rule is removed
- [x] 2.2 Write `skills/idea/SKILL.md` from `skills/explore/SKILL.md`: the checks of the start, the run, the facts and claims, the design stop, the grill, a changed claim that opens a grill entry, and the read of `WRITE.md` when the grill ends. Write `skills/idea/WRITE.md` from `skills/propose/SKILL.md`: `ledger.py settled` first, the OpenSpec propose skill, the form of the flow, one claim per modified requirement, the rename of the run folder, the move of the ledger and the evidence, the captures, the checks and the plan gate. Drop the fast path and its four checks. Remove `skills/explore/` and `skills/propose/`. Verify with the tests of 2.1
- [x] 2.3 In `skills/grilling/` (`SKILL.md`, `RUN.md`, `LEDGER.md`, `SEAM.md`), `skills/domain-modeling/`, `skills/research/`, `skills/prototype/`, `skills/codebase-design/`, `skills/code-review/`, `skills/diagnosing-bugs/`, `skills/tdd/`, `skills/commit/`, `skills/setup/` (`SKILL.md`, `CONFIG.md`, `CONVERT.md`) and `skills/CREDITS.md`, name the Idea phase, its write stage and the three step commands in place of explore and propose; for the project-config, setup-command and harness-support scenarios, update the setup text and `README.md`
- [x] 2.4 In `maintainer/check_tree.py`, set `COMMANDS` to build, idea and verify, and update `CMD-NAMES`, `COUNT`, `RUN-STEP`, `CAPTURE-WAIT`, `OUTSIDE-STEP`, the switch tuples and the pointers per command; in `.claude-plugin/plugin.json` and `.antigravity-plugin/plugin.json`, name the three step commands in one equal description. Update the tests under `maintainer/` that name the old skill folders: `test_autonomy_rule.py`, `test_inbox_skill.py`, `test_worker_skill.py`, `test_chief_of_staff_skill.py`, `test_old_place_home.py` and `test_check_config.py`. Verify that the tree check and `python3 -m unittest` pass

## 3. The branch, the plan commit, the draft and the park

- [x] 3.1 Add text tests, in `maintainer/test_idea_skill.py`, `maintainer/test_autonomy_rule.py`, `maintainer/test_owner_gate_skill.py` (new) and `maintainer/test_inbox_skill.py`, for the idea-phase scenarios The run starts on the default branch, The build picks up the branch, The plan gate waits and The plan gate has its outcome, and for the run-autonomy, chief-of-staff and plannotator-inbox scenarios of this change
- [x] 3.2 In `skills/idea/WRITE.md`, create or switch to the change's own branch before the write, and commit the change folder before the plan gate; in `skills/slice-build/SKILL.md`, take that branch as the working branch, and drop the rule that the first build commit carries the change folder. Verify with the tests of 3.1
- [x] 3.3 In `skills/owner-gate/SKILL.md`, review the diff of the plan commit, ask build now or park at `run`, push and open the draft after the outcome, and write the push check with its one exception; in `skills/pr/SKILL.md`, open the draft after the plan gate and mark it ready at Ship. Verify with the tests of 3.1
- [x] 3.4 In `skills/grilling/AUTONOMY.md`, `skills/worker/SKILL.md`, `skills/chief-of-staff/SKILL.md`, `skills/inbox/SKILL.md`, `skills/build/SKILL.md` and `skills/verify/SKILL.md`, write what starts after the plan gate, the park that ends the walk, Ship after the result gate, the run that ends at the pull request marked ready, and the push rule. Verify that the tests of 3.1 and `python3 -m unittest` pass

## 4. Pick-up and refine

- [ ] 4.1 Add text tests, in `maintainer/test_idea_skill.py` and a new `maintainer/test_pick_up.py`, for the idea-phase scenarios A parked change is refined and The build has started, and for the question-ledger scenarios of the claim check by the build
- [ ] 4.2 In `skills/slice-build/SKILL.md` and `skills/build/SKILL.md`, run `claims check` on the ledger of the change before the first slice, and on a changed mark write no test and name `/idea-to-code:idea <change>`; in `skills/idea/SKILL.md`, refine a written change until its first tests commit, and name the fix round after it. Verify with the tests of 4.1

## 5. The reference in four phases

- [ ] 5.1 In `maintainer/test_phase_documents.py`, `test_reference_docs.py`, `test_reference_set.py`, `test_reference_tree.py` and a new glossary test, add or change tests that run `maintainer/check_tree.py` on the repo and on copies of the tree with one planted fault, for the workflow-docs scenarios on the reference documents, the phase documents, their stage lists, the Test design note, the Ship document, the fixed sentences and the glossary
- [ ] 5.2 In `maintainer/check_tree.py`, set `PHASES`, `PHASE_DOCUMENTS`, `ONLY_WHEN`, `TEST_STRATEGY`, `REFERENCE_DOCUMENTS`, the phase wording and the glossary terms to the four phases and eight documents. Verify with the tests of 5.1
- [ ] 5.3 Write `docs/reference/idea.md` from `explore.md` and `propose.md`, with the merged stage list and one Test design stage, and `docs/reference/ship.md` from `pull-request-and-archive.md`, with archive, push and ready; remove the three old documents; update `README.md`, `build.md`, `verify.md`, `other-roads.md`, `optional-parts.md` and `setup.md` of `docs/reference/`, `docs/design/capture-system.md`, `profiles/TEMPLATE.md` and the root `README.md`. Verify that the tree check passes and the word count stays under the cap
- [ ] 5.4 In `GLOSSARY.md`, define Idea, Parked change, Refine and Ship. Verify that the tree check and `python3 -m unittest` pass

## 6. The diagrams, the walkthrough and the site

- [ ] 6.1 In `maintainer/test_stage_maps.py`, `test_diagrams.py`, `test_check_page.py` and `test_build_site.py`, change the tests to the four stage maps, the four phases of the overview, the screens `idea`, `build`, `verify` and `ship`, and 12 site pages, with a planted `propose` screen and a planted `propose-stages.svg` that fail
- [ ] 6.2 Draw `diagrams/idea-stages.svg` and `diagrams/ship-stages.svg`, remove `explore-stages.svg`, `propose-stages.svg` and `pull-request-and-archive-stages.svg`, and redraw `the-path.svg` and `the-path-overview.svg` with four phases. Verify with the tests of 6.1
- [ ] 6.3 In `workflow.html`, merge the explore and propose screens into one `idea` screen, rename the last phase screen to `ship`, and update the step ids, the panels, the owner notes and the links; in `maintainer/check_page.py` and `maintainer/build_site.py`, set the screens and the page list. Verify that the page check, the site build, the tree check and `python3 -m unittest` pass

## 7. Trial in headless sessions

- [ ] 7.1 Set up a scratch repo with a local bare remote and the plugin of this branch, start `/idea-to-code:idea` in a headless session on an idea that needs two grill questions, and check that the checkout stays clean during the grill and that the write waits while an entry is open; record the result in `evidence/trial.md` of this change folder
- [ ] 7.2 Answer the questions and approve the plan with park; check the plan commit on the change's own branch, the push, the draft pull request (or the push to the bare remote where no forge is present) and that no build starts; record it in `evidence/trial.md`
- [ ] 7.3 Copy an old run folder with `explore` events into the scratch repo's run place, start `/idea-to-code:idea <name>`, and check that it resumes from its ledger; record it in `evidence/trial.md`
