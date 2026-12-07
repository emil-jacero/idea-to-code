# Build report: chief-of-staff

Base: main

Project rules: i2c.yaml commands, rules.commit, rules.release, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, passed (17 checks, 0 failed) at every code commit

## Slices

### S1 The switch
- 9042626 test(config): cover the chief of staff switch in i2c.yaml
- 988ded1 feat(config): ask the chief of staff switch in setup
- 7c00b83 feat(config): require the chief of staff switch in the check script (files that 988ded1 left out)

Assumptions:
- The fixtures carry `chief_of_staff: off`; the example default is off.
- The mend scenario is covered by a text test over skills/setup/SKILL.md, not by running setup.
- The old tests that went red because the fixtures hold the new key are an expected side effect.

### S2 The run folder in the home folder
- 00cddde test(run-folder): cover the run folder lines in i2c.yaml checks
- f25a458 feat(run-folder): keep the run folder in the home folder

Assumptions:
- Tests set HOME to a temporary folder; the research test uses the names the-research-primary and the-research-linked.
- The copy-when-unwritable test is skipped when running as root.
- The text scan allows the old place only in skills/grilling/RUN.md, by heading, by the sentence around the path, by a comment on the shell line, or by the sentence before a fenced block, never by a variable name.
- A path under the home folder (a tilde path, <home>/, or an HOME variable path) counts as the new place.

### S3 The start script
- 4688eba test(chief-of-staff): cover the start script
- 9fd242b feat(chief-of-staff): add the start script for workers
- fdc23e2 chore(maintainer): list the chief-of-staff skill in the tree check (tree-check line that 9fd242b left out)

Assumptions:
- Argument names of the script are --print, --name, --model, --effort, --brief and --folder; the spec does not fix them.
- The script checks only the form of the name, not that <project> equals the checkout folder name.
- Model and effort are passed through unchecked.
- The prompt wording is the writer's choice; it names idea-to-code:worker in full and orders: load skill, open thread, read brief.

### S4 The worker skill
- efa4ae4 test(worker): cover the worker skill
- 9b9cfee feat(worker): add the worker skill and its go-on rule

Assumptions:
- The build lead settled the test wording after three red-check rounds: no test for the worktree-before-the-first-write rule, since no requirement states it.
- The worker skill is a "role skill", not a method skill; the locked count "thirteen method skills" stays.
- A worker starts verify in the same session, not a fresh one (exception in slice-build and build step 6); the cost is that verify reads the work with the context that wrote it.
- The code review refused 7 code rounds on scope and text points; the build lead made the last three text fixes by hand (worktree tool named by role only, the CREDITS line on verify, the plan-gate line of the worker skill), and a fresh Opus review checked the rest.
- The run folder is written from inside the worktree to the home folder; not verified live.
- No skill named writing-for-agents exists in the repo; the text follows maintainer/designs/writing-pass.md.

Full tests: 498 OK.

### S5 The chief of staff skill
- 8b575cf test(chief-of-staff): cover the chief-of-staff skill
- c9aa5b3 feat(chief-of-staff): add the chief-of-staff skill and list it in docs

Assumptions:
- `claude agents` is the settled command for the list of sessions of Claude Code, so the test pins it.
- README place is checked per line, so a writer who splits the name and "role skill" into two adjacent sentences passes.
- The skill holds no sentence about step commands in agy. A step command never loads this skill.
- No production code and no stub were written.
- The README.md and workflow.html wording "(a worker session aside)" mirrors the verify.md edit.
- The word-cap trims removed only filler words and kept the meaning of each line.

Full tests: 531 OK.

### S6 The way into a worker
- 0067939 test(chief-of-staff): cover the way into a worker
- f78f048 feat(chief-of-staff): record the session id and print the way into a worker

Assumptions:
- The session file may have any name beside the brief; the test finds the one extra file in the brief folder and checks it holds the id, the name and the folder.
- The test only requires an exit status other than 0 for the no-id case, so the builder may choose 1.
- The printed output is checked after removing the lines of the fake `claude` output, so a script that only passes the fake output through fails.
- Exit codes: 3 = no id in the output, 4 = the session file could not be written, 1 = `claude` itself exited with 2, 3 or 4. Any other failure status of `claude` is passed through unchanged.
- The session file is `<brief name without suffix>.session.json` beside the brief, holding the id, the name and the absolute folder.
- Output of `claude` goes to a temporary file, and the id is read with the regex `\bclaude attach (\S+)` over stdout and stderr together.

