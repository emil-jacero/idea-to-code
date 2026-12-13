# Build report: build-stages-and-tests

Base: main

The build ran at the autonomy `run`, in one session, from Set-up to this report. It stopped once, at S11, on a design flaw; a refine settled it, and the build resumed at S11, part (a), in the same session. This report holds the items of the whole build: the session kept a build record from S8 on, and the items of S1 to S8 come from the session's notes.

## Slices and commits

Plan commits: `a6b1608` docs(openspec): plan the stages and the tests of a build; `b12800f` docs(openspec): record the plan gate of the build stages change; refine at S11: `dfbc24a` docs(openspec): keep owner decisions when a design topic is off (trailer `Refine-Of: S11`), `6596de4` docs(openspec): record the plan gate of the refine at S11.

- S1: tests `5234385` test(slice-build): cover the runner's run, refusal and log; correction `4c8bb1b` test(setup): read commands.jsonl as a file name, not an old key; code `6c3cd2d` feat(slice-build): add a runner that runs and logs a command
- S2: tests `42181ee` test(setup): cover the config keys and the step to version 5; code `1099cef` feat(setup): raise the config to version 5 with four new keys
- S3: tests `fd28e9a` test(slice-build): cover the test list of a slice and its run; code `ae2f732` feat(slice-build): build and run the test list of a slice
- S4: tests `30a499a` test(slice-build): cover the six stages and the runner in each skill; code `5e148a0` feat(slice-build): run a build in six stages with Trouble as a branch
- S5: tests `1ed4e71` test(slice-build): cover the rules for a test and the break check; code `ed91ee9` feat(slice-build): ask each test for its scenario and its break
- S6: tests `9cc40de` test(slice-build): cover binding answers, departures and no library; code `75f1384` feat(slice-build): bind the writers to the owner's answers
- S7: tests `7b260a8` test(slice-build): cover find and the fix slice after a failed suite; code `afdbf47` feat(slice-build): find the slice that broke a test after the suite
- S8: tests `3608b43` test(slice-build): cover the build record and the report numbers; code `31a6609` feat(slice-build): keep a build record and print the report numbers
- S9: tests `8ed60de` test(setup): cover the test strategy document and project criteria; code `068974b` feat(setup): draft a test strategy document with project criteria
  - Added to the test list: `maintainer/test_no_old_key.py`, `maintainer/test_skill_links.py`, `maintainer/test_evidence_briefs.py`, `maintainer/test_reference_tree.py`, `maintainer/test_keep_answer.py`
- S10: tests `8eb31a3` test(setup): cover the form of the eight worked examples; code `3629432` feat(setup): add eight worked examples of a test strategy
  - Added to the test list: `maintainer/test_no_old_key.py`, `maintainer/test_idea_skill.py`, `maintainer/test_owner_gate_inbox.py`, `maintainer/test_library_check.py`, `maintainer/test_setup_version.py` (each runs the tree check on the repo)
- S11: tests `64a3a3a` test(idea): cover the switches of the topics of Program design; code `673a87a` feat(idea): let a repo switch off a topic of Program design
  - Added to the test list: `maintainer/test_library_check_skill.py`
  - Deleted tests: `test_no_key_of_the_config_file_switches_a_topic` (the modified requirement reverses its expected value) and `test_the_section_names_no_key_by_its_dotted_name` (it guarded the removed rule; old-form keys stay covered by `maintainer/test_no_old_key.py` and `maintainer/test_repo_block.py`)
- S12: tests `f24b43b` test(idea): cover the edits Idea proposes to the test strategy; code `0f1a2d3` feat(idea): propose edits to the test strategy at Architecture design
  - Added to the test list: `maintainer/test_build_stages.py`, `maintainer/test_evidence_field.py` (each reads steps of `skills/idea/WRITE.md` by their numbers)

This repo's `i2c.yaml` names no `repo.commands.test_scope`, so each run of a slice's test list ran the whole suite, and the added tests ran in it.

## Assumptions

