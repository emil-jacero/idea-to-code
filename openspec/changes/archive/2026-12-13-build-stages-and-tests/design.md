# Design

## Context

Today a build runs in six stages, and Trouble stands fifth although it starts from five different steps. Every slice runs the repo's full test command at its code commit, and in this repo the whole suite takes 10 to 17 minutes. No command of `i2c.yaml` runs through a wrapper, and nothing times a command. The test writer reports one row per scenario, and a test says nothing of what it proves or what makes it fail. The break check runs only for guard tests. Both writer briefs name `decisions.md`, but nothing says which of its decisions bind. A new dependency makes a writer hand back as one of the five owner kinds, with no check of the library. The docs writer reads the whole diff. The config file is at version 4 since the workspace change.

The kit has no test strategy document, no template for one, and no place for a project's own criteria of a critical behaviour: the reference of the Idea phase holds an open note that says so. The four topics of Program design have no switch.

Facts settled by side steps, each with its check:

- **A test strategy and its sources.** A test strategy is a policy of the kinds of test, the stand-ins and the risks; the sources that the template rests on are the Practical Test Pyramid (by Ham Vocke, on martinfowler.com) for what each kind catches, misses and costs, Software Engineering at Google for the order of stand-ins, and ISO/IEC 25010:2023 for the candidates safety and availability. See `evidence/01-test-strategy-templates/`.
- **Eight kinds of repo.** One note per kind gives its kinds of test, stand-ins, what stays untested and the criteria that fit it: `evidence/02-` to `evidence/09-`. Each note has a `CHECK.md` beside it, and the claims that the check did not confirm went through a second pass: migration tests of a web service (`evidence/11-web-service-second-pass/`), the queries by roles and text and the share of accessibility issues that axe-core finds (`evidence/10-frontend-app-second-pass/`), and the evals of an agent kit, where `claude plugin eval` now runs eval cases of a plugin (`evidence/12-agent-kit-second-pass/`).
- **What the checks corrected.** Click's CliRunner runs a command in the test's own interpreter, not as a built binary. Running against the warehouse is only the default of dbt unit tests. `cue vet` checks that values are concrete by default. No source says that a library "commonly" has a given kind of test: the library example names its kinds without that word. No source states a rollback test of migrations.

## Goals / Non-Goals

**Goals:**

- A slice runs only its test list, and the whole suite runs three times in a build.
- Each command of `i2c.yaml` runs through one runner that logs its time.
- Each test says what it proves and what makes it fail, and a test of a critical behaviour is seen to fail once.
- The owner's answers bind the writers, and each departure from a choice of the agent stands in the ledger.
- The build adds no library that the plan does not name.
- A repo keeps a test strategy document that setup drafts and the Idea phase keeps current.

**Non-Goals:**

- The docs system: the table of text files, the style guide and the docs stage with its readers. The docs pass of the build stays as it is, inside the stage Whole suite and docs.
- The keys for coverage and planted bugs, which only verify reads.
- The kit's own test strategy document, which a run of setup writes after the release.
- A form of the test list for a runner that takes its tests as one filter: such a repo runs the whole suite at each slice.

## Decisions

The decisions of this change, with their reasons and what was not chosen, are in `decisions.md`.

## Risks / Trade-offs

- **A test list can miss a test.** A slice may break a test that no tests commit and no `May affect` line names. The whole suite after the last slice catches it, `runner.py find` names the slice, and the build adds a fix slice. The report counts each such miss.
- **A session can run a command by hand.** Nothing stops it, and the run leaves no line in the log. The report then shows a missing number, and verify reads the report.
- **The record lives outside the repo.** A build stopped on one machine and resumed on another loses its record, and the report of the resume lacks those items.
- **A writer that needs a library stops the build.** At the autonomy `run`, each hand-back waits for the owner.
- **The worked examples rest on notes that a model summarised from web pages.** Each claim that an example states was checked against its source; a cost that no source states is written as not settled, or left out.

## Seam map

Settled at Architecture design.

