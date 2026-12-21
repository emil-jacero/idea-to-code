---
name: slice-build
description: "Reference for the `idea-to-code:build`, `idea-to-code:verify` and `idea-to-code:ship` commands: the steps of a slice, its checks and the fix round after verify. The step commands load it. A request of the user for a build goes to `idea-to-code:build`."
---

# Slice Build

## Who does what

Go on to build only when the `/idea-to-code:build` command loaded this skill. A fix round may also run when `/idea-to-code:verify` loaded it for its fix round, when `/idea-to-code:ship` loaded it for a `host_check` or `merge` finding, or when the owner's answer at the result gate of `idea-to-code:owner-gate` starts it. When the write stage of the `/idea-to-code:idea` command loaded it for the form only, do that one job and build nothing. When a request in words loaded this skill directly, do not build from here: load `idea-to-code:build` and follow its steps from the first one. Never load `openspec-apply-change` for a build.

You, the session, orchestrate. You write no test and no code: each writer is a **fresh** sub-agent with a clean context (in Claude Code the Agent tool, in agy `invoke_subagent`), a test writer and then a code writer per slice (only a code writer in a repo without specs). Start each writer in the foreground. Slices run one at a time, in order (a fix slice added during the build runs next). You make all commits of the build; you push nothing and open no pull request (the draft one is open from the plan gate on). A slice closes with its code commit. Before it come its tests commits: one, and one more for each test correction (When a step fails).

The build runs in six stages: Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off. A slice has seven parts, (a) to (g): the parts (a) to (d) are the stage Tests first and the parts (e) to (g) the stage Code. Trouble is the branch that any stage takes when a step fails; [FAILURES.md](FAILURES.md) holds it.

At the start of each stage run `context-send stage "<stage name>" --run <run folder>`: Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off. At Tests first and Code add `--slice S<n>`, so that the checklist follows the slice. At Intake it also opens the build in the thread of the run.

The test writer runs at the size `large`, the code writer at `medium`; [MODELS.md](../grilling/MODELS.md) holds the model of each size, and you name no model.

## The input

The apply instructions of the CLI, `openspec instructions apply --change <change> --json`, give the input of the writers. The `context` text, the `contextFiles` paths and, where the change folder holds it, the path of `decisions.md` go into the brief of each writer. You keep `operationGuidance` for the session: it is about the branch, the commits and the push. `contextFiles` maps each artifact id to a list of paths, and the change folder, `openspec/changes/<change>/`, holds them:

- `design.md` has a `## Slices` section with one block `### S<n>: <name>` per slice, each with the fields Delivers, Seam, Depends on and Done when. A block may also hold the field `May affect`, a line after `Seam` with the paths of existing test files that the slice may break, or `none`. A block ends with the field `Evidence`: files with what each settles, or `none`. A block with no `Evidence` field has none.
- `tasks.md` has one `## <n>.` section per slice: S<n> is the section `## <n>.`.

The `Evidence` field fills an input of the code writer brief and of the test writer brief (only the files with `outside tool`).

A small change is exempt: with no `design.md`, or a `design.md` with no `## Slices` section, each `## <n>.` section of `tasks.md` is a slice, built in order, and each depends on the section before it. Its sections have no Done when line, except a fix slice's section, which carries all four fields and depends only on the slice its Depends on line names (When a step fails). A section may hold a `Seam:` line directly under its heading (the seam of the write stage) and an `Evidence:` line there in the form of the field. A section without a `Seam:` line has no Seam.

The config of the repo, `i2c.yaml` at its root, holds the switches of the build. Read each switch before the other keys of its part. A key that names a command means that the repo has its check script.

- When `repo.specs` is `off`, the build runs as in a repo without specs (below).
- When the file holds `repo.commands.slice_check`, run that script at the gate (a). When the file holds no `repo.commands.slice_check`, check by hand at the gate (a).
- When the file holds `repo.commands.test_check`, run that script at the red check (c) and the test lock (f). When the file holds no `repo.commands.test_check`, check by hand at those two steps.

It names the commands of the build under `repo.commands`: the test command (`repo.commands.test`), the check command (`repo.commands.check`), and the repo's test-file patterns (`repo.commands.test_files`, else the patterns of the repo's language and test runner). When the config does not name a command this build runs, then before the first slice put it to the owner as one question in the form of the `idea-to-code:grilling` skill, with the command you found in the repo's build files as the recommended option. The `idea-to-code:commit` skill runs the check command before every commit that is not a tests commit. Do not run it again yourself. A repo with no `repo.commands.check` has no check command: ask nothing for it, except in a repo without specs. Run each command of `repo.commands` through the runner of this skill ([The runner line](#the-runner-line)). Fill the placeholders of both briefs with the `context` text, the `contextFiles` paths, the repo root, the runner line of the slice as the test command, and the test-file patterns. For the code-writer brief, also find the repo's glossary (the file of `repo.glossary` in `i2c.yaml`, else `GLOSSARY.md` or the glossary file the repo guide names) and the repo's ADR folder (`repo.adr_folder` in `i2c.yaml`), where the repo names one. The repo guide is `AGENTS.md`, else `CLAUDE.md`.

