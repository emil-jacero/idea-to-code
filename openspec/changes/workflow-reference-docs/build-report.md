# Build report: workflow-reference-docs

Base: main

Working branch: `build/workflow-reference-docs`, in a git worktree beside the main checkout, made from the branch `workflow-reference-docs` (`242acaf`, which holds the change folder). The owner asked for the worktree and the separate branch.

## Slices and commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1: The overview and the base rules | `8facd14` test(maintainer): cover the overview and the base rules of the reference documents | `335df7e` docs(reference): add the overview and its tree checks |
| S2: Explore, Propose and the form of a phase document | `9f0a834` test(maintainer): cover the form of a phase document | `90cdaef` docs(reference): add the explore and propose documents |
| S3: Build and Verify | `e65b371` test(maintainer): cover the build and verify documents | `4b03814` docs(reference): add the build and verify documents |
| S4: The last phase and the topic documents | `3642d38` test(maintainer): cover the full set of reference documents | `2b57216` docs(reference): add the last phase and the topic documents |
| S5: Page, diagrams and wording | `1d0486a` test(maintainer): cover page pointers and the phase wording | `168b643` docs(workflow-docs): point the page at the reference documents |
| S6: WORKFLOW.md removed, pointers moved | `f90273d` test(maintainer): cover the removal of WORKFLOW.md and its pointers | `27f1ec8` docs(workflow-docs)!: replace WORKFLOW.md with the reference documents |

At the end: `python3 -m unittest` runs 106 tests, OK. `check_tree.py` gives 17 checks with 0 failed. `check_page.py` gives ALL PASS, with the page at 4,785 of 4,900 words. The nine reference documents hold 18,375 words, under the 19,166 baseline. `openspec validate workflow-reference-docs --strict` passes.

## Owner answers in this build

- Test command: the config names none. The owner chose `python3 -m unittest`, with test files `maintainer/test_*.py`. The config has no `Checks before a commit:` line, so no check command ran.

## Assumptions of the writers

### S1

- The overview names the eight later documents in code spans with no link until they exist. Later slices turned these into links.
- The caption and alt text of the path figure say "five phases", not "five steps", so that the overview matches its own levels.
- Check f requires `docs/reference/README.md` from S1 on. The rules on the full set came in S6.
- Only `[!NOTE]` and `[!IMPORTANT]` count as alerts, because the spec names only those two.
- Pointers to chapters in chapter 1 now name a phase, a stage or a document. "A step command starts a step" became "starts a phase".
- The size test uses a whitespace word count, and the checker counts the same way.

### S2

- FAIL lines of `check_tree.py` now give a path inside the tree, also with `--tree`. `Doc.shown` changed to do this.
- The stage table `PHASES` stays the one place that holds the 26 names.
- "One scenario per behaviour" is written as "each behaviour as a requirement with WHEN/THEN scenarios". It is not "exactly one".
- The `Runs` condition of Side work covers three triggers: an open assumption, a settled term or decision, and a reported bug.
- The test writer fixed S1's tree-copy helper so that it keeps symlinks (`copytree(..., symlinks=True)`). Before the fix, each copy failed on about 280 em-dashes in symlinked skills. Every fault test then saw a non-zero exit, so the exit-code assertion proved nothing. The fix is in the S2 tests commit.

### S3

- The baseline run is a step of Set-up. The trouble item points to that step.
- Build and verify start and end their run in the run folder, as the overview's run-folder rule says.
- The `Runs` row of Fix round says: "Only when verify reports an open finding, or the owner asks for a round at the result gate."

### S4

- The install, the repo setup and the update for each harness are a table in `setup.md` that links to the root `README.md#set-up` for the exact commands. The commands are not copied.
- The Open notes move word for word, except that "step 1's track question" became "the track question of explore".
- In the skills table, the column "Step" became "Phase", and its cells name phases.
- The merge link points to `skills/pr/SKILL.md` with no anchor, because `#merge` does not resolve.

### S5

- The wording rule is a new check g in `check_tree.py`. It matches on word boundaries, so the page id `2-the-path-five-steps-from-an-idea-to-main` stays.
- These uses of "step" stay, because each is one action: `step command`, `side step`, "the accept step", "its last step", "the steps are defaults" and "the files of steps 4 and 5".
- In the anchor map, old anchors with several new places list the main place first. The pointers of `1-start-here` on the page were placed section by section.

### S6

