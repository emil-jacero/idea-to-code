# Build report: message-tool

Base: main

## Commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1: A round of one question, sent by the command | `e94cbb2e` test(context): cover a round of one question sent by context-send | `ad7b1062` feat(context): send a round of one question with context-send |
| S2: Every kind of question, and a round that cannot be sent | `70f41728` test(context): cover each kind of question and a round not sent | `6bf78557` feat(context): ask every kind of question and print a round not sent |
| S3: A free message, and where a run talks | `bd800444` test(context): cover a free message sent by context-send say | `1e128bdb` feat(context): send a free message and say where a run talks |
| S4: The stage of a run, and the opener of a design level | `cc6c2f1f` test(context): cover the stage record and the opener of a level | `805e7c6c` feat(context): record the stage of a run and open a design level |
| S5: The checklist from the recorded stage | `9148e870` test(context): cover the checklist built from the recorded stage | `0d4e0c67` feat(context): build the checklist of a thread at every send |
| S6: The openers of build, verify and ship | `297ba894` test(context): cover the openers of build, verify and ship | `4f90bcc2` feat(context): open the build, each verify pass and ship |
| S7: The slice-build skill sets no step of the checklist (fix slice, text only) | none (trailer `Text-Only: S7`) | `8ef388ec` fix(slice-build): leave each step of the checklist to context-send |

One more commit changed the plan in the build, on an answer of the owner: `9152327c` docs(openspec): never fold the slices of a checklist into one step (see Stops).

## Set-up

- The plan gate has its outcome in `gates.json` (reviewed, approve), so the build check applied no gate.
- The working branch `message-tool` held no tests commit: the build starts at S1 (a).
- `context-record check --claims` listed two claims whose source file changed since they were read (`skills/context/REFERENCE.md`, on the Inbox reader and on `CONTEXT_GH`). Both were looked up again and hold with the same mark; a later claim with the new place is written for each.

## Slices

### S1: A round of one question, sent by the command

- (a) Gate: S1 depends on no slice.
- (b) Test writer: 29 new tests. Files: `maintainer/test_context_send.py` (new, 23 tests), `maintainer/test_context_inbox.py` (class `SendCommandStatusTest`, 6 tests), the stand-in program `maintainer/fixtures/context/send/plannotator`, and the stub `skills/context/context-send.py` (`run_command` raises "not implemented"; one wiring line). Three scenarios of skill text have no test (The tool of each harness, A round of questions, The thread is linked): the seam map says that the text of the skills is not proven by a test.
- Added to the test list: `maintainer/test_context_print_batch.py`, `maintainer/test_context_propose.py`, `maintainer/test_context_capture.py`, `maintainer/test_context_send.py` (the repo has no `repo.commands.test_scope`, so each run of the list is the whole suite and holds them already).
- (c) Red check, by hand, through `runner.py run test_scope --tests` (the whole suite): passed. 26 new tests fail on an assertion (the stub exits 1 with "not implemented"), 3 guard tests pass, 61 other test files pass.
- (d) Tests commit: `e94cbb2e` test(context): cover a round of one question sent by context-send (trailer `Tests-For: S1`).
- Decided by the session for the code writer, on the points the spec leaves open: the line of `ask` holds the word, the message id, then the ids of the questions and of the statuses; an empty `CONTEXT_PLANNOTATOR` counts as not set; the count of commands in `skills/context/REFERENCE.md` is corrected in S1, since the command exists from S1 on.
- (e) Code writer: the stub is replaced by the command with the word `ask`; new module `skills/context/context_cards.py`; `context-print.py` imports it; the reader counts a `sent` status with the card id whoever wrote it. Its report gives a place for each of the tasks 1.4 to 1.7; no disputed test, no bug, no departure. Its own run of the whole suite: 63 passed.
- Break check (the two critical behaviours): 11 breaks, one for each listed test (`WrongCallTest` 5, `ShellCharactersTest` 3, `ProgramTest` 3). Each listed test failed under its break, and the file was restored after each. No listed test was green under its break.
- (f) Test lock, by hand: no test file and no fixture differs from `e94cbb2e`, committed or not.
- (g) The test list after the code writer (the whole suite): 63 passed. Tasks 1.1 to 1.7 ticked; the CLI reads each as done (7 of 37). Code commit: `ad7b1062` feat(context): send a round of one question with context-send.
- Too vague to test (test writer): the half of CI has no plannotator on the skipped real test, which arrives with S2; what an empty `CONTEXT_PLANNOTATOR` means; whether the line of `ask` lists the ids of the status records; the switch with no `i2c.yaml`.

### S2: Every kind of question, and a round that cannot be sent

- (a) Gate: S1's seven boxes are ticked.
- (b) Test writer: 31 new tests in `maintainer/test_context_send.py`; the stand-in program gains a `run` list (it stands for another writer of the log during a send). No stub. One scenario of skill text has no test (The skills that ask).
- Finding of the test writer: the code of S1 already does 8 of the 15 scenarios of S2 (several items, the kinds `multi` and `text`, a file that does not parse, a home path, the resend, the real plannotator). The code writer of S1 built past its slice. 18 of the 31 tests pass today and are marked as guard tests; 13 are red. The session accepts the 18 as guard tests and asked the same test writer for the break check of each.
- Count corrected by the test writer: 30 new tests, 13 red and 17 guard tests.
- Break check of the guard tests (test writer): each of the 17 guard tests of S2 and each of the 3 guard tests of S1 failed under its break, on an assertion of its scenario; every file was restored; no test was corrected.
- (c) Red check, by hand (the whole suite): passed. 13 new tests fail on an assertion; 17 guard tests pass; `CiHasNoPlannotatorTest` fails with them; 62 other test files pass.
- (d) Tests commit: `70f41728` test(context): cover each kind of question and a round not sent (trailer `Tests-For: S2`).
- No break-check list for the code writer: S2 delivers no scenario of the two critical requirements.
- (e) Code writer: `ask` gains `--intro-file`, the check of every item before any write, the chat form after a failed send, the replay rule, the print with the switch off and with no session, and `--print`; `skills/context/context_key.py` gains `plannotator_on`; the skills that ask name `context-send ask`. Its report gives a place for each of the tasks 2.3 to 2.6; no disputed test, no bug, no departure. Its own run of the whole suite: 63 passed.
- (f) Test lock, by hand: no test file and no fixture differs from `70f41728`, committed or not.
- (g) The test list after the code writer (the whole suite): 63 passed. Tasks 2.1 to 2.6 ticked; the CLI reads each as done (13 of 37). Check command: 11 checks, 0 failed. Code commit: `6bf78557` feat(context): ask every kind of question and print a round not sent.
- The S1 test `CiHasNoPlannotatorTest` is red while the tests of S2 are red, because it runs the whole file; it is green again when they pass.
- Missed in S1, done now: the break check of the three guard tests of S1 (asked of the test writer of S2).
- Added to the test list: `maintainer/test_context_inbox.py`, `maintainer/test_tree_check_old_tool.py`, `maintainer/test_check_config.py`.
- Too vague to test (test writer): the form in which standard error names a refused item; what an empty `CLAUDE_CODE_SESSION_ID` means; `--print` on `ask` with a session; `--file -`; a replayed send whose earlier status names another card.

