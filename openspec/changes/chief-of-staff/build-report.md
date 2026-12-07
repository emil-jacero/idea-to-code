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
