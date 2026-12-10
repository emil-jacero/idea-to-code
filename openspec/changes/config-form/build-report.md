# Build report: config-form

Base: main

Project rules: i2c.yaml rules.release, rules.pull_request, rules.merge, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before each code commit and before the docs commit

## Slices and commits

Before the first slice, the default branch had gained two commits (release 0.8.0). They are merged into the working branch as `6c95145`, with no conflict. The claim check then listed three claims whose files had changed. Each was looked up again, each kept its mark, and the first tests commit carries the ledger.

| Slice | Commits |
| --- | --- |
| S1: The check script reads the new form | `0f4a8bc` test(config): cover the new form in the check script; `71b77e2` feat(config)!: read the new form of i2c.yaml in the check script |
| S2: The check script reads the workspace file and acts on the version | `db4c93e` test(config): cover the workspace file and the version checks; `f8ea56a` feat(config): check the workspace file and act on the version |
| S3: The migration program | `7853f51` test(setup): cover the migration program on old config files; `c747b7a` test(setup): let the migration program name the old review key; `ad02315` feat(setup): add the migration program for the config file |
| S4: The ledger tool reads the autonomy from the workspace file first | `2a57039` test(ledger): cover the autonomy from the workspace file; `d910daf` feat(ledger): read the autonomy from the workspace file first |
| S5: The compaction hook reads its switch in the global block | `100aeac` test(hooks): cover the switch of the hooks in the global block; `93abce2` feat(hooks): read the switch of the hooks in the global block |
| S6: Setup migrates, asks the places and runs again | `54d166f` test(setup): cover the migration in setup, the guide and the version; `69b3135` test(setup): let a file name pass the search for old keys; `47c2435` feat(setup): migrate the config file and ask the places of a repo |
| S7: The skills read the global block | `b8dd881` test(skills): cover the global block in the skills that read it; `16ad3a7` feat(skills): read the global block in the skills that use it |
| S8: The skills read the repo block | `f5397a2` test(skills): cover the repo block in the skills that read it; `96127c4` feat(skills): read the repo block in the skills that use it |
| S9: No file of the kit names a key of the old form | `49eb2aa` test(tree): cover the rule on keys of the old form in the kit; `cb6fde2` feat(kit): name no key of the old form, with a tree check rule |

## Assumptions of the writers

Each line gives the question and then the choice.

### S1

Test writer:

- What does "fails and names the key" mean? Every line of the output names the key.
- What is "one finding"? Exactly one line, which names `/idea-to-code:setup` and `i2c.yaml`.
- What is the form of a line of `--keys`? The key is the first word, with the words switch, required or optional. The option needs no `--root`.
- Which keys does `--keys` list? Each leaf key of the layout, `repo.rules.own` included.
- What does "stands in the list" mean for the list of the keys? A code span in `CONFIG.md`.
- What does the example hold? `version: 1` as its first line, and `global.compaction_hooks: on`.
- Does a switch still accept a YAML true or false? Yes.

Code writer:

- What does `--keys` say for `global.plannotator`? Required, with a note that a workspace file may leave it out.
- Does `--keys` list more than the leaf keys? Yes: `added` and `read` of the four sections, and `workspace`.
- Where do the ADR folder and the tracking go? Out of the rules sections.
- What does the example show for the four places? Placeholder values.
- What may `workspace` hold in a root file? An empty mapping, and a root file with `workspace` and no `global` is a finding.
- Which numbers does `version` accept in this slice? Any whole number from 1 up. Behind and ahead belong to S2.

### S2

Test writer:

- Does a workspace file hold the block `global`? Yes: the spec and the code of S1 require it.
- What does "Plannotator is on for the repo below" mean with a repo file above? No chief report, and no line that names the file above.
- Which file does the chief report read first? The workspace file, for both keys.
- Does the version check apply to the workspace file? Yes. Only a file that is ahead is tested.
- How does a line name a file? By its full resolved path.

Code writer:

- Which line does a stated `global.models.<size>` get? A win line of its own.
- Is a file that is ahead checked key by key? No: it gets one finding.
- What does a file below the oldest working version get? One finding and no key check.
- How many `news:` lines? One per file that is behind and still works, and only when the run passes.
- How does a switch print in a win line? As `on` or `off`.
- The chief report names no dotted key, so that no other line names a key that a win line names.

### S3

Test writer:

- Which release judges the example file with the older keys? Release 0.5.0, because release 0.7.0 refuses those keys.
- What is a given value of the wrong kind? An empty value.
- What is the line of a comment? Its line number in the old file, counted from 1.
- Where does a comment between two blocks stand? At the next key.
- Which keys does the report name? Leaf keys.
- How is a part switch that is off reported? As removed.
- Where do the top comments stand in the new file? After `version: 1` and before `global:`.
- How does a switch written as `true` come out? As `on`.

Code writer (the first, with the second in agreement):

- How is a value of `--set` read? As plain text, kept as given. A blank value exits 1 and names the key. A key that no migration needs exits 1. A key that this file does not need is ignored with a `note:` line.
- What does a bad command line do? Exit 1, because exit 2 means no `i2c.yaml`.
- What does a file that is no valid YAML do? Exit 1 with the parser message, and nothing is written.
- What does an unknown old key do? Exit 1. A value of the wrong kind gives the finding of the check script and exit 1.
- What does `--dry-run` do when a value is needed? It prints the moves and exits 3.
- When is a file a workspace file? When it holds `workspace` and none of `parts`, `gates`, `commands` or `rules`. Its `agents` keys move to `global`. Beside the blocks of a repo, each key of `workspace` is removed and printed, and the file is a repo file.
- Which key wins when an old and a newer key stand together? `agents.autonomy` over `parts.chief_of_staff`, `parts.plannotator` over `parts.review_tool`, and `rules.own.tracking` over `rules.tracking`. The losing key is printed as removed.
- Which ADR folder does the old sentence name? The first path in backticks that the repo holds, else the first word that ends in a slash. When none exists, the sentence is removed and printed in full.
- What does the report say when the glossary switch was off and the folder exists? A `note:` line: the offer of a decision is now on.
- What happens to a section that a removal emptied? It is dropped. An old `rules.own: {}` stays.