### S3: A free message, and where a run talks

- (a) Gate: S1's seven boxes are ticked.
- (b) Test writer: 14 new tests in `maintainer/test_context_send.py` (12 red, 2 guard tests with their break check); the stand-in is unchanged; no stub. Nine scenarios of skill text have no test (The owner types in the chat, A report of a run, A worker session, Plannotator is off, The name question, A question typed in the chat, The skills that report, The list of the inbox skill, The review of a gate), and so has the second part of the Done when line: the seam map says that the text of the skills is not proven by a test.
- Added to the test list: `maintainer/test_check_config.py`, `maintainer/test_workflow_html.py`.
- Too vague to test (test writer): `say` on a run with no thread and the switch on; whether a free message carries a key; the exact chat form of a free message with the switch off. The session decided the first two for the code writer: refused with exit 1 as `ask`; no key.
- (c) Red check, by hand (the whole suite): passed. 12 new tests fail on an assertion (the word `say` is unknown today); 2 guard tests pass; `CiHasNoPlannotatorTest` fails with them; 62 other test files pass.
- (d) Tests commit: `bd800444` test(context): cover a free message sent by context-send say (trailer `Tests-For: S3`).
- No break-check list for the code writer: S3 delivers no scenario of the two critical requirements.
- (e) Code writer: the word `say` in `skills/context/context-send.py`; the rule of where a run talks and the three sends of the session in `skills/inbox/SKILL.md`; `context-send say` named in `skills/slice-build/SKILL.md` (g), `skills/owner-gate/SKILL.md`, `skills/worker/SKILL.md`, `skills/grilling/RUN.md`; the reference extended. Its report gives a place for each of the tasks 3.2 to 3.5 and the sentence that holds each scenario of skill text; no disputed test, no bug, no departure. Its own run of the whole suite: 63 passed. Body of `skills/slice-build/SKILL.md` after the edit: 23,951 bytes.
- (f) Test lock, by hand: no test file and no fixture differs from `bd800444`, committed or not.
- (g) The test list after the code writer (the whole suite): 63 passed. Tasks 3.1 to 3.5 ticked; the CLI reads each as done (18 of 37). Check command: 11 checks, 0 failed. Code commit: `1e128bdb` feat(context): send a free message and say where a run talks.
- Note of the session: the body of `skills/slice-build/SKILL.md` stands at 23,925 of 24,000 bytes, so each later edit of it must shorten as much as it adds.

### S4: The stage of a run, and the opener of a design level

- (a) Gate: S1's seven boxes are ticked.
- (b) Test writer: 27 new tests in five files (`maintainer/test_context_send.py` 16, `test_context_record.py` 5, `test_context_core.py` 3, `test_context_print.py` 2, `test_reference_docs.py` 1); 26 red, 1 guard test with its break check; no stub. Five scenarios of skill text have no test (The send command, The skill names each rule, The prose files of the grill restate no form, The Idea skill names the call at each stage, A design level opens and stops nothing).
- Added to the test list: `maintainer/test_context_capture.py`, `maintainer/test_context_inbox.py`, `maintainer/test_context_print_batch.py`, `maintainer/test_tree_check_old_tool.py`.
- (c) Red check, by hand (the whole suite): passed. 26 new tests fail on an assertion (the word and the type `stage` are unknown today); 1 guard test passes; `CiHasNoPlannotatorTest` fails with them; 58 other test files pass.
- (d) Tests commit: `cc6c2f1f` test(context): cover the stage record and the opener of a level (trailer `Tests-For: S4`).
- No break-check list for the code writer: S4 delivers no scenario of the two critical requirements.
- (e) Code writer: the type file `skills/context/context_core/types/stage.yaml`; the general rule `allowed_by_phase` in the core (no name of a type there); the `Stage:` line of `context-print resume`; the word `stage` in `skills/context/context-send.py` with the opener of the four design levels; the call named at each of the eight stages in `skills/idea/SKILL.md`, `LEVELS.md` and `WRITE.md`; nine rules in `skills/context/SKILL.md`; the three words in `skills/inbox/SKILL.md`; the reference extended. Its report gives a place for each of the tasks 4.5 to 4.9 and the sentence that holds each scenario of skill text; no disputed test, no bug, no departure. Its own run of the whole suite: 63 passed.
- Checked by the session: the code writer left one half of the scenario The prose files of the grill restate no form unchecked. `skills/grilling/RUN.md` and `skills/grilling/LEDGER.md` both name `idea-to-code:context`, and neither holds `questions.yaml` or `run.yaml`: the scenario holds.
- (f) Test lock, by hand: no test file and no fixture differs from `cc6c2f1f`, committed or not.
- (g) The test list after the code writer (the whole suite): 63 passed. Tasks 4.1 to 4.9 ticked; the CLI reads each as done (27 of 37). Check command: 11 checks, 0 failed. Code commit: `805e7c6c` feat(context): record the stage of a run and open a design level.
- Too vague to test (test writer): the stage names of a run with no phase; the form of the resume line; the `by`, the source and the session of the record that the command writes; whether a name is matched whatever its case. The session decided each for the code writer: refused with exit 1; `Stage: <name>` with the slice in brackets; by `agent`, source `tool:context-send`, session from the environment; matched exactly.

### S5: The checklist from the recorded stage

- (a) Gate: S4's nine boxes are ticked.
- (b) Test writer: 21 new tests in `maintainer/test_context_send.py`, all red, no guard test, no stub. It wrote no test for the scenario A build of eleven slices and for the first case past twelve steps, and handed back an answer of the owner that the spec does not keep: the owner answered Never fold the slices, and the spec folds the slices into one step `Build`. Two rules of skill text have no test (No session types the checklist; the progress line in the message of a closed slice).
- The hand-back went to the owner as one question in the thread; the build stopped on it (see Stops).
- (b) again, after the owner's answer: a fresh test writer added 11 tests of the requirement A checklist past twelve steps folds around the open slices (its three scenarios and the edges of the order and the stop of the folds), all red; the 21 tests of the first writer are unchanged. The S5 block holds 32 new tests, no guard test, no stub.
- Too vague to test (second test writer): the slice in work among the slices furthest ahead; the state of `Verify and ship` once verify or ship has started; the name of the step of one done slice; done slices that do not stand in a row. The session decided each for the code writer: the slice in work always keeps its step, and the open slices before it fold when nothing else fits; `doing` from the start of verify to the end of ship; one done slice keeps its own step; only the done slices in a row from the first fold.
- (c) Red check, by hand (the whole suite): passed. 32 new tests fail on an assertion (no message carries `steps` today, and `stage` has no `--slice`); `CiHasNoPlannotatorTest` fails with them; 62 other test files pass.
- (d) Tests commit: `9148e870` test(context): cover the checklist built from the recorded stage (trailer `Tests-For: S5`).
- No break-check list for the code writer: S5 delivers no scenario of the two critical requirements.
- (e) Code writer: the option `--slice S<n>` of `stage`; the checklist (`steps`) in every message that the command sends, with the three folds; the rule of the checklist rewritten in `skills/inbox/SKILL.md` and `skills/slice-build/SKILL.md` (body 23,929 bytes); the reference extended. Its report gives a place for each of the tasks 5.2 to 5.5 and the sentences that hold the scenario No session types the checklist; no disputed test, no bug, no departure. Its own run of the whole suite: 63 passed.
- (f) Test lock, by hand: no test file and no fixture differs from `9148e870`, committed or not.
- (g) The test list after the code writer (the whole suite): 63 passed. Tasks 5.1 to 5.5 ticked; the CLI reads each as done (32 of 37). Check command: 11 checks, 0 failed. Code commit: `0d4e0c67` feat(context): build the checklist of a thread at every send.
- Added to the test list: `maintainer/test_tree_check_old_tool.py`.
- Too vague to test (test writer): what `<n>` of the progress line counts; whether `S0` is a slice; what a printed message holds of the checklist; a stage that names a slice the design does not hold; the phase steps after a fix round.

