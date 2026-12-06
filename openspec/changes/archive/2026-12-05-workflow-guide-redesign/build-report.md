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

## Fix round

The first verify of this change ran on `dd60453`, with `Base: main` and no verify rules file. The test command was `python3 -m unittest`, the owner's answer of the build: verify did not ask it again. It found two findings.

### Findings

- Past commit: the title of `8b45908`, "docs(workflow-docs)!: rewrite workflow.html as a walkthrough of one change", has 74 characters. The commit rules keep a first line under 72 (`skills/commit/SKILL.md`, the `Subject:` default). Source: the code review. Route: Past commit. Outcome: the owner chose to keep it as it is. The record stands under Answers.
- Design decision not followed: `design.md` said that the Build panel ends with "the four commits", and the page shows five, because the build report is committed alone. Source: OpenSpec's comparison. Route: Fix. Outcome: a fresh code writer corrected `design.md` in two places: the list of the panels, and the example of the line that a panel carries over ("5 commits on refuse-empty-file-name"). The page did not change.

### Commits

- `c2dbe36` docs(openspec): name the five commits of the build panel in the design

### Questions to the owner

- Does the commit with the title of 74 characters stay as it is? Answer: keep it as it is.

### Checks

- Test lock against `dd60453`: no test file differs.
- `python3 -m unittest`: 113 tests, OK.

### Assumptions of the code writer

- Should the corrected line only change the number, or also name the commits? It names them: the tests commit and the code commit of each of the two slices, and the commit of `build-report.md` alone.
- Is the prototype part of this fix? No. Its Build screen says four commits, but it is the record of the explore prototype, and it is not in the diff of the change.
- Is the sample page text "four commits stand" in `maintainer/test_check_page.py` the same stale text? No. It is the text of a made-up page that the test feeds to the checker.
- The sentence of this report that says "where `design.md` says four" was true when it was written. It stays, because a report is not rewritten.

### Leads

- Three texts still say that the page keeps the id `2-the-path-five-steps-from-an-idea-to-main`: `maintainer/README.md`, the header of `maintainer/check_tree.py` and a comment in `maintainer/test_phase_wording.py`. The new page does not hold it.
- The page says "One fix round runs per verify, not more." `docs/reference/verify.md` allows one more round, which the owner starts at the result gate.
- The Propose loop diagram of the page puts every open point before the change folder is written. `docs/reference/propose.md` asks only the seam before the write.
- The closing screen says that the kit is one plugin. `docs/reference/setup.md` makes the plugin one of three parts of the kit.
- No test covers a phase screen without its What if, or a closing screen without its link to `docs/reference/README.md`. The checker checks both, and the spec has no scenario for either.
- Smells in `maintainer/check_page.py`: the test that a details element holds a summary is computed twice, the shape "one element with this attribute, of this tag" stands three times, and the names `Node.all`, `got`, `want` and `parts` say little.
- Smells in the tests: `loop(phase)` in `maintainer/test_check_page.py` never uses `phase`, `PHASES` is read by position, and the guard of the real page and the guard of the tree check each stand in two test files.
- After the archive, the Purpose line of the main spec of `workflow-docs` still says "interactive progressive disclosure in `workflow.html`".

Project rules: defaults

Check command: none

### Answers

- Answer: past | 8b459082e41bf8a43ff2f61d7afd5bc4dfd9a30f | keep | title of 74 characters, over the limit of 72 | 2026-12-05T11:02Z

## Fix round

The second pass of the same verify run, on `63f47a9`, found one more finding. The owner started this round by an answer in the verify session, so it is a second round of one verify run.

### Findings

- A literal em-dash in a test file: `maintainer/test_check_page.py`, in `test_em_dash_fails`, held the character itself in the text of its sample page. `README.md`, `## Edit this repo`, says "Never write an em-dash or an en-dash." Before this change the line wrote the escape. Source: the code review of the second pass. The first pass missed it. Route: Test first. Outcome: a fresh test writer changed the line back to the escape. The test feeds the same character to the checker.

### Commits

- `d97f506` test(check-page): write the em-dash of the sample page as an escape (`Tests-For: verify`)

### Questions to the owner

- What happens with the literal em-dash in the test file? Answer: fix it now, in one more round.

### Checks

- Guard test: `test_em_dash_fails` guards the no-dash rule of the requirement The page checker keeps its guardrails. Break check: with the em-dash entry removed from the dash check of `maintainer/check_page.py`, the test failed on its assertion that the checker exits non-zero. The file was restored, and the test passes.
- No code writer ran: the finding needed no production code. The tree held only the test file before the tests commit.
- `python3 -m unittest`: 113 tests, OK.

### Assumptions of the test writer

- Which one-line break removes the em-dash refusal? The removal of the em-dash entry from the tuple of the dash check. The en-dash entry and the entity loop stayed.
- Does the same text at run time need proof beyond the passing test? Yes. Both string literals were parsed and compared: they are equal.

### Leads

- The leads of the first fix round stand.
- The comment on the script rule in `maintainer/check_page.py` still says "for views, marks and disclosure", which describes the old script, and the check numbers in that file jump from 3 to 5.

Project rules: defaults

Check command: not run, tests commit