| Part | Its tests go through | Catches | Misses | Outside systems |
| --- | --- | --- | --- | --- |
| The command runner | the command line of `skills/slice-build/runner.py`, run on a scratch git repo with a scratch `i2c.yaml` and a scratch run folder | the exit code that it passes on, the line of the log, each argument of the built command, the test list of a slice, the slice that it names after a failed suite, and the numbers of the report | the time of a real suite, and the shell of another machine | git, real, on the scratch repo; the commands of the repo, small real commands that the test writes |
| The config check | the command line of `skills/setup/check_config.py`, run on a scratch root | each finding on a new key, the switches of the topics, and the line of news for a file of version 4 | whether a skill reads the key | none |
| The migration step to version 5 | the command line of `skills/setup/migrate_config.py`, run on a scratch file of version 4 | the written file, byte for byte, and a second run that changes nothing | a form of the file that no test holds | the file system, real, in a temporary folder |
| The version record | the record of version 5 under `maintainer/fixtures/setup-version/`, read by the test of the version | a key or a copied file that setup writes, changed with no new version | whether the migration guide says the right thing | none |
| A criterion of the project in the ledger tool | the command line of `skills/ledger/ledger.py critical add` and `check`, run on a scratch run folder beside a scratch repo with `i2c.yaml` and a test strategy document | a mark by a criterion of the document is accepted, a name in neither list is refused, and `check` passes on a mark that names its document | whether the session picks the right criterion | none |
| The text of the skills | each skill file and each example file, read by a test of the kit | a rule that is missing, or that stands in the wrong file | whether a session follows the rule | none |
| The stages in the reference of the build | `maintainer/check_tree.py`, run on a copy of the repo with one planted fault | a reference document that breaks the stage table, such as Trouble written as a stage | whether a sentence of the document is true | none |
| A session runs each command through the runner and follows the stages | Not proven by a test | A session that runs a command by hand leaves no line in the log, so the report shows a missing number, and verify reads the report | | |
| Setup's draft of the test strategy document | Not proven by a test | The draft is a reading of a repo by a session; the owner's approval in setup catches a wrong line, and each line names the file it comes from. The template that setup drafts from is a file of the kit, read by a text test | | |

## Interface sheet

Settled at Program design.

### The command runner

- Command: `python3 <folder of the slice-build skill>/runner.py <command> ...`, run from anywhere inside the repo; `--root <folder>` names another root.
- `run <key> [--run <run folder>] [--stage <stage>] [--slice <S>] [--part <a-g>] [-- <word>...]`: `<key>` is `check`, `test`, `slice_check`, `test_check` or `test_scope`. The first four run `repo.commands.<key>` through the shell as written; each word after `--` is added as one quoted argument.
- `run test_scope --change <change> --slice <S> --base <branch> [--add <path>]...`, or `run test_scope --tests <path>...`: runs `repo.commands.test_scope.command` with no shell, one argument per test (`each: path`, the default) or per folder (`each: folder`). With no `repo.commands.test_scope`, it runs `repo.commands.test`, and the line of the log holds `"whole_suite": true`.
- `list --change <change> --slice <S> --base <branch> [--add <path>]...`: prints one line per test, `<path>  <source>`, where the source is `tests commit`, `may affect` or `added`; sorted, each path once.
- `find --base <branch> --test <path>... [--run <run folder>]`: prints the commit, its title and the slice of the nearest tests commit before it.
- `numbers --run <run folder> --base <branch>`: prints two Markdown tables, `| Slice | Scenarios | Tests | Seconds of its test list |` and `| Stage | Seconds of the whole suite |`.
- The log: `<run folder>/commands.jsonl`, one JSON object per line with the keys `at`, `key`, `command`, `stage`, `slice`, `part`, `commit`, `exit`, `seconds`, `tests` and `whole_suite`. `commit` is the short hash of `HEAD`, with `-dirty` when the tree differs.
- The stages, as `--stage` takes them: `Intake`, `Set-up`, `Tests first`, `Code`, `Whole suite and docs`, `Report and hand-off`.
- Exit codes: the exit code of the command for `run`; for `find`, 0 with a commit found and 1 with none; for `list` and `numbers`, 0. 125 is the runner's own refusal, with one line on stderr that starts with `runner:`, and nothing runs: a key that `i2c.yaml` does not name, a slice with no block in the design, a missing option, a `find` in a repo with no `repo.commands.test_scope`.
- Order: `find` and `numbers` read git and the log as they are; `find` runs each commit in a scratch checkout that it removes, and leaves the working tree as it was.
- It hides: how it reads git, the void tests commits of a refine, the shell and the quoting, and the scratch checkouts.