- `profiles/TEMPLATE.md` held 67 links, not the 68 that task 6.4 names, and one mention in plain text (the Status line). All 67 links moved, and the Status line was reworded.
- `check_tree.py` matches the name with a regex, so the script never holds the literal file name.
- A missing whole file fails at line 0. A missing link target fails at `docs/reference/:0`.
- The test writer removed `maintainer/test_workflow_md.py`. Other tests already covered each of its tests (listed in the S6 tests commit).

## Bugs, fix slices and leads

- No bug was fixed, no fix slice was added and no lead is open.
- The S2 tests commit fixed the tree-copy helper of the S1 tests (see S2 above). It changed a test, not code.

## Disputed tests

None.

## Guard tests

- S5: the overview SVG tests in `test_diagrams.py` guard "Overview SVG has compact horizontal geometry and valid tokens".
- S5: the branch SVG tests and the check_page parity test guard "Simplified branch SVGs are shorter and synced with workflow.html".
- S5: `test_check_tree_passes_and_setup_keeps_step_command` guards "The repo names the five parts as phases" (the `check_tree.py` part).
- S5: `test_page_keeps_the_ids_of_the_old_anchors` and the guards of `test_workflow_html.py` guard the Done when parts "the page keeps its ids" and "its layout and its 4,900-word limit".
- S6: `test_change_folder_may_name_workflow_md` guards "A change folder may name WORKFLOW.md".
- S6: `test_links_into_main_that_resolve_pass` guards a main-branch link that resolves.
- S6: `test_guard_setup_md_covers_each_harness` guards the `setup.md` part of "A person on agy follows the README".

## Base failures and checkout failures

- Before the first slice, `python3 -m unittest` failed 4 guard tests, and `check_tree.py` failed check a. Both failures came from two en-dashes in `docs/research/scientific-method-in-software-engineering.md`, which `main` holds too. Task 1.1 of this change removes them. So the plan had already answered the failure with "Fix it in this change", and the build did not ask again. S1 fixed it.
- No checkout failure.

## Failed checks

- No red check, test lock, test command or check command failed after a writer.
- The S5 red check: the re-fixtured page tests in `test_check_page.py` were red because `check_page.py` stopped with `FileNotFoundError` on the missing `WORKFLOW.md`. That missing behaviour is the one the slice adds. Each test fails on an assertion of its own, so the check counted them as red for the right reason.

## Stops

None. The build ran from S1 to S6 in one run.

## Notes

- The title of the S1 tests commit `8facd14` has 82 characters, which is over the 72-character default. The flow never amends, so it stays.

Project rules: defaults (the repo has no `AGENTS.md` or `CLAUDE.md`)

Check command: none

## Fix round

Base: main

The first verify of this change reported five findings. Verify rules: none, by hand.

### Findings, routes and outcomes

| Finding | Cites | Route | Outcome |
| --- | --- | --- | --- |
| The test command failed 16 of 106 tests. One cause: line 5 of this report held a local path, so `check_tree.py` failed checks 9 and a. | The test command; the scenarios that say `check_tree.py` passes on the repo tree; task 6.7 | Fix | Fixed in `a667ffa`. The line says the same fact with no path. |
| `profiles/TEMPLATE.md` called a phase a step in two lines (the heading `Small parts at their steps`, and "The commands that start each step"). | Requirement "The five parts are called phases" | Fix | Fixed in `cbddb83`. The writer found the same breach in the comment "Step boxes" of `diagrams/the-path.svg` and of its inline copy in `workflow.html`, and fixed it there too. |
| The stage list of `docs/reference/README.md` gave a narrower condition than the `Runs` row for `Side work` and for `Fix round`. | `tasks.md`: "Drop no rule and change no rule"; task 1.4 | Fix | Fixed in `cbddb83`. Each list item names every condition of its `Runs` row. |
| The title of the tests commit `8facd14` has 82 characters. | Commit rules, `Subject:` default (under 72 characters) | Past commit | The owner answered Keep. |
| 13 commits of the build end with an attribution line. | Commit rules, `Attribution:` default (no attribution line) | Past commit | The owner answered Keep for each. |

No finding was routed to Test first, so the round has no tests commit. The test lock held against `a0116c7`: no test file changed. After the fix, `python3 -m unittest` runs 106 tests, OK, `check_tree.py` gives 17 checks with 0 failed, and `check_page.py` gives ALL PASS. The nine reference documents hold 18,405 words.

### Commits of the round

