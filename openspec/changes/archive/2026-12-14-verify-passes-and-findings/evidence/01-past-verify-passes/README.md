# Past verify passes: what verify found in the built changes

## What was read

I read the 21 archived change folders under `openspec/changes/archive/` at commit `84e30c5`, the parent of the plan commit `94e59de` (the archive held exactly these 21 folders there). Each line of a build report that this note names stands at that commit. Each folder's `build-report.md` holds the fix rounds and the verify results. For two changes I read the run folder too: `<home>/.i2c/runs/<project>/build-stages-and-tests/verify-pass-1.md` to `verify-pass-6.md`, and `<home>/.i2c/runs/<project>/run-ladder/verify-report-pass-1.md` and `verify-report-pass-2.md`. Only these two runs have verify files on disk. For comparison I read `<home>/.i2c/research/idea-to-code/phases-review/evidence-2026-12-09/docs-evidence.md`, and I did not copy its numbers.

Nineteen changes have at least one verify pass recorded. Two have none: `2026-12-01-adapt-to-antigravity` has no build report, and `2026-12-07-phase-loop-svgs` has no verify text. Limits: most reports do not number their passes or state each pass's scope. Some fix rounds answer a result-gate comment, not a verify pass, so I left those out of the counts. Some reports give a count sentence that does not match the rows they list. Section 8 lists these. Several agents did the per-change extraction. I checked the six changes I read myself (build-stages-and-tests, run-ladder, workspace, wider-research-rule, idea-stages-and-ledger, idea-seams-and-program-design). For the rest I used the agents' rows, and I did not re-read every row against the primary file.

## Kind rule and one choice

Each finding gets one kind, the first that fits in this order: docs, code, test, spec, unasked, commit, lock, other. Skill text counts as docs. A sentence in the build report itself counts as other. A task box or plan line counts as other.

One choice matters. Read literally, the order would put every unasked behaviour that sits in code into `code`. I kept `unasked` for behaviour that no requirement asked for, even when it is in code. I used `code` for a defect in code or a script against what the requirement says. Where a finding fits two kinds, the note says so.

## Table A: each change, passes, rounds, owner questions

Counts are findings per pass, in order. "n/s" means the report does not state it. Source is the change's build report, `openspec/changes/archive/<folder>/build-report.md`, unless the row says otherwise.

| Change | Passes: findings per pass | Scoped passes | Fix rounds | Owner questions in the rounds | Source |
|---|---|---|---|---|---|
| 2026-12-04-run-folder-and-side-steps | 5 (pass not numbered) | n/s | 1 | 5 listed. The agent counted 15 with the sub-questions of one item | build-report.md, Fix round (line 101) |
| 2026-12-04-simplify-workflow-docs | n/s for both passes (no count) | n/s | 1 (a result-gate round is left out) | 2 | build-report.md, Fix round (line 137) |
| 2026-12-04-workflow-reference-docs | 5, 0 | n/s | 1 (a result-gate round is left out) | 4, asked one at a time | build-report.md, Fix round (line 110) |
| 2026-12-05-plugin-release | 2 | n/s | 1 | 8, one per commit | build-report.md, Fix round (line 107) |
| 2026-12-05-workflow-guide-redesign | 2, 1 | n/s | 2 | 1, then 1 | build-report.md, Fix rounds (lines 119, 167) |
| 2026-12-06-project-config-and-setup | 4 stated (5 rows listed), 1, 3, 1, 3, 1, 1; then a narrow last pass with no count | n/s | 6 | 6, 1, 1, 2, 1, 1 (12) | build-report.md, Fix rounds (lines 156, 211, 312, 406, 457, 490); the 1 in the S14 slice is at line 353 |
| 2026-12-07-chief-of-staff | 5 (run 1), 4 (run 2, of which 3 carried over from run 1) | n/s | 2 | 0, then 3 | build-report.md, Fix rounds (lines 88, 129) |
| 2026-12-07-decision-log-tool | 4 stated (5 rows listed), 2 | n/s | 1 | 1 | build-report.md, Fix round (line 99) |
| 2026-12-07-docs-site | 1 | n/s | 1 | 0 | build-report.md, Fix round (line 128) |
| 2026-12-07-run-ladder | 16 numbered (15 distinct, item 16 repeats item 11), 0 | Pass 2 covered the whole branch (merge-base to HEAD) | 1 | 8 in one message, then 1 | build-report.md (Fix round, line 83); `<home>/.i2c/runs/<project>/run-ladder/verify-report-pass-1.md`, `verify-report-pass-2.md` |
| 2026-12-08-build-apply-lessons | 5, 4, 3, 1, 1, 1, 1; then one more pass with no record | n/s | 7 | 1, 5, 3, 1, 1, 1, 1 (13) | build-report.md, Fix rounds (lines 77 to 201) |
| 2026-12-08-compaction-hooks | 2, 0 | n/s | 2 | 0, then 1 | build-report.md, Fix rounds (lines 140, 185) |
| 2026-12-08-merge-explore-propose | 11, 6, 5, 7 (the 5 includes a moved main, see Table B note) | n/s | 4 | 5, 4, 4, 2 (15) | build-report.md, Fix rounds (lines 70, 110, 131, 156) |
| 2026-12-10-config-form | 2, 3, 2, 2 | Pass 4 scoped; the others full | 4 | 0, 3, 4, 4 (11), each later round in one message | build-report.md, Fix rounds (lines 289, 342, 402, 470) |
| 2026-12-10-idea-seams-and-program-design | 1, 0, (a trial merge, not numbered: 5 rows), 1, 0 | n/s | 4 (round 3 came from the trial merge, not a pass) | 2 (round 1), n/s (round 2), 2 (round 3), 1 (round 4) | build-report.md, Fix rounds (lines 208, 285, 360, 471) |
| 2026-12-10-idea-stages-and-ledger | 7, 4 | n/s | 2 | 4 in one message, then 5 in two messages | build-report.md, Fix rounds (lines 181, 239) |
| 2026-12-11-wider-research-rule | 1, 2, 2 | Pass 3 scoped (57933ed..5ea16f6); passes 1 and 2 n/s | 3 | 5, 3, 1 | build-report.md, Fix rounds (lines 73, 122, 159) |
| 2026-12-12-workspace | 11, 2, 7 | n/s | 3 | 7 in one message, 3, 4 in one message | build-report.md, Fix rounds (lines 84, 125, 159) |
| 2026-12-13-build-stages-and-tests | 23, 4, 4, 3, 2, 0 (passes 1 to 6) | Passes 3 to 6 scoped; pass 2 n/s | 5 | 3, 2, 1, 1, 1 (8) | build-report.md, Fix rounds (lines 185, 255, 304, 351, 396); `<home>/.i2c/runs/<project>/build-stages-and-tests/verify-pass-1.md` to `verify-pass-6.md` |

