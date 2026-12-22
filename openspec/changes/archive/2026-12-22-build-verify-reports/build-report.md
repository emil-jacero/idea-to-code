# Build report: build-verify-reports

Base: main

## Slices and commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1 The summary of a finished slice goes out | `dc6fa923` test(context): cover the summary of a finished slice | `e900b2a7` feat(context): send the summary of a finished slice |
| S2 The limits of a summary | `bedc2fa1` test(context): cover the limits of a slice summary | `3b26d5fa` feat(context): refuse a slice summary that breaks a limit |
| S3 The slice diagram | `787b05d3` test(context): cover the diagram of the slices | `a99842fc` feat(context): draw the slices of a change in build messages |
| S4 The quiet build (text only) | none | `52767a0d` feat(slice-build): send a checked summary of each finished slice |
| S5 The plain explanation of a finding | `4943c2e6` test(findings): cover the plain explanation of a finding | `beba05e9` feat(findings): require a plain explanation for each finding |
| S6 The explained file of a pass | `17d72d40` test(findings): cover the explained file of a pass | `353a5355` feat(findings): print the explained file of a pass |
| S7 The explained verify (text only) | none | `26eb971f` feat(verify): show each pass as an explained file |

Docs commit: `67abf04e` docs(reference): describe slice summaries and explained files (`docs/reference/build.md`, `docs/reference/README.md`, `docs/reference/verify.md`, `docs/reference/ship.md`).

## Summary files of the slices

None. This build ran with the skills of release 0.17.0, which send one line for each finished slice; the drafter and its files `slices/S<n>.md` come with this change, and the first build after its release writes them.

## Stops of the build

None.

## Bugs fixed

None.

## Disputed tests

None.

## Failed checks

None: no red check, test lock, test list, test command or check command failed.

## Base failures and checkout failures

None.

## Leads

- The tests of slice S1 stand in a new file, `maintainer/test_context_send_slice.py`, and not in `maintainer/test_context_send.py` as task 1.1 named it: that file alone takes close to ten minutes, and the new tests run in under a minute on their own.
- Slice S3 also makes the word `slice` read the sections of `tasks.md` as the slices of a change with no `## Slices` section, which the scenario "A change with no Slices section" needs and no task named.
- Slice S7 also corrected `skills/grilling/AUTONOMY.md`, which still said that the session shows the report of a pass word for word; no task named it.
- A slip of the session: a wait loop with `pgrep -f` matched its own command line, so the first try of the test list of S1 never started; it was stopped and the list run again.

## Guard tests

- S2: 5, the edges inside a limit (250 words of prose, a run of marks that is no word, one diagram and one snippet of 15 lines, one diagram beside a snippet, a snippet of 15 lines).
- S3: 2, the opener of a change with no Slices section keeps the six stages.
- S5: 12: 2 of a lead with no plain explanation, and 10 of the critical requirement "A record from before the change still prints", each red under a break of the test writer and of the code writer.

## Break checks of the critical behaviours

- "A record from before the change still prints": the tests of `TheReportOfAnOlderFile` and `AnOlderRecordGetsItsOutcome` (S5) and of `TheExplainedFileOfAnOlderFile` (S6); each red under at least one break.
- "The explained file shows code lines only from files of the repo": the tests of `APlaceThatLeavesTheRepo`, `APlaceWithAnAbsolutePath`, `AFileThatTheCommitDoesNotHold` and `ALinePastTheEndOfTheFile` (S6); each red under at least one break.

Project rules: i2c.yaml repo.rules (commit titles only, a scope always), AGENTS.md ## Text rules.
Check command: `python3 -I -B maintainer/check_tree.py`, 11 checks, 0 failed, at every code commit.

## Slices in detail (assumptions, added tests, break checks)


### S1: The summary of a finished slice goes out

