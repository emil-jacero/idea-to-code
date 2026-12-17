# What the Ship change touches

Two read-only searches of the checkout at the head of main (`3e2ec9f`), made on 2026-12-16 by two sub-agents, and condensed here. The archive of changes, the main specs and the test files were left out of the second search. A line number is the line at that commit.

## Tests that the change breaks or that need a new value

| Test file | What breaks, and where |
| --- | --- |
| `maintainer/test_idea_skill.py` | Line 62 asserts `COMMANDS` equals `["build", "idea", "verify"]`. A fourth command breaks it. |
| `maintainer/test_tree_check_rules.py` | Lines 31-32 hold a pattern for "The three step commands and the setup command ship in the plugin:", which must match `docs/reference/setup.md:283` once; two tests use it (lines 238 and 303). |
| `maintainer/test_runner.py` | Lines 2402-2403 hold the tuple of the verify stages with "Result gate and hand-off"; line 2445 asserts that the runner takes each. No test covers a stage of Ship. |
| `maintainer/test_finding_records.py` | Lines 117-118 hold the list of checks with `OWNER = ("result_gate",)`; the tests at 398 and 415 run each of "the twenty-one checks"; line 425 holds names close to `result_gate`. A new check name changes the count. |
| `maintainer/test_finding_routes.py` | Line 207 asserts a record of the check `result_gate`. |
| `maintainer/test_reference_docs.py` | Lines 23-31 hold a table of the phases with six stages of Verify and the three old stages of Ship. It is used only where the overview document is missing, so it does not fail today, and it is stale after the change. |
| `maintainer/test_workflow_html.py` | Runs the tree check and the page check on the real tree: it fails with any failure of either. |
| `maintainer/test_check_page.py` | Line 536 holds the ids of the screens of the page; the page check holds a limit of 2,500 words (`maintainer/check_page.py:48`). |
| `maintainer/test_stage_maps.py` | Each of the four stage maps holds a path of the class `d-loop` and the colour tokens of `diagrams/per-slice.svg`; the folder holds exactly four stage maps. No test compares the text of a map with a document. |
| `maintainer/test_diagrams.py` | Every diagram is valid XML and uses only the colour tokens. |
| `maintainer/test_skill_links.py` | Every link in `skills/` resolves. |
| `maintainer/test_ledger.py` | No test holds the list of the steps of `event`; lines 71 and 157 name the three steps in a docstring. |

## The tree check

- `maintainer/check_tree.py:102` holds `COMMANDS = ["build", "idea", "verify"]`, and line 103 `STEP_FILES`, the files that the folder of a step command may hold beside `SKILL.md` (only the idea command has more).
- Check 9 (line 532) wants exactly the folders of `SKILLS + COMMANDS + [SETUP]` under `skills/`, and its message and the docstring at line 17 say "twenty-three". A folder `skills/ship/` makes twenty-four.
- Check 10 (line 554) fails a file in the folder of a step command that `STEP_FILES` does not name, and a folder inside it. It wants the lines `description:` and `argument-hint:` in the frontmatter and `$ARGUMENTS` rules.
- Check 8 (line 483) wants the headings `## Squash footer`, `## The body` and `## Merge` in `skills/pr/SKILL.md`.
- No check of the tree compares the stage names of a document with a diagram.

## Sentences that the change makes false or stale

False means wrong after the change; stale means that it names the old place or the old count.

