# Build report: context-leads

Base: main

Project rules: i2c.yaml repo.rules, AGENTS.md ## Text rules

The commit rule of the run: title only, 71 characters or fewer, always with a scope, counted in a call of its own before each commit.

Check command: `python3 -I -B maintainer/check_tree.py`, passed before each commit

## Slices and commits

| Slice | Tests commit | Code commit |
| --- | --- | --- |
| S1: A lead from record to issue text | `d3b5040` test(context): cover a lead from record to issue text | `d695cc7` feat(context): add the lead type, its list, the search and the issue |
| S2: The state of a lead and the order of the list | `3bbef8e` test(context): cover lead states, the open-first order and no-lead line | `508da0c` feat(context): say when a run holds no lead in the leads print |
| S3: The list over every run, and in a file | `5724157` test(context): cover the leads print over every run and into a file | `0af86ff` feat(context): list the leads of every run and write them to a file |
| S4: Lead cards and the home path check | `2f7aab0` test(context): cover lead cards, the home path check and resume leads | `1ca479b` feat(context): print a card per open lead and refuse a home path |
| S5: Keyword search | `fff1198` test(context): cover keyword search over one run or every run | `937aa60` feat(context): filter, limit and widen the keyword search |
| S6: The rerank | `98f9762` test(context): cover the rerank, its fallback and the unchanged log | `59823e9` feat(context): rerank the top search hits by the model |
| S7: The search in the batch card and the net | `0ce52dc` test(context): cover the may repeat line and the search in the net | `4339e48` feat(context): show may repeat on batch cards and search in the net |
| S8: Drafts of confirmed outputs | `d0974d3` test(context): cover the drafts of confirmed outputs and their names | `a3ca431` feat(context): draft each confirmed output into the captures folder |
| S9: A draft once, and no draft for the rest | `fb4d9a4` test(context): cover the drafted status, second runs and no-draft cases | `e6f5b2d` feat(context): draft each confirm once and refuse a home path |
| S10: The issue text and its refusals | `b407cab` test(context): cover the issue text, its refusals and no side effects | `2116686` feat(context): refuse an issue for a lead that is not open |
| S11: The owner's choice on a lead card becomes a status | `921f639` test(context): cover the status from a lead card, the send and no fault | `e0138bf` feat(context): turn the answer on a lead card into its status |

The order of the build was S1 to S11. The plan has 11 slices, and the build added no fix slice. All 27 of 27 tasks are done. The build made no plan fix.

The plan commits are `a70fe89` docs(context): plan leads, search and outputs of the context system, `553ac54` docs(context): record the plan gate of leads, search and outputs and `4c2768b` docs(context): add the reference to the docs of leads and outputs. The last one puts `skills/context/REFERENCE.md` in the Docs section. They were rebased with `git rebase --onto` onto `95bba25`.

Docs commit: `28690cc` docs(context): describe leads, search and outputs in the reference. It changes three files:

- `skills/context/REFERENCE.md`: eight commands, fifteen types with `lead`, the `search` field spec, `context-print leads` and the resume's open leads, the batch's `May repeat` line, the reader's lead card match, the net's lookup, new sections 5.8 `context-search` and 5.9 `context-output`, the environment variables, the files of the run folder, and section 8, which now holds only the change 6 row.
- `docs/reference/verify.md`: the section "Leads in the context log" corrected, the file `docs/leads.md`, and the sentence that no skill runs these commands yet.
- `docs/design/context-system.md`: the net's lookup by the search, the exits of the search, `--cards` with no open lead, the `draft` details, `may_repeat`, and the lead card row of the reader.

The docs pass took in every "Not built yet" note of `skills/context/REFERENCE.md` that a code writer had listed as a bug left. They are no bugs left.

Suite after the docs commit: 2950 tests OK (8 skipped), exit 0.

The change is stacked on change 4. Its branch sits on `95bba25` chore(context): record the result gate of the capture hooks, the last commit of context-capture. The build did not merge or rebase onto main. The rebase waits for the reconcile pass after the Ship release.

Before the first slice, `claims check` listed claim c9. The session looked it up again, and the mark stayed true, so the first tests commit (`d3b5040`) carries the ledger `openspec/changes/context-core/questions.yaml` and its `.sha256`. The baseline suite before the first writer was 2815 tests OK, 8 skipped.

The change adds no key of `i2c.yaml` and no file that setup writes, so the config version rule does not apply.

## How the session ran the build

Each slice went through these steps:

- the test writer (Opus, size large);
- the red check and the tests commit (Opus);
- the code writer (Sonnet, size medium);
- the close, which the session ran itself.

