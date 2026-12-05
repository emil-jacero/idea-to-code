# Tasks

Each task that edits a file under `skills/` names the `writing-for-agents` skill in its own line, because the task list of the build drops this line. The points to check stand in `design.md`, Skill text is written against `writing-for-agents`. "The flow document" is `WORKFLOW.md`, or the documents under `docs/reference/` when the change that adds them has landed.

## 1. The config file and its check

- [x] 1.1 Add `maintainer/test_check_config.py` with its fixture files: tests that run `skills/setup/check_config.py` as a command and read its exit code and its output, for the scenarios A sixth block, Text rules stay in the repo guide, An added rule, A section of the project's own, A switch disagrees with a value, A switch is missing, A key with a typing error, A wrong kind of value and Another key in the block, and for exit 2 with no file
- [x] 1.2 Write `skills/setup/check_config.py`: the five blocks, the keys and kinds of value of `design.md`, the required `parts` and `gates` blocks, the report of a key of a part that is off, the `workspace` block of the file in the folder that holds the main checkout, and the three exit codes
- [x] 1.3 Add `examples/i2c.yaml` with every key and its default, and one test that the script passes on it; verify `python3 -m unittest` passes

## 2. The rules in the config file

- [x] 2.1 In `maintainer/check_tree.py`, add the fixed phrase of the lookup in `i2c.yaml` to `P` for the commit, pull request, code review and domain modeling skills, and add the old lookup sentence and the `Rules file:` line to `RETIRED`, for the scenarios The commit skill reads its rules, Text rules stay in the repo guide, An added rule, A section of the project's own, No word cap in the file and A fresh clone
- [x] 2.2 With the `writing-for-agents` skill loaded, write `skills/setup/CONFIG.md`: every key of `i2c.yaml`, its kind of value, the skill that reads it, the lists `added` and `read`, `rules.own`, and the rule that an absent key keeps the default of its skill
- [x] 2.3 With the `writing-for-agents` skill loaded, change the Project rules part of `skills/commit/SKILL.md`, `skills/pr/SKILL.md`, `skills/code-review/SKILL.md` and `skills/domain-modeling/SKILL.md`: each reads its sections from the `rules` block, the two that read the text rules still read `## Text rules` in the repo guide, and the `Project rules:` line names `i2c.yaml`
- [x] 2.4 Rewrite `examples/project-rules.md` as the template of the `## Text rules` section only, and point it at `examples/i2c.yaml` for the six sections; verify `python3 -I -B maintainer/check_tree.py` passes

## 3. The commands and the gates

- [x] 3.1 In `maintainer/check_tree.py`, add the fixed phrases of the `commands` block and of the `gates` block to `P`, and the sentences that name the `context:` block or the repo guide as their place to `RETIRED`, for the scenarios Verify runs the test command and A gate is off
- [x] 3.2 With the `writing-for-agents` skill loaded, in `skills/commit/SKILL.md`, `skills/propose/SKILL.md`, `skills/verify/SKILL.md`, `skills/slice-build/SKILL.md`, `skills/slice-build/CHECKS.md` and `skills/slice-build/NO-SPECS.md`, read the check command, the test command, the test-file patterns and the two check scripts from the `commands` block
- [x] 3.3 With the `writing-for-agents` skill loaded, in `skills/owner-gate/SKILL.md`, read each gate from the `gates` block, name the config file as the source in the record, and keep the owner's word for one change above it
- [x] 3.4 Remove the command lines and the gate lines from `examples/openspec-config.yaml`, with their header comments; verify `python3 -I -B maintainer/check_tree.py` passes

## 4. The switches and the review tool

- [x] 4.1 In `maintainer/check_tree.py`, add to `P` the fixed phrase of each switch in the skill that reads its part, and the two values of the review tool with the sentence for a missing tool, for the scenarios A switch disagrees with a value, The enhancement store is off, The project says none and The tool is missing
- [x] 4.2 With the `writing-for-agents` skill loaded, in `skills/explore/SKILL.md`, `skills/propose/SKILL.md`, `skills/grilling/SKILL.md`, `skills/domain-modeling/SKILL.md`, `skills/commit/SKILL.md` and `skills/slice-build/SKILL.md`, read the switch of a part before its other keys, as the table of `design.md` says, and read the track question from `rules.tracking`
- [x] 4.3 With the `writing-for-agents` skill loaded, in `skills/owner-gate/SKILL.md`, show the work by `parts.review_tool`, and fall back to the summary with one question, and a sentence on the missing tool, when the session lacks it; verify `python3 -I -B maintainer/check_tree.py` passes