### S6: The openers of build, verify and ship

- (a) Gate: the boxes of S4 and S5 are ticked.
- (b) Test writer: 17 new tests in `maintainer/test_context_send.py` (11 red, 6 guard tests with their break check); no stub. It changed four lines of the S4 helper `StageBase.assert_marked`: the check that the stages before the current one share a mark runs only when a stage stands before it, because Intake of the build and Final review of Ship are the first stage of their phase. Four scenarios of skill text have no test (The slice-build skill names the call at each stage, The verify skill names the call at each stage, The ship skill names the call at each stage, The reference names each word and each exit code), and so have the order parts of Ship opens before the review and of A second pass opens.
- Added to the test list: `maintainer/test_tree_check_old_tool.py`, `maintainer/test_tree_check_files.py`, `maintainer/test_workflow_html.py`.
- (c) Red check, by hand (the whole suite): passed. 11 new tests fail on an assertion (no opener goes out at those stages today); 6 guard tests pass; `CiHasNoPlannotatorTest` fails with them; the tests of S4 pass with the changed helper; 62 other test files pass.
- (d) Tests commit: `297ba894` test(context): cover the openers of build, verify and ship (trailer `Tests-For: S6`).
- No break-check list for the code writer: S6 delivers no scenario of the two critical requirements.
- (e) Code writer: the map `OPENERS` of `skills/context/context-send.py` gains Intake of the build, Mechanical checks of verify and Final review of Ship; both `classDef` lines of the diagram set the text colour `#000` (a decision of the session); one paragraph names the call of each stage in `skills/slice-build/SKILL.md`, in `skills/verify/SKILL.md` and in `skills/ship/SKILL.md`; section 5.11 of `skills/context/REFERENCE.md` is complete. Its report gives a place for each of the tasks 6.2 to 6.5 and the sentence that holds each scenario of text; no disputed test, no departure. Its own run of the whole suite: 63 passed.
- Room in `skills/slice-build/SKILL.md` (body 23,929 bytes before, 23,230 after): the paragraph on the check of the trailer block after a tests commit moved, unchanged, into the new section `## Tests commit trailer check` of `skills/slice-build/CHECKS.md`, and part (d) points to it; the sentence on `--slice` of S5 went, because the new paragraph says the same. No rule was dropped.
- (f) Test lock, by hand: no test file and no fixture differs from `297ba894`, committed or not.
- (g) The test list after the code writer (the whole suite): 63 passed. Tasks 6.1 to 6.5 ticked; the CLI reads each as done (37 of 37, state `all_done`). Check command: 11 checks, 0 failed. Code commit: `4f90bcc2` feat(context): open the build, each verify pass and ship.
- Too vague to test (test writer): for the first stage of a phase, a mark of current cannot be told from a mark of done, because the names of the marks are free.

### S7: The slice-build skill sets no step of the checklist (fix slice, text only)

- Added by the session after the docs pass, as a slice of text only (Seam: The text of the skills; Depends on: S5): a `design.md` block and a `tasks.md` section with one task. No test writer, no tests commit, no test lock.
- (e) Code writer: rewrote the last sentence of part (g) of `skills/slice-build/SKILL.md` (the session sends the message of the closed slice with `context-send say`, with the commit and the progress line in its text; the send command builds the step, which holds no commit hash) and the sentence of the section A slice of text only of `skills/slice-build/NO-SPECS.md` (the session records the stage with `context-send stage "Code" --slice S<n>`; the command builds the step). It showed the Done when line with a search of `skills/slice-build/*.md`: `Build: S<n>` stands only in the two new sentences. Body of `SKILL.md`: 23,395 bytes. Its two commands passed (four test files; the check command).
- One assumption of the writer rests on a wrong reason (it took the `--stage "Code"` option of the runner for a record of the stage); the text needs nothing for it, because the paragraph of S6 names `context-send stage` at each stage.
- (g) Task 7.1 ticked; the CLI reads 38 of 38 done. Check command: 11 checks, 0 failed. Commit: `8ef388ec` fix(slice-build): leave each step of the checklist to context-send (trailer `Text-Only: S7`); it carries the `design.md` block and the `tasks.md` section of the fix slice.

## Assumptions

- S1, test writer. Which field names the thread? `reply_to` of the JSON on standard input.
- S1, test writer. Which words does the program get? `inbox call send_message -`, as the interface sheet gives them.
- S1, test writer. What form has the printed line? The first word is `ask`; the message id and the question id are words of their own.
- S1, test writer. How is the key "for the same questions" taken after a send? From `context-print cards` on a copy of the log without its `status` records.
- S1, test writer. Who writes the status of the command? By `tool`, with the source `tool:context-send`, as `decisions.md` says.
- S1, test writer. In what setting do the send tests run? A scratch repo with `global.plannotator: on`, `CLAUDE_CODE_SESSION_ID` set, a `started` event of the step `idea`, and a fake `plannotator` first on the search path that must never run.
- S1, test writer. What does an item of a round hold? The fields of a `question` record; a single pick has no `kind`.
- S1, test writer. How is the test of the real Plannotator recognised? By `real_plannotator` in its name, which S2 gives it.

- S1, code writer. What do `stage` and `say` do in S1? They exit 2 as unknown words; later slices build them.
- S1, code writer. Are `--reply-to`, `--attach` and `--pull` built now? Yes, because the spec gives them to every word; no test of S1 covers them.
- S1, code writer. What does a round whose blocks hold a home path do? It exits 1 and sends nothing (a part of S2, kept for safety).
- S1, code writer. Which source has a question that the command writes? `chat:<session>` when `CLAUDE_CODE_SESSION_ID` is set, else `tool:context-send`.
- S1, code writer. How are the cards of the result matched to the questions? By position, else by first line; a question that the result does not name gets no status, and the command exits 1.
- S1, code writer. What does a failed send print? The words of Plannotator on standard error, exit 1, and no chat form yet (S2).
- S1, code writer. Are the switch, `--print` and the path of no session built? No: S1 always sends; S2 builds them.
- S1, code writer. What does the text of the skills cover? Only `ask`.