The workflow ran one slice up to the code writer. The session ran the close: the test lock, then the full suite in the background with a log in the session's scratch folder, then the box ticks with a helper script, the CLI check, the tree check and the code commit. The docs writer was Sonnet. Every brief said: a stub model only (CONTEXT_MODEL) and never `claude -p`; a stub `gh` only (CONTEXT_GH) and never a real issue; no test reads the owner's real Inbox, transcripts or settings; git only in scratch repos.

The session ran the build as 11 workflow runs, one for each slice. S5 and S10 each needed a repeat round of the test writer and the red check (see Failed checks).

The suite after each close: S1 2821, S2 2830, S3 2841, S4 2853, S5 2873, S6 2881, S7 2888, S8 2908, S9 2928, S10 2943, S11 2950, all OK with 8 skipped.

S1's code writer built more than S1 asked. It wrote the full BM25 ranking and stemming of the search (S5), the order of the leads print with the open leads first and the status replay (S2), and the refusals of `context-output issue` (S10). It said so in its assumptions. As a result, some later slices had tests that passed before their own code (see Guard and early tests).

## Assumptions of the writers

Each line gives the assumption, then the question that it answered. Where the writer gave no question, the question is phrased here.

### S1

- Test writer: The three focused tests (print, search, issue) each read the fixture `one-open-lead.jsonl`, and the whole-chain test adds the lead with `context-record` (should each THEN clause go red for its own command?).
- Test writer: The log holds one lead record when exactly one lead is in it, with the text, file, found by and why left as given. The add prints the id (what does the lead record look like?).
- Test writer: The first search hit line starts with the id, the run and `lead`, and its fourth word parses as a number. The spec gives no form of the score (how strict is the search?).
- Test writer: The issue text is a first line that is not blank, an empty second line, and a body with the lead text and its file with the line (what counts as the issue text?).
- Test writer: Stubs: `context-search.py` and `context-output.py` as script stubs that raise NotImplementedError. No stub of `leads` in the print and no stub type file.
- Code writer: The search reads the quote, the summary and the tags of any record, plus the fields that a type file marks `search: true`. For a lead these are the text and why left (which fields are searchable?).
- Code writer: A lead is open until any status names it (the open rule).
- Code writer: The issue title is the lead text on one line, cut to 72 characters with three dots.
- Code writer: The lead lookup in `issue` reads the run folder only.
- Code writer: It wrote the full refusals of `issue` and the open-first order of the `leads` print now, since a throwaway version would cost more. This is the early work that the build report names in "How the session ran the build".

### S2

- Test writer: Only one new test was red. The other eight already passed, since S1's code gave the status replay, the open-first sort and the five columns, and the core refuses a missing `file` and a state a lead does not have.
- Test writer: The tests compare table rows cell by cell with spaces stripped. The header is Run, Phase, File, Status, Lead, and the separator row is any row of dashes or colons.
- Test writer: "The order of their records" means the order of the lead records, not of their statuses.
- Test writer: A lead that is "no longer open" is shown by a newer open lead that is listed before it.
- Test writer: A run with no lead is a log that holds one want and no lead. The line must hold the words "no lead", in any case, since the spec gives no wording.
- Code writer: A run with no lead gets a blank line and the line `No lead is recorded.` after the header.

### S3

- Test writer: The run folders of a project are the folders next to the `--run` folder. The fixtures put two runs in one project folder.
- Test writer: The dates and the folder names of the two fixture runs agree, so the tests do not decide how leads of two runs are ordered.
- Test writer: With `--all`, open leads still come first, a status from a later run counts, and the Run column holds the record's `run` field.
- Test writer: A missing folder exits 2 and names the missing path on standard error, so the test tells it from the parser's general refusal.
- Test writer: The relative path `docs/leads.md` is read against the current folder.
- Code writer: A folder counts as a run of the project when it holds a `log.jsonl`. The runs go in the order of their oldest record, then by folder name.
- Code writer: A home path in the table gives exit 1 and writes no file. The message for a missing folder is `no folder for --out: <path>`.

### S4

