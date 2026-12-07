# Build report: run-ladder

Base: main

## Slices and commits

| Slice | Tests commits | Code commit |
| --- | --- | --- |
| S1 The config keys | e7b52c9 `test(setup): cover the plannotator switch and the agents block`; af4cf27 `test(setup): name the new keys in the config doc and chief tests` (correction) | 0614277 `feat(setup)!: add the plannotator switch and the agents block` |
| S2 Setup asks and mends | d872e14 `test(setup): cover the autonomy question and the mend of old keys` | 90d1e29 `feat(setup): ask the autonomy and mend the old keys` |
| S3 The inbox skill | a627b05 `test(inbox): cover the rules of the inbox skill and its pointers` | 97f1c6e `feat(inbox): add the inbox skill that holds every rule of Plannotator` |
| S4 The owner gates in the Inbox | 9dae597 `test(owner-gate): cover the guided reviews of both gates in the Inbox` | a1081fb `feat(owner-gate)!: show both gates as guided reviews in the Inbox` |
| S5 The question round in the ledger tool | 000cbd6 `test(ledger): cover the question cards, the place and the saved thread`; 4a334a0 `test(ledger): give the scratch Inbox ask its background, pros and cons` (correction) | 7db74b3 `feat(ledger)!: build the question cards, place them and save the thread` |
| S6 The autonomy of a run in the ledger tool | 5209089 `test(ledger): cover autonomy set and autonomy show` | 78fbe6b `feat(ledger): write and show the autonomy of a run` |
| S7 The rule of the autonomy | 761ec41 `test(autonomy): cover the rule of the autonomy and the step command lines` | 0157f9b `feat(autonomy): add the rule of the autonomy and point each step command at it` |
| S8 The chief of staff and the worker | 757db40 `test(chief-of-staff): cover the autonomy of the chief of staff and the worker` | 7af2bd3 `feat(chief-of-staff)!: read agents.autonomy and run each worker at run` |
| S9 Verify in a fresh sub-agent | a4054f1 `test(verify): cover verify in a fresh sub-agent at each value` | db18655 `feat(verify): start verify in a fresh sub-agent wherever a session goes on by itself` |
| S10 Sizes and models | 9737a2b `test(models): cover the sizes of the sub-agents and their models` | 0a7c727 `feat(models): give each sub-agent a size and one table of models` |
| S11 The docs pass | a5f97ab `test(build): cover the docs pass of the build and the docs check of verify` | 600a863 `feat(build): end the build with a docs pass and check the docs in verify` |

The first commit (e7b52c9) carries the change folder, `GLOSSARY.md`, `docs/decisions.md` and the `decision_home` line of `i2c.yaml`, as the owner answered before the first slice.

Docs pass: 37e9bc3 `docs: correct the chief of staff in agy and the verify caption of the walkthrough`. It corrected `docs/reference/optional-parts.md` (in `agy`, `chief` acts as `run`) and the verify caption of `workflow.html` (no worker exception). After it, the test command (835 tests, OK, 7 skipped) and the check command passed.

Task 11.5 stays open: it is the live check of `design.md`, done by hand at verify.

## Stops of the build

- **Checkpoint after S6.** The first build agent stopped after the code commit of S6, because its own context neared its limit. This run resumed at S7 (a). The record of S1 to S6 below comes from that agent's report.
- **Stop inside S7 (b).** A second build agent was made to hand back before its S7 test writer reported. The session took over the orchestration, started a fresh S7 test writer with the files the earlier one left in the tree, and built S7 to S11 itself, one writer at a time.
- **One question before the first slice:** do the first commit carry `GLOSSARY.md`, `docs/decisions.md` and the `i2c.yaml` line? The owner answered yes.

## Disputed tests

- S1: `test_config_doc` still asked for `parts.review_tool`, and `test_chief_of_staff_skill` still asked for `parts.chief_of_staff`. Ruled by the spec; corrected in af4cf27.
- S5: `TestRealScratchInbox` called `ask` with no background. Ruled by the spec; corrected in 4a334a0. It now passes as a guard.

## Failed checks

