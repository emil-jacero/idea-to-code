# Build report: context-capture

Base: main

Project rules: i2c.yaml repo.rules, AGENTS.md ## Text rules

The commit rule of the run: title only, 71 characters or fewer, always with a scope, counted in a call of its own before each commit.

Check command: `python3 -I -B maintainer/check_tree.py`, passed before each commit

## Slices and commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1: A message becomes a proposal and a card | `40f8058` test(context): cover the capture hooks, the proposer and the batch card | `7779d1a` feat(context): turn a typed prompt into a proposal and a batch card |
| S2: The key sets what a proposal does | `ba3dd16` test(context): cover the capture.proposals key, direct and off modes | `6a54a97` feat(context): let the capture key set what a proposal does |
| S3: The proposer sorts, and stops cleanly | `a52c2ef` test(context): cover the proposer sorting and its clean stops | `d784732` feat(context): give the proposer the open questions and clean stops |
| S4: The transcript net | `536f2e7` test(context): cover the transcript net of the proposer | `e0b1573` feat(context): propose the unrecorded choices of a transcript stretch |
| S5: The hook events | `dc327c2` test(context): cover the hook events of prompt, stop, compact and end | `f82e1d7` feat(context): run the reader and the stamp from the hook events |
| S6: The confirm and the whole batch | `2364821` test(context): cover the confirm, the batch choices, key and chat form | `4a42faa` feat(context): finish the batch cards and check the confirm record |
| S7: The owner's word on a batch card becomes a confirm | `013af52` test(context): cover the confirm from a batch card pick and own words | `b2bf699` feat(context): turn an answered batch card into a confirm record |

S2 has one more commit, the correction tests `5e8e229` test(context): take the capture key check tests out of the config tests (Tests-For: S2). See Stops.

The order of the build was S1 to S7. The plan has 7 slices, and the build added no fix slice. All 23 of 23 tasks are done. The plan had 25 tasks. The plan fix took 2 of them out (see Stops).

The plan commits are `9c83d48` docs(context): plan the capture hooks and the proposer, `355e9ed` docs(context): record the plan gate of the capture hooks and `549668c` docs(context): add the reference to the docs of the capture hooks. The last one puts `skills/context/REFERENCE.md` in the Docs section. They were rebased with `git rebase --onto` onto `322676e`. The plan fix is `8d633f4` docs(context): move the capture key check to the reconcile change, on this branch, with `d30a948` docs(context): take the capture key check into the reconcile change on the branch `context-reconcile` (change 6).

Docs commit: `3f3de23` docs(context): describe the capture hooks, the proposer and the batch. It changes three files:

- `skills/context/REFERENCE.md`: fourteen types with `proposal` and `confirm`, the batch print and the resume line, the batch card row of the reader, new sections for `context-propose`, `context-capture` and the key, the environment variables, and the list "Not built yet".
- `docs/reference/optional-parts.md`: a new section "Context capture".
- `README.md`: the hooks are the compaction hooks plus the capture hooks, and the switch `compaction_hooks` does not turn the capture hooks off.

The docs writer left `skills/setup/CONFIG.md` and `docs/reference/setup.md` as they are. Their sentence on the compaction hooks stays true.

Suite after the docs commit: 2792 tests OK, 8 skipped (exit 0).

The change is stacked on change 3. Its branch sits on `322676e` chore(context): record the result gate of the artifact extractor, the last commit of context-artifacts. Origin/main is 7 commits ahead. The build did not merge or rebase onto it. The rebase waits for the reconcile pass after the Ship release.

Before the first slice, `claims check` listed claim c9. The session looked it up again, and the mark stayed true, so the first tests commit (`40f8058`) carries the ledger `openspec/changes/context-core/questions.yaml` and its `.sha256`. The baseline suite before the first writer was 2670 tests OK, 8 skipped.

## How the session ran the build

Each slice went through these steps:

- the test writer (Opus, size large);
- the red check and the tests commit (Opus);
- the code writer (Sonnet, size medium);
- the close, which the session ran itself.

The workflow ran one slice up to the code writer. The session ran the close: the test lock, then the full suite in the background with a log in the session's scratch folder, then the box ticks with a helper script, the CLI check, the tree check and the code commit. The docs writer was Sonnet. Every brief said: a stub model only (CONTEXT_MODEL) and never `claude -p`; the repo's `.claude-plugin/hooks.json` is a file under test and is never installed; no test reads the owner's real Inbox, transcripts or settings.

The session ran the build as 8 workflow runs.

- Runs 1 to 4 ran S1 to S4, one slice each, up to the code writer. S2 stopped at its close (see Stops). Run 3, for S3, ran twice: the first time it stopped on an empty hand-back, and the session resumed it from its cache (see Failed checks).
- Run 5 ran S5 up to its code writer, and run 6 was a repeat code round of S5 (see Bugs fixed).
- Runs 7 and 8 ran S6 and S7. S6 had two test writers, since its first red check failed (see Guard and early tests).