- S3 (session): task 3.1 named "Verify runs the test command", task 3.2 named only `runner.py`. Question: may the S3 code writer edit step 4 of the verify skill? Answer: yes, because the requirement S3 delivers says every skill runs its commands through the runner.
- S4 test writer: `--stage` takes only the six stages of Build, so the runs of verify, the fix round and the write stage of Idea give `--run` and no stage. Question: which stage do those runs give?
- S4 test writer: parts (a) and (c) give Tests first; (f) and (g) give Code. Question: which stage does each part's runner line give?
- S4 test writer: the briefs' runner line gives the change, the slice and the base, and no `--run`. Question: must the briefs' runner line give `--run` and `--stage`?
- S4 test writer: the check scripts (slice_check, test_check) also run through the runner. Question: does the requirement cover every command of `repo.commands`?
- S4 code writers: the field list of the slice blocks and the claims check stay in `SKILL.md`; other detail moved to `CHECKS.md` and `FAILURES.md` with a pointer. Question: what moves out of `SKILL.md` to stay under check d?
- S5 test writer: a rule of the session may stand in any of `SKILL.md`, `BRIEFS.md`, `FAILURES.md`, `CHECKS.md`. Question: where may the session's rules stand, with `SKILL.md` full?
- S5 code writer: the list of the tests of a critical behaviour went into the Code writer input of `BRIEFS.md`, not `SKILL.md`. Question: where does the rule of task 5.2 for `SKILL.md` go?
- S5 code writer: the verify findings on the `Scenario:` and `Fails when:` lines apply only in a repo with specs. Question: does the check apply in a repo without specs?
- S6 test writer: the test writer's report holds `Departures` too, and the library rules bind both writers. Question: do these rules bind both writers?
- S6 code writer: the departure replace and the print of `decisions.md` went into `FAILURES.md`, `## Owner decisions in a build`. Question: where does the rule of task 6.2 for `SKILL.md` go?
- S6 code writer: with a `## Libraries` section that holds `none`, verify reports each library the change adds. Question: what does verify do with `none`?
- S7 code writer: `find --run` is accepted and checked, but logs nothing. Question: what does `--run` do on `find`?
- S7 code writer: `find` prints the slice as `-` when no tests commit stands before the commit, and prints the full hash. Question: what does `find` print in those cases?
- S8 code writer: a slice found only in the log or only in the commits still gets a row, with `-` for missing seconds. Question: what does `numbers` show for a slice with no log run?
- S8 code writer: `Scenario:` and `Fails when:` lines count only after optional whitespace and an optional `#`. Question: how are the two lines read from a diff?
- S9 test writer: the ledger tool finds `i2c.yaml` at the root of the git repo of the folder it runs in. Question: where does the tool find the config?
- S9 test writer: a criterion's name is the text between `- ` and the first `:` of a line in `## Criteria of a critical behaviour`. Question: what is a criterion's name?
- S9 test writer: a mark by one of the four criteria holds no `criterion_from`; `criterion_from: null` counts as none. Question: what does `criterion_from` hold?
- S9 test writer: the template's column is `Where`, as the spec says, not "Where the tests are" as in the decision. Question: which word does the column take?
- S9 test writer: the offer of setup stands in `SKILL.md`; detail may stand in a file that it names. Question: which text counts as setup's?
- S9 code writer: where `repo.test_strategy` names a file that does not exist, setup offers the draft anyway. Question: what does setup do with a key that names a missing file?
- S9 code writer: the ledger tool reads the git root with `git rev-parse --show-toplevel`, and counts only the four when git or the file is missing; a repeated criterion name counts once. Question: how does the tool find the document?
- S9 code writer: setup now writes `docs/test-strategy.md` into a repo, and the key arrived in version 5 of this same change, so no further version and no further migration step. Question: does the new file of setup raise the version again (AGENTS.md)?
- S9 code writer: removed `open_notes()` from `maintainer/check_tree.py`, whose only caller was the removed rule. Question: what happens to a helper that the removed rule alone used?
- S10 test writer: a link is any Markdown link form outside code, and any `http://`, `https://`, `ftp://` or `www.` anywhere; a quote is a block quote or a passage in quote marks outside code, not an apostrophe. Question: where are the edges of "no link" and "no quote"?
- S10 test writer: the two-column table, the Not tested list and the form of the criteria lines are not tested in the examples, and neither is "about 40 lines". Question: which parts of the template bind an example?
- S10 code writer: the criteria lines of the examples are mostly judgement, plain one-sentence descriptions with no claim about a tool. Question: do the criteria lines need a source?
- S10 code writer: the agent-kit example takes its repo facts from this repo (`maintainer/test_*.py`, `maintainer/fixtures/plannotator_fake/`, `claude plugin validate --strict .`). Question: what is the source of the repo facts of the agent kit?
- S10 code writer: the Costs cell of the visual regression row says rendering varies across host systems and the run needs one fixed environment, from the Playwright docs (the check of evidence 08, source S5); the Misses cell is "Not settled". Question: does that keep the owner's answer "only what the docs say"? For verify to read.
- S11 test writer: the switch rules stand in `## The topics of Program design` of `skills/idea/LEVELS.md`, its topic libraries included; the test against the old sentence reads the whole file. Question: where in the levels must the switch rule stand?
- S11 test writer: a switch is named by its dotted name, or by its key in backticks in a rule that names `repo.program_design`. Question: what form may a switch name take?
- S11 test writer: one rule is one sentence, or one list item read with the last sentence of its lead line. Question: what is one rule of the text?
- S11 test writer: the exception passes with the words "five kinds" or with all five kinds named; one kind alone fails. Question: must the exception list each of the five kinds?
- S11 test writer: the sentence of the requirement on the ledger and the plan, which no scenario names, is tested under "A topic that is off". Question: which scenario carries it?
- S11 test writer: "as it does with the topic on" is tested by a still, stays, remains or except word in the off rule, beside its sheet; the on side is in `maintainer/test_library_check_skill.py`. Question: how is the comparison with the topic on tested?
- S11 test writer: the first scenario is unchanged, and its seven existing tests stay as guards with no new test. Question: does that scenario need a new test?
- S11 test writer: "one question" of the scenario on a new library is not tested as a count. Question: is "one question" a count?
- S12 test writer: the tests go in `maintainer/test_test_strategy.py`, beside the other test-strategy scenarios. Question: where do the tests go?
- S12 test writer: the questions and the capture stand in `skills/idea/LEVELS.md`, the write in `skills/idea/WRITE.md`, as task 12.2 names them. Question: which files hold the rules?
- S12 test writer: "at Architecture design" is `## The seam map`, a section whose heading or first paragraph names Architecture design, or a sentence that names it. Question: what counts as at Architecture design?
- S12 test writer: the gap questions stand in one message also with Plannotator off. Question: does one message hold with Plannotator off?
- S12 test writer: the rule of the write stands in the step that names `captures/`. Question: must the rule stand in the step of the captures?
- S12 test writer: the test of a new kind of test, which the requirement names and no scenario does, stands under "A change that adds a queue". Question: which scenario carries it?
- S12 test writer: an accepted edit waits for the write stage only, and is never written into the document during the grill. Question: does an accepted edit wait for the write stage only?
- S12 code writer: the session holds the rows and the marks against the document after the seams are settled and the critical marks are placed. Question: when does the session hold the rows and marks against the document?
- S12 code writer: a mark whose criterion comes from an accepted edit waits, and the write stage adds it with `ledger.py critical add --run <change folder>` inside step 8, after the capture of the criterion is written. Question: how is such a mark recorded?
- S12 code writer: the gap questions are recorded with `ledger.py ask --phase idea`, as every question to the owner. Question: does the session record the gap questions in the ledger?
- Docs writer: the rules for a test stay brief in `docs/reference/build.md`, with the detail in `skills/slice-build/BRIEFS.md`. Question: does `build.md` need more of the rules for a test?
- Docs writer: each new glossary term gets an `_Avoid_` line, like the others. Question: does the glossary need `_Avoid_` lines?
- Docs writer: the test strategy section stands at the end of "The repo's own files" in `docs/reference/setup.md`. Question: where does it go?
- Docs writer: `README.md` and `workflow.html` need no edit; their mentions of `slice_check`, `test_check` and `build-report.md` still hold. Question: do they need edits?