- S8, red check, round 1: `test_no_skill_file_names_the_removed_switch` was red for a wrong reason in three subtests (`skills/setup/check_config.py`, `CONFIG.md`, `SKILL.md`), because the spec requires the check script to refuse and setup to mend the old key by name. Repeat round: the test skips `skills/setup/`. The red check then passed.
- No test-lock check, test command or check command failed at a code commit.

## Guard tests

- S2: Setup runs a second time.
- S3: the step commands make no Inbox tool call.
- S4: Approve maps to `approve`; the tree check passes; the setup mend still names the old key.
- S5: An entry from before the fields; A sent pick.
- S7: no sentence of a step skill names a value except the line for `AUTONOMY.md`.
- S8: The chief of staff skill is loaded in agy (two tests); The rest of the plugin in agy (three tests).
- S9: the worker skill holds no rule that runs verify in its own session; the build names the verify command for a fresh session (the sentence for `step`).
- S10: no skill text that starts a sub-agent names a model.
- S11: the reference docs add no stage.

## Assumptions of the writers

- S1 to S6 (from the first build agent): writers got the scenario names and their spec files rather than the full text; the test-writer brief also updates stale existing tests in the same round; the wording of the old-key findings; "acts as run"; `cards` skips entries already sent to the Inbox; a thread file is saved only under a safe id; `autonomy show` ignores a value it does not know.
- S7: the rule sentences of `AUTONOMY.md` follow the key patterns in the docstring of `maintainer/test_autonomy_rule.py`; the one line that names `AUTONOMY.md` sits at or after the last numbered step of each step skill, and gives the next command there (check 10 of the tree check requires it); verify's line says "what follows verify"; the reference docs were trimmed by 81 words to stay under the word cap.
- S8: the run-at-`run` rule of a worker is one sentence in the worker skill; the owner's words go into the brief in one sentence of the chief of staff skill; the agy case is a clause on the Harness line; `README.md` keeps naming the old key where it says that setup mends it.
- S9: the brief rule stands in both `AUTONOMY.md` and the verify skill; the sub-agent that runs verify stops after step 7, because the session owns the fix round and the result gate; the verify skill says "a session that built and goes on by itself" in place of a value; a new locked sentence `NEXT-VERIFY-AUTO` in `maintainer/check_tree.py`.
- S10: the scenario "No model for a size" (in the project-config spec) is covered by the `MODELS.md` sentence that a size with no key runs on the default model, and by the test that a value replaces the default of that size only; size sentences sit where each skill starts its sub-agent; relative links to `MODELS.md`.
- S11: the docs writer brief is a third brief, with the rules for both writers appended; a second docs pass gets the failure as an input line; the docs check runs in every repo.
- Docs pass: one caption of `workflow.html` changed, although the plan says it keeps showing a run at `step`; research notes and archived changes left as they are.

## Points for verify

- S3 narrowed check 7 of `maintainer/check_tree.py` so that "main checkout" is allowed under `skills/`.
- Some S5 tests run the real Plannotator against a scratch Inbox in a temporary home, through an undocumented reply endpoint, and check that the owner's Plannotator data folder is untouched.
- In the S5 red check, two tests failed with a `KeyError` on the missing new field; counted as red for the right reason.
- The reference docs stand a few words under their word cap.

## Bugs, fix slices, leads

None.

## Base and checkout failures

None. Before S1 the test command (586 tests) and the check command passed.

Project rules: defaults, AGENTS.md ## Text rules
Check command: python3 -I -B maintainer/check_tree.py, passed at each code commit and at the docs commit

## Fix round

Round after the first verify pass of 2026-12-07, in a fresh session. Verify rules: openspec/verify.md. Base: main. The first pass held 16 findings. The test command (835 tests), the check command and the test lock passed in that pass.

### Findings

