# Build report: project-config-and-setup

Base: main

Branch `build/project-config-and-setup`, in a git worktree on the owner's request. Nothing is pushed, and no pull request is open.

## Slices and commits

- **S1, The config file and its check:**
  - `e1f0f84` test(setup): cover the check script of the project config file
  - `7a1dbdd` docs(research): replace two en-dashes with hyphens (the base failure, below)
  - `7cbf8eb` feat(setup): add the check script and the example of i2c.yaml
- **S2, The rules in the config file:**
  - `bef634a` test(maintainer): require the rules lookup in i2c.yaml
  - `7cba1c8` feat(skills)!: read the six rules sections from i2c.yaml
- **S3, The commands and the gates:**
  - `e67f3ae` test(maintainer): require the commands and gates in i2c.yaml
  - `1d9d088` feat(skills)!: read the commands and gates from i2c.yaml
- **S4, The switches and the review tool:**
  - `7ffe377` test(maintainer): require the part switches and the review tool
  - `27fd748` test(maintainer): keep the switch order guard apart from the skill text (the dispute correction)
  - `3aae953` feat(skills): read the part switches and the review tool
- **S5, The needed file and the old places:**
  - `617bc3f` test(maintainer): require the start checks and the old-place stop
  - `c7e277b` feat(skills)!: stop on old places and convert them in explore
- **S6, The setup command:**
  - `f9f5b3e` test(maintainer): require the setup command and its docs
  - `c0ab7d8` feat(setup): add the setup command and point the docs at it
- **S7, The workspace block:**
  - `052e529` test(maintainer): require the workspace block in the owner gate
  - `6132605` feat(owner-gate): read the review tool of the workspace block
- **S8, Trial of setup and of the conversion:** no tests commit, because the slice is a trial by hand.
  - `fc973a7` docs(openspec): record the trial of setup and the conversion
- **S9, Fix: the value none of the workspace wins:**
  - `9b2ac06` test(maintainer): require that the workspace value none wins
  - `26a7ef6` fix(owner-gate): take the workspace value none as a value that wins
- **S10, Fix: the conversion of commands, of a rules file and the notice of setup:**
  - `84bbbae` test(maintainer): require the command value and notice of setup
  - `8a9047a` fix(setup): define command values, title-only removal and the notice
- **S11, Fix: setup keeps each converted value in i2c.yaml:**
  - `bca34de` test(maintainer): require that setup keeps converted values
  - `dde726c` fix(setup): keep each converted value in i2c.yaml

Final state: `python3 -m unittest` passes 82 tests, `python3 -I -B maintainer/check_tree.py` gives 15 checks with 0 failed, and `python3 -I maintainer/check_page.py` gives ALL PASS.

## Assumptions

**Assumptions of the session:**