Note on the numbers. The build-stages-and-tests report counts five fix rounds, but the run folder has a sixth pass, with no findings. The report does not describe that sixth pass.

## Table A2: findings by kind, per change

Counts use the kind rule above. The "excluded" column lists rows I left out of the counts, with the reason.

| Change | docs | code | test | spec | unasked | commit | lock | other | Total | Excluded | Source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-04-run-folder-and-side-steps | 0 | 1 | 0 | 2 | 0 | 2 | 0 | 0 | 5 | none | build-report.md, Fix round |
| 2026-12-04-simplify-workflow-docs | 1 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 3 | 1 docs row from the result-gate round | build-report.md, Fix round (line 137) |
| 2026-12-04-workflow-reference-docs | 2 | 0 | 0 | 0 | 0 | 2 | 0 | 1 | 5 | 1 unasked row from the result-gate round | build-report.md, Fix round (line 110) |
| 2026-12-05-plugin-release | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 2 | none | build-report.md, Fix round (line 107) |
| 2026-12-05-workflow-guide-redesign | 0 | 0 | 1 | 0 | 0 | 1 | 0 | 1 | 3 | none | build-report.md, Fix rounds (lines 119, 167) |
| 2026-12-06-project-config-and-setup | 8 | 2 | 0 | 2 | 0 | 1 | 0 | 2 | 15 | none. The first pass has 5 rows where its sentence says 4; all 5 are counted | build-report.md, Fix rounds |
| 2026-12-07-chief-of-staff | 0 | 2 | 0 | 0 | 1 | 1 | 0 | 2 | 6 | 3 carried-over items of run 2 | build-report.md, Fix rounds (lines 88, 129) |
| 2026-12-07-decision-log-tool | 4 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 7 | none | build-report.md, Fix round (line 99) |
| 2026-12-07-docs-site | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | none | build-report.md, Fix round (line 128) |
| 2026-12-07-run-ladder | 5 | 0 | 0 | 1 | 0 | 7 | 0 | 2 | 15 | item 16, a repeat of item 11 | build-report.md; verify-report-pass-1.md |
| 2026-12-08-build-apply-lessons | 13 | 0 | 0 | 0 | 1 | 1 | 0 | 1 | 16 | none | build-report.md, Fix rounds |
| 2026-12-08-compaction-hooks | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | none | build-report.md, Fix rounds (lines 140, 185) |
| 2026-12-08-merge-explore-propose | 12 | 2 | 2 | 5 | 0 | 5 | 0 | 2 | 28 | 1 "other" row, a moved main, in pass 3 | build-report.md, Fix rounds |
| 2026-12-10-config-form | 4 | 2 | 0 | 2 | 1 | 0 | 0 | 0 | 9 | 1 code row found by the round's test writer, not by verify | build-report.md, Fix rounds |
| 2026-12-10-idea-seams-and-program-design | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 2 | 2 test rows and 3 docs rows from the trial merge | build-report.md, Fix rounds (lines 208, 285, 360, 471) |
| 2026-12-10-idea-stages-and-ledger | 2 | 3 | 0 | 1 | 3 | 0 | 0 | 2 | 11 | none | build-report.md, Fix rounds (lines 181, 239) |
| 2026-12-11-wider-research-rule | 3 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 5 | none | build-report.md, Fix rounds (lines 73, 122, 159) |
| 2026-12-12-workspace | 9 | 5 | 0 | 1 | 2 | 2 | 0 | 1 | 20 | none | build-report.md, Fix rounds (lines 84, 125, 159) |
| 2026-12-13-build-stages-and-tests | 24 | 5 | 0 | 1 | 2 | 0 | 0 | 4 | 36 | none | build-report.md; verify-pass-1.md to verify-pass-6.md |
| All changes | 90 | 23 | 4 | 17 | 12 | 26 | 0 | 19 | 191 | | |