- S2, test writer. What are lettered choices? The lines `a. <label>` of the chat form of `context-print cards --chat`.
- S2, test writer. How does standard error name the item and the field? By the place of the item in the file or its ask, and the name of the field.
- S2, test writer. How can a replayed send meet a question that holds a status? Only when another writer writes it during the send; the `run` list of the stand-in stands for that writer.
- S2, test writer. Does a run with no thread fail with the switch off? No: it prints and exits 0.
- S2, test writer. How can a log hold a home path? The question is written under another home folder.
- S2, test writer. How does the real `plannotator` get a scratch Inbox? With its test variables, a scratch home and a scratch data folder, as `RealInboxTest` does.

- S2, code writer. Where does the switch `global.plannotator` come from? From the checkout of the working folder (the workspace file first, then the file of the repo), because the run folder does not name the repo; not set counts as on.
- S2, code writer. How does the chat form read with an intro? The intro, an empty line, then the chat cards.
- S2, code writer. Is `--print` on a run with no thread refused? No, because nothing is sent.
- S2, code writer. How are the items checked before a write? With `context_core._check` and `_newest_started_step`, two private names of the core that have no public wrapper.
- S2, code writer. Which values turn the switch off? `off`, `no`, `false` and `0`, quoted or not.
- S2, code writer. Does `--reply-to` stand in for a missing thread? No: a run with no thread is still refused when the command sends.

- S3, test writer. What does unchanged mean? The body equals the file byte for byte, its last newline included.
- S3, test writer. How do `--attach` and `--pull` reach Plannotator? As the lists `attachments` and `pulls`, each value as given; the order is not checked.
- S3, test writer. What is the line of `say`? Exactly `say <message id>`, because `say` writes no record.
- S3, test writer. Does the rule of the switch hold for `say`? Yes: no call of Plannotator, and a run with no thread is no refusal.
- S3, test writer. How does the test of a missing file tell the built word from an unknown word? Standard error names the path of the file.

- S3, code writer. Does `say` refuse a text that holds a home path? No: the spec asks for the text unchanged and for no such check.
- S3, code writer. With the switch off and a missing file, which exit wins? Exit 2, because the file is read first.
- S3, code writer. Does `say` print on a run with no thread when the switch is off or `--print` is given? Yes.
- S3, code writer. Where does the message of a closed slice stand in the slice-build skill? In part (g).
- S3, code writer. Is the chat line a rule of its own? Yes: one bullet for the chat line, one for words typed in the chat.

- S4, test writer. How does a test see the marks of a diagram without one fixed drawing? Each stage is a node labelled with its name in a fenced `mermaid` block; a mark is a Mermaid class or a `style` line; the stages before the named one share a mark, the named one has its own, the later ones have none.
- S4, test writer. What is the line of `stage`? The word, the message id where one was sent, the record id.
- S4, test writer. With the switch off, what is printed? One line that names all the stages; other lines may stand beside it.
- S4, test writer. How is the stage of the replayed state read? Through `context-print resume`, because the interface sheet names no attribute of the state.
- S4, test writer. How does the test find the stage names in the type file? As the one map whose keys `idea`, `build`, `verify` and `ship` each hold a list of names, compared in order with the list of `docs/reference/README.md`.
- S4, test writer. Which phase has a record written with `--phase`? The phase given, so `Fix round --phase verify` is accepted.

- S4, code writer. Where can the call of Intake stand? Right after the event `started`, because the run folder exists only from then.
- S4, code writer. Which stage names of Ship does the type file hold? Those of the reference docs (`Push and checks`, `Ready and merge`), which the test checks.
- S4, code writer. How does the print of a stage look with `--print` or with no session? The body of the opener, then the line `stage <id>`.
- S4, code writer. What does a stage record in the phase `none` do? The rule `allowed_by_phase` refuses it.
- S4, code writer. What does an opener that holds a home path do? Exit 1 after the record is written, as `ask`.

- S5, test writer. Where is the checklist? The list `steps` of the JSON on standard input, each step with `step` and `status`; a step that is neither doing nor done is `todo`.
- S5, test writer. Where is the change folder of a run? `openspec/changes/<name of the run folder>/` under the working folder of the command.
- S5, test writer. How are the slices and their boxes read? The `### S<n>:` headings under `## Slices` of `design.md`, and the boxes of the section `## <n>.` of `tasks.md`.
- S5, test writer. What is the first stage of the build? A `stage` record in the phase `build`; before one exists the checklist holds the four phase steps.
- S5, test writer. Done or doing, when every box of a slice is ticked and the newest stage still names it? Done.
- S5, test writer. How does a refused slice show itself? Exit 2, with the form `S<n>` named on standard error.

- S5, second test writer. What does the progress line count? `S<n>` is the last done slice, and `<done>` counts every ticked box, also a ticked box of the slice in work.
- S5, second test writer. Which state has a folded step? The done slices `done`, the folded open slices `todo`, `Verify and ship` `todo` while neither phase has started.
- S5, second test writer. What happens with one done slice? A fold of it gains no step, so the folds go on to the open slices.
- S5, second test writer. How is the note checked? By containment, because the spec says in its note.

- S5, code writer. What does a send do when Plannotator refuses the list of steps? The real Plannotator refused `steps` for a session that it does not know (`validation_error` that names `agent_session`). The command then sends the same message once more with no `steps`, so a send never fails for its checklist. The code writer asked for a check of this choice (see the leads).
- S5, code writer. Which slice is `<n>` of the progress line? The highest done slice.
- S5, code writer. What is a slice whose section holds no box? Not done.
- S5, code writer. When does the list hold a step for each slice? Once the log holds a `stage` record in the phase `build`, and in the later phases too.
- S5, code writer. Which checkout holds the change folder? The nearest folder with `.git` at or above the working folder, else the working folder.
- S5, code writer. What does the list hold after the three folds when it still passes twelve? A last resort merges neighbouring slices that are not in work, so the list never passes twelve.

- S6, test writer. How are the marks read when the current stage is the first of its phase? The current stage holds a mark, and no later stage shares it.
- S6, test writer. What is a second pass of verify? A second `stage "Mechanical checks"` after the stages of the first pass and a `Fix round`.
- S6, test writer. What can the command show of Ship opens before the review? That the opener reaches the thread of a run whose verify ended, with a checklist that shows Verify done and Ship doing; the order against the guided review is skill text.
- S6, test writer. Is the reference file tested? No: no test of the repo reads `skills/context/REFERENCE.md` against a command, so the scenario is a rule of text.

- S6, code writer. Where does the call stand in the verify skill and in the ship skill? Once in each, in a paragraph after the order of the stages, not as a line in each stage section.
- S6, code writer. Does the verify skill say that the call runs again in each pass? Yes, because the scenario A second pass opens needs it.
- S6, code writer. Is the count of nine commands in the reference corrected? No: the text said nine already, as the scenario says.

