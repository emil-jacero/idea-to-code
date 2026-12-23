# Build report: writing-for-owner

Base: main (the local branch `main` is behind the remote; the build compares with `origin/main`, the commit `6285c65f`)

## Slices and commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1 An explained question in a round | `fdfa15bc` test(context): cover the four tests of an explained question | `97157064` feat(context): ask the four tests of a question |
| S2 Every part of a question | `640caecf` test(context): cover every part of an explained question | `d56fe840` feat(context): give an explained question all its parts |
| S3 The new skill in the list of skills | `978e306c` test(tree): cover the folder of the new skill in the skill list | `e2179d59` feat(skills): add the writing-for-owner skill to the list of skills |
| S4 The text of the skill (text only) | none | `44d52151` docs(skills): write how an agent writes to the owner |
| S5 What the level before settled | `9038e9da` test(context): cover what the level before settled in the opener | `5af109cb` feat(context): list what the level before settled in the opener |
| S6 The checklist of a cut run | `024c8328` test(context): cover the checklist of a run cut into parts | `496ad2fb` feat(context): show each part of a cut run in the checklist |
| S7 The cards the command withdraws | `9b586c52` test(context): cover the cards that the command withdraws | `c7106a32` feat(context): withdraw the card of a question settled elsewhere |
| S8 Three rules in words (text only) | none | `004b907c` docs(skills): write three rules of the cut, the run and the gate |

Docs commit: `ceddbb77` docs(reference): describe withdrawn cards and the parts of a run (`docs/reference/README.md`: the checklist of a cut run, the withdrawn cards, the `say` bullet; `docs/design/context-system.md`: the opener list, the `tests` field and the state `withdrawn`).

## Stops of the build

- One stop, at S1 (b): a design flaw. The option `--about <text>` of the plan collides with the envelope option `--about <id>` of `context-record add`, whose spec keeps its name. The build stopped, the refine named the part `topic` (plan commit `50b5fe32`), and the owner approved the fixed plan at the plan gate (record commit `a3bbd2d8`). The build resumed at S1 (b).

## Bugs fixed

- S7, found by reading: a `withdrawn` status after `dropped` reopened the dropped question in the replay; the open rule of the type file of the question now holds `withdrawn`.
- S1, found by the break check: a refusal named all four tests, so a missing test could not be told; it now names only the tests with no answer.

## Disputed tests

None.

## Failed checks

- S1, break check, first pass of the code writer: one test green under its break (the refusal named all four tests); the code was changed, and the break check passed on the second pass. A stale bytecode file also hid one break; every break was run again with `-B`.
- No red check, test lock, test command or check command failed otherwise.

## Base failures and checkout failures

None.

## Leads

- The numbers below hold the runs of both parts of this cut run (one log for the run): the rows of a slice hold its runs in part 1, `message-tool`, and in this part. The runner counts no part.
- `maintainer/test_context_send.py` takes about 325 seconds alone; `CiHasNoPlannotatorTest` runs it again inside a limit of 300 seconds (the inner run is about half of the file time).
- A cut run keeps the critical marks of an ended part, which the check of the next part refuses (found at the Idea phase of this part).

## Guard tests

See each slice below (S1: 3, S2: 4, S5: 2, S6: 2, S7: 2); each failed on an assertion under its break.

Project rules: i2c.yaml repo.rules (commit titles only, a scope always), AGENTS.md ## Text rules.
Check command: `python3 -I -B maintainer/check_tree.py`, 11 checks, 0 failed, at every code commit.

## Slices in detail (assumptions, added tests, break checks)

### S1: An explained question in a round