### S4

Test writer:

- How does the output name the workspace file? The line holds the path of that file. A value from the repo file names `i2c.yaml`. A file above with the block `repo` is not named.
- How does "A run in a repo at chief" map to this seam? Through the test of the print command for a default of chief.

Code writer:

- Does the ledger tool share the lookup of the folder above the main checkout? No: it holds a small copy, so that it imports nothing from another skill. Two copies can drift.
- What does the print command do with a file from before the version? It reads only `global.autonomy`, so it prints `step default`.
- What does a file that does not parse do? A refusal, as before. A value that is unknown counts as no value.
- When does a file above count as a workspace file? When the key `workspace` is present.

### S5

Test writer:

- Which folder holds the workspace file? Only the folder directly above the main checkout.
- Does the workspace file win over a repo file of the old form? Yes.
- Which layouts must the line pattern read? Two spaces of indent, a comment behind the value, single and double quotes, the key below a nested block, `global` below `repo`, a key of the same name in another block, and a key in a comment line. Four spaces of indent and the values true and false are not tested.
- Does the hook after a compaction follow the workspace file? Yes.

Code writer:

- How does the hook find the folder above the main checkout? With its own lookup, which it had for the run folder. When git fails, it reads no workspace file.
- What does a file with a `version` and a block `parts` do? It is read only at `global`.
- What does an empty value mean? No key. Any value other than off or false leaves the hooks on.
- What does a repo with no `i2c.yaml` and a workspace file above do? The hooks stay silent, as before.

### S6

Test writer:

- Where must the rule on a comment stand? In the setup skill or in the migration guide.
- How are the six parts of a section found? Each is a heading of the third level with a key word, under a heading `## Version <n>`.
- What does "the guide is behind" raise in the copy? Only the current version in the check script.
- Does the record hold whole lines of `--keys`? No: names only.
- Where does the comparison with the record live? In test code, the function `owed()` in `maintainer/test_setup_version.py`.
- Does the ban on old keys hold for the setup skill and the conversion file now? Yes.
- Does a copied file other than the OpenSpec config need a test? Yes: one for `examples/verify.md`.

Code writers:

- Which place is the reference of the four places? The check script.
- What does step 5 ask in a repo that the migration brought current? Only the named choice and what the guide names.
- What does a run with an input that names a choice do in a current repo? It asks that choice. Only a run with no input is silent.
- Where does a comment go back? A comment on the line of a key goes on the line of the new key. A note between two blocks goes above the new key.
- Does the guide say that the file of a repo is final? No. The first writer wrote it from a goal of the design. The second writer changed it, because the spec says that the reference calls the form not final: "A later version may change the form again, and a new version may stop the step commands until setup has run."

### S7

Test writer:

- How does a skill point at the rule that the workspace file wins? With one sentence that holds `CONFIG.md`, the words workspace file and wins.
- Which key does the worker skill read? No scenario says. No test makes it name one.
- What is a global key of the old form? The three of the Done when line, and `parts.review_tool`, `parts.compaction_hooks`, `parts.chief_of_staff` and `workspace.review_tool`. A file name is no key.
- Where may the rule of a lone clone stand? In the Inbox skill or in the list of the keys.

Code writers:

- What happens to the two phrases of the tree check that no file requires? They are removed.
- Where does the sentence on `global.plannotator` go in the owner gate? Into the line of step 3 that reads the switch.
- The worker skill reads no key of the block `global`, so it did not change.

### S8

Test writer:

- Where do the tests outside the three named files go? Into a new file, `maintainer/test_repo_block.py`.
- What counts as a key of the old form in a program? Only a key in a string or a comment. Code such as `commands.add_parser` does not count. A key built at run time cannot be seen.
- Does a block name of the old form count? Yes: the name in backticks and then the word block, as in "the `rules` block".
- Is the label `ADR folder:` still allowed in a skill? No: the ADR folder is the place `repo.adr_folder`, and the list of the keys holds no `repo.rules.decision_records.adr_folder`.
- Does `repo.tracker` get the same test as the store? Yes: the requirement names both.
- What may the commit skill skip when the key of the releases is absent? `Typing:` and `Title check:`, as the old switch did when it was off.
- What does "No place for a decision" mean for the text of before? The offer of a new reference file goes.
- How do the tests reach the phrases of the tree check? The tree check must fail on a copy in which the new key is scrubbed.

Code writer:

- Where does the track question take its words from? From `repo.rules.own.tracking`, where the old sentence on tracking moved.
- What does the track question name for `repo.tracker`? Its kind and its place.
- Do the plain words "glossary file" in the other skills change? No, and the phrase of the tree check for them stays.
- Is the release tool read when the key of the releases is absent? Yes.
- Does a repo with no `repo.adr_folder` have a default ADR folder? No.

### S9

Test writer:

- Does the rule of the tree check hold the block names of the old form too? Yes: the name in backticks and then the word block, and the same in a `code` element of the page. The page named the old form only that way.
- Does the rule hold the label `ADR folder:` and the words on check scripts that are on? No. They are no keys, and nothing outside `skills/` names them.
- What must a failure name? The file and the line.
- How does a guard on a planted line check? It asserts that no failure names that line. One test holds that the tree check passes on the kit as it is.

Code writer:

- How does the tree check hold the pattern for an old key? It holds a copy of its own, because it imports no test file.
- How does the rule pass the keys of the OpenSpec config in the example? It leaves out only `rules.specs` and `rules.design`, so a key of the old form in a comment of that file still fails.
- What does the rule do with a program that cannot be read as code? It reads all its lines, so that a syntax error hides no key.
- What does the reference of setup say on a run in a current repo? It shows the values that the repo holds, and it changes a choice only when the owner names it, as the setup skill says.

