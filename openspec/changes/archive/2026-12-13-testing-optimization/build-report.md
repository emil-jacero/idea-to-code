# Build report: testing-optimization

Base: main

The build ran in one session. Before the first slice the branch took the default branch in a merge (`ca5a1b9`, emil-jacero/idea-to-code#62), and the three claims that #62 touched (c6, c11, c12) were looked up again and kept their marks. The first tests commit carries that ledger edit.

## Slices

- **S1: The tree check reads only files git would commit**
  - `c4762d5` test(tree-check): cover the git file list of the tree check
  - `4a61b38` feat(tree-check): read only the files git would commit
- **S2: The test files run in parallel**
  - `147a164` test(runner): cover the parallel test runner and its command
  - `34b0631` test(runner): expect the runner in the older CI tests (correction after a dispute)
  - `f434914` feat(runner): run the test files in parallel processes
- **S3: The tree check drops its wording checks**
  - `4c50c39` test(tree-check): cover the kept checks and drop the wording ones
  - `3d8988d` test(tree-check): drop the tests of the removed phrase table (correction after a dispute)
  - `e837ca7` feat(tree-check): drop the checks of wording
- **S4: The word tests are deleted** (text-only slice: no tests commit, as the plan gate approved)
  - `f66853b` test(suite): delete the tests that search the prose of files
- **S5: The build rule for text-only slices** (text-only slice: no tests commit)
  - `d356612` feat(build): build a text-only slice with no tests commit

Docs commit: `701b60a` docs(readme): drop a stray comma in the maintainer scripts line.

The numbers at the end of the build: test files 74 (after S2) to 33, `def test_` methods 2,731 (before S4) to 1,178, the whole suite 13 min (`python3 -m unittest`, baseline) to about 3 min (`python3 maintainer/run_tests.py`), and the tree check 19 checks to 10, in about 2.5 s.

## Assumptions

- S1: does the real `.gitignore` gain `.i2c/`? No: the spec does not ask for it, and the tests add the rule to their own copy.
- S1: what happens when `git ls-files` fails? The check records a problem, which shows as a FAIL line, and reads an empty list; it does not fall back to the walk.
- S1: empty folders and folders that hold only ignored files are invisible to the layout checks, because git does not list them ("the same list").
- S1: the `TreeCopy` test helper copies only the files git would commit, so a `--tree` run in a checkout with worktrees inside it can pass.
- S2: how does the runner tell a failure from an error? A file that printed a `Ran N tests` line and exited non-zero failed; one without that line (an import crash) errored.
- S2: a pattern is a substring of the file name, `.py` included; lines print in the order the files end, each with its output as one block.
- S2: changing the value of `repo.commands.test` in this repo's own `i2c.yaml` changes no key and no file that setup writes, so no config version and no migration step.
- S3: the dash left the leak set of check a. Task 3.2 says "keep the leak checks whole", and the spec says the tree check fails on no wording, dashes included; the spec won.
- S3: the phrase table of check 8 went with checks 1 to 7, e and g; check 8 keeps the headings that other files link to by name (marked borderline KEEP in the evidence).
- S3: check f keeps only the existence of the eight reference documents.
- S4: a MIXED test goes whole, except the path-SVG test of `test_diagrams.py`, whose geometry half stands alone.
- S4: the tests that only run the tree check on the real repo go, except `test_workflow_html.test_guard_check_tree_passes`.
- S4: the `json-example` tests of the README in `test_install_docs.py` are word tests (the README is no file a tool reads), though the sort called them CONTRACT.
- S4: the new tests of #62 in `test_idea_skill.py`, `test_phase_documents.py` and its five new skill-text files are word tests; its new tests in the code files (`test_runner.py`, `test_check_config.py` and others) are code tests.
- S4 kept these borderline tests, because they run code or parse a file a tool reads: the example lines of the ledger and library-check skills run against their tools, the `sh` blocks of `RUN.md` and the research skill run by `test_check_config.py`, the HTML links of `workflow.html`, the planted-fault tree-check tests, the workflow, manifest, hook, SVG and version-record tests.
- S5: the text-only rule also skips the red check and the test lock (steps (b), (c), (d) and (f)) for that slice only.
- S5: to keep `skills/slice-build/SKILL.md` under the 24,000-byte limit that `agy` enforces, the writer cut about seven redundant phrases there, with no change of behaviour.
- Docs: `maintainer/designs/*.md` are dated design records, not current docs, and still name fixed phrases of the tree check.

## Bugs, fix slices and leads

- Bugs fixed: none in the product. The S4 writer's first pass deleted the `HTMLParser` handlers of `test_check_page.py`; it restored the file and redid the edit.
- Fix slices: none.
- Lead: `test_ledger.py` (about 170 to 180 s) and `test_ledger_inbox.py` (about 130 s) now bound the wall time of the suite. Each test starts `ledger.py` as a new process (0.25 s each). This change does not touch them.
- Lead: the stale comment above `OLD_KEY` in `maintainer/check_tree.py` named two deleted test files; the S4 commit corrects it.

## Disputed tests

- S2: `test_pages_workflow.test_ci_builds_the_site_after_the_unit_tests_into_a_temp_folder`, `test_pages_workflow.test_ci_installs_with_hash_checking_before_the_unit_tests_and_the_build` and `test_ledger_inbox.test_the_ci_workflow_installs_no_plannotator_and_uses_no_secret` required `python3 -m unittest` in `ci.yml`. Ruling by the spec ("the test step of `.github/workflows/ci.yml` SHALL run the same command"): the spec backs the code writer. Corrected in `34b0631`.
- S3: `test_verify_clean_context.TreeCheckHoldsBothSentencesCase`, `test_inbox_skill.CountPhraseCase.test_count_phrase_holds_the_inbox_skill` and `test_ledger_skill.TestCountAndDocs.test_count_phrase_counts_the_ledger_skill` read the phrase data that task 3.2 removes. Ruling by the spec ("The tree check SHALL NOT fail on wording, such as a fixed phrase"): the spec backs the code writer. Deleted in `3d8988d`.

## Guard tests

- S1: `test_tree_check_files.test_an_untracked_file_is_read` guards "An untracked file is read"; `test_a_copied_folder_is_walked` guards "A copied folder is walked".
- S3: in `test_tree_check_rules.py`, each with a break check: `test_a_manifest_that_does_not_parse` (A manifest that does not parse), `test_a_dead_link_fails` (A dead link fails), `test_a_step_command_whose_name_differs_from_its_folder` (A step command whose name differs from its folder), `test_a_version_that_differs_between_its_places` (A version that differs between its places), `test_a_skill_folder_is_missing` (A skill folder is missing), `test_a_local_path_in_a_skill` (A local path in a skill), `test_a_local_path_in_a_document_outside_skills` (A local path in a document outside skills), `test_a_private_word` (A private word).

## Base failures and checkout failures

None. The baseline run before the first slice passed: `python3 -m unittest`, 2,741 tests in 788 s, OK (8 skipped); the tree check, 19 checks, 0 failed.

## Failed checks

- S2, round 1: the full test command failed on the three disputed tests above. The code was set aside in a stash, the corrections were committed, the code was brought back, and a fresh code writer passed the suite.
- S3, round 1: the full test command failed on the three disputed tests above, handled the same way.

## Stops

None. The run was not a resume.

Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, passed at each code commit (19 checks at S1 and S2, 10 checks from S3 on)

## Fix round

Base: main. The verify report of the first pass held 10 findings (item 4 critical). Each with its route and outcome:

- 1, test lock offence `f66853b` (the S4 commit, no `Tests-For` trailer): Owner. The owner answered Keep the edit (record below).
- 2, `skills/inbox/SKILL.md` named only the first tests commit as the start of `Build: S<n>`: Fix, done in `68829ab`.
- 3, `examples/test-strategy/agent-kit.md` named `python3 -m unittest` and wording checks of the tree check: Fix, done in `68829ab`.
- 4 and 9, the `workflow-docs` delta removed a requirement that main no longer holds and added an Open note that the doc no longer holds: Owner. The owner answered Correct the delta to match main; the edit is in `43e2e4b`.
- 5, two added `workflow-docs` requirements stale against #62 (the Build stages, Trouble as a stage): Owner, same answer; rewritten in `43e2e4b`.
- 6, three main-spec scenarios that say the tree check fails on wording (harness-support, question-ledger, workflow-docs): Owner. The owner answered Remove the scenarios in the delta; the deltas are in `43e2e4b`.
- 7, the runner counted a failed import as failed, not errored: Test first. Tests in `43e2e4b`, fix in `68829ab`.
- 8, the text-only rule against the test lock at verify: Owner. The owner answered Lock exception: a text-only slice's commit carries a `Text-Only: S<n>` trailer, which the lock accepts. Spec in `43e2e4b`, a test of the lock block in `43e2e4b` (one red test, one guard), the rule and the lock in `68829ab`.
- 10, S5 cut two rules from `skills/slice-build/SKILL.md`: Fix, both restored in `68829ab`, with seven shorter phrases so the body stays under 24,000 bytes (23,966).

Commits of the round:

- `43e2e4b` test(verify): cover the import error count and the text-only lock (with the spec edits of the owner's answers)
- `68829ab` fix(build): count import errors and accept text-only commits

Questions put to the owner: the four above (items 1, 4 and 5, 6, 8), in one Inbox message; each answer took the recommendation.

Leads: the docstrings of `maintainer/test_no_old_key.py` and `maintainer/test_ledger.py` still name a deleted file and a deleted class (test files, locked); `docs/research/chief-of-staff/harness-primitives.md` (a dated note) still says the tree check enforces tool names; `test_ledger.py` and `test_ledger_inbox.py` set the wall time of the suite; `i2c.yaml` is at config version 1 and the plugin at 4.

Test command: `python3 maintainer/run_tests.py`, 34 passed, 0 failed, 0 errored.

Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, passed

### Answers

- Answer: lock | f66853b4f4d1f2b39b482f22a7f203619eb0dc78 | keep | maintainer/test_autonomy_rule.py, maintainer/test_build_progress.py, maintainer/test_build_record.py, maintainer/test_build_stages.py, maintainer/test_check_config.py, maintainer/test_check_page.py, maintainer/test_chief_of_staff_skill.py, maintainer/test_commit_release_switch.py, maintainer/test_config_doc.py, maintainer/test_cross_repo_store.py, maintainer/test_departures.py, maintainer/test_design_flaw.py, maintainer/test_diagrams.py, maintainer/test_docs_pass.py, maintainer/test_evidence_briefs.py, maintainer/test_evidence_field.py, maintainer/test_glossary.py, maintainer/test_idea_skill.py, maintainer/test_inbox_skill.py, maintainer/test_install_docs.py, maintainer/test_keep_answer.py, maintainer/test_ledger.py, maintainer/test_ledger_skill.py, maintainer/test_library_check.py, maintainer/test_library_check_skill.py, maintainer/test_migrate_guide.py, maintainer/test_models_table.py, maintainer/test_no_old_key.py, maintainer/test_note_check.py, maintainer/test_openspec_config_example.py, maintainer/test_owner_gate_inbox.py, maintainer/test_owner_gate_skill.py, maintainer/test_phase_documents.py, maintainer/test_phase_wording.py, maintainer/test_pick_up.py, maintainer/test_readme.py, maintainer/test_reference_docs.py, maintainer/test_reference_set.py, maintainer/test_reference_tree.py, maintainer/test_repo_block.py, maintainer/test_runner.py, maintainer/test_setup_choices.py, maintainer/test_setup_stop.py, maintainer/test_setup_trim.py, maintainer/test_setup_version.py, maintainer/test_setup_workspace.py, maintainer/test_slice_ticks.py, maintainer/test_stage_maps.py, maintainer/test_test_rules.py, maintainer/test_test_strategy.py, maintainer/test_trial_record.py, maintainer/test_unknowns.py, maintainer/test_verify_clean_context.py, maintainer/test_worker_skill.py, maintainer/test_workflow_html.py, maintainer/test_workspace_routing.py, maintainer/test_writer_context.py, maintainer/test_writing_review.py | 2026-12-13T17:52Z

## Fix round

Base: main. The verify report of the second pass held 1 finding.

- 1, `docs/reference/verify.md` (the note on the test lock at verify) said only a `Tests-For` commit may touch a test file, but the lock also accepts `Text-Only: S<n>`: Fix. The owner answered Fix it, then verify again. Done in `25de823`, with the same stale statement in the glossary list of `README.md`.

Commits of the round:

- `25de823` docs(verify): name the text-only trailer in the test lock

Questions put to the owner: whether to fix this finding now or go to the result gate; the answer took the recommendation.

Leads: from the second pass, `skills/slice-build/runner.py` reads no `Text-Only` trailer (`runner.py find` can name the wrong slice for a text-only commit); `NO-SPECS.md` leaves open whether a text-only slice runs `runner.py run test_scope`; `run_tests.py` with no test file exits 0; a one-item loop in check 9; `skills/slice-build/SKILL.md` is about 34 bytes under the cap of `agy`; the merge commit `ca5a1b9` has git's default title; `openspec/verify.md` is still the template.

Test command: `python3 maintainer/run_tests.py`, 34 passed, 0 failed, 0 errored.

Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, passed
