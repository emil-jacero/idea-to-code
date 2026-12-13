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
