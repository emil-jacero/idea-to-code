# Tasks

Load the `writing-for-agents` skill for each task that edits a file under `skills/`. Tests run with `python3 -m unittest`, and the tree check with `python3 -I -B maintainer/check_tree.py`. Each task that edits `docs/reference/` keeps the reference documents under their word cap.

## 1. Setup deletes the unused OpenSpec skills

- [x] 1.1 Add tests under `maintainer/` for the setup-command scenarios A fresh repo and Other repos stay as they are (the text of `skills/setup/`), and for the project-config scenario An update brought apply back (`skills/setup/check_config.py` run on a temporary repo)
- [x] 1.2 In `skills/setup/SKILL.md`, after `openspec init` and after `openspec update`, delete the seven unused OpenSpec skill folders from `.agents/skills/` and `.claude/skills/`, keep the five, leave the global workflow list and the guard line, and list the deleted folders at the end; verify with the tests of 1.1
- [x] 1.3 In `skills/setup/check_config.py`, print a warning that names each of the seven folders found in the repo and `/idea-to-code:setup`, with the exit status unchanged; verify with the tests of 1.1
- [x] 1.4 Delete the seven unused OpenSpec skill folders of this repo from `.agents/skills/` and `.claude/skills/`, and verify that `check_config.py` prints no warning on this repo

## 2. The writers get the context of the CLI

- [x] 2.1 Add tests under `maintainer/` for the slice-build scenario The brief of a writer: both briefs of `skills/slice-build/BRIEFS.md` take `context` and `contextFiles`, the session keeps `operationGuidance`, and `examples/openspec-config.yaml` holds no line addressed to OpenSpec's apply skill
- [x] 2.2 In `skills/build/SKILL.md` and `skills/slice-build/SKILL.md` (The input), keep `context`, `contextFiles` and `operationGuidance` from the apply instructions of step 2, and give the first two to each writer; in `skills/slice-build/BRIEFS.md`, take them as inputs in place of the fixed paths of the change folder; verify with the tests of 2.1
- [x] 2.3 In `examples/openspec-config.yaml` and `openspec/config.yaml`, rewrite the apply guidance as guidance for the build; verify with the tests of 2.1

## 3. Ticks the CLI confirms, and no silent narrowing

- [x] 3.1 Add tests under `maintainer/` for the slice-build scenarios A task with no place in the report, The second miss and The CLI cannot read a tick
- [x] 3.2 In the code-writer brief of `skills/slice-build/BRIEFS.md`, forbid dropping, narrowing or deferring a task or a specified behaviour, as a scope hand-back; in step (g) of `skills/slice-build/SKILL.md`, tick only a task whose place the report gives; in `skills/slice-build/FAILURES.md`, add the one retry and the stop; verify with the tests of 3.1
- [x] 3.3 In step (g) of `skills/slice-build/SKILL.md`, after the ticks and before the code commit, run the CLI check of the ticks in a shell call of its own, correct a box at its `sourcePath` and `line` once, and stop with a question when a task still does not read `done`; verify with the tests of 3.1

## 4. A design flaw goes back to the Idea phase

- [x] 4.1 Add tests under `maintainer/` for the slice-build scenarios The seam does not exist, Two scenarios contradict, A slice needs later code and A flaw in the second slice; the idea-phase scenarios A parked change is refined, A design flaw in the second slice and The flaw touches a closed slice; the question-ledger scenarios A refine after a changed claim and A refine after a design-flaw stop; and the run-autonomy scenarios A flaw at run and A flaw at step
- [x] 4.2 In `skills/slice-build/BRIEFS.md`, add the design flaw as the sixth hand-back kind with its four cases; in `skills/slice-build/SKILL.md` and `skills/slice-build/FAILURES.md`, stop the build on a flaw with the event `stopped` and name `/idea-to-code:idea <change>`; verify with the tests of 4.1
- [x] 4.3 In `skills/idea/SKILL.md` (A written change), refine a part-built change: keep each closed slice, rewrite the open slices, add a fix slice for a change a closed slice needs, and put the trailer `Refine-Of: S<n>` on the refine's plan commit; in `skills/idea/WRITE.md`, carry that trailer at step 9 of a refine; verify with the tests of 4.1
- [x] 4.4 In Resume of `skills/slice-build/CHECKS.md`, treat each tests commit of an open slice below the newest `Refine-Of` commit as void and start that slice at (a); in the test-writer brief, give the old test paths of the slice to replace or delete; verify with the tests of 4.1
- [x] 4.5 In `skills/grilling/AUTONOMY.md` (At run), start the refine after a design-flaw stop and resume the build after its plan gate; at `step`, name the command and stop; in `GLOSSARY.md`, define Refine without the end at the first tests commit; verify with the tests of 4.1 and the tree check

## 5. Progress on the checklist

- [ ] 5.1 Add tests under `maintainer/` for the slice-build scenario The second of four slices closes, and the plannotator-inbox scenarios A change with four slices and A change with too many slices
- [ ] 5.2 In `skills/inbox/SKILL.md` (The messages of a run), add the checklist step `Build: S<n>` with its states and its hash, the fallback to one `Build` step past twelve steps, and the progress line in the message of a closed slice; in `skills/slice-build/SKILL.md`, update the step at the first tests commit and at the code commit, and count the progress line from the CLI; verify with the tests of 5.1

## 6. The trial

- [ ] 6.1 Extend `maintainer/test_trial_record.py` to read `evidence/trial.md` of this change, with one verdict line per part of the trial: The five kept skills, The warning after an update, The flaw stops the build, The refine keeps S1, The resumed build writes S2's tests again, The CLI confirms the ticks and The checklist per slice
- [ ] 6.2 In a scratch repo with a local bare remote and the plugin of this branch, run setup, check the five kept skills, run `openspec update` and check the warning; record each in `evidence/trial.md`
- [ ] 6.3 In the same repo, run one small change with three slices through idea, build and verify in headless sessions, with a design flaw planted in S2; check the stop, the refine that keeps S1, the resumed build, the CLI tick check and the checklist steps on an Inbox thread; record each in `evidence/trial.md`, and verify with the test of 6.1