- (a) Gate: S1 depends on no slice.
- (b) Test writer, first round: tests in six files, left in the tree. Its report named a clash: the option `--about` of the plan is the option of the record command that links records.
- Stop of the build: a design flaw (a task that cannot be done without a change of a requirement). The question on the name stands in the log; the refine named the part `topic` (plan commit `50b5fe32`); the owner approved the fixed plan at the plan gate (record commit `a3bbd2d8`). The build resumed at S1 (b) with a fresh test writer, which builds on the files of the first.
- (b) Test writer, second round: 21 new or rewritten tests in `maintainer/test_context_record.py` (classes `FourTestsOfAQuestionTest`, `QuestionFromBeforeTheChangeTest`, two tests of `S4Test`) and `maintainer/test_context_send.py` (classes `ItemWithNoAnswersTest`, `QuestionWithOneYesTest`); task 1.6 done in six test files (the existing tests that write a question give the four answers). No stub.
- Added to the test list: `maintainer/test_context_convert.py`.
- Guard tests: `QuestionFromBeforeTheChangeTest.test_the_check_names_no_fault_for_a_question_with_no_answer` and `test_the_replay_lists_the_questions_from_before_as_open` (scenario A question from before the change passes the check), and `QuestionWithOneYesTest.test_the_log_holds_the_question_and_one_status_sent` (scenario A question with one yes goes out as a section). Break check by the test writer: each failed on an assertion under its break (four breaks), and the tree was restored.
- (c) Red check, by hand, through `runner.py run test_scope --tests` (the whole suite): passed. 58 files passed, 6 failed, 0 errored; 106 failures, each an AssertionError (the option `--test` is unknown, or a question with no answer is written); 18 new tests red, 3 guards green.
- (d) Tests commit: `fdfa15bc` test(context): cover the four tests of an explained question (trailer `Tests-For: S1`; trailer check passed).
- Assumptions of the test writer: a test and a part are named on standard error by their key as a word; `ask` names an item as `item <n>`; blank lines may stand between the heading, the paragraph and the block; a question from before the change is a record of type version 2 with no `tests`; a question appended through the core needs no answers.
- Too vague to test (test writer): the wording of a refusal on standard error; the order of the refusals when two hold.
- Decided by the session for the code writer: the refusals hold in the two commands and not for a record appended through the core; fewer than four answers is refused first; an empty `--topic` counts as no part.
- (e) Code writer: the type file of the question is version 3 with `tests` and `topic`; the checks of the answers and of the parts stand in the core and hold for a record written at version 3 (the two commands), not for one appended at an older version (the converter, fixtures); `context-record add question` takes `--test <key>=<yes|no>` and `--topic`; `context_cards.py` builds the section; `skills/grilling/LEDGER.md`, `skills/inbox/SKILL.md` and `skills/context/REFERENCE.md` describe them. Built ahead of its slice: the refusal of `fork` as yes on a card or a text question (a scenario of S2).
- Break check (the two critical behaviours): one break for each of the 15 listed tests; each failed on an assertion under its break. A first pass left one test green under its break (the refusal named all four tests, so a missing test could not be told): the code writer changed the message to name only the tests with no answer.
- Assumptions of the code writer: a wrong key or answer of `--test` is refused with exit 1 by the type file; a question written with no version by another program is read as version 2 when its answers are missing.
- (f) Test lock, by hand: no test file and no fixture differs from `fdfa15bc`, committed or not.
- (g) The test list after the code writer (the whole suite, with `maintainer/test_context_convert.py` added): 64 passed, 0 failed, 0 errored. Tasks 1.1 to 1.7 ticked; the CLI counts 7 of 45. Code commit: `97157064` feat(context): ask the four tests of a question.
- Project rules: i2c.yaml repo.rules (commit titles only, a scope always), AGENTS.md ## Text rules.
- Check command: `python3 -I -B maintainer/check_tree.py`, 11 checks, 0 failed.

### S2: Every part of a question

- (a) Gate: S1's seven boxes are ticked.
- (b) Test writer: 31 new tests: `maintainer/test_context_record.py` (class `EveryPartOfAQuestionTest`, 16), `maintainer/test_context_print.py` (class `ExplainedQuestionCardsTest`, 7), `maintainer/test_context_send.py` (classes `ShowsFileBase`, `ItemNamesItsShowsFileTest`, `ItemWhoseShowsFileDoesNotExistTest`, `EachYesAddsItsPartTest`, `SectionsFirstAndQuickQuestionsTogetherTest`, `RoundOfAnExplainedAndTwoQuickQuestionsTest`, 8). No stub. At the session's request, one test of the card ids of a reordered round (the test writer found that the command maps cards by the order of the log).
- Added to the test list: `maintainer/test_context_core.py`, `maintainer/test_context_inbox.py`, `maintainer/test_context_capture.py`, `maintainer/test_context_propose.py`.
- Guard tests (built in S1): `test_a_test_that_does_not_exist_is_refused_and_the_four_tests_named` and `test_an_answer_that_does_not_exist_is_refused_and_the_two_answers_named` (scenario A test or an answer that does not exist is refused); `test_a_round_of_four_answers_of_no_has_no_heading` and `test_a_round_of_no_and_of_no_answer_has_no_heading` (scenario A round of quick questions alone has no heading). Break check by the test writer: each failed on an assertion under its break.
- (c) Red check, by hand, the whole suite: 61 passed, 3 failed, 0 errored; 27 new tests red on an assertion, 0 errors; one existing test red for a known reason (`CiHasNoPlannotatorTest` runs the send file again and lists its red tests).
- (d) Tests commit: `640caecf` test(context): cover every part of an explained question (trailer `Tests-For: S2`; trailer check passed).
- Assumptions of the test writer: `shows` is the block with its fence; a missing shows file names its path on standard error; the refusal of fork on a card names the kind; the heading of quick questions reads `### Quick questions`.
- Too vague to test (test writer): whether a round of explained questions alone holds the heading of quick questions; whether the chat form holds that heading; text outside the block of a shows file.
- (e) Code writer: the type file of the question gains `shows` (one fenced block), `cost` and `leads` on a choice, still version 3; `context-record add question` takes `--shows-file`, `--cost` and `--leads`; `context-send ask` reads the `shows_file` of an item; `context_cards.py` builds the whole section and the round (`render_round`, `in_round_order`, the heading `### Quick questions`), and the cards print and the send share it; the `sent` statuses map the cards in the order of the body.
- Break check (the two critical behaviours): one break for each of the 19 listed tests; each failed on an assertion. One break (a shows file of plain text) made the code crash inside the break; the test still failed on its assertion.
- Assumptions of the code writer: text beside the one fenced block of a shows file is ignored; the chat form also holds the heading of quick questions when a section stands; the key of a round stays in the order of the log.
- (f) Test lock, by hand: no test file and no fixture differs from `640caecf`.
- (g) The test list (the whole suite, with four files added): 64 passed, 0 failed, 0 errored. Tasks 2.1 to 2.6 ticked; the CLI counts 13 of 45. Code commit: `d56fe840` feat(context): give an explained question all its parts.

