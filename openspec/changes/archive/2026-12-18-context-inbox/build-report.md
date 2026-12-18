# Build report: context-inbox

Base: main

Project rules: i2c.yaml repo.rules, AGENTS.md ## Text rules

The commit rule of the run: title only, 71 characters or fewer, always with a scope.

Check command: `python3 -I -B maintainer/check_tree.py`, passed before each commit

## Slices and commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1: A settled reaction becomes a record | `66c8c90` test(context): read a settled Inbox reaction into an interaction record; correction `9a5265c` test(context): let the core type test accept later type files | `780ec5d` feat(context): read a settled Inbox reaction into an interaction record |
| S2: The reader stops on an unknown format | `b9b6a06` test(context): stop the Inbox read on a line of an unknown format | `a7ca809` feat(context): stop the Inbox read on an unknown format |
| S3: A card is matched to an open question | `b0acb5a` test(context): match an Inbox card to an open question by first line | `6d05140` feat(context): match an Inbox card to an open question |
| S4: A sent answer becomes an answer record | `ca568df` test(context): turn a sent Inbox answer into an answer record | `c6ef6bd` feat(context): write a sent Inbox answer as an answer record |
| S5: An unmatched answered card is a fault | `00fb2d4` test(context): fault on an answered Inbox card that matches no question | `97ea95b` feat(context): fault on an answered Inbox card with no question |
| S6: Comments, annotations and verdicts become interaction records | `9db7bf2` test(context): turn Inbox comments, annotations and verdicts to records | `0cb0ab5` feat(context): record Inbox comments, annotations and verdicts |
| S7: An attachment becomes an artifact record | `73e2c3f` test(context): turn an Inbox attachment to an artifact record | `6bdf68b` feat(context): record an Inbox attachment as an artifact |
| S8: A deleted thread is not read twice | `7daaae5` test(context): reread a rewritten Inbox with no duplicates, in a budget | `56c1643` feat(context): read a rewritten Inbox once, within a budget |
| S9: No Inbox, no thread and wrong calls | `a8825d1` test(context): cover the Inbox read with no data folder or thread | `985c66f` feat(context): read with no Inbox or thread, exit 2 on wrong calls |
| S10: A real Inbox is read (tests only) | `76da23a` test(context): read a real Inbox written by Plannotator | `be15867` chore(context): close the real Inbox slice, a test-only slice (tasks.md only) |
| S11: A card answered after its question was settled | `b2f4180` test(context): cover a card answered after its question was settled | `681f160` feat(context): add late answers for cards of a settled question |
| S12: The resume print shows what the Inbox brought | `4bc27e0` test(context): cover the inbox answers, reaction and seq in resume | `3279515` feat(context): show what the Inbox brought in the resume print |

The order of the build was S1 to S12. The plan has 12 slices, and the build added no fix slice. All 36 of 36 tasks are done. S10 has one task, a test, and no code step.

The plan commits are `1c7d11e` docs(context): plan the Inbox reader of the context system, `f4e9ac0` docs(context): keep the raw Inbox thread in the run folder, and `820632b` docs(context): record the plan gate of the Inbox reader. They were rebased from the plan gate's `2bf7506`, `80edf4c` and `7988f4e` onto `879d694` on 2026-12-13.

Docs commit: `9c4d960` docs(context): describe the built Inbox reader in the design. It holds the status paragraph, the late-answer row, two interface-sheet bullets marked for changes 3 to 5, and the resume-print row.

Suite after the docs commit:
2476 tests OK, 8 skipped (exit 0). The check command passed: 19 checks, 0 failed.