1. Docs check: `skills/CREDITS.md` still named the worker session as the one exception that starts verify. Route: Fix. Fixed in ee774e1.
2. Docs check: five doc sentences said that the grill asks one question per message (`README.md`, twice; `docs/reference/README.md`; `docs/reference/explore.md`; `workflow.html`). With Plannotator on, a round goes in one Inbox message. Route: Fix. Fixed in ee774e1, with three more sentences of `workflow.html` that said "one question at a time".
3. Code review, `AGENTS.md` Text rules, Mentions: the pasted help text `evidence/05-inbox-research/inbox-help-0.29.21.txt` held an at sign before a word on eleven lines. Route: Fix. Fixed in ee774e1.
4. to 10. Code review, Past commit: seven titles are not under 72 characters (db18655, 37e9bc3, 0157f9b, 757db40, a5f97ab, 761ec41, 600a863), and 37e9bc3 has no scope. Route: Past commit. The owner answered Keep it as it is for each. The records are under Answers.
11. and 16. Unasked work, and the requirement At run the owner sees the plan: step 2 of Apply a gate in `skills/owner-gate/SKILL.md` gave the result gate no outcome at `run` when none of its criteria holds. Route: Test first. Fixed in ee774e1: the result gate has the outcome `passed` at every value of the autonomy.
12. OpenSpec comparison, critical: task 11.5 was open. Route: Fix. The live check ran once in this round, and its result is below. The box is ticked in e664c41.
13. OpenSpec comparison, warning: `skills/owner-gate/SKILL.md` said that the session with no Inbox tool sends the guide of the result gate. Route: Test first. Fixed in ee774e1: the sub-agent with no Inbox tool hands the guide and the patch to the session.
14. OpenSpec comparison, warning, scenario A skill that asks the owner: `skills/worker/SKILL.md` held a rule on the Inbox tool. Route: Test first. Fixed in ee774e1: the rule stands in `skills/inbox/SKILL.md`, The tool.
15. OpenSpec comparison, warning, requirement A round goes in one message: `skills/slice-build/FIX-ROUND.md` and `skills/slice-build/CHECKS.md` asked the questions on several commits one after the other, with no word on Plannotator. Route: Test first. Fixed in ee774e1: with Plannotator on they go in one Inbox message, and one after the other is the form of the chat.

### Commits

- d3496ad test(skills): cover the owner gate, worker and fix round findings (`Tests-For: verify`)
- ee774e1 fix(skills): correct the gate and fix round rules and stale docs
- e664c41 chore(openspec): tick the live check task of run-ladder

Red check by hand: the eight new or corrected tests (ten with their subtests) failed on an assertion of their finding, and the 103 other tests of the three files passed. Test lock against d3496ad: no test file differs. Full tests after the fix: 842 OK, 7 skipped.

### Stops and questions of the round

- The test writer drafted its tests and could not write them: the permission check of auto mode in Claude Code gave no verdict for its file edits. The owner answered: the session applies the drafted tests as they are. The session's own edits got the same refusal at times. The tests in d3496ad are the test writer's text, word for word.
- One message with eight questions: who plays the owner in the live check, and one question per past commit. The owner answered: the owner drives the live check, and each of the seven commits stays.
- One question after the live check: what Plannotator offered at the plan gate with a line comment written. The owner answered: an approval with the comment was there, and the owner chose Send feedback. The owner added that the owner did not look closely.

### The live check (task 11.5)

Run once on 2026-12-07, from 18:52 to 19:10 UTC, with Claude Code 2.1.337 and Plannotator 0.29.21, in a throwaway repo named `ladder-live`: a one-file program `greet.py`, its test, a README, both gates on and `parts.plannotator: on`. The skills came from this branch at ee774e1, through the plugin folder flag of Claude Code. The owner started the session and played the owner in the Inbox. The verify session read the results from the thread, the Board, the run folder, the repo and the transcript of the live session.