Kind rule check. Each total is the sum of the row. The per-kind totals are the column sums.

## Table B: totals by kind and by pass number

Totals by kind, from Table A2 (all 19 changes):

| Kind | Findings |
|---|---|
| docs | 90 |
| code | 23 |
| test | 4 |
| spec | 17 |
| unasked | 12 |
| commit | 26 |
| lock | 0 |
| other | 19 |
| Total | 191 |

Totals by pass number. Pass 1 is the first verify pass of a change. The rest follow the order the report gives. "Not numbered" means the report gives no pass number.

| Pass | Findings | Changes that contribute (findings) | Source |
|---|---|---|---|
| Pass 1 | 103 | build-stages 23, run-ladder 15, workspace 11, merge-explore 11, idea-stages 7, project-config 5, chief 5, workflow-reference 5, build-apply 5, decision-log 5, compaction 2, config-form 2, plugin 2, guide 2, idea-seams 1, docs-site 1, wider 1 | Table A rows |
| Pass 2 | 30 | config-form 3, merge 6, build-stages 4, build-apply 4, idea-stages 4, workspace 2, wider 2, decision-log 2, chief 1 (new items), project-config 1, guide 1 | Table A rows |
| Pass 3 | 25 | workspace 7, merge 4, build-stages 4, build-apply 3, config-form 2, wider 2, project-config 3 | Table A rows |
| Pass 4 or later | 25 | merge 7, project-config 6, build-stages 5, build-apply 4, config-form 2, idea-seams 1 | Table A rows |
| Not numbered | 8 | run-folder 5, simplify 3 | Table A rows |

Notes on Table B. Build-apply-lessons and build-stages-and-tests have passes past pass 3, and their findings are counted in the pass 4 or later row. The merge-explore pass 3 row includes a "main moved" item, which I counted as other (it counts toward the 19 other findings in Table A2). Remove it if you want findings only. The chief-of-staff run 2 item count of 4 includes three carried-over items; the table counts only the new item.

## Table C: docs findings and who fixed them

The record names the fixer for 18 of the 90 docs findings. Most rows say "not recorded".

| Fixer | Docs findings | Where | Source |
|---|---|---|---|
| The session | 11 | build-apply-lessons passes 3, 5, 6, 7 (6); merge-explore passes 2 and 4 (5) | build-report.md, Fix rounds (build-apply lines 121 to 207; merge-explore lines 110 to 156) |
| The code writer | 4 | project-config-and-setup: CREDITS rows, commit-skill text, setup JSON block, key reference | build-report.md, Fix rounds (lines 312 to 508) |
| A fresh writer | 3 | simplify (fresh code writer, 1), docs-site (fresh writer, 1), workflow-wider (fresh writer, 1) | build-report.md of each change |
| Not recorded | 72 | the rest, including all of config-form, decision-log, compaction, workspace, build-stages, run-ladder and idea-stages | build-report.md of each change |

The docs writer does not appear as a named fixer in any report.

## List: findings the record says were outside the change

1. `2026-12-10-config-form`, pass 1, finding 302: `profiles/TEMPLATE.md` default folder. The report says the file is outside the change. Route: Fix. Source: build-report.md, Fix round (line 289 and after).
2. `2026-12-08-compaction-hooks`, pass 1, finding 148: a research note says the plugin ships no hooks. The report calls it outside the change (line 125). Route: Fix. Source: build-report.md, Fix round (line 140).
3. `2026-12-13-build-stages-and-tests`, pass 1, finding F1: the check command fails with the private list of the primary checkout. Pass 1 names `examples/test-strategy/configuration-language.md` and `skills/setup/STRATEGY.md` as files outside the change folder. It does not say whether the change touched them. Not settled. Source: `<home>/.i2c/runs/<project>/build-stages-and-tests/verify-pass-1.md`.