### The config check

- Keys, each optional: `repo.commands.test_scope.command`, a list of text, not empty, required when `repo.commands.test_scope` is present; `repo.commands.test_scope.each`, `path` or `folder`; `repo.property_tool`, text; `repo.test_strategy`, a path; `repo.program_design.interfaces`, `repo.program_design.libraries`, `repo.program_design.errors` and `repo.program_design.layout_and_names`, each a switch.
- Results: exit 0 on a valid file, with a line of news for a file of version 1 to 4; exit 1 with one finding per key that names the key and the kind that it accepts.
- `--keys` lists each new key with its kind and `not required`.
- It hides: how the file is parsed.

### The migration step to version 5

- Command: `python3 <folder of the setup skill>/migrate_config.py --root <folder> [--dry-run]`.
- On a file of version 4: exit 0, and the file differs only in the digit of the line of the version. On a file of version 5: exit 0 with the line that the file is current, and no byte changed.
- It needs no `--set` value for this step.

### The version record

- Files: `maintainer/fixtures/setup-version/5/keys.txt`, each key that `check_config.py --keys` prints, and `maintainer/fixtures/setup-version/5/hashes.txt`, the hash of each example file that setup copies into a repo. The template and the worked examples of the test strategy are drafted from, not copied, so they have no hash.
- The current version stands in four places: `CURRENT_VERSION` of the check script, the last step of the migration program, the section `## Version 5` of `skills/setup/MIGRATE.md`, and `version: 5` in `examples/i2c.yaml`.

### A criterion of the project in the ledger tool

- Command: `python3 <folder of the ledger skill>/ledger.py critical add --run <folder> --behaviour <text> --criterion <name> --why <text> [--by owner]`, run inside the repo.
- `--criterion` takes `money`, `lost-data`, `security`, `public-contract`, or a name listed as `- <name>: ...` under `## Criteria of a critical behaviour` of the document that `repo.test_strategy` names.
- Results: exit 0 and one record; the record of a criterion of the project holds `criterion_from: <path of the document>`. Exit 1 with the list of the criteria that it accepts, and no write, for any other name, an empty behaviour, an empty why or a doubled mark.
- `check` accepts a criterion outside the four only with `criterion_from`, and reads no document.

### The text of the skills

- The stages: the six names of the interface sheet of the command runner, in `skills/slice-build/SKILL.md`, `skills/build/SKILL.md` and `docs/reference/build.md`. The steps (a) to (g) of a slice are its parts. Trouble is a section `## Trouble` of `skills/slice-build/FAILURES.md` and of `build.md`.
- A test: the two lines `Scenario: <the name of the scenario in the spec>` and `Fails when: <the wrong behaviour>`, in a comment or the docstring, before the first statement; the test writer's report has one row per test.
- The test writer brief: the runner line of the slice as its test command, the test strategy document where `repo.test_strategy` names one, the rule of the edges, the property tool where `repo.property_tool` names one, and the tests it adds to the list under `Added to the test list`.
- The code writer brief: the runner line of the slice as its test command, the tests for the break check, the copy outside the repo, the rule that the owner's answers bind, the section `Departures`, and no library outside the Libraries section.
- The record: `build-record.md` in the run folder, under the headings of the build report; the report `build-report.md` gains `## Numbers`.
- Verify: two findings, a test with no `Scenario:` line and two tests with the same `Fails when:` line, and a library that the change adds and the plan does not name.
- The test strategy document: the template `examples/test-strategy.md` with `## Kinds of test`, `## Outside systems`, `## Not tested` and `## Criteria of a critical behaviour`; the examples `examples/test-strategy/<kind>.md`; the default path `docs/test-strategy.md`.
- The Idea phase: the switches `repo.program_design.<topic>` in `skills/idea/LEVELS.md`; the document read at Architecture design; one question per gap of the document, all in one message, and a capture with `Target: <path of the document>`.

### The stages in the reference of the build