1. Done: the repo was set up by hand, and the check script passed on it.
2. Done by the owner: a new thread to the session that asked for a flag `--shout`, which made two sentences of the README false.
3. As expected. The first reply named `run`, from the run file, because the owner started the run as a new Inbox thread. The run file holds `run` with the source `thread`. The thread got the name `ladder-live/add-shout-flag`, and the Board one card `add-shout-flag`, linked to the thread. The reply named the file that the switch came from.
4. Not as written, with no fault found. The session started at propose and ran no explore, so it asked one question, on the test seam, in one message. A round of several questions in one message is not shown. The block held plain labels with no letter, a `Pros:` and a `Cons:` line under each, and `Recommended:`, `Why:`, `Stakes:` and `Stopped:` lines. The session ran `cards`, `place` and `pull`, the ledger settled the entry, and the run folder holds the saved thread. The card stood in In review with a "You:" line while the question waited.
5. Partly as expected. The plan gate was a guided review of the change folder with a verdict, and the card stood in In review with a "You:" line that named the plan gate. The owner's one line comment came back as a request for changes, and not as an approval with a comment. The comment named no change, so the session changed nothing, sent no second review and asked one question; the owner approved the plan as it is. The record holds `reviewed`, the source `criteria`, the result `approve` and the comment. Not shown: the verdict Approve with line comments.
6. As expected. The build started with no further word. The test writer ran on Opus, and the code writer on Sonnet. The thread got one message when the one slice closed.
7. Not shown. The branch holds no docs commit: the plan held a task for the README, the code commit corrected it, and the docs writer, on Sonnet, found no doc left to correct. The build report says that no doc changed.
8. As expected. The session started one sub-agent for verify, on Opus, and showed its report, which lists the docs check with no finding. A fresh sub-agent, on Sonnet, wrote the guide of the result gate and sent it through the command line of Plannotator.
9. As expected. The result gate was shown by the criterion `open-finding`, for three leads, and the owner approved. The session recorded the gate, archived the change on the branch, pushed nothing, opened no pull request and merged nothing. The repo, its run folder, its thread and its card are removed after this report.

### Answers

- Answer: past | db18655f00dd55fe3745d1b12f0c57b8131c6717 | keep | title of 84 characters, not under 72 | 2026-12-07T18:22Z
- Answer: past | 37e9bc3e9a3242485413115826a2e39338098cee | keep | title of 81 characters, not under 72, and no scope | 2026-12-07T18:22Z
- Answer: past | 0157f9be5b004d6f9be4bc70ffa5df38f3a8a232 | keep | title of 78 characters, not under 72 | 2026-12-07T18:22Z
- Answer: past | 757db40ef7c23c1227876f672c983da3c73b8471 | keep | title of 77 characters, not under 72 | 2026-12-07T18:22Z
- Answer: past | a5f97abe3d0067af0dc379db5bf840d4d675c3b4 | keep | title of 74 characters, not under 72 | 2026-12-07T18:22Z
- Answer: past | 761ec4107359cf149bab424b82a48dc870d6139d | keep | title of 73 characters, not under 72 | 2026-12-07T18:22Z
- Answer: past | 600a863d31a1acd14fbf4484cc904609d698386c | keep | title of 72 characters, not under 72 | 2026-12-07T18:22Z

### Leads

- The verify command stops on an open task, and the plan of this change put task 11.5 on verify. This verify went on, as the verify of chief-of-staff did. A later change can move a live check out of `tasks.md`, or let the verify command pass a task that verify itself does.
- Nothing says at which step a run starts that the owner starts as a new Inbox thread with a plain request. The live session chose propose, and its plan then held four assumptions.
- The verdict Approve with line comments is not shown live. Plannotator's guide names Approve and Send feedback; the owner says that an approval can carry a comment, and did not look closely.
- Nothing says what the session does when a Send feedback names no change. The live session asked one question in place of a second review.
- The live check showed no docs commit and no round of several questions.
- Seven titles of 72 or more characters passed the commit skill in the build.
- The branch is two commits behind main, which holds the archive of decision-log-tool. A trial merge is clean.
- `pull` reads a question with no `state` field as not sent and says nothing.
- Smells of the code review: `sentences` and `has_sentence` are copied into five new test files; `skills/verify/SKILL.md` repeats the rules of Verify after a build in `AUTONOMY.md`; the autonomy values are defined in `ledger.py` and in `check_config.py`; `cmd_autonomy_set` repeats the shape of `cmd_rename`.
- `skills/setup/CONFIG.md` names the owner gate and the grilling skill as the readers of the switch of Plannotator, and not the inbox skill.
- `docs/reference/verify.md` lacks a full stop in the sentence on the code review, and `docs/reference/build.md` says that the docs pass always makes a commit.
- `maintainer/check_tree.py` holds a comment that still describes `parts.review_tool`, and the change folder holds an empty `.ledger.lock`.

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules; defaults for rules.commit
Check command: python3 -I -B maintainer/check_tree.py, passed (17 checks, 0 failed)
