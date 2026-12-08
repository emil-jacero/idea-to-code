# Build report: build-apply-lessons

Base: build/merge-explore-propose

This change is stacked on the branch `build/merge-explore-propose`, which is not merged into `main`. The working branch also carries that change's own tests commits (its S1 to S7 and `verify`), so Resume and the test lock read only the commits after `build/merge-explore-propose`. The remote's default branch is `main`; it was fresh at the start of the build. The build merged `build/merge-explore-propose` in once, as `18a966b`, after that branch's writing round was committed.

## Slices and commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1: Setup deletes the unused OpenSpec skills | `1b41e9f` test(setup): cover the delete of the unused OpenSpec skills | `0f6f2f3` feat(setup): delete the OpenSpec skills that the flow never loads |
| S2: The writers get the context of the CLI | `897a933` test(slice-build): cover the CLI context in the writer briefs | `7ea882b` feat(slice-build): give the writers the context of the OpenSpec CLI |
| S3: Ticks the CLI confirms, and no silent narrowing | `0f9e766` test(slice-build): cover the tick check and the ban on narrowing | `74b91b0` feat(slice-build): tick a task only with its place and the CLI check |
| S4: A design flaw goes back to the Idea phase | `11f9a81` test(idea): cover the design-flaw stop and the part-built refine | `330a8a0` feat(slice-build): send a design flaw back to the Idea phase |
| S5: Progress on the checklist | `79c8be9` test(inbox): cover the checklist step per slice and the progress line | `b876637` feat(inbox): show one checklist step per slice and a progress line |
| S6: The trial | `a5cefb2` test(openspec): read the trial record of build-apply-lessons | `42ca023` docs(openspec): record the trial of build-apply-lessons |

The first tests commit, `1b41e9f`, carries the ledger edit of the claim check before the first slice (nine claims looked up again after the merge, every mark the same).

Docs commit: `76014e3` docs: describe the trimmed skills, the build guards and the refine.

## Assumptions of the writers

- S1: the delete step is a bullet of step 3 of the setup skill, after the OpenSpec folder, so it runs on each pass that runs `openspec init` or `openspec update`. The warning names a folder or a link under either skills folder, one line each, and prints only on the exit-0 path; a dangling link counts. (Where does the delete stand? Does a link count as a folder?)
- S2: the docs-writer brief gets `context` and `contextFiles` too, because the task says "each writer"; no test covers it. The two configs drop the line addressed to OpenSpec's apply skill and keep the build guard line; the guidance now says "The build pushes nothing". (Does the docs writer get the inputs? What replaces the apply line?)
- S3: the fix round ticks by the same rule as step (g). The ban on narrowing is step 5 of the code-writer brief. (Does the fix round need the tick rule?)
- S4: the build writes the flaw's open ledger entry at the stop, with `ledger.py ask --phase build` on the change folder, and the refine's grill settles it. A design flaw goes to no owner question at the stop: the refine's grill asks it. The four cases stand in their own section of `BRIEFS.md`, appended to each brief. (Who writes the entry? When does the owner hear of the flaw?)
- S5: the slice number and total come from the slices of the change, the task counts from the CLI. A fix slice gets its own step and raises the total. The fallback `Build` step is `doing` during the build and `done` after the last code commit. (Where do the counts come from? What states has the fallback step?)
- S6: the flaw was planted as an owner edit after the plan gate (case 1, a Seam that does not exist), and the trial's change was parked at the plan gate, then built. The result gate of the trial's change stayed open, so nothing of it was archived or pushed past its plan. (When to plant the flaw? Which case?)
- Docs pass: the twelve workflows of the global config stay named in the docs; `workflow.html` stays as it is; the five owner-decision kinds in `docs/reference/README.md` stay, because a design flaw goes to the refine and not to an owner question at the stop.

## Bugs, fix slices and leads

No bug was left in committed code and no fix slice was added. One bug was fixed before its commit: the first S4 code writer sent the design-flaw `stopped` event to the change folder; `run.yaml` lives in the run folder. The session's review found it (no test reads which folder a sentence names), and a second code writer fixed it in `FAILURES.md`.

Leads from the trial (`evidence/trial.md`, Findings):