The change is stacked on change 1. Its branch sits on `879d694` chore(context): record the result gate of the core, the last commit of context-core. Origin/main is 2 commits ahead: the workspace change (emil-jacero/idea-to-code#55) and the 0.11.0 release. The build did not merge or rebase onto them. The rebase waits for the reconcile pass after the Ship release.

Before the first slice, `claims check` on the change folder exited 2. The ledger of all six changes lives in `openspec/changes/context-core/`. On that ledger the check listed claim c9. Its source is a branch and path (`origin/docs/capture-system:docs/design/capture-system.md`), which the check cannot diff. The session looked it up by hand: the last change of that file is 2026-12-06, before the `read_at` of the claim. The mark stayed true, so `claim update` ran, and the first tests commit (`66c8c90`) carries `context-core/questions.yaml` and its `.sha256`. The baseline suite before the first writer was 2399 tests OK, 8 skipped. The tree check ran 19 checks, 0 failed.

## How the session ran the build

Each slice went through these steps:

- the test writer (Opus, size large);
- the red check and the tests commit (Opus);
- the code writer (Sonnet, size medium);
- the close step (Sonnet): the test lock, then the full suite in the background with a log in the session's scratch folder, then the box ticks and the code commit.

The docs writer was Sonnet. The session ran the build as four workflow runs.

- Run 1 ran the S1 test writer, the red check, the tests commit `66c8c90` and the first S1 code writer. It stopped at a disputed test (see Stops).
- Run 2 resumed at the S1 code writer and closed S1 to S8. It stopped at the red check of S9.
- Run 3 resumed at the S9 code writer and closed S9. It stopped at the red check of S10.
- Run 4 ran S11 and S12 to the end.

The session committed the correction `9a5265c` (Tests-For: S1), the S9 tests `a8825d1` and the S10 slice itself, outside a run.

## Assumptions of the writers

Each line gives the assumption, then the question that it answered. Where the writer gave no question, the question is phrased here.

### S1

- Test writer: The primary checkout is found from the working folder or from the run folder, and the test makes both readings work (what is the root of the primary checkout, since the interface sheet gives no rule?).
- Test writer: The data folder keeps `inbox/projects/<key>/project.json`, `messages.jsonl`, `questions.jsonl`, `annotations.jsonl`, `inbox/seq.json` and `inbox/inbox.json`, taken from the installed Plannotator binary's own strings, read only (where does the data folder keep its files?).
- Test writer: The reaction label is `ack.label`, and `ack.settled_seq` equals the seq of the settling line, so the source is `inbox:<message id>#13` (which label and which seq go into the record?).
- Test writer: `of` holds the bare id of the message that got the reaction (which form of the message goes in `of`?).
- Test writer: The fixture makes the cursor 14 whichever lines the reader counts (is the cursor the newest seq of every line read, or only of linked-thread lines?).
- Test writer: `inbox-cursor.json` is checked by value only: 14, 20, `0.29.29`, the byte size of `messages.jsonl` and the three file names (how is a file checked when the spec names no keys?).
- Test writer: The raw copy equals the linked-thread lines byte for byte, each ending in a newline, and the fixture lines are written compact (does the copy end each line with a newline?).
- Test writer: The copy scenario has four lines of the linked thread, and three yield no record. The spec's example has three lines and one with no record. The property is the same: every line is copied (can the counts differ from the spec's example?).
- Test writer: The tests link the thread with the real `context-record add event --kind thread` (how does the run link a thread?).
- Test writer: Every reader run gets both `--data-dir` and PLANNOTATOR_DATA_DIR at a scratch copy, with HOME at a scratch folder, so the owner's Inbox is never touched (is the real Inbox safe during the tests?).
- Code writer, round 1: The cursor is the highest seq of any line in the three files of the matched project, so the fixture gives 14 (what counts as the newest seq?).
- Code writer, round 1: The root is the parent of `git rev-parse --git-common-dir` in the current folder, else the current folder, compared by realpath (how is a project's root found?).
- Code writer, round 1: A settled reaction writes a record on the first snapshot of a message id whose ack is settled and delivered. Earlier snapshots are compared, and the dedupe by source is added too (when does a settled reaction write a record?).
- Code writer, round 1: A read with no linked thread prints `cursor <previous seq or 0>` and writes nothing. S9 owns the off note (should a read with no linked thread write a cursor?).
- Code writer, round 1: The cursor file keys are `seq`, `seq_floor`, `sizes` (keyed `<project key>/<file name>`) and `version` from `inbox.json` (which keys does the cursor file hold?).
- Code writer, round 2 and 3: `interaction.yaml` leaves the S11 items out, since task 11.1 adds them (does the type file hold the S11 items now?).
- Code writer, round 3: The entry function is `run_cli`, since the tree check bans the bare word `main` anywhere in the tree (how to fix the check 7 hit on `main`?).

### S2

- Test writer: No stub is needed, since `skills/context/context-inbox.py` exists from S1, so every red test fails on an assertion.
- Test writer: Each case is a folder under `maintainer/fixtures/context/inbox/format/` whose lines the test appends to the file of the same name, on top of the S1 fixture (how are the fixtures of task 2.1 shaped?).
- Test writer: Every break line belongs to the linked thread, so the tests pass under either reading of "every line" (does the check apply only to lines of linked threads?).
- Test writer: Each case puts a v1 settled reaction at seq 16 before the break at seq 17, and the tests require no new record (does "write no record" cover records before the break line?).
- Test writer: The cursor file stays byte for byte after an earlier good read, and none appears on a first read (what does "as before" mean for the cursor file?).
- Test writer: The tests assert the log and the cursor only, not the raw copy, since the raw-thread requirement copies every line of a linked thread (what does "nothing is written" cover?).
- Test writer: The extra-field case passes before the code and is a guard (see Guard and early tests).
- Test writer: The relied-on fields are `id` and `record.thread_id` for a message, `id`, `record.message_id`, `record.key` and `record.prompt` for a question, and `id` and `record.thread_id` for an annotation. A missing, null or empty value counts as missing (which fields count as relied on?).
- Test writer: Only lines with seq above the cursor are checked, since earlier lines were checked at an earlier read (which lines does the check cover?).
- Test writer: The stderr line names the bare field (`v`, `kind`, `prompt`), and a kind of another file counts as an unknown kind with the field `kind` (what does the message name?).
- Test writer: The check covers the lines of all threads of the project, and after a break later lines are not read or copied (does the check cover unlinked threads?).
- Test writer: A line that is not valid JSON or has no integer seq is skipped silently, as in S1 (is it a format break?).

### S3

- Test writer: The tests go in `maintainer/test_context_inbox.py` as class `CardMatchTest` (which test file, since task 3.2 names none?).
- Test writer: A card is a `question` line of `questions.jsonl`. It belongs to a linked thread through `record.message_id`, since a question record has no `thread_id`. Its first line is `record.prompt` (what is a card in Plannotator's files?).
- Test writer: The lines of `inbox/.../card/<case>/` are appended at test time at seq 15 to 17, and `seq.json` stays 20 (how do the fixtures get in?).
- Test writer: "Names that question" means the `about` of the status equals the question id, and `ref` is `<message id>/<key>` (what does the status hold?).
- Test writer: The output line is `<id> status sent`, with `cursor 16` last (what is the output line?).
- Test writer: The card seen again changes by a new revision with a changed `holds_up`, so no shape of `answer` is invented. There are two tests, across two reads and in one read (what change of state does a card seen again get?).
- Test writer: The normalization test adds a second open question, so a reader that names every open question fails (how does the test tell a right match from any match?).
- Code writer: A status `sent` about the question with the same `ref`, from the log or from earlier in the read, counts as already sent. A second card with the same first line gets its own status (which statuses count as sent?).
- Code writer: The first open question in log order wins when several share a first line (which question wins?).
- Code writer: The reader writes the status by tool, with source `inbox:<card id>#<seq>` (who writes the status?).
- Code writer: A card that matches only a settled question writes nothing in S3, and S11 owns it (what does a settled match do?).
- Code writer: The open questions are those of the replay at the start of the read (which questions are open?).

### S4

- Test writer: The answer of Plannotator is `{selected: [labels], note?, other?, text?, skipped?}`, from the evidence note and the binary's strings. Only fixture values rest on it (what shape does the answer have?).
- Test writer: `answer.other` holds the owner's own words, with `selected` empty (which field holds words that are none of the labels?).
- Test writer: The `source.ref` carries the seq of the snapshot where `sent_reply_id` first shows (19), never the saved snapshot's seq, and ends in `#<seq>` (which seq does the ref carry?).
- Test writer: The tests read `context_core.replay(context_core.read(run)).open_questions` and `.needs_why` in process (how does a test see "still open"?).
- Test writer: The saved test reads the saved snapshot first, then the sent one, and the skipped fixture holds a picked second card, so neither test passes on a reader that maps no answers (how can a negative scenario be red?).
- Test writer: A later snapshot that only repeats the sent answer writes no second answer (does "each change once" cover a repeat?).
- Test writer: The recommended label comes from the run's question, since the `lacks` rule compares with its `recommended`.
- Code writer: Several selected labels are joined with a comma and a space into the string choice (what if more than one label is picked?).
- Code writer: `answer.text` is treated like `answer.other` when no label is selected, and a sent line with neither writes no answer (where do text-only and empty answers go?).
- Code writer: The answer is matched only to a still-open question by first line, so a later snapshot of an answered question writes nothing.

### S5

- Test writer: The fault names the card by `<message id>/<key>` in a string field other than `state` and `part`, since a card is not a record and `about` cannot name it (how does the fault name the card?).
- Test writer: Standard error holds the card id or its first line (what does "lists the card" mean?).
- Test writer: An answered card has a sent, non-skipped answer with a pick or words. The fixture also holds its earlier unanswered snapshot, so "exactly one fault" shows it raises none (what counts as answered?).
- Test writer: The cursor `seq` is at least 23, the line of the card (what does "a seq past the line of the card" mean?).
- Test writer: The records before the fault come before it in log order (must the fault come after the earlier records?).
- Test writer: The test rewrites `seq.json` to 23, so S8's rule does not change what it sees (what should `seq.json` hold?).
- Test writer: The class `UnmatchedCardTest` subclasses `InboxReadBase` and borrows helpers from `AnswerTest`, so S4's tests do not run twice.
- Test writer: The run holds a question with a different first line, so "matches no question of the run" is tested against a run that has questions.
- Code writer: A card that matches a settled question is no fault in S5, and S11 owns it (what counts as matching?).
- Code writer: The fault holds a `card` key with `<message id>/<key>`, and standard error holds one line per fault (how is the card named and printed?).

### S6

- Test writer: The undone-reaction scenario is marked a guard, since S1's `settled()` already skips it (see Guard and early tests).
- Test writer: Each negative test adds a sent comment as a control and asserts exactly one comment record, none for the removed or unsent id (how is a negative scenario made red?).
- Test writer: One change of state gives one record, so the sent snapshot (seq 18) gives the comment, and the draft and the reply give none (which snapshot gives the comment?).
- Test writer: `of` is checked by substring: the commented message id for a comment, the review's `of` for a verdict, the attachment id and path for an attachment target, and the file with the lines 12 and 18 for a guide target (what goes in `of`?).
- Test writer: `source.ref` starts with `inbox:` and holds the annotation id, or the reply message id for a verdict, and the comment ends in `#<seq>` (what does the ref hold?).
- Test writer: Every positive test checks `by == owner` and the output line `<id> interaction <kind>`.
- Test writer: The removed fixture has `sent_reply_id` and `removed_at` together, and the unsent one has neither (what do the negative fixtures look like?).
- Test writer: No attachments on the agent message, so S7 cannot change the S6 counts.
- Code writer: `of` is `<attachment id>:<path>` for an attachment and `<file>:<line_start>-<line_end>` for a guide (what form does `of` take?).
- Code writer: An annotation is written once, on the first fresh sent line that is not removed. A final snapshot with `removed_at` writes none (when is an annotation written?).
- Code writer: A live-site annotation has no message, attachment or guide target and gives no record, since the spec lists three targets.
- Code writer: Verdicts come only from replies with author kind `person`.

### S7

- Test writer: The tests go in `maintainer/test_context_inbox.py`. The type file `artifact.yaml` is production code, so no stub was written (which file and which stub?).
- Test writer: An attachment is an item of the list `attachments` on the message record, with `path`, `named_path`, `name`, `kind`, `media_type`, `size`, `sent_at`, `sent_mtime`, `sent_sha256` and a made-up `id` (how does Plannotator hold attachments?).
- Test writer: `sha256` comes from `sent_sha256`, and `size` is an integer (which field feeds which?).
- Test writer: Author kind `person` gives `owner` and `agent` gives `agent` (what makes the author?).
- Test writer: A home path in `location` and `normalized` becomes `<home>/...` by the core, and a path outside home stands as written (does `location` keep the home path?).
- Test writer: A later snapshot of the same message writes no second artifact (does a later snapshot write a second artifact?).
- Test writer: The test creates the attached file under the scratch HOME with a known marker and checks that no string field holds it, so the reader never reads the content (how to show "no content"?).
- Test writer: The test reads `context_core.replay(context_core.read(run)[0])` in a subprocess and expects `pending`, then `merged` and no `pending` (how is the replayed state of the first record seen?).
- Test writer: `--size` needed an integer type, so `integer` was added to the core and to the option parsing of `context-record` (how does `--size` become a number?).
- Code writer: The source is `inbox:<message id>/<attachment id>#<seq>`, and a stem already named by the log or the read is skipped (how is one artifact kept across snapshots and reads?).
- Code writer: The state stamp uses a `chain` replay rule (map `artifact_states`) so that the first record's own state shows in the replay.

### S8

- Test writer: The tests go at the end of `maintainer/test_context_inbox.py` as `DeletedThreadTest`, `CutShortReadTest` and `BudgetTest` (which file and classes?).
- Test writer: The pair `deleted/before` and `deleted/after` replaces `messages.jsonl` and `seq.json`. `after` is the base file again, with `seq.json` 14. `deleted/new` holds two lines whose seqs reuse the deleted ones (what form does the fixture pair take?).
- Test writer: The log names `inbox:<GONE>#16` and the new reaction is `inbox:<NEW>#16`, so a reader that skips by seq alone fails (does the dedupe key on seq and id?).
- Test writer: In the size test the deleted lines outweigh the new ones while `seq.json` stays 20. In the floor test nothing is removed and only `seq.json` (14, below 17) signals the reset (how is each trigger isolated?).
- Test writer: A read cut short is simulated by putting back the cursor file of the read before. The S5 fault is not deduped today, so the test is red on a second fault (how is a read cut short simulated?).
- Test writer: With `--budget 0` the test asserts exit 0 and whole log lines, then a read with no budget gives each of six S6 interactions once.
- Code writer: A read from the start leaves the highest seq read in that pass as the cursor, since Plannotator's seqs restart lower after a deletion (what cursor does a read from the start leave?).
- Code writer: A line is named by the log when a record has the same type, the same kind or state, and the same `inbox:<id>#<seq>` source (what makes a line already named?).
- Code writer: A fault already recorded is not written again, so the read exits 0 (does a skipped duplicate fault give exit 1?).
- Code writer: The budget is wall-clock seconds from the start of `read()`, checked before each line, and the records already collected are written whole (how is the budget measured?).
- Code writer: A budget that cuts a read leaves the file sizes in the cursor file at the full size seen (do the sizes change when a budget cuts a read?).
- Code writer: A budget spent before the first line reads nothing, writes the cursor for zero lines and exits 0.

### S9

- Test writer: A run with no data folder and no linked thread writes nothing. The off note waits until a thread is linked (what does a read write before a thread is linked?).
- Test writer: No data folder means no `--data-dir`, no PLANNOTATOR_DATA_DIR and no `<home>/.plannotator`. A `--data-dir` naming a missing folder is a wrong call (exit 2) with no off note.
- Test writer: A PLANNOTATOR_DATA_DIR naming a missing folder counts as no data folder (off note, exit 0), since only an explicit `--data-dir` is a wrong call (is the env var a wrong call?).
- Code writer: The off note is written by `tool`, and the first inbox `off` record marks "once per run".
- Code writer: The run folder check comes before the data folder check, so a missing run exits 2 with or without a data folder.

### S10

- Test writer: The test runs Plannotator in its test sandbox with a scratch home and data folder, writes a message and a reaction, and reads them back. It is skipped when Plannotator is missing (how is a real Inbox read without touching the owner's?).
- Test writer: The test can fail when the reader is replaced by a `NotImplementedError` stub, so it is sensitive, but it is green at HEAD (can a test be red here?). The session ran S10 as a tests-only slice (see Stops).

### S11

- Test writer: The tests go in `maintainer/test_context_inbox.py` as class `LateAnswerTest` (which test file, since task 11.1 names a type file?).
- Test writer: The run settles a question with `context-record answer <q> --by owner --choice ...` (the chat answer), and a drop uses `context-record add status --state dropped --about <q>` (how does the run settle a question before the read?).
- Test writer: `of` holds Plannotator's question id `<message id>/<key>`, the same form as the `ref` of S3 and the fault of S5 (what form does the card take?).
- Test writer: The late-answer interaction is by `owner`, its source starts with `inbox:` and holds the card id, and its output line is `<id> interaction late-answer` (who writes it, with what source?).
- Test writer: The fixtures stand alone at seq 15 to 18 in the linked thread, and `seq.json` stays 20. The Done when test calls `setUp()` a second time for a fresh scratch run for the other-pick half.
- Test writer: A late card gets no status `sent`, since only a card matching an open question does (does a late card get a status?).
- Test writer: The fault holds the late answer id, card, pick and the settled answer in `why` and `about`, and `card` is an extra field as in S5 (how does a fault name the answers?).
- Test writer: `type_v` of `interaction` stays 1, since the change is additive.
- Code writer: A re-read from the start of a card already turned into a late answer writes nothing, since its source is in the log (a re-read of a late answer?).
- Code writer: The newest question record is used when several settled questions share a first line, and a second sent line for the same card gives one late answer (which question, how many answers?).

### S12

- Test writer: No stub is needed, since `context-print resume` exists, so every test is red on an assertion about the missing Inbox part (which stub?).
- Test writer: The interface is the prints block of change 1, since the interface sheet of this change has none, and this slice adds no option (where is the interface of the prints?).
- Test writer: The `seq` key of `inbox-cursor.json` holds the last seq, as the reader of S1 writes it (which key holds the last seq?).
- Test writer: A record of source kind `inbox` has a `source` string that starts with `inbox:`, so a chat answer (`chat:s-2`) after the newest event is not listed (what counts as source kind inbox?).
- Test writer: "After the run's newest event" means after the newest record of type `event`, of any kind, in log order. This differs from the existing "Last event" line, which skips some kinds (what is the newest event?).
- Test writer: The answer test needs a line that holds the ask, the picked label and the word `answer`, and the reaction test needs the label and the word `reaction` (how much does "lists" require?).
- Test writer: Some line holds the word `seq` and the number 41 as a whole word. The no-cursor test says `inbox was not read`, from the scenario's own words (how do tests check the seq and the note?).
- Test writer: The two negative checks also assert that the new Inbox answer is listed, so they are red and not guards (do they count as guards?).
- Code writer: An unreadable cursor file, or one with no integer `seq`, prints `Inbox seq: unknown`. A cursor with nothing after the newest event prints `- nothing after the last event`. An answer prints as `answer to <ask>: <choice, other or text>`, and any other record as `<type> <kind>: <reaction, text or note>` (what does the print show in these cases?).

## Bugs fixed and leads

### Bugs fixed

- S1: the new script used `main` as the name of its entry function, and the word `main` trips check 7 of the tree check. The suite showed 28 failures, all tests that run the tree check on the repo. The function is `run_cli` now.
- S8: a stale cursor after a deleted thread made the reader skip lines or write records twice. The cursor resets to 0 for a read from the start, and the sources of the log stop duplicates.
- S9: a read with no data folder at all exited 2, since the existence check ran on the resolved folder whatever its source. Only an explicit `--data-dir` is checked now.

### Leads

- The claims check cannot read a claim source of the form branch and path (claim c9). The session looked it up by hand, as in change 1.
- S1: the raw copy runs before the cursor is written, so a crash in between could copy a line twice. S8's recovery covers it.
- S2: after a format break the next read copies again the lines before the break that the inbox file lacks. The code de-duplicates by exact bytes. The dedupe reads the whole inbox file on each read, a small cost.
- S2 and S8: the spec does not say whether a format break in a line of an unlinked thread stops the read, whether the cursor after a read from the start holds the newest seq or the old one, or what a budget of 0 writes. No test pins them.
- S6: a comment removed in a later read, after its sent snapshot was recorded, is not retracted. The log is append-only, and the spec names no retraction.
- S6 and S7: the spec gives no form for `of` of each interaction kind, no `by` or `source` form of an artifact, and no field for the attachment's own `kind` (likely `subkind`). Tests check by substring or leave them out.
- S3 and S11: the tie rule (the open question wins a tie) and a question settled by a replace are in the design and the requirement, and no scenario covers them. They are untested.
- S11: the spec's wording of what the fault names differs from the interface sheet's. The tests accept the card, the settled answer or the late answer.
- S11: the settled answer is the newest answer record about the question, and a multi-choice joined with a comma is compared as a string to the late pick.
- S12: the spec fixes no layout or wording for the Inbox part, so the tests read lines by a word of each record. A print that splits the ask and the label over two lines would fail the answer test.
- S12: the spec does not say what resume shows for a run with no log, or for records of source kind `inbox` when the cursor file is missing. No test covers them.

## Disputed tests

One test was disputed, in S1, in workflow run 1. The session set the code aside in a tagged stash, and a fresh Opus test writer ruled from the spec alone.

- `maintainer/test_context_core.py` `S4TypesTest.test_the_ten_type_files_load` asserted an exact set of the ten core types. This change adds `interaction.yaml` (and S7 adds `artifact.yaml`), so the test failed by design. Ruling: the spec backs the code writer. The context-core requirement "The record types are data files" says only that the first release holds the ten types, and `docs/design/context-system.md` says each change brings its own type files. The correction commit `9a5265c` (Tests-For: S1) makes the test require the ten types and allow more. The session brought the stash back after it.

## Guard and early tests

A guard test passes before the code, and it keeps an old behaviour. Names are read as sentences.

- S1: none.
- S2: a field that the reader does not know is ignored.
- S3: none.
- S4: none.
- S5: none.
- S6: a reaction that was undone is not recorded.
- S7: none.
- S8: a smaller file writes no record that the log already has.
- S9: none (see the early tests below).
- S10: none.
- S11: none.
- S12: none.

Three tests of S9 passed before any S9 code, because the code of S1 already held the behaviour: `test_read_before_a_thread_is_linked_writes_nothing`, `test_data_dir_that_does_not_exist_exits_2` and `test_missing_run_folder_exits_2`. They are no guard tests, since their scenarios do not say that an old behaviour stays. Each has a break-check record from the test writer: a one-line break of the code turns it red on the assertion of its scenario. The session ruled them "delivered early by S1", kept them as written, and told the owner in the Inbox. The owner can object at the result gate. Two other S9 tests were red for the right reason (the off note).

## Failed checks

No test lock failed, and no check command failed before a commit.

- S1, close step, round 1: the full suite ran 2411 tests with 28 failures and 8 skipped (exit 1). Each failure ran the tree check on the real repo and failed on the word `main` (see Bugs fixed). Nothing was committed. The code writer renamed the function, and the repeat close ran 2411 tests OK.
- S8, close step, round 1: it returned before the full suite finished. The test lock passed, the result of the suite was not read, and nothing was committed. The repeat round ran 2458 tests OK and committed `56c1643`.
- S9, red check, rounds 1 and 2: three tests were green before any S9 code (see Guard and early tests). Both rounds failed the check, and the run stopped.
- S10, red check, rounds 1 and 2: no test can be red, since the reader of S1 to S9 already meets the scenario. Both rounds failed the check, and the run stopped.
- The suite after each close: S1 2411, S2 2418, S3 2423, S4 2431, S5 2435, S6 2444, S7 2452, S8 2458, S9 2463, S11 2469, S12 2476, all OK with 8 skipped. The full suite was not run for `be15867` itself, since it holds `tasks.md` alone. The close of S11 ran it with the S10 test in it.

## Stops

- Stop 1 (workflow run 1): the first code writer of S1 disputed one test (see Disputed tests). The session set the code aside in a tagged stash, a fresh Opus test writer ruled, the session committed the correction `9a5265c` and brought the stash back. Run 2 resumed at the S1 code writer.
- Stop 2 (workflow run 2): the red check of S9 failed twice, with three tests green before any S9 code. The session ruled them "delivered early by S1" (see Guard and early tests), and committed the S9 tests `a8825d1` itself. Run 3 resumed at the S9 code writer.
- Stop 3 (workflow run 3): the red check of S10 failed twice, since no test can be red. The session ran S10 by hand as a tests-only slice. It put `raise NotImplementedError` at the top of `read` for one run, and the real-Inbox test failed on its exit-code assertion. It restored the file with `git checkout`. It then committed the tests (`76da23a`, Tests-For: S10) and a closing commit (`be15867`) that holds `tasks.md` alone. The real-Inbox test runs Plannotator in its test sandbox with a scratch home and data folder, and the owner's Inbox was never touched. Run 4 ran S11 and S12 to the end.

## Fix round

The round after the first verify pass. Base: context-core (the branch is stacked on change 1).

Project rules: i2c.yaml repo.rules, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the tests commit and before the fix commit of the round

The first verify pass gave 11 findings and a list of leads. The test command (2476 tests), the check command, the test lock and the code review passed, each of the 55 scenarios had a test, and 36 of 36 tasks were done. The findings came from reading the code against the spec and from a probe of the verifier on scratch copies of the fixtures.

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| W1 (and docs 4). No question line reached the raw thread: a card's record has no `thread_id` | Test first | Fixed in `46c7b80`: a question line takes the thread of its message. New sentence and scenario "A card and its answer are copied raw" |
| W2. A reaction named the thread, not the message, in `of` | Test first | Fixed in `46c7b80`: `of` holds the id of the message that holds the `ack`. New scenario "A reaction on a reply names the reply". The test `DeletedThreadTest.test_smaller_file_is_read_from_the_start` now expects the reply, as the new scenario says |
| W3. A later line of a card answered in the Inbox wrote a false `late-answer` | Test first | Fixed in `46c7b80`: a card whose answer the reader wrote from the Inbox is no late answer. New sentence and scenario "A new line of a card answered in the Inbox is no late answer" |
| W4. A verdict was written again for a later line of the same reply, and a reply with two verdicts gave one | Test first | Fixed in `46c7b80`: one verdict per target. New requirement "A verdict is written once for each target" with two scenarios |
| W5. The fault of an unmatched card was written again on each new line of the card | Test first | Fixed in `46c7b80`: one fault per card. New scenario "A new line of an unmatched card gives no second fault" |
| W7. A read with no data folder printed no `cursor` line | Test first | Fixed in `46c7b80`: the off path prints `cursor <seq>` after the off line. New scenario "A read with no data folder prints its cursor line" |
| 5, W6 and docs 1, 2. The field type `integer` in the core and its option in `context-record add`, which no line asked for; three sentences said a new type needs no code | Owner, then Fix | The owner kept it. New delta specs `specs/context-log/spec.md` ("A field of a type file may be a whole number") and `specs/context-record/spec.md` ("add writes a whole-number option as a number"), each with guard tests and break checks. `design.md` now says that `artifact` brings `integer`, and `docs/design/context-system.md` (lines 331 and 811) is corrected in `46c7b80` |
| Docs 3. `proposal.md` named only `context-print.py` as changed and said no existing file changes | Fix | Fixed in `b345d8a`: Impact names the changed files of change 1 and the claim update in change 1's ledger |
| Suggestion. The attachment's own kind was not recorded, although the requirement names it | Test first | Fixed in `46c7b80`: it goes into `subkind`. New scenario "The kind of an attachment is kept" |
| Suggestion. The usage line of the reader left out `--budget` | Fix | Fixed in `46c7b80` |
| Lead. About a dozen overlapping dedupe sets in `read()`, where W3 to W5 came from | Owner, then Fix | The owner chose a fix. Fixed in `46c7b80`: one key per Plannotator record and target (type, kind or state, source without its `#seq`, target), seeded from the sources of the log. The design's interface sheet names it |
| Lead. The project root was the parent of `--git-common-dir`, so a checkout with its git folder elsewhere found the wrong root | Owner, then Test first | The owner chose a fix. The project is found as the run folder is found (RUN.md). New sentence and scenarios "A linked worktree finds the project of its primary checkout" (a guard) and "A checkout with its git folder elsewhere finds its own root". Fixed in `46c7b80` |
| Lead. The dead variable `spent` | Owner, then Fix | The owner chose a fix. Removed in `46c7b80` |
| Lead. A malformed line was skipped with no message | Owner, then Test first | The owner chose a fix, with a spec change. New requirement "A malformed line that is not the last line is a fault" with three scenarios (the torn last line is a guard). Fixed in `46c7b80`: one `status` fault with `part` `inbox` names the file and the sha256 of the line, the line is skipped, the read goes on and exits 1 |

### Questions to the owner

Two, in one Inbox message (the second sent again with a corrected Recommended line):

- "Keep the new `integer` field kind?" Answer: "Keep it: add it to this change's delta spec and correct the three sentences" (the recommendation).
- "Which leads should the fix round also fix?" Answer: the one dedupe in `read()`, the project root as RUN.md finds it, the dead variable `spent`, and the fault for a malformed line that is not the last line. The `card` field of `status.yaml` was not chosen, and stays a lead.

### Commits

- `b345d8a` test(context): cover the findings of the first verify of the reader (Tests-For: verify). It carries the spec edits: the context-inbox spec, the new delta specs of context-log and context-record, `design.md` and `proposal.md`.
- `46c7b80` fix(context): close the findings of the first verify of the reader

### Checks

- Red check by hand: the four context modules ran 289 tests with 15 failures, each on an assertion and none on an error. The 15 are the 14 new tests and the changed reaction test. The 6 guard tests passed, and each but the torn-line guard has a break check (a torn last line has no fault path to break before the fix).
- Test lock against `b345d8a`: no test file or fixture differs.
- Full suite after the code: 2496 tests OK, 8 skipped (exit 0).
- Check command before each commit: 19 checks, 0 failed.

### Leads

- The fault and late-answer `status` carries a field `card` that `status.yaml` does not list, so `context-record add status --card` exits 2 (the owner left it).
- The `core.worktree` branch of the project rule has no test: it needs a linked worktree of a submodule.
- The spec does not say which bytes the sha256 of a malformed line covers; the test accepts the line with or without its line break.
- Only `messages.jsonl` holds a malformed-line test; `questions.jsonl` and `annotations.jsonl` take the same path.
- The build report's leads still stand: the tie rule (an open question wins) and a question settled by a replace have no test.

## Fix round

The round after the second verify pass. Base: context-core (the branch is stacked on change 1).

Project rules: i2c.yaml repo.rules, AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the tests commit and before the fix commit of the round

The second verify pass closed the 11 findings of the first. The test command (2496 tests), the check command, the test lock and the code review passed, and each of the 72 scenarios had a test. Three findings of the docs check and one of the OpenSpec comparison stayed open. One fix round runs per verify pass, so the owner answered three questions, and this round is the one their answers start.

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| W1. In one read, a second card with the same first line lost its sent answer, with no late answer and no fault | Owner, then Test first | The owner chose a fix. New scenario "Two cards of one first line answered before one read". Fixed in `785eae8`: a card's sent answer settles its question for the rest of the read, and a later card of that read is a late answer, compared with the answer just queued. The special answer key is gone, so `dedupe_key` is the one dedupe |
| Docs 1. Four sentences said a format break writes nothing, or left the raw copy out of what the reader writes | Fix | `proposal.md` and `design.md` fixed in `bc7da21`; `docs/design/context-system.md` (Reads and writes) fixed in `785eae8` |
| Docs 2. Step 4 of The reader in `docs/design/context-system.md` still described a snapshot comparison | Fix | Fixed in `785eae8`: it describes the one dedupe key, and the "It hides" sentences of the doc and of `design.md` name the dedupe key |
| Docs 3. The Docs section of `design.md` said that no doc changes | Fix | Fixed in `bc7da21`: `### Changed` names `docs/design/context-system.md` |
| Lead. The resume print showed a `status` from the Inbox as `status status` | Owner, then Test first | The owner chose a fix. The requirement names the state, with the new scenario "A status from the Inbox shows its state". Fixed in `785eae8`: `- status sent`, and `- status fault: <why>` |
| Lead. Two format-break scenarios said "nothing is written", though the raw line is still copied | Owner, then Fix | The owner chose a fix. Fixed in `bc7da21`: "no record is written" |
| Lead. The proposal's command line left out `--budget` | Owner, then Fix | The owner chose a fix. Fixed in `bc7da21` |
| Lead. With `--budget`, the stop ended the loop of one project only, so the cursor could move past unread lines when two projects name one root | Owner, then Test first | The owner chose a fix. New scenario "A budget stops the read across every project of the root" and the design's Budget bullet. Fixed in `785eae8`: the lines of every project of the root are read in one `seq` order |
| Suggestion. `docs/design/context-system.md:638` said "since the session's last event" | Fix | Fixed in `785eae8`: the run's newest event |

### Questions to the owner

Three, in one Inbox message:

- "Fix the 4 findings in a second fix round?" Answer: "Yes: a second fix round, test first for W1, then Verify 3" (the recommendation).
- "Which leads should round 2 also fix?" Answer: all four: the state in the resume print, the "no record is written" wording, `--budget` in the proposal, and the budget across every project of the root.
- "Scope of Verify 3?" Answer: "Scoped to the commits of round 2" (the recommendation).

### Commits

- `bc7da21` test(context): cover the findings of the second verify of the reader (Tests-For: verify). It carries the spec edits: the context-inbox and context-print specs, `design.md` and `proposal.md`.
- `785eae8` fix(context): close the findings of the second verify of the reader

### Checks

- Red check by hand: the four context modules ran 294 tests with 4 failures, each on an assertion and none on an error, all of them new tests. The guard test (two cards over two reads) passed; it guards behaviour that the tests of S11 cover already, so it has no break check of its own.
- The budget test drives the budget through a stand-in clock in the reader's own file, so it does not depend on the speed of the machine.
- Test lock against `bc7da21`: no test file or fixture differs.
- Full suite after the code: 2501 tests OK, 8 skipped (exit 0).
- Check command before each commit: 19 checks, 0 failed.

### Leads

- The leads of the first fix round still stand: the `card` field of `status.yaml`, the `core.worktree` branch with no test, the bytes of the sha256 of a malformed line, a malformed-line test only for `messages.jsonl`, and no test of the tie rule or of a question settled by a replace.
- A malformed line yields a fault in the run whatever thread it stands in, and after the budget is spent; the requirement is unconditional.

### Answers

- Answer: past | 2c5b2da100e11b071b701fea9f3a6bbdf6a2dbc3 | keep | title of 73 characters, two over the limit | 2026-12-13T18:45Z