## Bugs fixed, fix slices and leads

- Lead (session, S1): the code writer of S1 built past its slice (several items, the kinds `multi` and `text`, the home-path refusal, the resend), so 17 tests of S2 were guard tests and not red tests.
- Lead (session, S2): `skills/context/context-send.py` calls two private names of the core (`context_core._check`, `_newest_started_step`); a public function of the core would be the cleaner seam.

- Lead (session, S4): the diagram of an opener sets a light fill for the marks `done` and `now` and no text colour, so a dark theme may show light text on a light fill. The code writer of S6, who extends the openers, is told to set the text colour.

- Lead (session, S5): when Plannotator refuses the list of steps for a session that it does not know, `_send` of `skills/context/context-send.py` sends the message again with no checklist and says nothing on standard error. No scenario of the spec holds this behaviour, the match is a part of the refusal text (`agent_session`), and only the test of the real Plannotator reaches it, which a machine without `plannotator` skips. Verify should weigh a scenario, a stand-in test and a line on standard error for it.

- Lead (code writer of S6, Bugs left, text from before the change): section 5 of `skills/context/REFERENCE.md` opens with "All four are Python files", which is stale; the list of commands at the head of that file does not name `context-convert`, and the folder holds ten command files while the text counts nine commands.

- Fix slice S7: two sentences of the slice-build skill still told a session to set a step of the checklist (a miss of S5, found by the docs writer). The whole suite did not find it, because no test proves the text of a skill.

## Disputed tests

none

## Guard tests

- S1, `SendCommandStatusTest.test_the_answer_of_a_card_that_the_send_command_recorded_is_written`: guards A card that the send command recorded (the reader still writes the answer).
- S1, `SendCommandStatusTest.test_a_status_with_the_id_of_another_card_does_not_count_for_this_card`: guards A card that the send command recorded (a card whose id no status names still gets its status).
- S1, `SendCommandStatusTest.test_a_card_that_no_one_recorded_gets_its_status`: guards A card that no one recorded.

- S1: the break check of its three guard tests ran with S2 (each failed under its break).
- S2, 17 guard tests of `maintainer/test_context_send.py`, each with its break check: `RoundOfThreeQuestionsTest` (2: A round of three questions); `CardOfSeveralPicksTest` (3: A card of several picks, A built multi-choice card); `TextQuestionTest` (1: A text question); `ItemThatTheChecksRefuseTest.test_a_refused_item_sends_no_question_that_waited` (An item that the checks refuse); `RoundThatHoldsAHomePathTest` (2: A round that holds a home path); `FileThatDoesNotParseTest` (2: A file that does not parse); `PlannotatorRefusesTheSendTest` (2: the exit code and the log, Plannotator refuses the send); `RoundIsSentAgainTest` (2: The round is sent again, and the Done when line); `ReplayedSendTest.test_a_replay_of_a_round_with_no_status_records_each_question_once` (A replayed send is recorded once); `RealPlannotatorRoundTest` (1: A round through the real plannotator). They pass because the code of S1 already holds the behaviour.

- S3, `ReplyAttachmentAndPullTest.test_ask_passes_the_reply_the_attachments_and_the_pull_request`: guards A reply, an attachment and a pull request for `ask` (built in S1). Break check: two breaks, each caught.
- S3, `PrintOptionTest.test_ask_with_print_prints_the_body_and_its_key_and_calls_no_plannotator`: guards The print option for `ask` (built in S2). Break check: caught.

- S4, `ResumeStageTest.test_a_run_with_no_stage_prints_no_line_of_a_stage_guard` (`maintainer/test_context_print.py`): guards A run with no stage. Break check: caught.

- S6, five tests that a stage with no opener sends nothing: `BuildOpensTest.test_set_up_after_intake_of_the_build_sends_nothing`, `BuildOpensTest.test_intake_of_the_idea_phase_sends_nothing` (The build opens); `PassOfVerifyOpensTest.test_intake_of_verify_sends_nothing`, `PassOfVerifyOpensTest.test_reading_checks_after_mechanical_checks_sends_nothing` (A pass of verify opens); `ShipOpensTest.test_push_and_checks_after_final_review_sends_nothing` (Ship opens). Break check: one break, all five caught it.
- S6, `ChecklistFollowsTheSliceTest.test_the_message_after_tests_first_of_s3_shows_build_s3_doing`: guards The checklist follows the slice (built in S5). Break check: caught.

## Base failures and checkout failures

none

## Failed checks

- S1, red check: the break check of its three guard tests was not asked for at S1. It ran at S2 (b), and each test failed under its break. Nothing was restored or changed.

## Stops

- S5 (b), 2026-12-19: a hand-back of the test writer, an answer of the owner that the spec does not keep. The owner answered in the Idea phase Never fold the slices (the steps after the build fold into one, then the finished slices fold into one); the spec and task 5.3 fold all slice steps into one step `Build` past twelve. Cause: a mistake of the session in the plan. One question went to the owner in the thread, with the event `stopped`. Answer of the owner, the same day: Never fold the slices, as you answered. The session edited the spec of the command (a new requirement A checklist past twelve steps folds around the open slices, with three scenarios), removed the requirement A long build falls back to one checklist step of the inbox spec, edited task 5.3 and the design, wrote a decision that replaces the one of Program design, printed `decisions.md` again and committed the edit as `9152327c` docs(openspec): never fold the slices of a checklist into one step. The build resumed with the event `started`, and a fresh test writer adds the tests of the fold.

## Project rules and check command

- Project rules: i2c.yaml repo.rules.release, repo.rules.pull_request, repo.rules.merge, AGENTS.md ## Text rules
- Check command: `python3 -I -B maintainer/check_tree.py`, through the runner: 11 checks, 0 failed (at the code commit of S1).

## Whole suite and docs

- The whole suite after the last code commit `4f90bcc2`, before the docs writer: 63 passed, 0 failed.

- Docs writer: corrected `docs/reference/README.md` (How the agent asks a question; the new sections Where a run talks, The command `context-send`, The stage opener, The checklist of the thread; The log), `docs/reference/idea.md`, `build.md`, `verify.md`, `ship.md`, `optional-parts.md` and `docs/design/context-system.md` (the sender, the type `stage`, the flow of a question round). No doc held the words eight commands or eight rules. Its two commands passed.
- Assumptions of the docs writer: the sentences of the design doc on fifteen types of the first release stay, with a note that `stage` came later; the opener, the checklist and the command stand in sub-sections of The log of the reference; it gives no reason why the first message of a thread stays with the session, because the skill gives none.
- Finding of the docs writer: part (g) of `skills/slice-build/SKILL.md` still told a session to set the step `Build: S<n>` to `done` with the commit hash in the note, against the scenario No session types the checklist of S5. The session found the same in the section A slice of text only of `skills/slice-build/NO-SPECS.md`. The report of the code writer of S5 said that no such sentence was left; that was wrong. A fix slice S7 corrects both sentences before the docs commit.