- Command: `python3 maintainer/check_tree.py`.
- The stage table of Build: Intake, Set-up, Tests first, Code, Whole suite and docs, Report and hand-off, each `Always`. The only stage with `Only when` is Fix round of Verify.
- Results: exit 0 on the tree; exit non-zero with the document and the stage named on a planted fault.
- The rule of the open note on the test strategy document is gone.

## Libraries

Settled at Program design.

none

## Docs

Settled at Slices and tests.

### New

- The command runner: what it runs, its log in the run folder, the test list and its three sources, find, and the numbers of the report: `docs/reference/build.md`.
- The rules for a test (the Scenario and Fails when lines, the edges, the property tool), the break check of a test of a critical behaviour, departures, binding owner answers and the library hand-back: `docs/reference/build.md`.
- The test strategy document: setup drafts it from the template and the worked example of the repo's kind, the owner approves it, its path and its four sections: `docs/reference/setup.md`.
- The keys of version 5 and the migration step: `docs/reference/setup.md` and `skills/setup/CONFIG.md`.
- The switches of the topics of Program design, the criteria of the project in a critical mark, and the edits that the Idea phase proposes to the document: `docs/reference/idea.md` and `docs/reference/optional-parts.md`.
- The terms test list, command runner, departure and test strategy document: `GLOSSARY.md`.

### Changed

- Trouble is a branch, and stage 5 of Build is Whole suite and docs: search for "Stage 5: Trouble", "stage-5-trouble" and "5. Trouble".
- A slice runs its test list, and the whole suite runs three times: search for "full test command" and "whole suite".
- A fix slice also follows a failed whole suite at the end: search for "fix slice".
- The build report carries the numbers: search for "build-report.md" and "build report".
- Commands run through the runner: search for "commands.check", "slice_check" and "test_check".
- The current version is 5: search for "version: 4" and "The current version is 4".

### Retired

- The stage name "Stage 5: Trouble" and its anchor.

### Removed

- The note that starts with `**Open:**` in the stage Slices and tests of `docs/reference/idea.md`, which says that a repo has no test strategy document yet.

## Slices

### S1: The runner runs a command of the config file and logs it

Delivers: command-runner "The runner runs a command of the config file by its key", "The runner tells its own refusal from a failure of the command", "The runner logs each run in the run folder"; the build's run of the test command and the check command before the first slice goes through the runner.
Seam: The command runner; The text of the skills
May affect: maintainer/test_skill_links.py
Depends on: none
Done when: on a scratch repo, `runner.py run check --run <folder>` runs the check command of its `i2c.yaml`, exits with its exit code and writes one line to `commands.jsonl`, and a key that the file does not name exits 125.
Evidence: none

### S2: The config file at version 5

Delivers: project-config "The keys of the test list, the property tool and the test strategy document", "Each topic of Program design has a switch"; config-migration "The fifth step changes only the line of the version", "A migration program takes a config file to the current version", "The first step moves each key to its home", "A migration guide holds one section per version" (The section of version 5), "Each step of the program has a test on an old file" (The step to version 5), "The second step changes only the line of the version", "The third step changes only the line of the version", "The step to version 4", "The program turns a file into the kind of its folder"; setup-command "Setup writes the current version".
Seam: The config check; The migration step to version 5; The version record; The text of the skills
May affect: maintainer/test_check_config.py, maintainer/test_migrate_config.py, maintainer/test_migrate_guide.py, maintainer/test_setup_version.py, maintainer/test_setup_choices.py, maintainer/test_setup_workspace.py, maintainer/test_config_doc.py, maintainer/test_repo_block.py, maintainer/test_no_old_key.py, maintainer/test_readme.py, maintainer/test_workflow_html.py
Depends on: none
Done when: the check script passes on a file of version 5 with the four new keys and fails on `repo.commands.test_scope.command: "pytest -q"`, and the program takes a file of version 4 to version 5 with no other byte changed.
Evidence: none

### S3: The test list of a slice and its run

Delivers: command-runner "The runner builds the test list of a slice", "The runner runs the test list of a slice", "The runner passes each test of the list as one argument"; project-config "The commands and the gates stand in the config file".
Seam: The command runner
May affect: none
Depends on: S1, S2
Done when: on a scratch repo with two tests commits and a `May affect` line, `runner.py list` prints the three tests with their sources, and `runner.py run test_scope` passes a path that holds `; touch pwned` as one argument and creates no file `pwned`.
Evidence: none