- `cbddb83` docs(workflow-docs): name the phases and the full stage conditions
- `a667ffa` docs(openspec): remove a local path from the build report

Both commits carry no attribution line, by the `Attribution:` default of the commit rules.

### Assumptions of the writer

- A comment in a file of `diagrams/` counts under the rule that these files call the five parts phases. So the comment "Step boxes" became "Phase boxes", and the S5 note above no longer lists that comment among the uses that stay.
- The item of `Trouble` in the stage list does not copy the actor of its `Runs` row. No condition is missing there.
- The "If" lines of `workflow.html` on the side step and on the fix round claim no "only when", and they are the same on `main`. They stay.

### Questions put to the owner

- Does the tests commit `8facd14` stay as it is (a title of 82 characters and an attribution line)? Answer: Keep.
- Does the code commit `335df7e` stay as it is (an attribution line)? Answer: Keep.
- Does the tests commit `9f0a834` stay as it is (an attribution line)? Answer: Keep.
- Does the code commit `90cdaef` stay as it is (an attribution line)? Answer, in the owner's words: "All commits containing an attribution stays". This answer settles `90cdaef` and the nine commits after it that carry the line, so the session asked no more.

The session started the code writer before it asked these questions. No answer on a past commit could change the fix.

The test command of this verify is `python3 -m unittest`, from the owner's answer in the build (above). The session did not ask again.

### Leads

- The tests copy the tables of the checker: the stage table, the list of the nine documents (four times), the parser of the Open notes (three times) and `assertFailNames` (three times).
- Test helpers that nothing needs now: `FIXTURE_OVERVIEW`, `TreeCopy.ensure_overview` and `test_test_workflow_md_is_gone`.
- Four commits of the type `docs` also change a check script: `335df7e`, `90cdaef`, `168b643` and `27f1ec8`.
- Docstrings of `check_tree.py` and of the tests cite `design.md`, task numbers and slice names of a change folder that the archive moves.
- Small wording drifts in the documents: `pull-request-and-archive.md` says "commits with failing tests" where the old text said "failing tests commits"; `optional-parts.md` adds "only" to the ways a store main spec changes; the skills table of `setup.md` names the last phase in three ways; the step list of `Trouble` in `build.md` says that the session routes a bug, and its detail section says the code writer; `build.md` puts the resume check in `Intake`, and the skill runs it after the branch steps.
- `profiles/TEMPLATE.md` holds the heading `Parts with a section in chapter 4`, which names a chapter of the old one-file flow. The line is the same on `main`.

Project rules: defaults (the repo has no `AGENTS.md` or `CLAUDE.md`)

Check command: none

### Answers

- Answer: past | 8facd14f2d10a8657c291034ffa2702a1cab2910 | keep | title of 82 characters and attribution line | 2026-12-04T18:55Z
- Answer: past | 335df7eccaf70fe48b94eb1868a8d3ed9bdf0f01 | keep | attribution line | 2026-12-04T19:01Z
- Answer: past | 9f0a834d7f69a4afc811c23c676e0603e4c9e493 | keep | attribution line | 2026-12-04T19:04Z
- Answer: past | 90cdaef720a68f90992e3e14dde76b1477672da0 | keep | attribution line | 2026-12-04T19:05Z
- Answer: past | e65b3717c54e07ff1beb171cf58d092ddf589861 | keep | attribution line | 2026-12-04T19:05Z
- Answer: past | 4b03814abb89ecf48a7c93e213a4866a9fee4e96 | keep | attribution line | 2026-12-04T19:05Z
- Answer: past | 3642d385421ffb8105354456d029a363470b7893 | keep | attribution line | 2026-12-04T19:05Z
- Answer: past | 2b572169d426c4c2db6c9aa026405c00790ab2ec | keep | attribution line | 2026-12-04T19:05Z
- Answer: past | 1d0486a08115dd64c27154ed2a5fa1d1ce0f3585 | keep | attribution line | 2026-12-04T19:05Z
- Answer: past | 168b643b52078b7a5be15270d9fe317dc1b96cbe | keep | attribution line | 2026-12-04T19:05Z
- Answer: past | f90273dca6313b1bd4518c9dac0208032cfa857a | keep | attribution line | 2026-12-04T19:05Z
- Answer: past | 27f1ec86649141b0aac25b311351282918405558 | keep | attribution line | 2026-12-04T19:05Z
- Answer: past | a0116c7fdf77505856794bc435de13b28e3ac295 | keep | attribution line | 2026-12-04T19:05Z