## Docs commit

- `81620a6c` docs(reference): describe the send command and the stage of a run (seven files under `docs/`). Check command before it: 11 checks, 0 failed.

## Numbers

| Slice | Scenarios | Tests | Seconds of its test list |
| --- | --- | --- | --- |
| S1 | 11 | 29 | 539.4, 517 |
| S2 | 15 | 30 | 535.3, 338.3 |
| S3 | 6 | 14 | 314.2, 321 |
| S4 | 16 | 27 | 310.2, 318.4 |
| S5 | 22 | 32 | 427.5, 346.4 |
| S6 | 13 | 17 | 378.8, 379.4 |

| Stage | Seconds of the whole suite |
| --- | --- |
| Set-up | 457.7 |
| Whole suite and docs | 382.6 |
| Whole suite and docs | 380.7 |

The whole suite ran in the stage Whole suite and docs twice: after the last code commit of S6, and after the docs commit; both runs passed with 63 test files, and the check command passed after the docs commit with 11 checks. The repo names no `repo.commands.test_scope`, so each run of the test list of a slice was the whole suite.

## Fix round

Round 1 of the verify run, after pass 1 (full, `00bdc70f..1f53676b`). Base: main.

### Findings, routes and outcomes

Thirty-one records of the kind finding, which are about nineteen separate defects. Records on one line name the same defect.

| Records | Check | Defect | Route | Outcome |
| --- | --- | --- | --- | --- |
| F1, F4 | scenario_line, docs | One new test of `maintainer/test_context_inbox.py` had no `Scenario:` line. F4 repeats F1: the first docs reader got a wrong brief from the session. | test-first | fixed in `72a63fde` |
| F3, F29, F36 | unasked, openspec, decisions | A message whose checklist Plannotator refused went out again with no checklist, and the command said nothing. | owner, then test-first | fixed in `7320b60f`: the resend stays and one line on standard error says so, on the owner's answer |
| F34 | decisions | In a build with no message at a tests commit, the checklist never showed a slice as in work. | owner, then test-first | fixed in `7320b60f`: a stage with no opener replaces the checklist with no message, on the owner's answer |
| F12 | unasked | A round whose answer names no card for a question exits 1 (sent, not recorded); no requirement named it. | owner | answered: kept as built, written into the spec in `72a63fde`, with a guard test |
| F18 | unasked | A stage on a run with no `started` event exits 1; no requirement named it. | owner | answered: kept as built, written into the spec in `72a63fde`, with a guard test |
| F6, F9, F30, F33 | unasked, openspec, decisions | The fold of a checklist past twelve steps had two folds that the spec does not hold. | fix | fixed in `7320b60f`: both removed |
| F15 | unasked | `stage` refused an opener whose text holds a path under the home folder. | fix | fixed in `7320b60f`: removed |
| F19 | unasked | `say` and `stage` printed their text after a failed send. | fix | fixed in `7320b60f`: removed |
| F32 | decisions | The head comment of `context-send.py` named only the four design levels as stages with an opener. | fix | fixed in `7320b60f` |
| F7, F10 | code_review | Two skill lines used the word batch, against the glossary entry Round. | fix | fixed in `7320b60f` |
| F13, F16 | code_review | The inbox skill told a session to send by hand a body printed with `--print`, against ADR-002. | fix | fixed in `7320b60f` |
| F31 | openspec | Four skills taught two calls for a question, where `context-send ask --file` is the one call. | fix | fixed in `7320b60f`, also at one more line of `skills/idea/LEVELS.md` |
| F35 | decisions | A decision named the start text of the compaction hook as a part of the change; the diff leaves the hook untouched. | fix | fixed in `72a63fde` by a decision of the session that replaces it: the text sends nothing and stays (`decisions.md`, Changed in the build) |
| F2 | adr | ADR-002 stated two consequences that were not facts of the chosen option. | docs | fixed in `eed0304c` |
| F37 | docs | The reference said a session sends a body printed with `--print`. | docs | fixed in `eed0304c` |
| F38 | docs | The reference told three folds while the code had five. | docs | fixed: the code has the three folds since `7320b60f`; `eed0304c` adds that they are the only folds |
| F39 | docs | The docs said every message carries the checklist. | docs | fixed in `eed0304c`: a refused list goes out with no checklist |
| F40, F41, F42, F43, F44, F45 | docs | Six stale sentences of `docs/design/context-system.md` (the status `sent` of the reader, the cards print, the exit table, the exit 1 list, the resume print). | docs | fixed in `eed0304c` |

### Questions put to the owner

One Inbox message with three questions, before any writer started.

- In a build with no message at the tests commit, when does the checklist show a slice as in work? Answer: the stage call updates the checklist, with no message.
- When Plannotator refuses the checklist of a message, does the message still go out? Answer: the message goes out with no checklist, and the command says so. The owner's note asked for an experiment.
- Two error cases that the plan does not name: do they stay as built? Answer: keep both as built, and write each into the spec.

The experiment ran against the real Plannotator in a scratch Inbox. A call with a list of steps is refused with `validation_error: agent_session` when the call names no session; the variable `CLAUDE_CODE_SESSION_ID` alone names none; the option `--session <id>` names one, also for a session that Plannotator never saw; the action `steps` alone is refused in the same way; the same message with no list goes out. One sentence of the session's question was wrong (it said a session that Plannotator does not know) and was corrected to the owner. From the experiment the session decided that the command names its session on every call with `--session`, recorded in `decisions.md`.

### Commits of the round

- `72a63fde` test(context): cover the session of a call and the checklist at a stage (trailer `Tests-For: verify`). It carries the spec edits of the owner's answers (seven new scenarios and two new requirements in `specs/context-send/spec.md`), `design.md` and `decisions.md`. Fifteen new tests (seven red, eight guard tests) and twenty-four changed tests (sixteen red); each guard test passed a break check. Red check: the whole suite, 62 test files passed and `test_context_send.py` failed with 23 failures and no error.
- `7320b60f` fix(context): name the session and update the checklist at a stage. Test lock against `72a63fde`: no line. Whole suite: 63 passed. Check command: 11 checks, 0 failed.
- `eed0304c` docs(reference): describe the checklist at a stage and the session. Check command before it: 11 checks, 0 failed. Whole suite after it: 63 passed. Check command after it: 11 checks, 0 failed.

### Assumptions of the writers

- Test writer: the tests match key words of each line on standard error (`checklist` and a form of `refuse`; `not recorded`; `phase` and `started`), not its whole text, because the spec does not give the text. The stand-in program takes the option `--session`, the action `steps` and an answer key `refuse_steps`. The edges Plannotator off and no session of a stage stand under the scenario A printed stage updates no checklist.
- Code writer: a stage with no opener on a run with no thread makes no call and exits 0. The line of a refused or failed update holds the first line of the error of Plannotator behind a fixed sentence.
- Docs writer: the refusal of a home path is told for a round only, as the code has it. The three folds needed no change beyond the word only.

### Leads