### S3: The new skill in the list of skills

- (a) Gate: S3 depends on no slice.
- (b) Test writer: 2 tests in `maintainer/test_tree_check_ship.py` (the test of the repo tree rewritten for twenty-five folders; new class `TheFolderOfTheNewSkill`) and the count of `TreeCheckAcceptsTheContextFolderTest` in `maintainer/test_context_core.py` (24 to 25). No stub, no guard test.
- Added to the test list: `maintainer/test_context_core.py`, `maintainer/test_workflow_html.py`, `maintainer/test_reference_docs.py`.
- (c) Red check, by hand, the whole suite: 62 passed, 2 failed, 0 errored; the three tests red on an assertion.
- (d) Tests commit: `978e306c` test(tree): cover the folder of the new skill in the skill list (trailer `Tests-For: S3`; trailer check passed).
- Assumption of the test writer: the failure line names the folder after the word `missing`.
- (e) Code writer: `writing-for-owner` added to the list of skill folders of `maintainer/check_tree.py`; `skills/writing-for-owner/SKILL.md` with its frontmatter and an opening; the counts set to eighteen method skills and nine local skills in `README.md` (with a row in the table of the method skills), `skills/CREDITS.md` (with a line in the list of the local skills), `docs/reference/setup.md` and the two plugin manifests. No break (no critical behaviour).
- (f) Test lock, by hand: no test file and no fixture differs from `978e306c`.
- (g) The test list (the whole suite, with three files added): 64 passed, 0 failed, 0 errored. Tasks 3.1 to 3.4 ticked; the CLI counts 17 of 45. Code commit: `e2179d59` feat(skills): add the writing-for-owner skill to the list of skills.

### S4: The text of the skill on writing for the owner

- (a) Gate: S2's six boxes and S3's four boxes are ticked.
- A slice of text only (its Seam names only The text of the skills, a row that says Not proven by a test): no test writer and no tests commit; one code writer with the brief for a repo without specs; the check command and the whole suite are its test command.
- (e) Writer (one, with the brief for a slice of text only): `skills/writing-for-owner/SKILL.md` (the reader, a message read cold, the level of each phase, when to draw, the length), `QUESTIONS.md` (the four tests, the background rule, which form fits, four cases of this run) and `MESSAGES.md` (five forms with an example each); pointers in the inbox skill (the load before the first message; its background and length rules now point at the new skill), the grilling skill (the background rule has its one home in `QUESTIONS.md`), the four step commands, the worker and the chief-of-staff skills and `skills/owner-gate/RESULT-GATE.md`; `docs/reference/README.md` (a section How an agent writes to the owner, and the explained and the quick question). Sizes: each `SKILL.md` under 24,000 bytes (largest `skills/ship/SKILL.md`, 19,315).
- The session read the text against the spec and corrected two sentences: a line "The owner is no beginner" (it could lead an agent to skip the explaining that the owner asked for) and the stages at which an opener lists what was settled.
- The whole suite (with `maintainer/test_skill_links.py`, `maintainer/test_idea_skill.py` and `maintainer/test_reference_docs.py` added): 64 passed, 0 failed, 0 errored; after the two corrections `test_skill_links` and `test_tree_check_size` passed again. Tasks 4.1 to 4.8 ticked; the CLI counts 25 of 45. Commit: `44d52151` docs(skills): write how an agent writes to the owner (trailer `Text-Only: S4`).

### S5: What the level before settled, in the opener