- Test writer: A card is one `:::question` block in the Inbox form, with no chat form. The first line is the first line with text after `:::question`.
- Test writer: The four choices are `- [ ]` lines with the labels fix it later, send as an issue, keep as it is, drop, in this order. Pros, Cons and Recommended lines are not checked.
- Test writer: "No record id where words do" means that the print holds no string of the form of a record id.
- Test writer: A run with no lead at all also prints nothing with `--cards`, with no `No lead is recorded.` line.
- Test writer: The home path tests build the log at run time, since a fixture may not hold a home path.
- Test writer: The resume print shows an open lead on one line that holds its text and its file. The exact form is left to the code writer.
- Code writer: The choices live in `LEAD_CHOICES` in the core, like `BATCH_CHOICES`, so S11 can reuse them.
- Code writer: The first line of a card is the lead text and its file in parentheses. The home path error names the lead id and its file.
- Code writer: `--cards` also works with `--out` and `--all`. The resume prints an `Open leads:` section after the proposals that wait and before the decisions, and leaves it out when no lead is open.

### S5

- Test writer: No stub was needed. S1's code already had the BM25 ranking, the light stem, the limit of 5, the quote, summary and tag index and the marked fields, so seven tests passed before any S5 code.
- Test writer: A like says its words in its required text field, so the type file of `like` must mark `text`. The test of a question needs `ask` or `background` marked.
- Test writer: The unmarked field of the test is `lead.file`, and the test first checks that it is unmarked.
- Test writer: The search with `--all` reads the sibling folders of the `--run` folder.
- Test writer: A `--limit` that is no number is a wrong call, and the test requires that standard error names the bad value.
- Test writer: Standard input is always given to the subprocess, so no call waits on the terminal.
- Code writer: It marked the free-text fields of want, like, correction, decision (ask and reason) and question (ask and background) with `search: true`.
- Code writer: `--type` matches the record's top-level type. A valid `--limit` is a whole number of at least 1. An empty or blank text is a wrong call and exits 2. The run of a hit is the record's own `run` field.

### S6

- Test writer: The model replies with one JSON object, `{"picks": [<id>, ...]}`, and `{"picks": []}` for none. The test module's docstring fixes the form.
- Test writer: Each of the top 20 hits is named by its record id on the model's standard input, and the pool is 20 whatever `--limit` says.
- Test writer: The existing stubs `model` and `model-fail` are used, with no new stub script.
- Test writer: The "rerank is off" line may go to either stream. The tests require exactly one line beside the keyword hits across both streams, with the words "rerank" and "off".
- Test writer: A failed model gives the same line as a model that is off, so the line carries no cause.
- Test writer: "Writes nothing" covers the run folders, the scratch home, the Plannotator data folder and the current folder.
- Code writer: The off line goes to standard error: `rerank is off: no model answered, the keyword hits are shown`. The picks print in keyword order, at most 5 and at most `--limit`, each with ` [may repeat]` at the end of the hit line.
- Code writer: A reply with no valid picks list falls back like a failed model.

### S7

- Test writer: The three batch scenarios would pass before any code, so each uses a control: the like's card must hold the `May repeat` line, and the card of a want that shares no word must hold none.
- Test writer: The batch search is plain keyword search over every run of the project, with no rerank. The tests set `CONTEXT_MODEL` to the failing stub, so no print can reach a real model.
- Test writer: The `May repeat` line names the earlier record by its text and its run, not by its id, since a card shows no record id. Any line that holds `May repeat` counts.
- Test writer: The net tests run one pass with the stub `model-passes`. Call 1 gets the candidate reply, and every later call gets the rerank reply.
- Test writer: The exact-ask drop of change 4 stays. The net must make no rerank call when there is no keyword hit, or the old pass-count tests break.
- Code writer: A keyword hit counts as a repeat when it shares at least two words with the proposal's summary and quote, after a small stop-word list. The threshold is not in the spec.
- Code writer: Earlier records are those of a type other than `proposal` with an `at` before the proposal. The `May repeat` line is cut at 100 characters.
- Code writer: When the rerank is off or fails in the net, the candidate is kept and becomes a proposal.
- Code writer: The query for a net candidate is its ask, summary and quote joined.

### S8

- Test writer: The repo of the Target lines is the git checkout that holds the current folder. Each test runs in a scratch repo made by `git init`.
- Test writer: The Target path is relative to the repo root (`Target: AGENTS.md`, `Target: docs/terms.md`, `Target: GLOSSARY.md`), since an absolute path under the home folder would trip the home path check of S9.
- Test writer: A throwaway implementation outside the repo passed all 20 tests, which shows that the assertions can be met together. No expected value came from it.
- Test writer: A name that exists gets any other `.md` name, and the first file stays byte for byte the same.
- Code writer: A taken name gets a number: `name-2.md`, `name-3.md`. The file is created in the exclusive mode.
- Code writer: A draft is the Target line, a blank line, `# <summary>`, `Output: <output>`, then the quote as a blockquote.
- Code writer: A confirm names the first id in its `about` that is a proposal of the log. A rule or a check targets AGENTS.md if it exists, else CLAUDE.md if it exists, else AGENTS.md.