- The thirteen leads and the one item outside the change of pass 1 stand in the debt log as D261 to D274 and in the log of the run. Lead F20 (the stale head comment) is closed by the fix of F32.
- Three older lines on the cards of the Idea phase (`skills/grilling/LEDGER.md` and `skills/idea/LEVELS.md`) still write a card with `context-record add question`. The change did not touch them, so they are outside this round.
- A mistake of the session in pass 1: the brief of the first docs reader held a section of the mechanical checks. A second docs reader ran with the right brief.

### Project rules and check command

- Project rules: i2c.yaml repo.rules.release, repo.rules.pull_request, repo.rules.merge, AGENTS.md ## Text rules
- Check command: `python3 -I -B maintainer/check_tree.py`, through the runner: 11 checks, 0 failed (at the fix commit).

## Fix round

Round 2 of the verify run, after pass 2 (full, `00bdc70f..46031550`). Base: main. Pass 2 found every finding of pass 1 gone.

### Findings, routes and outcomes

Fifteen records of the kind finding, which are about ten separate defects. Records on one line name the same defect.

| Records | Check | Defect | Route | Outcome |
| --- | --- | --- | --- | --- |
| F46, F47 | scenario_line, fails_when_line | A helper of a test class of round 1 had a name that starts with `test`, so it ran as a test with no `Scenario:` line and no `Fails when:` line. | test-first | fixed in `54544efb`: renamed |
| F58 | code_review | The inbox skill told a session to close the item of a gate with `done` and to withdraw a question with `supersedes`, which `context-send say` could not pass, so that message could go only by hand, against ADR-002. | owner, then test-first | fixed in `1d2dd244`: `say` takes `--done` and `--supersedes`, on the owner's answer |
| F59 | decisions | A message whose checklist Plannotator refused went out with no checklist only for one kind of refusal. | test-first | fixed in `1d2dd244`: any `validation_error` of a message that carries the list is sent again with no list, as the owner's answer of round 1 says |
| F55 | openspec | The fold of the open slices furthest ahead could take the open slice right after the slice in work. | test-first | fixed in `1d2dd244` |
| F56, F57 | openspec, decisions | Done slices folded only in a row from the first slice, so a checklist could stay past twelve steps. | test-first | fixed in `1d2dd244`: each run of two or more done slices folds |
| F54 | unasked | `ask` refused a round when the words before the cards hold a path under the home folder. | fix | fixed in `1d2dd244`: only the blocks are checked |
| F60 | decisions | A decision of the agent still said that any text with a home path is refused. | fix | fixed in `54544efb` by a decision of the session that replaces it (`decisions.md`, Changed in the build) |
| F61 | decisions | The verify skill and the ship skill said a report of a pass is shown in the reply, with no case for Plannotator on. | fix | fixed in `1d2dd244` |
| F62 | decisions | The slice-build skill said every question to the owner is one chat message. | fix | fixed in `1d2dd244` |
| F48 | adr | ADR-002 said a question cannot be sent without its record. | docs | fixed in `46df61b2` |
| F63, F64, F65 | docs | Three sentences of the reference of the command: one against its own section, and two lists of exit causes that left out cases. | docs | fixed in `46df61b2` |

The fix commit also carries the rule of finding F31 of pass 1 at the lines that round 1 had left: the cards of the Idea phase and the questions of the write stage are items of the file of `context-send ask`, and each sentence names the field of an item where it named an option of `context-record add question`.

### Questions put to the owner

One Inbox message with one question, before any writer started.

- How does a session close the open item of a gate, now that the command sends its messages? Answer: the word `say` takes the two fields as options.

### Commits of the round

- `54544efb` test(context): cover the options of say and a refused checklist (trailer `Tests-For: verify`). It carries the spec edits (six new scenarios in `specs/context-send/spec.md`), `design.md` and `decisions.md`. Fourteen new tests (thirteen red, one guard test), three changed tests; each guard test passed a break check. Red check: the whole suite, 62 test files passed and `test_context_send.py` failed with 14 failures and no error.
- `1d2dd244` fix(context): close an item with say and fold each run of done slices. Test lock against `54544efb`: no line. Whole suite: 63 passed. Check command: 11 checks, 0 failed.
- `46df61b2` docs(reference): describe the options of say and a refused checklist. Check command before it: 11 checks, 0 failed. Whole suite after it: 63 passed. Check command after it: 11 checks, 0 failed.

### Assumptions of the writers

- Test writer: the wording of a `validation_error` that names a step is made up, because the evidence says only that the error names the step. A refusal of another kind is a refusal with another code (`session_mismatch`, `session_ambiguous`), and the code decides, not the words of the message. The note of the progress line stands only on the last step of done slices.
- Code writer: runs of done slices fold from the left, each only while the list still passes twelve, and the progress line goes on the last run folded. With no slice in work, no open slice keeps a step by that rule. The phase of a card is the phase of the newest `started` event, since an item of the file holds no phase.

### Leads

- The six new records of pass 2 that are no finding stand in the debt log as D276 to D281 and in the log of the run.
- In a build that runs its slices out of order, the progress line names the highest done slice (`S12 of 14 done` with eleven slices done). The spec says no more, and a build in order never shows it.
- A build out of order can still hold more than twelve steps after the three folds. Its messages then go out with no checklist, and one line on standard error says so.
- The session stopped its own run of the whole suite once in this round, to send the code writer back for sentences that still named an option where an item has a field.

### Project rules and check command

- Project rules: i2c.yaml repo.rules.release, repo.rules.pull_request, repo.rules.merge, AGENTS.md ## Text rules
- Check command: `python3 -I -B maintainer/check_tree.py`, through the runner: 11 checks, 0 failed (at the fix commit).

## Fix round

Round 3 of the verify run, after pass 3 (full, `00bdc70f..16ecc72e`). Base: main. Pass 3 found every finding of pass 2 gone. This is the last round that the session runs by itself.

### Findings, routes and outcomes

Ten records of the kind finding, which are about eight separate defects. Records on one line name the same defect.

| Records | Check | Defect | Route | Outcome |
| --- | --- | --- | --- | --- |
| F84 | openspec | The design, a spec scenario and ADR-003 say that the replay of the core gives the stage of a run. The code had no replay rule for it, and two places each searched the log for the last stage record. | test-first | fixed in `51abc7f3`: the type file of the stage holds a replay rule that fills the list `stages`, and both places read it |
| F68 | adr | The context paragraph of ADR-003 said the owner wants a stage diagram at each stage. The owner's answer names fewer places. | docs | fixed in `fd068c98` |
| F75, F83 | decisions, docs | The design doc said the agent closes a card that the owner answered in the chat, with a field of the Inbox tool. No skill tells a session to, and the send command has no option for it. | docs | fixed in `fd068c98`: the step says what the skills do |
| F77, F78 | docs | Two sentences still said a card is written with `context-record add question`. | docs | fixed in `fd068c98` |
| F79 | docs | The reference of Ship still showed the report of the last pass as text in the reply. | docs | fixed in `fd068c98` |
| F80 | docs | The reference of the build still said all done slices fold into one step. | docs | fixed in `fd068c98` |
| F81, F82 | docs | The design doc still called `context-record` the one command that writes the log. | docs | fixed in `fd068c98` |

