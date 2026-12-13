# Tasks

Load the `writing-for-agents` skill for each task that edits a file under `skills/`. The test command is `python3 -m unittest` until section 2 delivers the runner, and `python3 maintainer/run_tests.py` after it. Run the check command with `python3 -I -B maintainer/check_tree.py`. Sections 4 and 5 are text-only or test-only slices: the plan marks them, and the build makes no tests commit for them.

## 1. The tree check reads only files git would commit

- [x] 1.1 Add tests in a new `maintainer/test_tree_check_files.py` for the tree-check scenarios An ignored file is not read, An untracked file is read and A copied folder is walked: they run `maintainer/check_tree.py` as a command on a temporary git repo and on a copied folder. Extend the tests of `maintainer/test_reference_docs.py` where a run on the real repo needs the new list.
- [x] 1.2 In `maintainer/check_tree.py`, make the file list of a run with no `--tree` the output of `git ls-files --cached --others --exclude-standard`, run with the repo root as the working folder, less `maintainer/` and `.agents/skills/`. Keep the walk for `--tree`. Let the layout check, the step-command check and the strict validation of Antigravity use the same list, and run `agy plugin validate --strict` on a temporary copy of that list. Verify with the tests of 1.1.

## 2. The test files run in parallel

- [x] 2.1 Add tests in a new `maintainer/test_run_tests.py` for the test-runner scenarios Every file runs, A pattern picks files, No more than N at once, A mixed run, All pass, One fails, A wrong call, A pattern that matches nothing, The test command and The CI step: they run `maintainer/run_tests.py` as a command on a fixture folder of small test files, and read `i2c.yaml` and `.github/workflows/ci.yml`.
- [x] 2.2 Write `maintainer/run_tests.py` with the interface of the design: `[--jobs N] [pattern ...]`, one `python3 -m unittest <module>` process for each file, at most N at once, one line for each file, the output of a file that did not pass, a summary line, and the exit codes 0, 1 and 2. Use the standard library only.
- [x] 2.3 Set `repo.commands.test` in `i2c.yaml` to `python3 maintainer/run_tests.py`, and make the test step of `.github/workflows/ci.yml` run the same command. Keep the key `repo.commands.test_files`.

## 3. The tree check drops its wording checks

- [x] 3.1 Extend the tests of the tree check for the tree-check scenarios A manifest that does not parse, A dead link fails, A step command whose name differs from its folder, A version that differs between its places, A skill folder is missing, A missing fixed phrase passes, A local path in a skill, A local path in a document outside skills and A private word. Each runs the command on a copy with one fault.
- [x] 3.2 In `maintainer/check_tree.py`, remove the checks of fixed phrases, the part of the repo guide, the definition of the repo guide, retired strings, `adr/` in the fenced tree, lookup, names and dashes, the harness tool name, the four parts called phases, and the reference-document checks of the overview, stage lists, phase documents, `Runs` rows, Ship, glossary, alerts and details. Remove the wording parts of the check of what another file names, of the leak and layout check, and of the check of the step commands, and keep their link-target, leak, layout and front-matter parts. Keep the leak checks whole, the manifests, the links and anchors, the strict validation, the version in four places and the config key of the old form. Keep `heading_anchors`.
- [x] 3.3 Delete the tests of each dropped check: the planted-fault tests of `maintainer/test_phase_documents.py`, `test_phase_wording.py`, `test_reference_tree.py`, `test_reference_set.py`, `test_glossary.py`, `test_old_place_home.py`, `test_switch_order.py`, `test_release_checks.py` and `test_repo_guide_checks.py`, and the tests of the same checks in `test_reference_docs.py` and `test_skill_links.py`. Keep a test of a kept check, and give `test_no_old_key.py` and `test_skill_links.py` the helpers that they need.
- [x] 3.4 Run the tree check on the repo and fix each failure that a kept check finds. Apply the workflow-docs delta of this change at the archive.

## 4. The word tests are deleted

- [x] 4.1 Move `OLD_KEY` from `maintainer/test_setup_choices.py` into `maintainer/test_no_old_key.py`, and drop the import there.
- [x] 4.2 Delete the 25 test files that hold only word tests, as `evidence/03-test-sort/README.md` lists them. Delete the import lines of `test_inbox_skill` helpers from the kept files `test_config_doc.py`, `test_owner_gate_inbox.py`, `test_setup_stop.py`, `test_setup_version.py` and `test_setup_workspace.py`.
- [x] 4.3 In each kept file that holds word tests, delete each test that `evidence/03-test-sort/tests.tsv` marks WORD, and the helpers that only those tests used (`evidence/03-test-sort/word_only_helpers.txt`). Delete the borderline tests that the sort settles as word tests: prose inside YAML, SVG labels, tests of whether a file exists, and the runs of the tree check on the real repo. Keep the tests of the ledger skill that run its example lines against `ledger.py`. Delete the tests that add word tests from the Build change.
- [x] 4.4 Run the suite with `python3 maintainer/run_tests.py` and the tree check, and read each kept test file once for a test that still searches prose.

## 5. The build rule for text-only slices

- [ ] 5.1 In `skills/slice-build/SKILL.md` and `skills/slice-build/NO-SPECS.md`, say that a slice whose every row on its Seam line says `Not proven by a test` in the seam map is built by the path of a repo without specs: one code writer, the check command, no tests commit and no `Tests-For` trailer; and that the step `Build: S<n>` of Plannotator starts at the first commit of such a slice. Say it in the briefs where they name the path.
- [ ] 5.2 In `skills/idea/SECTIONS.md` and `skills/idea/WRITE.md`, say how the plan marks a text-only slice: its Seam line names only rows that say `Not proven by a test`, and a slice that changes code names the row of its tests.
- [ ] 5.3 In `docs/reference/build.md`, `docs/reference/optional-parts.md` and `docs/reference/idea.md`, say the same, as the Docs section lists. In `maintainer/README.md` and `README.md`, replace `python3 -m unittest` with `python3 maintainer/run_tests.py`, and say what the tree check reads and keeps.
