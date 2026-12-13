# Design

## Context

The suite has 67 test files and 2,388 test methods. Three facts, each settled by a side step, and each written into this design where it is used:

- **The suite is slow because of the tree check.** The tree check walks every file under the repo root, also the ignored folders `.claude/worktrees/` and `.i2c/`. In the main checkout the slowest files take 90 to 220 seconds and the tree check fails 4,708 times; in a clean clone the same file takes a few seconds. About 20 tests run the tree check on the real repo. See `evidence/01-suite-timing/`.
- **Most of the tree check is wording.** Of its 19 checks, 6 stay whole, 4 split and 9 go. A check stays when a tool, a link or a leak guard relies on it. See `evidence/02-tree-check-sort/`.
- **Most of the tests are word tests.** 1,292 of 2,388 methods search prose; 25 files hold nothing else and go whole. 977 methods run code and 100 parse a machine-read file; they stay. See `evidence/03-test-sort/`.

The owner's rule: the suite keeps no word test, meaning a test whose assertion searches the prose of a text file. Verify's reader checks the text against the spec instead. Evals that run an agent are a later change.

This change builds after the Build change (emil-jacero/idea-to-code#62) has merged. #62 adds word tests too, and this change deletes them with the others. The installed plugin still has the old rule, so the build of this change skips the tests commit of its own text-only slices (S4 and S5). That departure from the old rule is the very rule that S5 brings. The owner approves it at the plan gate.

## Goals / Non-Goals

**Goals:**

- A suite that runs in minutes, in the main checkout as in a clean clone.
- No test that searches prose.
- A tree check that fails only on a broken tool, link or leak guard.
- A build path for a slice that changes only text.

**Non-Goals:**

- Evals of skills (a later change).
- A change of the setup-written config example or of `i2c.yaml` keys: no config version step.
- Faster code tests by calling scripts inside the test process: every test keeps calling the real script.

## Decisions

The decisions of this change, with their reasons and what was not chosen, are in `decisions.md`.

## Risks / Trade-offs

- **A file that is ignored on purpose but read today.** None is known. Such a file stops being checked.
- **A new file is read before `git add`.** The list holds untracked files that git does not ignore, so the check sees a new file at once.
- **A slice that changes code and names only rows that no test proves skips its tests.** The rule reads the seam map, so a code slice must name the row that its tests go through. Verify's reader checks the Seam line.
- **S4 deletes hundreds of tests in one slice.** The deletion is mechanical, from the list in `evidence/03-test-sort/tests.tsv`; verify's reader checks that no word test is left and the suite passes.
- **The config example keeps the words tests first.** They stay true for a slice with a seam. The exception for text-only slices is in the build skills, which the build loads: the one commit of such a slice carries a `Text-Only: S<n>` trailer, which the test lock at verify accepts as it accepts a tests commit.
- **The check of the old command names goes.** A retired command name in a skill is wording; the folder check still fails on a folder `skills/explore/` or `skills/propose/`.
- **`agy plugin validate --strict` runs on a copy.** It sees the files that git would commit and no ignored file.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The tree check | the command line of `maintainer/check_tree.py`, with `--tree` on a copied tree, and with no option on a temporary git repo that holds a tracked, an untracked and an ignored file | which files it reads, the exit code and each finding of a kept check, that a dropped check no longer fires, and that both leak guards fire | whether a kept rule is the right rule | `git`, real, in a temporary repo |
| The test runner | the command line of `maintainer/run_tests.py`, run on a fixture folder of small test files that pass, fail and error | the lines, the summary, the exit codes 0, 1 and 2, the limit of `--jobs` and the pattern | the speed on the real suite, which the owner reads from the timing | `python3 -m unittest`, real, in each process |
| The suite cut | Not proven by a test | nothing | Deleting tests adds no behaviour; verify's reader checks that no test left searches prose, and the runner shows that the suite passes | none |
| The build rule for text-only slices | Not proven by a test | nothing | It is skill text, and the owner ruled out word tests; verify's reader checks the text against the spec | none |

## Interface sheet

Settled at Program design.

### The tree check

- Command: `python3 -I -B maintainer/check_tree.py [--tree <folder>]`.
- With no `--tree`, it reads the files of `git ls-files --cached --others --exclude-standard`, run from the root of the repo, less `maintainer/` and `.agents/skills/`. With `--tree <folder>`, it reads every file of the folder, as before.
- It keeps these checks: the leak checks (a local path, an email address, a private word), the JSON manifests, the relative links and anchors, the strict validation of Antigravity, the version in four places, the config key of the old form, the files that another file names, the skill folders and the front matter of the step commands. It drops the checks of fixed phrases, retired strings, names and dashes, the form of the reference documents, the glossary, the phase wording and the harness tool name.
- Its code keeps `heading_anchors`, which `maintainer/build_site.py` imports.
- Exit 0: no failure. Exit 1: one `FAIL` line for each finding, with the file, the line and the rule. It hides how it lists files and how each check reads them.

### The test runner

- Command: `python3 maintainer/run_tests.py [--jobs N] [pattern ...]`.
- `pattern` is a part of a file name under `maintainer/`; a file runs when its name holds any pattern, and every `test_*.py` runs when there is none.
- Each file runs as `python3 -m unittest <module>` in its own process, at most N at once; N defaults to the number of CPUs.
- Output: one line for each file with its result, its time and its name; under a file that failed or errored, its output; a last line with the count of files that passed, failed and errored.
- Exit 0: every file passed. Exit 1: a file failed or errored. Exit 2: an option that does not exist, a `--jobs` value that is no whole number above zero, or a pattern that matches no file.
- It uses the standard library only (`subprocess` and `concurrent.futures`). It hides how processes are started and collected.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- How to run the suite with the runner, its options and its exit codes: `maintainer/README.md`.
- That the tree check reads the files git would commit, and the checks that it keeps: `maintainer/README.md`.
- That a slice whose every Seam row says `Not proven by a test` is built with no tests commit: `docs/reference/build.md`, stage Tests first, and `docs/reference/optional-parts.md`, section A repo without specs.

### Changed

- The suite runs with `python3 maintainer/run_tests.py`: search for `python3 -m unittest` in `README.md` and `maintainer/README.md`.
- The tree check no longer checks fixed phrases, names and the form of documents: search for "fixed phrases" and "names and" in `maintainer/README.md`.
- The tree check no longer walks every file under the repo root: search for "walks every file" in `maintainer/README.md`.
- A row of the seam map that says `Not proven by a test` also marks a text-only slice: search for `Not proven by a test` in `docs/reference/idea.md`.

### Retired

- `python3 -m unittest` as the command that runs the whole suite.

### Removed

none

## Slices

### S1: The tree check reads only files git would commit

Delivers: tree-check "The tree check reads the files that git would commit" (each scenario).
Seam: The tree check
May affect: maintainer/test_reference_docs.py, maintainer/test_workflow_html.py, maintainer/test_diagrams.py, maintainer/test_readme.py, maintainer/test_library_check.py, maintainer/test_pages_workflow.py, maintainer/test_stage_maps.py
Depends on: none
Done when: with no option, the tree check fails on an untracked file that holds a local path and reports no failure for an ignored file that holds one, and `--tree` still walks every file of a copied folder.
Evidence: evidence/01-suite-timing/per-file.tsv and per-file-clean-clone.tsv, that the walk of ignored folders makes the tests slow; evidence/02-tree-check-sort/README.md, the file list and the checks that read the disk

### S2: The test files run in parallel

Delivers: test-runner "The runner runs each test file in its own process", "The runner reports each file and the whole run", "The runner exits by the result", "The repo names the runner as its test command" (each scenario).
Seam: The test runner
May affect: maintainer/test_ci_workflow.py
Depends on: none
Done when: the runner on a fixture folder of one passing, one failing and one erroring file prints three lines and a summary and exits 1, and `repo.commands.test` and the CI test step name the runner.
Evidence: evidence/01-suite-timing/per-file.tsv, which files are slowest and that the files are independent

### S3: The tree check drops its wording checks

Delivers: tree-check "The tree check keeps only checks that a tool, a link or a leak guard relies on", "The tree check fails on no wording", "The tree check keeps its leak guards" (each scenario); workflow-docs the twelve removed requirements and their new names, as the delta of this change lists them.
Seam: The tree check
May affect: maintainer/test_reference_docs.py, maintainer/test_reference_set.py, maintainer/test_reference_tree.py, maintainer/test_phase_documents.py, maintainer/test_phase_wording.py, maintainer/test_glossary.py, maintainer/test_no_old_key.py, maintainer/test_old_place_home.py, maintainer/test_stage_maps.py, maintainer/test_skill_links.py, maintainer/test_switch_order.py, maintainer/test_release_checks.py, maintainer/test_repo_guide_checks.py, maintainer/test_idea_skill.py, maintainer/test_owner_gate_inbox.py, maintainer/test_setup_stop.py
Depends on: S1
Done when: on a copy with no fixed phrase, a retired string and a broken stage list the tree check reports no failure, on a copy with a dead link, a bad manifest or a local path it fails, and the tests of the dropped checks are gone.
Evidence: evidence/02-tree-check-sort/README.md, which checks stay, go or split, and the workflow-docs lines that need a delta

### S4: The word tests are deleted

Delivers: plugin-release "The suite holds no word test" (each scenario).
Seam: The suite cut
May affect: maintainer/test_config_doc.py, maintainer/test_owner_gate_inbox.py, maintainer/test_setup_stop.py, maintainer/test_setup_version.py, maintainer/test_setup_workspace.py, maintainer/test_no_old_key.py, maintainer/test_check_config.py, maintainer/test_check_page.py, maintainer/test_setup_trim.py, maintainer/test_openspec_config_example.py
Depends on: S3
Done when: no test file under `maintainer/` holds a test whose assertion searches the prose of a Markdown or text file, `test_no_old_key.py` holds its own `OLD_KEY`, and the suite passes with the runner.
Evidence: evidence/03-test-sort/README.md and tests.tsv, which tests are word tests, the 25 files that go whole and the helpers that kept files import

### S5: The build rule for text-only slices

Delivers: slice-build "A slice of text only is built with no tests commit" (each scenario); idea-phase "The plan marks a slice of text only by its Seam line" (each scenario), and "One step command takes an idea to a reviewed change" (the scenario No old command is left); plannotator-inbox "The checklist of a build holds one step per slice".
Seam: The build rule for text-only slices
May affect: none
Depends on: none
Done when: `skills/slice-build/SKILL.md` and `NO-SPECS.md` say that a slice whose every Seam row says `Not proven by a test` is built by the path of a repo without specs, `skills/idea/SECTIONS.md` and `WRITE.md` say how the plan marks it, and the tree check passes.
Evidence: none