## Bugs fixed, fix slices and leads

Bugs fixed: none. Fix slices: none.

- Lead: this repo's own `i2c.yaml` (version 1) holds no `repo.commands.test_scope`, so the runner line of a slice runs the whole suite here. The briefs gave each writer a list of modules instead.
- Lead: on a refine of a part-built change, `claims check` diffs each claim's file from its read time to HEAD, so it lists every claim whose file the build itself changed (17 at the S11 stop). The session looked each up against `origin/main`, the base the claims describe: none of their files changed there, so every mark stands and no claim opened a grill entry. The text could say that a refine of a part-built change checks the claims against the base.
- Lead: the ledger tool has no way to correct the `why` of a settled entry: `answer` refuses a settled entry, and a `replace` with the same answer loses the real Before in Changed in the build. The session's first `why` texts in the refine held ledger ids, which the lint refuses in `decisions.md`; it restored the uncommitted ledger to its committed state and wrote the entries again in the order flaw open, replace, answer. The asked and answered times of the flaw entry are therefore the times of that second write, not of the Inbox question (22:05 UTC) and answer (22:08 UTC).
- Lead: the second look marks the flaw entry itself when its answer is recorded before the replace of the decision it opened; the order open, replace, answer avoids it.
- Lead: the body of `skills/slice-build/SKILL.md` stands at 23,943 bytes, 57 under check d. Each later rule of the build skill goes in the files beside it.
- Lead (S12 test writer, checked by the session in `skills/ledger/ledger.py`): `critical add` reads the criteria from the test strategy document in the checkout, and an accepted edit reaches the checkout only at write step 8, so a mark whose criterion comes from an accepted edit cannot be recorded during the grill. Not a design flaw: no requirement changes and the tasks can be done. The S12 code writer wrote that such a mark waits and that the write stage adds it after step 8 writes the capture.
- Lead (S12 test writer): the grill rule "one question per message" and the spec's "all in one message" differ in the chat; the levels now name the gap questions as an exception.
- Lead (session read of the S12 diff): in `## The gaps of the test strategy document` of `skills/idea/LEVELS.md`, the parentheses after "a new outside system" name a part that sends to a message queue, which reads as a definition where it is an example.

