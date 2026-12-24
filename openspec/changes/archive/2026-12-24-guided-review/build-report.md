# Build report: guided-review

Base: main

- Start: 2026-12-23. The base check said `BEHIND: 1 commits of origin/main are missing`: the release commit 0.19.0, version files and changelog only.
- The claims check at the start: exit 0, no claim changed.
- The brief of each writer is a file that the writer reads as its first act, with the text of BRIEFS.md word for word.

## Slices and commits

### S1

- (a) Gate: depends on none.
- (b) Test writer: 29 tests in `maintainer/test_ship_review.py`, all red, no stub, no guard test. Added to the test list: none.
- (c) Red check by hand: the file alone gives 43 failures (subtests count apart), each an assertion on the missing command `review`; none is an import or syntax error.
- (c) Whole suite with the new tests, through the runner: 74 files pass, the new file is the only failure.
- (d) Tests commit `ca997bf7` test(ship): cover the review cut of the slices.
- (e) Code writer: `review` in `skills/slice-build/ship.py`. Break check: 9 critical tests, each red under its break, none stayed green. Departures: none. Disputed tests: none. Bugs: none.
- (f) Test lock by hand: no test file differs from `ca997bf7`.
- (g) Test list (the whole suite): 75 files pass. Check command: exit 0. Code commit `871a9a06` feat(ship): cut a built change into its review patches.

### S2

- (a) Gate: S1 is done, both boxes ticked.
- (b) Test writer: 23 tests added to `maintainer/test_ship_review.py`, all red, no stub, no guard test; no test of S1 changed. Added to the test list: none.
- (c) Red check by hand: the file alone gives the 23 new tests red on an assertion, and the 29 of S1 pass.
- (c) Whole suite with the new tests, through the runner: 74 files pass, `test_ship_review.py` is the only failure.
- (d) Tests commit `eccf4d03` test(ship): cover the docs pass, the fix rounds and --since.
- (e) Code writer: the parts `docs-pass` and `fix-<n>`, the docs patch and `--since` in `skills/slice-build/ship.py`. Break check: 5 critical tests, each red under its break, none stayed green. Departures: none. Disputed tests: none. Bugs: none.
- (f) Test lock by hand: no test file differs from `eccf4d03`.
- (g) Test list (the whole suite): 75 files pass. Check command: exit 0. Code commit `0ca80435` feat(ship): add the docs pass, the fix rounds and --since to review.

### S3

- (a) Gate: S2 is done, both boxes ticked.
- (b) Test writer: 14 tests added to `maintainer/test_ship_review.py`, 11 red and 3 guards, no stub; no test of S1 or S2 changed. Added to the test list: none.
- (c) Red check by hand: the file alone gives the 11 new tests red on an assertion, and the 3 guards and the 52 older tests pass.
- (c) Whole suite with the new tests, through the runner: 74 files pass, `test_ship_review.py` is the only failure.
- (d) Tests commit `dacca899` test(ship): cover merges and commits with no trailer in review.
- (e) Code writer, round 1: the parts `merge-<n>` and the replay of a part without what a merge brought. Test lock: clean. All 66 tests of the file and the whole suite pass on git 2.56.1. Departures: none.
- (e) Finding of the session on round 1: the replay needs git 2.43 to 2.45, and the rest of the ship tool needs 2.38. Four tests fail on git 2.39.5 (Debian 12). A fresh code writer got the finding in round 2.
- (e) Code writer, round 2: the replay merges file by file with `git merge-file` and needs git 2.38. `test_ship_review.py` and `test_ship_tool.py` pass on git 2.39.5 and 2.43.0, run by the session in containers. It also corrected the number of a merge that only an older `--since` reaches. Departures: none. Disputed tests: none. Bugs left: none.
- (f) Test lock by hand: no test file differs from `dacca899`.
- (g) Test list (the whole suite): 75 files pass. Check command: exit 0. Code commit `0e4be707` feat(ship): leave what a merge brought out of the review patches.

### S4