## 5. The needed file and the old places

- [x] 5.1 In `maintainer/check_tree.py`, add to `P` the fixed phrase of the three checks at the start of each step command, of the pointer to `CONVERT.md` in explore and propose, and of the stop that names the setup command in build, verify and the four skills that read a rule, for the scenarios A step command meets a broken file, Explore in a repo with no config file, A method skill runs alone, Explore finds a rules file, Build finds old places and A key stands in both places
- [x] 5.2 With the `writing-for-agents` skill loaded, write `skills/setup/CONVERT.md`: what an old place is, how each kind of old line moves, what is removed, the required blocks with their defaults, the run of the check script, the question for a key in both places, the notice with each changed file, the sentence on a rules file that a project copies, and no commit
- [x] 5.3 With the `writing-for-agents` skill loaded, in `skills/explore/SKILL.md`, `skills/propose/SKILL.md`, `skills/build/SKILL.md` and `skills/verify/SKILL.md`, add the three checks of the start in their order, before the first other write
- [x] 5.4 With the `writing-for-agents` skill loaded, in `skills/commit/SKILL.md`, `skills/pr/SKILL.md`, `skills/code-review/SKILL.md` and `skills/domain-modeling/SKILL.md`, add the stop for an old place outside a step command, and the defaults for a repo with no file; verify `python3 -I -B maintainer/check_tree.py` passes

## 6. The setup command

- [x] 6.1 In `maintainer/check_tree.py`, add the setup command to the names of the commands, change the count phrase to "twelve method skills, four step commands and the setup command", and add to `P` the fixed phrases of the setup skill, for the scenarios A fresh repo, An answer equals the default, The attribution line, A repo set up the old way, The global OpenSpec config, The end of setup, Setup runs a second time and Text after the command
- [x] 6.2 With the `writing-for-agents` skill loaded, write `skills/setup/SKILL.md`: its input, what it finds in the repo, the conversion first, the missing steps of the setup for each harness, the question before a step that changes the machine, each choice as one question in the form of the grill, the write of each asked key, the check script after each write, a second run on a repo that is set up, the list of changed files, no run folder and no commit
- [x] 6.3 Change the description in `.claude-plugin/plugin.json` and in `.antigravity-plugin/plugin.json`, and add the setup command to `skills/CREDITS.md`
- [x] 6.4 In `README.md`, replace the steps by hand of the setup of a repo with the setup command for each harness, name `python3` and a YAML parser under what the flow needs, and name `i2c.yaml`; make the same change in the flow document and by hand in `workflow.html`; change `profiles/TEMPLATE.md` to name the keys of `i2c.yaml`; verify `python3 -I -B maintainer/check_tree.py` and `python3 -I maintainer/check_page.py` pass

## 7. The workspace block

- [x] 7.1 In `maintainer/check_tree.py`, add to `P` the fixed phrase of the `workspace` block in the owner gate and in `CONFIG.md`, for the scenarios The workspace wins and A lone clone
- [x] 7.2 With the `writing-for-agents` skill loaded, in `skills/owner-gate/SKILL.md` and `skills/setup/CONFIG.md`, read `workspace.review_tool` from the `i2c.yaml` one folder above the main checkout, let it win over the repo, and name the file that the value came from
- [x] 7.3 Name the block in the section on many repos of the flow document, with the rule that the file of the repo stays complete; verify `python3 -I -B maintainer/check_tree.py` and `python3 -I maintainer/check_page.py` pass

## 8. Trial of setup and of the conversion

- [x] 8.1 With the plugin of this branch, run setup in a fresh trial repo; verify that the check script passes, that explore starts a run there, and that `git log` holds no commit of setup, and record the result in `evidence/trial.md`
- [x] 8.2 Make a trial repo with a rules file, a `Rules file:` line and command lines in its OpenSpec config, and run setup there; verify each moved value, the removed lines and the list of changed files, and record it in `evidence/trial.md`
- [x] 8.3 In a second copy of that repo, start explore; verify the conversion, its notice and an empty `git log`, then start build in a third copy and verify the stop, and record both in `evidence/trial.md`
- [x] 8.4 Put the trial repo under a folder whose `i2c.yaml` holds a `workspace` block, and reach a plan gate; verify the review tool and the source that the gate names, and record it in `evidence/trial.md`