- **The push after a refine of a part-built change.** After the plan gate, the Idea phase pushes the branch. A refined part-built branch already holds closed slices' code, and no text says what the push does then. The trial session held the push back by itself. This is a gap of this change.
- **The build built S1 before it stopped on the flaw in S2.** It saw the flaw at its start; the owner's question came about three minutes later than it could have.
- **The CLI check of the ticks ran in the same shell call as the tick and `git add`,** not in a call of its own as step (g) says. The wording was not followed.
- **The rule that replaces the old tests of a voided slice did not run in the trial,** because the stop came before S2 had a tests commit.
- From before this change: the ledger tool leaves an untracked `.ledger.lock` in the change folder after a run; a read of Inbox answers saved a copy of the thread in the change folder; a code writer added CLI behaviour no scenario asked for, which cost three verify passes; setup set the marketplace plugin to `true` in `.claude/settings.json`.
- **Headless sessions load no Plannotator tool by default.** The trial passed `--mcp-config` with `plannotator inbox mcp`.
- **The body of `skills/slice-build/SKILL.md` is close to the 24,000-byte cap** of the agy check (24,160 bytes with its front matter).

## Disputed tests

None.

## Guard tests

- S1: setup makes no commit; the repo guide keeps the build line; setup sets only the twelve workflows globally; the five kept skills draw no warning; a failing config still exits 1.
- S2: no input of either brief holds `operationGuidance`; the build guard line stays in the apply guidance.
- S3: the code writer's report says where each task is done; a stop of `FAILURES.md` is one question to the owner.
- S4: the code writer adds nothing for a later slice; Resume never searches the message text; the eight tests of A parked change is refined in `maintainer/test_idea_skill.py`.

## Base failures and checkout failures

None. The test command and the check command passed before the first writer.

## Failed checks

- S4: the session's review after the code writer (not a check of the skill) found the event folder above; one repeat code writer. Every red check, test lock, test command and check command passed at its first run.
- Tests replaced on purpose in S4: four tests of `maintainer/test_idea_skill.py` that pinned the refine's end at the first tests commit (the class The build has started, and one test of A parked change is refined).

## Stops

None. The build waited before its first slice for the writing round of `build/merge-explore-propose` to be committed, and merged it in.

## Commit rules

Project rules: Conventional Commits with a scope, title only, under 72 characters, with the attribution trailer of `AGENTS.md`; each tests commit carries `Tests-For: <slice>`.
Check command: `python3 -I -B maintainer/check_tree.py`, run before each code commit and the docs commit; it passed each time.

The full test suite (`python3 -m unittest`) passed at each code commit with 8 skips (`maintainer/test_build_site.py` skips without `markdown_it`). After the docs commit, the site tests ran in a scratch venv with `maintainer/requirements-site.txt`: 37 tests, OK.

## Fix round

