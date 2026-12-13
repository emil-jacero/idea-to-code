# Proposal

## Why

The test suite of this repo takes 10 to 17 minutes on the owner's machine, and most of that time is wasted. The tree check walks every file under the repo root, also the ignored folders `.claude/worktrees/` and `.i2c/`: in the main checkout it runs 2 minutes and fails 4,708 times, in a clean clone it runs 4 seconds. About 20 tests run it, and the slowest test files are the ones that run it. See `evidence/01-suite-timing/`.

The suite also tests words. Of 2,388 test methods, 1,292 assert on the prose of a Markdown or text file; 977 run code and 100 parse a machine-read file. See `evidence/03-test-sort/`. The owner rules that the suite keeps no word test: a test of wording bends the writing, and verify's reader already reads the text against the spec. The flow itself makes it worse: every slice starts with a failing test, so the next build writes new word tests at once.

This change cuts the word tests, makes the tree check fast and small, runs the remaining test files in parallel, and gives the flow a build path for a slice that changes only text.

## What Changes

- The tree check reads the files that git would commit (`git ls-files --cached --others --exclude-standard` from the repo root) and no ignored file. With `--tree` it still walks the copied folder.
- The tree check keeps only the checks that a tool, a link or a leak guard relies on: the leak guards, the manifests, the links and anchors, the strict Antigravity validation, the version in four places, the config key of the old form, and the parts of the layout, link-target and step-command checks that a tool reads. It drops the wording checks. The decision of each check is in `evidence/02-tree-check-sort/`.
- A test runner, `python3 maintainer/run_tests.py [--jobs N] [pattern ...]`, runs each test file in its own process, several at once. It is the test command of this repo (`repo.commands.test` in `i2c.yaml`) and the test step of CI.
- The word tests are deleted, with the tests of the dropped checks and the helpers that only they used. Tests that run code or parse a machine-read file stay.
- The build treats a slice as text-only when every row on its Seam line says `Not proven by a test` in the seam map. Such a slice is built by the path of a repo without specs: one code writer, the check command, no tests commit and no `Tests-For` trailer. Verify's reader checks its text against the spec.
- The spec requirements that a dropped check guarded are removed. Where the document keeps a rule, the requirement stays without the check.

This change builds after the Build change (emil-jacero/idea-to-code#62) has merged, and it deletes the word tests that #62 adds too.

Out of scope: evals that run an agent on a skill (a later change, with its own design for cost, cases and CI); the setup-written config example, which keeps its words about tests first; a new config key or a version step.

## User stories

- As an owner, I want the suite to run in minutes, so that a build does not wait on it.
- As an owner, I want no test that searches prose, so that the writing is not bent to a test.
- As a maintainer, I want the tree check to fail only on a broken link, manifest, version or leak, so that its failure always means a real fault.
- As a maintainer, I want a text-only slice built with no tests commit, so that the build writes no test only to delete it.

## Capabilities

### New Capabilities

- `tree-check`: which files the tree check reads, which checks it keeps, and its leak guards.
- `test-runner`: the parallel runner of the test files and where the repo names it.

### Modified Capabilities

- `plugin-release`: the suite holds no word test.
- `workflow-docs`: the requirements that a dropped wording check guarded.
- `slice-build`: the build of a text-only slice.
- `idea-phase`: the plan marks a text-only slice by its Seam line; the check of the old command names.
- `plannotator-inbox`: the step of a text-only slice starts at its first commit.

## Impact

- `maintainer/check_tree.py`, the new `maintainer/run_tests.py`, and the tests of both.
- `maintainer/test_*.py`: about 25 files deleted and about 25 more cut.
- `i2c.yaml` (the value of `repo.commands.test`) and `.github/workflows/ci.yml`.
- `skills/slice-build/` (`SKILL.md`, `NO-SPECS.md`) and `skills/idea/` (`SECTIONS.md`, `WRITE.md`).
- `docs/reference/build.md`, `docs/reference/optional-parts.md`, `docs/reference/idea.md`, `maintainer/README.md`, `README.md`.
- No config version step: `repo.commands.test` is a value, not a key, and no file that setup writes into a repo changes.