### S9

- Test writer: The `ref` of the drafted status may be an absolute path (with the home part written as `<home>`), a path from the run folder, or a path from the current folder.
- Test writer: The refusal for a home path names the proposal by its id or its summary, on either stream.
- Test writer: The status alone stops a second draft. A fixture has the status and no file, and expects no draft.
- Test writer: One home path among four drafts stops the whole run: no file and no status.
- Test writer: A second run with nothing to do exits 0.
- Code writer: The run plans every draft first, refuses the whole run if any draft text holds a home path (the check covers the Target line too), then writes each draft and appends the status `drafted` by `tool`, with the absolute draft path in `ref`.

### S10

- Test writer: Most of the slice was already built by S1's code, so 12 of the 15 new tests passed at once. Only the three tests of the "not open" wording were red.
- Test writer: A refusal says the lead is not open when standard error holds the words "not open", in any case. The same check serves the dropped lead and the lead sent with an issue.
- Test writer: An issue in `ref` is an issue-shaped ref (`acme/tools#42`). The lead that the owner chose to send has a note in `why` and no `ref`, the shape that S11's reader writes.
- Test writer: "Nothing is created" is a snapshot of every file under the temporary folder, plus a check that the calls file of the stub `gh` does not exist.
- Code writer: A refusal says "the lead is not open", then the state or the issue in `ref`.
- Code writer: It wrote the section "Leads in the context log" of `docs/reference/verify.md` (task 10.3) before Stage 5. The docs pass checked it against the code.

### S11

- Test writer: The reader matches a lead card by the first line that `context-print leads --cards` prints: the lead text and its file. The fixture cards copy that form.
- Test writer: The `sent` status of a lead has no `ref` at all, since `context-output issue` refuses any `sent` lead whose status holds a `ref`.
- Test writer: A card that was shown and not answered writes nothing, and its lead stays open.
- Test writer: The source of the status is `inbox:<message id>/<key>#<seq>`, and the read prints the line `<id> status sent`, the forms of the existing reader.
- Test writer: A second read leaves the log byte for byte the same.
- Code writer: A card answered in the owner's own words, with no pick, writes no status and no fault, and the lead stays open.
- Code writer: The match order is an open question, then a batch proposal, then an open lead, then the fault.
- Code writer: The four choices map one to one to planned, sent, kept and dropped. The status is by the owner, with the note as `why` and no `ref`.

## Bugs fixed and leads

### Bugs fixed

- S2: the leads print on a log with no lead printed only the header. The code writer added the line `No lead is recorded.`.
- S7: the first version let the correction proposal of the fixture `two-waiting.jsonl` match the earlier like proposal, so the chat form test failed. The code writer skipped proposals and stop words in the repeat match.
- S10: `context-output issue` on a fixed, dropped or sent-with-issue lead exited 1, but standard error did not say "not open", so three tests failed. The code writer changed the two messages.

### Leads

- S4 and S11: the reader matches a lead card by its first line, the lead text and its file (`open_lead_lines` in `skills/context/context-inbox.py`). With two open leads of the same text and file, the answer goes to the later one, and an answer on the other card becomes a fault.
- S7: the batch tests that are older than this change set no `CONTEXT_MODEL`. The batch's `May repeat` line calls no model, so they are safe today. A later model call in the batch would reach the real `claude` from those tests.
- S3: the spec does not say how leads of two runs are ordered beyond open first, or whether the Run column is the record's field or the folder name. The fixtures agree on both, so the tests do not decide.
- S4: the spec does not give the exact form of a lead card (Pros, Cons and a recommendation), whether `--cards` writes an idempotency key on standard error, or the form of the resume line.
- S4: `--cards` together with `--all` or `--out` has no test.
- S5: the spec does not say what an empty standard input does, whether `--limit` takes 0 or a negative number, or whether `--type` with a name that is no type is a wrong call. No test covers them.
- S6: the spec does not say what a reply that is not the JSON asked for, or a pick that is not among the hits, does; or how `--limit` works with `--rerank`; or the order of the picks; or whether the rerank runs with no keyword hit. The code falls back, caps the picks at the smaller of `--limit` and 5, prints in keyword order, and the tests cover none of these.
- S7: the spec does not say whether the batch search reranks, how many `May repeat` lines a card may hold, where the line goes, whether the chat form shows it, or what "earlier" means. The code uses keyword search, two shared words, and a type other than `proposal`.
- S7: the net's behaviour when the rerank fails after the passes worked is not in the spec. The code keeps the candidate.
- S8: the spec does not say what the Target line is when a repo has neither AGENTS.md nor CLAUDE.md, what a draft does outside a git checkout, the form of "another name", or how a summary with punctuation or non-ASCII letters becomes a name. The quality of the drafted text beyond the Target line, the summary and the quote is not tested.
- S9: the spec does not say whether a home path in a summary (not only a quote) refuses the run, or the exit code of a second run. The tests cover the quote and expect 0.
- S10: with the `isdir` check of the run folder removed, the two no-run-folder tests stay green, since the no-such-lead branch also exits 2. The tests show the exit code, not which branch gave it. A title that is longer than 72 characters is cut, and no test covers the cut.
- S10: the spec does not say what an id that names a record that is no lead does. The code exits 2, and no test covers it.
- S11: the spec does not say what a lead card with no note, or with the owner's own words and no pick, does. The code writes nothing for own words, and no test covers either case.
- S1: the spec gives no score form in a search hit line, so the test only checks that it parses as a number.