- (a) Gate: depends on none.
- (b) Test writer: 26 tests in `maintainer/test_ship_guide_check.py`, all red, no stub, no guard test. Added to the test list: none.
- (c) Red check by hand: the file alone gives all 26 red on an assertion on the missing command `guide-check`.
- (c) Whole suite with the new tests, through the runner: 75 files pass, the new file is the only failure.
- (d) Tests commit `0672ed35` test(ship): cover the guide check of the placement.
- (e) Code writer: `guide-check` with the checks of the placement in `skills/slice-build/ship.py`. Break check: 8 critical tests, each red under its break, none stayed green. Departures: none. Disputed tests: none. Bugs: none.
- (f) Test lock by hand: no test file differs from `0672ed35`. The new tests also pass on git 2.39.5 and 2.43.0 with Python 3.11 and 3.12.
- (g) Test list (the whole suite): 76 files pass. Check command: exit 0. Code commit `878225dd` feat(ship): check where a guide places the files of its patch.

### S5

- (a) Gate: S4 is done, both boxes ticked.
- (b) Test writer: 36 tests added to `maintainer/test_ship_guide_check.py`, all red, no stub, no guard test; no test of S4 changed. Added to the test list: `maintainer/test_ship_guide_check.py`, `maintainer/test_ship_tool.py`, `maintainer/test_ship_review.py`.
- (c) Red check by hand: the file alone gives the 36 new tests red on an assertion, and the 26 of S4 pass.
- (c) Whole suite with the new tests, through the runner: 75 files pass, `test_ship_guide_check.py` is the only failure.
- (d) Tests commit `88c7d3ff` test(ship): cover the guide check of the writing rules.
- (e) Code writer: the checks of the form of a guide and of its message, and `--later`, in `skills/slice-build/ship.py`. Break check: none asked. Departures: none. Disputed tests: none. Bugs: none.
- (f) Test lock by hand: no test file differs from `88c7d3ff`. The 62 tests of the file also pass on git 2.39.5 and 2.43.0.
- (g) Test list (the whole suite): 76 files pass. Check command: exit 0. Code commit `53e9d206` feat(ship): check the form of a guide and its message.

### S6

- (a) Gate: S1 and S5 are done, all boxes ticked. A slice of text only: no test writer, no red check, no tests commit and no test lock.
- (e) Code writer: `skills/owner-gate/REVIEW.md` and its link in `skills/owner-gate/SKILL.md`. A made-up code review and tests review, written by the text, pass `ship.py guide-check`. Departures: none. Disputed tests: none. Bugs: none.
- (e) Finding of the session on the first text: the brief named `findings.py report` with no `--pass`, which exits with a usage error, and gave the first commit of a review two meanings. The same writer corrected both and ran each command that the text names.
- (g) Check command: exit 0. The one commit `28b2e7d8` feat(owner-gate): give every guided review one form and one brief.

### S7

- (a) Gate: S3 and S6 are done, all boxes ticked. A slice of text only: no test writer, no red check, no tests commit and no test lock.
- (e) Code writer: the three reviews in `skills/owner-gate/RESULT-GATE.md`, the list `approved` in `skills/owner-gate/SKILL.md`, `ship.py review --since` in `skills/ship/SKILL.md`, the item of each review and its sender in `skills/inbox/SKILL.md`, and two phrases of `skills/CREDITS.md`. Departures: none. Disputed tests: none. Bugs: none.
- (e) Findings of the session on the first text: records that stand in no review must be named to the owner, and a session needs a way to send a patch of thousands of lines. The same writer added both; the send goes from files through `plannotator inbox call submit_guide -`. The object was built and parsed, and not sent.
- (g) Check command: exit 0. The one commit `df6713f3` feat(ship): show the final review as a code, a tests and a docs review.

### S8

- (a) Gate: S6 is done, all boxes ticked. A slice of text only: no test writer, no red check, no tests commit and no test lock.
- (e) Code writer: the section The guided review of the plan gate in `skills/owner-gate/PLAN-GATE.md`, two sentences of `skills/owner-gate/REVIEW.md` that were wrong for the plan gate, and the rule on the message of files in `skills/writing-for-owner/SKILL.md`. A made-up plan with two spec folders, written by the text, passes `ship.py guide-check --kind plan`. Departures: none. Disputed tests: none. Bugs: none.
- (g) Check command: exit 0. The one commit `1d76d7ab` feat(owner-gate): give the plan review fixed chapters and its files.