## Bugs, fix slices and leads

No fix slice was added.

Bugs fixed, each in code of its own slice before the code commit:

- S3, first code writer: an old file with `rules.own: {}` and `rules.tracking` lost the tracking. The empty mapping overwrote the mapping that held it, in `StepToOne.set`. The fix keeps a mapping that exists.
- S3, second code writer: the report printed a key that the loader reads as a boolean, such as `on` under `rules.own`, as `True`. The report now names the key as the old file wrote it. The repro is an old file with the keys `on`, `yes`, `no` and `off` under `rules.own`, run with `--dry-run`.
- S3, second code writer: an old file with `parts: {}` ended with the message that `parts` is no mapping. The block is now printed as removed. The file still exits 1, because the new file would lack the required switches.

Leads, none of which a slice needed:

- The ledger tool holds a copy of the lookup of the folder above the main checkout. The check script holds the first, and the compaction hook has one of its own. Three lookups can drift.
- The search for old keys treats program code and the OpenSpec config with care: see Disputed tests, S6.
- The pattern for a key of the old form stands in four places: three test files and the tree check. No check holds that the four mean the same.
- The search for old keys cannot see a key that a program builds at run time, a key in YAML form in a fenced example, or prose that names an old block with no word block.
- In the slice-build skill the sentence "Read each switch before the other keys of its part" stays, though `repo.specs` is the only value switch there. The words on a glossary file that the repo guide names stay beside the key `repo.glossary`, because a phrase of the tree check holds them in several skills.
- The migration guide and the reference differ in tone on one point by design: the design calls the file of a repo final after this change, and the spec has the reference say that the form is not final. The guide follows the spec.

## Disputed tests

- **S3, `maintainer/test_owner_gate_inbox.py`, `test_no_file_under_skills_holds_review_tool_but_the_setup_mend`.** The code writer reported it. This older test allowed the text `review_tool` in three files of setup only, and the migration program names that key, because it moves it. Ruling by the spec: the spec backs the code writer. The requirement "The kit names only keys of the current form" leaves the migration program and the migration guide out. Correction commit: `c747b7a`. Slice S6 then rewrote the test for the program and the guide, and removed the old guard beside it.
- **S6, `maintainer/test_setup_choices.py`, `test_the_skill_names_no_key_of_the_old_form` and `test_the_conversion_names_no_key_of_the_old_form`.** The session found it in the report of the code writer, which had left the file name `examples/project-rules.md` out of the setup skill to pass. The pattern for an old key matched the text `rules.md` in that file name. Ruling by the spec: both tests were wrong, because the requirement speaks of keys of `i2c.yaml`, and a file name is no key. Correction commit: `69b3135`, with two guard tests of the pattern. A second code writer put the file name back.

## Guard tests

- S1: `TestWorkspaceBlock.test_another_key_in_the_block_one_folder_above_fails` guards the scenario Another key in the block. The report of the test writer did not mark it. The session read its diff: only a comment and the repo file of its fixture changed. `test_a_broken_config_file_stops_the_start` in `maintainer/test_idea_skill.py` guards A step command meets a broken file.
- S2: `test_guard_another_key_in_the_block_fails_and_names_the_key_and_the_file`, with the same check from a linked worktree, a submodule, a separate git folder and a linked worktree of a submodule, guards Another key in the block. `test_guard_the_file_above_is_a_repo_file` guards The file above is a repo file. `test_guard_chief_with_plannotator_off_in_the_repo_file` guards Chief with Plannotator off. `test_guard_a_lone_clone_passes_from_both_checkouts` guards A lone clone.
- S3: the corrected `test_no_file_under_skills_holds_review_tool_but_the_setup_mend` guards No skill opens the old Review, with the exception of the migration program.
- S4: three tests guard No value anywhere (the default of the flow, no `i2c.yaml`, a workspace file that states no autonomy). `test_the_run_file_wins_over_the_default_of_the_project` guards Both places hold a value. `test_the_run_file_wins_over_the_workspace_file` guards the order of the requirement. `test_a_run_started_as_a_new_inbox_thread_holds_run_with_source_thread` guards A run started as a new Inbox thread.
- S5: `test_the_key_is_absent` and `test_a_layout_with_no_switch_off_in_the_global_block_runs_the_hooks` guard The key is absent. `test_a_checkout_that_is_not_set_up` and `test_no_summary_is_saved_in_a_checkout_that_is_not_set_up` guard their scenarios of the same names. `test_a_session_in_a_subfolder` guards A session in a subfolder. `test_a_file_from_before_the_version` guards A file from before the version.
- S6: eight tests in `maintainer/test_setup_choices.py`, each named `test_guard_...`: on a no the workspace file stays (The owner says no), the attribution line and the check script after each write (The attribution line), chief needs Claude Code and Plannotator (The owner takes the default), setup makes no run and the input names a choice (Text after the command), a key in both places (A key stands in both places), and the conversion first with one question (A repo set up the old way). Two more guard the pattern for old keys: `test_guard_a_key_of_the_old_form_is_found` and `test_guard_a_file_name_is_no_key`.
- S7: the kept tests of these scenarios pass before the text: Plannotator is off, The owner types in the chat, the three scenarios of the gates in the Inbox, The gate in the chat, Plannotator is off for the chief, The chief of staff skill is loaded in agy, No model in the config and A build in agy. New guards: `test_guard_autonomy_rule_names_global_autonomy_chief_in_the_first_answer` (The rest of the plugin in agy), `test_guard_config_md_says_the_workspace_file_wins_for_each_key_of_global` (The workspace wins), `test_guard_config_md_says_a_key_the_workspace_leaves_out_keeps_the_repo_value` (The workspace leaves a key out), `test_guard_the_start_of_each_step_command_holds_the_check_script` (A build in a repo that is behind), and two guards of the pattern for old global keys.
- S8: `test_guard_the_decision_goes_into_the_decision_home_on_a_yes` guards A decision home and no ADR folder. `test_guard_a_write_that_the_owner_asks_for_still_runs` guards the requirement on the offers. `test_guard_the_project_rules_line_of_the_commit_skill_names_i2c_yaml` guards The commit skill reads its rules. `test_guard_a_gate_that_is_off_has_the_outcome_off_and_names_the_config_file` guards A gate is off. `test_guard_the_default_word_cap_is_250` guards No word cap in the file. Three guards hold the search of the Done when line: `test_guard_the_two_files_left_out_exist`, `test_guard_python_code_is_no_key` and `test_guard_a_key_in_a_message_or_a_comment_of_a_program_is_found`.
- S9: twelve guards in `maintainer/test_no_old_key.py`. Two guard The migration guide names an old key: the guide and the program may name `parts.enhancement_store`. Six guard what is no key: program code, a file name, a file name in a URL, words of prose, a key of the current form and the block `workspace`. `test_guard_the_tree_check_passes_on_the_kit_as_it_is` guards the second half of the Done when line. Three guard what the rule leaves alone: the keys of the OpenSpec config in the example, the kit's own config file and the folder `openspec/`.