## Disputed tests

- S1: the code writer disputed a test of `maintainer/test_repo_block.py` that read `commands.jsonl` as an old key. Ruling by the spec: the code was right. Correction commit `4c8bb1b`: the pattern `NOT_A_FILE` exempts `.jsonl`, with a guard test.

## Guard tests

- S6: `test_guard_an_answer_of_the_owner_that_changes_a_decision_replaces_its_entry` guards "An answer that the code cannot keep"; its break turned it red.
- S6: `test_guard_a_replace_by_the_agent_in_the_build_stands_under_changed_in_the_build` guards "A writer keeps the runner in another file"; its break turned it red.
- S8: `test_guard_the_report_names_each_failed_check_with_its_slice_and_its_round` guards "The record after a part"; its break turned it red.
- S9: `test_guard_the_four_criteria_still_count_beside_those_of_the_document` guards "A mark is added"; its break (`security` out of `CRITERIA`) turned it red.
- S9: `test_guard_a_mark_outside_the_four_with_a_null_criterion_from_fails` guards "A mark with a broken criterion"; its break (the criterion test of `check` off) turned it red.
- S11: the seven tests of `TheTextNamesTheFourTopicsAndTheirResults` guard "The text names the four topics and their results"; break 1 (the four-topics paragraph and its items out) turned six red, break 2 (the heading renamed) turned the heading test red.

## Base failures and checkout failures

none

## Failed checks

- S1, round 1: code writer 1 put the log inside the repo and split the log name to dodge check i. One repeat round fixed both.
- S1, round 2: the whole suite failed `maintainer/test_repo_block.py` on `commands.jsonl`; the code writer disputed the test (see Disputed tests). The code was set aside by a tagged stash, the dispute-round test writer corrected the test, the code was applied again, and a fresh code writer aligned `maintainer/check_tree.py`.
- S4, round 1: the whole suite failed 10 tests (`test_evidence_field`, `test_pick_up`, `test_writing_review`) at the code commit: the code writer had moved the Evidence field and the claims check out of `SKILL.md`. One fresh code writer put them back; the whole suite then passed.
- S11, part (g): the session first ran `runner.py run check` with `--change` and `--base`, which belong only to `run test_scope`; the runner refused with exit 125 and ran no check. The run again with the right options passed.
- Docs commit: the session first ran `runner.py run check` with `--part docs`; the runner allows only the letters a to g and refused with exit 125, running no check. The run again with no part passed.

## Stops

- S11, part (b): the test writer handed back a design flaw (a task could not be done without a change of a requirement, and two requirements clashed). The owner's earlier answer that the agent decides a topic of Program design that is off by itself clashed with two requirements in force: "The plan names every library" (a library new to the repo is a question to the owner) and "The decisions of the owner stay with the owner" (a new dependency or a public contract stops the run at every autonomy). No test was written. The session recorded the flaw as an open question in the change ledger and the event `stopped`, and at `run` started the refine.
  - Owner's answer (Inbox, 2026-12-12 22:08 UTC): the owner's decisions still come to the owner; an off topic is decided by the agent alone, except a point of the owner's five kinds (a new dependency, a public contract, a breaking change, a security trade-off, scope); a library the repo lacks still comes to the owner with its sheet.
  - The refine replaced the switch decision at Product design with the narrowed answer, kept the choice of the block of the switches after its second look, rewrote the idea-phase delta and the S11 block and tasks, and made the plan commit `dfbc24a` with `Refine-Of: S11`. No closed slice changed, so no fix slice was added.
  - Plan gate of the refine: the owner approved the guided review and answered approve and build; gate record `6596de4`. Nothing was pushed and no second pull request opened. The build resumed at S11, part (a).

## Owner answers

- Plan gate: approve and build.
- Whole-suite runs: one whole-suite run per slice, the session's at the code commit; code writers run only the slice's modules and the tree check.
- Each writer that edits a file under `skills/` loads `writing-for-agents` first.
- The design flaw at S11: the answer under Stops.
- Plan gate of the refine: approve and build.

## Break checks

- S7: `FindPassesEachTestAsOneArgument.test_a_failing_test_whose_path_holds_a_semicolon_reaches_the_command_as_one_word` (critical: security). Break: `find` ran the tests through a shell. Output: `AssertionError: 1 != 0`. Restore checked with `cmp`.
- S11 and S12 named no scenario of a requirement with a critical mark, so their code writers made no break.