## Assumptions

### S1, test writer

- What are `from` and `to` of a part? Its first and its last commit; `from` is the tests commit, not its parent.
- What does `<n>` of a printed line count? The files as the patch holds them: a file of two parts counts twice, and the files of the change folder count under `code`.
- What are the keys of a file in `parts.json`? `path` (no prefix), `kind`, `added` and `removed`.
- Does `parts.json` list the change folder? No, it is no part.
- How do the test file patterns match? As in `runner.py`: `*` stops at a slash and `**` does not.
- What does a refusal line name? `S1`, `--out`, `--base` or the change.
- Is a relative `--out` read from the folder of the call? Yes, and a link that leads into the repo counts as inside it.
- Are names that are no plain name refused for `review`? Yes, as for the other commands.

### S1, code writer

- What does `name` of a part hold? The title of the slice in `design.md`, else in `tasks.md`, else the prefix.
- What happens to the files that an earlier run left in `--out`? A run that is not refused removes them first; a refusal leaves them.
- Is a missing `--out` folder made? Yes, only when there is something to write; an `--out` that is a file is refused.
- What with no `repo.commands.test_files`? Refused, because no file can be sorted.
- What with a base that the repo does not hold? Refused.
- How do a rename and a binary file show? A rename as a removed and an added file; a binary file with 0 lines.
- What if the commits of a slice are not in one row (S1, S2, S1)? One part S1, from before its first commit to its last, over its own files.
- Does a trailer commit that changes only the change folder still start its slice? Yes; it joins no part.

### S2, test writer

- What is a docs commit? A commit with no slice trailer whose title has the type `docs`.
- What is a report commit? A commit that changes `build-report.md` of the change; a commit of `findings.yaml` alone is none.
- What number does a fix round have with `--since`? Its number in the build.
- Does "only docs commits changed" look at the whole build with `--since`? Yes, so a file keeps one kind across reviews.
- What if a path is a test file and a named doc? The test pattern wins.
- How does a code span name a file? By the whole path from the root of the repo.
- What does a refusal of `--since` say? Its line holds `--since`.

### S2, code writer

- Which part does a commit after the last report commit join, with no report after it? The open fix round, `fix-<number of report commits>`.
- Does a fix round that changes nothing outside the change folder use up its number? Yes, and it makes no part.
- What does `name` hold for the new parts? `Docs pass` and `Fix round <n>`.
- What with a `--since` older than the first slice commit? The parts and the diff of the change folder start there, and the commits before S1 join `S1`.
- Does a docs commit of the change folder alone start `docs-pass`? No.
- What with slices added after a docs pass? The earlier docs commit joins the part before it.
- What with slice commits after a report commit? They are parts of their slice; the numbers of the fix rounds still count every report commit.
- Is a commit that adds only an owner's answer to `build-report.md` a report commit? Yes.
- Where does the Docs section end? At the next heading of the first or second level.

### S3, test writer

- What does `<n>` of `merge-<n>` count? Only the merges that make a part, in the order of the build, also with `--since`.
- Does a merge end the part it stands in? No: a slice with a merge between its commits stays one part, with one diff per file.
- What are `from` and `to` of `merge-<n>`? Both are the merge commit.
- Is a conflict solved by keeping one side solved by hand? Yes, so the owner sees that the other side was dropped.
- Does a hand edit in a file with no conflict count? Yes.
- Does a hand edit in the change folder alone make a part? No; it stands in the diff of the change folder.
- Where does `merge-<n>` stand in `parts.json`? At its place in the build; with a merge inside S1 the order is `S1`, `merge-1`.

### S3, code writer

