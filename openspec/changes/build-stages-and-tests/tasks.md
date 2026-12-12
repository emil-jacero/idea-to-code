# Tasks

Load the `writing-for-agents` skill for each task that edits a file under `skills/`. Tests run with `python3 -m unittest`, and the tree check with `python3 -I -B maintainer/check_tree.py`; the whole suite takes 10 to 17 minutes, so run it in the background with a log. A sentence that carries a fixed phrase of `maintainer/check_tree.py` keeps it, or the phrase changes there in the same task. `workflow.html` stays under the 2500 words that `maintainer/check_page.py` allows. No text of the kit names a project of the owner. The runner and the ledger tool use the standard library and PyYAML only.

## 1. The runner runs a command of the config file and logs it

- [x] 1.1 Add `maintainer/test_runner.py` for the command-runner scenarios The check command passes, The test command fails, Extra words reach the command, A key that the config file does not name, A run in a run of the flow, A run outside a run of the flow, A run on a changed tree and A failed command is logged too. Each test builds a scratch git repo with a scratch `i2c.yaml` whose commands are small real commands that the test writes, and runs `runner.py` as a command
- [x] 1.2 Write `skills/slice-build/runner.py` with the command `run` for the keys `check`, `test`, `slice_check` and `test_check`, the log `commands.jsonl` with the keys of the interface sheet, the line `runner: <seconds>s` without `--run`, and the refusal with exit 125. Verify with the tests of 1.1
- [x] 1.3 In `skills/slice-build/SKILL.md`, step 8 of Before the first slice runs the test command and the check command through the runner with `--run` and the stage `Set-up`. Verify with the text tests and `maintainer/test_skill_links.py`

## 2. The config file at version 5

- [x] 2.1 Extend `maintainer/test_check_config.py` for the project-config scenarios A test list of a Python repo, A command given as one string, An unknown way to pass a test, A test list with no command, The property tool and the document, A file of today, One topic off, A switch with another value, A topic that does not exist and The keys are listed; extend `maintainer/test_migrate_config.py`, `maintainer/test_migrate_guide.py` and `maintainer/test_setup_version.py` for the config-migration scenarios A repo file of version 4, A workspace file of version 4, A file of version 4 with comments and line ends of its own, A second run, A file of version 4 before its migration, The section of version 5, The step to version 5, A file from before the version, A workspace file, A file of version 1, A trial run on a file of version 1, A file of version 2, A trial run on a file of version 2, A file of version 3, A workspace file of version 3 and A repo file in a workspace, and for the setup-command scenario A fresh repo. Add the example file of version 4 that the step test runs on
- [x] 2.2 In `skills/setup/check_config.py`, accept `repo.commands.test_scope` (a map of `command`, a list of text that is not empty, and `each`, `path` or `folder`), `repo.property_tool`, `repo.test_strategy` and `repo.program_design` with its four switches, list them in `--keys`, and raise `CURRENT_VERSION` to 5. Verify with the check tests of 2.1
- [x] 2.3 Add the step to version 5 to `skills/setup/migrate_config.py`, laid out as the step to version 4; write `version: 5` in `examples/i2c.yaml`, with the four keys shown as comments; add the record `maintainer/fixtures/setup-version/5/`; write `version: 5` in the lines of `skills/setup/SKILL.md` and `skills/setup/CONVERT.md` that name the version of a new file. Verify with the tests of 2.1
- [x] 2.4 Write the section `## Version 5` of `skills/setup/MIGRATE.md` with its six parts, and describe the four keys and the current version 5 in `skills/setup/CONFIG.md`. Verify with the tests of 2.1 and the tree check

## 3. The test list of a slice and its run

- [x] 3.1 Extend `maintainer/test_runner.py` for the command-runner scenarios The tests of the build so far, A test that the slice may affect, A test that the test writer adds, A test file that a later commit deleted, A slice with no block, A call that misses an option, A list of two tests, Each test as its folder, A repo with no test list, A file name with a semicolon, A file name with a command in it and A file name with a space, and for the project-config scenario Verify runs the test command
- [x] 3.2 Add the command `list` and the key `test_scope` to `skills/slice-build/runner.py`: the three sources of the list, the void tests commits of a refine as `CHECKS.md` names them, one argument per test with no shell, and the whole suite with `whole_suite: true` when the repo has no `repo.commands.test_scope`. Verify with the tests of 3.1