### S4: The six stages of Build, with Trouble as a branch

Delivers: slice-build "The build runs in six stages", "A slice runs its test list", "The whole suite runs before the first slice and at the end"; command-runner "Every skill runs a command of the config file through the runner"; workflow-docs "Trouble is a section of the reference of the build and no stage", "Phase documents tell their stages", "A stage says when it runs", "A stage map draws the stages and loops of its phase".
Seam: The text of the skills; The stages in the reference of the build; A session runs each command through the runner and follows the stages
May affect: maintainer/test_phase_documents.py, maintainer/test_stage_maps.py, maintainer/test_reference_docs.py, maintainer/test_reference_set.py, maintainer/test_reference_tree.py, maintainer/test_diagrams.py, maintainer/test_build_progress.py, maintainer/test_slice_ticks.py, maintainer/test_writer_context.py, maintainer/test_evidence_briefs.py, maintainer/test_commit_release_switch.py, maintainer/test_verify_clean_context.py, maintainer/test_docs_pass.py, maintainer/test_workflow_html.py, maintainer/test_readme.py
Depends on: S3
Done when: the text tests find the six stages in the slice-build skill with Trouble as a branch, the runner line in the build, commit, verify and Idea skills, and the test list at the code commit of a slice; and `check_tree.py` fails on a copy whose `build.md` holds `## Stage 5: Trouble`.
Evidence: none

### S5: The rules for a test

Delivers: test-rules "Each test names its scenario and what makes it fail", "A rule is tested by its edges", "A property test where the repo names a tool for it", "The code writer breaks the code for each test of a critical behaviour", "A test that stays green under its break is a failed check", "Verify finds a test that names no scenario and two tests that catch the same thing".
Seam: The text of the skills
May affect: maintainer/test_writer_context.py, maintainer/test_evidence_briefs.py, maintainer/test_design_flaw.py, maintainer/test_verify_clean_context.py
Depends on: S4
Done when: the text tests find the Scenario and Fails when lines and the edges in the test writer brief, the property tool where the repo names one, the break check with its copy outside the repo in the code writer brief, the green test after its break in the failures file, and the two findings in the verify skill.
Evidence: none

### S6: Departures, binding answers and no library

Delivers: slice-build "The owner's answers bind the writers", "A departure from a choice of the agent is recorded", "The build adds no library".
Seam: The text of the skills
May affect: maintainer/test_writer_context.py, maintainer/test_design_flaw.py, maintainer/test_library_check_skill.py, maintainer/test_verify_clean_context.py
Depends on: S4
Done when: the text tests find in both briefs that the owner's answers bind and a choice of the agent is a default, the section Departures with the replace by the session and both files in the code commit, the library hand-back with the sheet, and the library finding of verify.
Evidence: none

### S7: A failed whole suite finds its slice and adds a fix slice

Delivers: command-runner "The runner finds the slice that broke a test"; slice-build "A failed whole suite after the last slice adds a fix slice".
Seam: The command runner; The text of the skills
May affect: maintainer/test_design_flaw.py
Depends on: S3, S4
Done when: on a scratch repo where the code commit of S2 breaks a test of S1, `runner.py find` prints that commit and S2 and leaves the checkout as it was, and the text tests find the fix slice after a failed whole suite in the failures file.
Evidence: none

### S8: The record of a build and the numbers of its report

Delivers: command-runner "The runner prints the numbers of the build report"; slice-build "The build keeps a record in the run folder", "The build report holds the numbers", "The test writer adds a test to the list of its slice", "The test writer gets the tests that a slice may affect".
Seam: The command runner; The text of the skills
May affect: maintainer/test_docs_pass.py, maintainer/test_writer_context.py
Depends on: S1, S4
Done when: on a scratch run folder with a log of two slices and three runs of the whole suite, `runner.py numbers` prints one row per slice and three rows for the whole suite, and the text tests find `build-record.md` and `## Numbers` in the slice-build skill.
Evidence: none

### S9: The test strategy document