## 9. Fix: the value none of the workspace wins

- [x] 9.1 In `maintainer/check_tree.py`, add to `P` the fixed phrase that the value `none` of `workspace.review_tool` is a value and wins too; with the `writing-for-agents` skill loaded, add that sentence to step 3 of `skills/owner-gate/SKILL.md`; then repeat trial run 9 twice in fresh clones under the folder `ws` of the trial, check that each plan gate names the review tool `none` and the file of the workspace as its source, and record both runs in `evidence/trial.md`

## 10. Fix: the conversion of commands, of a rules file and the notice of setup

- [x] 10.1 In `maintainer/check_tree.py`, add to `P` the fixed phrases of the value of a command line and of the rules file with only its title, notes and blank lines in `CONVERT.md`, and of the notice in step 2 of the setup skill; with the `writing-for-agents` skill loaded, write those three points into `skills/setup/CONVERT.md` and `skills/setup/SKILL.md`; then run setup once on a fresh clone of the old-way trial repo, check the command values, the removal of `RULES.md` and the sentence on a copied rules file, and record the run in `evidence/trial.md`

## 11. Fix: setup keeps each converted value in i2c.yaml

- [x] 11.1 In `maintainer/check_tree.py`, add to `P` the fixed phrase that setup moves no converted value out of `i2c.yaml`; with the `writing-for-agents` skill loaded, write that rule into `skills/setup/SKILL.md`; then run setup once on a fresh clone of the old-way trial repo with the answer A and the delegation sentence, check that `rules.own.naming` stays in `i2c.yaml` and that no file under `docs/` changed, and record the run in `evidence/trial.md`

## 12. Fix: the primary checkout of a submodule

- [x] 12.1 In `maintainer/test_check_config.py`, add tests that run `skills/setup/check_config.py` from a submodule and from a repo made with `--separate-git-dir`, with a workspace file above the checkout; in `maintainer/check_tree.py`, add to `P` the fixed phrase of the corrected lines of Find the run folder and of the owner gate
- [x] 12.2 With the `writing-for-agents` skill loaded, correct the lines of Find the run folder in `skills/grilling/RUN.md` and step 3 of `skills/owner-gate/SKILL.md`, so that `M` is the root of the checkout in a submodule and in a repo made with `--separate-git-dir`, and stays the root of the primary checkout in a normal clone and in a linked worktree; bring `skills/setup/check_config.py` in line where the tests ask for it; read the `run-folder` spec first, and put it to the owner when a requirement there must change; verify `python3 -m unittest` passes

## 13. Fix: the linked worktree of a submodule

- [x] 13.1 In `maintainer/test_check_config.py`, add a test that runs the lines of Find the run folder in a linked worktree of a submodule and expects the submodule's checkout as `M`, and a test that runs `skills/setup/check_config.py --root` from that linked worktree and expects the workspace file above the submodule; in `maintainer/check_tree.py`, change `RUN-FIND` to the corrected first line; with the `writing-for-agents` skill loaded, correct that line and its prose in `skills/grilling/RUN.md`, so that `M` comes from `core.worktree` of the shared git folder when it is set, and bring `skills/setup/check_config.py` in line the same way; verify `python3 -m unittest` and `python3 -I -B maintainer/check_tree.py` pass

## 14. Fix: the keys that the glossary switch leaves unread

- [ ] 14.1 In `maintainer/test_check_config.py`, add a test with a fixture where `parts.glossary_and_decision_records` is `off` and every key of `rules.decision_records` is set: the check script exits 0, reports `decision_home`, `cross_repo_decisions` and `term_backing` of `rules.decision_records`, and reports neither `rules.decision_records` as a whole nor `rules.decision_records.adr_folder`
- [ ] 14.2 Confirm in `skills/` that `decision_home`, `cross_repo_decisions` and `term_backing` are read only inside the capture of the `idea-to-code:domain-modeling` skill, and put it to the owner when another skill reads one; then narrow the entry of `glossary_and_decision_records` in `OFF_KEYS` of `skills/setup/check_config.py` to those keys, and correct the line of that switch in `skills/setup/CONFIG.md` where it says what the switch leaves unread; verify `python3 -m unittest` and `python3 -I -B maintainer/check_tree.py` pass

## Workflow follow-up

- Apply the result gate with the `idea-to-code:owner-gate` skill after verify has passed
- On the release, raise `version` in both manifests, so that an installed copy of the plugin takes the new skills
- Archive the change after its pull request is merged