A repo without specs, and a slice of text only (every row on its `Seam` line says `Not proven by a test` in the seam map), build without the test steps; every other slice is built tests first. When `repo.specs` is `off`, or the schema named in `openspec/config.yaml` has no `specs` artifact, read [NO-SPECS.md](NO-SPECS.md) before the first slice, and before a slice of text only: it says which steps fall away and what takes their place; its one commit carries `Text-Only: S<n>`.

### The runner line

The runner line of a slice is `python3 <folder of this skill>/runner.py run test_scope --change <change> --slice S<n> --base <default branch>`. A repo with no `repo.commands.test_scope` runs the whole suite at each slice with the same line. The session adds `--run <run folder>` (the run folder that the step command found with the `RUN.md` of the `idea-to-code:grilling` skill, outside the repo) and `--stage` to its own runs: `--stage` takes the six stages of Build, the five of verify and the four of Ship. A check script that needs arguments gets them after `--`, as its `--help` names them: `-- <the arguments>`. Each run of the test list of a slice also gives `--add <path>` for each test that the test writer added to the list.

## The start of a build

Read [BEFORE-FIRST-SLICE.md](BEFORE-FIRST-SLICE.md) before part (a) of the first slice, also on a resume. It holds the set-up of the build, the claim check and the baseline run of the commands.

## Per slice

Start (a) of the first slice only when [BEFORE-FIRST-SLICE.md](BEFORE-FIRST-SLICE.md) is done. Run parts (a) to (g) for each slice, in order. A part starts only when the part before it is done. After each part, add its items to the record of the build ([CHECKS.md](CHECKS.md), The build record).

Skip a slice whose `tasks.md` boxes are all ticked.

Run each check and each commit in a shell call of its own, and read the exit status of a check before you go on. [CHECKS.md](CHECKS.md), One call for each check, lists the calls.

### (a) Gate

When the repo names the slice check script (`repo.commands.slice_check` in `i2c.yaml`), run `runner.py run slice_check --run <run folder> --stage "Tests first"`; a non-zero exit stops the build. Otherwise check by hand ([CHECKS.md](CHECKS.md), Gate). While any task box in the `tasks.md` section of a slice it depends on (The input) is unticked, stop with a message in this form: "S2 is blocked by S1".

Done when every dependency's boxes are ticked.

### (b) Test writer

Start a fresh sub-agent with the test-writer brief in [BRIEFS.md](BRIEFS.md).

Done when its report maps each scenario the slice delivers, and the Done when line where the slice has one, to at least one test, and lists the test files, any stubs and its assumptions.

### (c) Red check

With `repo.commands.test_check` in `i2c.yaml`, run `runner.py run test_check --run <run folder> --stage "Tests first"`; otherwise check by hand ([CHECKS.md](CHECKS.md), Red check). Run the new tests of the slice (no tests commit yet) with `runner.py run test_scope --tests <paths of the new tests> --run <run folder> --stage "Tests first"`. Before any code for the slice exists, every new test must be **red** for the right reason: it fails on the behaviour its scenario names. A test that passes, or fails on a build error, a syntax error or a missing import, fails the check. A guard test is the one exception ([CHECKS.md](CHECKS.md), Red check): it passes the check, with no question to the owner.

Done when every new test is red for the right reason or is a guard test, and at least one new test is red. In a tests-only slice ([CHECKS.md](CHECKS.md), Red check), done when every new test is a guard test that passed the break check.

### (d) Tests commit

Load the `idea-to-code:commit` skill. Commit only the test files, the stubs and the change-folder files named here. The plan commits hold the change folder already. The log is no file of the repo, so no tests commit carries it. A tests commit carries a glossary, ADR or decision-record file that the write stage wrote only when the owner chose, at the start of the build, that the build's first commit carries it. It also carries `slices/S<n>.md` of the slice before, the summary that the drafter wrote and the session sent ((g)); the first slice has none. A tests commit sends no message. A fix slice's tests commit also carries its new `design.md` block and `tasks.md` section.

The title of a tests commit has the `Tests commit:` title form of the repo's `## Commit rules` (the `idea-to-code:commit` skill says where the section sits; default: `test(<scope>): <what the tests cover>`). The message of every tests commit ends with a trailer block: one empty line, then the line `Tests-For: <slice name>`. Any other trailer line follows it with no empty line between them, and the attribution line stays last. The slice name is `S<n>` and nothing more, where `<n>` is the number of the slice's section `## <n>.` in `tasks.md`. A fix slice uses the number of its own section. In the fix round after verify, the value is the word `verify`. Every tests commit of one slice carries the same value: the first one, and each correction. A commit whose message carries a `Tests-For` trailer is a tests commit, and a commit without one is not. The title decides nothing. An example message: [CHECKS.md](CHECKS.md), Tests commit example.

Make the tests commit with plain git, and write no message file: `git commit -m "<title>" --trailer "Tests-For: <slice name>"`. Where the repo has an attribution line, add `--trailer "<the attribution line>"` as the last option. Git writes the trailer block itself, in the order of the options. The option needs git 2.32 or newer. Stop before the commit, with one question to the owner in the form of the `idea-to-code:grilling` skill, in two cases: git refuses `--trailer`, or the attribution line does not have the form `<key>: <value>`.

