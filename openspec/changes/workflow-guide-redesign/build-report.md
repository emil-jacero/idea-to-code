# Build report: workflow-guide-redesign

Base: main

Working branch: `build/workflow-guide-redesign`, in the worktree `idea-to-code.wt/workflow-guide-redesign`.

## Slices and commits

The plan had three slices. During the build, the owner merged the checker slice and the page slice into one slice S1, and the docs slice became S2 (see Stops and owner answers).

S1: The checker and the walkthrough page

- `8bc3b93` test(check-page): cover the walkthrough form of the page (`Tests-For: S1`)
- `2d3a7b0` feat(check-page)!: check the walkthrough form of the page (made outside this build, see Stops and owner answers)
- `b73e92c` test(check-page): cover the real walkthrough page (`Tests-For: S1`; also carries the merged plan in `design.md` and `tasks.md`, and the ledger entry)
- `8b45908` docs(workflow-docs)!: rewrite workflow.html as a walkthrough of one change

S2: The docs follow the page

- `6f8f868` test(workflow-docs): cover the rule that the page may simplify (`Tests-For: S2`)
- `4bda9e3` docs(workflow-docs): state that the page may simplify the reference

## Assumptions of the writers

Checker tests (S1):

- What does the closing screen's install link look like? `README.md#set-up`; the checker must tell it apart from the link to `docs/reference/README.md`.
- Does the link check need the target to be readable? No, only to exist, so no file of `docs/reference/` is opened.
- How are words counted? As the checker always counted them: inside `<main>`, outside svg, style, script and title.
- Must one FAIL block name both the phase and the part? Yes, for the panel, the loop diagram and the owner note.
- What is an empty step? An `<li data-step>` with no text.
- At exactly 2,500 words the count equals the limit, so the naming of the count is tested at 2,600.

Checker code (S1):

- Which links count as relative? `href` and `src` with no scheme and no host; fragment-only and query-only values are skipped; the target must be a file inside the repo.
- The install link counts with any fragment, so the checker does not depend on a heading name in `README.md`.
- Exactly one panel, owner note, What if and loop diagram per phase screen; unknown or duplicate screens fail.
- A missing phase screen is reported only by the screens check, so one cause gives one FAIL.
- The first screen's link to the first phase is not checked: the spec makes only the closing links a check.

Page tests (S1):

- Every test in `test_workflow_html.py` other than the two repo-check guards tests the old page, and was removed.
- The real-page test takes the screen order from the spec and parses the page itself.
- The kept guard asserts exit 0, no FAIL line and `ALL PASS`, not the line of each check.

Page code (S1):

- The Google Fonts link stays, with a system-font fallback, because `README.md` says the page loads them.
- The Build panel shows five commits (two tests-then-code pairs and `build-report.md`), where `design.md` says four: the reference commits the report alone.
- The example code in the Build panel uses `if not name:`, so the second slice of the example still has a red check.
- Commit titles that the reference does not give, such as the refactor of the example, are made up for the example.
- The example uses no optional part, so the panels show no gate; the owner notes and loop diagrams show the plan and result gates as conditional.
- The start screen shows the status line of the reference with its date.
- Old links such as `#per-slice` land on the first screen.
- Hidden screens are not found by the browser's search while the script runs (no `hidden="until-found"`).

Docs tests (S2):

- The hand-sync rule includes the Edit a figure paragraph (copy the SVG into the page, inline parity).
- A sentence that says `data-src` is no longer read is allowed; a sentence that ties `data-src` to a pointer is not.
- The new checks are tested by one keyword each in the `check_page.py` item of `maintainer/README.md`.
- "May simplify, must not contradict" is tested by the stems `simplif` and `contradict` in `## Edit this repo`.
- `test_readme.py` lost `test_edit_this_repo_documents_interactive_page_rules`, which pinned the old page rules (4,900, details, popovers).

Docs code (S2):

- The rule that the page may simplify stands in a new Edit the page paragraph in `README.md`.
- A maintainer edits the page only when a change makes a screen untrue, in the same commit.
- The README file-table row keeps "written by hand": true, and not a sync rule.
- Stale texts outside what `design.md` named were corrected in the same files: the `data-src` bullet of the anchor map, the file-table row, the five-tabs text and the Edit a figure paragraph.

## Bugs, fix slices and leads

- Bug fixed (page code, uncommitted code of the writer): the story column of a phase screen opened a gap as the panel grew. Repro: at 1,440 px, step the Build panel to step 5. Fix: the grid rows of the phase screen.
- Bug left, cosmetic: the Build loop diagram has a viewBox width of 760, so its labels render at about 8 px in the story column. Readable, but small.
- Lead: on a page with no screens, the checks of the panel and of the owner note, What if and loop diagram pass with nothing to check. The screens check fails such a page, so it does no harm today.
- No fix slice.

## Disputed tests

None.

## Guard tests

- `test_details_without_summary_fails`, `test_nested_details_outer_without_summary_fails`: Details element without summary fails check_page.py.
- `test_popovertarget_missing_id_fails`, `test_popovertarget_without_popover_attribute_fails`: Broken popovertarget fails check_page.py.
- The kept guardrail tests of `test_check_page.py` (colour, dash, private word, fetch, storage) on the new sample page.
- `test_disputed_test_svg_viewbox_height_under_560`, `test_fix_round_svg_viewbox_height_under_640`: The branch SVGs stay short. Break check: a viewBox height of 600 failed the test.
- `test_maintainer_readme_documents_updated_checks_and_unittest`: `maintainer/README.md` keeps the run line and the details and popover rules. Break check passed.
- `test_anchor_map_moves_each_old_anchor_to_a_reference_heading`: the anchor map stays. Break check passed.
- `test_guard_check_tree_passes`: the tree check passes (Done when of S2). Break check passed.

## Base failures and checkout failures

None. The baseline run on the worktree passed 115 of 115 tests. The 17 failures that `design.md` expected come from git-ignored files under `.i2c/` of the primary checkout; the worktree has none.

## Failed checks

- S1, first code round: the full test command failed with 4 tests outside the slice's test file (`test_workflow_html.py`, `test_diagrams.py`, `test_phase_documents.py`, `test_reference_set.py`). Each runs the new checker on the real page, which was still the old page. Not a base failure. No retry: it went to the owner (below).
- Every red check, test lock and later full test run passed.

## Stops and owner answers

- No test command was named in `openspec/config.yaml`. The owner chose `python3 -m unittest`.
- S1 could not close green while the page was the old page. The owner chose to build the checker and the page as one slice. The ledger holds the entry (q10), and `design.md` and `tasks.md` were changed.
- The commit `2d3a7b0` was made outside this build after that question: it closed the checker part with the 4 failures. The owner chose to keep it and use the merged plan. So S1 has two code commits, and `2d3a7b0` has a red full suite.
- The screenshots of the checks by hand fail the leak check of `check_tree.py` (36 chance hits in the PNG bytes). The owner chose to keep the note in `evidence/02-page-by-hand/` of the change and the screenshots in the run folder. The ledger holds the entry (q11), and task 1.5 was reworded.

## Other notes

- The title of `8b45908` has 74 characters, over the limit of 72 of the commit skill. The flow never amends, so it stays.

Project rules: defaults

Check command: none