## Disputed tests

No test was disputed in this build.

## Guard and early tests

A guard test passes before the code, and it keeps an old behaviour. A test marked delivered early passes before its own slice's code, because an earlier slice of this change already built the behaviour. Each such test was break-checked: a one-line break of the code it covers turned it red on its own assertion, and the file was restored. Names are read as sentences.

Delivered early by S1's code (`d695cc7`):

- S2, 8 of 9 tests, standing on the type file `lead.yaml` and the `leads` print of S1:
  - a lead with no file exits 1, says file is required and leaves the log (the required field of the type file);
  - the state drafted on a lead exits 1, names the states and leaves the log (the states list of the type file);
  - a lead with no status is shown open (the status cell of the `leads` print);
  - a status fixed with a commit shows fixed and the lead is no longer open (the status replay and the sort);
  - a status planned then fixed shows fixed (the status replay);
  - a newer open lead is listed before an older dropped lead (the open-first sort);
  - the leads that are not open follow in the order of their lead records (the stable sort);
  - the row holds the run, the phase, the file with its line, open and the text (the five columns).
- S5, 7 tests, standing on the search of S1:
  - reviews finds the record with reviewing (the light stem);
  - the record that shares more words is first, with a score at least as high (the BM25 ranking);
  - a text that no record shares a word with prints nothing and exits 0 (the score above 0);
  - a word only in the quote finds the proposal (the quote index);
  - a word only in an unmarked field does not find the record (the read of marked fields);
  - a record of an earlier run is not found without all (the read of the run log only);
  - eight matches and no limit print five lines (the limit of 5).
- S10, 12 of 15 tests, standing on the `context-output issue` of S1:
  - an open lead prints a title line, a blank line and a body with its text, file and found by;
  - the body holds why the lead was left;
  - a planned lead is printed;
  - a kept lead is printed;
  - a sent lead with no issue in ref is printed;
  - an open lead calls no gh and leaves the log and the run folder as before;
  - a sent lead calls no gh and leaves the log and the run folder as before;
  - a lead text with a home path exits 1 and prints nothing;
  - an id that names no record exits 2 and prints nothing;
  - a run that is no folder exits 2 and prints nothing;
  - a run that is a file exits 2;
  - each state gives the exit code of the sheet and no call of gh.

The three other S10 tests were red on the "not open" wording: a fixed lead, a dropped lead and a lead sent with an issue each exit 1 and say it is not open.

Guards of an earlier slice that stays:

- S3: without all the table lists only the lead of the first run (the default of one run, kept from S1 and S2). A run that is a file exits 2 (the run folder check of S1).
- S7: a card with a `May repeat` line still shows no record id (the capture rule that a card shows no record id, kept with the new line).
- S9: a log with no confirm prints nothing and exits 0 (the S8 code of `draft`).
- S1, S4, S6, S8 and S11: none.

## Failed checks

No test lock failed, and no check command failed before a commit. No full suite failed.

- S5, red check, round 1: the red check failed. One test (a limit that is no number) passed only because `--limit` was refused as an unknown option, so it was green for the wrong reason. Seven early tests had no break-check record (stem, ranking, no hit, quote, unmarked field, this run only, default limit). The repeat test writer made the limit test also assert that standard error names the bad value `two`, and gave each early test a break check. The second red check passed and committed `fff1198`.
- S10, red check, round 1: the red check failed, since 12 of 15 tests passed with no break-check record. The repeat test writer changed no test and no fixture. It ran one break check for each of the 12 tests. The second red check passed and committed `b407cab`.

