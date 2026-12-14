# Build report: verify-passes-and-findings

Base: main

## Slices and commits

- S1: `b002b59` test(verify): cover a pass record, a lead in the debt log and verify stages; `10f9e3f` feat(verify): record each pass and log each lead as debt. The tests title is 75 characters, over the cap of 72; the flow never amends, so it stands.
- S2: `b27b48a` test(verify): cover close, list and whole writes of the debt log; `b9ef4eb` feat(verify): close, list and lock the debt log.
- S3: `ac9ba84` test(verify): cover finding kinds, check marks and the count rule; `c1f5fb3` feat(verify): mark checks done and choose full or scoped passes.
- S4: `aa04987` test(verify): cover retired names and removed links in living docs; `4020955` feat(verify): find retired names and removed links by machine.
- Merge of main: `a96cd25`, after #63 merged (with #64 and #65). One conflict in `skills/slice-build/SKILL.md`, the runner line, resolved by keeping main's wording and this change's stages.
- Refine before S5: plan commit `f95d7d3` docs(openspec): refine the verify plan after the merge of main (`Refine-Of: S5`), and the record of its plan gate `a3bb8f7` docs(openspec): record the plan gate of the verify refine.
- S5: `4b677cf` test(setup): cover the keys of verify and the step to version 7; `bd84da3` feat(setup): add the keys of verify and the step to version 7.
- S6: `cc3936f` test(runner): cover the base of the lead tools and the doc examples; `abb609d` feat(runner): run the lead tools with the base and the doc examples.
- S7 (text only): `0e5a991` feat(verify): run each pass with a mechanical sub-agent and readers.
- S8 (text only): `190b865` feat(code-review): split the review into a standards and a smell brief.
- S9 (text only): `3a43561` feat(verify): run the lead tools on the first pass and the doc examples.
- S10: `3f0c150` test(verify): cover the route and the outcome of a finding record; `bbebe78` feat(verify): set the route and the outcome of a finding record.
- S11 (text only): `e52b9c9` feat(verify): hold the code to the decisions and gate a changed one.
- S12 (text only): `982b44e` feat(setup): ask for the coverage, planted-bug and doc-example commands.
- S13 (text only): `c943af2` feat(verify): run up to three fix rounds with a docs writer.
- Owner's answer on the verify rules template: plan commit `59080c2` docs(openspec): add slice S14 for the verify rules template.
- S14 (text only): `410f33f` feat(setup): take the code review and unasked work out of verify rules.

## Assumptions