After the commit, check its trailer block as [CHECKS.md](CHECKS.md), Tests commit trailer check, says.

Done when the commit exists, its trailer block passed that check, and no test file is left uncommitted.

### (e) Code writer

Start a fresh sub-agent with the code-writer brief in [BRIEFS.md](BRIEFS.md), which gives it the runner line of the slice, `runner.py run test_scope --change <change> --slice S<n> --base <default branch>`, as its test command. It writes code until the slice's tests pass, and leaves every test file as committed. A tests-only slice skips (e) and (f) when each task of its section is done by its tests commit: its code commit (g) then holds `tasks.md` alone.

Done when its report says the tests pass, says where each task of the slice's section is done, and lists what changed and its assumptions.

### (f) Test-lock check

When `i2c.yaml` names the test check script, run `runner.py run test_check --run <run folder> --stage "Code"`; otherwise check by hand ([CHECKS.md](CHECKS.md), Test lock). Compare every test file with the slice's newest tests commit: a test file changed, added, deleted or renamed since that commit, committed or not, fails the check. The slice's newest tests commit is the newest commit on the working branch whose `Tests-For` trailer carries the slice name. Your notes hold its hash, and [CHECKS.md](CHECKS.md), Test lock, gives the command that finds it again.

Done when no test file differs.

### (g) Code commit

Run the test list of the slice with `runner.py run test_scope --change <change> --slice S<n> --base <default branch> --run <run folder> --stage "Code"`, before the first `idea-to-code:commit` of the slice; it exits 0. A base failure that the owner answered with Keep it out does not count (When a step fails). Tick only a task whose place the report of the code writer gives, and tick no box of the slice while one task has no place in that report (When a step fails). Then run `openspec instructions apply --change <change> --json`; each task of the slice must read `done`. When a task does not, correct its box once at the `sourcePath` and `line` that the CLI gives, and run the CLI check again. When a task still does not read `done`, stop with one question in the form of the `idea-to-code:grilling` skill, and make no code commit. Load the `idea-to-code:commit` skill and commit the code and `tasks.md`. When this is the first commit that this build makes (a resume at (e)), it also carries the file that (d) names for that commit. The one commit of a slice of text only ([NO-SPECS.md](NO-SPECS.md)) carries `slices/S<n>.md` of the slice before, as a tests commit does. The summary of the slice rides on the next commit of the build and has no commit of its own ([AFTER-LAST-SLICE.md](AFTER-LAST-SLICE.md) names the commit after the last slice).

After the code commit, start a fresh sub-agent in the foreground, the drafter, with the brief Drafter in [BRIEFS.md](BRIEFS.md). It runs at the size `medium`. It writes `slices/S<n>.md` in the change folder and checks it with `context-send slice S<n> --run <run folder> --print`. Then run `context-send slice S<n> --run <run folder>`. With Plannotator on, it sends the message of the finished slice: its summary, its slice diagram and the progress line `S<n> of <total> done · <done>/<all> tasks`, with the counts of the ticked boxes. With it off, the message goes to the chat. The send command builds the step `Build: S<n>` from the recorded stage and the ticked boxes, so it shows `done` with every box of the section ticked, and holds no commit hash. A refusal of the send (exit 1) is the case A summary that the send command refuses of [FAILURES.md](FAILURES.md).

A build is quiet. The thread of the run gets the opener, the message of each finished slice, a question to the owner and the hand-over, and nothing else: no message at a tests commit, none at the start of a writer, none between two slices.

Done when the commit exists, no file this slice changed is left uncommitted, and the message of the finished slice is sent.

## When a step fails

The default for each failure is in [FAILURES.md](FAILURES.md). Read that file before your next action in each of these cases:

- the red check, the test-lock check, the test list of a slice, the whole suite or the check command fails;
- the tests of a slice fail after the code writer;
- a report of a test writer leaves a scenario or the Done when line without a test;
- the report of a code writer gives no place for a task of the slice;
- a report of a code writer lists a bug under Bugs fixed or under Bugs left, or reports disputed tests;
- a report of a writer hands back a design flaw.

## Owner decisions in a build

Before the first question of a build or of a fix round, load the `idea-to-code:grilling` skill (in Claude Code with the Skill tool, in agy with `read_file` on its `SKILL.md`), also when a text of this skill already named its form. Every question then has that form, as `idea-to-code:inbox` says.

Apart from a disputed test, a writer hands back only an owner decision, an owner's answer it cannot keep, or a design flaw; you put the first two to the owner as one question: [FAILURES.md](FAILURES.md), Owner decisions in a build, says how. A writer never asks the owner anything itself.

## The end of a build

Read [AFTER-LAST-SLICE.md](AFTER-LAST-SLICE.md) after the code commit of the last slice. It holds the whole suite, the docs pass and the report.

## After verify

When verify reports findings, the session that ran verify loads this skill for a fix round. Read [FIX-ROUND.md](FIX-ROUND.md), and run the round as that file says. Only a fix round reads that file.