- (a) Gate: depends on none.
- (b) Test writer: 23 tests in the new file `maintainer/test_context_send_slice.py`, every scenario of the slice and the Done when line mapped. No stub, no guard test.
  - Added to the test list: `maintainer/test_context_send_slice.py` (the new file).
  - Assumption: the tests go into a new file and not into `maintainer/test_context_send.py` as task 1.1 names it, on the session's order, because that file alone takes close to ten minutes. Question answered: where do the tests go?
  - Assumption: a run needs a thread and a started build before `slice`. Question answered: what does a run need before `slice`?
  - Assumption: the first line in bold is the first line that is not blank, starts and ends with `**` and holds the slice name. Question answered: what is the first line in bold?
  - Assumption: the progress line is the last line that is not blank. Question answered: where does the progress line stand?
  - Assumption: with `--print`, with the switch off and with no session, the test checks the summary text and the progress line, and not the first line. Question answered: how is the printed body checked?
  - Assumption: the refusal of Plannotator in the test is `session_mismatch`, which the command does not retry. Question answered: which refusal does the test use?
  - Too vague to test: which `S<n>` the progress line names when a later slice is finished too; whether `slice` needs a thread and how it fails with none; which cause wins when a call has two; the wording of "not finished".
  - Departures: none.
- (c) Red check, by hand, with the new file run alone (`python3 maintainer/run_tests.py test_context_send_slice`): 23 tests, 23 red, each on an assertion of its scenario (the word `slice` does not exist).
- (d) Tests commit: `dc6fa923` test(context): cover the summary of a finished slice.
- (e) Code writer: the new module `skills/context/context_slices.py` (the read of the slices, moved from `context-send.py` unchanged); the word `slice` in `skills/context/context-send.py`; the docstring and `skills/context/REFERENCE.md`. Task 1.1 was done at the tests commit.
  - Assumption: the progress line names the slice of the message, not the highest finished slice. Question answered: which `S<n>` does the progress line name?
  - Assumption: `slice` needs a thread only when it sends; print, the switch off and no session need none, as `say` does. Question answered: does `slice` need a thread?
  - Assumption: the causes are checked in the order no slice of the change, an open task, a missing file. Question answered: which cause comes first?
  - Assumption: a change with no readable slices counts as no slice of the change, with `none` as its list, exit 1. Question answered: what does a change with no slices give?
  - Assumption: with the switch off the body is printed in the form of `--print`. Question answered: what does the switch off print?
  - Assumption: the first line is `**Slice S<n> is finished. Nothing is asked.**`. Question answered: what does the first line say?
  - Assumption: the word takes no `--reply-to`, `--attach` or `--pull`, because the interface sheet lists only `--run` and `--print`. Question answered: which options does `slice` take?
  - Departures: none. Disputed tests: none. Bugs: none. Breaks: none (no critical behaviour in the slice).
- (f) Test lock, by hand: no test file differs from `dc6fa923`.
- (g) Test list (the whole suite with the added file): 65 passed, 0 failed. Check command: 11 checks, 0 failed.
- (g) Code commit: `e900b2a7` feat(context): send the summary of a finished slice.
- A slip of the session: a wait loop matched its own command line with `pgrep -f`, so the first try of the test list of (g) never started; the loop was stopped and the run made again.

### S2: The limits of a summary

- (a) Gate: depends on S1, whose boxes are all ticked.
- (b) Test writer: 14 new tests in 7 classes in `maintainer/test_context_send_slice.py`; every scenario and the Done when line mapped. No stub.
  - Guard tests (5), the edges inside a rule, which send as the code before the change does: `test_250_words_of_prose_are_sent`, `test_a_run_of_marks_with_no_letter_or_digit_is_no_word` (A summary of 251 words of prose); `test_250_words_with_one_diagram_and_one_snippet_of_15_lines_are_sent_whole` (A diagram and a snippet are not counted); `test_one_mermaid_block_and_one_snippet_are_no_two_diagrams` (Two diagrams); `test_a_snippet_of_15_lines_is_sent` (A snippet of 16 lines).
  - Assumption: fence lines are no prose. Question answered: are the fence lines prose?
  - Assumption: a refusal line names its limit and its count as numerals (250 and 251; 15 and 16), and the diagram and snippet lines name 1 or one and 2 or two. Question answered: how does a line name its limit and count?
  - Assumption: the `Departures:` line is prose and counts toward the 250. Question answered: does that line count?
  - Assumption: a block with a bare fence is a snippet. Question answered: is a bare fence a snippet?
  - Too vague to test: a `Departures:` line inside a fenced block; an indented `Departures:` line; `~~~` fences; a diagram of more than 15 lines; the exact wording of each line.
  - Departures: none.