## Departures

- The session, from S9 on: the red check (c) ran the slice's modules with `python3 -m unittest`, not `runner.py run test_scope --tests`, because with no `repo.commands.test_scope` in this repo the runner falls back to the whole suite, and the owner's answer allows one whole-suite run per slice (at the code commit).
- The session: `SKILL.md` After the last slice asks for `runner.py run test --stage "Whole suite and docs"` before the docs writer starts. The session started the docs writer straight after the S12 code commit and ran no separate stage run: the S12 part (g) whole-suite run (2,696 tests, 641 s) ran on the same tree, `0f1a2d3`, with no change between it and the start of the docs writer. The runner log files that run under the stage Code, so the stage Whole suite and docs below holds only the run after the docs commit.
- The writers: none.

## Project rules and check command

Project rules: i2c.yaml rules.commit, rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed at each code commit and after the docs commit

## Docs commit

`30c483a` docs(reference): describe the runner, test strategy and topic switches. It corrects `GLOSSARY.md` (test list, command runner, departure, test strategy document), `docs/reference/build.md` (the runner: the sources of the test list, find, numbers; the rules for a test; the break check; binding answers and departures), `docs/reference/idea.md` (the topic switches in place of the sentence that no key switches a topic; a project criterion in a mark; the gaps of the test strategy document), `docs/reference/optional-parts.md` (the switches) and `docs/reference/setup.md` (the test strategy document, the keys of version 5 and the migration). After it, the whole suite (2,696 tests) and the check command passed.

## Numbers

From `runner.py numbers --base main`. The log starts at S9; with no `repo.commands.test_scope` in this repo, the seconds of a slice's test list are the seconds of the whole suite.

| Slice | Scenarios | Tests | Seconds of its test list |
| --- | --- | --- | --- |
| S1 | 10 | 26 | - |
| S2 | 44 | 72 | - |
| S3 | 13 | 36 | - |
| S4 | 16 | 40 | - |
| S5 | 13 | 36 | - |
| S6 | 7 | 34 | - |
| S7 | 8 | 31 | - |
| S8 | 9 | 26 | - |
| S9 | 18 | 54 | 724.7 |
| S10 | 1 | 8 | 713.5 |
| S11 | 3 | 8 | 680.1 |
| S12 | 3 | 14 | 641.5 |

| Stage | Seconds of the whole suite |
| --- | --- |
| Whole suite and docs | 662 |

Whole-suite runs before the log: Set-up 2,367 tests in 750 s; S1 2,392 tests; S2 passed; S3 2,458 tests in 1,126 s; S4 round 1 2,491 tests with 10 failures in 1,009 s, round 2 2,491 tests in 823 s; S5 2,527 tests in 653 s; S6 2,561 tests in 650 s; S7 2,592 tests in 648 s; S8 2,618 tests in 610 s.

## Fix round

Base: main. The first verify pass found 23 findings: one check-command failure, eleven stale docs, two cases of unasked work and nine OpenSpec warnings. The round sorted them, asked the owner three questions, and closed every finding.

### Findings, routes and outcomes

| Finding | Route | Outcome |
| --- | --- | --- |
| F1: the check command fails with the primary checkout's private list, on the name of the configuration language of the new worked example | Owner | Closed by the owner's answer: four allow rules added to the private list; the check passes with it |
| D1: `GLOSSARY.md`, the test list takes only the slice's own tests commits | Fix | Fixed: the tests commits since the base |
| D2: `docs/reference/build.md`, the same | Fix | Fixed |
| D3: `CHECKS.md`, the red check never runs the whole suite | Fix | Fixed: it does in a repo with no `repo.commands.test_scope` |
| D4: `diagrams/per-slice.svg`, (g) runs after the test command | Fix | Fixed: after the test list passes |
| D5: `skills/grilling/LEDGER.md`, the `criterion` schema line names only the four criteria | Fix | Fixed: a project criterion with `criterion_from` |
| D6: `LEDGER.md`, the build writes to the ledger in two cases | Fix | Fixed: three, with a departure |
| D7: `docs/reference/README.md`, the same | Fix | Fixed |
| D8: `docs/reference/README.md`, seven optional parts | Fix | Fixed: eight |
| D9: `maintainer/README.md`, an `Only when` row for Trouble | Fix | Fixed: for the fix round only |
| D10: `skills/slice-build/SKILL.md` lost "apart from a disputed test" | Fix | Fixed |
| D11: the grilling skill names no exception for the gap questions sent in one message | Fix | Fixed: a second exception, and the one-question line points to it |
| U1: six runner refusals that nothing asked for | Owner | Kept by the owner's answer: the requirement on the runner's refusals names them, with the scenario "An input that the runner does not take"; 13 guard tests |
| U2: the write stage adds a critical mark that waited for a new criterion | Owner | Kept by the owner's answer: the scenario "A critical mark that waits for a new criterion"; 3 guard tests |
| O1: `find` names a commit where the test does not exist yet | Test first | Fixed: `find` runs only the given tests that exist at a commit |
| O2: with no test list, the runner line refuses instead of running the whole suite | Test first | Fixed: the scope is read first; a path as a change name and a base that starts with `-` are still refused |
| O3: `find --run` writes no log line | Test first | Fixed: one `test_scope` line per run |
| O4: the commit skill gives no stage | Test first | Fixed: `--stage` beside `--run` where a stage is named |
| O5: `--add` and the build record named only outside a slice | Test first | Fixed: pointers in Per slice and step 6, `--add` in the code-writer brief and the runner line |
| O6: `numbers` misses `//` and docstring scenario lines | Test first | Fixed |
| O7: the check scripts lost their arguments | Test first | Fixed: one rule on the runner line, and `-- <the arguments that its --help names>` in the write stage and verify |
| O8: the four criteria of the kit and the criteria of the project are mixed | Test first | Fixed: a kit criterion is never a gap; the kit-criterion lines are dropped from six examples |
| O9: an example line says more than its source | Fix | Fixed: `frontend-app.md` states only what its source states |