## Stops

The build had no stop: no design flaw, no hand-back and no owner question.

## Fix round

The round after the first verify pass. Base: context-capture (the branch is stacked on change 4).

Project rules: i2c.yaml repo.rules.written_standards, repo.rules.decision_records (repo.rules.commit absent: defaults of `idea-to-code:commit`); AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the tests commit and the fix commit of the round

The first verify pass read the whole change and gave 7 findings and 9 leads. The test command (2950 tests), the check command and the test lock passed. The OpenSpec comparison gave 2 warnings, which are findings 1 and 2, and no critical issue.

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| 1. A second answered card of a lead wrote a `status` fault, and the read exited 1, though the spec says a lead card is never a fault | Owner, then Test first | The owner chose: the newest answer wins, with no fault. New requirement "A second card of a lead sets its state" with the scenario "A second card of the same lead". Fixed in `26472b3`: a card matches every lead of the run, open or settled (an open lead with that first line first, else the newest), and each pick writes one more `status` by `owner` |
| 2. The `May repeat` line of a batch card needed two shared words, set common words aside and never named a proposal, and no requirement asked for it | Owner, then Fix | The owner chose to write the rules into the spec. New requirement "An earlier record counts when it shares two words" (in `context-search`), with the scenarios "One shared word is no repeat" and "Another proposal is never named" (two guard tests) and "A common word is not counted" (finding 3). In `f0f2281` |
| 3. The common words were set aside after the stem, so `this` (stem `thi`) still counted | Test first | Fixed in `26472b3`: `words` of the search takes the words to skip and sets them aside before the stem; the batch passes its list |
| 4. `REFERENCE.md` 5.3 said a later card of the same lead writes nothing | Fix | Corrected in `26472b3`, with finding 1 |
| 5. `REFERENCE.md` 5.8 said that of equal scores the record written first comes first; with `--all` they came by run folder name | Test first | New test of the order of equal scores across runs. Fixed in `26472b3`, with the lead of the four walkers: the core reads every run of a project in one place, in the order the records were written |
| 6. `docs/reference/verify.md` said Verify prints and commits `docs/leads.md`; no skill does yet | Fix | Corrected in `26472b3`: a person or an agent runs the command by hand until a later release moves the Verify skill to it |
| 7. `docs/design/context-system.md` said only `leads` reads every run; `batch` does too | Fix | Corrected in `26472b3` |
| Lead. Four functions read the run folders of a project, each with its own rules and order | Owner, then Test first | Fixed in `26472b3`: `context_core.project_records` orders by the time of each record, then the run folder, then the place in its log; the batch, the leads print, the search and the core use it |
| Lead. The first line of a lead card was built in both `context-print.py` and `context-inbox.py` | Owner, then Fix | Fixed in `26472b3`: `context_core.lead_first_line`, beside `batch_first_line` |
| Lead. The search module was loaded by two copies of one loader, and the batch called private helpers of the search | Owner, then Fix | Fixed in `26472b3`: one loader, `context_core.load_command`, and the public helpers `texts` and `first_words` |
| Lead. `leads --out` to a folder ended in a traceback | Owner, then Test first | Fixed in `26472b3`: exit 2, one line that names the path, nothing written |
| Lead. The `drafted` status carried the source `tool:context-record` | Owner, then Test first | Fixed in `26472b3`: `tool:context-output` |
| Lead. `GLOSSARY.md` had no entry for `lead` | Owner, then Fix | Added in `26472b3` |

### Questions to the owner

Four in one Inbox message, and one more after the code, each answered with the recommendation:

- "When you answer a second card of a lead, what should the reader write?" Answer: the new pick as a newer status; the newest answer wins, no fault.
- "The May repeat line rules: what do I do?" Answer: write them into the spec as a requirement, in the fix round's tests commit.
- "Which leads of the verify review go into the fix round?" Answer: the six marked ones (one reader of a project's runs, the first line of a lead card in one place, one loader and public helpers of the search, `leads --out` to a folder, the source of `drafted`, a `lead` entry in the glossary). This question went first as a single choice by mistake; the owner skipped it and answered it again as a multi-select.
- "How much does verify 2 read?" Answer: only the commits of the fix round, with the repo checks run whole.
- "The code writer found one bug outside change 5: `context-print decisions --out` to a folder ends in a traceback. What do I do with it?" Answer: keep it as a lead in the report.

No answer changed what an entry of the ledger settled, so the round wrote no ledger entry.

### Commits

- `f0f2281` test(context): cover a second lead card, the two-word rule and more. It carries the spec edits of the round: the two new requirements in `specs/context-leads/spec.md` and `specs/context-search/spec.md`, and section 12 of `tasks.md`.
- `26472b3` fix(context): settle a second lead card and set common words aside. It also corrects `skills/context/REFERENCE.md`, `docs/reference/verify.md` and `docs/design/context-system.md`, adds the `lead` entry of `GLOSSARY.md` (task 12.4), and ticks section 12 of `tasks.md`.

The session made one edit of its own in `26472b3`: `REFERENCE.md` still said that nothing in this version sets the status `drafted` on a `confirm`; it now says that `context-output draft` writes it. The code writer had named the line and left it, since its brief did not list it.

### Checks

- Red check by hand: the five context modules ran 267 tests with 10 failures, each on an assertion and none on an error, all new. The 2 guard tests passed, each with a break check (`REPEAT_WORDS` set to 1; the filter of `proposal` records taken out).
- Test lock against `f0f2281`: no test file or fixture differs, and none is untracked.
- Full suite after the code: 2961 tests OK, 8 skipped (exit 0).
- Check command before each commit: 19 checks, 0 failed.

### Leads

Leads of verify that the owner did not choose, and new ones of the round:

- Lead cards of earlier runs: `leads --cards --all` prints cards of every run's open leads, while the reader matches only the leads of its own run. Which run settles a lead carried over from an earlier run is a question for the reconcile change.
- `context-output._newest_status` works out the state of a lead beside the core's replay.
- A `May repeat` line can name a record that says the opposite ("keep this table" for "remove this table"), since the match is by keywords.
- New, from the code writer: `context-print decisions --out` to a folder ends in a traceback (built in change 1). The owner chose to keep it as a lead.
- New, from the test writer: the spec does not say what a second card with the same pick as the first does, whether a card of a lead of another run counts, the whole list of common words, or the order of two records with the same time in two runs.
- The leads of the build report stand.

## Fix round

Fix round 2, after the second verify pass. Base: context-capture (the branch is stacked on change 4).

Project rules: i2c.yaml repo.rules.written_standards, repo.rules.decision_records (repo.rules.commit absent: defaults of `idea-to-code:commit`); AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the fix commit of the round

The second verify pass was scoped by the owner to the commits of fix round 1 (`bb59798..HEAD`), with the repo checks run whole. It found every finding of verify 1 and every lead the owner took in fixed, and no caller of a name that the round removed. It gave 1 docs finding and 5 leads. The test command (2961 tests), the check command and the test lock passed; the OpenSpec comparison gave no critical issue and no warning.

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| 1. Three docs said that an answer in the owner's own words on a lead card leaves "the lead open"; since fix round 1 a card of a settled lead matches too, so the lead stays as it is | Fix | Fixed in `fdb6744`: the lead card row of `skills/context/REFERENCE.md` 5.3 says "a lead of the run"; `docs/reference/verify.md` and `docs/design/context-system.md` keep one short sentence and link to the rule in 5.3, so the wording has one home |
| Lead. Two command loaders were still written by hand beside `context_core.load_command` | Owner, then Fix | Fixed in `fdb6744`: `context-propose.py` loads the artifact extractor and `context-record.py` loads the prints with `load_command` |
| Lead. `REFERENCE.md` and the design doc called a lead "a finding", the word the new glossary entry rules out | Owner, then Fix | Fixed in `fdb6744`: the `lead` type, its `text` and `why_left` fields and the design row use the glossary's words: a smell or a suggestion that cites no written rule and that a verify pass did not act on |
| Lead. The docstrings said "the record written first first" | Owner, then Fix | Fixed in `fdb6744`: "the record written earliest first", in `context-print.py` and `context-search.py` |
| Lead. The `REFERENCE.md` row of `project_records` named three of its users | Owner, then Fix | Fixed in `fdb6744`: it also names the core's `about` check of `append` and `context-record check` |

### Questions to the owner

Two in one Inbox message, each answered with the recommendation:

- "Which leads of verify 2 go into fix round 2?" Answer: the four marked ones (two loaders, the glossary wording, the docstring typo, the users of `project_records`). The question was sent three times before its Recommended line matched the choice labels; the owner answered the last one.
- "How much does verify 3 read?" Answer: only the commits of fix round 2, with the repo checks run whole.

No answer changed what an entry of the ledger settled, so the round wrote no ledger entry.

### Commits

- `fdb6744` fix(context): word lead cards and leads as the glossary does. It adds section 13 of `tasks.md` and ticks it. The round has no tests commit: no finding needed a test, and the existing tests guard each change.

### Checks

- Test lock against `f0f2281`, the newest tests commit: no test file or fixture differs, and none is untracked.
- Full suite after the code: 2961 tests OK, 8 skipped (exit 0).
- Check command before the commit: 19 checks, 0 failed.

### Leads

Leads of verify 2 that the owner did not choose:

- Two open leads with the same text and file: the reader sends a card to the first open lead with that line, so a second answer on one card settles the other lead. Cards carry no id. A fix needs an id on each card.
- The round's own leads of fix round 1 stand: the spec does not say what a second card with the same pick does, whether a card of a lead of another run counts, or the order of two records with the same time in two runs; a `May repeat` line can name a record that says the opposite.
- Kept by the owner: lead cards of earlier runs, `context-output._newest_status`, and the traceback of `context-print decisions --out` to a folder.

## Fix round

Fix round 3, after the third verify pass. Base: context-capture (the branch is stacked on change 4).

Project rules: i2c.yaml repo.rules.written_standards, repo.rules.decision_records (repo.rules.commit absent: defaults of `idea-to-code:commit`); AGENTS.md ## Text rules

Check command: `python3 -I -B maintainer/check_tree.py`, passed before the fix commit of the round

The third verify pass was scoped by the owner to the commits of fix round 2 (`879e09f..HEAD`), with the repo checks run whole. It found the docs finding of verify 2 and the four leads the owner took in fixed, and no caller of a hand-written loader left. It gave 1 docs finding and 3 leads. The test command (2961 tests), the check command and the test lock passed; the OpenSpec comparison gave no critical issue and no warning, and 1 suggestion (the spec's Purpose), which is part of the finding.

### Findings, routes and outcomes

| Finding of verify | Route | Outcome |
| --- | --- | --- |
| 1. The docs defined a lead in two ways: the owner's first words (every finding that verify did not act on) in the spec's Purpose and two steps of the design doc, and a narrower one (a smell or a suggestion that cites no written rule) in `GLOSSARY.md`, `REFERENCE.md` and the design row of `lead` | Owner, then Fix | The narrower wording came from the session's own brief for the glossary entry in fix round 1, and the session offered it again in round 2 without saying that it narrowed the owner's definition. The owner settled it: a lead is anything a verify pass saw and did not act on: a smell, a suggestion, or a finding or bug that the owner chose to leave. The session wrote it into the spec's Purpose; fixed in `d262622` in `GLOSSARY.md` (its _Avoid_ line no longer names Finding), `REFERENCE.md` (the type `lead`, its `text` and `why_left`), and `docs/design/context-system.md` (the row of `lead` and the two Verify steps). `docs/reference/verify.md` says that a `lead` record holds each lead of the report and each finding or bug that the owner chose to leave, with a link to the glossary |
| Lead. The `REFERENCE.md` row of `load_command` named two of its users | Fix | Fixed in `d262622`: it names `context-propose` loading `context-artifacts` and `context-record` loading `context-print` too |

The class "Lead" of a verify report (a smell with no cited rule, in `docs/reference/verify.md` and `skills/verify/SKILL.md`) stays as it is: it is one of the kinds that a `lead` record holds.

### Questions to the owner

One, in one Inbox message, answered with the recommendation:

- "What is a lead?" Answer: anything a verify pass saw and did not act on: a smell, a suggestion, or a finding or bug that the owner chose to leave.

The answer confirms the owner's own words of the design and changes no entry of the ledger, so the round wrote no ledger entry.

### Commits

- `d262622` fix(context): define a lead as anything verify left. It carries the spec edit of the round (the Purpose of `specs/context-leads/spec.md`), adds section 14 of `tasks.md` and ticks it. The round has no tests commit: it changes no code.

### Checks

- Test lock against `f0f2281`, the newest tests commit: no test file or fixture differs, and none is untracked.
- Full suite after the edit: 2961 tests OK, 8 skipped (exit 0).
- Check command before the commit: 19 checks, 0 failed.

### Leads

Leads of verify 3:

- `context-propose.artifacts()` and `context-record._print_module()` are now one-line wrappers of `context_core.load_command` (a possible Middle Man).
- `context-record` now shares one cached `context-print` module in its process, where it loaded a fresh one per call; nothing reads the environment at module level, so a command run does not change.
- The leads of the earlier fix rounds and of the build stand, the ones the owner kept included.