- (c) Red check, by hand, the file run alone: 37 tests, 9 red on an assertion of their scenario, 5 guards that pass, the 23 tests of S1 pass.
- (d) Tests commit: `bedc2fa1` test(context): cover the limits of a slice summary.
- (e) Code writer: `check_summary` and its four limits in `skills/context/context_slices.py`; the refusal in `slice_message` of `skills/context/context-send.py`; the docstrings and `skills/context/REFERENCE.md`. Task 2.1 was done at the tests commit.
  - Assumption: a `Departures:` line inside a fenced block is no prose and does not count. Question answered: does a line inside a block count?
  - Assumption: the line must start with `Departures:` at its first column; an indented one does not count. Question answered: does an indented line count?
  - Assumption: `~~~` is a fence as for `context_slices.read`; an unclosed fence runs to the end of the text; a fence line may be indented. Question answered: what is a fence?
  - Assumption: a diagram is a block whose info string starts with `mermaid`, in any case; a bare fence is a snippet. Question answered: what is a diagram?
  - Assumption: a diagram has no line limit; the line of the snippets names the longest snippet; blank lines count. Question answered: which blocks have a line limit?
  - Assumption: the words of the `Departures:` line count as prose. Question answered: does the line count toward the 250?
  - Departures: none. Disputed tests: none. Bugs: none. Breaks: none.
- (f) Test lock, by hand: no test file differs from `bedc2fa1`.
- (g) Test list (the whole suite with the added file): 65 passed, 0 failed. Check command: 11 checks, 0 failed.
- (g) Code commit: `3b26d5fa` feat(context): refuse a slice summary that breaks a limit.

### S3: The slice diagram

- (a) Gate: depends on S1, whose boxes are all ticked.
- (b) Test writer: 11 new tests in `maintainer/test_context_send_slice.py`; every scenario and the Done when line mapped. No stub.
  - Guard tests (2), the opener of today kept for a change with no Slices section: `test_a_design_with_no_slices_section_keeps_the_six_stages_with_intake_current` and `test_a_change_with_no_design_keeps_the_six_stages_with_intake_current` (The build of a change with no Slices section opens).
  - Assumption: done and current are told apart by the fills of the diagram of the stages, `#d4edda` and `#fff3cd`; no mark is no fill. Question answered: how do the tests read a mark?
  - Assumption: a box label holds `S<n>` and the title of its heading. Question answered: what is its number and its name?
  - Assumption: `slice S1` in a change with no Slices section counts the sections of `tasks.md` as slices, as the small-change rule of the build does, so the progress line is `S1 of 2 done · 3/5 tasks`; the code of S1 refuses that case today, so the code writer changes it. Question answered: what is a slice of a small change?
  - Assumption: the opener of a build marks only finished slices, and none as current. Question answered: does the opener mark a current slice?
  - Too vague to test: the total of the progress line of a small change (taken from the small-change rule).
  - Departures: none.
- (c) Red check, by hand, the file run alone: 48 tests, 9 red on an assertion of their scenario, 2 guards that pass, the 37 tests of S1 and S2 pass.
- (d) Tests commit: `787b05d3` test(context): cover the diagram of the slices.
- (e) Code writer: `read_or_sections`, `diagram` and `finished` in `skills/context/context_slices.py` (with `read` split into helpers, its behaviour the same); the diagram in `slice_message` and in the opener of a build in `stage()` of `skills/context/context-send.py`; the docstring and `skills/context/REFERENCE.md`. Task 3.1 was done at the tests commit. `_checklist` is unchanged.
  - Assumption: in a box label a double quote becomes a single quote and square brackets become round ones, so the Mermaid label stays valid. Question answered: what of a title that holds `"` or `[ ]`?
  - Assumption: the opener marks only finished slices (at least one box, every box ticked) and none as current. Question answered: which slices does the opener mark?
  - Departures: none. Disputed tests: none. Bugs: none. Breaks: none.