- (a) Gate: S5 depends on no slice.
- (b) Test writer: 24 new tests in `maintainer/test_context_send.py` (classes `ArchitectureDesignListsProductDesignTest`, `WhatALineOfTheListHoldsTest`, `LineOfTheListEdgesTest`, `LevelBeforeSettledNothingNewTest`, `ListPastTwelveLinesTest`, `ListOfTwelveAndThirteenLinesTest`, `OpenerWithPlannotatorOffPrintsTheListTest`, `OpenersWithNoListTest`, `DoneWhenSettledTest`). No stub.
- Added to the test list: `maintainer/test_tree_check_ship.py`, `maintainer/test_tree_check_old_tool.py`, `maintainer/test_skill_links.py`.
- Guard tests: `OpenersWithNoListTest.test_the_opener_of_product_design_holds_the_diagram_alone` and `test_the_opener_of_the_build_holds_the_diagram_alone`; break check by the test writer: each failed on an assertion under its break.
- (c) Red check, by hand, the whole suite: 63 passed, 1 failed, 0 errored; 22 new tests red on an assertion (26 entries, two tests fail once per level), 0 errors; `CiHasNoPlannotatorTest` red for the known reason.
- (d) Tests commit: `9038e9da` test(context): cover what the level before settled in the opener (trailer `Tests-For: S5`; trailer check passed).
- Too vague to test (test writer), decided by the session for the code writer: an answer by the agent reads `(the agent)`; a question counts at the place of its answer; no `Intake` counts from the start of the log; an answer in the owner's words shows that text; the count sentence says `decisions`; with Plannotator off past twelve lines, the same sentence, the same file and its path.
- (e) Code writer: `context-send stage` builds the list of what the level before settled at Architecture design, Program design and Slices and tests (helpers `_settled_lines`, `_settled` in `skills/context/context-send.py`), the file under `openers/` past twelve lines, and the print with Plannotator off; described in `skills/context/REFERENCE.md`, `docs/reference/README.md` and `GLOSSARY.md`. No break (no critical behaviour).
- Lead: `maintainer/test_context_send.py` now takes about 300 seconds alone (395 in the whole suite); `CiHasNoPlannotatorTest` runs that file again inside a limit of 300 seconds and passed, close to its limit.
- (f) Test lock, by hand: no test file and no fixture differs from `9038e9da`.
- (g) The test list (the whole suite, with three files added): 64 passed, 0 failed, 0 errored. Tasks 5.1 to 5.5 ticked; the CLI counts 30 of 45. Code commit: `5af109cb` feat(context): list what the level before settled in the opener.

### S6: The checklist of a run cut into parts

- (a) Gate: S6 depends on no slice.
- (b) Test writer: 9 new tests in `maintainer/test_context_send.py` (classes `CutRunBase`, `LaterPartOfACutRunTest`, `StagesOfAnEndedPartTest`, `BuildOfALaterPartTest`, `RunWithNoPartEventTest`, `PartsFoldTest`). No stub. Added to the test list: none.
- Guard tests: `RunWithNoPartEventTest` (two); break check by the test writer: each failed on an assertion under its break.
- (c) Red check, by hand, the whole suite: 63 passed, 1 failed, 0 errored; 7 new tests red on an assertion; `CiHasNoPlannotatorTest` red for the known reason.
- (d) Tests commit: `024c8328` test(context): cover the checklist of a run cut into parts (trailer `Tests-For: S6`; trailer check passed).
- Too vague to test (test writer), decided by the session for the code writer: the parts to come fold only while the list still passes twelve after the fold of the parts that ended; one part alone never folds; a parked part and parts out of order are not handled.
- (e) Code writer: `_parts`, `_part_step` and `_fold_parts` in `skills/context/context-send.py`; `_checklist` counts only the records after the newest ended `ship` for the part in work, puts a step for each other part before and after, and folds the parts before the slices; described in `skills/context/REFERENCE.md`. No break (no critical behaviour).
- Note on the lead of S5: `test_context_send.py` takes about 325 seconds alone, and that time holds the inner run of `CiHasNoPlannotatorTest` (about half of it), so the inner run stays well inside its 300 seconds.
- (f) Test lock, by hand: no test file and no fixture differs from `024c8328`.
- (g) The test list (the whole suite, with `maintainer/test_reference_docs.py`): 64 passed, 0 failed, 0 errored. Tasks 6.1 to 6.4 ticked; the CLI counts 34 of 45. Code commit: `496ad2fb` feat(context): show each part of a cut run in the checklist.

### S7: The cards the command withdraws