- S1 test writer: the project of a temporary repo is its real path with each `/` as `-` (how is a project named?); the first id is `D1` (where do ids start?); a place is `<path>:<line>[-<line>]` (what form has a place?); hashes are full or short, 7 characters or more (which hash forms count?); a lead prints `F<n>` then `D<n>` (in which order do the ids print?); times are ISO 8601 (what time form?).
- S1 code writer: a later pass is full from the merge base until S3 adds the count rule (what does a later pass read before S3?); a lead's debt entry takes the record's why as its text and its why (what text has the entry of a lead?); `findings.py` imports `debt` from its folder (how does the record tool call the debt tool?); the runner keeps exit 125 for an unknown stage, and the interface sheet was corrected to match (which exit code refuses a stage?).
- S2 code writer: the lock is `debt.lock` beside the log, outside the repo (where does the lock live?); `list` takes no lock, because each write is a rename (does a read lock?); a failure to make or open the debt folder is exit 1 (which exit for a folder that cannot be made?); `close` in a project with no debt folder is exit 2 (which exit for no log?).
- S3 test writer: `No finding.` means no record of the kind `finding` (what does an empty check print?); an `answered` record needs only a check and a why and adds no debt entry (what does an answered record need?); only `lead` and `outside` add a debt entry, whatever the type (which kinds make debt?).
- S3 count rule as written: only the last full pass counts, so once a pass is scoped every later pass is scoped. This is the owner's answer word for word, and the owner was told in the S3 message (does a scoped pass count toward the next full one?).
- S3 code writer: empty `## Leads`, `## Outside the change` and `## Answered` print `None.` (what does an empty section print?); the lock of the records is `i2c-findings.lock` at `git rev-parse --git-path`, per worktree (where does the records lock live?); the count key falls back to 3 when absent or not a whole number (what does a bad count do before S5 checks it?).
- S4 code writer: a retired name matches as written, in its own letter case, with no letter or digit right before or after it, on every line, fenced blocks too (how does a retired name match?); only inline links outside fenced blocks are read (which links count?); renames count as deletions (is a renamed doc removed?); with no `repo.adr_folder`, no ADR folder is left out (which folder holds no living doc?).
- S5 test writer: the fixtures and texts of a current file are raised to version 7 in the tests commit, as the tracking-item change did (when do the fixtures change version?); `--keys` has no line for the map `repo.verify`, so the record of version 7 adds exactly four keys (how many keys does version 7 add?); 2.5, the text "3" and `on` are no whole number (what is a whole number?).
- S5 code writer: a command of only spaces counts as empty and is refused (is a blank command empty?); the kind of the three commands reads "text that is not empty" (how is the kind named?); `hashes.txt` of record 7 equals that of record 6 at S5, because no copied example file changed then (S14 later changed the line of `examples/verify.md`).
- S6 test writer: the refusal of a lead tool with no base names `--base` (what does the refusal say?); `run doc_examples` takes no `--base` and refuses it with 125 (does the docs command take a base?); the base stands after the words after `--` (where does the base go?); the commit where the work left the default branch is kept when made (which commit is the base?).
- S6 code writer: a `git merge-base` that fails becomes a `runner:` refusal, exit 125, nothing run (what does an unknown branch do?); the log line of a lead tool holds the command with the hash (what is logged?); a base that starts with `-` on a lead tool is refused, as the session's brief asked, with no test (is a dash base refused on the lead tools?).
- S7 writer: a checkout failure stops the mechanical sub-agent, and the session asks the owner and starts it again (who handles a checkout failure?); the docs checks by machine record under `retired_name` and `removed_link` (under which checks?); `past_commits` records each `past` record as `answered` (how is an answered commit recorded?); `adr` starts only when the diff touches the ADR folder, and `verify_rules` only when `openspec/verify.md` exists (when do those readers start?); the verify-rules reader skips the code review and unasked work where the file names them (what of a file that still names them?).
- S8 writer: the CWE Top 25 of 2025 names the nine entries of the evidence file and points to MITRE's list for the rest (how much of the list is written out?); Fowler's 24 smells come from the second edition, which the session checked (which smell list?); a commit-message breach is an ordinary `finding` (what kind has a commit-message breach?).
- S9 writer: the S7 text of the verify skill already holds the later-pass, no-tool and only-leads cases (what does S9 still add?); a failing doc example cites the doc that holds it (what does a failing example cite?).
- S10 test writer: only `kept` makes debt (which outcome makes debt?); `set` changes only the field it is given, and `debt` for `kept` (what does `set` change?); route and outcome values are case-sensitive (does case count?).
- S10 code writer: `set` with neither `--route` nor `--outcome` is refused (what of an empty call?); a type outside the four is refused, and a valid `--type` with another outcome is ignored (what of a type without `kept`?); `kept` on a record with no place is refused, because the debt tool needs a place (can an answered record be kept?); a second `kept` adds no second entry (what of a repeat?).
- S11 writer: `owner` and `delegated` mark an owner answer, because the ledger tool settles a replaced owner answer only with those (who counts as the owner?); the gate reads `changed-decision` from `questions.yaml` (`phase`, `scope`, `replaces`), because `decisions.md` holds no scope (where does the gate read a changed decision?).
- S12 writer: the three questions sit in step 5 after the other command questions, as the spec says (where do the questions go?); the workspace path also writes `version: 7`, because setup writes the current version in every `i2c.yaml` it creates (which version does a workspace file get?).
- S13 writer: docs findings are those of `docs`, `retired_name` and `removed_link`, and a failing doc example stays a Fix finding (which findings go to the docs writer?); with no Docs section the docs writer gets the findings alone (what of a repo without specs?); the report commit also carries `findings.yaml`, since `set` writes it (what does the report commit hold?); `answered` closes a finding by an owner's answer, and `kept` comes only after the third round (which outcome for which answer?).
- S14 writer: the session's review removed one assumption of the writer (renumbering the checks that stay); none remains.
- Docs writer: one extra `##` section in `docs/reference/verify.md` for passes, records and the debt log (where do the new terms go?); the old Open note on a rules file with no code review and the matching question of `profiles/TEMPLATE.md` were deleted, as the migration makes that gap unreachable (does the note still hold?); `docs/research/*` and the build's "once more" lines stay, as history and as the build's own docs pass (are they stale?).

## Bugs, fix slices and leads

No bug was fixed and no fix slice was made. Leads:

