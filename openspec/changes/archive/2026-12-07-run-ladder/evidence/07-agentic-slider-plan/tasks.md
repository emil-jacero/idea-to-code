# Tasks

The build of this change starts after the chief-of-staff change is merged and archived.

## 1. The agents block

- [ ] 1.1 Add tests to `maintainer/test_check_config.py` that run the check script as a command, for the scenarios A fresh clone, A block that the file does not know, No agents block, The project sets a default autonomy, A value that is no autonomy, One model and no autonomy, An unknown size and A repo from before the block
- [ ] 1.2 In `skills/setup/check_config.py`, accept the optional block `agents`: `agents.autonomy` as `step`, `gate` or `plan`, and `agents.models` with only the keys `small`, `medium` and `large`, each a text; name the key in each finding. Verify with the tests of 1.1
- [ ] 1.3 Add the `agents` block to `skills/setup/CONFIG.md` (the six blocks, each key, its value and the skill that reads it) and to `examples/i2c.yaml` with its defaults. Verify that the check script passes on the example file and that `python3 -m unittest` passes

## 2. The autonomy of a run in the ledger tool

- [ ] 2.1 Add tests to `maintainer/test_ledger.py` that run the ledger tool as a command on a temporary run folder and a temporary repo, for the scenarios No value anywhere, The default of the project, Both places hold a value, A value that is none of the three and The value is changed
- [ ] 2.2 In `skills/ledger/ledger.py`, add the command that writes the autonomy of a run into its run file, under the key `autonomy` before `events`, and the command that prints the autonomy that holds and its place: the run file, then `agents.autonomy` of the `i2c.yaml` at the root of the checkout, then `step`. Verify with the tests of 2.1
- [ ] 2.3 Name both commands in `skills/ledger/SKILL.md`, with one example line each, and name the key `autonomy` in the form of the run file in `skills/grilling/RUN.md`. Verify that the test of the example lines of the ledger skill passes

## 3. The rule of the autonomy

- [ ] 3.1 Add `maintainer/test_autonomy_rule.py`: text tests that find, in `skills/grilling/AUTONOMY.md`, the rule of each of the scenarios Explore ends at step, Explore ends at gate, Verify passes at gate, The plan gate ends at plan, Verify passes at plan, The owner names a value at the start, A later session of the same run, The owner changes the value in a run, A writer hands back a new dependency at plan, A criterion of the result gate holds at plan, The merge rule says that the owner merges, A run with no stop at plan, Progress with no message and A session with no Inbox; that find one line that names `AUTONOMY.md` in each of the four step command skills; and that find the question on the autonomy in the setup skill for the scenario The owner takes the default
- [ ] 3.2 Write `skills/grilling/AUTONOMY.md`: the three values and what the session starts at each; the print command of the ledger tool at the start of each step command, and the value and its place in the first answer; the owner's word that sets or changes the value, written with the ledger tool; what stays with the owner at every value; the end of `plan` at the open pull request; and when a session that goes on by itself writes to the owner, in the Inbox thread of the run or in the chat. Name each tool for both harnesses. Verify with the tests of 3.1
- [ ] 3.3 In `skills/explore/SKILL.md`, `skills/propose/SKILL.md`, `skills/build/SKILL.md` and `skills/verify/SKILL.md`, end the last step with one line that points at `AUTONOMY.md`, and remove every other sentence that says who starts the next step. Verify with the tests of 3.1
- [ ] 3.4 In `skills/setup/SKILL.md`, add the question on the default autonomy, with `step` as the recommended option, and say that setup asks no model. Verify with the tests of 3.1
- [ ] 3.5 In `docs/reference/README.md` and `docs/reference/setup.md`, name the autonomy, its three values and its two places, with a link to `AUTONOMY.md`. Verify that the tree check and `python3 -m unittest` pass

## 4. The plan gate and the worker