- How do the removed lines of a conflict solved by hand show? As git's own merge holds them, both sides with their markers; with no marker (a binary file, removed against changed) from the side that was dropped.
- Which part does a commit with no trailer join straight after a merge with a hand edit? The part before the merge.
- What if a slice changes the same lines before and after a conflict solved by hand? The lines of the later commit show; in a rare case a neighbouring line that the merge brought shows too.
- What with a merge of another branch? Its commits join parts by trailer or place, and its hand edits make `merge-<n>`.
- What with a merge that `git merge-tree` cannot make? A refusal, so no partial review is written.
- Which number has a merge before S1 that only an older `--since` reaches? One after those of the build.
- What if the default branch and the start conflict inside the change folder? Its diff can show marker lines.

### S4, test writer

- Where do the faults go? To standard output, with standard error empty.
- How many lines does one misplaced file give? One, whether it is left out, listed as unplaced, or both; a wrong path gives two.
- Is a file twice in one chapter placed twice? Yes.
- What does a refusal name? The refused file.
- What does the line of a note hold? The file, and its first and last line; a note with no `side` is on the new side.
- Must a patch with bytes that are no UTF-8 be read? Yes, because `review` writes the raw bytes of git.
- Must the check run outside a git repo? Yes.
- What is the bold first line at the kind `plan`? The fixture says `The Plan review`; S5 settles it.

### S4, code writer

- What with a guide that is JSON but no object, that lacks `sections`, or that holds a value of the wrong type? A fault line and exit 1, never a traceback.
- What with a missing `unplacedFiles`, `diffs` or `notes`? Read as an empty list.
- What with a message that is no UTF-8? It cannot be read, exit 2.
- By which name does a guide place a renamed file? By its new name.
- How does a guide name a path that git quotes? By the plain path.
- What with a note whose last line is before its first, or on a side with no line? It is outside its hunk.
- Is a path in `unplacedFiles` that the patch lacks a fault? No, because no chapter places it.

### S5, test writer

- What must the bold first line of the message hold? `Code review`, `Tests review` or `Docs review`, and at the kind `plan` the word plan.
- How are the words of the overview counted? The words of the headings count, and marks such as `##` and `-` do not.
- Where does `## Your comments` end? At the next heading of the second level.
- How many lines does one list, table or block give? One.
- Is a second action item a fault? Yes; a question is no item.
- What is a Legend box? A box or a subgraph named Legend; a comment is none.
- Does a chapter with no diagram pass? Yes.
- Does `--later` lift the limit of 400 words? No.
- Do the rules of the form hold at every kind? Yes.

### S5, code writer

- Is a wrong order of the four headings, or `## Your comments` after them, a fault? No.
- Is the ending of the title checked? No, only the thread name and the colon.
- Which texts do the rules of Markdown read? The overview and the overview of each chapter.
- Is `Chapter 6` in a code span or in a quoted name a fault? No.
- When does a number start a list? A number of four or more digits is a year, and a line that goes on a paragraph starts a list only with 1.
- Is a missing part a fault? A missing title, intent or overview text is; a missing chapter diagram or chapter overview is not.
- How is a Legend box found? The word legend in the Mermaid source, outside comments, style lines and the labels of arrows.
- Does letter case count in the bold names, the headings and the phrases of the item? No.
- What is a word? A token with a letter or a digit.
- Is an action item inside a fenced block of the message counted? No.

### S6, code writer

- How do two writers that work at once draw the same map? The session writes one map file first, with boxes and arrows only.
- How does the code review name a chapter of the test review that another writer titles? By the names of the parts in `parts.json`.
- Where do the parts `docs-pass/` and `merge-<n>/` of the code patch stand? In a chapter each, after the slices.
- Which files are the plan, and which the records? Those that the Idea phase wrote are the plan, the others the records.
- What does an empty section of the overview hold? One line that says so, because a first review needs all four headings.
- When does a writer pass `--later`? When the patch was cut with `--since`.
- What holds where Plannotator's own guide brief differs? `REVIEW.md`.
- Which colours does the map take? Dark fills with bright borders, picked by the writer; the approved form names no exact value.
- What may a writer read beyond its inputs? The commits of each part, and the test files for their class names and `Fails when:` lines.
- What does a map of the docs review show? The documents and their links, marked new and changed.

### S7, code writer