The session committed the closes of all seven slices itself, and the correction tests `5e8e229`. The `started` event of the resume after the plan fix was written late, after S7, with a note that says so.

## Assumptions of the writers

Each line gives the assumption, then the question that it answered. Where the writer gave no question, the question is phrased here.

### S1

- Test writer: The model gives one JSON object, `{"candidates": [...]}` with the fields `type`, `summary`, `quote`, `tags` and `general`, and `{"candidates": []}` for none. The docstring of the stub model gives the form (what reply does the stub print?).
- Test writer: The stub's quote equals the whole owner message, so a test passes whether the code takes the model's quote or the message text (where does a proposal's quote come from?).
- Test writer: One card is one `:::question` block in the Inbox form, as the `cards` print writes it. The first line is the line after `:::question`, and the background is the rest of the block (what does one card look like?).
- Test writer: A hook source holds the kind `hook`, the session id and `propose` or `UserPromptSubmit`. The tests fix no separator and no order (what is the ref of the hook source?).
- Test writer: The run lies at `<home>/.i2c/runs/<project>/<run>`, with HOME set to a scratch home. It holds a `started` event of step build whose `session` is the session id of the input (where does the hook find the run?).
- Test writer: The hook stdin fixtures are made up from the field names of the prototype README and the interface sheet, since the prototype folder holds no recorded JSON (what are the stdin fixtures recorded from?).
- Test writer: The config test fixes the hook command as exactly three words: `python3`, the path of `context-capture.py` under the plugin root, and the event. Timeouts belong to S5 (does the test fix the path of the hook script?).
- Test writer: The old test of the compaction hooks now counts only the hooks of `hooks/compaction.py` in PreCompact, since the capture `compact` hook is a second PreCompact hook. Without it the code writer, who never touches a test, could not make S1 green (how does the old test survive S1?).
- Test writer: Each of the three shell-character tests first asserts that the stub model was called, so a hook that does nothing fails them (what makes a shell-character test fail on a hook that runs nothing?).
- Test writer: The test of `context-record add proposal` checks that the id is printed and that type, summary and quote are as given, and not `by` (does the source scenario check `by`?).
- Code writer: The hook timeouts are set in `.claude-plugin/hooks.json` now, with the values of task 5.4, since each entry needs one. Task 5.4 only re-checks them.
- Code writer: A model quote that is not a piece of the owner's text is replaced by the whole text. A candidate with an unknown type becomes `unsure`, and one with no summary is skipped (what happens to a bad candidate?).
- Code writer: The run of a session is found by the git lines of RUN.md run in the hook's `cwd`.
- Code writer: `batch` skips the six choices, the key and the chat form (S6 work). It filters by phase and refuses a home path.

### S2

- Test writer: S2 adds no new interface, so no stub was needed. Every red test fails on an assertion about missing behaviour, not on a build error.
- Test writer: `off` is written unquoted in i2c.yaml, and the check script's loader reads it as boolean false, so the code counts false as the value `off` (how is `off` written?).
- Test writer: The workspace file in the proposer tests is the i2c.yaml with a `workspace` block in the folder that holds the scratch git repo, as `context-print autonomy` reads it with no `--repo`.
- Test writer: Three reply files were added to the stub model: `one-want.json`, `one-unsure.json` and `want-and-unsure.json`.
- Test writer: The current config version is 3, the version of the fixture `valid`, and a test checks that no `news:` line is printed. The version is not read from the code. This test was removed with the key check (see Stops).
- Test writer: Three tests are guards (see Guard and early tests). The extra red test "beside a want only the unsure candidate waits" covers the unsure rule in a way that fails before the code.
- Test writer: One test checks that CONFIG.md names the key in a code span. It was removed with the key check (see Stops).
- Code writer: The key reader is a new file, `skills/context/context_key.py`, since `test_context_core` forbids the core from naming a type file.
- Code writer: The repo checkout is the nearest folder at or above the cwd that holds `.git`. A worktree finds its primary checkout through the `.git` file. The workspace file is read from the folder above the primary checkout, only when it holds the block `workspace`.
- Code writer: In direct mode a decision gets `ask` from the summary, `choice.label` from the summary, `pick` from the summary and `reason` from the quote. A claim gets `claim` from the summary, `mark` open and `source` from the quote. A want, like and correction get `text` from the summary and the quote (which fields satisfy the type files?).
- Code writer: An invalid or missing key value falls back to `confirm`.

### S3

- Test writer: The S3 tests are appended to `maintainer/test_context_propose.py`, as task 3.1 names, on top of the helpers of S2.
- Test writer: One open question goes in the run, with `context-record add question` (ask "Which file holds the tally?", two choices).
- Test writer: No claude command is made by removing CONTEXT_MODEL and setting PATH to one empty scratch folder.
- Test writer: "Cause on standard error" is read as standard error that is not empty and holds no Python traceback. A traceback exits 1 too, but it is a crash and not the clean exit of the spec.
- Test writer: The failing stub prints a good reply, so a proposer that ignores the exit code would write a record, and the "log unchanged" check catches that.
- Test writer: Both model-failure assertions sit in one test, since a test that checked only "exit 1 and log unchanged" would pass by accident on the old crash.
- Test writer: The "No run folder" test also asserts that the missing folder is not created.
- Test writer: The status record is checked by its part `proposer`, its state `off` and its count only. The spec does not say who writes it.
- Code writer: A candidate that answers an open question is left out by the model, and the code also drops a candidate with `answers_open_question` true.
- Code writer: The run folder and the text are checked before the key, so a wrong call exits 2 even with the key off (which check comes first?).
- Code writer: The `off` status is written by tool, with a why text.
- Code writer: A model command that cannot run for another reason, such as bad quoting in CONTEXT_MODEL, also exits 1.

### S4

- Test writer: The net finds the transcripts as `context-artifacts transcript` does: `<CLAUDE_CONFIG_DIR, else home .claude>/projects/<checkout path with each non-alphanumeric character as a hyphen>/<session>.jsonl`, with sub-agents at `<session>/subagents/agent-<id>.jsonl`. The tests use a scratch home with CLAUDE_ variables removed.
- Test writer: The reply form of the net is the S1 form with an `ask` field and no `type`, since every choice is a decision. The docstring of the stub `model-passes` holds it.
- Test writer: A choice is the same in two passes when its ask is the same after the drop rule's normalization. The fixtures use the same candidate in both passes, so any sound identity rule works.
- Test writer: The net uses a run folder of its own, `net-run`, where the two `started` events agree on log order and on `at`, so "newest" is not in question.
- Test writer: Every pass gets the whole stretch, the rules and the sub-agent text, so the tests check every stub call.
- Test writer: When the only candidate is dropped, nothing is written and standard output is empty (exit 0).
- Test writer: A proposal's quote equals a verbatim sentence of an assistant line.
- Test writer: One test goes past the scenario text but stays inside the requirement: an explicit `--since` earlier than the phase start lets the earlier text reach the model.
- Code writer: The proposal has no `ask` field, so the choice's ask goes in the proposal's optional `body` string. The duplicate check uses that ask, else the summary.
- Code writer: A candidate whose quote is not a piece of the stretch text is dropped. This differs from `message`, which falls back to the whole text.
- Code writer: The passes differ only by the line "pass n of N" in the prompt. The stretch goes to the model on standard input.
- Code writer: A choice listed in several passes is written once, by normalized ask, and also against earlier candidates of the same call.
- Code writer: The key is checked after the transcript and the rules, so a wrong call still exits 2. With `off`, the model is not called. With no model command, the `off` status is written as in `message`.
- Code writer: The proposal source is `transcript:<session id>`, with no line number, since the model's candidates do not name lines.
- Code writer: An unreadable rules file, or `--passes` below 1, exits 2.

### S5

- Test writer: The run of the session is the run whose newest event names the session id, so the tests link LINKED with a `thread` event that has `--session`.
- Test writer: The Stop, PreCompact and SessionEnd stdin fixtures hold the fields that the hooks prototype names, and the tests set `cwd` and `transcript_path` at run time.
- Test writer: An Inbox wake is the first line "Plannotator Inbox: <subject> (<reply id>)", then the owner's words, then a line "[thread <thread id>]". There is no instruction line, since its exact text is not known.
- Test writer: The ref part of a wake proposal's source holds the reply id. The tests do not assert its kind.
- Test writer: The prompt output is one JSON object with `hookSpecificOutput`, the event name `UserPromptSubmit` and a one-line `additionalContext`. "Names what was recorded" is checked as each record's id or type word in the line. "Names the format break" is checked as the words "format break". "Names the card" is checked as the card id or its first line.
- Test writer: The compact line must match `context-print(.py)? resume`.
- Test writer: The budget test uses 30 new agent messages of LINKED (seq 21 to 50), each naming a path, so the reader starts one extractor subprocess per message. The hook must finish in under 2.0 s of wall time, Python start-up included, and the reader must have run but must not have read all 30.
- Test writer: "Writes nothing" for unreadable input is read as no change to the log and empty standard output.
- Test writer: Four tests also run the same event on a good input afterwards and assert that it wrote to the log, so a hook that does nothing cannot pass.
- Test writer: The stamp test writes the pending mention with `context-artifacts scan --no-stamp`, and a stub `gh` in mode merged for `acme/tools#42`. It expects exactly one later artifact record of that place.
- Code writer: The prompt line names each written record as "<id> <type>", plus the first stderr lines of a reader run that exits 1, joined into one line.
- Code writer: The budgets are: prompt 1 s, stop 8 s, compact 8 s, end 1.5 s, with 0.3 s held back from the reader's `--budget` for its start.
- Code writer: The prompt event does not scan an Inbox wake, since the reader already records the reply message. The reader still runs.
- Code writer: The source of a wake proposal is `hook:propose/<message id>`, and the session id when the first line holds no id.
- Code writer: The hook drops the first line of a wake and a trailing "[thread ...]" line.
- Code writer: A fault record is a status record with part `capture` and state `fault`, by tool, source `tool:context-capture`, written when the proposer exits non-zero or cannot run.
- Code writer: The stamp after the proposer gets a fresh stop-sized budget, and is skipped when that budget is spent.

### S6

- Test writer: The scenario "A confirm that keeps a proposal is accepted" uses the spec form `--keep true --output rule`. Before S6, `context-record add` read a boolean option as a flag with no value, so `true` exited 2. The code writer must let a boolean option take a following `true` word. The other confirm scenarios use `--body-file -` with `{"keep": true}`, so they hold whatever option form is chosen.
- Test writer: The six choices are the spec's own words, in lower case and in its order: keep as it is; keep, and make it a rule; keep, and make it a check; keep, and make it a decision record; keep, and make it a glossary term; drop. In the Inbox form each is `- [ ] <choice>`, and in the chat form `<letter>. <choice>` from a.
- Test writer: The expected card files lock the layout of the `cards` print: first line, blank line, the quote as background, blank line, the choices, `:::` in the Inbox form, and cards apart by one blank line.
- Test writer: "Each card is lettered" means that the choices of each card are lettered a. to f.
- Test writer: The resume print has no given line form for a waiting proposal. The test asks for one line that holds the type word and the summary, and for no line that holds a confirmed proposal's summary.
- Test writer: "Prints nothing" also means no key line on standard error.
- Test writer: The fixture `home-in-quote.jsonl.in` holds the token `{home}`, which the test replaces with the print's home folder, since the core rewrites home paths at each write.
- Test writer: Some tests come from requirement text beyond the named scenarios: a confirm that names no record is refused, `--phase idea` and the default phase each pick only their own proposal, and the chat form also refuses a home path.
- Test writer: The first red check failed, since 17 new tests passed before any S6 code and had no break-check record. The repeat test writer gave each a break check (see Guard and early tests).
- Code writer: A new key of the type files, `about_required`, makes a record of that type name at least one record. It is set on `confirm`.
- Code writer: `context-record add` takes a boolean option with a following `true` or `false` word, and still takes a flag with no value. This changes code of change 1 (see Leads).
- Code writer: The key is the first 16 hex characters of sha256 over the waiting proposal ids joined by newline, the method of the `cards` print.
- Code writer: The resume line form is a section "Proposals that wait:" with lines "- <type>: <summary>", placed before Decisions.

### S7

- Test writer: The tests reach the behaviour through `python3 skills/context/context-inbox.py read` as a subprocess, with the existing InboxReadBase and FixRoundBase setup. The reader already exists, so the tests need no stub. Each test is red because the behaviour is missing (no confirm; the old reader writes an unmatched-card fault and exits 1).
- Test writer: A fixture card's first line is exactly "Keep this as a <type>: <summary>?", with the template word for word, so an unsure proposal gives "Keep this as a unsure: ...?". The choices are the six labels in order, and the body is the batch print form.
- Test writer: A batch card holds a pick in `answer.selected`, a note in `answer.note` and own words in `answer.other`, as the other cards of the fixtures do.
- Test writer: The run's proposals are made with `context-record add proposal --by model`.
- Test writer: "The proposal no longer waits" is read from the `waiting` list of `context_core.replay`.
- Test writer: A confirm's source is `inbox:<message id>/<key>#<seq>`, the form that REFERENCE.md gives for every record of a card. Only one test checks it, and only the prefix `inbox:<card id>#`.
- Test writer: The read prints one line per confirm written, the id first and then `confirm`.
- Test writer: Own words that name no type give `keep` true, the words as why and no `type` key. This has a test of its own, from the requirement sentence.
- Test writer: "Keep as it is" is tested with no note and no `why`. On a drop card only `keep` false is asserted. For own words no `output` is asserted.
- Test writer: The outputs decision record and glossary term are checked only in the Done when test, from the requirement text.
- Code writer: A batch match happens only when no open question matches the first line, so a question match wins on a clash.
- Code writer: A card for a proposal that no longer waits writes no confirm and no fault.
- Code writer: A pick outside the six labels is treated as own words.
- Code writer: Own words name a type only when exactly one of the five types appears as a whole word. Several give no type.
- Code writer: Own words win as why over any note. A pick with a note gives the note as why, and a pick with no note gives no why.

## Bugs fixed and leads

### Bugs fixed

- S5: the first code writer's report listed a bug of its own making: the call of `context-propose message` inside the event `propose` had lost the 120 s time limit of S1's code. The session stopped the full suite that it had started, and ran one repeat code round (run 6). A fresh Sonnet code writer restored the limit as `PROPOSER_LIMIT = 120`, with the capture fault record on expiry and exit 0. Then the suite ran 2754 tests OK and `f82e1d7` was committed.
- S6: `context-record add confirm --about <proposal> --keep true --output rule` exited 2 (unexpected argument). The option parser of `context-record` took no value for a boolean field. It takes a following `true` or `false` word now.
- S6: `context-record add confirm --body-file -` with `{"keep": true}` and no `--about` exited 0. The core's check of a record against its type had no rule for a required `about`. The key `about_required` of the type file adds it.

### Leads

- Change 1 is verified and approved, and S6 changed code of change 1 in two places. `context-record` takes a boolean option with a following `true` or `false` word. The core checks a new key of the type files, `about_required`, which is set on `confirm`. Both add to the old behaviour and break no test, but the owner may want to see them.
- S5: no test covers the expiry path of the 120 s limit of the proposer call.
- S1: the main spec of harness-support says in its scenario "The hooks of the two texts are in the config" that PreCompact holds one hook. With the capture `compact` hook it holds two, and the change has no delta that rewords the scenario. The old test was changed to count only the hooks of the two texts.
- S1: the type file of `proposal` lists `body` (the proposed body) as an object, and the type-file format has no object field type. Task 1.2 chose a string. The S4 net puts the choice's ask there.
- S1: the spec does not say whether a closing period of a summary is removed before the `?` of the first line, or how many tag nouns "a few" is.
- S1: the spec does not fix the event word and the ref form of the hook source, or the form of the batch card (the tests assume the `:::question` block).
- S2: the spec does not say which fields a direct record gets, whether it carries the call's source, or what output line an unsure proposal gets in `direct` mode. The tests check only the type, `by` model, that no proposal exists and the output line.
- S2: the tests cannot tell "the proposer is not called" from "the proposer is called and prints off" when proposals are off, since both run no model and write nothing.
- S2: the spec does not say whether `context-capture` reads the workspace file before it skips propose. The hook test uses the repo file only.
- S3: a CONTEXT_MODEL that names a command that does not exist raises ModelOff. The spec does not say whether that is "no model command" (status `off`, exit 0) or "a model command that fails" (exit 1). Not tested.
- S3: the spec does not say whether text of only spaces counts as empty standard input, or which fault comes first when two meet.
- S4: the spec does not say what source a net proposal carries, how a decision record is built from a net candidate in `direct` mode, what makes two candidates the same choice, or whether "newest" means last in the log or latest `at`. The code writes `transcript:<session id>` and keeps the union by normalized ask.
- S4: the spec does not say whether the owner's own lines reach the model, or whether harness lines are filtered as in `context-artifacts`.
- S4: `transcript` under `direct` or `off`, and with no model command or a bad reply, has no test.
- S5: an Inbox reply goes to the proposer with the owner's words only, but the spec does not say which lines of the wake the hook strips. The code drops the first line and the thread line, and keeps the instruction and Attached lines.
- S5: the spec does not give the form of the prompt line, the compact line, the fault record's why and ref, or the point from which the 2 second budget is measured.
- S6: the spec does not give the exact case and line form of the six choices, the key's content beyond "the same waiting proposals give the same key", the line form of the resume print, or whether `--keep false` must work.
- S7: the spec does not say how own words "name" a type ("this is a like", "not a like, a want", "I like it"), what `output` a confirm from own words gets, whether a batch card writes a `status` `sent`, or what a late second answer on a card does.
- S7: the spec does not say whether a proposal that a confirm already names still matches a card, or what happens when two proposals give the same first line.
- Docs: a `--source` that is not `<kind>:<ref>` makes `context-propose` end with an uncaught `Refused` (a traceback and exit 1).
- Docs: the field `may_repeat` of `proposal` and the status `drafted` on `confirm` are written by nothing in this change. Change 5 writes them.
- Docs: the `compact` event prints a line that holds the machine path of `context-print.py`, as the compaction hook does.
- The removed key check (the tests of `maintainer/test_check_config.py` and the code of `check_config.py`, `CONFIG.md`, `examples/i2c.yaml` and `optional-parts.md`) is kept for change 6 (see Stops).

## Disputed tests

No test was disputed in this build.

## Guard and early tests

A guard test passes before the code, and it keeps an old behaviour. Names are read as sentences.

- S1: the compaction hooks stay registered.
- S2: the key is absent (this test left with the key check). One unsure proposal is written and waits, in direct mode. No other record is written, in direct mode. A confirm writes a proposal.
- S3: an answer to an open question writes no record and exits 0. An unsure candidate is written with the type unsure. A reply that is not JSON exits 1 and leaves the log unchanged.
- S4: none.
- S5: the entries of prompt, stop, compact and end hold the timeouts 5, 10, 10 and 2. It passed before the code, because S1 had already written the timeouts into `.claude-plugin/hooks.json`.
- S6: none were marked as guards. The first red check failed, since 17 new tests passed before any S6 code, with no break-check record. The repeat test writer added a break check to each test that S1's code already delivered: a one-line break of the code it covers turned it red on its scenario's assertion, and the file was restored. The second red check passed and committed `2364821` with 15 tests marked delivered early (14 tests were red), each standing on S1 code:
  - a proposal of type story exits 1 and leaves the log unchanged (the type file of `proposal`);
  - a proposal that no confirm names fails the check and is named, and once a confirm names it the check exits 0 (the settled check of `context-propose`);
  - a confirm that names a question exits 1 and leaves the log unchanged (the type file of `confirm`);
  - a status drafted that names a confirm is appended (the type file of `status`);
  - the batch print is empty after a direct proposal (the proposal filter of `context-print batch`);
  - the output holds no card for the confirmed proposal (the confirmed-proposal filter);
  - phase build gives the card of the build proposal only, phase idea gives the card of the idea proposal only, and the default phase is the step of the newest started event (the phase filter);
  - the card holds no record id (the card layout of `batch`);
  - every proposal confirmed gives empty output and exit 0, and direct mode records and no proposal give empty output (the empty output of `batch`);
  - the exit code is 1 and the output is empty, and a record that holds a home path makes it exit 1 (the home-path refusal of `batch`).
- S7: none.

## Failed checks

No test lock failed, and no check command failed before a commit.

- S2, close, round 1: the code writer's code passed the slice's tests, but the full suite at the close ran 2714 tests with 3 failures and 8 skipped (exit 1). The three tests are in `maintainer/test_setup_version.py`. Nothing was committed (see Stops).
- S3, run 1: the workflow stopped with "test writer handed back", but the hand-back field held only the text `""`, not a hand-back. The session changed the build script to treat a hand-back of only quotes and spaces as none, and resumed the run from its cache. The red check and the code writer then ran.
- S5, close, round 1: the session stopped the full suite that it had started, because of the code writer's own bug (see Bugs fixed). It left no result. The suite after the repeat code round ran 2754 tests OK.
- S6, red check, round 1: the red check failed for the 17 new tests that passed with no break-check record (see Guard and early tests). The repeat test writer fixed it, and the second red check passed.
- The suite after each close: S1 2689, S2 2705, S3 2715, S4 2733, S5 2754, S6 2783, S7 2792, all OK with 8 skipped. The baseline before S1 was 2670. The S2 run before the correction had 2714 tests and 3 failures.

## Stops

- Stop 1 (S2): the code writer's code passed the slice's tests, but the full suite at the close failed 3 tests in `maintainer/test_setup_version.py`. The plan had the key `global.capture.proposals` added to `skills/setup/check_config.py` with no new config version, and the repo's requirement "A change to what setup writes raises the version" refuses that. On main the next free version is taken until the reconcile pass. Nothing was committed. The session wrote the design flaw as ledger entry q98 (opened by q90, the decision on the key), wrote the event `stopped`, and asked the owner two questions in the Inbox. The owner chose to move the check script's part to change 6 (the check script, `CONFIG.md`, `examples/i2c.yaml`, `docs/reference/optional-parts.md` and the project-config spec, with the next free version), and to make it a small plan commit shown as one Inbox approval.
  - The plan fix is `8d633f4` (this change's proposal, design, tasks, the removed project-config spec, `docs/design/context-system.md` and the ledger) and `d30a948` on the branch `context-reconcile`, committed without a switch of branch (change 6's design, tasks 10.1 and the new 10.4, proposal, and its new project-config spec). Both changes passed `openspec validate --strict`. The owner approved the diff.
  - Then the correction tests commit `5e8e229` took the check-script tests out of `maintainer/test_check_config.py`. The session put back the code writer's edits of `check_config.py`, `CONFIG.md`, `examples/i2c.yaml` and `optional-parts.md`, kept the rest of the S2 code (`skills/context/context_key.py` and the key read in the proposer and the hook), and closed S2 with the suite at 2705 tests OK as `6a54a97`. The removed tests and code are kept for change 6.

## Fix round

The round after the first verify pass. Base: context-artifacts (the branch is stacked on change 3).

Project rules: i2c.yaml repo.rules.written_standards, repo.rules.decision_records (repo.rules.commit absent: defaults of `idea-to-code:commit`); AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the tests commit and the fix commit of the round

The first verify pass gave 7 findings and 14 leads. The test command (2792 tests), the check command and the test lock passed. Two checks that the seam map plans did not run: the live headless trial of the capture hooks, and the real Inbox in a scratch data folder, because the brief of verify forbade a real model, a real session and the real Inbox.

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| 1. Unasked work: the transcript net dropped a choice whose quote is not an exact piece of the stretch | Owner, then Test first | The owner chose to keep the candidate, with the model's words as the quote. New requirement "The net keeps a candidate whose quote it cannot find" with the scenario "A quote that is not in the stretch". Fixed in `2286167` |
| 2. `REFERENCE.md` described a direct `decision` that the code cannot write | Fix | Corrected in `2286167`, with finding 5 |
| 3. `optional-parts.md` and `REFERENCE.md` said the `stop` hook never runs past its time limit | Fix | Corrected in `2286167`, with finding 6 |
| 4. `optional-parts.md` described the transcript net and the batch as if a skill ran them now | Fix | Corrected in `2286167`: the section "Context capture" says that no skill runs the net or sends the batch until change 6 moves the skills |
| 5. In `direct` mode the proposer wrote the `choice` of a `decision` as one object, and the core refused it, so the net failed on every candidate | Test first | New scenario "Direct writes a decision", for `message` and `transcript`. Fixed in `2286167`: the `choice` is a list of groups; want, like, correction and claim were checked against their type files and were right |
| 6. The `stop` event could run past its 10 s timeout, because `context-artifacts stamp` took no budget (13.9 s measured with three slow mentions) | Owner, then Test first | The owner chose a budget for the stamp. New requirement "The stamp keeps to a budget" (a delta of `context-artifacts`) and the scenario "A slow gh at the stop event". Fixed in `2286167`: `stamp --budget` starts no `gh` call past the budget and cuts each call's limit to the time left; a mention it did not reach stays pending; `stop`, and `propose` after its proposer, pass the rest of their budget |
| 7. The main spec `harness-support` says the hook config holds one hook before a compaction; it now holds two | Fix | A MODIFIED delta of "The hooks of the plugin are bound to Claude Code": the scenario now names one hook of the compaction script before a compaction. In `086bc02` |
| Not verified: the live headless trial of the capture hooks | Owner | The owner moved it to the whole live run of change 6: task 11.3 of `context-reconcile` names it (`e910e53` on that branch); ledger entry q23 replaced by q99 |
| Lead. The first line and the six choices of a batch card stood in both `context-print.py` and `context-inbox.py` | Owner, then Fix | Fixed in `2286167`: they live in the core, with the map from each choice to its `output`, and both commands import them |
| Lead. The `end` event's budget began after the git calls of `session_run` | Owner, then Fix | The requirement now counts each event's budget from the start of its process. Fixed in `2286167` |
| Lead. A bad `--source` ended `context-propose` in a traceback | Owner, then Test first | The requirement "A wrong call exits 2" now names it, with the scenario "A source with no kind". Fixed in `2286167`: checked before any read or write, exit 2 with no traceback |
| Lead. The card of an `unsure` proposal offered no way to set the type | Owner, then Test first | New scenario "The card of an unsure proposal". Fixed in `2286167`: one plain line says that the owner's own words set the type |
| Lead. `transcript` exits 2 for three causes the spec did not list | Owner, then Test first | The requirement "A wrong call exits 2" now lists them, with the scenario "A wrong option of the net"; three guard tests, each with a break check |

### Questions to the owner

Five, in one Inbox message, each answered with the recommendation:

- "Finding 1: what should the net do with a quote it cannot find?" Answer: keep the candidate, with the model's words as the quote.
- "Finding 6: how should the `stop` event keep to its timeout?" Answer: add `--budget` to `context-artifacts stamp`, checked before each `gh` call, and pass it what is left.
- "When should the live headless trial of the hooks run?" Answer: in change 6's whole live run (its section 11).
- "Which leads should this fix round take in?" Answer: the five marked ones (the one home of the card text, the `end` budget, the bad `--source`, the `unsure` card, the three exits of `transcript`).
- "Verify 2: scope it to the fix round's commits?" Answer: scoped to the fix round's commits.

### Commits

- `e910e53` on the branch `context-reconcile`: docs(context): move the live trial of the capture hooks to change 6 (task 11.3), committed without a switch of branch.
- `086bc02` test(context): cover the fixes of verify 1 of the capture hooks. It carries the spec edits of the round: the changed requirements of `context-propose`, `context-print` and `context-capture`, the new deltas `specs/context-artifacts/spec.md` and `specs/harness-support/spec.md`, the design line of the `stop` event, the proposal, section 8 of `tasks.md`, and the ledger entry q99.
- `2286167` fix(context): write direct decisions and keep the stop hook in time. It also corrects `skills/context/REFERENCE.md` and `docs/reference/optional-parts.md` (task 8.3), and ticks section 8 of `tasks.md`.

### Checks

- Red check by hand: the five context modules ran 399 tests with 15 failures, each on an assertion and none on an error, all new. The 4 guard tests passed, each with a break check (a direct `claim`; `--passes 0`, a missing rules file and a bad `--since`).
- Test lock against `086bc02`: no test file or fixture differs, and none is untracked.
- Full suite after the code: 2811 tests OK, 8 skipped (exit 0).
- Check command before each commit: 19 checks, 0 failed.

### Leads

Leads of verify that the owner did not choose, and new ones of the round:

- Judgement, Duplicated Code: three ways to find the primary checkout (`context_key.py`, `context-print.py`, and git in `context-capture.py`).
- A test of the 120 s expiry path of the proposer call (no seam shortens the limit).
- Three dated research notes say the plugin "ships three hooks".
- `batch` in `context-print.py` calls the private `context_core._newest_started_step`.
- The `prompt` event runs no `context-artifacts scan` on an Inbox wake, because the reader hands the reply body to the extractor; the spec does not say so.
- Task 2.1 holds a sentence about a correction tests commit, while `openspec/config.yaml` says to write no task for a commit.
- Once released, the two `UserPromptSubmit` hooks start Python and git on every prompt of every project, about 0.15 to 0.2 s for the waiting one.
- The open leads of the build report stand: the instruction lines of a wake reach the proposer; a `CONTEXT_MODEL` that names a missing command counts as off; `may_repeat` and the status `drafted` are written by nothing yet.
- New, from the test writer: the scenario "The stamp stops at its budget" gives 7 s, which is the budget plus one call, with no slack for the start of the process; and nothing tests that a stamp with no `--budget` has no limit.
- New, from the code writer: the stamp after the proposer in `propose` has a fresh budget of 8 s, counted from the end of the proposer, because `propose` has no timeout.

## Fix round

The round after the second verify pass, which the owner scoped to the commits of fix round 1 (`6577c9e..HEAD`). Base: context-artifacts.

Project rules: i2c.yaml repo.rules.written_standards, repo.rules.decision_records (repo.rules.commit absent: defaults of `idea-to-code:commit`); AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the tests commit and the fix commit of the round

The second verify pass gave 2 findings, both from one gap that fix round 1 left, and 9 leads. Each finding of verify 1 and each lead that the owner took in was fixed. The test command (2811 tests), the check command and the test lock passed.

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| 1. Unasked work: a net choice with no quote got the whole stretch of the phase as its quote | Owner, then Test first | The owner chose the summary as the quote. The requirement "The net keeps a candidate whose quote it cannot find" now says so, with the scenario "A choice with no quote". Fixed in `649f736`: one function, `net_body`, decides the quote of a net choice: the model's words when they hold text, else the summary, never the stretch; a quote of only spaces, `null`, or one that is not a string counts as none |
| 2. `REFERENCE.md` said the quote of a net choice is the agent's words copied from the text | Fix | Corrected in `649f736`, in `REFERENCE.md` (the field and step 4 of the net) and in `docs/design/context-system.md` |
| Lead. The quote of a net choice was decided in two functions, which let finding 1 through | Owner, then Fix | Fixed in `649f736`, with finding 1 |
| Lead. The code span of the `unsure` line in `REFERENCE.md` held backticks and rendered broken | Owner, then Fix | Fixed in `649f736`: a double-backtick span |
| Lead. `docs/design/context-system.md` lagged the reference in three places | Owner, then Fix | Fixed in `649f736`: `stamp [--budget <seconds>]`, the exits 2 of `context-propose`, and the budget of the stamp |
| Lead. `optional-parts.md` said "change 6", which a reader cannot resolve | Owner, then Fix | Fixed in `649f736`: a later release moves the skills to the commands. The session rewrote the code writer's sentence, which named the skills twice |
| Lead. "Before anything is read or written" for a bad `--source` said more than the code does | Owner, then Fix | Fixed in `649f736`, in `REFERENCE.md` and the docstring: before the log is read or written and before the model is called |

### Questions to the owner

Three, in one Inbox message, each answered with the recommendation:

- "What should a transcript-net choice with no quote get?" Answer: keep it, with its summary as the quote.
- "Which leads of verify 2 should fix round 2 take in?" Answer: the five marked ones (one function for the quote, the broken code span, the three lags of the design, the words "change 6", the words on a bad `--source`).
- "Verify 3: scope it to fix round 2's commits?" Answer: scoped to fix round 2's commits.

### Commits

- `997db9c` test(context): cover a net choice that comes with no quote. It carries the spec edit of the round (the changed requirement and the new scenario of `specs/context-propose/spec.md`) and section 9 of `tasks.md`.
- `649f736` fix(context): give a net choice with no quote its summary. It also corrects `skills/context/REFERENCE.md`, `docs/design/context-system.md` and `docs/reference/optional-parts.md` (task 9.3), and ticks section 9 of `tasks.md`.

### Checks

- Red check by hand: `maintainer.test_context_propose` ran 73 tests with 4 failures, each on the quote assertion and none on an error, all new (no quote, an empty quote, a number, and two choices in one reply).
- Test lock against `997db9c`: no test file or fixture differs, and none is untracked.
- Full suite after the code: 2815 tests OK, 8 skipped (exit 0).
- Check command before each commit: 19 checks, 0 failed.

### Leads

Leads of verify 2 that the owner did not choose, and new ones of the round:

- The source check in `context-propose transcript` cannot fail today: its kind is always `transcript`, and an empty session exits 2 before it.
- The budget of an event counts from the import of `context-capture.py`, not from the start of the interpreter; the stamp's own deadline starts after its start-up and its read of the log, and only the 0.3 s reserve covers that.
- Nothing tests that a stamp with no `--budget` has no limit.
- The tests of this round do not decide whether the quote is the summary as the model gave it or as it is stored (spacing collapsed); their fixtures make the two equal. The code uses the stored summary.
- The leads of fix round 1 that the owner did not take in stand as listed there.
