---
name: slice-build
description: "Reference for the `idea-to-code:build`, `idea-to-code:verify` and `idea-to-code:ship` commands: the steps of a slice, its checks and the fix round after verify. The step commands load it. A request of the user for a build goes to `idea-to-code:build`."
---

# Slice Build

## Who does what

Go on to build only when the `/idea-to-code:build` command loaded this skill. A fix round may also run when `/idea-to-code:verify` loaded it for its fix round, when `/idea-to-code:ship` loaded it for a `host_check` or `merge` finding, or when the owner's answer at the result gate of `idea-to-code:owner-gate` starts it. When the write stage of the `/idea-to-code:idea` command loaded it for the form only, do that one job and build nothing. When a request in words loaded this skill directly, do not build from here: load `idea-to-code:build` and follow its steps from the first one. Never load `openspec-apply-change` for a build.

You, the session, orchestrate. You write no test and no code: each writer is a **fresh** sub-agent with a clean context (in Claude Code the Agent tool, in agy `invoke_subagent`), a test writer and then a code writer per slice (only a code writer in a repo without specs). Start each writer in the foreground. Slices run one at a time, in order (a fix slice added during the build runs next). You make all commits of the build; you push nothing and open no pull request (the draft one is open from the plan gate on). A slice closes with its code commit. Before it come its tests commits: one, and one more for each test correction (When a step fails).

The build runs in six stages: Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off. A slice has seven parts, (a) to (g): the parts (a) to (d) are the stage Tests first and the parts (e) to (g) the stage Code. Trouble is the branch that any stage takes when a step fails; [FAILURES.md](FAILURES.md) holds it.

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

The runner line of a slice is `python3 <folder of this skill>/runner.py run test_scope --change <change> --slice S<n> --base <default branch>`. A repo with no `repo.commands.test_scope` runs the whole suite at each slice with the same line. The session adds `--run <run folder>` (the run folder of step 8 of Before the first slice) and `--stage` to its own runs: `--stage` takes the six stages of Build, the five of verify and the four of Ship. A check script that needs arguments gets them after `--`, as its `--help` names them: `-- <the arguments>`. Each run of the test list of a slice also gives `--add <path>` for each test that the test writer added to the list.

## Before the first slice

1. First resolve the repo the work is about, and run every git and file command from its root. In a lone clone, that is the current repo. In a workspace, `WORKSPACE.md` names it.
2. Run `git status`. When the tree holds a change unrelated to this build, put it to the owner as one question in the form of the `idea-to-code:grilling` skill. An uncommitted glossary, ADR or decision-record file that the write stage wrote for this change is part of this build too: put it to the owner the same way, in one question, asking whether the build's first commit carries it.
3. Commit only on the working branch: the change's own branch, the branch that the write stage of the `idea-to-code:idea` command made and committed the plan on, never the default branch. Find the default branch as [CHECKS.md](CHECKS.md), Default branch, gives it, and run the lines of Fresh base in the same shell call, and act on the result as that section says. The name is `<default branch>` in every text of this skill. On another branch, switch to the change's own. The build creates no other branch. Use the form of the branch that the repo's apply guidance in `openspec/config.yaml` names, when it names one.
4. Read that apply guidance, the `operationGuidance` of the apply instructions. When it contradicts these steps (for example "one commit per section"), put the clash to the owner as one question in the form of the `idea-to-code:grilling` skill, naming it, before the first slice.
5. Load the `idea-to-code:owner-gate` skill and run its build check. When this check applies the plan gate, the `idea-to-code:owner-gate` skill commits the plan record on the working branch, and no commit of this build carries it.
6. Read the tests commits of the working branch, with the command of [CHECKS.md](CHECKS.md), Resume, and read the record of the build ([CHECKS.md](CHECKS.md), The build record). Act as Resume says: build from (a), resume one slice at (e), or stop.
7. When the build starts at the first slice, check the claims of the change before any writer starts: run `ledger.py claims check --run openspec/changes/<change>/`. Exit 2 (no ledger): no claim to check, go on. When it exits 0 and lists no claim, go on. When it exits 1, look each listed claim up again, as Check the claims again in the `LEDGER.md` of the `idea-to-code:grilling` skill says, and compare the new mark with the old one before you run `claim update` for that claim.
   - **The same mark:** a claim whose new lookup gives the same mark holds: run `claim update` for it, so it takes the new `read_at`, and the build goes on. The first commit of this build carries that ledger edit (see (d)).
   - **A changed mark:** on a claim whose mark changed, run no `claim update`, write no test and start no writer. Name the claim and `/idea-to-code:idea <change>` to the owner, and stop with the event `stopped` and a note. The change goes to a refine: `/idea-to-code:idea <change>` lists that claim again, because no `claim update` moved its `read_at`, and records the new mark there.
8. When the build starts at the first slice, run the test command and the check command, each one that `i2c.yaml` names, with `runner.py run test` and `runner.py run check`, each with `--run <run folder> --stage "Set-up"`. The `<run folder>` is the run folder that the build command found with the `RUN.md` of the `idea-to-code:grilling` skill, outside the repo. A failure here is not the change's: it goes down A failure that the default branch has too, then A failure of the checkout ([CHECKS.md](CHECKS.md)); the owner answers it first.