### Questions put to the owner

None. The session closed F84 with a decision of its own (`decisions.md`: How does the replay of the core give the stage of a run?): a replay rule of the kind `open`, which the core holds already, in place of a new kind of rule or of a reworded plan.

### Commits of the round

- `8d2131d3` test(context): cover the stage in the replay of the core (trailer `Tests-For: verify`). It carries `design.md` (the block The stage record of the interface sheet) and `decisions.md`. Two new tests, both red. Red check: the whole suite, 62 test files passed and `test_context_core.py` failed with 2 failures and no error.
- `51abc7f3` fix(context): give the stage of a run through the replay. Test lock against `8d2131d3`: no line. Whole suite: 63 passed. Check command: 11 checks, 0 failed.
- `fd068c98` docs(reference): describe the stage in the replay, fix stale text. Check command before it: 11 checks, 0 failed. Whole suite after it: 63 passed. Check command after it: 11 checks, 0 failed.

### Assumptions of the writers

- Test writer: the state holds ids and no records, so a test finds the record of the last id in the records of the log. Nothing closes a stage record, so the tests hold only the order in which the records were added.
- Code writer: none.
- Docs writer: the notes under `docs/research/` and the history parts of ADR-001 and ADR-002 are records of their time and stay as they are. The session sent the docs writer back once: its first text for the Confirmation of ADR-003 left out the tests of the record command, which still write a stage, so the Confirmation keeps them and names the tests of the core for the replay.

### Leads

- The docs writer searched every doc for each rule that the change touched, term by term (who writes a question or a card, where a report goes, the fold, which commands write the log, a send by hand, where an opener is sent, how the stage is read, a refused checklist, the home-path refusal, the options of `say`), and read each hit in its paragraph.
- The eight new records of pass 3 that are no finding stand in the debt log as D282 to D289 and in the log of the run.
- A card that the owner answers in the chat stays open in the Inbox: no skill closes it, and `context-send say` has no option for the field of Plannotator that would show the owner's words on the card. A candidate for the change on how a run writes to the owner.

### Project rules and check command

- Project rules: i2c.yaml repo.rules.release, repo.rules.pull_request, repo.rules.merge, AGENTS.md ## Text rules
- Check command: `python3 -I -B maintainer/check_tree.py`, through the runner: 11 checks, 0 failed (at the fix commit).

## Fix round

Round 4 of the verify run, after pass 4 (full, `00bdc70f..34f7f32b`). Base: main. Pass 4 found every finding of pass 3 gone. The three rounds that a verify run starts by itself were used, so this round started on the owner's answers.

### Findings, routes and outcomes

| Records | Check | Defect | Route | Outcome |
| --- | --- | --- | --- | --- |
| F88 | docs | The reference of the send command said that a stage with no opener only writes its record. Such a stage also updates the checklist of the thread. | owner, then docs | fixed in `707f6b47` |
| F90 | result_gate | The run rules told the session to ask which of several waiting runs the owner means with `context-send ask`, which needs a run that is not picked yet. The record is written for the owner's answer on the lead F87 (debt entry D292). | owner, then fix | fixed in `17108353`: the sentence says what the Idea skill says and names no send command |

### Questions put to the owner

One Inbox message with two questions, after the pass that followed the third round.

- One stale sentence in the reference of the send command: fix it, or keep it? Answer: fix it.
- A slip in the run rules that verify filed as a lead: fix it in the same round, or leave it in the debt log? Answer: fix it in the same round.

### Commits of the round

- No tests commit: the round changes one sentence of a skill and one sentence of a doc, and neither is proven by a test.
- `17108353` fix(grilling): ask which run before any write, with no send command. Test lock against `8d2131d3`, the newest tests commit: no line. Whole suite: 63 passed. Check command: 11 checks, 0 failed.
- `707f6b47` docs(reference): say what a stage with no opener does. Check command before it: 11 checks, 0 failed. Whole suite after it: 63 passed. Check command after it: 11 checks, 0 failed.

### Assumptions of the writers

- Text writer: the other questions that are asked before a run exists (the name of a run, resume or a new name, a run in work) name no send command and stay as they are. The session sent the writer back once: its first sentence said the question is asked in the chat, which neither skill file held.
- Docs writer: the sentence points to the next section of the page for the conditions of the update, in place of a second copy of them.

### Leads

- The three other new records of pass 4 that are no finding stand in the debt log as D290, D291 and D293, and in the log of the run. The entry D292 of the lead F87 is fixed by this round and can be closed at the next tidy of the debt log.

### Project rules and check command

- Project rules: i2c.yaml repo.rules.release, repo.rules.pull_request, repo.rules.merge, AGENTS.md ## Text rules
- Check command: `python3 -I -B maintainer/check_tree.py`, through the runner: 11 checks, 0 failed (at the fix commit).

## Fix round

The merge round, after pass 5 (scoped, `34f7f32b..920d9448`), which passed. Base: main. A merge round is a round of its own, outside the count of three. Ship started and tested the merge with the default branch: the working branch conflicted with it.

### Findings, routes and outcomes

| Records | Check | Defect | Route | Outcome |
| --- | --- | --- | --- | --- |
| F95 | merge | The working branch conflicted with the default branch at `8b10280b` in `skills/ship/SKILL.md`: the default branch split the ship skill by condition, and this change edited two of the same lines. | merge | fixed in `cceacd08` |

### What the merge brought

Two commits of the default branch: the split of five large skills by condition (`0788852e`) and release 0.15.0 (`8b10280b`). The merge staged 49 files of the default branch and held one conflicted file.

The merge writer resolved the one conflict, in items 1 and 2 of the stage Final review of the ship skill: item 1 takes the sentence of the default branch, with its link to the new file `skills/ship/FAILURES.md`; item 2 keeps the sentence of this change on where the report of the last pass goes. The writer changed no other file, staged nothing and added no file: the three lists of the round held.

The session searched the seven files that the default branch added under `skills/` for instructions that this change retired (a card printed and sent by hand, a checklist step set by hand, a report shown in the reply) and found none.

### Questions put to the owner

None.

### Commits of the round

- `cceacd08` chore(ship): merge main with the skill split and release 0.15.0. The one merge commit of the round. Whole suite on the merged tree before it: 64 test files passed, 0 failed (the default branch brought one test file). Check command: 11 checks, 0 failed.

### Assumptions of the writers

- Merge writer: none.

### Leads

- The session tested the merge before the final review, which the ship skill places after it, so that the owner reviews the merged result once.
- The four records of pass 5 that are no finding stand in the debt log as D294 to D297 and in the log of the run.

### Project rules and check command

- Project rules: i2c.yaml repo.rules.release, repo.rules.pull_request, repo.rules.merge, AGENTS.md ## Text rules
- Check command: `python3 -I -B maintainer/check_tree.py`, through the runner: 11 checks, 0 failed (at the merge commit).