- (f) Test lock, by hand: no test file differs from `787b05d3`.
- (g) Test list (the whole suite with the added file): 65 passed, 0 failed. Check command: 11 checks, 0 failed.
- (g) Code commit: `a99842fc` feat(context): draw the slices of a change in build messages.

### S4: The quiet build (text only)

- (a) Gate: depends on S1, S2 and S3, whose boxes are all ticked.
- A slice of text only: one writer with the brief for a slice of text only; no tests commit.
- (e) Writer: the drafter and its brief (`skills/slice-build/SKILL.md` (g), `BRIEFS.md` `## Drafter`), the summary file on the next commit ((d) and (g)), a quiet build, a refused summary (`FAILURES.md`), the summary of a slice of text only (`NO-SPECS.md`), the last summary and the hand-over (`AFTER-LAST-SLICE.md`), the drafter in `skills/grilling/MODELS.md`, the form of the hand-over (`skills/writing-for-owner/MESSAGES.md`, `SKILL.md`), the message of a finished slice (`skills/inbox/SKILL.md`), the line on summaries in a new design (`skills/idea/WRITE.md`). Sizes: `skills/slice-build/SKILL.md` 17,554 bytes, `skills/inbox/SKILL.md` 18,281 bytes.
  - Assumption: the inbox skill does not name the limits of a summary; they stay in writing-for-owner, and the inbox skill points to `context-send slice`. Question answered: where do the limits stand?
  - Assumption: the drafter's brief takes the commits, the design block and the build-record lines of the slice from placeholders that the session fills. Question answered: how does the drafter get its slice facts?
  - Departures: none.
- Check command and the tests that read skill files (`test_reference_docs`, `test_reference_tree`, `test_skill`): pass.
- Commit: `52767a0d` feat(slice-build): send a checked summary of each finished slice (Text-Only: S4).

### S5: The plain explanation of a finding

- (a) Gate: depends on none.
- (b) Test writer: 31 new tests in `maintainer/test_finding_records.py`; every scenario mapped, and the Done when line through them. No stub. Task 5.4: a plain explanation added to the finding records of the existing tests in `maintainer/test_finding_records.py`, `maintainer/test_findings.py`, `maintainer/test_finding_routes.py` and `maintainer/test_ship_tool.py`; `maintainer/test_docs_checks.py` writes no finding and is unchanged.
  - Guard tests (12): `ALeadWithNoPlainExplanation` (2 tests; A lead with no plain explanation); `TheReportOfAnOlderFile` (5 tests; The report of an older file) and `AnOlderRecordGetsItsOutcome` (5 tests; An older record gets its outcome), both of the critical requirement "A record from before the change still prints". Break check of the ten critical guards: four breaks of `findings.py`, each guard red under at least one, the file restored after each.
  - 115 existing tests are red only because their calls give the new option `--plain`; a run with `add` taking and ignoring the option made each of them pass.
  - Assumption: the text of `--plain-file` is compared with the file after stripping both ends. Question answered: is the file text kept as it is?
  - Assumption: a file of only spaces is an empty explanation. Question answered: is a blank file empty?
  - Assumption: a folder is a file that cannot be read. Question answered: does a folder count?
  - Assumption: "equal to its why" is an exact match. Question answered: how is equality read?
  - Assumption: the rule holds for each of the 23 checks. Question answered: is it a rule over every check?
  - Too vague to test: whether the text is kept trimmed; equality with spaces or case at the ends; a relative `--plain-file` path; the wording of the refusals; whether `report` prints the plain text.
  - Departures: none.