Done when you work from the repo root on the working branch, the tree holds no unrelated change, every question above has the owner's answer, the plan gate has an outcome, the read of step 6 says where the build starts, and on a start at the first slice `claims check` lists no claim or each listed claim holds after its new lookup, and both commands of step 8 pass or each failure has the owner's answer.

## Per slice

Start (a) of the first slice only when Before the first slice is done. Run parts (a) to (g) for each slice, in order. A part starts only when the part before it is done. After each part, add its items to the record of the build ([CHECKS.md](CHECKS.md), The build record).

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

Load the `idea-to-code:commit` skill. Commit only the test files, the stubs and the change-folder files named here. The plan commits hold the change folder already. When Before the first slice ran `claim update`, the first commit that this build makes also carries `questions.yaml`, `questions.yaml.sha256` and `decisions.md`. That commit carries a glossary, ADR or decision-record file that the write stage wrote only when the owner chose that in Before the first slice. A fix slice's tests commit also carries its new `design.md` block and `tasks.md` section.

The title of a tests commit has the `Tests commit:` title form of the repo's `## Commit rules` (the `idea-to-code:commit` skill says where the section sits; default: `test(<scope>): <what the tests cover>`). The message of every tests commit ends with a trailer block: one empty line, then the line `Tests-For: <slice name>`. Any other trailer line follows it with no empty line between them, and the attribution line stays last. The slice name is `S<n>` and nothing more, where `<n>` is the number of the slice's section `## <n>.` in `tasks.md`. A fix slice uses the number of its own section. In the fix round after verify, the value is the word `verify`. Every tests commit of one slice carries the same value: the first one, and each correction. A commit whose message carries a `Tests-For` trailer is a tests commit, and a commit without one is not. The title decides nothing. An example message: [CHECKS.md](CHECKS.md), Tests commit example.

Make the tests commit with plain git, and write no message file: `git commit -m "<title>" --trailer "Tests-For: <slice name>"`. Where the repo has an attribution line, add `--trailer "<the attribution line>"` as the last option. Git writes the trailer block itself, in the order of the options. The option needs git 2.32 or newer. Stop before the commit, with one question to the owner in the form of the `idea-to-code:grilling` skill, in two cases: git refuses `--trailer`, or the attribution line does not have the form `<key>: <value>`.

After the commit, read the trailer block as git reads it: `git log -1 --format='%(trailers)'`. Its first line must be `Tests-For: <slice name>`, and its last line must be the attribution line where the repo has one. When it is not so, stop and make no further commit. Put it to the owner as one question in the form of the `idea-to-code:grilling` skill. The question offers two options: a new tests commit with the right trailer block (recommended), or a stop. For the new commit, remove the cause first, then run the same command with `--allow-empty`. The wrong commit stays, because the flow never amends. When the trailer read of the wrong commit does not give `Tests-For` the value `<slice name>` alone, the background of the question says that the test lock at verify will report the wrong commit, and that only the owner's answer at verify clears it. Check the new commit the same way, and stop when it fails too. Keep the commit hash in your own notes, never in a file a sub-agent writes.

With Plannotator on, the first tests commit of a slice (the start of a slice with none) sets its checklist step `Build: S<n>` to `doing`.

Done when the commit exists, its trailer block passed that check, and no test file is left uncommitted.

### (e) Code writer

Start a fresh sub-agent with the code-writer brief in [BRIEFS.md](BRIEFS.md), which gives it the runner line of the slice, `runner.py run test_scope --change <change> --slice S<n> --base <default branch>`, as its test command. It writes code until the slice's tests pass, and leaves every test file as committed. A tests-only slice skips (e) and (f) when each task of its section is done by its tests commit: its code commit (g) then holds `tasks.md` alone.

Done when its report says the tests pass, says where each task of the slice's section is done, and lists what changed and its assumptions.

### (f) Test-lock check

When `i2c.yaml` names the test check script, run `runner.py run test_check --run <run folder> --stage "Code"`; otherwise check by hand ([CHECKS.md](CHECKS.md), Test lock). Compare every test file with the slice's newest tests commit: a test file changed, added, deleted or renamed since that commit, committed or not, fails the check. The slice's newest tests commit is the newest commit on the working branch whose `Tests-For` trailer carries the slice name. Your notes hold its hash, and [CHECKS.md](CHECKS.md), Test lock, gives the command that finds it again.

Done when no test file differs.

### (g) Code commit