Verify (`Base: build/merge-explore-propose`) gave five findings. Before the round, the build merged the moved base in as `234d846` (the archive of `merge-explore-propose`; one conflict in the set-up steps of `docs/reference/build.md`, resolved with the base's order).

| Finding | Route | Outcome |
| --- | --- | --- |
| F1: after the plan gate of a refine on a part-built change, the texts lead to a push of closed slices' code before the result gate | Owner, then Test first | The owner answered: push nothing, open no second pull request, the first draft stays, the build resumes, Ship pushes after the result gate. The answer is the MODIFIED requirement "After the plan gate the branch is pushed and a draft pull request is opened" of the `run-autonomy` delta, with a new scenario. Tests `2f36ee3`; fixed in `skills/owner-gate/SKILL.md`, `skills/idea/SKILL.md`, `skills/grilling/AUTONOMY.md`, `docs/reference/idea.md` and `ship.md`. |
| F2: `slice-build/SKILL.md` ticked and committed in one shell call | Fix | Tick, CLI check and commit each in a shell call of its own. |
| F3: `tdd/SKILL.md` let a test writer pick the nearest seam as an assumption when the seam does not exist | Fix | Inside a build, a Seam that does not exist or cannot hold the tests is a design flaw to hand back. |
| F4: the code-writer brief said every box is ticked | Fix | A task is ticked only when the report gives its place. |
| F5: the Stage 4 stops of `docs/reference/build.md` lacked the two new stops | Fix | The row and the callout name both. |

Leads fixed in the same commit: L1 (Resume applies the `Refine-Of` void rule first), L2 (five owner-decision kinds, and a design flaw as a hand-back of its own; the spec's "sixth kind of hand-back" still holds), L6 (the callout lists all four cases). Leads left: L3 (no text passes the check script's warning on at exit 0), L4 (the docs commit `76014e3` has no scope; the commit skill allows none for a repo-wide change), L5 (the new test files repeat four small helpers, as 14 files already do), L7 (parts the trial did not run).

Commits: `2f36ee3` test(owner-gate): cover no push after a part-built refine (`Tests-For: verify`); `d4782c6` fix(skills): hold the push of a part-built refine, fix stale texts.

The test lock found no change to a test file after `2f36ee3`. The full suite passed (1260 tests, 8 skips) and the check command passed. `skills/slice-build/SKILL.md` is 24,089 bytes. Questions to the owner: one (F1).

### Answers

None.

## Fix round

The second verify run (`Base: build/merge-explore-propose`) gave four findings after the first round; each went to the owner, who answered all four.

| Finding | Route | Outcome |
| --- | --- | --- |
| F1: the tdd row of `skills/CREDITS.md` still said a missing seam is listed as an assumption | Fix | The row names the design-flaw hand-back inside a build. |
| F2: the ledger held an `@` before a word (claim c10's source) | Fix | `ledger.py claim update` rewrote the source; the ledger check is sound. |
| F3: the merge commits `18a966b` and `234d846` carry git's default messages, which break the commit rules | Past commit | The owner answered Keep for each (records below). |
| F4: the docs writer's brief got the four cases of a design flaw, which no requirement asks for | Fix | The four cases go to the test writer and the code writer only. |

Leads fixed in the same commit: the item reference in Push and draft of `skills/owner-gate/SKILL.md`, and how the refine finds a closed slice in `skills/idea/SKILL.md` (its boxes are all ticked). The session corrected one word of the code writer's F1 sentence ("only"), which contradicted the new sentence. Leads left: the check script's warning at exit 0, the docs commit `76014e3` with no scope, repeated test helpers, Resume's test paths of a rewritten slice, when the `Build: S<n>` steps are written, a fix-round writer that finds a design flaw, a flaw an earlier slice's writer sees in a later slice, task 4.3's step number, and the parts the trial did not run.

Commit: `360c0a0` fix(skills): keep the flaw cases out of the docs writer brief.

The test lock found no change to a test file. The full suite passed (1260 tests, 8 skips) and the check command passed. Questions to the owner: five (F1, F2, F4, and one per merge commit of F3).

### Answers

- Answer: past | 18a966b8efff1e8919bc917551045f0430d376af | keep | git's default merge message, no type and scope | 2026-12-08T14:49Z
- Answer: past | 234d846cb80d8b846332fac53e2955f6e79c3a2a | keep | git's default merge message, 90 characters, a conflicts body | 2026-12-08T14:49Z

## Fix round

The third verify run (`Base: build/merge-explore-propose`) gave three findings; each went to the owner, who answered Fix for all three.

| Finding | Route | Outcome |
| --- | --- | --- |
| F3: the closed-slice bullet of `skills/idea/SKILL.md` gave two definitions and a false sentence on the Resume command (added by the second round) | Fix | One definition: all boxes ticked and the code commit on the branch. |
| D1: `workflow.html` said a sub-agent stops only for an owner decision | Fix | The page names the design flaw as the one other stop. |
| D2: `docs/reference/README.md` and `diagrams/owner-decision.svg` said every other choice becomes an assumption | Fix | The text, the alt text and the svg description name the design flaw as the exception. |

The session wrote this round's fix itself, with no fresh code writer, because each fix was one sentence that the owner's answer set, and the session read every changed line before the commit. The session's review missed F3 in the second round: it committed the code writer's sentence without reading it.

Commit: `f0306d8` fix(docs): name the design flaw as the one other hand-back.

The test lock found no change to a test file. The full suite passed (1260 tests, 8 skips), the site tests passed in a venv with `maintainer/requirements-site.txt` (37 tests), and the check command and `check_page.py` passed. Questions to the owner: three.

### Answers

None.

## Fix round

The fourth verify run (`Base: build/merge-explore-propose`) gave one finding; it went to the owner.

| Finding | Route | Outcome |
| --- | --- | --- |
| F1: the no-push rule of a part-built refine stood in five places, and three made its condition the code commit of a closed slice, so a flaw after the first tests commit would still push before the result gate | Owner, then Test first | The owner answered: one home. The scenario of the run-autonomy delta now reads "the branch holds a tests commit or a code commit". Push and draft of `skills/owner-gate/SKILL.md` holds the rule once, for a change with a tests commit or a code commit on its branch; `skills/idea/SKILL.md`, `skills/grilling/AUTONOMY.md`, `docs/reference/idea.md` and `docs/reference/ship.md` point to it. |

Five tests that required the whole rule in the idea skill and in `AUTONOMY.md` were replaced by pointer tests, as the owner's answer asks. The session moved one pointer sentence of `docs/reference/ship.md` after the sentence it had split from its conclusion, and shortened the parenthesis of owner-gate, before the commit.

Leads added: the plan-gate review of a part-built refine would show the closed slices' code in its diff; a flaw handed back after a tests commit may leave uncommitted code in the tree.

Commits: `96ff8c1` test(owner-gate): give the no-push rule of a refine one home (`Tests-For: verify`); `ba52b84` fix(owner-gate): hold the no-push rule of a refine in one place.

The test lock found no change to a test file after `96ff8c1`. The full suite passed (1262 tests, 8 skips), the site tests passed in a venv (37 tests), and the check command and `check_page.py` passed. Questions to the owner: one.

### Answers

None.

## Fix round

The fifth verify run (`Base: build/merge-explore-propose`) gave one finding; it went to the owner, who answered Fix.

| Finding | Route | Outcome |
| --- | --- | --- |
| D1: `skills/grilling/SKILL.md` (No owner in the conversation) told a sub-agent to list every choice but the five owner kinds as an assumption, and a build writer drafts its hand-back in that form | Fix | The section names the design flaw that a build writer hands back, never as an assumption; the grilling row of `skills/CREDITS.md` says the same. |

Leads fixed in the same commit, with the owner's answer: `docs/reference/verify.md` says the fix round ticks a task box only when the code writer's report gives its place, and the Checks row of the code stage in `docs/reference/build.md` names the CLI check of the ticks.

The session wrote this round's fix itself, as in the third round: each edit was one clause that the owner's answer set, and the session read every changed line before the commit.

Commit: `fd19e56` fix(grilling): name the design flaw a build writer hands back.

The test lock found no change to a test file. The full suite passed (1262 tests, 8 skips), the site tests passed in a venv (37 tests), and the check command and `check_page.py` passed. Questions to the owner: one.

### Answers

None.

## Fix round

The sixth verify run (`Base: build/merge-explore-propose`) gave one finding; it went to the owner, who answered Fix, with three leads of the same kind and a sweep of the docs by the session.

| Finding | Route | Outcome |
| --- | --- | --- |
| D1: `skills/setup/CONFIG.md` said the check script prints at exit 0 only one line per key of a part that is off, and left out the warning that S1 added | Fix | The sentence names the reports and the `warning:` line per unused OpenSpec skill folder or link. |

Leads fixed in the same commit: the Done when line of `skills/owner-gate/SKILL.md` fits a part-built refine; step 10 of `skills/idea/WRITE.md` puts `Refine-Of` before the attribution line, so the attribution line stays last; Stage 3 of `docs/reference/build.md` names the design-flaw stop. The sweep searched the skills, the docs, `README.md`, `GLOSSARY.md` and `workflow.html` for each changed behaviour (`Refine-Of`, the draft at the plan gate, the ticks, the stops, the assumption rule, the generated skills, the first tests commit) and found one more loose sentence: the build screen of `workflow.html` now names the design-flaw stop.

The session wrote this round's fix itself, and read every changed line before the commit.

Commit: `82bf140` fix(setup): describe the warning of the check script at exit 0.

The test lock found no change to a test file. The full suite passed (1262 tests, 8 skips), the site tests passed in a venv, and the check command and `check_page.py` passed. Questions to the owner: one.

### Answers

None.

## Fix round

The seventh verify run (`Base: build/merge-explore-propose`) gave one finding; it went to the owner, who answered Fix, with an eighth verify whose docs check reads only the fix commits since the sixth verify, and said this is the last round.

| Finding | Route | Outcome |
| --- | --- | --- |
| D1: step 12 of `skills/idea/WRITE.md` reported that a draft pull request holds the change folder after the plan gate, which is false after a part-built refine | Fix | The sentence says the rewritten folder stays local until Ship, and points to Push and draft of owner-gate. |

The session wrote this round's fix itself, and read the changed line before the commit.

Lead for the flow, from rounds one to seven: the docs check of verify has no bound. Each fresh pass read the texts from a new angle and found the next sentence about the part-built refine (findings per pass: 5, 4, 3, 1, 1, 1, 1). A sweep of the docs per changed behaviour at the docs pass, or a docs check scoped to the commits since the last pass, would end the loop sooner. Other leads added: no step command shows the exit-0 warning of the check script to the owner; the seven skill names stand in four places; a refine of a fully built change with no design-flaw stop is not described; Stage 5 of `docs/reference/build.md` does not list the two new stops.

Commit: `771cf80` fix(idea): say where a part-built refine's plan commit stays.

The test lock found no change to a test file. The full suite passed (1262 tests, 8 skips) and the check command passed. Questions to the owner: one.

### Answers

None.