- (a) Gate: S1's seven boxes are ticked.
- (b) Test writer: 30 new tests: 27 in `maintainer/test_context_send.py` (base `WithdrawBase`, 11 classes) and 3 in `maintainer/test_context_record.py` (`ReplacingQuestionKeepsItsFirstLineTest`). No stub. Added to the test list: none.
- Guard tests: `AnswerFromTheInboxTest.test_the_message_holds_no_list_and_the_log_no_withdrawn_status` and `ReplacingQuestionKeepsItsFirstLineTest.test_a_question_that_replaces_another_open_question_is_still_refused`; break check by the test writer: each failed on an assertion under its break.
- (c) Red check, by hand, the whole suite: 62 passed, 2 failed, 0 errored; 28 new tests red on an assertion; `CiHasNoPlannotatorTest` red for the known reason.
- (d) Tests commit: `9b586c52` test(context): cover the cards that the command withdraws (trailer `Tests-For: S7`; trailer check passed).
- Too vague to test (test writer), decided by the session for the code writer: a card of the thread is a card of a `sent` status of the log; an id named by the caller and the command stands once; a refused list of caller ids only is sent again with no list and no `withdrawn`; a second refusal exits 1; a replacing question gets `Replaces:` and its card is not also in `supersedes`; a replaced question already withdrawn gets neither.
- Break list of the code writer (the critical requirement): 19 tests. The lists of S1 and S2 were checked again with the syntax tree of the test files and missed no test.
- (e) Code writer: `_cards`, `_due`, `_replaced_cards` and `_withdraw` in `skills/context/context-send.py`: every sent message names in `supersedes` the cards of the questions settled outside the Inbox or dropped, writes one `withdrawn` status after a taken send, sends again with no list on `invalid_supersedes`, and a replacing question carries a `Replaces:` line; `context_cards.py` writes that line; `context_core.same_first_line`; the state `withdrawn` in the type file of the question; described in `skills/inbox/SKILL.md` and `skills/context/REFERENCE.md`.
- Bug fixed by the code writer, found by reading: a `withdrawn` status after `dropped` reopened the dropped question in the replay; the open rule of the type file now holds `withdrawn`.
- Break check (the critical behaviour): one break for each of the 19 listed tests; each failed on an assertion.
- (f) Test lock, by hand: no test file and no fixture differs from `9b586c52`.
- (g) The test list (the whole suite, with three files added): 64 passed, 0 failed, 0 errored. Tasks 7.1 to 7.7 ticked; the CLI counts 41 of 45. Code commit: `c7106a32` feat(context): withdraw the card of a question settled elsewhere.

### S8: Three rules in words

- (a) Gate: S4's eight boxes are ticked.
- A slice of text only: no test writer and no tests commit; one writer with the brief for a repo without specs.
- (e) Writer (one, with the brief for a slice of text only): `skills/grilling/CUT.md` (a section A cut of more than eight slices, and its Done when line), `skills/grilling/RUN.md` (List the runs: the one home of the question which run, asked in the chat with no record), `skills/idea/SKILL.md` (a pointer to it; 17,635 bytes), `skills/owner-gate/RESULT-GATE.md` (step 2: the gate starts when the report of the pass that passed is shown where a report goes), `docs/reference/idea.md` (a paragraph on a plan of more than eight slices).
- The session added the question on parts to the row Stops for the owner of Stage 6 in `docs/reference/idea.md`, which the writer had left as it was.
- The whole suite (with four files added): 64 passed, 0 failed, 0 errored. Tasks 8.1 to 8.4 ticked; the CLI counts 45 of 45 (all done). Commit: `004b907c` docs(skills): write three rules of the cut, the run and the gate (trailer `Text-Only: S8`).


## Numbers

| Slice | Scenarios | Tests | Seconds of its test list |
| --- | --- | --- | --- |
| S1 | 9 | 21 | 539.4, 517, 454.5 |
| S2 | 14 | 31 | 535.3, 338.3, 454.6 |
| S3 | 2 | 2 | 314.2, 321, 453.7 |
| S4 | 0 | 0 | 310.2, 318.4, 452.5 |
| S5 | 7 | 24 | 427.5, 346.4, 520.6 |
| S6 | 3 | 9 | 378.8, 379.4, 541.7 |
| S7 | 10 | 30 | 592.3 |
| S8 | 0 | 0 | 590 |

| Stage | Seconds of the whole suite |
| --- | --- |
| Set-up | 457.7 |
| Whole suite and docs | 382.6 |
| Whole suite and docs | 380.7 |
| Mechanical checks | 391.2 |
| Fix round | 452.1 |
| Fix round | 429.9 |
| Mechanical checks | 424.3 |
| Fix round | 449.2 |
| Fix round | 495.2 |
| Mechanical checks | 525.7 |
| Fix round | 442 |
| Fix round | 437.5 |
| Mechanical checks | 459.2 |
| Fix round | 459.4 |
| Fix round | 442.5 |
| Mechanical checks | 456.7 |
| Fix round | 444.7 |
| Mechanical checks | 464.5 |
| Set-up | 463.2 |
| Whole suite and docs | 590.7 |
| Whole suite and docs | 592.6 |

## Fix round

### Round 1 (after verify pass 1)

| Finding | Route | Outcome |
| --- | --- | --- |
| F2, F3 `say` described as writing no record | Docs | fixed (`52b41c3f`) |
| F4, F5, F6, F7 the checklist described with three folds | Docs | fixed (`52b41c3f`) |
| F9, F10 skill instructions that write a question with no answers of the tests (and the same fault in `skills/slice-build/FIX-ROUND.md`) | Docs | fixed (`52b41c3f`) |
| F11 the name of the file of a long opener list | Docs | fixed (`52b41c3f`) |
| F8, F34 the Build row of the new skill ordered a message at each commit | Fix | fixed (`41081658`) |
| F14 a print of an opener wrote a file and printed a local path | Fix | fixed (`41081658`) |
| F22 the length of the background of a question moved nowhere | Fix | fixed (`41081658`) |
| F35 a card of an older linked thread in the list of withdrawn cards (also the `Replaces:` line) | Test first | fixed (`ee09f26c`, `41081658`) |
| F36 the settled list started at an `Intake` of any phase | Test first | fixed (`ee09f26c`, `41081658`) |
| F12 the rule of the documents beside a guided review | Owner: keep, written into the delta spec `writing-for-owner` | answered |
| F13 a question appended through the core at an older version needs no answers | Owner: keep, written into the delta spec `context-record` | answered |