- (c) Red check, by hand, the file run alone: 19 new tests red on an assertion of their scenario (the option is unknown, or a finding with none is taken), 12 guards pass.
- (d) Tests commit: `4943c2e6` test(findings): cover the plain explanation of a finding.
- (e) Code writer: `--plain` and `--plain-file` of `add`, `plain_text` and the field `plain` in `skills/slice-build/findings.py`, with its docstring. Tasks 5.1 and 5.4 were done at the tests commit.
  - Assumption: the text of `--plain` is stripped before it is kept and compared with the why. Question answered: how are the edges of the text treated?
  - Assumption: a record of another kind with no plain explanation gets no `plain` key, not a null. Question answered: what does a record with none hold?
  - Assumption: the refusals run in the order both options, the read of the file, empty, equal to the why, a finding with none (after the check of `--cites`). Question answered: which refusal comes first?
  - Breaks: the ten tests of `TheReportOfAnOlderFile` and `AnOlderRecordGetsItsOutcome`, two breaks (a read of `record["plain"]` in `line_of`; a refusal of a record with no `plain` in `set_record`); each test red under its break; the file restored from a copy and compared with `cmp`.
  - Departures: none. Disputed tests: none. Bugs: none.
- (f) Test lock, by hand: no test file differs from `4943c2e6`.
- (g) Test list (the whole suite): 65 passed, 0 failed. Check command: 11 checks, 0 failed.
- (g) Code commit: `beba05e9` feat(findings): require a plain explanation for each finding.

### S6: The explained file of a pass

- (a) Gate: depends on S5, whose boxes are all ticked.
- (b) Test writer: 43 new tests in `maintainer/test_finding_records.py` (one with two subtests); every scenario and both halves of the Done when line mapped. No guard test.
  - Stub: the subcommand `explain` in `build_parser` and `run` of `skills/slice-build/findings.py`, and `explain()` that raises "not implemented".
  - Added to the test list: `maintainer/test_finding_routes.py`, `maintainer/test_ship_tool.py`, `maintainer/test_docs_checks.py` (the record lines that `explain` reuses, and the parser and dispatch that the stub touched).
  - Assumption: each code line starts with its number and ends with its text; the block uses backticks and is the only fenced block of the section. Question answered: how are code lines numbered?
  - Assumption: a longer place shows the first forty lines of its window, the window being the cited lines with three before and after; a window of 40 shows whole with no note, one of 41 shows forty and the note. Question answered: what does at most forty count?
  - Assumption: the note says "left out"; the sentence of an unreadable place says "could not be read" or "cannot be read"; the sentence of the route docs names "docs writer" and "fix round". Question answered: what words do the notes use?
  - Assumption: the line of the checks with no finding is the one line outside code blocks that says "no finding". Question answered: how is that line found?
  - Assumption: the open findings of earlier passes and the leads each stand under one heading of their own. Question answered: how are the groups found?
  - Assumption: line 0, a path that leaves the repo from a folder (`src/../../x`) and a path that names a folder of the commit are places whose lines cannot be read. Question answered: which places cannot be read?
  - Too vague to test: the check in plain words in a heading; the sentence of an outcome and of the routes other than docs; a range that runs past the end; the order of the groups after the findings.
  - Departures: none.