### Questions to the owner

- How does the private-words check treat the configuration language of the new worked example? Answer: add the four allow rules to the private list. The session added them, with a backup of the old list.
- Do the runner's six extra refusals stay, written into the spec? Answer: keep them, with one sentence and a scenario.
- Does the write stage add the critical mark that waited for an accepted criterion? Answer: keep it, as a scenario.

No answer changed what the ledger settled, so the round wrote no ledger entry. The session first told the owner that the six refusals were tested; none was, and the round added guard tests for them. The second test writer found that the `--tests` form reads no change name and no base, so the session narrowed the requirement and the scenario to a call that reads them.

### Commits

- `ecae1d2` test(slice-build): cover the findings of the first verify pass. It carries the two spec edits. 21 tests red for the right reason, 0 errors; 23 guard tests, each failing under a one-line break.
- `f58f6e2` fix(slice-build): correct the runner and docs after the first verify. Before it, on the same files, the whole suite passed (2,735 tests, 730 s).

### Checks

- Red check by hand: 239 tests in four modules, the same 21 tests red, 0 errors. The test check script did not run, as the round says.
- Test lock by hand against `ecae1d2`: no test file differs.
- Whole suite: the first call gave the stage `Fix round`, which the runner does not take: exit 125, no test ran. The rerun with the stage `Whole suite and docs` passed.

### Assumptions of the writers

- The kit-criterion lines of the examples are dropped, not renamed, because the template's prose already names the kit criteria.
- A `find` log line holds `stage` and `slice` as null, because `find` takes neither option.
- `run test_scope --tests` in a repo with no `repo.commands.test_scope` still runs the whole suite.
- The test writers tested a base that starts with `-` with `--output=x`, which git would write as a file, and a change name that is a path with five forms.

### Leads

The 15 leads of the first verify pass stand, unchanged by this round: docs that are incomplete rather than false; the order in which marks are placed and the document is read; no `May affect` line on a fix slice after a failed whole suite; no Trouble line for the runner's own refusal (this round met it once more); `commit_mark` after the command; Run it changed has no runner path; the `Scenario:` line of a Done-when test; Not tested lines with no reason; the scenario "A file of today"; small wording gaps; the smells Duplicated Code and Shotgun Surgery in the runner and its line; the template comment of `openspec/verify.md`; the word "gap"; the repo's own config version; a self-link in `FAILURES.md`.

One more, from the session's review of the fix: `SCENARIO_LINE` keeps the closing `"""` of a one-line docstring in the scenario name, so `numbers` could count that name apart from the same name in a comment. A test with its two lines needs a docstring of more than one line, so the case is rare.

### Rules and check

Project rules: i2c.yaml rules.commit, rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py through `runner.py run check`, passed at the fix commit

## Fix round

Base: main. The second verify pass found 4 findings: one case of unasked work, which was also an OpenSpec warning, and three stale doc sentences. The fix round of that verify run was used, so the open findings went to the owner. The owner kept the unasked guard and ordered a new round, followed by a verify pass scoped to its commits.

### Findings, routes and outcomes