- Does a fix round that changes only record files, beside a test, bring a new code review? No, when the code is approved and another review is sent; the message before the reviews names those records and says that they stand in no review.
- What with a kind that got feedback and whose files no fix changes? The session asks the owner whether its last review now stands approved. No scenario covers it.
- When do the comments take their roads? Once every review that was sent has its verdict, so one fix round serves them all.
- When is the record written and committed while the gate waits? Before the first send, and at each verdict.
- What with a restart that finds only a commit of `gates.json` unseen? Nothing is unseen.
- What with a writer that cannot pass the check? One fresh writer, then a stop with nothing sent.
- Where is the folder of a review? `<run folder>/review/<head>`.

### S8, code writer

- What is the patch of the plan review on a refine of a part-built change? The diff from the default branch, limited to the change folder and the captured files.
- Which chapter holds `.openspec.yaml`, `gates.json` and other files of the change folder? The last one, with the tasks and the evidence.
- Where does a spec folder stand that no slice delivers? After the delivered ones.
- Where do the criteria that held stand? In the message of files, which goes first.
- What does the first line of the review cover? The commits after the merge base with the default branch.
- Does `## Your comments` stand above `## Least confident` after feedback? Yes, because it is no part of the plan.

## Departures

none

## Bugs fixed

- S3, fixed before its commit: `review` needed git 2.43 to 2.45 in its first form. Repro: a part with two commits on one file, on git 2.39.5. Seam: the review cut. Now it needs git 2.38, as the rest of the ship tool does.

## Leads

none

## Disputed tests

none

## Guard tests

S3, each failed under its break and passed after the restore:

- `ACleanMerge.test_a_clean_merge_between_two_slices_stands_nowhere` guards A clean merge of the default branch.
- `ACommitWithNoTrailer.test_a_commit_after_s2_stands_under_s2` guards A commit with no trailer.
- `ACommitWithNoTrailer.test_a_commit_joins_the_part_before_it_at_each_place` guards A commit with no trailer.

## Base failures and checkout failures

none

## Failed checks

- S3, round 1, a check of the session outside the listed ones: `maintainer.test_ship_review` in a container with git 2.39.5: 4 failures, `git merge-tree failed: unknown switch X`. Not committed; fixed in round 2.

## Whole suite

- Baseline at Set-up: whole suite and check command, both exit 0.
- Whole suite and docs: the whole suite at `1d76d7ab`: 76 passed, 0 failed, 0 errored, exit 0.
- After the docs commit: 76 passed, 0 failed, 0 errored, exit 0. The check command: exit 0.

## Stops

- The session's context was compacted during S5, between the code writer's report and the code commit; the build went on from its record and needed no answer.

## Project rules

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

## Check command

Check command: python3 -I -B maintainer/check_tree.py, 11 checks, 0 failed, before each code commit

## Summaries

- slices/S1.md
- slices/S2.md
- slices/S3.md
- slices/S4.md
- slices/S5.md
- slices/S6.md
- slices/S7.md
- slices/S8.md

## Docs commit

- eb7cbaa8 docs(ship): describe the three reviews of the final review

## Numbers

| Slice | Scenarios | Tests | Seconds of its test list |
| --- | --- | --- | --- |
| S1 | 6 | 29 | 672.4 |
| S2 | 5 | 23 | 750.9 |
| S3 | 3 | 14 | 659.5 |
| S4 | 8 | 26 | 680.9 |
| S5 | 9 | 36 | 698.5 |

| Stage | Seconds of the whole suite |
| --- | --- |
| Set-up | 798 |
| Whole suite and docs | 640.1 |
| Whole suite and docs | 643.3 |

### Answers

none

## Fix round

Round 1, after verify pass 1 (full, 18 findings and 15 leads).

### Findings