## Failed checks and repeat rounds

No red check, no test lock and no check command failed.

- S3, the full test command after the first code writer: one failure, the disputed test above. The code was set aside, a test writer ruled, and a second code writer finished the slice. It also read the program as a second reader and fixed two bugs.
- S6, no failed check: the session set the code aside for the dispute round above, and a second code writer finished the slice.
- S7, no failed check: the session read the text of the first code writer and found four sentences that pointed at the list of the keys by a path of the kit, `skills/setup/CONFIG.md`. A repo that uses the plugin holds no such path. A second code writer changed them to the form of the other skills: the `CONFIG.md` of the `idea-to-code:setup` skill.
- S8 and S9: one test writer and one code writer each, with no repeat round.

No base failure and no checkout failure came up. The test command ran as `i2c.yaml` gives it at every step. One run takes more than ten minutes by now, so from S7 on the session ran it as a background command with its output in a log, and read the end of the log.

## Corrections of the plan

- Task 3.1 said that each old example file passes the check script of release 0.7.0. The example with the older keys cannot, because release 0.7.0 refuses those keys. It passes the script of release 0.5.0. The task says so now, in the code commit of S3. No requirement changed.
- Task 4.4 asked for a new phrase of the tree check beside each old phrase on two skill texts. The tree check held no phrase on the sentences that changed, so none was added.
- The migration guide names one more stale line than the plan knew: release 0.8.0 changed the rule on the `## Slices` section in the example OpenSpec config after the plan was written.
- Task 7.3 names the worker skill. It reads no key of the block `global`, so it did not change. Two more files held a global key of the old form and were corrected in S7: `skills/grilling/SKILL.md` and `skills/CREDITS.md`.
- Task 8.3 names `skills/build/SKILL.md`. It held no key of the old form, so it did not change. Two files that no task names held one and were corrected in S8: `skills/idea/LEVELS.md` and `skills/domain-modeling/ADR-FORMAT.md`. The first came with release 0.8.0, after the plan was written. The plan did not name the second.
- The record of version 1 stands under `maintainer/fixtures/setup-version/1/`, as task 6.7 says, and the code commit of S6 carries it. The test lock of S6 left that one folder out, because the task gives it to the code writer.

## Rules that changed with the spec

Three rules of the skills changed their meaning, not only a key name. Each follows a scenario of the spec:

- A repo has an ADR folder only when `repo.adr_folder` names it. The default "`adr/` where it exists" is gone. The migration program writes the key when the repo holds the folder.
- With no ADR folder and no decision home, the grill makes no offer to record a decision. The offer of a new reference file is gone (scenario No place for a decision).
- With no `repo.rules.release.releases`, the commit skill skips the typing rule and the title check, and it still reads the release tool.

## Stops

None. The build ran from the first slice to the report in one session.

## Answers of the owner in the build

None. The build put no question to the owner.

## The docs pass

Docs commit: `db21c9c` docs(reference): describe the version, the migration and its checks.

The last slice, S9, corrected each document that names a key. The docs writer then read the diff of the build and the change folder for what a key search does not find. It corrected three documents:

- `docs/reference/setup.md`, two new blocks in The setup command. The first is on the version: a whole number from 1, what a file with no version is, and what the check script does at the start of a step command with a file from before the version, behind the plugin, or ahead of it. The second is on the migration: the program, its four exit codes, what it prints, and the guide with one section for each version.
- `docs/reference/optional-parts.md`, two sentences: `repo.openspec_store` is the switch of the enhancement store, and `repo.tracker` is the switch of the tracker issue.
- `maintainer/README.md`: the two new checks of the tree check (the version in four places, no key of the old form in the kit), the stored record of the version, and the tests of the migration program and of the guide.

Read and left as they are: the other documents under `docs/reference/`, `README.md`, `profiles/TEMPLATE.md`, `examples/project-rules.md`, `GLOSSARY.md`, `docs/decisions.md`, `docs/design/capture-system.md`, the dated records under `docs/research/`, and `CHANGELOG.md`, which the release tool writes.

Assumptions of the docs writer:

- Is a file that is too old to work a case of its own in the reference? No: the oldest working version is 1, so it stands in one sentence with a file from before the version.
- Do the two sentences on the switches belong in the document of the optional parts? Yes: each part said when a project needs it and named no key.
- Does the line "one small optional part: check scripts" in the index of the reference change? No: the check scripts are still an optional part, and the line names no key.

After the docs commit: the whole suite passes with 1677 tests and 8 skipped, and the tree check passes with 19 checks.

## Fix round

The round after the first verify pass. Base: main.