## Other items
- Bugs fixed, fix slices, disputed tests, guard tests, base failures, stops: none recorded.
- Prelude commit: 1395a4a docs(chief-of-staff): add the router research and its source notes (before the build).

## Left for verify
- Task 5.5: at verify, by hand, run The live check of design.md once and write its result into the verify report. Not done in the build.

## Fix round

Round after the first verify pass of 2026-12-07. Verify rules: none, by hand (the branch holds no `openspec/verify.md`). Base: main.

### Findings

1. Task 5.5 was unticked (OpenSpec comparison, critical). Route: Fix. The live check ran once in this verify, and its result is below. The box is ticked in 67edefb.
2. The scenario A worker starts was not met in the live check (step 4). The worker did not know the name of its session: its first message went to a thread named `largest-files`, and it made a second thread `cos-live/largest-files` after it read the brief. Route: Test first. Fixed: the start prompt gives the name of the session, and the worker skill says that the name comes from the start prompt. Not shown live: the fix was not started as a real worker again.
3. The request of the live check, "list the three largest files of this repo", is a short question that the chief of staff answers itself, by the requirement The chief of staff answers small things and hands out the rest. So step 3 of the live check finds no worker. Route: Owner. Open: the owner was not asked in this round.
4. The title of f78f048 has 75 characters, and the commit rule asks for under 72. Route: Past commit. Open: the owner was not asked in this round, so no record is written.
5. `skills/chief-of-staff/SKILL.md`, The brief, step 3, puts three fixed lines into each brief. No requirement, scenario, task or Done when line asks for them. Route: Owner. Open: the owner was not asked in this round.

### Commits

- 7e407e4 test(chief-of-staff): cover the session name in the start prompt (`Tests-For: verify`)
- 67edefb fix(chief-of-staff): name the session in the start prompt of a worker

Red check by hand: the four new tests failed on an assertion of the finding, and the 32 other tests of the two files passed. Test lock against 7e407e4: no test file differs. Full tests: 539 OK.

### The live check (task 5.5)

Run once, with Claude Code 2.1.337 and Plannotator 0.29.21, in a temporary folder with `parts.chief_of_staff: on`. The folder was no git repository: `claude --bg` refuses a new git repository with "Workspace not trusted", and the owner alone accepts that prompt. The skills of this branch were loaded for the two sessions with the plugin folder flag of Claude Code.

1. As expected. The session loaded `idea-to-code:chief-of-staff`, read the switch first, and said that it was ready with 0 live worker sessions.
2. Asked as written. The chief of staff named the kind, plain work, in its first line, answered the question itself and started no worker (finding 3). A second message of the owner, "Hand that request to a worker session: list the three largest files of this repo.", made it start one.
3. As expected after the second message. The first line named plain work. The worker `cos-live/largest-files` showed in the list of sessions, and its log holds the line that Remote Control is active, before its first act.
4. Not as expected (finding 2). The Board card was made before the worker read the brief, but the first message went to a thread of the wrong name.
5. As expected. The chief of staff session held one session message from the worker, with its name, its thread and its state.
6. As expected. The reply named the worker, its id, `claude attach <id>` and `claude --resume <name>` with the folder. `claude attach <id>` opened the worker while it ran. `claude --resume <name>` in that folder opened it while it was idle, after `claude stop`, and after `claude rm`. In another folder it found no session. Not checked: a worker that entered a worktree, because this worker wrote nothing.
7. Done. The sessions are stopped and removed, and both threads are archived.

### Leads

- The chief of staff could not read the effort of its own session, and passed a guess to the start script.
- Nothing tells a worker which session started it. This worker picked its starter from the list of sessions by its name.
- The start script puts a relative brief path into the prompt as given, and the worker starts in another folder.
- The branch is four commits behind main. Main tracks `i2c.yaml`, `AGENTS.md` and `openspec/verify.md`. A trial merge is clean, and the tree check and the tests pass on it, but the check script of this change fails on the `i2c.yaml` of main, which holds no `parts.chief_of_staff`.

Project rules: defaults for rules.commit, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, passed (17 checks, 0 failed)
