# Build report: skills-prompt-audit

Base: main

## Slices

- S1: afffc6aa test(tree-check): cover the size line of large skill files (Tests-For: S1); 51bc4adc feat(tree-check): print the size of each large skill file.
- S2: bc1a5f3b test(tree-check): cover the new files of the idea and ship folders (Tests-For: S2); cb73d91f feat(tree-check): take REFINE.md and the ship FAILURES.md.
- S3 (text only): 7939453f refactor(idea): move the rules of a refine to REFINE.md.
- S4 (text only): bd5cb0cc refactor(owner-gate): move each gate to a file of its own. Before it, the refine at S4: 3b5d4d60 docs(openspec): follow two context-skills scenarios to the new files (Refine-Of: S4), and e00293dd chore(openspec): record the plan gate of the refine at S4.
- S5 (text only): a1110839 refactor(slice-build): move the start and end of a build to files.
- S6 (text only): d818266a refactor(setup): move the path of a workspace to WORKSPACE.md.
- S7 (text only): ab0b1447 refactor(ship): move the roads of a failed answer to FAILURES.md.

The tree check prints no size line after S7: each of the five skills has a body under 20,000 characters (characters after the front matter, at the docs commit: owner-gate 8,384; idea 16,713; slice-build 16,679; setup 19,248; ship 18,333).

## Assumptions

- S1 test writer: a control file (skills/research/SKILL.md over the figure) makes each "no size line" test red before the code. Question: how does a test of "no size line" fail before the code exists?
- S1 test writer: the body counts every character after the newline that closes the front matter, characters and not bytes. Question: what does the figure count?
- S1 test writer: a wrong call is an unknown option; a path that is no folder covers a file and a missing path. Question: which calls are wrong calls?
- S1 spec too vague to test: a nested SKILL.md (the spec says under skills/, the interface sheet says directly in a folder); a front matter with no closing line; CRLF endings.
- S1 code writer: CRLF counts as characters of the decoded text; size lines print on a failing run too. Question: what does the line count, and when does it print?
- S5: docs/reference/build.md held two links to the moved sections, not four; the task's "four links" read as two links, each with its text and its target. Question: which links does task 5.3 mean?
- S5 (decision r-3pmeumuqymh4): check 8 of the tree check requires the files BEFORE-FIRST-SLICE.md and AFTER-LAST-SLICE.md in place of the two moved headings; task 5.5 added. Question: what does check 8 require once the two sections move out?
- S5 (decision r-3pmeumvqykti): step 7 of FIX-ROUND.md states the rule of the report commit itself, and the runner line and the tests-commit sentence of slice-build SKILL.md no longer point at BEFORE-FIRST-SLICE.md. Question: how does a fix round keep its rules without reading the start or the end of a build?
- S6: the sentence "Four files there hold the detail" in setup/SKILL.md does not name WORKSPACE.md. Question: does a sentence on the way of a repo setup name the workspace file?
- S7: the unseen roads of Archive item 2 and the archive-link stop of item 5 stay in SKILL.md: they are no answer of ship.py merge or ship.py checks. Question: which roads move?
- S7 (session fix): the archive-link stop of Archive item 5 links After the archive commit in FAILURES.md, which it reached in sequence before the move. Question: does every stop after the archive commit reach that paragraph?
- Docs writer: maintainer/designs/workflow-md-anchors.md records anchors of a retired page, so it stays as it is. Question: is it a doc that the change made false?

## Bugs fixed, fix slices and leads

- No bug fixed and no fix slice.
- Lead: maintainer/README.md said the tree check runs ten checks; it runs eleven. It was stale before this change; the docs pass corrected it.

## Disputed tests

None.

## Guard tests

- S1: A size line fails nothing; A wrong call prints no size line; A tree that is no folder prints no size line (two tests).
- S2: Another file in the folder of the idea command; The folder of the ship command is missing (made stronger after its break check passed on the old form); Another file in the folder of the ship command; The repo tree as it stands.

## Base failures and checkout failures

None. At Set-up the working branch was one commit behind origin/main (d1238bc, i2c.yaml to version 8); the build went on, as Fresh base allows on a working branch.

## Failed checks

- S5, round 1: the check command failed on the text writer's work: check 8 required the headings Before the first slice and After the last slice in slice-build SKILL.md. Retried after check 8 was changed to require the two new files (task 5.5); the check command then passed.

## Stops

- S4: design flaw. Two requirements of the context-skills spec named owner-gate/SKILL.md and slice-build/SKILL.md, files that the change empties of those rules. Owner's answer: modify the two requirements to read the new files. Refine plan commit 3b5d4d60 (Refine-Of: S4); plan gate approved with Approve and build; record e00293dd. The build resumed at S4.

## Project rules

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

## Check command

Check command: python3 -I -B maintainer/check_tree.py, passed at every code commit and text-only commit (11 checks, 0 failed).

## Docs

2b480892 docs(maintainer): count eleven checks of the tree check. The six New items of the Docs section of design.md were written by the slices; the searches of Changed found nothing else to correct.

## Numbers

| Slice | Scenarios | Tests | Seconds of its test list |
| --- | --- | --- | --- |
| S1 | 21 | 16 | 292.3 |
| S2 | 3 | 5 | 311.6 |

| Stage | Seconds of the whole suite |
| --- | --- |
| Set-up | 306.1 |
| Whole suite and docs | 401.5 |
| Whole suite and docs | 432.1 |