| Finding | Route | Outcome |
| --- | --- | --- |
| F2: the session sends a review from its files with a script | owner | answered: keep it, and correct the rule. In the delta plannotator-inbox, Some sends stay with the session |
| F3: comments wait until every review has its verdict | owner | answered: keep it. In the delta ship-phase, The comments of a verdict wait for every verdict |
| F4: a review with feedback and no new version | owner | answered: keep the question. In the delta ship-phase, The owner settles a review that gets no new version |
| F5: a code patch of record files alone is not sent | owner | answered: keep it. In the delta ship-phase, A later review is cut into the same three reviews |
| F6: `gates.json` is committed at each write | owner | answered: keep it. In the delta ship-phase, The result record holds the approved reviews while the gate waits |
| F7: the two stops of the final review | owner | answered: keep them. In the delta ship-phase, The final review stops when a review cannot be made |
| F8: `## Your comments` stood above `## Least confident` at the plan gate | fix | fixed: it stands after the sections whose place the idea-phase spec fixes |
| F9: `guide-check` reports a badly built guide | owner, then test-first | fixed: in the delta guided-review-form, The guide check finds a guide that is badly built, with 19 tests |
| F24 to F31: docs that the change made false | docs | fixed |
| F32: the rule that the ship tool writes nothing but a fetch | owner | answered: correct the rule. In the delta ship-phase, The ship tool answers by its exit code, with one test |
| F33: the rule on how the review of a gate is sent | owner | answered: correct the rule, with F2 |

### Commits

- 65fb9688 test(ship): cover a badly built guide and what the review cut leaves alone (it also carries the spec edits of the answers)
- 203065ad fix(owner-gate): keep the least confident choices first at the plan gate
- 5632cea6 docs(ship): name the new stops and what the review cut writes

### Questions put to the owner

Eight, one for each of F3 to F7, F9 and F32, and one for F2 and F33 together. Each got the recommended answer.

### Checks

- The 20 new tests are guard tests, because the code existed. Each went red under a break of the behaviour that it names, 32 breaks in all, and the tool was put back after each.
- No test file changed after the tests commit.
- Whole suite after the fix commit: 76 passed, 0 failed, 0 errored. After the docs commit: 76 passed, 0 failed, 0 errored.

### Departures

- The code writer also changed two sentences of `docs/reference/ship.md`, which a code writer does not do in this round. The session took them out of the fix commit and gave them to the docs writer.
- The session completed one sentence of the docstring of `skills/slice-build/ship.py` itself, in the docs commit.

### Leads

- The 15 leads of pass 1 stand in the debt log, D517 to D531.
- From the test writer, with no record: `guide-check` prints a line with no name for a diff whose `file` is an empty text; it takes a chapter with no text, with no `diffs` or with `diagram` `null` as no fault; and it numbers the chapters without the entries of the wrong type.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, 11 checks, 0 failed, before the fix commit and the docs commit

### Answers

none

## Fix round

Round 2, after verify pass 2 (full, 6 findings, 2 answered records and 5 leads).

### Findings

| Finding | Route | Outcome |
| --- | --- | --- |
| F34: the review cut stops in a repo that states no test-file patterns | owner, then test-first | fixed: the session gives the patterns with `--test-files`. In the delta guided-review-form, The review cut works with no test-file patterns in the config, with nine tests |
| F41: a stop of the final review dropped the note of a review that waits | fix | fixed in `RESULT-GATE.md`, When an earlier review waits |
| F42: the rule and the texts said that only `review` adds git objects | fix | fixed in the delta ship-phase, the docstring of the tool and `docs/reference/ship.md` |
| F43: `RESULT-GATE.md` no longer said that the brief orders the load of the writing skill | fix | fixed |
| F44: a second standing rule still gave the send of a review to the Inbox tool | owner | answered: covered by the owner's answer of round 1 on F2 and F33. In the delta plannotator-inbox, The inbox skill names the tool of each harness |
| F45: the page named three openings of a message and left out that of a plan | docs | fixed |

F39 and F40 are answered records: the answers of round 1 on F7 and F5 allow what they describe.

### Commits

- 740b2066 test(ship): cover the review cut in a repo with no test-file patterns (it also carries the spec edits)
- fbfcc6bd fix(ship): cut the reviews in a repo with no test-file patterns
- 5a17b1e9 docs(ship): describe the test-file option and the message of a plan review

### Questions put to the owner

One, on F34. The answer was the recommended one: use the usual patterns of the language. F42 and F44 got no new question, because they complete two corrections that the owner had approved in round 1.