- `maintainer/test_docs_checks.py`, `maintainer/test_reference_docs.py` (its `PHASES` list) and `maintainer/test_runner.py` hold the retired name `Repo checks` in fixtures, lists and comments. They are test files, which no writer of the build changes; `findings.py docs` lists them, and verify's check `retired_name` will too.
- The delta of command-runner adds `--base` to `run coverage` and `run planted_bugs`, and does not modify the main spec's requirement that refuses a base that starts with `-` "in a call that reads them". The code refuses such a base on the lead tools too, with no test. The delta could name the lead tools in that requirement.
- The debt entry of a lead, an outside item or a kept finding is written before `findings.yaml` (in `add` and in `set`). When the write of the records fails after it, the entry stays with no record that names it. No test reaches it.
- The S1 lead on `--rules none` is closed: since S7 the verify skill passes `--rules none` to `findings.py pass`, and only the tool prints the line `Verify rules: none`.
- The docstring of `maintainer/test_build_stages.py` (lines 56 to 57 at commit `4020955`, the last commit of the branch before the merge `a96cd25`) said `--stage` takes only the build stages. A test file, so no writer changed it; the merge of main deleted the file with #64, so `HEAD` holds no such line.
- The merge commit `a96cd25` holds git's two `# Conflicts:` lines in its body, a slip of the commit rules (title only); the flow never amends.
- The S1 tests commit title `b002b59` is 75 characters, over the cap of 72.

## Disputed tests

None.

## Guard tests

- S1: `test_guard_each_stage_of_the_build_is_still_taken` and `test_guard_a_stage_of_neither_phase_is_refused_and_runs_nothing` (`maintainer/test_runner.py`, class `AStageOfVerify`), guarding The runner takes the stages of verify.
- S2: 21 guards of the debt log built in S1, each failing under its break.
- S3: 9 guards of the records built in S1, each failing under its break.
- S5: `test_a_file_that_is_ahead_exits_1_writes_nothing_and_names_the_update` (`maintainer/test_migrate_config.py`, its text raised to version 8), guarding A file that is ahead.

## Base failures and checkout failures

None. No command ran in a changed form.

## Failed checks

- Whole suite and docs, after the docs commit `50c65c4`: the test command failed in one file, `maintainer/test_diagrams.py`, the guard `test_fix_round_svg_viewbox_height_under_640` (the scenario The branch SVGs stay short): the docs writer had raised the viewBox of `diagrams/fix-round.svg` from 584 to 640 for the new step of the docs writer. A fresh docs writer, started once more with the failure, tightened the spacing to 628 and kept every label; the docs commit was made again as `b4cb026`, and the test command passed after it. The check command passed both times.