Slices S3 to S7 are text only: the check command is their test, and they have no test list.

## Fix round

### Round 1 (after pass 1)

Places are lines at d625cce9, the head of pass 1.

Findings, each with its route and outcome:

- F1 (scenario_line), test-first, fixed: the Done when test of S2 names its scenario.
- F2, F9, F25 (decisions, unasked, openspec; one defect at skills/idea/WRITE.md:3), fix, fixed.
- F5, F13, F28 (skills/idea/WRITE.md:27), fix, fixed.
- F3, F11, F26 (skills/idea/REFINE.md:6), fix, fixed.
- F4, F12, F27 (skills/idea/REFINE.md:17), fix, fixed.
- F6, F10, F29 (skills/build/SKILL.md:30), fix, fixed.
- F31 (skills/setup/SKILL.md, The kind of the folder), fix, fixed: both workspace outcomes link WORKSPACE.md.
- F7 (decisions, docs/reference/idea.md:757), docs, fixed. Routed to docs and not fix, because its place is a doc and no code writer changes a doc in the round.
- F14 (docs, skills/setup/SKILL.md:13), docs, fixed.

Commits of the round:

- 255e20ae test(tree-check): name the scenario of the S2 done-when test (Tests-For: verify). Red check: not red by design; only a docstring changed, and the module passed before and after (7 tests).
- e8c6fa41 fix(skills): name the new file in each pointer to a moved section.
- ffba2e92 docs(reference): link Push and draft in PLAN-GATE.md. It also changes one sentence of skills/setup/SKILL.md (F14); its title names the reference doc only.

Test-file check after the tests commit: no test file changed. Whole suite after the fix commit and after the docs commit: 63 passed, 0 failed. Check command: 11 checks, 0 failed.

Questions put to the owner: none.

Leads (debt entries, none routed): F8 D234, F15 D235, F18 D238, F19 D239, F20 D240, F21 D241, F22 D242, F30 D245, F32 D246. Outside the change: F16 D236, F17 D237, F23 D243, F24 D244.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed (11 checks, 0 failed).

### Round 2 (after pass 2)

Places are lines at 66137ed0, the head of pass 2.

Findings, each with its route and outcome:

- F36 (unasked, skills/ship/SKILL.md:67), fix, fixed: the bullet Any other answer of Push and checks item 4 no longer ends with a rule that the old exit 2 road did not have.
- F37 (unasked, skills/ship/SKILL.md:80), fix, fixed: the same for Archive item 6.
- F38 to F44 (code_review, build-report.md lines 92 to 99), fix, fixed: the record of round 1 names the commit of its places.
- F45 (code_review, past commit ffba2e92), past-commit, answered: the owner kept the commit as it is.

Also in this round: the Project rules lines of this report name only sections that i2c.yaml holds; the search for the rule of F2 to F13 found four more pointers by the skill alone (skills/ship/SKILL.md:50, skills/idea/REFINE.md:6, two in skills/idea/WRITE.md:26), and each now names its file.

Commits of the round:

- 4304216e fix(ship): keep the exit 2 roads as they were before the move. It also changes the pointers in skills/idea/WRITE.md and skills/idea/REFINE.md; its title names the ship text only.

Test-file check: no test file changed. Whole suite after the fix commit: 63 passed, 0 failed. Check command: 11 checks, 0 failed.

Questions put to the owner: F45, commit ffba2e92 (Keep it as it is, or Stop). Answer: Keep it as it is.

Leads (debt entries, none routed): F33 D247, F34 D248, F35 D249.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed (11 checks, 0 failed).

### Answers

- Answer: past | ffba2e92072a13a002c5e1cc493fc8fcc2df76cc | keep | title names the reference doc only, not the setup sentence (F45) | 2026-12-18T18:35Z

### Round 3 (after pass 3)

Places are lines at 618124a3, the head of pass 3.

Findings, each with its route and outcome:

- F53 (unasked, skills/ship/FAILURES.md:3), fix, fixed: the opening paragraph of FAILURES.md no longer states where each road ends, a rule that the old stages did not have.
- F54 (docs, docs/reference/setup.md:69), docs, fixed: the doc names SKILL.md for the kind of a folder and WORKSPACE.md for the path of a workspace.
- F55 (docs, docs/reference/ship.md:240), docs, fixed: the doc says which roads of Archive stand in FAILURES.md and which stay in SKILL.md.
- F51 (code_review, past commit 4304216e), past-commit, answered: the owner kept the commit as it is.

Commits of the round:

- 06e45ec1 fix(ship): drop the end rule from the opening of FAILURES.md.
- d6d73942 docs(reference): say what the setup and ship files hold.

Test-file check: no test file changed. Whole suite after the fix commit and after the docs commit: 63 passed, 0 failed. Check command: 11 checks, 0 failed.

Questions put to the owner: F51, commit 4304216e (Keep it as it is, or Stop). Answer: Keep it as it is.

Leads (debt entries, none routed): F47 D250, F48 D251, F49 D252. Outside the change: F50 D253.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed (11 checks, 0 failed).

### Answers

- Answer: past | 4304216e474e7054b251a56382c358938e867082 | keep | title names the ship text only, not the pointers in idea/WRITE.md and idea/REFINE.md (F51) | 2026-12-18T19:07Z