## 4. The six stages of Build, with Trouble as a branch

- [x] 4.1 Extend the text tests for the slice-build scenarios The text of the build names the six stages, The stage of each run of a command, The code commit of a slice, The briefs name the runner line, A repo with no test list and A build of three slices; the command-runner scenarios The commit skill runs the check command and The build runs the whole suite; and the workflow-docs scenarios Trouble after the stages, Trouble written as a stage fails check_tree.py, Each phase document holds its stages in order, The conditional stages name their condition and Only the conditional stages are dashed
- [x] 4.2 In `skills/slice-build/SKILL.md`, name the six stages and the parts (a) to (g); run the test list of the slice at (c), (e) and (g) through the runner, and the whole suite after the last slice and after the docs pass; move Trouble into `FAILURES.md` as the branch that any stage takes. Give both briefs of `BRIEFS.md` the runner line of the slice as the test command. Verify with the tests of 4.1
- [x] 4.3 Name the runner where `skills/build/SKILL.md`, `skills/commit/SKILL.md`, `skills/verify/SKILL.md`, `skills/slice-build/FIX-ROUND.md` and the Idea skill run a command of `repo.commands`. Verify with the tests of 4.1
- [x] 4.4 In `docs/reference/build.md`, write stage 5 as Whole suite and docs and move Trouble to a section after the stages; update `docs/reference/README.md`, `diagrams/build-stages.svg` with no dashed box, and the stage table and `ONLY_WHEN` of `maintainer/check_tree.py`. Verify with the tests of 4.1 and the tree check

## 5. The rules for a test

- [x] 5.1 Extend the text tests for the test-rules scenarios The brief of the test writer asks for both lines, A test of the empty file name, The brief names the edges, A repo with a property tool, A repo with no property tool, The session lists the tests to break, A test that fails under its break, A slice with no critical behaviour, A test that stays green under its break, The failures file names the case, A test with no scenario, Two tests with one Fails when line and The verify skill names both findings
- [x] 5.2 In `skills/slice-build/BRIEFS.md`, ask the test writer for the `Scenario:` and `Fails when:` lines, one row per test, the edges of a rule and a property test with `repo.property_tool`; give the code writer the listed tests and the break check with its copy outside the repo. In `SKILL.md`, list the tests of a critical behaviour for the brief; in `FAILURES.md`, add the test that stays green under its break. Verify with the tests of 5.1
- [x] 5.3 In `skills/verify/SKILL.md`, add the two findings on the `Scenario:` and `Fails when:` lines of the tests that the change adds. Verify with the tests of 5.1

## 6. Departures, binding answers and no library

- [x] 6.1 Extend the text tests for the slice-build scenarios An answer that the code cannot keep, The briefs say which decisions bind, A writer keeps the runner in another file, A report with no departure, A writer needs a library, The owner says yes and A library that the plan does not name
- [x] 6.2 In `skills/slice-build/BRIEFS.md`, say in both briefs that the owner's answers bind and that a choice of the agent is a default, add the report section `Departures`, and forbid a library that the Libraries section does not name. In `SKILL.md`, run `ledger.py replace` with `--phase build --by agent` for each departure and print `decisions.md` before the code commit; in `FAILURES.md`, add the library hand-back with the library check and its sheet. In `skills/verify/SKILL.md`, add the finding of a library that the plan does not name. Verify with the tests of 6.1

## 7. A failed whole suite finds its slice and adds a fix slice

- [x] 7.1 Extend `maintainer/test_runner.py` for the command-runner scenarios The second slice broke a test, No commit fails, The checkout is left as it was and Find in a repo with no test list; extend the text tests for the slice-build scenarios A test that S2 broke and Find names no commit
- [x] 7.2 Add the command `find` to `skills/slice-build/runner.py`, with a scratch checkout of each code commit that it removes after. In `skills/slice-build/FAILURES.md`, add the failed whole suite after the last slice: find, the fix slice with the failing tests in its Done when line, and the question to the owner when find names no commit. Verify with the tests of 7.1

## 8. The record of a build and the numbers of its report