### Checks

- The nine new tests were red before the code, because the option did not exist.
- No test file changed after the tests commit.
- The session sent the code writer back once: for a key with no value, the tool named an option that it then refused. The writer checked ten cases by hand; no test covers a key with no value.
- Whole suite after the fix commit: 76 passed, 0 failed, 0 errored. After the docs commit: 76 passed, 0 failed, 0 errored.

### Leads

- The five leads of pass 2 stand in the debt log, D532 to D536.
- From the code writer, with no record: for a `repo.commands.test_files` of the wrong type, the refusal of `runner.py` says that the file names no such key.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, 11 checks, 0 failed, before the fix commit and the docs commit

### Answers

none

## Fix round

Round 3, after verify pass 3 (full, 2 findings, 1 answered record and 5 leads).

### Findings

| Finding | Route | Outcome |
| --- | --- | --- |
| F51: two texts said that the guide check proves the whole form of a guided review | docs | fixed: `docs/reference/ship.md` and `REVIEW.md` say that it covers the placement and part of the form, and `REVIEW.md`, The check, lists the rules that the writer checks |
| F54: two tests shared one `Fails when:` line | test-first | fixed: each line names its own wrong behaviour |

F50 is an answered record: the owner's answer on F34 allows what it describes.

### Commits

- a0c81115 test(ship): tell the two refusals of the review cut apart (it also carries `decisions.md`, printed again)
- 6c37e877 docs(ship): say which rules of the form the guide check leaves to the writer

There is no fix commit: no finding asked for a change of behaviour.

### Decisions

The owner's answers of rounds 1 and 2 on F5, F7, F9 and F34 changed four decisions of the plan. The log had not marked them as replaced. The session recorded four replacements, and `decisions.md` shows them under Changed in the build.

### Questions put to the owner

None.

### Checks

- Three breaks of the code proved the two new `Fails when:` lines, and the tool was put back with no difference.
- The writer of the docs compared the list in `REVIEW.md` with the check functions by reading. A scratch guide that broke many of the listed rules passed the check, as the text now says; it did not try each rule.
- The session changed one help line of `ship.py guide-check` itself, in the docs commit, because it made the same claim as F51.
- Whole suite after the docs commit: 76 passed, 0 failed, 0 errored.

### Leads

The five leads of pass 3 stand in the debt log, D537 to D541.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, 11 checks, 0 failed, before the docs commit

### Answers

none

## Fix round

After verify pass 4 (scoped, 1 finding and 4 leads). No writer started: the one finding is a failure that the default branch has too, and the owner keeps it out of this change.

### Findings

| Finding | Route | Outcome |
| --- | --- | --- |
| F59: a test of the hook at the end of a session fails when the computer is very busy | owner | kept: it is fixed on its own later, and stands in the debt log |

### Commits

- 2a93b723 docs(openspec): show the changed decision on how the review cut sorts files

### Questions put to the owner

One, on F59: fix the test later, or in this change. The answer was the recommended one: fix it later, outside this change.

### Checks

- Full test run of pass 4: 75 passed, 1 failed. The failed test gives the hook 15 seconds to read 30 messages. It read 23 in the checkout and 28 on a clean default branch, with a load average of 60 to 100 on 16 cores.
- The change touches neither the test nor the hook. With less load the whole test file passed again: 43 tests, 0 failed.

### Decisions

F56 is corrected: the decision on how the review cut sorts files now holds the owner's answer on F34. Two doubts of replaced decisions still stand, though the list no longer shows them: a doc that the design names with no code span can land in the code review, and the first review of a very small change still needs 200 words.

### Leads

The four leads of pass 4 stand in the debt log, D542 to D545. F56, D543, is corrected as said above.

Project rules: i2c.yaml repo.rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, 11 checks, 0 failed, before the commit

### Answers

- Answer: base | 5781dae5ba69a0324458960d23a46d8151f586cc | keep | maintainer/test_context_capture.py, WidenedBudgetTest: the list of read messages stops before the 30th on a busy computer | 2026-12-24T05:36Z