None of the red checks, test locks, or test or check commands of the slices failed at a commit. Each red check failed on assertions only, with 0 errors, and each test lock held. Session reviews sent seven texts back to the same writer before a commit: S5 (the meaning of `repo.verify.full_pass_at`), S7 (nested code spans), S11 (the column `By`), S12 (`version: 7` in `CONVERT.md`), S13 (two pointers to old verify steps), S14 (renumbering against the spec) and the docs pass (the scoped pass of the example). The session also restored two out-of-scope edits: S5's edits of `skills/setup/SKILL.md` and `docs/reference/setup.md` (later carried by S12 and the docs pass) and S8's edit of `openspec/verify.md` (decided by the owner's answer on the template, built in S14).

## Stops

- 2026-12-13, before S5: the owner chose that the build waits until the tracking item change (#63) merged with config version 6. The build stopped after S4 (`4020955`) and resumed when #63 merged as `e0a62f2`; main was merged into the branch as `a96cd25`. A resume counts as a stop.
- 2026-12-13, after the merge: claims c20 (the plugin's config version is 6) and c28 (the requirement on the stages of the phase documents changed with #64) changed, and #64 brought the rule that the suite keeps no word test. The build stopped for a refine, and the owner answered to refine in the session at once.
- 2026-12-14: the refine rewrote the open slices into S5 to S13, six of them text only; the plan gate waited for the owner, who approved it with "Approve and build". The build resumed at S5.
- 2026-12-14, after S13 (`c943af2`): the docs pass waited for the owner's answer on the verify rules template (raised by the S7 writer). The owner answered "Take them out", which added the text-only slice S14 before the docs pass. The build resumed at S14.

## Project rules

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules (the `rules` block holds no `commit` section, so the defaults of the commit skill hold)

## Check command

Check command: python3 -I -B maintainer/check_tree.py, passed at each code commit and text-only commit (10 checks, 0 failed after the merge of main).

## Docs

Docs commits: `50c65c4` docs(verify): describe the passes, readers and up to three fix rounds; and, after the failed test command, `b4cb026` docs(verify): fit the fix-round diagram under its height limit.

## Numbers

| Slice | Scenarios | Tests | Seconds of its test list |
| --- | --- | --- | --- |
| S1 | 9 | 35 | 1138.5 |
| S2 | 16 | 54 | 1120.2 |
| S3 | 13 | 52 | 1162.6 |
| S4 | 7 | 31 | 938.9 |
| S5 | 12 | 53 | 148.4 |
| S6 | 3 | 12 | 147.7 |
| S10 | 3 | 15 | 147.8 |

| Stage | Seconds of the whole suite |
| --- | --- |
| Set-up | 1054.2 |
| Whole suite and docs | 149.2 |
| Whole suite and docs | 134.9 |
| Whole suite and docs | 128.8 |

The seconds of S1 to S4 and of Set-up come from the suite before the merge of main, which ran its files one after another; from S5 the suite runs them in parallel. The three runs of Whole suite and docs are the run after S13, the run after the docs commit `50c65c4` (one failed file, under Failed checks) and the run after `b4cb026` (40 files passed). The text-only slices S7, S8, S9, S11, S12, S13 and S14 have no test list.

## Fix round

Round 1 of verify run 1, after pass 1 (full, `ebe6467..fda8cd1`, `Base: origin/main`): 45 findings, 13 leads.

### Findings, routes and outcomes

- Test first, fixed: F2 (the fixture `PHASES` of `maintainer/test_reference_docs.py` named the retired stages), F7 (CWE-22: `findings.py` took a `--change` that is a path), F31 (no test set `repo.verify.full_pass_at`; two guards).
- Fix, fixed: F20 (a line of this report named a place with no commit), F23 (an unused `--root` option of `findings.py`), F29 and F34 (the docs reader's brief had no four lists of `## Docs`), F32 (the verdict missed "that is open").
- Owner, then Fix, fixed: F3, F4, F5, F6. They named two tests of `maintainer/test_start_worker.py` that another change added on `origin/main` after this branch merged it: the mechanical sub-agent diffed against the tip of `origin/main`. The owner closed them and asked to fix the brief, which now gives the merge-base commit.
- Owner, answered: F21 (a finding for each added test with no `Fails when:` line) and F22 (the test and check commands after the docs writer of a round). The owner kept both; the delta specs `test-rules` and `fix-rounds` now ask for them.
- Past commit, answered: F18 (`a96cd25`, the merge commit keeps git's `# Conflicts:` lines) and F19 (`b002b59`, a title of 75 characters). The owner kept both.
- Docs, fixed: F24, F25, F26, F27, F28, F30, F35 to F57: stale sentences in `skills/code-review/SKILL.md`, `skills/CREDITS.md`, `skills/setup/CONFIG.md`, `skills/slice-build/BRIEFS.md`, `skills/slice-build/FIX-ROUND.md`, `README.md`, `docs/reference/README.md`, `docs/reference/build.md`, `docs/reference/verify.md`, `workflow.html`, `profiles/TEMPLATE.md`, `examples/verify.md` and `openspec/verify.md` (with the hash line of `examples/verify.md` in the record of version 7). The findings of the checks `decisions` and `openspec` on stale sentences were routed to Docs with the `docs` findings at the same places.

### Commits

- `25f134d` test(verify): cover a change name that is a path and a repo's own count (`Tests-For: verify`), with the spec edits of the owner's answers and a line of `proposal.md`. Red check: the 8 tests of F7 failed on their assertions, 0 errors; the guards of F7's plain name and of F31 passed, each failing under its break.
- `3bf40c2` fix(verify): refuse a change path and read the diff from the merge base. Test lock against `25f134d`: no difference. Whole suite: 40 files passed.
- `63ad990` docs(verify): correct the stale text that verify pass 1 found. The test command and the check command ran after it.

### Questions to the owner

- Close F3 to F6 and fix the brief, or close them and change nothing: close them and fix the brief.
- Keep `a96cd25` as it is, or stop: keep it.
- Keep `b002b59` as it is, or stop: keep it.
- Keep the check for an added test with no `Fails when:` line, or take it out: keep it.
- Keep the test and check commands after the docs writer of a round, or take them out: keep them.

### Leads

F1 (D1), F8 (D2), F9 (D3), F10 (D4), F11 (D5), F12 (D6), F13 (D7), F14 (D8), F15 (D9), F16 (D10), F17 (D11), F33 (D12), F58 (D13): each stands in the debt log of the project, `<home>/.i2c/debt/<project>/debt.yaml`, as its record names.

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed at the fix commit and the docs commit (10 checks, 0 failed).

Round 2 of verify run 1, after pass 2 (full, `ebe6467..387a4f2`, `Base: origin/main`): 16 findings, 7 leads.

### Round 2: findings, routes and outcomes

- Test first, fixed: F68 (the test command failed in `test_no_old_key`, because its copy of the repo raced with a temporary file that a reader's record tool wrote; the copy helper now leaves out `*.tmp` and takes a file that vanishes during the copy), F70 (the docstring of `maintainer/test_findings.py` still named the deleted word tests of S1).
- Owner, then Test first, fixed: F61 and F62. The docs checks by machine read two test files that name the retired stage on purpose, as fixture text of the detector and as the old stage that the runner refuses. The owner asked that the docs checks skip each file that matches `repo.commands.test_files`. The delta `docs-pass` and the interface sheet of `design.md` now say so, and the ledger entry `q84` replaces the earlier answer on which files count as living docs (`q51` and `q69` kept).
- Fix, fixed: F73 (the evidence note on coverage and mutation tools named places with no commit; it now names `456779d`, the commit that its trial read), F74 (step 6 of `FIX-ROUND.md` ran the test and check commands before the docs commit), F75 (the result gate listed a replaced choice of Program design only when a criterion held), F85 (the mechanical brief had no rule for an exit 2 of `findings.py docs`).
- Owner, answered: F69 (the refusal of a `--change` that is a path, added in round 1 for F7, was unasked work). The owner kept it; the delta `finding-records` now holds the scenario "A change name that is a path is refused".
- Docs, fixed: F78, F79, F80, F81 (stale sentences in `docs/reference/verify.md`, `skills/CREDITS.md`, `skills/slice-build/SKILL.md` and `docs/reference/README.md`, and the same text in `skills/grilling/AUTONOMY.md`), and F82, F83, F84 (three claims of section 7.2 of `docs/research/code-review-with-coding-agents.md`; on the owner's answer, a dated note of 2026-12-14 at the end of the section, with the old text left as it stood).
- Answered at the pass: F59, F60, F71, F72, the committed `past` records of `a96cd25` and `b002b59`.

### Round 2: commits

- `2195b55` test(verify): skip test files in the docs checks and copy the tree (`Tests-For: verify`), with the spec edits of the owner's answers, the line of the interface sheet, and the ledger with `decisions.md`. Red check: the 6 tests of `ARetiredNameInATestFile` failed on their assertions, 0 errors; the guard `ARepoWithNoTestFilePatterns` passed, and failed under its break. The copy helper of F68 was proven under a forced race: 21 of 21 tests errored before, 21 of 21 passed after.
- `8c8c87b` fix(verify): skip test files in the docs checks and list changed picks. Test lock against `2195b55`: no difference. Whole suite: 40 files passed.
- `2adda2f` docs(verify): correct the stale text that verify pass 2 found. The test command and the check command ran after it.

### Round 2: questions to the owner

- Make the docs checks skip test files, or keep them as they are: skip test files.
- Keep the refusal of a change name that is a path and add its scenario, or take it out: keep it.
- Add a dated note to section 7.2 of the research note, or keep the note frozen: add a dated note.

### Round 2: leads

F63 (D14), F64 (D15), F65 (D16), F66 (D17), F67 (D18), F76 (D19), F77 (D20): each stands in the debt log of the project, `<home>/.i2c/debt/<project>/debt.yaml`, as its record names.

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed at the fix commit and the docs commit, and after the docs commit (10 checks, 0 failed).

Round 3 of verify run 1, after pass 3 (full, `ebe6467..26a34b5`, `Base: origin/main`): 10 findings, 6 leads.

### Round 3: findings, routes and outcomes

- Fix, fixed: F94 (the evidence note on past verify passes named lines of the archived build reports with no commit; it now names `84e30c5`, where it read the 21 archived changes), F95 (task 1.5 named no scenario; it now names the three that its deleted text test covered), F96 (the ledger entry of the slice cut still held eleven slices; the session replaced it with the fourteen slices as built, and `decisions.md` shows the change under the changes in the build), F97 (`skills/verify/SKILL.md` did not name the three findings of the added tests that the `test-rules` scenario asks for).
- Owner, answered: F93 (the rule of the mechanical brief for an exit 2 of the docs checks by machine, added in round 2, was unasked work). The owner kept it; the delta `docs-pass` now holds the scenario "A change with no Docs section at verify".
- Owner, then Test first, fixed: F98 (the requirement said that every record holds a place, while the record tool lets a record of the kind `answered` go with none). The owner named the exception in the delta `finding-records`, with the scenario "An answered record with no place"; the tests name it.
- Docs, fixed: F101, F102, F103, F104 (the claim that the session of verify runs no check, at `docs/reference/verify.md`, `skills/verify/SKILL.md`, `skills/grilling/AUTONOMY.md` and `workflow.html`). The session searched the repo for the claim first and gave the docs writer each place, so one sweep corrected every copy.
- The Delivers lines of S3, S4, S7 and S13 in `design.md` now name the eight scenarios that the three fix rounds added.

### Round 3: commits

- `4c6a16d` test(verify): pin an answered record with no place (`Tests-For: verify`), with the spec edits of the owner's answers, the Delivers lines, and the ledger with `decisions.md`. Red check: no test of the round is red; the two guards of F98 passed, and each failed under its breaks (six in all).
- `bb78776` fix(verify): name the added-test findings and the commits of records. Test lock against `4c6a16d`: no difference. Whole suite: 40 files passed.
- `4da7a91` docs(verify): correct the stale text that verify pass 3 found. The test command and the check command ran after it.

### Round 3: questions to the owner

- Keep the rule for an exit 2 of the docs checks and add its scenario, or take it out: keep it.
- Name in the requirement that an answered record may hold no place, or keep the requirement as it stands: name the exception.

### Round 3: leads

F88 (D21), F89 (D22), F90 (D23), F99 (D24), F100 (D25), F105 (D26): each stands in the debt log of the project, `<home>/.i2c/debt/<project>/debt.yaml`, as its record names.

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed at the fix commit and the docs commit, and after the docs commit (10 checks, 0 failed).

Round 4 of verify run 1, after pass 4 (full, `ebe6467..0a76b1f`, `Base: origin/main`): 6 findings, 10 leads. Pass 4 followed the third round, so each of its six findings went to the owner as one question; the owner answered each with Fix it, and that answer starts this round, outside the count of three.

### Round 4: findings, routes and outcomes

- Test first, fixed: F115 (the verdict counted only the records of the pass that just ran, so a finding that a round left open dropped out of every later report, and verify could pass with it open). The delta `finding-records` now lists each finding of an earlier pass that is still open in the report, with the scenario "A finding that an earlier pass left open"; the delta `fix-rounds` says that verify does not pass while one is open, with the scenario "A finding that a round left open". `findings.py report` prints them under `## Open from earlier passes`, and the verify skill, the fix round and the autonomy rules count them. The debt entry D33 of the lead F120, which repeated F115, is closed with it.
- Fix, fixed: F117 (a bug that a code writer listed under Bugs left waited until after the third round). It goes to the owner again after the round whose code writer listed it, as before the change. F119 (the verify skill said that a stage starts only when the stage before it is done, while the readers start beside the mechanical sub-agent). That line now names the one exception.
- Docs, fixed: F121 (a dated note of 2026-12-14 in the research note on harness primitives), F122 (the comment of the commands block of `examples/i2c.yaml` now says what the key reference says), F123 (the general command rule of setup's step 5 names the three verify commands as its exception). The docs writer also corrected the reference doc of verify where the fixes of F115 and F117 made it stale.
- The Delivers lines of S3 and S13 in `design.md` now name the two new scenarios, and the `report` line of the interface sheet names the new section.

### Round 4: commits

- `1b4216e` test(verify): list the open findings of earlier passes in the report (`Tests-For: verify`), with the two spec edits, the `report` line and the Delivers lines of `design.md`. Red check: 12 tests red on their assertions, 0 errors.
- `d1e5087` fix(verify): count open findings of earlier passes and ask bugs left. Test lock against `1b4216e`: no difference. Whole suite: 40 files passed.
- `ee99311` docs(verify): correct the stale text that verify pass 4 found. The test command and the check command ran after it.

### Round 4: questions to the owner

- After the third round, one question per open finding, Fix it or Keep it: Fix it for each of F115, F117, F119, F121, F122 and F123.

### Round 4: leads

F108 (D27), F109 (D28), F110 (D29), F111 (D30), F112 (D31), F116 (D32), F120 (D33, closed with F115), F124 (D34), F125 (D35), F126 (D36): each stands in the debt log of the project, `<home>/.i2c/debt/<project>/debt.yaml`, as its record names.

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed at the fix commit and the docs commit, and after the docs commit (10 checks, 0 failed).

Round 5 of verify run 1, after pass 5 (full, `ebe6467..07d1a30`, `Base: origin/main`): 11 findings, 7 leads. Pass 5 followed a round after the third, so each of its findings went to the owner as one question; the owner answered ten with Fix it and one with Keep it, and those answers start this round, outside the count of three. With the answers the owner asked that each debt entry name the thread of the run and the project it came from (q87 of the ledger); this round builds that too.

### Round 5: findings, routes and outcomes

- Test first, fixed: F139 (the lines of `## Open from earlier passes` named a place but not its pass or the commit at which it stood). The delta `finding-records` now says that each such finding comes with its pass and the `to` commit of that pass, and `findings.py report` ends each of those lines with `From pass <n>, to <full commit>.`
- Fix, fixed: F142 (fix round 4 added that verify has not passed before the owner answers the question on a bug left unfixed, which nothing asked for). The clause is gone: the bug still goes to the owner after its round, and the verdict of the next pass does not wait for the answer. F148 (that clause contradicted the verdict). With F142 the two agree, and the fix round, the autonomy rules and the stage Fix round of the verify skill now point to the verdict of the verify skill in place of restating it. F134 (the interface sheet of `design.md` still stated the old verdict): the session corrected the line with the spec edits of the tests commit.
- Docs, fixed: F135 (the setup reference now says that the migration to version 7 asks the three questions), F138 (the dated note of the research note on harness primitives names the commit at which its lines were read), F141 (the credits row of the code review says "the reader"), F145, F146 and F147 (the reference doc of verify: what a round takes, what goes into the report and the verdict, and the bug left in the box of stops). The docs writer also corrected the reference doc where the fixes of this round made it stale.
- Kept: F140 (`debt.py list` prints no commit), by the owner's answer; its debt entry is D44.
- The owner's requirement q87, test first: each debt entry now holds, under `found`, the project (the folder name of the main checkout, which the debt tool takes itself) and the thread of the run in the Inbox (`thread_id` and `thread_name`, which the session gives as options to `findings.py add`, `findings.py set` and `debt.py add`). The thread goes into the debt log only, and `findings.yaml` holds none. The delta `debt-log` holds the new requirement "An entry names its project and the thread of its run", with the scenarios "An entry names its project and its thread" and "An entry with no thread", and the scenario "The thread stays out of the repo". The ledger holds the owner's answer (q87) and two choices of the agent with their doubts: the project is the folder name of the main checkout (q88), and the thread comes in as two options (q89). The 42 older open entries of the log and the archived D33, all from this run, were filled in by hand, with a backup in the run folder.

### Round 5: commits

- `ac2fd83` test(verify): cover the thread of a debt entry and earlier open lines (`Tests-For: verify`), with the spec edits, the edits of `design.md` (the interface sheet, the verdict line of F134 and the Delivers lines of S1 and S2) and the ledger entries q87 to q89. Red check: 15 tests red on their assertions (17 failures with subtests), 0 errors; one guard passes.
- `bb95b99` fix(verify): name the thread in debt entries, drop the bug-left gate. Test lock against `ac2fd83`: no difference. Whole suite: 40 files passed.
- `346a335` docs(verify): correct the stale text that verify pass 5 found. The test command and the check command ran after it.

### Round 5: questions to the owner

- After pass 5, one question per open finding, Fix it or Keep it: Fix it for each of F134, F135, F138, F139, F141, F142, F145, F146, F147 and F148; Keep it for F140.

### Round 5: leads

F129 (D37), F130 (D38), F131 (D39), F132 (D40), F133 (D41), F143 (D42), F149 (D43): each stands in the debt log of the project, `<home>/.i2c/debt/<project>/debt.yaml`, as its record names.

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed at the fix commit and the docs commit, and after the docs commit (10 checks, 0 failed).

Round 6 of verify run 1, after pass 6 (full, `ebe6467..1f9dec7`, `Base: origin/main`): 2 findings, 8 leads, 2 items outside the change. Pass 6 followed a round after the third, so each of its findings went to the owner as one question; the owner answered both with Fix it, and those answers start this round, outside the count of three. With them the owner answered a third question on a wording gap that a reader noted without a record: the spec and the design said that `check_config.py --keys` lists the new keys as `not required`, while the tool prints `optional`.

### Round 6: findings, routes and outcomes

- Test first, fixed: F164 (a round that the owner's answer at the result gate starts worked on changes that had no record, so it had no record to write a route or an outcome into). The delta `fix-rounds` now says that such a change is a record of the kind `finding` of the last pass, with the check `result_gate`, that cites the owner's comment, with the scenario "A change that the owner asks for at the result gate". `findings.py` takes the check `result_gate`; the fix round writes the record before its routes, and the owner gate points there. The ledger holds the choice of the agent q90 with its doubt: such a record counts like any finding, in the count rule too.
- Docs, fixed: F163 (the stop lists of Stage 5 in the reference doc of verify still named a bug left unfixed as a stop, though since round 5 the verdict does not wait for its answer). The bug is out of the two stop lists and stays in the list of questions to the owner. The docs writer also corrected the reference doc where the fix of F164 made it stale.
- The wording gap, by the owner's answer: the delta `project-config` and the interface sheet of `design.md` now say `optional`. It held no record, so it has no route and no outcome.
- The Delivers line of S10 in `design.md` names the new scenario, and the line of the checks of the interface sheet names `result_gate`.

### Round 6: commits

- `e5c073c` test(verify): cover a result-gate change as a finding record (`Tests-For: verify`), with the spec edits, the edits of `design.md` and the ledger entry q90. Red check: 12 tests red on their assertions, 0 errors; one guard passes.
- `335899e` fix(verify): record a result-gate change with the check result_gate. Test lock against `e5c073c`: no difference. Whole suite: 40 files passed.
- `5c7eb1e` docs(verify): correct the stale text that verify pass 6 found. The test command and the check command ran after it.

### Round 6: questions to the owner

- After pass 6, one question per open finding, Fix it or Keep it: Fix it for F163 and F164; and one question on the wording `optional` against `not required`: Fix it.

### Round 6: leads

F150 (D45), F151 (D46), F152 (D47), F153 (D48), F154 (D49), F165 (D51), F166 (D52), F167 (D53); outside the change F162 (D50) and F168 (D54): each stands in the debt log of the project, `<home>/.i2c/debt/<project>/debt.yaml`, as its record names.

Project rules: i2c.yaml rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed at the fix commit and the docs commit, and after the docs commit (10 checks, 0 failed).

Round 7 of verify run 1, after pass 7 (scoped, `1f9dec7..67a4528`, `Base: origin/main`): 1 finding, 6 leads. Pass 7 followed a round after the third, so its finding went to the owner as one question, and with it two questions on leads that the readers noted; the owner answered all three with Fix it, and those answers start this round, outside the count of three.

### Round 7: findings, routes and outcomes

- Docs, fixed: F176 (the glossary said that a reader or the mechanical sub-agent writes each finding record, while the session writes the record of a change that the owner asks for at the result gate). The entry now names the session for that record.
- The leads F177 (D60) and F171 (D57), by the owner's answer: only a change to code or tests that the owner asks for at the result gate becomes a record of the check `result_gate`, as the owner gate says, and the command of that record passes no thread options, which a finding does not use. The delta `fix-rounds`, the interface sheet of `design.md`, The rounds of `FIX-ROUND.md` and the reference doc of verify say so.
- The leads F174 (D58) and F175 (D59), by the owner's answer: the test of the scenario "The keys of verify are listed" holds the word `optional` for the four keys of verify, and fails for `not required`.
- The four debt entries D57, D58, D59 and D60 are closed as fixed in the debt log.

### Round 7: commits

- `270e937` test(setup): hold the keys of verify to the word optional (`Tests-For: verify`), with the spec edit of `fix-rounds` and the two lines of `design.md`. The changed test is a guard: it passes, and its two break checks (the word `not required` in place of `optional`, and beside it) fail.
- `772de43` fix(verify): record only a code or test change at the result gate. Test lock against `270e937`: no difference. Whole suite: 40 files passed.
- `f35ef41` docs(verify): correct the stale text that verify pass 7 found. The test command and the check command ran after it.

### Round 7: questions to the owner

- After pass 7, one question on the open finding, Fix it or Keep it: Fix it for F176; and two questions on leads: Fix it for the record of a code or test change only (F177, F171), and Fix it for the word `optional` in the test (F174, F175).

### Round 7: leads

F169 (D55), F170 (D56): each stands in the debt log of the project, `<home>/.i2c/debt/<project>/debt.yaml`, as its record names. F171 (D57), F174 (D58), F175 (D59) and F177 (D60) are closed as fixed.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed at the fix commit and the docs commit, and after the docs commit (10 checks, 0 failed).

Round 8 of verify run 1, after pass 8 (scoped, `67a4528..fbe7da0`, `Base: origin/main`): 1 finding, 4 leads. Pass 8 followed a round after the third, so its finding went to the owner as one question, and with it one question on two leads; the owner answered both with Fix it, and those answers start this round, outside the count of three. The owner also wrote "This is the last pass": no pass runs after this round, and the verdict is given on the report of pass 8 with the outcomes of this round.

### Round 8: findings, routes and outcomes

- Fix, fixed: F180 (the module docstring of the record tool still said that each change that the owner asks for at the result gate is one record, while round 7 made only a change to code or tests such a record). The docstring now names `result_gate` as the check of the owner and points to The rounds of `skills/slice-build/FIX-ROUND.md`, the one home of the rule, in place of saying it again.
- The leads F181 (D62) and F182 (D63), by the owner's answer: the docstrings of `maintainer/test_finding_routes.py` and `maintainer/test_finding_records.py` say "a change to code or tests", as the requirement they name now says. The debt entries D62 and D63 are closed as fixed in the debt log.
- The answered record F179: the owner's answer of round 7 narrowed the agent's choice q90, and the ledger now holds q91, the owner's answer, which replaces q90.

### Round 8: commits

- `e7015af` test(verify): name a code or test change in the result-gate docstrings (`Tests-For: verify`), with the ledger entry q91 and the print of `decisions.md`. The edits change only docstrings, so no test went red.
- `6d265af` fix(verify): point the record tool's docstring to the rounds. Test lock against `e7015af`: no difference. Whole suite: 40 files passed.
- No docs commit: no doc was stale after the fix.

### Round 8: questions to the owner

- After pass 8, one question on the open finding, Fix it or Keep it: Fix it for F180, the docstring points to The rounds; and one question on leads: Fix it for the two test docstrings (F181, F182).

### Round 8: leads

F178 (D61): it stands in the debt log of the project, `<home>/.i2c/debt/<project>/debt.yaml`, as its record names. F181 (D62) and F182 (D63) are closed as fixed.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed at the fix commit (10 checks, 0 failed).

### Answers

- Answer: past | a96cd255a8f67827cfb22cf150ae4956f80d451d | keep | merge commit body keeps git's two Conflicts lines | 2026-12-14T09:42Z
- Answer: past | b002b592a95fd11764addc2e3c17af047a19b149 | keep | tests commit title of 75 characters, over 72 | 2026-12-14T09:42Z
