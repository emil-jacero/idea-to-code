# Build report: workflow-reference-docs

Base: main

Working branch: `build/workflow-reference-docs`, in a git worktree at `~/dev/idea-to-code.wt/workflow-reference-docs`, made from the branch `workflow-reference-docs` (`242acaf`, which holds the change folder). The owner asked for the worktree and the separate branch.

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
- These uses of "step" stay, because each is one action: `step command`, `side step`, "the accept step", "its last step", "the steps are defaults", "the files of steps 4 and 5", and the SVG comment "Step boxes".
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