| File | False | Stale | What |
| --- | --- | --- | --- |
| `README.md` | 7 | 2 | "three step commands" (lines 4, 242, 255, 324, 377), the list of commands (30), the row of verify that ends with the result gate (263), the gate after verify (14, 363) |
| `GLOSSARY.md` | 1 | 2 | Ship: "No step command starts it" (31); the end of a run (8); the check `result_gate` (60) |
| `workflow.html` | 2 | 5 | the label "result gate" in the verify loop (378); "No command starts this phase" (399); the order archive, push, mark ready (393-427) |
| `diagrams/verify-stages.svg` | 2 | 0 | six stages, the label "Result gate and hand-off" |
| `diagrams/ship-stages.svg` | 2 | 0 | three stages: Archive, Pull request, Merge |
| `diagrams/the-path-overview.svg` | 0 | 1 | "Archive, push, mark ready" |
| `docs/reference/README.md` | 4 | 4 | the stage lists of Verify and Ship (91-96), the table of documents (311-312), the links to the stages of Ship (262) |
| `docs/reference/verify.md` | 4 | 4 | stage 6 (27, 369-383), the result gate in stages 4 and 5 (16, 224, 241, 334) |
| `docs/reference/ship.md` | 3 | 9 | the whole document: order, stages, "No step command starts Ship", the word cap (54, 73, 89) |
| `docs/reference/setup.md` | 4 | 0 | "three step commands" (274, 283, 311, 328) |
| `docs/reference/optional-parts.md` | 1 | 4 | the result gate at stage 6 of verify (339); links to the old stages of Ship (24, 80, 248, 258) |
| `docs/reference/other-roads.md` | 0 | 1 | a link to "Stage 2: Pull request" (61) |
| `docs/design/capture-system.md` | 0 | 1 | "the owner's comments at the result gate" in the row of Verify (99) |
| `skills/verify/SKILL.md` | 6 | 2 | six stages (29), the stage Result gate and hand-off (80-87), the last event (25) |
| `skills/owner-gate/SKILL.md` | 0 | 2 | the description (3) and the row of the result gate (15) |
| `skills/grilling/AUTONOMY.md` | 2 | 4 | At run (32-33), Verify after a build (52), the values (8), one run in write work (64), what stays with the owner (77) |
| `skills/grilling/RUN.md` | 2 | 0 | "the three step commands" (3), the steps of an event (93) |
| `skills/grilling/LEDGER.md` | 1 | 0 | the phases of an entry (32) |
| `skills/grilling/WORKSPACE.md` | 0 | 2 | the commands that read the workspace (3, 7) |
| `skills/ledger/SKILL.md` | 2 | 0 | the steps of `event` (84, 88) |
| `skills/pr/SKILL.md` | 3 | 4 | "three step commands" (14), the word cap as a rule (38, 78), Draft and Ship (111-117), the description (3) |
| `skills/commit/SKILL.md`, `skills/code-review/SKILL.md`, `skills/domain-modeling/SKILL.md`, `skills/chief-of-staff/SKILL.md` | 1 each | 0 | "the three step commands (idea, build and verify)" |
| `skills/inbox/SKILL.md` | 0 | 1 | the end of a run (77) |
| `skills/CREDITS.md` | 5 | 1 | "three step commands" (3, 8, 10, 46), the gate in the line of verify (44), the line of the owner-gate skill (28) |
| `skills/setup/SKILL.md` | 0 | 2 | the word cap as a choice (11, 98) |
| `profiles/TEMPLATE.md` | 2 | 2 | "three step commands" (185), the order of Ship (275), the list of commands (158), the word cap (296) |
| `.claude-plugin/plugin.json`, `.antigravity-plugin/plugin.json` | 1 each | 0 | the description: "three step commands" |
| `maintainer/README.md` | 1 | 0 | check 10 names three commands (21) |
| `maintainer/check_tree.py` | 5 | 0 | the docstring (17, 21), the comment (100), the list (102), the message (536) |

In code: `skills/slice-build/runner.py:76` (the verify stages), `skills/ledger/ledger.py:31` (the steps), and the docstring of `skills/slice-build/findings.py:50` (the check of the owner).

Links that break when the stages get new names: `ship.md#stage-2-pull-request`, `ship.md#stage-3-merge`, `verify.md#stage-6-result-gate-and-hand-off`.

Still true as written: "seventeen method skills" (Ship is a command), the config key `word_cap` (the change keeps the key), `skills/slice-build/FIX-ROUND.md:47` (a round that the owner's answer at the result gate starts).
