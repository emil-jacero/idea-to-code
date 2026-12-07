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
