# Tasks

Each task that edits a file under `skills/` names the `writing-for-agents` skill in its own line, because the task list of the build drops this line. The points to check stand in `design.md`, Skill text is written against `writing-for-agents`.

## 1. The run folder and its state

- [x] 1.1 In `maintainer/check_tree.py`, add the fixed phrase of the pointer to `RUN.md` to `P`, and require it in check 10 for `explore`, `propose`, `build` and `verify`; verify the tree check now fails on the tree with one line per step command, and that a scratch copy with the phrase in all four passes check 10
- [x] 1.2 With the `writing-for-agents` skill loaded, write `skills/grilling/RUN.md`: the command that finds the run folder and makes `.i2c/.gitignore`, the layout, the form of `run.yaml`, the three events, the parse after each write, the question for a run in work, the rename at propose, and the rule that no step command removes a run folder; verify that its command, run in a scratch repo and in a linked worktree of it, prints the run folder under the main checkout both times, and that `git status --porcelain` prints nothing after it
- [x] 1.3 With the `writing-for-agents` skill loaded, in `explore`, `propose`, `build` and `verify`, add the pointer to `RUN.md` and the events of that command: explore takes the name of the run first and appends `started`, each command appends `ended` in its last step and `stopped` with a note where it ends early, and propose renames the run folder to the change name; verify check 10 and check e pass
- [x] 1.4 Add the run folder to `WORKFLOW.md` (what it is, where it lives, its state, who removes it) and make the same change by hand in `workflow.html`; name `.i2c/` in `README.md`; verify `python3 -I -B maintainer/check_tree.py` and `python3 -I maintainer/check_page.py` pass

## 2. The ledger in the run folder

- [x] 2.1 In `maintainer/check_tree.py`, add `openspec/explore/` and the sentence that binds propose to the session of the explore to `RETIRED`; verify the tree check now fails and names `skills/explore/SKILL.md`, `skills/propose/SKILL.md` and `skills/grilling/LEDGER.md`
- [x] 2.2 With the `writing-for-agents` skill loaded, in `skills/grilling/LEDGER.md`, replace the old path with the run folder, and add the `claims` list, the `evidence` field of an entry, and the check of a claim whose source changed; verify the YAML example of the file parses with `python3 -c 'import sys, yaml; yaml.safe_load(sys.stdin)'`
- [x] 2.3 With the `writing-for-agents` skill loaded, in `skills/explore/SKILL.md`, write the claims into the ledger before the first question, ask "resume or new name" when the run folder exists, check the claims again on a resume, and let the last step name propose for any session; verify no retired string of 2.1 is left in the file
- [x] 2.4 With the `writing-for-agents` skill loaded, in `skills/propose/SKILL.md`, take the record of decisions from the ledger of the run (the named run, else the only one that holds a ledger, else one question), check the claims again, stop on a changed mark, and move the ledger from the run folder; verify the tree check passes
- [x] 2.5 Add `claims` and `evidence` to `examples/questions.yaml`; verify the file parses with the command of 2.2
- [x] 2.6 Change the ledger section and the text on the session of propose in `WORKFLOW.md`, make the same change by hand in `workflow.html`, and give the `mv` line for a ledger at the old path in `README.md`; verify both maintainer checks pass, and `grep -rn 'openspec/explore' skills WORKFLOW.md workflow.html examples` finds nothing

## 3. Side steps

- [x] 3.1 In `maintainer/check_tree.py`, add to `RETIRED` the two old sentences on where a side step writes: the number that the research agent takes itself, and the scratch folder under `$TMPDIR` for a side step of a run; verify the tree check now fails and names `skills/research/SKILL.md` and `skills/prototype/SKILL.md`
- [x] 3.2 With the `writing-for-agents` skill loaded, rewrite the save step of `skills/research/SKILL.md`: the session picks kept or temporary, creates the folder and gives its full path in the brief; the three homes are the evidence folder, `scratch/` of the run folder, and `.i2c/research/` with no run; verify the file holds no retired string of 3.1 and check e passes
- [x] 3.3 With the `writing-for-agents` skill loaded, in `skills/prototype/SKILL.md`, `LOGIC.md` and `UI.md`, take the folder from the session, let a runnable check run in the background, keep a logic demo and a UI prototype in the foreground one at a time, and put the UI worktree in a `mktemp -d` folder outside the repo; verify the tree check passes for these files (checks 1 and 7 included)
- [x] 3.4 With the `writing-for-agents` skill loaded, in `skills/grilling/SKILL.md`, `skills/explore/SKILL.md` and `skills/propose/SKILL.md`, state the side-step rules of each: both steps run side steps, the entry of a running side step stays `open`, a temporary folder that is cited moves into `evidence/`, the fourth fast-path check of propose runs a side step and does not stop, a finding that overturns an entry gets a new entry with `replaces`, and propose moves each evidence folder under its own name; verify the tree check passes
- [x] 3.5 Update the rows of `prototype` and `research` in `skills/CREDITS.md`, change the side-step note of `WORKFLOW.md`, and make the same change by hand in `workflow.html`; verify both maintainer checks pass

## 4. Captures wait in the run folder

- [x] 4.1 In `maintainer/check_tree.py`, add the fixed phrase of the capture rule to `P`, and require it in `skills/domain-modeling/SKILL.md` and in `skills/propose/SKILL.md`; verify the tree check now fails and names both files
- [x] 4.2 With the `writing-for-agents` skill loaded, in `skills/domain-modeling/SKILL.md` (After a write, and the two "at once" rules that point at it), write a capture file with its `Target:` line into `captures/` inside a run, and keep the write at once outside a run; in `skills/explore/SKILL.md`, list the captures in the record; verify the phrase of 4.1 stands in `domain-modeling`
- [x] 4.3 With the `writing-for-agents` skill loaded, in `skills/propose/SKILL.md`, add the step that writes each capture into its target, gives a decision record its number there, deletes the capture file and reports the files written; in `skills/slice-build/SKILL.md` (Before the first slice), name those files as written by propose; verify the tree check passes
- [x] 4.4 Change the note on the glossary and the decision records in `WORKFLOW.md`, and make the same change by hand in `workflow.html`; verify both maintainer checks pass

## 5. Trial of two runs side by side

- [ ] 5.1 Set up a trial repo from `README.md` with the plugin of this branch, and start an explore in session 1 on an idea that needs two research runs and one runnable check; verify the three evidence folders, the `evidence` field of each entry and an empty `git status --porcelain`, and record the result in `evidence/trial.md`
- [ ] 5.2 With that explore open, start a second explore in session 2 of the same repo; verify that each session wrote only its own run folder, and record it in `evidence/trial.md`
- [ ] 5.3 End session 1, change the source file of one claim, and start propose for that run in a new session; verify that the claim is looked up again, that the ledger and the evidence stand in the change folder, and that `run.yaml` holds the events of both steps, and record it in `evidence/trial.md`
- [ ] 5.4 Start the build of that change in two sessions; verify that the second one asks the owner before it writes, and that the test and check commands of the trial repo pass with `.i2c/` in place, and record it in `evidence/trial.md`

## Workflow follow-up

- Run the result gate with `idea-to-code:owner-gate` after verify.
- Change `version` in both manifests when the change is released.
- Archive the change after the pull request merges.