- (c) Red check, by hand, the file run alone: 44 failures, each on the stub's "not implemented" (42 on the expected exit 0 and empty error, 2 on the expected exit 2 of an unknown pass); no test that existed before fails.
- (d) Tests commit: `17d72d40` test(findings): cover the explained file of a pass.
- (e) Code writer: the command `explain` in `skills/slice-build/findings.py` (the stub replaced), with the helpers `check_words`, `place_range`, `blob_lines`, `code_lines`, `explained_record` and the sentences of the routes and the outcomes, and the docstring. Code lines come from `git cat-file blob <to>:<path>`; an absolute path, a NUL, or a path whose normal form leaves the repo is refused before any read; the working tree is never read. Task 6.1 was done at the tests commit.
  - Assumption: the checks with no finding are named in plain words from a table of the tool. Question answered: how is a check named?
  - Assumption: leads, outside items and answered records get no code lines; findings and open findings of earlier passes do. Question answered: which records show code lines?
  - Assumption: a range that ends past the end of the file prints the sentence that the lines could not be read. Question answered: what of a range past the end?
  - Assumption: a record with no place shows no code lines and no sentence. Question answered: what of a finding with no place?
  - Assumption: an outcome sentence wins over a route sentence when the record holds both. Question answered: which sentence stands?
  - Breaks: the tests of `TheExplainedFileOfAnOlderFile`, `APlaceThatLeavesTheRepo`, `APlaceWithAnAbsolutePath`, `AFileThatTheCommitDoesNotHold` and `ALinePastTheEndOfTheFile`: nine breaks; each test red under at least one; the file restored from a copy and compared with `cmp`.
  - Departures: none. Disputed tests: none. Bugs: none.
- (f) Test lock, by hand: no test file differs from `17d72d40`.
- (g) Test list (the whole suite with the three added files): 65 passed, 0 failed. Check command: 11 checks, 0 failed.
- (g) Code commit: `353a5355` feat(findings): print the explained file of a pass.

### S7: The explained verify (text only)

- (a) Gate: depends on S5 and S6, whose boxes are all ticked.
- A slice of text only: one writer with the brief for a slice of text only; no tests commit.
- (e) Writer: `--plain` and the rule of the plain explanation in the part that every brief shares (`skills/slice-build/READERS.md`); the explained file after each pass (`skills/verify/SKILL.md`, kept as `<run folder>/explained/pass-<n>.md`); `--plain` on the add lines and the message at the end of a round (`skills/slice-build/FIX-ROUND.md`); the forms of the end of a fix round and of the message after a pass (`skills/writing-for-owner/MESSAGES.md`); `--plain` on the add lines of `merge` and `host_check` (`skills/ship/FAILURES.md`); the explained file and the summaries of the slices before the final review (`skills/ship/SKILL.md`); the file whose show starts the result gate (`skills/owner-gate/RESULT-GATE.md`); and, beyond the tasks, the same rule in `skills/grilling/AUTONOMY.md`. Sizes: `skills/verify/SKILL.md` 15,190 bytes, `skills/ship/SKILL.md` 19,638 bytes.
  - Assumption: the explained file of a pass is kept at `<run folder>/explained/pass-<n>.md` in every file. Question answered: where is the print kept?
  - Departures: none.
- Check command and the tests that read skill files: pass.
- Commit: `26eb971f` feat(verify): show each pass as an explained file (Text-Only: S7).


## Whole suite and docs

- The whole suite before the docs pass: 65 passed, 0 failed. After the docs commit: 65 passed, 0 failed. The check command: 11 checks, 0 failed.
- Docs writer assumptions: the section on the slice summary stands under Stage 4 of `docs/reference/build.md`, beside the code commit; the plain explanation stands under the records section of `docs/reference/verify.md`.

## Numbers

| Slice | Scenarios | Tests | Seconds of its test list |
| --- | --- | --- | --- |
| S1 | 18 | 23 | 849.7 |
| S2 | 14 | 14 | 739.9 |
| S3 | 10 | 11 | 839.9 |
| S5 | 11 | 31 | 828.9 |
| S6 | 14 | 43 | 776.9 |

| Stage | Seconds of the whole suite |
| --- | --- |
| Set-up | 711.9 |
| Whole suite and docs | 781.7 |
| Whole suite and docs | 808.1 |

## Fix round

### Round 1, after verify pass 1

Pass 1 recorded 16 findings and 9 leads. Routes and outcomes:

- F1 and F2 (route owner): the brief of the readers asks for a plain explanation on leads and outside items too, and the tool checks one on every kind. The owner answered "Yes, keep it as built"; the delta specs of `finding-records` and `verify-passes` now ask for it. Outcome: answered.
- F12 (route test-first): the progress line counted only the boxes of the sections of slices. Tests commit `b5b571ab` test(context): cover the counts of the whole task file (three red tests); fix commit `31adbf1c`. Outcome: fixed.
- F13 (route fix): the commit that carries the summary of the last slice. The decision was replaced to say what the approved spec says (the docs commit, or the commit of the build report when no doc changed), and `AFTER-LAST-SLICE.md` no longer says the report is committed alone. Fix commit `31adbf1c`. Outcome: fixed.
- F14 (route fix): the summary of the slice before a slice of text only now rides on that slice's one commit (`SKILL.md` (g), `NO-SPECS.md`). Fix commit `31adbf1c`. Outcome: fixed.
- F11 and F16 to F25 (route docs): the glossary term Stage opener, the fourth word `slice` of the send command in five docs, the status `withdrawn` that `slice` writes, the explained file in place of the report in three places, and the commit of the build report. Docs commit `93e3e47b`. Outcome: fixed.
- Leads F3 to F10 and F15: in the debt log as D370 to D378.

Commits of the round: `b5b571ab` (tests), `31adbf1c` (fix), `93e3e47b` (docs). The whole suite: 65 passed after the fix commit and after the docs commit; the check command: 11 checks, 0 failed.

Assumptions of the writers:

- Test writer: a section `## 3.` that the design does not hold is no slice, so `<total>` stays the number of slices; the counts follow `openspec instructions apply`. Question answered: what does the line count?
- Code writer: `count_all` counts every box line of `tasks.md`, also inside a code fence. Question answered: does the count skip fences?
- Docs writer: the glossary entry Stage opener was widened, not renamed. Question answered: which text changes for F11?
- Docs writer: the old example "Report of verify, pass 1" of `MESSAGES.md` was removed, as no doc uses `verify-report.md` any more. Question answered: keep it as a second form?

Lead found by the test writer, D379 in the debt log: the reader of the sections of `tasks.md` does not end a section `## <n>.` at a later `## ` heading with no number, so a box under such a heading counts for the slice before it.

### Round 2, after verify pass 2

Pass 2 recorded 13 findings, 1 answered record, 8 leads and 1 item outside the change. Routes and outcomes:

- F26 (route owner): a slice whose section of `tasks.md` holds no box never counts as finished, as the checklist of the thread already counts it. The owner answered "Yes, keep it as built"; the delta spec `context-send` now holds the scenario `A slice with no task box` and the words "has a box and every box ticked" in the requirement of the slice diagram. Guard tests in tests commit `42302255` test(context): cover a slice with no task box, each shown red under a break of the code and green again. Outcome: answered.
- F36 and F37 (route fix): the drafter brief called an assumption of a writer a departure, against the glossary term Departure. Fix commit `42017a81`. Outcome: fixed.
- F38 and F40 to F48 (route docs): the commit that carries a slice summary, the Stage 4 table of the build reference, the summary line of the Slices section in the Idea reference, the build report and the explained file in `workflow.html`, the lead note of the context skill, the plain explanation on leads in the verify reference and the docstring of `findings.py`, the status `withdrawn` of `slice` in the docstring of `context-send.py`, and the exits of `slice` in the context design. Docs commit `08920977`. Outcome: fixed.
- F39: the answer of the owner on F1 and F2, recorded as answered by the decisions check.
- Leads F27 to F34 and outside item F35: in the debt log as D380 to D388.

Commits of the round: `42302255` (tests), `42017a81` (fix), `08920977` (docs). The whole suite: 65 passed after the fix commit and after the docs commit; the check command: 11 checks, 0 failed.

Assumptions of the writers:

- Test writer: a `tasks.md` with no section `## 2.` while the design holds S2 is refused as not finished, not as no slice. Question answered: which refusal does a missing section get?
- Docs writer: the Stage 4 table names the drafter, the summary file and the message under "Comes out". Question answered: where does the table show the drafter?
- Docs writer: the example of `workflow.html` names `slices/S2.md` on the commit of the report, as it has two slices and no docs commit. Question answered: which summary does that commit carry?

### Round 3, after verify pass 3