Project rules: i2c.yaml rules.release, rules.pull_request, rules.merge, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the fix commit

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| The example config wrote two keys with a text that says the part is absent: `repo.rules.release.releases` ("Types carry no release meaning, ...") and `repo.rules.decision_records.decision_home` ("No decision home."). A present key turns its part on, by the requirements "A key that names a place or a command is the switch of its part" and "The offers to write a term or a decision follow the places". The same text reaches a migrated file, and the migration guide said nothing of it | Test first | Fixed in `6baac31`. The example shows both keys with a placeholder and a note, as it shows the places and the two check scripts, and its header says that a key that is the switch of its part has no default. The setup skill says that an answer of none on either key writes no key, and that keeping the defaults of a section writes neither. The list of the keys says the same of the example. The migration guide has a new point in the section of version 1: the session shows the owner a moved key whose text says there is none, and asks whether to delete it |
| `profiles/TEMPLATE.md` said that the kit skills use `adr/` as the ADR folder. The change removed that default | Fix | Fixed in `6baac31`: the sentence names the folder of `repo.adr_folder` only. A search found no other text that gives `adr/` as a default of the skills |

No finding was about a past commit, and the test lock of verify listed no commit. No finding went to the owner.

### Questions to the owner

None.

### Commits of the round

- `fd92b80` test(setup): hold that no switch key says its part is absent (Tests-For: verify)
- `6baac31` fix(setup): show no switch key with a text that says none

### Tests of the round

Five new tests in three files, and no existing test changed. Red before the fix: the example holds no switch key with a text that says none (one test, two keys), the setup skill writes no key on an answer of none for the rule on releases and for the decision home (two tests), and the section of version 1 of the guide names the decision home that says none (one test). One guard: the header of the example still names the switch of a part.

After the fix the whole test command ran 1682 tests with no failure and 8 skipped, and the check command passed with 19 checks. The test files stand as the tests commit of the round left them.

### Assumptions of the writers

- Test writer: the decision home counts as a switch key for the example and for setup, though the requirement lists seven keys, because a present decision home turns the offer of a decision on (which keys does the rule hold for?). A text says none when it starts with the word no or holds "no release meaning" (how does a test tell such a text from a value?). The setup rule is one sentence with the key, the word none and the words no key (which form does the rule take?). The guide names the key and the old text anywhere in its section of version 1, and the test fixes no act of the session (how must the guide name it?).
- Code writer: a switch key stands in the example as a key with a placeholder and a note, not as a line in a comment, so that the example reads one way for each such key (which form shows a switch key?). For an old default text in a migrated file the session asks the owner whether to delete the key, and the program keeps its rule (what does the session do with it?).

### Leads

From the first verify pass. This round changed none of them:

- The lookup of the primary checkout stands three times: in the check script, in the ledger tool and in the compaction hook. The pattern for a key of the old form stands in four places: three test files and the tree check.
- `skills/setup/migrate_config.py` repeats code: `switch` and `as_switch` differ only in the raise, and the handling of the old review key stands in `parts_key` and in `workspace_key`.
- `skills/ledger/ledger.py`, in `cmd_autonomy_show`: the name "workspace file" in `places` is never printed, because the path is printed in its place.
- `maintainer/check_tree.py` holds comments that describe the old form as the form of today: near the lines 516, 691, 699 and 724.
- After the switch of many repos went, `skills/code-review/SKILL.md` and `skills/slice-build/SKILL.md` say only "First resolve the repo the work is about". A repo below a workspace may now be asked which repo the work is about.
- `docs/decisions.md`: a consequence of the new decision entry says that the four keys of the places mean the same in a repo file and in a workspace file. In this change a workspace file accepts none of them, so the sentence speaks of the workspace change that follows.
- The merge commit `6c95145` keeps the default title of git, which has no Conventional Commits form. The commit rules name no merge commit.

One more, from the test writer of this round:

- With the old switch `parts.glossary_and_decision_records: off`, the migration program still moves `rules.decision_records.decision_home`, as the table of the design says, and the key then turns the offer of a decision on. The requirement on the five switches says that the values of a part whose switch was off are removed. The design says of the ADR folder, in the same case, that the offer is now on. The guide now tells the session to say so to the owner and to ask whether to delete the key. Whether the program should remove the key itself is open.

## Fix round

The round after the second verify pass. Base: main. The first round stopped with three findings open, and the flow allows one round per verify run. The owner answered each open point, and a new verify run started this round.

Project rules: i2c.yaml rules.release, rules.pull_request, rules.merge, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the fix commit

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| With the old switch `parts.glossary_and_decision_records: off`, the migration program moved the three rules on decision records into the new file. The requirement "The first step turns five switches into places" says that the values of a part whose switch was off are removed | Owner, then Test first | The owner chose the spec: the program removes and prints the three rules. Fixed in `351a46d`. The table of the design holds the case now. The ADR folder keeps its own rule: with the switch off, the program still writes `repo.adr_folder` when the folder exists |
| The same rule at a second place, which the test writer of this round found: with `parts.commit_type_releases: off` the program removed `rules.release.releases` and moved `rules.release.title_check` and `rules.release.typing`. The check script of release 0.7.0 lists all three as the values of that part | Test first | Fixed in `351a46d`: the program removes and prints all three, and the table of the design says so. The session added this place by the owner's answer to the first finding and by the rule of the round: a finding is fixed at every place that breaks the same rule. No question went to the owner for it |
| `skills/setup/MIGRATE.md` said in one sentence that the values of a switch that was off are removed, and in another what the session does with a decision home that moved with that switch off | Fix | Fixed in `351a46d`: the sentence on a decision home that moved with the switch off is gone, because that case cannot happen any more. The point on a removed value names the six rules of the two old switches, and says that a decision home that the owner adds turns the offer of a decision on. The point on a text that says there is none says that the program moves the two keys only when their old switch was on |
| `docs/decisions.md` said that the four keys of the places mean the same in a repo file and in a workspace file. A workspace file accepts none of them in this change | Owner, then Fix | The owner chose to correct the sentence. Fixed in `351a46d`: the consequence reads "leave room for the same keys in a workspace file, which the workspace change that follows adds". Nothing else of the entry changed |
| Three leads of verify: comments in `maintainer/check_tree.py` that describe the old form as the form of today, two exceptions in its check 5 that match no text any more, and a value in `skills/ledger/ledger.py` that is never printed | Owner, then Fix | The owner chose to clear them in this round. Fixed in `351a46d`: five comments of the tree check name the form of today (the blocks `repo.rules`, `repo.commands` and `repo.gates`, the key `global.plannotator`, and the phrase on a second run of setup). Check 5 lost three exceptions that no text could reach, and its message and its docstring say what is left: `adr/` stands only in a fenced file tree of the domain skill. The print command of the ledger tool lost the label that it never printed, and its output is the same |