| Finding | Route | Outcome |
| --- | --- | --- |
| F1: `runner.py` passes a test path that starts with `-` as `./<path>`; nothing asked for it, and the requirement on passing each test as one argument said "the same one argument" | Owner | Kept by the owner's answer: the requirement now says a path that starts with `-` reaches the command as `./<path>`, with the scenario "A file name that starts with a dash"; 6 guard tests |
| D1: `docs/reference/build.md`, `find` runs whenever the whole suite fails in Whole suite and docs | Fix | Fixed: only before the docs writer starts; a failure after the docs commit goes to a fresh docs writer |
| D2: `docs/reference/README.md`, every question goes one per message | Fix | Fixed: the gap questions of the test strategy document are the one exception, with a link to their section |
| D3: `skills/CREDITS.md`, the grilling entry names one exception only | Fix | Fixed: it names the gap questions too |

### Questions to the owner

- Does the runner keep rewriting a test path that starts with a dash? Answer: keep it, with a sentence, a scenario and a guard test in the runner's spec.
- How does the next round run? Answer: a new fix round for all four findings, then a verify pass scoped to the fix commits.

No answer changed what the ledger settled: the critical mark on passing each test as one argument stands, and the rewrite keeps a path from being read as an option.

### Commits

- `1aceac7` test(slice-build): guard the rewrite of a test path with a dash. It carries the spec edit. 6 guard tests: 5 fail under a break that removes the rewrite, and the sixth, which keeps a path with a `-` inside it unchanged, fails under a break that over-applies it.
- `702b18b` docs(reference): name the gap-question exception and when find runs. Before it, on the same files, the whole suite passed (2,741 tests, 689 s).

### Checks

- Red check by hand: every new test is a guard; the tree held only the test file and the spec; the runner module passed, 119 tests.
- Test lock by hand against `1aceac7`: no test file differs.
- The code writer searched the whole repo for the same stale sentences and found no other false one.

### Assumptions of the writers

- The guard tests give a path that starts with `-` as `--tests=<path>`, `--add=<path>` or `--test=<path>`, because a separate word that starts with `-` is read as an option.
- The May affect line of a slice block is one more way a path reaches the command, and it is guarded too.
- Only the statements that cover every question get the gap-question exception; a text that describes the grill itself stays as it is.

### Leads

- `each: folder` rewrites a folder that starts with `-` in the same way; no requirement names it and no test covers it.
- `--tests` and `find --test` cannot take several paths when one of them starts with `-`, because the option parser reads that word as an option; only one such path fits, as `--tests=<path>`.
- The leads of the earlier rounds and the 12 leads of the second verify pass stand.

### Rules and check

Project rules: i2c.yaml rules.commit, rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py through `runner.py run check`, passed at the fix commit

## Fix round

Base: main. The third verify pass, scoped by the owner's order to the commits of the second fix round, found 4 findings: three stale sentences on the question form and one false line of this report. The fix round of that verify run was used, so the findings went to the owner. The owner ordered a new round for the four findings and two leads that the second round's edits caused, followed by a verify pass scoped to its commits.

### Findings, routes and outcomes

| Finding | Route | Outcome |
| --- | --- | --- |
| D1: `README.md:13`, the Idea phase asks every question one per message | Fix | Fixed: the gap questions of the test strategy document go together in one message |
| D2: `README.md:261`, the row of the Idea command, the same | Fix | Fixed |
| D3: `workflow.html:213`, each question comes in its own message | Fix | Fixed: one sentence names the gap questions |
| D4: this report, the second fix round's commit line counted the guard tests and their breaks wrong | Fix | Corrected by the session in this commit: 5 tests fail under the break that removes the rewrite, and the sixth under the break that over-applies it |
| Lead: the requirement on passing each test as one argument said "the same one argument" and "`./<path>`" for a path that starts with `-` and holds a space | Owner: fix | Fixed: "the same one argument, apart from the `./` before a path that starts with `-`" |
| Lead: `docs/reference/README.md` named one exception to the question form, where the grilling skill names two, and its next sentence lost its subject | Owner: fix | Fixed: both exceptions are named, and the next sentence names the question form |

### Questions to the owner

- How are the four findings of the third pass fixed? Answer: a third fix round for the four findings and the two leads, then a verify pass scoped to its commits.

No answer changed what the ledger settled.

### Commits

- `8e892f1` docs(readme): name the gap-question exception in the question rule. It carries the spec edit, as the round has no tests commit. Before it, on the same files, the whole suite passed (2,741 tests, 752 s).

### Checks

- No test changed or was added, so no red check ran.
- Test lock by hand against `1aceac7`, the newest tests commit: no test file differs.
- The third verify pass named three phrases to search for: "one per message", "its own message" and "per round". The session searched the whole repo for "one per message", "its own message", "one question per message", "one question at a time" and "one lettered question", left out "per round", and gave the code writer the list of false places it found. Two hits describe the grill at Product design and stay true: `workflow.html:199` and `docs/reference/idea.md:159`.

### Assumptions of the writers