Delivers: test-strategy "A repo may keep a test strategy document", "The template names the candidates of a criterion of the project", "Setup drafts the test strategy document", "Setup writes the document only on the owner's approval", "The Idea phase reads the test strategy document", "The test writer reads the test strategy document"; ledger-tool "A criterion of the project comes from the test strategy document", "A critical mark is a record of the ledger", "The check reads the list of marks"; idea-phase "A behaviour is critical by one of four criteria"; workflow-docs "The reference of the Idea phase names the test strategy document", and the removal of "The stage Slices and tests marks the missing test strategy".
Seam: The text of the skills; A criterion of the project in the ledger tool; Setup's draft of the test strategy document; The stages in the reference of the build
May affect: maintainer/test_ledger.py, maintainer/test_ledger_skill.py, maintainer/test_idea_skill.py, maintainer/test_owner_gate_skill.py, maintainer/test_phase_documents.py, maintainer/test_reference_set.py, maintainer/test_setup_choices.py, maintainer/test_writer_context.py
Depends on: S2
Done when: `critical add --criterion "destructive operation"` passes in a scratch repo whose document lists it and exits 1 with the list where it does not, `check` passes on that mark, and the text tests find the template with its four sections and five candidates, the draft and the approval in setup, and no open note in `idea.md`.
Evidence: evidence/01-test-strategy-templates/README.md, the sections of the template, the order of stand-ins and the candidates of the criteria; evidence/01-test-strategy-templates/CHECK.md, the check of those claims

### S10: The eight worked examples

Delivers: test-strategy "The kit holds a template and eight worked examples".
Seam: The text of the skills
May affect: none
Depends on: S9
Done when: the text tests find the eight files under `examples/test-strategy/`, each with the four sections in the order of the template, the six columns, no link and no quote.
Evidence: evidence/02-example-web-service/README.md, the web service (outside tool); evidence/02-example-web-service/CHECK.md, the check of the claims on the web service; evidence/11-web-service-second-pass/README.md, migration tests (outside tool); evidence/11-web-service-second-pass/CHECK.md, the check of the claims on migration tests; evidence/03-example-infrastructure-as-code/README.md, infrastructure as code (outside tool); evidence/03-example-infrastructure-as-code/CHECK.md, the check of the claims on infrastructure as code; evidence/04-example-configuration-language/README.md, configuration languages (outside tool); evidence/04-example-configuration-language/CHECK.md, the check of the claims on configuration languages; evidence/05-example-agent-kit/README.md, an agent kit (outside tool); evidence/05-example-agent-kit/CHECK.md, the check of the claims on an agent kit; evidence/12-agent-kit-second-pass/README.md, plugin evals (outside tool); evidence/12-agent-kit-second-pass/CHECK.md, the check of the claims on plugin evals; evidence/06-example-library/README.md, a library (outside tool); evidence/06-example-library/CHECK.md, the check of the claims on a library; evidence/07-example-command-line-tool/README.md, a command-line tool (outside tool); evidence/07-example-command-line-tool/CHECK.md, the check of the claims on a command-line tool; evidence/08-example-frontend-app/README.md, a frontend app (outside tool); evidence/08-example-frontend-app/CHECK.md, the check of the claims on a frontend app; evidence/10-frontend-app-second-pass/README.md, queries and accessibility (outside tool); evidence/10-frontend-app-second-pass/CHECK.md, the check of the claims on queries and accessibility; evidence/09-example-data-pipeline/README.md, a data pipeline (outside tool); evidence/09-example-data-pipeline/CHECK.md, the check of the claims on a data pipeline

### S11: The switches of the topics of Program design

Delivers: idea-phase "Program design works through four topics".
Seam: The text of the skills
May affect: maintainer/test_idea_skill.py, maintainer/test_keep_answer.py, maintainer/test_phase_documents.py
Depends on: S2
Done when: the text tests find in the levels of the Idea phase the switch of each topic under `repo.program_design`, that a topic that is off is decided by the session alone, and that a point of the five kinds of decision of the owner still goes to the owner.
Evidence: none

### S12: The Idea phase keeps the test strategy document current

Delivers: test-strategy "The Idea phase proposes an edit when a change brings something new".
Seam: The text of the skills
May affect: maintainer/test_idea_skill.py, maintainer/test_keep_answer.py
Depends on: S9
Done when: the text tests find at Architecture design one question per gap of the document, all in one message, the capture with the document as its target, its write in the plan commit, and no question in a repo with no document.
Evidence: none