No finding was about a past commit, and the test lock of verify listed no commit.

### Questions to the owner

Three, in one message, each answered with the recommended option:

- "With the old switch for the glossary and the decision records off, does the migration program remove the three rules on decision records, or move them?" Answer: "Remove and print the three rules, as the spec says".
- "The new decision entry says that the four keys of the places mean the same in a repo file and in a workspace file. Do I correct that sentence?" Answer: "Correct the sentence to say that the names leave room for the same keys in a workspace file".
- "Do I also clear three leftovers that verify listed as leads, in the same round?" Answer: "Clear the three leftovers in the same round".

No answer overrules an entry of the ledger: the entry on the offers of a term and a decision settled the switch that was on and the ADR folder, and it stands.

The first finding was known in the first round. Its test writer named it, and the session read the design as covering it and listed it as a lead. The second pass showed that the spec says removed in two places. The session should have put it to the owner in the first round.

### Commits of the round

- `fadb8bc` test(setup): cover the rules of a part whose old switch was off (Tests-For: verify). It carries the two rows of the table of the design.
- `351a46d` fix(setup): remove the rules of a part whose old switch was off

### Tests of the round

Two new classes in `maintainer/test_migrate_config.py`, one in `maintainer/test_migrate_guide.py`, and two new old example files. One existing test changed: its list of example files gained the two new ones. Red before the fix: with the glossary switch off, the new file holds none of the three rules, the output names each as removed and prints each text, also on a trial run (four tests, three keys each); the same for the title check and the typing rule with the releases switch off (four tests, two keys each); and the guide no longer says that a decision home moves with the glossary switch off (one test). Guards: with each switch on the rules move, the lists of the decision rules are kept or printed, the ADR folder is still written with the glossary switch off, and the other rules of the releases move.

After the fix the whole test command ran 1696 tests with no failure and 8 skipped, and the check command passed with 19 checks. The test files stand as the tests commit of the round left them.

### Assumptions of the writers

- Test writer: a new old example file for each switch, so that each holds one switch off (a new file, or `every_part_off`?). The lists `added` and `read` of the rules on decision records are not pinned: they are kept, or printed as removed (does the program remove them with the switch off?). The guide test fails only on a sentence that holds the decision home, the switch off and a form of the word move (how does it pass a true sentence?).
- Code writer: one table in the program maps each of the six rules to the old switch that left it unread, and one branch removes a rule whose switch is off (how does the program hold the rule?). In check 5 the exception for the sentence "Never create the ADR folder" was dead too, because that sentence holds no `adr/` any more, so it went with the two that the owner's answer named (is a third exception dead?).

### Leads

Still open after this round, for the owner:

- The lookup of the primary checkout stands three times: in the check script, in the ledger tool and in the compaction hook. The pattern for a key of the old form stands in four places: three test files and the tree check.
- `skills/setup/migrate_config.py` repeats code: `switch` and `as_switch` differ only in the raise, and the handling of the old review key stands in `parts_key` and in `workspace_key`.
- After the switch of many repos went, `skills/code-review/SKILL.md` and `skills/slice-build/SKILL.md` say only "First resolve the repo the work is about". A repo below a workspace may now be asked which repo the work is about.
- The migration program has three rules for two old keys that stand together, and only the build report states them: `agents.autonomy` wins over `parts.chief_of_staff`, `parts.plannotator` wins over `parts.review_tool`, and `rules.own.tracking` wins over `rules.tracking`. The losing key is printed as removed. No scenario holds them.
- `openspec/verify.md` still holds the comments of its template. The change did not touch that file.
- The merge commit `6c95145` keeps the default title of git. The commit rules name no merge commit.
- From the test writer of this round: the spec does not say whether an old file with no key `parts.glossary_and_decision_records` at all counts as off. The program treats a missing switch as not off, so the rules move.

## Fix round

The round after the third verify pass. Base: main. Three full passes had found two, three and two findings, each another case of what the migration program does with a default or a switch of the old form. Before this round the session had a fresh reader audit the program against every key, default and switch of the old form: `evidence/07-migration-audit/finding.md` holds the table. The owner then answered four questions, and this round closes the two findings of the third pass and the gaps of the audit.

Project rules: i2c.yaml rules.release, rules.pull_request, rules.merge, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the fix commit

### Findings, routes and outcomes