Pass 3 recorded 10 findings, 2 answered records and 9 leads. Routes and outcomes:

- F49, F50 and F62 (route owner): the scenario `A departure is named` of the delta spec `slice-build` had the line on departures name an assumption of the code writer, while the glossary term Departure and the drafter brief after round 2 name only a decision that a writer replaced. The owner answered "Only real departures"; the scenario now names a replaced decision and no assumption. Fix commit `b4e04487`. Outcome: answered.
- F64 (route fix): the brief of the readers and `findings.py` called the person a plain explanation is written for "the reader", a glossary term for a sub-agent of verify. Fix commit `b4e04487`. Outcome: fixed.
- F69 (route fix): the whole suite of the mechanical checks failed in one test of the tree copy, on a temporary file of a `findings.yaml` write that a reader made while the suite copied the tree. No code of the change caused it. The whole suite passed 65 of 65 at `b4e04487` and at `c52892f4`, with no other writer; the race is lead D398, and pass 4 starts its readers only after the suite. No commit changed code for it. Outcome: fixed.
- F63 and F65 to F68 (route docs): the line on departures and the stops of Stage 4 in the build reference, and the exits of `slice` in the reference of the context skill and in the reference README; with them three looser places (the opener of a build in `MESSAGES.md`, the plain explanation of a host check in the Ship reference, and the forms that `writing-for-owner` names). Docs commit `c52892f4`. Outcome: fixed.
- F60 and F61: the answers of the owner on F26 and on F1 and F2, recorded as answered by the decisions check.
- Leads F51 to F59: in the debt log as D389 to D397.

Commits of the round: `b4e04487` (fix), `c52892f4` (docs). The whole suite: 65 passed after the fix commit and after the docs commit; the check command: 11 checks, 0 failed.

Assumptions of the writers:

- Code writer: the plan and decision records of the change keep their own wording of "reader". Question answered: do the files of the change folder change too?
- Docs writer: the glossary entry Slice summary and the proposal keep "each departure from the plan", which the term Departure already narrows. Question answered: do those two change?

### Round 4, after verify pass 4, on the owner's answers

Pass 4 recorded 3 findings, 3 answered records and 7 leads. After the third round, each open finding went to the owner, who answered "Fix it" for each:

- F79 (route fix): the requirement of the plain explanation in the delta spec `finding-records` said "for a reader who has not seen the code", while its scenarios use "reader" for a sub-agent of verify, as the glossary does. The session changed the phrase to "for someone who has not seen the code". Commit `2f248997`. Outcome: fixed.
- F80 (route docs): the opening of `skills/slice-build/BRIEFS.md` named four briefs and sent the rules for writers with every brief; it now names the Drafter brief, its size, and that the rules for writers go only with the briefs of the writers. Commit `2f248997`. Outcome: fixed.
- F81 (route docs): the Stage 5 table and steps of `docs/reference/verify.md` now show the short message that ends each fix round. Commit `2f248997`. Outcome: fixed.
- F70, F76 and F77: the answers of the owner on F26 and on F1 and F2, recorded as answered.
- Leads F71 to F75, F78 and F82: in the debt log as D424 to D430.

The whole suite: 65 passed after commit `2f248997`; the check command: 11 checks, 0 failed.

Assumptions of the docs writer: the Drafter is named a sub-agent, not a writer, in the opening of the briefs file, because its brief holds no rules for writers. Question answered: what does the opening call the Drafter?

### Round 5, after verify pass 5, on the owner's answer

Pass 5 recorded 1 finding, 3 answered records and 6 leads. The owner answered "Fix it" for the finding:

- F91 (route docs): the list of exit codes of `context-send` in the context design left out a slice with no task box among the refusals of `slice`. Commit `a143dc24`. Outcome: fixed.
- F83, F89 and F90: the answers of the owner on F26 and on F1 and F2, recorded as answered.
- Leads F84 to F88 and F92: in the debt log as D431 to D436.

The whole suite: 65 passed after commit `a143dc24`; the check command: 11 checks, 0 failed.