Commits of the round: `ee09f26c` test(context): cover the thread of a card and the intake of a list (`Tests-For: verify`); `41081658` fix(context): withdraw only cards of the thread of the run (with the two spec edits); `52b41c3f` docs(skills): correct the folds, the say records and the four answers.

Questions to the owner: two, in one message of the thread; both answered with the recommendation.

Break check: the two tests of F35 (a critical behaviour) each failed on an assertion under their break.

Leads: 17 of pass 1 (F15 to F21, F23 to F32), each with its debt entry and a lead note in the log; two items outside the change (F1, F33).

Project rules: i2c.yaml repo.rules (commit titles only, a scope always), AGENTS.md ## Text rules.
Check command: `python3 -I -B maintainer/check_tree.py`, 11 checks, 0 failed.

### Round 2 (after verify pass 2)

| Finding | Route | Outcome |
| --- | --- | --- |
| F43, F59 the form of an answer sent every answer to the thread | Fix | fixed (`974883d5`) |
| F60 the Build row gave the summary of a slice no moment | Fix | fixed (`974883d5`) |
| F72 the rule of the documents beside a guided review was weaker than its requirement | Fix | fixed (`974883d5`) |
| F61 to F66 the word part with two meanings | Owner: two named terms, Part of a run and Part of a question; then Fix (skill text) and Docs (glossary and reference) | fixed (`974883d5`, `f2b6741f`); F66 left as it is in the code, clear in its own sentence |
| F67, F68 the ids that a send prints | Docs | fixed (`f2b6741f`) |
| F69 the card of the thread | Docs | fixed (`f2b6741f`) |
| F70 the start of the settled list | Docs | fixed (`f2b6741f`) |
| F71 the print of the cards | Docs | fixed (`f2b6741f`) |
| F73, F74, F75, F76 the version of a record and the keys of a type file | Docs | fixed (`f2b6741f`) |
| F77 the grilling row of the credits | Docs | fixed (`f2b6741f`) |