Run the test list of the slice with `runner.py run test_scope --change <change> --slice S<n> --base <default branch> --run <run folder> --stage "Code"`, before the first `idea-to-code:commit` of the slice; it exits 0. A base failure that the owner answered with Keep it out does not count (When a step fails). Tick only a task whose place the report of the code writer gives, and tick no box of the slice while one task has no place in that report (When a step fails). Then run `openspec instructions apply --change <change> --json`, and read each task of the slice: each must read `done`. When a task does not, correct its box once at the `sourcePath` and `line` that the CLI gives, and run the CLI check again. When a task still does not read `done`, stop with one question in the form of the `idea-to-code:grilling` skill, and make no code commit. Load the `idea-to-code:commit` skill and commit the code and `tasks.md`. When this is the first commit that this build makes (a resume at (e)), it also carries the file that (d) names for that commit. With Plannotator on, set its step `Build: S<n>` to `done` with the commit hash in the note, and take the counts of the progress line from the CLI (`progress.complete`, `progress.total`).

Done when the commit exists and no file this slice changed is left uncommitted.

## When a step fails

The default for each failure is in [FAILURES.md](FAILURES.md). Read that file before your next action in each of these cases:

- the red check, the test-lock check, the test list of a slice, the whole suite or the check command fails;
- the tests of a slice fail after the code writer;
- a report of a test writer leaves a scenario or the Done when line without a test;
- the report of a code writer gives no place for a task of the slice;
- a report of a code writer lists a bug under Bugs fixed or under Bugs left, or reports disputed tests;
- a report of a writer hands back a design flaw.

## Owner decisions in a build

Before the first question of a build or of a fix round, load the `idea-to-code:grilling` skill (in Claude Code with the Skill tool, in agy with `read_file` on its `SKILL.md`), also when a text of this skill already named its form. Every question to the owner is then one chat message in that form.

Apart from a disputed test, a writer hands back only an owner decision, an owner's answer it cannot keep, or a design flaw; you put the first two to the owner as one question: [FAILURES.md](FAILURES.md), Owner decisions in a build, says how. A writer never asks the owner anything itself.

## After the last slice

Run the whole suite and the docs pass first, then write the report. These make the stage Whole suite and docs.

### The docs pass

Run the whole suite with `runner.py run test --run <run folder> --stage "Whole suite and docs"` before the docs writer starts. A failure takes the branch Trouble ([FAILURES.md](FAILURES.md)).

After the last code commit, start one fresh sub-agent, the docs writer, with the brief Docs writer of [BRIEFS.md](BRIEFS.md). It runs at the size `medium`. The docs writer reads the whole diff of the build and the change folder, and corrects each doc that the change made false or incomplete.

The docs writer changes no code and no test file. The build makes one docs commit for its work, after the last code commit and before the commit of the build report. Load the `idea-to-code:commit` skill for it. When no doc changed, the build makes no docs commit.

After the docs commit (or, when no doc changed, after the docs pass), run the test command with `runner.py run test --run <run folder> --stage "Whole suite and docs"` and the check command with `runner.py run check --run <run folder> --stage "Whole suite and docs"`. When one fails, start a fresh docs writer once more, with the failure in its brief, and make the docs commit again. When the failure stays after that, put it to the owner as one question in the form of the `idea-to-code:grilling` skill, with the output of the failing command. Write no build report before the answer.

### The report

Report to the owner:

- the default branch of the build, as the line `Base: <branch>`;
- each slice with its commits (hash and title);
- every assumption the writers listed, with the question it answered;
- every bug fixed, every fix slice and every lead;
- every disputed test, with its ruling (by the spec or by the owner) and its correction commit, if any;
- every guard test, with the scenario that it guards;
- every base failure and every checkout failure, with the owner's answer, and each changed form that a command ran in;
- every check that failed (red check, test lock, test command, check command), with its slice, its round and what was restored or retried;
- every stop of the build, with its cause and the owner's answer; a resume counts as a stop; a stopped run writes no file ([FAILURES.md](FAILURES.md), The build report of a stopped run);
- the `Project rules:` line that the `idea-to-code:commit` skill gave, once for the build;
- the `Check command:` line that the `idea-to-code:commit` skill gave at the code commits, once for the build; and
- the docs commit (hash and title), or the line that no doc changed. The build report names the docs commit, or says that no doc changed.

Write the same report to `build-report.md` in the change folder, and commit that file alone, after the last code commit. Take it from `build-record.md` and the numbers ([CHECKS.md](CHECKS.md), The build record). Put the record line of each answer Keep it out or Run it changed on a base failure under the heading `### Answers` at the end of the report, in the form that [CHECKS.md](CHECKS.md) gives under Answers in the build report. Load the `idea-to-code:commit` skill for that commit. When the check command fails at that commit, follow [CHECKS.md](CHECKS.md), A failed check at the report commit.

The next step is verify: name `/idea-to-code:verify <change>`, and tell the owner to run it in a fresh session. Do not start verify in this session, so that verify reads the work without the context that wrote it. A session that goes on by itself starts the sub-agents of verify, as the `AUTONOMY.md` of the `idea-to-code:grilling` skill says.

Done when the report is shown and `build-report.md` is committed.

## After verify

When verify reports findings, the session that ran verify loads this skill for a fix round. Read [FIX-ROUND.md](FIX-ROUND.md), and run the round as that file says. Only a fix round reads that file.