All other findings have the report's own outside flag set to no.

## Table D: leads per change (count only)

Leads are the items each report lists as leads, one count per pass. "n/s" means not stated.

| Change | Leads per pass | Source |
|---|---|---|
| 2026-12-04-run-folder-and-side-steps | 9 (pass not named) | build-report.md, Fix round (lines 138 to 148) |
| 2026-12-04-simplify-workflow-docs | 8 (round at line 137); pass 2 n/s | build-report.md (lines 165 to 173) |
| 2026-12-04-workflow-reference-docs | 6 (pass 1); 2 in the result-gate round, left out | build-report.md (lines 152 to 159) |
| 2026-12-05-plugin-release | 8 | build-report.md (lines 121 to 128) |
| 2026-12-05-workflow-guide-redesign | 8, then 2 | build-report.md (lines 150 to 157, 194 to 197) |
| 2026-12-06-project-config-and-setup | 6, 1, 8, n/s, 9, 5, 4 | build-report.md (Leads sections in each round) |
| 2026-12-07-chief-of-staff | 4, 4 | build-report.md (lines 119, 164) |
| 2026-12-07-decision-log-tool | 9 (pass 1); pass 2 n/s | build-report.md (line 120) |
| 2026-12-07-docs-site | 7 | build-report.md (line 141) |
| 2026-12-07-run-ladder | about 12 bullets in the round's Leads section; the pass's own Leads list was not counted | build-report.md (lines 137 to 151) |
| 2026-12-08-build-apply-lessons | 7, 11, n/s, 2, 1, 3, 5 | build-report.md (lines 89, 110, 151, 169, 189, 211) |
| 2026-12-08-compaction-hooks | 6, 8 | build-report.md (lines 142, 187) |
| 2026-12-08-merge-explore-propose | 7, 1, n/s, n/s | build-report.md (lines 94, 117) |
| 2026-12-10-config-form | 7, 3 (plus 1 from the round's test writer, left out), n/s, 1 closed and 2 new | build-report.md (lines 330, 358, 472, 522) |
| 2026-12-10-idea-seams-and-program-design | 8, 6, n/s, 2 | build-report.md (lines 116, 293, 521, 533) |
| 2026-12-10-idea-stages-and-ledger | 6, 7 (plus 2 new in the round) | build-report.md (lines 228, 285) |
| 2026-12-11-wider-research-rule | 8, 7, 4 | build-report.md (lines 109, 148, 181) |
| 2026-12-12-workspace | 7, 5, 4 | build-report.md (lines 54 to 56, 120, 150) |
| 2026-12-13-build-stages-and-tests | 15, 12, n/s, n/s, n/s | build-report.md (lines 243, 292, 339, 385, 421) |

## 7. Table A check against the earlier summary

The earlier summary (`docs-evidence.md`, dated 2026-12-09) gives 111 findings for 13 changes and 17 docs findings. My counts are 191 findings for 19 changes and 90 docs findings. I did not reconcile the two line by line. The main reasons are the scope (six changes after 2026-12-09 are added) and the docs definition. My definition counts skill text as docs, and the earlier summary counted only doc files. The earlier summary's run-ladder and build-apply-lessons rows match my counts.

## 8. Not settled

1. Pass numbers. The run-folder change (2026-12-04) has no pass number. The simplify change names two passes with no count. The idea-seams change never names its pass 3. The build-apply change has one more pass after round 7 with no record.
2. Scopes. Most reports do not say whether a pass was full or scoped. The scoped passes listed in Table A are the ones the report states.
3. Count sentences that disagree with their rows.
   - project-config first pass: says 4, lists 5.
   - decision-log first pass: says 4, lists 5.
   - config-form second pass: says 3, the verify rows are 3, and one more row came from the round's test writer.
   - config-form round 1 text says three findings open, but round 1 lists two.
   - build-apply round 2 says four findings and asks five questions (F3 covers two merges).
4. Merge-explore pass 3 has a "main moved" row that is not a verify finding. I counted it as other, and the note above shows how to remove it.
5. Compaction-hooks pass 2 has zero findings but a fix round follows it, which acts on leads.
6. Build-stages-and-tests: the run folder has six passes and the report names five rounds. The sixth pass (zero findings) is in the run folder only.
7. Idea-seams-and-program-design round 3 came from a trial merge, not from a numbered pass. Its five rows are left out of Table A2.
8. Fixer names for most docs findings. Table C shows what the reports record.
9. Lead counts come from the list in each round or pass. Where a report does not list them, the count is n/s.
10. Run-ladder pass 1 has 16 numbered items. Item 16 repeats item 11, so I count 15 findings.
11. Two agent reports did not give pass numbers. Those rows sit in the "not numbered" bucket.