- The Idea phase has no quiz of a teaching skill, so the README lines and the page name only the gap-question exception.

### Leads

- The two descriptions of the grill that stay as they are (`workflow.html:199`, `docs/reference/idea.md:159`) may still read as the rule of the whole grill.
- `docs/reference/build.md` and the runner's docstring do not mention the `./` before a path that starts with `-`.
- The leads of the earlier rounds and verify passes stand.

### Rules and check

Project rules: i2c.yaml rules.commit, rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py through `runner.py run check`, passed at the fix commit

## Fix round

Base: main. The fourth verify pass, scoped by the owner's order to the commits of the third fix round, found 3 findings: two summary sentences on the question form that the third round had made imprecise, and one false line of this report. The fix round of that verify run was used, so the findings went to the owner. The owner ordered a new round in which the summary lines point to the one home of the rule instead of restating it, followed by a verify pass scoped to its commits.

### Findings, routes and outcomes

| Finding | Route | Outcome |
| --- | --- | --- |
| D1: `README.md:13`, "only the questions on the gaps of the test strategy document go together in one message", false with Plannotator on, where every question of a round shares one Inbox message | Owner: fix as a pointer | Fixed: the sentence links to "How the agent asks a question" in `docs/reference/README.md` and states no grouping |
| D2: `workflow.html:213`, "the one exception" leaves out the Inbox mode | Owner: fix as a pointer | Fixed: the paragraph links to the same section and states no grouping |
| D3: this report, the third round named five search phrases as verify's, where verify named "one per message", "its own message" and "per round" | Fix | Corrected by the session in this commit, with the phrase the session left out |
| `README.md:261`, the row of the Idea command, restated the rule | Owner: fix as a pointer | Fixed: the bracket is the same link |
| Lead: this report said "After it, the whole suite passed" for each fix commit, though the suite ran on the same files just before the commit | Fix | Corrected by the session in this commit: "Before it, on the same files"; the docs commit keeps "After it", because that suite ran after it |

### Questions to the owner

- How are the three findings of the fourth pass handled? Answer: a fourth fix round in which the three summary lines point to the one home instead of restating the rule, the session corrects its report lines, and a verify pass scoped to its commits follows.

No answer changed what the ledger settled.

### Commits

- `588b608` docs(overview): link the question rule to its one home. Before it, on the same files, the whole suite passed (2,741 tests, 749 s).

### Checks

- No test changed or was added, so no red check ran.
- Test lock by hand against `1aceac7`, the newest tests commit: no test file differs.
- The link target, the heading "How the agent asks a question" of `docs/reference/README.md`, exists.

### Assumptions of the writers

- The link text is "how it asks" in the README and "how the agent asks a question" on the page.

### Leads

- The question rule is still written in the skills that apply it (`skills/grilling/SKILL.md`, `skills/idea/LEVELS.md`, `skills/inbox/SKILL.md`) and in `skills/CREDITS.md`, `docs/reference/idea.md` and `docs/reference/README.md`. The planned docs-system change, with its table of text files and its style guide, is the place to give each rule one home.
- The leads of the earlier rounds and verify passes stand.

### Rules and check

Project rules: i2c.yaml rules.commit, rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py through `runner.py run check`, passed at the fix commit

## Fix round

Base: main. The fifth verify pass, scoped by the owner's order to the commits of the fourth fix round, found 2 findings. The owner ordered this round and a verify pass scoped to its commits, and no round after it.

### Findings, routes and outcomes

| Finding | Route | Outcome |
| --- | --- | --- |
| D1: `skills/CREDITS.md:77`, "The flow puts one lettered question per message to the owner, apart from the gap questions of the test strategy document, which go together in one message." | Owner: fix as a pointer | Fixed: the sentence names `docs/reference/README.md`, the section How the agent asks a question, and states no grouping |
| D2: this report, the third round's Checks named a cause for the misses of the fourth pass | Fix | Corrected by the session in this commit: the sentence is deleted |
| Lead: this report, the fourth round quoted `README.md:13` in other words | Fix | Corrected by the session in this commit: the quote holds the words of the line |

### Questions to the owner

- How are the two findings of the fifth pass handled? Answer: a fifth fix round in which the CREDITS line becomes a pointer, the session deletes its sentence and this section holds only facts, then a verify pass scoped to its commits. The owner's note: no more rounds after this one.

### Commits

- `0130ede` docs(credits): point the question rule to its one home. Before it, on the same files, the whole suite passed (2,741 tests, 760 s).

### Checks

- No test changed or was added, so no red check ran.
- Test lock by hand against `1aceac7`: no test file differs.

### Rules and check

Project rules: i2c.yaml rules.commit, rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py through `runner.py run check`, passed at the fix commit