- **Which files count as test files under the lock?** `maintainer/test_*.py` (the owner's answer), and also `maintainer/check_tree.py` in every slice from S2 on, plus `maintainer/check_page.py` in S6 and S7. Their fixed phrases and check rows are the tests of a text slice, as in the earlier builds of this repo.
- **How does the tree check accept the new folder `skills/setup` in S1?** The S1 code writer added `setup` to the expected folder set as a stopgap; S6 made it count properly. This was the session's call, beyond the tasks.
- **Does a file that holds only its title, notes and blank lines count as empty (S10)?** Yes: the conversion removes it. The owner's answer B left this call to the build.
- **Does setup's moving of `rules.own.naming` into `docs/style.md` (trial run 15) get a fix slice?** Yes, S11. It is a bug in text that S6 committed, and the default for such a bug is a fix slice. The owner was not asked.

**Assumptions of the writers:**

- **S1:**
  - Messages name keys with dots, and the tests read stdout and stderr together. The stub exits 3.
  - A part that is off makes its keys unread.
  - A switch takes only on, off, true or false.
  - A duplicate key is a finding.
  - The script exits 1 when PyYAML is missing.
  - The commands in `examples/i2c.yaml` are placeholders, and its workspace block is commented out.
- **S2:**
  - The exact lookup sentences are retired, not the bare labels, and fixed phrases replace `BLOCK`.
  - The code-review brief and the decision home of domain-modeling were edited too.
- **S3:**
  - `gates.json` gets the source value `i2c.yaml`.
  - `GATE-WORDS` is dropped.
  - `code-review` and `CREDITS.md` were edited.
- **S4:**
  - Propose and verify read `check_scripts`, and code-review reads `many_repos`.
  - The switches were added to verify and to explore step 3.
  - "Off" means that no offer is made.
- **S5:**
  - The start checks come before the change is selected.
  - The skills find the setup folder as a sibling folder.
  - `## Text rules` from a rules file moves into the repo guide.
  - Unknown headings go to `rules.own`.
  - A run-order risk: the conversion runs before the fresh-base step.
- **S6:**
  - The writer chose which keys setup asks, and the machine steps.
  - `WORKFLOW.md` was fixed widely.
  - The markers of the README guard changed.
- **S7:** the text says "primary checkout", because the word "main" is banned in `skills/`, and the summary names the source.
- **S8:**
  - The trial assumes that the marketplace copy stays off through `.claude/settings.local.json`.
  - Every setup question after the first was delegated, to save runs.
  - The old-way config was kept, as it is not the first config of `openspec init`.
  - Build ran with a change name that does not exist; its start checks come first.
- **S9:**
  - Fixed phrase `WS-NONE`, only in the owner gate.
  - The trial runs 12 and 13 ran at the same time, in separate clones.
- **S10:**
  - Fixed phrases `CMD-VALUE`, `REMOVE-TITLE` and `SETUP-NOTICE`, and the old step 4 text retired.
  - `Test files:` counts as a command line, so it also loses its marks.
  - `trial.md` describes one quoted phrase in plain words, because the tree check refuses a retired string in it.
- **S11:**
  - The rule stands in step 2 of setup.
  - `CONFIG.md` adds that a section under `rules.own` stays there.

## Bugs, fix slices and leads

The trial of S8 (`evidence/trial.md`) found four bugs in text that earlier slices had committed. The owner chose to fix all four now (answer B). The trial of S10 found a fifth, and the default rule sent it to a fix slice.

| Bug | Fix slice | Proof |
|---|---|---|
| The owner gate read `workspace.review_tool: none` as a missing key in one of two runs (run 9) | S9 | Runs 12 and 13 both pass |
| The conversion text did not say what the value of a command line is | S10 | Run 14 writes `"make test"` |
| A rules file that still held a title and a note was removed, which the text did not allow | S10 | The text now allows it; run 14 removes `RULES.md` by that rule |
| Setup's notice lacked the sentence about a copied rules file | S10 | Run 14 gives it |
| Under a delegated answer, setup moved `rules.own.naming` into `docs/style.md` (run 15) | S11 | Runs 16 and 17 keep it in `i2c.yaml` |

Bugs fixed by a code writer inside its own slice: none were reported.

Leads:

- The machine steps of setup were never reached in the trial, because the profile was already custom and PyYAML was installed. The scenario The global OpenSpec config was not run by hand.
- In the trial, Claude Code refused some writes of `.claude/settings.json` (runs 3 and 17). That is the permission mode of the harness, not the plugin; setup gave the owner the keys to add.
- The trial ran at the session's own permission and with the user-scope plugins loaded. The path "review tool `plannotator`, tool present" was not shown.

## Disputed tests

- **S4:** `maintainer/test_switch_order.py`, `test_a_switch_after_the_key_of_its_part_fails`, could not pass once the real text held the switch. The session set the code work aside with `git stash`. A fresh test writer ruled from the spec that the spec backs the code writer, and corrected the test: its helper `run_with_switch` now removes only that one switch (`only=True`). Correction commit: `27fd748`.
- **A step that the flow asks for and the session skipped:** after the correction, the session popped the stash and the suite was green. It did not start a fresh code writer for the re-run.

## Guard tests

- **S2:** the scratch-copy test: a copy of the tree with the old lookup in one skill fails the tree check. It guards the Done when line of S2.
- **S3:** the owner-gate context-line test, and the `(default: 250)` phrase in `pr`. They guard that a behaviour of the code before the change stays: A gate is off, and the word cap default.
- **S4:** the switch-order tests in `maintainer/test_switch_order.py`. They guard the scenario A switch disagrees with a value (the skills).
- **S5:** the start-order and stop tests in `maintainer/test_setup_stop.py`. They guard the scenarios A step command meets a broken file and Build finds old places.
- **S9:** `maintainer/test_workspace_none.py`: a gate without the `none` sentence fails the tree check. It guards The workspace wins, with `none` in the workspace.

## Base failures

- Before S1, four guard tests and the tree check failed on `main`: two en-dashes in `docs/research/scientific-method-in-software-engineering.md`. The owner answered Fix it in this change. Commit `7a1dbdd` replaced them with hyphens. No record line is needed.

## Failed checks

- **S4, first round, full test command:** the disputed test above failed after the code writer. The code work was stashed, a dispute round corrected the test (`27fd748`), and the stash was restored. The suite passed after that.
- **S8, the trial:** 8.4 failed in run 9 and passed in run 11. Fix slice S9 resolved it.

## Stops

None.

## Notes

- Project rules: defaults (the repo has no `AGENTS.md` or `CLAUDE.md`).
- Check command: none.
- The session copied the git-ignored `maintainer/private-words.txt` into the worktree, so that the private-word checks run.
- The change files were uncommitted in the main checkout of the repo. The first commit of this build (`e1f0f84`) carries them. The main checkout still holds its uncommitted copies; the session left them untouched.
- The trial repos and run outputs stay in the session scratchpad, `trial-s8/`, and are not in git.

## Fix round

Base: main

The first verify pass ran with no verify rules file, by hand. Its test command was `python3 -m unittest` (the owner's answer, because no config named one). It reported four findings. Before its first check, the owner chose to write the three lines of Workflow follow-up in `tasks.md` as plain bullets (`5a5ec5a`), because three open boxes that only close after verify kept verify from starting.

### Findings

- **The check script read the wrong workspace file in a linked worktree** (requirement A workspace may override the review tool). Route: Test first. Outcome: fixed. From the top of a linked worktree, `skills/setup/check_config.py` now checks the `workspace` block of the `i2c.yaml` in the folder that holds the primary checkout, and it calls no `git`.
- **The branch edited `WORKFLOW.md`, which the default branch had deleted** (`design.md`, Risks). Route: Owner, then Fix. Outcome: fixed. The branch took in `main`, and each edit of `WORKFLOW.md` now stands in a document under `docs/reference/`.
- **The list of old places stood in eight skills** (`maintainer/designs/writing-pass.md`, One home). Route: Owner, then Test first. Outcome: fixed. Each of the eight skills holds the pointer, and `skills/setup/CONVERT.md` alone holds the list. The tree check now fails on a second home.
- **Steps with no end condition** (`maintainer/designs/writing-pass.md`, Completion criterion). Route: Fix. Outcome: fixed in `skills/setup/SKILL.md`, in `skills/setup/CONVERT.md`, and in the three checks of the start of the four step commands.
- **Stale text after the merge** (found by the writer of the merge). Route: Fix. Outcome: fixed in `README.md`, `maintainer/README.md` and `docs/reference/build.md`.

### Commits

- `5a5ec5a` docs(openspec): write the follow-up of the change as plain bullets
- `f2d0105` chore(branch): merge main and move the doc edits to docs/reference
- `97a00ef` test(maintainer): require the worktree check and one home of the list (`Tests-For: verify`)
- `ce37307` fix(skills): check the workspace file of a worktree, one home of the list

The merge commit changed locked files, because the merge forced it: the check 8 rows and the workspace-block check of `maintainer/check_tree.py` now read `docs/reference/`, and one constant of `maintainer/test_reference_tree.py` holds the sentence with the setup command. The test lock does not read a merge commit.

### Questions put to the owner

- The three open follow-up boxes: turn them into plain bullets (answer A).
- The test command of verify: `python3 -m unittest` (answer A).
- When the branch takes in the default branch: in this fix round (answer A).
- The list of old places in the eight skills: cut it down to the pointer (answer B).
- A checkout failure: the git-ignored `maintainer/private-words.txt` of the worktree was older than the copy of the primary checkout, and failed 17 tests after the merge. The owner replaced the file, and the test command passed.
- The title of `ce37307` holds 73 characters: keep it as it is (answer A, the record is below). The session ran the count and the commit in one shell call.

### With the owner

- A bug that the code writer left: in a repo that is a git submodule, or that was made with `--separate-git-dir`, the owner gate and the check script find two different folders for the workspace file. The cause is in how the text of the owner gate finds the primary checkout.

### Leads

- The check script reports `rules.decision_records` as not read when `parts.glossary_and_decision_records` is off, and the code review still reads its ADR folder key.
- `maintainer/check_tree.py`: a phrase key with a typing error becomes a literal that never matches, so an order check passes with no sign.
- `profiles/TEMPLATE.md` holds the heading "Parts with a section in chapter 4", and the reference has no chapters.
- A `.git` file that the check script cannot follow gives no message: the script then reads the folder above the root.
- Nothing in the flow says how propose writes a follow-up section of `tasks.md`, so open boxes there can stop a later verify too.
- The trial runs of `evidence/trial.md` ran before this round changed the start sentence of eight skills and the texts of setup. No new trial ran.

### Notes

- Project rules: defaults (the repo has no `AGENTS.md` or `CLAUDE.md`).
- Check command: none.
- Final state: `python3 -m unittest` passes 155 tests.

### Answers

- Answer: past | ce373070e0753f2dc5f02f2481a8f3991299f536 | keep | commit title of 73 characters, the rule is under 72 | 2026-12-05T10:34Z

## Fix round

Base: main

A second round of the same verify run, on the owner's word (answer A). The second verify pass had one finding left, and the flow gives a verify run one round.

### Findings

- **Three steps of the setup texts had no end condition** (`maintainer/designs/writing-pass.md`, Completion criterion): step 5 of `skills/setup/CONVERT.md`, and step 7 and The end of `skills/setup/SKILL.md`. Route: Fix. Outcome: fixed. Each ends on a "Done when" sentence, and step 7 points at the condition of The end.

### Commits

- `d8dee32` fix(setup): end the last three steps of setup on a condition

### Questions put to the owner

- The three steps with no end condition after the first round: fix them now (answer A).

### With the owner

- The bug that the code writer of the first round left, in a repo that is a git submodule or was made with `--separate-git-dir`. It is not asked yet.

### Leads

- Step 6 of `skills/setup/SKILL.md` ends on "the last run exits 0". That does not cover a write into the `## Text rules` section of the repo guide.

### Notes

- Project rules: defaults.
- Check command: none.
- Final state: `python3 -m unittest` passes 155 tests.

## Build of the fix slices S12 and S13

Base: main

A new build run, after verify stopped on the owner's choice of a fix slice for the bug that the first fix round left (a submodule, or a repo made with `--separate-git-dir`). This run started at S12, the first slice with open boxes. It counts as a resume: the earlier slices and their commits are in the sections above, and this section does not repeat their assumptions, bugs or failed checks.

### Slices and commits

- **S12, Fix: the primary checkout of a submodule:**
  - `8eede7a` test(maintainer): require the checkout root in a submodule
  - `7622a8f` fix(skills): find the checkout root in a submodule
- **S13, Fix: the linked worktree of a submodule:**
  - `e667e38` test(maintainer): require the checkout of a submodule worktree
  - `98620e8` fix(skills): find the submodule checkout from its worktrees

Final state: `python3 -m unittest` passes 169 tests, and `python3 -I -B maintainer/check_tree.py` gives 17 checks with 0 failed.

### Assumptions

- **S12 test writer:**
  - It wrote the corrected first line of Find the run folder itself, as task 12.1 asks for its fixed phrase, and kept it one line, so that the owner gate's "first line of Find the run folder" stays true.
  - One fixed phrase, `RUN-CHECKOUT`, stands in both `RUN.md` and the owner gate.
  - The tests stand in `maintainer/test_check_config.py`, beside the worktree builders.
  - The gate is text, so the tests check that the folder above `M` is the workspace folder, and that `check_config.py --root M` checks that same file.
  - The run-folder spec needs no change: in a submodule, its "main checkout" is the submodule's checkout.
- **S12 code writer:**
  - The owner gate keeps "primary checkout of the repo", because the fixed phrase `WS-FILE` requires it; the next sentence says what `M` is in the two layouts.
  - No other copy of the old `git worktree list` line stands in `skills/`, `docs/`, `README.md` or `openspec/specs/`.
- **S13 test writer:**
  - The corrected line reads `core.worktree` of the shared git folder; it took the line that the session proposed, after a run in scratch repos.
  - The line keeps plain `pwd`; the tests compare resolved paths.
  - The linked worktree stands outside the superproject, so that the folder above it holds no `i2c.yaml`.
- **S13 code writer:**
  - `check_config.py` still calls no git: it reads `core.worktree` from the config file itself, in the forms that git writes (no `include`, escapes or continuation lines).
  - The owner gate names the new layout in a few words; `RUN.md` holds the detail.

### Bugs, fix slices and leads

- The S12 code writer left two bugs in its new line. The owner chose a fix slice for the first one and a lead for the second (answer A).
  - A linked worktree of a submodule got a run folder of its own, and the check script read the wrong workspace file there. Fixed by S13.
  - Lead: a separate git folder named `.git` outside its checkout (`--separate-git-dir /x/foo/.git`) gives `/x/foo` as `M`. The line before S12 gave the same folder. A linked worktree of a repo made with `--separate-git-dir` gets its own `M` too. Git records no checkout for these layouts, so no line can find it.
- Bugs fixed by a code writer inside its own slice: none beyond the slice's own bug.

### Disputed tests

None.

### Guard tests

- **S12:** a normal clone and a linked worktree give the same `M` as before; the check script passes the workspace block and fails on another key from a submodule and from a `--separate-git-dir` repo. They guard The workspace wins and Another key in the block for the check script, which needed no change.
- **S13:** the S12 layouts give the same `M` as after S12.

### Base failures

None. The suite passed 155 tests before S12.

### Failed checks

None.

### Stops

- The question on the two bugs that the S12 code writer left: the owner answered A, a fix slice S13 for the linked worktree of a submodule and a lead for the rest.

### Notes

- Project rules: defaults (the repo has no `AGENTS.md` or `CLAUDE.md`).
- Check command: none.

## Fix round

Base: main

The round of a new verify run, after the build of the fix slices S12 and S13. The run had no verify rules file and checked by hand. Its test command was `python3 -m unittest`, the owner's earlier answer. It reported three findings.

### Findings

- **The Local changes table of `skills/CREDITS.md` had no row for the changes of four upstream skills** (`skills/CREDITS.md`, State: "Record every later change to an upstream skill in that table"). Route: Fix. Outcome: fixed. The rows of code-review, domain-modeling, grilling (with `RUN.md`) and pr now record the change. The code writer also recorded two more changes of the same rows: the code-review brief now names `rules.commit` and `commands.check`, and domain-modeling now writes the decision home as `rules.decision_records.decision_home`.
- **A stale sentence in `skills/CREDITS.md` said that a skill reads its rules from the repo guide or the OpenSpec config** (same rule). Route: Fix. Outcome: fixed in the bullet "Two changes hold in every skill", and in the Local skills entry of `idea-to-code:commit`.
- **The spec said that every method skill that runs alone stops at an old place, but the design and the code stop only the four skills that read a rule** (requirement Build, verify and a method skill alone stop at an old place). Route: Owner. The owner chose to narrow the spec to the four skills (answer A). Outcome: closed. The spec and the proposal name the four skills. The ledger entry q36 replaces q9.

### Commits

- `085ba69` docs(skills): credit the config changes of the upstream skills

### Questions put to the owner

- Which skills must stop at an old place: only the four method skills that read a rule (answer A).

### Leads

- The old-place paragraph and the paragraph "A key replaces only the default..." stand word for word in three or four skills.
- `RUN.md` and `skills/setup/check_config.py` each find the checkout through `core.worktree`, one in shell and one with a config parser of its own. The two can drift apart.
- The title of `a56e656` holds the uppercase "S12 and S13". It passes when the rule reads "starts lowercase".
- Six skill texts still name the ADR folder by its old heading form, "the `ADR folder:` of its `## Decision records`".
- Spec line 98 says "before its first other write", but explore and propose convert first.
- In a linked worktree of a repo made with `--separate-git-dir`, the check script and `RUN.md` find two different folders. The design puts this case out of scope.
- Setup step 5 does not say which keys the answer "keep its defaults" writes.
- The scenario The global OpenSpec config has no test and no trial run.

### Notes

- Project rules: defaults (the repo has no `AGENTS.md` or `CLAUDE.md`).
- Check command: none.
- Final state: `python3 -m unittest` passes 169 tests, `python3 -I -B maintainer/check_tree.py` gives 17 checks with 0 failed, and `python3 -I maintainer/check_page.py` gives ALL PASS.

## Build of the fix slice S14

Base: main

A new build run, after verify stopped on the owner's choice of a fix slice for its second-pass finding: the check script reported all of `rules.decision_records` as not read when `parts.glossary_and_decision_records` is off, but other skills still read `adr_folder`. This run started at S14, the first slice with open boxes. It counts as a resume: the earlier slices and their commits are in the sections above, and this section does not repeat their assumptions, bugs or failed checks. The branch was 1 commit behind `origin/main` at the start; the build went on, as the rule for a branch that is not the default branch says.

### Slices and commits

- **S14, Fix: the keys that the glossary switch leaves unread:**
  - `99f013c` test(maintainer): require the keys that the glossary switch leaves unread
  - `469b969` fix(setup): leave only the capture keys unread when glossary is off

Final state: `python3 -m unittest` passes 173 tests, and `python3 -I -B maintainer/check_tree.py` gives 17 checks with 0 failed.

### Assumptions

- **S14 test writer:**
  - The report line keeps the form of the script's reporter, `<file>: <dotted>: not read, because parts.<switch> is off`, because `CONFIG.md` gives no wording.
  - The tests match `: <dotted>: not read, ` on each line, so that the whole block and each key are told apart.
  - Each of the three keys must be reported exactly once.
  - The fixture values are placeholders; the paths they name need not exist.
  - The Done when clause "each key that it reports is read only inside the capture" is a fact about skill text, not about the script, so no test covers it. Task 14.2 settles it by a search.
- **S14 code writer:**
  - The search of `skills/` for the three keys and their labels ("Decision home:", "Cross-repo decisions:", "Term backing:") found them read only in `skills/domain-modeling/SKILL.md`. Code review, verify, diagnosing-bugs, tdd, `ADR-FORMAT.md` and setup step 5 read only `adr_folder`. So no owner question was needed.
  - "The line of that switch" in `CONFIG.md` is the intro paragraph of `## parts`, the only text that says what an off switch leaves unread. The table row stays as it was.
  - A write that the owner asks for while the switch is off (`domain-modeling/SKILL.md`) counts as part of the capture. The old whole-block report had the same edge.

### Bugs, fix slices and leads

- No bug fixed or left beyond the slice's own behaviour.
- Lead: the title of the tests commit `99f013c` has 73 characters, one over the subject limit. It was counted after the commit; the commit stays, because the flow never amends.

### Disputed tests

None.

### Guard tests

- **S14:** `test_guard_the_check_passes` guards that the check script exits 0 with the switch off (scenario A switch disagrees with a value, "the check script reports the key and passes"). `test_guard_the_adr_folder_is_not_reported` guards that `rules.decision_records.adr_folder` is not reported (Done when of S14).

### Base failures

None. The suite passed 169 tests before S14.

### Failed checks

None. The code writer's own first run failed check 7 of `maintainer/check_tree.py` on a comment that named the skill without `idea-to-code:`; it reworded the comment before it reported.

### Stops

None.

### Notes

- Project rules: defaults (the repo has no `AGENTS.md` or `CLAUDE.md`).
- Check command: none.

## Fix round

Base: main

The round of a later verify run, in a fresh session. That run had no verify rules file, by hand, and its test command was `python3 -m unittest` (the owner's answer of the first verify run). Its first pass reported three findings.

### Findings

- **The commit skill skipped too much with the release switch off** (requirement A switch that is off wins). With `parts.commit_type_releases` off, the section Release impact of `skills/commit/SKILL.md` told the reader to skip the rest of the section, and that rest holds the rule of a breaking change and the points `Scope:`, `Subject:`, `Body:` and `Tests commit:`. Route: Test first. Outcome: fixed. The paragraph of the switch now names what it skips: the read of the release tool and of `Releases:`, the two bullets under it, `Typing:` and `Title check:`. The code writer read every other passage of the diff that reads a switch, and found no other skip of this kind.
- **The branch could not merge into the default branch** (`design.md`, Risks). The default branch had taken in the new `workflow.html`, the release with release-please and the release 0.2.0, and a merge stopped in `README.md`, `maintainer/README.md` and `workflow.html`. Route: Owner, then Fix. Outcome: fixed. The branch took in `main`. On the new page, the setup command and `i2c.yaml` stand on the screen Try it, and the `gates` block stands in the owner notes of the plan gate and of the result gate. Two edits of the old page have no place on the new one, because the new page no longer makes those statements: the words "no workspace block" and the list of the repo's own files.
- **The title of the tests commit `99f013c` holds 73 characters** (the subject rule: under 72). Route: Past commit. Outcome: the owner keeps it; the record is below.

### Commits

- `3228bcb` chore: merge main and move the doc edits onto the walkthrough page
- `492ef5c` test(commit): cover what the off switch of release impact skips (`Tests-For: verify`)
- `f8de638` fix(commit): skip only the release read when its switch is off

The merge commit changed one test file, because the merge forced it: `maintainer/test_workflow_html.py` got the constant `WORKFLOW_HTML` back, which the test of this change reads and the default branch had removed. The test lock does not read a merge commit.

### Guard tests

- `test_switch_paragraph_does_not_skip_the_rules_that_stay` and `test_breaking_rule_and_points_stay_unconditional` guard that the rule of a breaking change and the four points stay outside the switch (requirement A switch that is off wins). Each failed on a broken copy of the skill text.

### Questions put to the owner

- When the branch takes in the default branch: in this fix round (answer A).
- The title of `99f013c` with 73 characters: keep it as it is (answer A, the record is below).

### Leads

- The check script reports fewer keys than the skills leave unread. With `parts.specs` off it reports none of `commands.test`, `commands.test_files` and `rules.commit.tests_commit`, and with `parts.commit_type_releases` off it does not report `rules.release.release_tool`.
- With `parts.glossary_and_decision_records` off, a write that the owner asks for still reads the three keys that the check script reports as not read.
- This repo holds no `i2c.yaml` of its own.
- The follow-up line of `tasks.md` on raising `version` may be stale, because release-please now sets the version on the default branch.
- The scope `branch` of the merge commit `f2d0105` names no part of the repo.
- The spec says that a step command runs the check script before its first other write, and explore and propose convert an old place first.
- The scenario The global OpenSpec config has no trial run.
- Four smells of the code review: `parts()` and `gates()` of the check script share one shape, the `file` parameter travels through `Checker`, the lookup of the primary checkout stands in Python and in shell, and the tests repeat `scrub()` and one subprocess call.
- `test_breaking_rule_and_points_stay_unconditional` ends on a loop whose assertion always holds.

### Notes

- Project rules: defaults (the repo has no `AGENTS.md` or `CLAUDE.md`).
- Check command: none.
- Final state: `python3 -m unittest` passes 256 tests.

### Answers

- Answer: past | 99f013ccbe46e2b9687610556827be8ce8e601f1 | keep | commit title of 73 characters, the rule is under 72 | 2026-12-06T11:23Z

## Fix round

Base: main

A second round of the same verify run, on the owner's word (answer A). The second verify pass had one finding left, and the flow gives a verify run one round.

### Findings

- **The setup skill wrote the plugin source without the branch `stable`** (`docs/reference/setup.md`, row Repo setup: "with the `ref` `stable`"; `openspec/specs/plugin-release/spec.md`, requirement The stable branch). The merge of the first round brought the release change, and it made the JSON block of `skills/setup/SKILL.md` stale: a repo that setup wrote would follow `main`. Route: Test first. Outcome: fixed. The block now holds `"ref": "stable"`, and a test fails when the source of the skill differs from the source of the README section Name the plugin in a repo. The code writer read the other texts of the change for a statement on the install, the marketplace, a branch or a version, and found no other stale one.

### Commits

- `adac91e` test(setup): require the stable ref in the settings that setup writes (`Tests-For: verify`)
- `a948204` fix(setup): name the stable ref in the settings that setup writes

### Questions put to the owner

- The setup text with no `ref` after the first round: fix it now, in a second round (answer A).

### Leads

- `maintainer/test_commit_release_switch.py` compares paragraphs with `is not`, which never matches, and one assertion of its last test always holds. The tests still fail on a wrong text.
- `skills/commit/SKILL.md`, Release impact: the words "the two bullets under it" are hard to place, because the bullets stand under the next paragraph.
- `README.md` says twice that setup makes no commit, and it restates the rule of the old places. The code review calls both a judgement call under One home.
- The follow-up line of `tasks.md` on raising `version` is stale: release-please now sets the version.
- The default branch gained one commit during the first round (`e77d0be`, two new documents). It merges with no conflict, and the branch has not taken it in.

### Notes

- Project rules: defaults.
- Check command: none.
- Final state: `python3 -m unittest` passes 258 tests.

## Fix round

Base: main

A third round of the same verify run, in a short form on the owner's word (answer C). The third verify pass had one finding left. The owner chose a fix with no test first and a narrow last pass: the test command, the test lock, the tree check and a read of the changed file by the session. No fresh code review and no new OpenSpec comparison ran after this fix.

### Findings

- **The key reference left out skills that read a key** (`design.md`, Where the keys are documented: the file lists "the skill that reads it"; task 2.2). Route: Fix. Outcome: fixed. In `skills/setup/CONFIG.md`, the cell Read by of five rows now names each skill that reads the key: `parts.specs`, `parts.side_steps`, `parts.check_scripts`, `commands.check` and `commands.slice_check`. The code writer checked every other row and left it as it was.

### Commits

- `7e2c954` fix(setup): name each skill that reads a key in the key reference

### Questions put to the owner

- The incomplete column after the second round: a short fix, with no test and a narrow pass (answer C).

### Leads

- No test guards the column Read by against the skills, so it can fall behind again.
- `examples/i2c.yaml` tells a person to delete a key that equals its default, and setup writes each key that it asked about. Both give a valid file.
- `skills/CREDITS.md` says in the entry of the build skill that the plugin ships no check script, and the plugin now ships the check script of `i2c.yaml`.
- The check script says to install PyYAML with `pip`, and the setup skill says by the package manager of the machine.

### Notes

- Project rules: defaults.
- Check command: none.
- Final state: `python3 -m unittest` passes 258 tests, and `maintainer/check_tree.py` passes 17 checks.
- The last pass was narrowed on the owner's word. The pass before it ran every check, and its one finding is the one this round fixed.