- [ ] 4.1 Add text tests, in `maintainer/test_autonomy_rule.py` and in the test file of the worker skill, for the scenarios A plain change at plan, The same change at gate, The plan gate is off, Explore ends in a worker at gate, Explore ends in a worker at step and The owner names plan to the chief of staff
- [ ] 4.2 In `skills/owner-gate/SKILL.md`, add the rule of the plan gate at `plan`: a gate that is on shows the plan also when none of its criteria holds, its record names `autonomy` as the source, and a gate that is off stays off. Verify with the tests of 4.1
- [ ] 4.3 In `skills/worker/SKILL.md`, replace the go-on rule by one line that names `AUTONOMY.md`. In `skills/chief-of-staff/SKILL.md`, say that an autonomy that the owner named reaches the worker in the owner's words. Verify with the tests of 4.1, and that the tree check passes

## 5. Verify in a fresh sub-agent

- [ ] 5.1 Add `maintainer/test_verify_clean_context.py`: text tests for the scenarios The build ends at gate, Verify in a session that did not build, Verify finds a fault, Verify passes and The build ends at step, and a test that the tree check holds both sentences of the build on verify
- [ ] 5.2 In `skills/grilling/AUTONOMY.md` and `skills/verify/SKILL.md`, write how the session that built starts verify: one fresh sub-agent with a brief that names the change, the working branch and the verify command and nothing of the build; the report shown word for word; the fix round and the result gate with the session; a new sub-agent for the second pass. Verify with the tests of 5.1
- [ ] 5.3 In `skills/slice-build/SKILL.md`, After the last slice, keep the sentence for `step` and add the one for a session that goes on by itself, and update the locked sentence in `maintainer/check_tree.py`. Verify with the tests of 5.1 and that the tree check passes
- [ ] 5.4 In `README.md`, `docs/reference/build.md` and `docs/reference/verify.md`, say how verify keeps a clean context at each value. Verify that the tree check and `python3 -m unittest` pass

## 6. Sizes and models

- [ ] 6.1 Add `maintainer/test_models_table.py`: text tests for the scenarios The writers of a slice, A research run, A size in each skill that starts a sub-agent, No model in the config, The project changes one size, A build in agy and No model for a size
- [ ] 6.2 Write `skills/grilling/MODELS.md`: the table of each role with its size and of each size with its model in Claude Code, how a value of `agents.models` replaces a default, how the session names the model on the sub-agent call in Claude Code, and the one sentence on `agy`. Verify with the tests of 6.1
- [ ] 6.3 Name the size of each sub-agent, with a link to `MODELS.md` and no model, in `skills/slice-build/SKILL.md` and its `BRIEFS.md` and `FIX-ROUND.md`, `skills/code-review/SKILL.md`, `skills/research/SKILL.md`, `skills/prototype/SKILL.md` and the brief of the sub-agent that runs verify. Verify with the tests of 6.1 and that the tree check passes
- [ ] 6.4 In `docs/reference/README.md` and `docs/reference/optional-parts.md`, name the three sizes with a link to `MODELS.md`. Verify that the tree check and `python3 -m unittest` pass

## 7. The docs pass

- [ ] 7.1 Add `maintainer/test_docs_pass.py`: text tests for the scenarios A change that alters documented behaviour, No doc is touched by the change, A doc that the plan forgot, A docs test fails after the docs pass, The failure stays, A doc still names a removed flag and The docs are true
- [ ] 7.2 In `skills/slice-build/SKILL.md`, After the last slice, and in `skills/slice-build/BRIEFS.md`, add the docs pass: the brief of the docs writer, what a doc is, no change to code or to a test file, the one docs commit before the build report, the run of the test command and the check command after it, the one retry and the question to the owner, and the line of the build report. Verify with the tests of 7.1
- [ ] 7.3 In `skills/verify/SKILL.md`, add the docs check to the fixed checks of verify and to the report, under a source of its own. Verify with the tests of 7.1
- [ ] 7.4 In `docs/reference/build.md`, `docs/reference/verify.md` and the list of stages in `docs/reference/README.md`, name the docs pass and the docs check. Verify that the tree check and `python3 -m unittest` pass
- [ ] 7.5 At verify, by hand: run The live check of `design.md` once, and write its result into the verify report