Commits of the round: `974883d5` fix(skills): answer where asked and name the part of a question (with `decisions.md` printed again for the owner's answer); `f2b6741f` docs(glossary): split part and correct the reference of the sends. No tests commit: no finding took the route Test first.

Questions to the owner: one, on the word part; answered with the recommendation.

The first run of the test command of pass 2 failed once on a copy of the tree, because a reader wrote `findings.yaml` while the suite ran; the run again with the tree quiet passed (64 passed).

Leads: 21 of pass 2, each with its debt entry and a lead note in the log. The smell check recorded the smells of pass 1 again, so D318 to D338 (but D330) repeat entries of pass 1; one item outside the change (F58).

Project rules: i2c.yaml repo.rules (commit titles only, a scope always), AGENTS.md ## Text rules.
Check command: `python3 -I -B maintainer/check_tree.py`, 11 checks, 0 failed.

### Round 3 (after verify pass 3)

| Finding | Route | Outcome |
| --- | --- | --- |
| F83 an empty object counted as absent in every field | Test first | fixed (`6451ce08`, `909d436f`) |
| F82 the slice summary of the Build row had no length | Fix | fixed (`909d436f`) |
| F84 the spec delta and the design started the settled list at an `Intake` of any phase | Fix: the words follow the owner's decision (the Idea phase); no question | fixed (`909d436f`) |
| F86 the docstring of `context-send.py` on the ids a send prints | Fix | fixed (`909d436f`) |
| F85 the design doc on what a type version adds | Docs | fixed (`cce90c57`) |

Commits of the round: `6451ce08` test(context): cover an empty object in an optional field (`Tests-For: verify`); `909d436f` fix(context): refuse an empty object outside the tests of a question (with the spec edits of F84); `cce90c57` docs(context): correct the rule of a type version and of an empty object.

Questions to the owner: none.

The first run of the test command of pass 3 failed once on a half-written temp file of `findings.yaml`; the second run passed (64 passed).

Leads: 4 of pass 3 (F79, F80, F81, F87), each with its debt entry and a lead note in the log. F80 (the rule of an empty field written twice) is gone with the fix of F83: `_check` and `_form_of` share `_is_absent`.

Project rules: i2c.yaml repo.rules (commit titles only, a scope always), AGENTS.md ## Text rules.
Check command: `python3 -I -B maintainer/check_tree.py`, 11 checks, 0 failed.

### Round 4 (after verify pass 4, ordered by the owner)

| Finding | Route | Outcome |
| --- | --- | --- |
| F92 a decision named a line of a skill with no commit | Owner: fix in a fourth round; Fix (a decision that replaces the first and names the commit) | fixed (`3905dda5`) |
| F93 the docstring of `context-send.py` counted three folds | Owner: fix; Fix | fixed (`3905dda5`) |
| F97 the docstring of `context-print.py` and the design doc on the print of the cards | Owner: fix; Fix and Docs | fixed (`3905dda5`, `ce7a1709`) |
| F94, F95 the output of a stage with the switch off and with `--print` | Owner: fix; Docs | fixed (`ce7a1709`) |
| F96 the `Replaces:` line that only the send writes | Owner: fix; Docs | fixed (`ce7a1709`) |
| F98, F99 the exits of `context-record add` | Owner: fix; Docs | fixed (`ce7a1709`) |

Commits of the round: `3905dda5` fix(context): correct the help of the folds and of the cards (with `decisions.md` printed again); `ce7a1709` docs(context): correct the print of a stage and the replaced cards. No tests commit: no finding took the route Test first.

Questions to the owner: one, whether a fourth round runs; answered with the recommendation.

The first run of the test command of pass 4 failed once on a half-written temp file of `findings.yaml`; the second run passed (64 passed).

Leads: 2 of pass 4 (F88, F89) and 2 items outside the change (F90, F100, both the line on the version of every type in `skills/context/REFERENCE.md`), each with its debt entry and a lead note in the log; one record answered (F91, the summary of a slice, which the owner asked for).

Project rules: i2c.yaml repo.rules (commit titles only, a scope always), AGENTS.md ## Text rules.
Check command: `python3 -I -B maintainer/check_tree.py`, 11 checks, 0 failed.

### Round 5 (after verify pass 5, ordered by the owner)

| Finding | Route | Outcome |
| --- | --- | --- |
| F102 a refused stage left the file of a long opener list | Owner: fix in a fifth round; Test first | fixed (`486f1eda`, `c34ed007`) |
| F103 the rule that a label says what happens to what | Owner: keep, written into the delta spec `writing-for-owner` as "A label of a choice says what happens to what" | answered |
| F104 the form of the `Replaces:` line in the reference | Owner: fix; Docs | fixed (`ad9a877d`) |
| F105, F106 the sentence on no file where no message goes out | Owner: fix; Docs | fixed (`ad9a877d`) |

Commits of the round: `486f1eda` test(context): cover an opener list with no message sent (`Tests-For: verify`, with the spec edit of F103); `c34ed007` fix(context): write the opener file only when the message goes out; `ad9a877d` docs(context): correct the replaced card and the opener with no send.

Questions to the owner: two in the thread, a fifth round and the label rule, and one in the chat, the time limit of the rerun test; all answered with the recommendation.

The whole suite failed four times in five on the timeout of `CiHasNoPlannotatorTest`, which runs `test_context_send` again inside a limit of 300 seconds: in the suite, with 15 other files beside it, that rerun had 10 to 50 seconds of room before this round, and the two new tests used it up (the file without that test, alone: 225 seconds before the round, 247 after). The owner answered in the chat to raise the limit to 600 seconds: tests commit `9eb11da7` (`Tests-For: verify`).

Leads: 1 of pass 5 (F101), with its debt entry and a lead note in the log.

Project rules: i2c.yaml repo.rules (commit titles only, a scope always), AGENTS.md ## Text rules.
Check command: `python3 -I -B maintainer/check_tree.py`, 11 checks, 0 failed.

### Round 6 (after verify pass 6, ordered by the owner)

| Finding | Route | Outcome |
| --- | --- | --- |
| F109 a status `withdrawn` closed an open question with no answer | Owner: fix in a sixth round; Test first | fixed (`64d60c9c`, `1c8ffeee`) |
| F111 the stage print with the switch off in the reference | Owner: fix; Docs | fixed (`320b4326`) |
| F112 the `cards` bullet of the reference README | Owner: fix; Docs | fixed (`320b4326`) |

Commits of the round: `64d60c9c` test(context): cover a withdrawal of an open question (`Tests-For: verify`, with the new requirement "A status withdrawn closes no open question" in the delta spec `context-record`); `1c8ffeee` fix(context): refuse a withdrawal of an open question; `320b4326` docs(context): correct the stage and cards prints and name the refusal.

Question to the owner: one in the thread, how verify goes on after pass 6; answered with the recommendation, a sixth round and then a pass that reads only the commits of the round.

The refusal stands in `context-record add` (a guard under the write lock that replays the log); `context-send` writes `withdrawn` through the core only on questions already closed, and its tests stayed green. The state `withdrawn` stays in the closing states of the rule `open`, so a dropped question that then gets `withdrawn` stays closed. Guard tests: three, one for each kind of settled question (answered, dropped, replaced), each guarding the scenario "A withdrawal of a settled question is written".

Leads: 3 of pass 6 (F107, F108, F110), each with its debt entry and a lead note in the log.

Project rules: i2c.yaml repo.rules (commit titles only, a scope always), AGENTS.md ## Text rules.
Check command: `python3 -I -B maintainer/check_tree.py`, 11 checks, 0 failed.

### Round 7 (after verify pass 7, ordered by the owner)

| Finding | Route | Outcome |
| --- | --- | --- |
| F116 the reference named `context-send` as the only writer of a status `withdrawn` | Owner: fix in a seventh round; Docs | fixed (`d6ee6810`) |

Commits of the round: `d6ee6810` docs(context): name both writers of a withdrawn status.

Question to the owner: one in the thread, how verify goes on after pass 7; answered with the recommendation, a seventh round and then a pass that reads only its commits. Pass 7 read only the commits of round 6 on the owner's order of pass 6, though the tool marked it full.

The sentence was made false by the docs commit of round 6 (`320b4326`), which added the refusal beside it; the session saw the sentence when it read that commit and did not send it back.

Leads: 3 of pass 7 (F113, F114, F115), each with its debt entry and a lead note in the log.

Project rules: i2c.yaml repo.rules (commit titles only, a scope always), AGENTS.md ## Text rules.
Check command: `python3 -I -B maintainer/check_tree.py`, 11 checks, 0 failed.

### The end of verify

Pass 8 read the two commits of round 7 and found one docs finding: F117, the sentence of round 7 says that `context-send` writes `withdrawn` whenever it takes a card out of the Inbox, while a card the caller names with `--supersedes` gets no status. The owner had written in the thread that round 7 must be the last round; F117 is kept as debt entry D367, with a lead note in the log. No finding is open, and verify passed at pass 8.

### Merge round (at Ship, after the final review)

| Finding | Route | Outcome |
| --- | --- | --- |
| F118 the working branch conflicted with the default branch in four files, after `main` took pull request 91 (`94774271`, the two refusals of Plannotator) | Merge | fixed (`7f19afb7`) |

Commits of the round: `7f19afb7` chore(context): merge main with the two plannotator refusals (the merge commit; the writer resolved `skills/context/context-send.py`, `skills/context/REFERENCE.md`, `docs/reference/README.md` and `skills/inbox/SKILL.md`); `5dfa8a9a` test(context): name the requirement of a refused withdrawal anew (`Tests-For: verify`, one comment line of `maintainer/test_context_send.py`, with the spec edit below); `c1e3691a` docs(context): say that every message can carry withdrawn cards (`docs/design/context-system.md`, which merged with no conflict and held the sentence of the default branch that only `say` carries `supersedes`, and one sentence of `docs/reference/README.md`).

The owner's order: the owner approved the final review at `f6b97477`, then asked for an analysis of pull request 91 against this change before the conflict was resolved. The session wrote it itself and sent it to the thread. Both changes had built the resend of a message that Plannotator refuses with `invalid_supersedes`. The resolution keeps the send function of this change (the cards that the command adds, the `withdrawn` records) and takes from the default branch the test of a refused list (`validation_error`, or `invalid_arguments` that names `steps:`) and its line on standard error, which names the refs not withdrawn. The 255 tests of `maintainer/test_context_send.py`, those of both branches, pass on it.

Spec edit: the requirement "A refused withdrawal never stops a message" of the delta spec `context-send` is now "A refused withdrawal is not tried again" and holds only the `withdrawn` record marked as refused; the resend stands in the requirement "Refused supersedes refs never stop a message" that the default branch added to the main spec. One requirement that held both was refused by `openspec validate --strict` for its length.

Questions to the owner: two in the thread. What stands between the fixed conflict and the merge: one verify pass on the merge commit and no review. Who merges pull request 90 when it is ready: the session.

Leads: one, from the analysis, with its debt entry (D368) and a lead note in the log: one card that the owner ticked makes the command mark every card of that message as refused.

Project rules: i2c.yaml repo.rules (commit titles only, a scope always), AGENTS.md ## Text rules.
Check command: `python3 -I -B maintainer/check_tree.py`, 11 checks, 0 failed.

### After the merge round

Pass 9 read the commits of the merge round. The whole suite passed (64 of 64 files) and the check command passed. It recorded two findings and one lead.

| Finding | Route | Outcome |
| --- | --- | --- |
| F120 the scenario "Plannotator refuses the list of withdrawn cards" said that the line on standard error names the card, which its test does not check | Owner: correct the text; Docs | fixed: the scenario holds the words that its test proves again |
| F121 the record F117 named two files by line with no commit | Owner: correct the text; Docs | fixed: the record names the commit at which the lines were read |

Question to the owner: one in the thread, how the two findings are closed; answered with the recommendation, both texts corrected and no further pass. F122 is answered: the owner ordered that the session merges pull request 90 when it is ready, against the merge rule of `i2c.yaml`.

Leads: 1 of pass 9 (F119), with its debt entry (D369) and a lead note in the log.