- [x] 8.1 Extend `maintainer/test_runner.py` for the command-runner scenarios Two slices and three runs of the whole suite and A slice whose tests name no scenario; extend the text tests for the slice-build scenarios A build that stops at S3 and resumes, The record after a part, The numbers of a build, A test of the store that the slice may break, A slice with the field and A slice without the field
- [x] 8.2 Add the command `numbers` to `skills/slice-build/runner.py`. In `skills/slice-build/SKILL.md`, keep `build-record.md` in the run folder after each part and at each stop, read it on a resume, pass the tests that the test writer added with `--add`, and write `build-report.md` from the record and the numbers under `## Numbers`. Verify with the tests of 8.1

## 9. The test strategy document

- [x] 9.1 Extend `maintainer/test_ledger.py` for the ledger-tool scenarios A criterion of the project, A repo with no document, An unknown criterion, A mark is added, A mark of the owner, A mark on a ledger from before, A mark with a broken criterion, A mark with no behaviour, A mark by an unknown name and A mark of the project after its document changed; extend the text tests for the test-strategy scenarios The template holds the four sections, A criterion of the project, The candidates of the criteria, The text of setup holds the draft, A mixed repo, The owner approves, The owner declines, A repo that has a document, A seam row from the document, The text of the levels names the document, A repo with a document and A repo with no document; the idea-phase scenarios of A behaviour is critical by one of four criteria; and the workflow-docs scenario The stage names the document
- [x] 9.2 In `skills/ledger/ledger.py`, let `critical add` accept a criterion that the document of `repo.test_strategy` lists, write `criterion_from`, exit 1 with the accepted list for another name, and let `check` accept a criterion outside the four only with `criterion_from`. Verify with the ledger tests of 9.1
- [x] 9.3 Write the template `examples/test-strategy.md` with its four sections, the six columns, the two columns and the five candidates of a criterion. Verify with the tests of 9.1
- [x] 9.4 In `skills/setup/SKILL.md`, add the offer to draft the document: the kind of the repo, the worked examples that fit, the source file on each line, the path `docs/test-strategy.md`, the approval of the owner, and no draft when the document exists. In `skills/idea/LEVELS.md`, read the document at Architecture design for the seam map and the critical marks, and name the criteria of the project beside the four; in `skills/slice-build/BRIEFS.md`, give the test writer the path of the document. Verify with the tests of 9.1
- [x] 9.5 Remove the open note from the stage Slices and tests of `docs/reference/idea.md` and its rule from `maintainer/check_tree.py`, and name the document in the stage Architecture design. Verify with the tests of 9.1 and the tree check

## 10. The eight worked examples

- [x] 10.1 Extend the text tests for the test-strategy scenario Eight examples in the form of the template
- [x] 10.2 Write the eight files under `examples/test-strategy/` from the notes of the Evidence field of this slice and their `CHECK.md`: each line states only what a confirmed claim or a source of its note states, a cost with no source is written as not settled or left out, and the corrections of the checks hold (Click's CliRunner runs in the test's own interpreter, `cue vet` checks that values are concrete by default, no kind of a library is called common, the agent kit names `claude plugin eval`, migration tests check that migrations deploy and name no rollback test, and the visual regression row of the frontend app says only that it compares each screenshot with a stored one, while the accessibility row says that axe-core finds about 57% of accessibility issues and a person checks the rest). Verify with the tests of 10.1

## 11. The switches of the topics of Program design

- [ ] 11.1 Extend the text tests for the idea-phase scenarios The text names the four topics and their results, A topic that is off, A library new to the repo with libraries off and The text names the switches
- [ ] 11.2 In `skills/idea/LEVELS.md`, name the switch of each topic under `repo.program_design`, and say that a topic that is off is decided by the session alone, with its choices in the ledger and its result in the plan, except a point of the five kinds of decision of the owner, which still goes to the owner (a library new to the repo stays a question with its sheet). Remove the sentence that no key switches a topic. Verify with the tests of 11.1

## 12. The Idea phase keeps the test strategy document current

- [ ] 12.1 Extend the text tests for the test-strategy scenarios A change that adds a queue, Two gaps in one change and A repo with no document
- [ ] 12.2 In `skills/idea/LEVELS.md`, at Architecture design, ask one question per gap of the document, all in one message, and keep an accepted edit as a capture with the document as its target; in `skills/idea/WRITE.md`, write such a capture into the document in the plan commit. Verify with the tests of 12.1