| Finding | Route | Outcome |
| --- | --- | --- |
| Verify: an old file with no rule on the ADR folder used the old default, the folder `adr/` where it exists. The program wrote `repo.adr_folder` only when the old key was present, so such a repo lost its ADR folder with no word | Owner, then Test first | Fixed in `b415b31`: with no such key and a folder `adr` in the repo, the program writes `repo.adr_folder: "adr/"`, with the old switch of the glossary on and with it off |
| Audit: the rule `docs/adr`, written with no backticks and no slash at its end, became `repo.adr_folder: "docs/"`. A rule of one word, such as `decisions`, was removed with a false reason | Owner, then Test first | Fixed in `b415b31`: the program takes a folder only by a whole name that the rule gives |
| Audit: with the old switch of the glossary on and no place for a decision, the offer to record a decision was gone after the migration with no word. The guide said of the old text "No decision home." that the key now turns the offer on, and the offer was on before | Owner, then Test first | Fixed in `b415b31`: one line of the output says that the offer is off and names the two keys that turn it on. The guide says now that the key keeps the offer on though it names no place, that deleting it turns the offer off, and what the session asks. It has a point for the line on the lost offer, and one for a removed rule on the ADR folder |
| Verify: the spec said two things on the sentence of `rules.tracking` when the store and the tracker were both off: removed, by the requirement on a switch that was off, and moved, by its own scenario and the design | Owner, then Test first | The owner chose one rule: a value that the old form did not read is removed and printed. Fixed in `b415b31`: the sentence moves when the store or the tracker was on, and is removed and printed when both were off. The spec has a requirement of its own for it, and the ledger holds the answer as the entry that replaces the choice of the plan |
| Audit: a key `rules.own.tracking` of the project's own collided with the new home of the sentence on tracking: the sentence was dropped with a false reason, or the own section was read as the words of the track question with no word | Owner, then Test first | Fixed in `b415b31`: the own key keeps its value, the sentence is printed in full as removed, and one line says that the track question now reads `repo.rules.own.tracking` |
| Audit: a block `agents` in the config file of the folder above the repos moved to `global`, where it wins over every repo below. The old form did not read it there | Owner, then Test first | The owner chose the same rule. Fixed in `b415b31`: in a workspace file the keys of `agents` are removed and printed |
| Audit: an old file that misses a switch of `parts`, which every release refused, was migrated, and the part of the missing switch turned on | Owner, then Test first | The owner chose the refusal. Fixed in `b415b31`: exit 1, nothing written, each missing switch named |
| Leads of verify that the round took with it: the lists of the causes of exit 1 were incomplete, and a docstring of the program named an item that its method does not return | Fix | Fixed in `b415b31`: the guide and the reference of setup list each cause of the exit code 1, and the docstring names the three items that its method returns |

No finding was about a past commit, and the test lock of verify listed no commit.

One sentence of this report was too wide. The section "Rules that changed with the spec" says: "The migration program writes the key when the repo holds the folder." Until this round the program did so only when the old file held the rule on the ADR folder. The sentence holds from the commit `b415b31` on.

### Questions to the owner

Four, in one message, with the audit attached, each answered with the recommended option:

- "Do I fix all five plain faults of the migration program in a third fix round?" Answer: "Fix all five in a third round, each with a test first".
- "When the old form did not read a value, does the migration remove and print it in these two cases too?" Answer: "Remove and print both, and the guide asks the owner whether to keep each". This answer replaces a choice of the plan in the ledger: the entry on the sentence of `rules.tracking`.
- "An old config file misses one of its switches. Does the migration refuse it?" Answer: "Refuse the file: exit code 1, with one line that names each missing switch".
- "After the third fix round: is the last verify pass a full pass again, or does it read only the commits of that round?" Answer: "A last pass that reads only the commits of the third round, with the whole suite, the tree check and the test lock in full".

The session wrote the answers into the plan before the tests: four new requirements and eight new scenarios in the spec of the migration, and five edits of the table of the design.

### Commits of the round

- `e5fc54d` test(setup): cover the old defaults that the migration must keep (Tests-For: verify). It carries the edits of the spec and of the design, the ledger and the audit.
- `b415b31` fix(setup): keep the old defaults when a config file migrates

### Tests of the round

Six new classes in `maintainer/test_migrate_config.py`, two in `maintainer/test_migrate_guide.py`, and five new old example files. Three existing tests changed with the owner's answer on the sentence on tracking: the expected new file of the example with every part off, the trial run on it, and the test of the move, which now runs with the tracker on. Red before the fix: 33 failures, with each subtest counted. Guards: a decision home or an ADR folder keeps the offer and says nothing, the old default with no folder gives no key, the sentence on tracking moves with the store on, an own key keeps its value, a repo file still moves `agents` to `global`, and a file of release 0.5.0 and one of release 0.3.0 still migrate.

After the fix the whole test command ran 1731 tests with no failure and 8 skipped, and the check command passed with 19 checks. The test files stand as the tests commit of the round left them.

### Assumptions of the writers

- Test writer: a file with neither `parts.plannotator` nor the older `parts.review_tool` is refused, and the output names `parts.plannotator` (which switch does the program name?). The line on the lost offer names the keys of the new file (which keys?). A file does not say which release wrote it, so the tests hold the eight switches that every release required and the switch of Plannotator (which switches count as required?).
- Code writer: the line on the track question is printed also when the store and the tracker were both off, because the spec gives it no condition (is the line printed then?). The removed line of a nested key names the leaf, such as `agents.models.small` (which key does the line name?). The nine required switches hold for every old repo file, `parts.chief_of_staff` is never required, and a file with only the block `workspace` needs no switch of `parts` (which release wrote a file?). A rule on the ADR folder with no backticks is tried as a whole text, then by each word that holds a slash, then by each other word, and a part of a name never counts (which word counts as a folder name?). A rule in prose that holds a bare word such as `docs` can so match a folder of that name. The line of that move therefore shows the folder that the program took, and the guide tells the session to compare it with the old text.

### Leads

Still open after this round, for the owner:

- The lookup of the primary checkout stands three times: in the check script, in the ledger tool and in the compaction hook. The pattern for a key of the old form stands in four places: three test files and the tree check.
- `skills/setup/migrate_config.py` repeats code: `switch` and `as_switch` differ only in the raise, and the handling of the old review key stands in `parts_key` and in `workspace_key`.
- After the switch of many repos went, `skills/code-review/SKILL.md` and `skills/slice-build/SKILL.md` say only "First resolve the repo the work is about". A repo below a workspace may now be asked which repo the work is about.
- The migration program has three rules for two old keys that stand together, and no scenario holds them: `agents.autonomy` wins over `parts.chief_of_staff`, and `parts.plannotator` wins over `parts.review_tool`. The third, on `rules.own.tracking`, has its scenario now.
- With the releases from commit types off, the old commit skill did not read the release tool, and the new one reads it in every repo. No rule acts on the tool alone. The audit lists it as gap 8.
- A trial run prints each move and no value, so the session adds the value itself when it shows the owner the moves of a workspace file.
- Three more moves of the first step change a value and print only the two keys: `parts.review_tool` to `global.plannotator`, `parts.chief_of_staff` to `global.autonomy`, and the switch of the glossary to `repo.glossary`. The table of the design and the guide name each. Only the move of the ADR folder prints its new value.
- `openspec/verify.md` still holds the comments of its template. The change did not touch that file.
- The kit's own `i2c.yaml` keeps the old form by plan, so the check script of the branch refuses it. Every step command stops in this repo once the release is installed, until `/idea-to-code:setup` has run.
- The merge commit `6c95145` keeps the default title of git. The commit rules name no merge commit.
- The audit did not check: a repo with several glossaries, the hook on a block `parts` in the flow form of YAML, and a repo that migrates while the file above it keeps the old form.

## Fix round

The round after the fourth verify pass. Base: main. That pass was scoped by the owner's answer: the test command, the check command and the test lock ran in full, and the reading checks read only the commits of the third round. It found two points on the words of the spec against what is built, and one lead that the owner chose to close.

Project rules: i2c.yaml rules.release, rules.pull_request, rules.merge, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the fix commit

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| Unasked work: the migration program prints the folder that it takes as the ADR folder, on the line of the move and in a note for the old default. No scenario asked for it. The session had asked the code writer of the third round for the line after the tests of that round were written | Owner | The owner kept both lines. The spec holds them now: the requirement "The first step finds the ADR folder of the old rule" says that the output names the folder, with the scenario "The output names the folder" and guard tests |
| The requirement "The first step turns five switches into places" said that a switch that was off gives no key, and counted the ADR folder. The design and the program write `repo.adr_folder` also when the switch of the glossary was off | Owner | The owner chose the design. The spec says so now: the requirement names the ADR folder as its one exception, and a new requirement, "The ADR folder is kept when the switch of the glossary was off", holds the rule with a scenario and a guard test. No change of the program |
| Lead: for a rule on the ADR folder with no backticks, the program tried each word of the sentence as a folder, so a plain word such as `docs` could become the ADR folder | Owner, then Test first | The owner chose to narrow the rule. Fixed in `6f3a797`: the program takes a folder only as a name in backticks, as a word that holds a slash, or as the whole text of the rule. The spec has the scenario "A word of a sentence is no folder", and the guide names the three forms |
| Leads that the round took with it: three long lines in `docs/reference/setup.md`, and the spec and the guide worded the rule on a missing switch in two ways | Fix | The lines are wrapped in `6f3a797`. The spec names the eight switches and the switch of Plannotator, as the guide and the program do |

No finding was about a past commit, and the test lock of verify listed no commit.

### Questions to the owner

Four, in one message, each answered with the recommended option:

- "The migration program prints the folder that it takes as the ADR folder. Does that line stay?" Answer: "Keep both lines, and write one scenario for them into the spec".
- "With the old switch of the glossary off, the migration still writes the ADR folder. Does the spec say so, or does the program change?" Answer: "Reword the requirement: the ADR folder is the one key that is written also when the switch was off".
- "A word of a sentence can still become the ADR folder. Do I narrow the rule in this round?" Answer: "Narrow the rule: only a name in backticks, a word with a slash, or the whole text of the rule counts as a folder".
- "How does verify end after this round?" Answer: "One more pass on the commits of this round, and what it still finds comes to you at the result gate as an open point".

No answer overrules an entry of the ledger.

One record of the ledger is not exact, and the tool cannot correct it. The entry that holds the owner's answer of the third round on the values that the old form did not read says that the question was asked in the chat. It was asked in the Inbox thread of the run. The ledger tool of the installed release records the message of an open entry only, and that entry was written as a replacement, settled at once.

### Commits of the round

- `2d20177` test(setup): hold that a word of a sentence is no ADR folder (Tests-For: verify). It carries the edits of the spec and of the design.
- `6f3a797` fix(setup): take no plain word of a sentence as the ADR folder

### Tests of the round

New tests in the class of the ADR folder in `maintainer/test_migrate_config.py`, and one new class in `maintainer/test_migrate_guide.py`. No existing test changed, and no old example file was added: each case is a changed copy of one that exists. Red before the fix: a word of a sentence is no folder and the sentence is printed as removed, a plain word with no slash is no folder also when the repo holds a folder of that name, and the guide names the three forms of a folder name. Guards: a word with a slash and a name in backticks are a folder, a rule of one word is still found, the output names the folder of the rule and of the old default, and the ADR folder is still written with the glossary switch off.

After the fix the whole test command ran 1739 tests with no failure and 8 skipped, and the check command passed with 19 checks. The test files stand as the tests commit of the round left them.

### Assumptions of the writers

- Test writer: a plain word with no slash counts no more, also when the repo holds a folder of that name, by the words of the requirement "never another word of a sentence" (does a word that no scenario names count?). One line of the output means exactly one line (how many lines name the folder?). The folder may show with or without a slash at its end (which form?).
- Code writer: a rule that holds a name in backticks is read by those names only, as before, and a rule with none is tried as its whole text and then by each word that holds a slash (which names does the lookup try, and in which order?). The paragraph of the reference of setup is wrapped anew from its long lines on, so nine lines changed and no word did (how far does the wrap reach?).

### Leads

Still open after this round, for the owner. The leads of the round before stand as they are, apart from the two that this round closed. New from the fourth pass:

- `adr_folder` and `adr_folder_by_default` in the migration program repeat one shape: set the key, report it, say when the offer is now on. Two helpers of the tests both copy an old example file and change its text.
- `REVIEW_TOOL_SWITCHES[0]` in the migration program picks the switch that a refusal names by its place in a list. A name of its own would say why.
