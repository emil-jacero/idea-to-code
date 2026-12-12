# Proposal

## Why

Each slice of a build runs the whole test suite, which takes 10 to 17 minutes in this repo, and nothing records how long a command takes. A test says nothing about what it proves or what makes it fail. A writer may silently drop a decision of the plan, or add a library that nobody checked. When the whole suite fails at the end, the build has no road but verify's one fix round. A repo also has no place for its test strategy: the kinds of test it keeps, what stands in for each outside system, what it does not test, and its own criteria of a critical behaviour. This change gives the build its stages, a list of tests for each slice and a runner that times each command. It also gives tests their rules, and gives a repo a test strategy document that setup drafts and the Idea phase keeps current.

## What Changes

- Build runs in six stages: Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off. Trouble leaves the stages and becomes a section that any stage can branch to.
- A new command runner, `skills/slice-build/runner.py`, runs each command of `i2c.yaml` by its key, times it, and writes one line per run to a log in the run folder. Build, commit, verify and the Idea phase run their commands through it.
- A slice runs its test list, not the whole suite. The runner builds the list from git and from the plan, and passes each test as one argument. The whole suite runs before the first slice, after the last slice and after the docs pass.
- When the whole suite fails after the last slice, the runner finds the slice that broke it, and the build adds a fix slice.
- Each test names its scenario and a `Fails when` line. A rule is tested by its edges, and by a property test where the repo names a tool for it. The code writer breaks the code once for each test of a critical behaviour, to see that test fail. Verify gets two findings: a test that names no scenario, and two tests with the same `Fails when` line.
- The owner's answers bind the writers. A choice of the agent is a default that a writer may depart from, and each departure is recorded in the ledger.
- The build adds no library. A writer that needs one hands it back to the owner with the sheet of the library check.
- The build keeps a record in the run folder, and its report carries numbers: per slice its scenarios, its tests and the time of its test list, and the time of the whole suite.
- A repo may keep a test strategy document. Setup drafts it from a template and the worked example of the repo's kind (eight kinds), and the owner approves it. The Idea phase reads it for the seam map and the critical marks, and proposes an edit when a change brings something new. The test writer reads it for the stand-ins. Its criteria of a critical behaviour join the four fixed ones.
- Each of the four topics of Program design gets a switch in `i2c.yaml`.
- New optional keys of `i2c.yaml`: `repo.commands.test_scope`, `repo.property_tool`, `repo.test_strategy` and `repo.program_design`. The config version goes from 4 to 5, with a step of the migration program that changes only the line of the version.

Out of scope: the docs system (the table of text files, the style guide and the docs stage with its readers) is a later change, and the docs pass of the build stays as it is. The keys for coverage and planted bugs belong to the Verify change. The kit's own copy of the test strategy document comes from a run of setup after the release, in a pull request of its own.

## User stories

- As an owner, I want each slice to run only the tests it can affect, so that a build of ten slices does not run the whole suite ten times.
- As an owner, I want the time of each command in a log, so that I see where a build spends its time.
- As an owner, I want each test to say what it proves and what makes it fail, so that a test that proves nothing new stands out.
- As an owner, I want my answers to bind the writers, and each departure from a choice of the agent recorded, so that the plan and the code do not drift apart in silence.
- As an owner, I want a test strategy document drafted from my repo, so that each change plans its tests from what the repo already does.
- As an owner, I want the build to find the slice that broke the whole suite and fix it, so that verify's fix round stays free for review findings.

## Capabilities

### New Capabilities

- `command-runner`: the runner script: it runs a command of `i2c.yaml` by its key, logs each run, builds and runs the test list of a slice, finds the slice that broke a test, and prints the numbers of the build report.
- `test-rules`: what a test holds and how a rule is tested: the Scenario and `Fails when` lines, the edges of a rule, property tests, the break check of a test of a critical behaviour, and the two findings of verify on them.
- `test-strategy`: the test strategy document of a repo: its template and worked examples, the draft of setup, its readers, the project's own criteria of a critical behaviour, and the edits that the Idea phase proposes.

### Modified Capabilities

- `slice-build`: the six stages with Trouble as a branch, the test list at each slice, the whole suite at the end with a fix slice when it fails, departures and binding owner answers, no library in the build, the record of a build and the numbers of its report.
- `project-config`: the new keys of `repo`, the commands run through the runner, and the switches of the topics of Program design.
- `config-migration`: the step to version 5.
- `setup-command`: setup writes version 5 and drafts the test strategy document.
- `idea-phase`: a topic that is off is decided by the agent alone, except a point of the owner's five kinds of decision, the project's criteria of a critical behaviour, the seam map read against the test strategy document, and the edits that Idea proposes to it.
- `ledger-tool`: `critical add` accepts a criterion of the project.
- `workflow-docs`: the stages of Build, and the open note on the missing test strategy document goes.

## Impact

- Skills: `slice-build` (SKILL.md, BRIEFS.md, CHECKS.md, FAILURES.md and the new `runner.py`), `build`, `commit`, `verify`, `idea` (SKILL.md, LEVELS.md, WRITE.md), `grilling` (where it names the four criteria), `setup` (SKILL.md, CONFIG.md, MIGRATE.md, `check_config.py`, `migrate_config.py`) and `ledger` (`ledger.py`).
- Examples: `examples/i2c.yaml`, the new `examples/test-strategy.md` and eight files under `examples/test-strategy/`.
- Docs: `docs/reference/build.md`, `idea.md`, `setup.md`, `optional-parts.md`, `README.md`, `GLOSSARY.md` and the stage map of Build under `diagrams/`.
- Maintainer: `maintainer/check_tree.py` and the record `maintainer/fixtures/setup-version/5/`.
- Config: version 5. Every new key is optional, and an absent key keeps the behaviour of today. No new dependency.
