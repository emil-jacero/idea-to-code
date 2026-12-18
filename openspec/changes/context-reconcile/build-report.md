# Build report: context-reconcile

Base: main

## Slices

Build order: S1, S2, S3, S13, S14, S15, S4, S5, S6, S7, S16, S18, S17, S8, S12, S9, S10, S11. Hashes are those of the branch after the restack onto main.

- S1, the converter and the log-found compaction hook
  - c6d523b test(context): converted run, log-found compaction hook, context skill (tests)
  - 1673481 test(context): find a compaction's run by its log in the hook tests (test correction)
  - ffe80a9 feat(context): add the converter and find a compaction's run by its log (code)
- S2, every old form of a ledger
  - 901dc25 test(context): cover each old form of an entry, claim, mark and event (tests)
  - f182b8a test(context): cover the old forms found on real ledgers (test correction)
  - 1f5b81a feat(context): convert every old form of a ledger into the log (code)
- S3, refusals, sources and home paths of the converter
  - 9918a2c test(context): cover the refusals, sources, home paths of the converter (tests)
  - e8af3d4 feat(context): name every cause when the converter refuses a ledger (code)
- S13, fix slice: a test file that measures time runs alone
  - 8737beb test(context): run a file marked RUN_ALONE after every other file (tests)
  - a3bd950 fix(runner): run a test file that measures time after all the others (code)
- S14, check j of the old tool and the part block event
  - dbeecf7 test(context): cover check j of the old tool and the part block event (tests)
  - 44c9ea0 feat(context): bar the old ledger tool in the kit and map a run's part (code)
- S15, run names, the PR box and strategy criteria
  - cf580d2 test(context): cover name, block, part range and strategy criteria (tests)
  - 661235d feat(context): check run names and print the PR box from the log (code)
- S4, the grill's files
  - e7af1e4 docs(grilling): use the context commands in the grill's files (text-only)
- S5, the Idea command's files
  - 4ad7c45 docs(idea): use the context commands in the Idea command's files (text-only)
- S6, build, gates, Inbox and ship
  - 0e4a5c0 docs(skills): use the context commands in build, gates, Inbox and ship (text-only)
- S7, a lead is a note that names its debt entry
  - 19559c0 test(context): cover lead debt field, refused lead status, resume notes (tests)
  - 59cab3c feat(context): make a lead a note that names its debt entry (code)
- S16, verify text
  - 6b03212 docs(verify): note each lead of the debt log in the run's log (text-only)
- S18, fix slice for the capture budget tests
  - 23d9990 test(context): widen capture budgets by a factor, keep real ones unset (tests)
  - 676c9d8 test(context): let the stop after a cut read run with a widened budget (test correction)
  - be07599 test(context): check budget cut-short reads, not elapsed seconds (test correction)
  - 7a60b23 fix(context): widen the capture hook budgets by a test-only factor (code)
- S17, multi-choice card port, added on the owner's word
  - 3abdc36 test(context): cover the multi-choice card and the note of an answer (tests)
  - bf391a5 feat(context): record, print and read a multi-choice card and a note (code)
- S8, readers of the decisions print
  - 071ce90 docs(skills): name the decisions print as the source of decisions.md (text-only)
- S12, reference docs
  - 047f7b1 docs(reference): describe the context log in place of the ledger (text-only)
- S9, removal of the old ledger skill
  - 3b65799 test(context): cover the removal of the old ledger skill and its tests (tests)
  - a900656 test(context): count 24 skill folders once the ledger skill is gone (test correction)
  - 54fa41f feat(context): remove the old ledger skill and its tests (code; breaking per the proposal, the `!` goes in the PR title and footer)
  - Related plan and spec commits: 11cbfe9 docs(context): remove the card tests of #73 with the old ledger in S9; a0e9e53 docs(context): sweep the specs for the removal of the old ledger (task 9.1, 0 validate errors)
- S10, the capture key under config version 8
  - 6bae23d test(context): cover the capture key and its config version 8 (tests)
  - 3f40ef8 test(setup): read the current config version from the check script (test correction)
  - 303ef6f feat(setup): add the capture key under config version 8 (code)
- S11, live trial of a whole run
  - 747aab4 docs(context): record the live trial of a whole run (text-only)
  - Related plan commit: 5159c36 docs(context): convert no live run in the trial, on the owner's word

Commits outside a slice (plan, gate, ledger, restack fix):
- 6cb054e docs(context): plan the reconcile change of the context system
- a897164 docs(context): record the plan gate of the reconcile change
- 3aff1d0 docs(context): take the capture key check into the reconcile change
- 28eb00a docs(context): move the live trial of the capture hooks to change 6
- c025c4c docs(context): keep leads in the debt list with a note in the run's log (plan edit for S7, ledger q100 to q102)
- 2f0afcd docs(context): refine the plan after the word-test flaw at S4 (Refine-Of: S4)
- 2dc0b0e docs(context): record the plan gate of the refine at S4
- 3501846 docs(context): record the owner's answer on the multi-choice port (q107)
- b72547a chore(tree): allow the card text of #73 until the multi-choice port (restack fix)
- 576d792 docs(context): plan the budget fix and the multi-choice card port
- 0276bde docs(context): plan behaviour-only budget tests and the owner's note (q109, q110)
- 9a464a6 docs(context): name the context log in the glossary and design notes (see Docs)

## Assumptions

Each entry gives the question and the answer the writer took.

### S1
Test writer:
- How is the converter run? As skills/context/context-convert.py, named like the other commands (task 1.4).
- What form does a count line take? Any line that holds the type name and its count as separate words; the interface sheet says only one line for each record type with its count.
- How is a converted question found? By body.ask equal to the old question, not by source.ref (S3 tests that).
- Should the text after a compaction still name run.yaml? No; the test asserts it does not, because task 1.5 says context-print resume comes in place of reading run.yaml and the ledger.
- What does "no line of the output names a session" mean without fixing words? The output without a title equals the output with a title minus its last line.
- Which words and command count as naming each of the eight rules? The anchors in RULES of test_context_skill_text.py, from the eight bullets of The skill text in docs/design/context-system.md and the command names on the interface sheet; the thread link counts with `context-record add event` and `--kind thread`; the words and the command of a rule stand in one paragraph or list item.
- How does the Done when test prove the hook finds the run by its log? A second run folder of the project holds only a run.yaml whose event of the session is later; a hook that still reads run.yaml would save the summary there.
- How are the run folders of the hook tests written? With `context-record add event` (CONTEXT_NOW for at, --session for the session); the old tests used ledger.py event.
- What should the fixture hold? What task 1.1 names: both questions have opened_by idea, no asked_in, empty claims and critical; the ended event has a note so the resume line of the newest event with its note can be tested.
- Which field names were read from the runs at work? Only the keys of questions.yaml and run.yaml of six runs; no values read, nothing written there.
- Vague spec points: the resume print's decisions part needs a check in S2 once choices convert (S1 tests the idea, the newest event with its note and the open questions); the real run.yaml thread block {id, name} is named by neither the map nor the requirement; the old idea has no time; opened_by idea has no stated target; the form of the counts is not fixed.

Code writer:
- What is the want time? The minimum of run.yaml created and every other old time, so it equals created for a normal run and never falls after a record that names it.
- What does opened_by idea point at? The id of the idea's want record; any other opened_by value must name an earlier entry of the same ledger, else exit 1.
- What is the form of the count lines? One line per type, "<type>: <count>", in name order.
- What are the labels of an old option? The option text as the label of the question's choice items; recommended, predicted and the settled answer's choice use that text; the answer's other holds the text when the letter is other.
- Who made each converted record? Question by agent, answer by owner, want and event by tool.
- How does the old id go into source.ref? tool:questions.yaml#<id> (the idea is #idea) and tool:run.yaml#event-<n>.
- How are the records ordered? Sorted by old time, stable; an answer is never earlier than its question.
- What phase does each record get? The entry's phase, with explore and propose mapped to idea; an event's phase is its step; the want's phase is idea.
- What does S1 do with forms that S2 delivers? Refuses them with exit 1, named, and writes nothing (entry kinds other than question, statuses other than open or settled, replaces, asked_in, kept, second_look, thoughts, a non-empty idea_history, claims, critical, autonomy, an answer by other than owner, event kinds other than started, ended or stopped).
- How does S1 treat the thread block and an absent run file? The thread block is ignored; a missing run.yaml means no events.
- How does a dry run check the conversion without writing? It converts into an empty temporary folder, which checks every record, and deletes it.
- How does the hook read a log with no PyYAML or context_core? It scans each log.jsonl line by line with json.loads; a line that is no JSON, no event record or no session match is skipped; ties between runs go to the later folder name.

### S2
Test writer:
- How does a test name an old item that has no id? With a source of the old file (tool:questions.yaml#... or tool:run.yaml#...), one distinct source per item; an item with an old id must have the exact source tool:questions.yaml#<id>.
- Is a choice entry also a question with an answer? No; it is one decision record and no question record.
- What does the thread block of run.yaml become? An event of kind thread with name = thread.name and thread = thread.id; the resume print then shows Threads.
- What happens to a run.yaml block that no record type holds (part)? Exit 1, stderr naming part, no log written.
- Which fixture covers a plain answer by letter, and a run with no autonomy? The existing S1 fixture small; no duplicate made.
- Does the fold of thoughts replace the background? No; the question's background holds both.
- How is an old evidence string written? As a one-item list.
- What does context-print autonomy print for run? The line "run (run)", the form "<value> (<source>)".
- In what order do two keeps come out? In log order, oldest keep first, each status kept with the why of its keep.
- Which answer field holds a delegated or rule answer's pick? choice, as the label of the old letter.
- In what form are claim marks written? As the strings true, false and open.
- Who is the critical record by, and who is its drop status by? The critical record is by the mark's by; the status dropped is by dropped_by and holds dropped_why as why.
- Where is the S1 follow-up check of the decisions part of the resume print? Under the scenario A converted run resumes.
- Is the thread test (and the part refusal) inside the slice's scope? Yes, under the requirement The converter keeps every entry.
- Vague spec points: source of items with no old id; the at of records with no old time; asked_in via chat with message and key null; questions with no background; a keep on a question entry; a critical mark with criterion_from; the part block; an answer by agent on a question entry; whether older wordings name the idea want in about; the by of the autonomy and thread events; a choice entry with pros. Most are not tested.

Code writer:
- What does a question-kind entry with answer by agent become? A decision by agent, the same as kind choice (31 real ledgers hold them).
- Where do thoughts, background, stakes, stopped, holds_up and the answer's why go? They follow reason as separate paragraphs; a decision's pros and recommended are dropped, because the spec gives only a con for each option not picked.
- Where does asked_in of an entry that became a decision go? A line "Asked in the Inbox: <message>/<key>." ends the reason; for a question it is a status sent with ref; a chat send gives a sent status with why "asked in the chat" and no ref.
- What is the background of an old question written before that field? The fixed text NO_BACKGROUND, "The old ledger kept no background for this question."
- What time do records get that have none? The oldest time of the run for claims, older wordings, the thread and the autonomy; a mark with no at takes it too; a drop with no dropped_at takes the mark's time; a dropped entry's status takes the asked time; a keep takes its own at, no earlier than the entry's.
- What does the autonomy event carry? value; the old source goes in note as "source: owner" or "source: thread"; by tool; a keep is by agent; a status dropped for an entry is by tool.
- What does a keep's after become? The ref of its status kept, as questions.yaml#<after>.
- What do the statuses replaced and dropped, a text-kind question and an event with no step become? Replaced gives the record and its answer with no extra status; dropped gives the record and a status dropped; an entry with no options gets kind text; an event with no step gets no step.
- A thread with a null id gives a thread event with a name only; older wordings are want records by tool with the same at as the idea, source tool:questions.yaml#idea-history-<n>.

Repeat code writer (fold round):
- The Pro of paragraphs follow option order; folded paragraphs come before thoughts, background and the rest, so the old reason stays first and the Inbox line last; a recommended or predicted letter that names no option stops the run as any bad letter does.

### S3
Test writer:
- What does "one line on standard error for each cause" mean when a run has more than one cause? One refusal names every cause the converter finds, each on its own line.
- What counts as "names the entry"? The old id of the entry appears as a word on a line of standard error.
- What counts as "lists the steps it found in the run file"? Every step that an event of the run file names, including the ones it can map.
- How is "no write" checked? The run folder holds the same files with the same bytes before and after the call.
- Which parts of a record are source.ref and the source kind? source is the string "<kind>:<ref>", so kind is before the first colon.
- Where do the fixtures of refused runs go? A sibling folder, maintainer/fixtures/context/convert-refused/.
- How does a fixture hold a home path without a real home path in the repo? The fixture writes the placeholder HOME_FOLDER and the test replaces it with the scratch HOME.
- Is the --ledger path relative? Yes, relative to the current folder.
- Where is "a wrong call is exit 2" tested? In an extra test beside the No run folder scenario.
- Break checks copied the file outside the repo, made a one-line edit, ran the test, copied back and compared byte for byte; the home-path guards break _rewrite_home and _home_pattern in the core.
- Vague spec points: stderr "one cause" versus "each cause" (session ruling: collect-all, per task 3.2); whether a temporary write outside the run folder counts in a dry run; whether the missing-ledger message writes a path as <home>/; how an event with no step is listed (the last two not tested).

Code writer:
- Do later entries that name a failed entry add cascade lines? Accepted; they are real causes of the same refusal.
- Should plan_event stay a separate function? Yes, so one failing event does not hide the causes of the others.

### S13
Test writer:
- Which seam block holds the tests, since the interface sheet has no runner row? The Seam line itself and the interface of the runner in openspec/specs/test-runner/spec.md, with the existing Fixture of test_run_tests.py.
- How does a test see when a file starts and ends? Each fixture file writes start and end times to a record file outside maintainer/; a correct runner always passes, whatever the load.
- What does "holds the line RUN_ALONE = True" mean? A top-level line that is exactly that; the other side uses RUN_ALONE = False; test_run_tests.py builds the marker in code so it never holds the line itself.
- How does the guard for an unmarked file stay reliable under load? test_a and test_b wait up to 10 seconds for test_c's start.
- Should the help be tested? Yes, --help names RUN_ALONE (task 13.1 orders a help correction).
- How is the whole-suite part of Done when covered? By a run of the whole suite; the red run is recorded: test_context_capture.py failed under load; a small test checks the file holds the marker.
- Where do the two marked files go in the one-at-a-time test? Named test_0_alone and test_1_alone so they sort before the unmarked files.
- Vague spec points: a commented or indented marker line; a pattern picking only marked files or --jobs 1; Done when "passes on this machine" rests on the code writer's suite run.

Code writer:
- How is the mark detected? A line that is exactly `RUN_ALONE = True`, trailing spaces or tabs allowed, no leading indent; a comment or docstring mention does not count.
- In what order are results printed? Files that run together print as each finishes, then the files that run alone print in sorted order.

### S14
Test writer:
- Which scenario name goes on the Scenario line of a test that checks a rule with no scenario of its own? The closest delivered scenario, with the rule edge in parentheses (Python strings-and-comments rule: An old file named in a hook; the migration program: The migration guide names an old file; docs/ outside docs/reference/: A change folder names the old files).
- What Scenario line does a Done when test get? "Scenario: Done when" on its own line, text on the next line.
- Vague spec: the requirement sets two rules (Python strings and comments only; the migration program left out) and an edge (docs/reference/ is a place, the rest of docs/ is not) with no scenario.

Code writer:
- How are allow list entries written? A path ending in / is a folder prefix, any other path is a file.
- Which group and text does a check j FAIL line carry? The standard run.fail form with the name found.
- What is the at of the part event? idea_at, the oldest time in the run.
- Does the part event need a phase? Phase none, as the thread and autonomy events have.

### S15
Test writer:
- Where does a refusal of `context-print name` go? stdout or stderr; tests read both and want no stdout line that is exactly the kebab form.
- Which folder holds the project's run folders for --new? <home>/.i2c/runs/<primary checkout path, each slash a dash>/; the refusal names <home>/.i2c/runs/<project>/pr-rewrite, never the absolute home path.
- How is "No run folder for the box" told apart from the current exit 2 "unknown subcommand"? `block` names the missing folder on stderr ("no run folder: <path>"); the test asserts the path is on stderr.
- How do the block tests build their log? With `context-record add event` as a subprocess; no jsonl fixture.
- What path does criterion_from hold? The path as repo.test_strategy gives it in i2c.yaml, so the log holds no home path.
- Does a built-in criterion write criterion_from? No.
- Which repo do the critical tests use? The current folder of the call, a scratch git init repo whose i2c.yaml names repo.test_strategy; a name under another ## heading does not count.
- What does the start script return on a refused name? Any non-zero status, per the chief-of-staff delta.
- What does the scratch kit for the start script hold? A copy of skills/ without skills/ledger/ and __pycache__, made once per class.
- What does the departures port check? The section shows the decision before by its pick, because the ledger-tool migration note says the decisions print keeps its form; the test is red because render_decisions took Before only from an answer of a replaced question. No task from 15.2 to 15.7 names the fix.
- Where is the Done when part on check j tested? In maintainer/test_tree_check_old_tool.py, at the seam of the tree-check rule.
- Are rule edges tested? Yes, on both sides: 3 words and 24 characters pass, 4 words and 25 characters fail; part 0 of 6 and 7 of 6 fail, 6 of 6 passes; a total of 1 fails, 2 passes; part 1 needs no after, part 2 does.
- Vague spec points: wording and stream of a name refusal; context-print block missing folder; a departure of a decision replacing a decision; whether criterion_from is relative or absolute; a missing test strategy file or section; exit 2 in the start script's docstring versus "other than 0" in the spec.

Code writer:
- Where does the test strategy document come from? The git repo root of the current folder, else the current folder; its i2c.yaml key repo.test_strategy.
- What does criterion_from hold? The path as i2c.yaml writes it, not an absolute path.
- A part event with number 1 prints no after even with --after-pr.
- --after-pr must be digits, else exit 2.
- A stored critical with criterion_from set is not checked against the allowed list again, so `context-record check` run elsewhere gives no false finding.
- The decisions print shows the pick of a replaced decision as Before.

### S4
Text writer:
- Delete skills/grilling/LEDGER.md or keep it? Keep it as the rewritten page, because skills/ledger/SKILL.md and docs/reference/README.md link to it and S4 may not edit them; headings The scopes, Check the claims again, After the plan stay because other skills refer to them by name.
- How to write a doubt after the decisions print exits 1? A new decision that replaces the least sure one, with --doubt.
- Who writes read_at of a claim? The writer, from git rev-parse HEAD, in the body file.
- Owner autonomy event source? --by owner on the autonomy event; a thread-started run uses --by agent.
- Where does the not-confirmed handling of evidence-for-writers go? skills/research/SKILL.md (check section).
- How does the rename event hold the old name? It holds the new name only (--name); the type has no old-name field (see leads).

### S5
Text writer:
- Where does the autonomy print go? After Start the run, before the first answer, as AUTONOMY.md says.
- How is the idea recorded? A want with --idea, by owner, with the quote, after the started event; a refine writes a new idea want that names the old one in --about.
- How is a doubt written? A decision with --replaces, the same options and pick, and --doubt.
- How does the no-input route find a run that waits for the write stage? The RUN.md listing line, keeping runs whose Last event names step idea and a kind other than ended.
- What if a refine finds no log in the run folder? Convert an old ledger in the change folder with --ledger as RUN.md says; with neither, write nothing and tell the owner the log is missing.
- Do records carry --phase idea? No; the phase defaults to the newest started step.
- The step 9 lint also checked option letters and step numbers. `check --change` lists record ids only, so the text keeps the rule for the others as a read of the files.
- How does the first stage of Start the run name the explore and propose case? The resumed run's last event stopped in explore or propose is written as idea.

### S6
Text writer:
- How does the log name the claim marks that the build writes? A claim that holds after a new lookup, and a claim whose mark changed, are each a later claim record; the old rule that a changed claim keeps its old read_at is dropped, because check --claims skips a claim that a later claim names.
- Where do the claim writes of the build land in git? Nowhere; the log is outside the repo, so the sentence that the first tests commit carries questions.yaml and decisions.md after claim update is replaced by one that no tests commit carries the log.
- How does a writer find the id of a decision to replace, or of the idea's want? From log.jsonl (by the ask of the decision; the want record with idea true).
- What does a question that overrules a decision of the agent name in replaces? The id of the record it overrules, a question or a decision of the agent.
- How is changed-decision read now that the old entries are gone? From Changed in the build of decisions.md, taking the level from the Product or Architecture section that holds the same item.
- What is the ship stop call? One stated call (the started event line) is written once; every later stop says "write the event stopped with a note that holds X"; the call carries --kind, --step ship and --note.
- The owner-gate and pr need a run folder name: owner-gate says <run folder> is the Run folder line of RUN.md; pr already named it.

### S7
Test writer:
- Which words prove "says that a lead lists no state"? stderr holds `lead` and matches `lists (none|no state)`.
- Does the rule "a lead SHALL take no status" need both sides? Yes: each of the five old lead states is refused (red), and a status dropped on a critical is still written (guard).
- Is debt optional in practice? Yes, a guard checks a lead with no --debt is still added and holds no debt key.
- What does "exit 2 as a wrong call" require besides the code? Nothing on standard output, no traceback, no --out file written, no gh call, log unchanged; stderr wording is free.
- Where do the Done when tests go? In maintainer/test_context_leads.py, not in test_context_output.py.
- Is the existing search test kept? Yes, moved unchanged into LeadIsFoundBySearchTest.
- test_context_print.py and test_context_search.py ran no removed print or option, so they are not edited.
- The fixture deletions are left unstaged in the working tree since the writer commits nothing.
- Vague spec: "lists no state" gives no exact words (the test accepts "lists none" or "lists no state"); "exit 2 as a wrong call" does not say what stderr holds.

Code writer:
- Which records does resume list for leads? The run's own log only.
- A lead with an empty debt string prints with no id prefix.
- Kept project_records in the core, since context-search --all and batch still use it.
- Left docs/reference/verify.md, which still names the removed print, cards, issue and docs/leads.md (the design lists it under Docs Changed, not in S7's tasks).

### S8
- Text writer: scenario The runbook road holds vacuously (runbook-road not on main; nothing ported, task 8.6). Task notes 8.1: no rebase; hits left to S12 and S9.

### Owner-answer assumption for S17 and S18
- Owner, on a card: the ticks count and the owner's words are kept beside them; the field is called `note`. Planned: the answer type gets a note field holding the owner's Inbox note verbatim, on every kind of question; why stays for the reason; a note meets the why-needed rule. The owner was told and the plan is open to dropping why.
- S17 code writer: card rules are general type-file keys (only_when, not_when, labels_of, label_rules); --pick matches label, then none, then letter; an old empty predicted map reads as None of these; an old card with pro/con or by rule is refused by name; Note comes before Why on a card.
- S18: six runs of the capture file (3 alone, 3 beside a whole suite) passed; break checks: end 1.5 to 60 and stop 8 to 60 each fail the cut-short assertions.

### S10
- Correction assumption: the four-places test checks agreement; test_context_config_version pins 8. Nine current-form fixtures moved to 8; test_setup_trim fixed through fixture valid. The session added the workspace-wins sentence to docs/reference/optional-parts.md for task 10.4.

### S9
- The code writer left task 9.1 (spec sweep, plan files) to the session (a0e9e53); program_design switches kept from the main spec; check j has no allow list after S9.

## Bugs, fix slices and leads

### Bugs fixed
- S15: a decision replacing a decision (not a question) showed no Before line in Changed in the build. Seam: context-print decisions (_settled). Confirmed: Before read only answers of the replaced record; now it falls back to the replaced decision's pick.
- S3: the converter stopped at the first cause, so q3 or the entry was never named. Seam: plan_run. Fix: collect the causes of all items, then raise once. Confirmed by test_each_record_that_maps_to_no_type_is_named and test_an_entry_and_a_step_are_both_named, red then green.
- S2: an evidence string of an old entry (one folder path) was iterated per character into the evidence list. Seam: plan_question. Hypothesis: S1 assumed a list.
- S2: a question entry with no options gave a question with neither choice nor kind text, which the core refuses. Now it sets kind text.
- S2: an event whose step is null was refused as a step that maps to no step (str(None)). Now it maps to an event with no step.
- S5: repeat round on the decisions print order in WRITE.md (one rule: print again after the last write before the plan commit).
- S6 session fix and S12 session fix: S12 dropped two design-doc phrases that said the reader matches cards of leads (none since S7); S8 fixed two readers of the decisions print that did not name its source (skills/slice-build/READERS.md, skills/owner-gate/SKILL.md).
- S1: a real run's run.yaml always holds autonomy, so context-convert refused it until S2 mapped the autonomy (closed by S2).

### Fix slices
- S13 (added 2026-12-17 on the owner's answer): a test file that measures time runs alone; Depends on S1. Cause: test_context_capture.py failed under the parallel runner at Set-up and at the S1 test list.
- S18 (fix slice for the capture budget tests, ledger q108 and q110): tests widen the capture hook budgets by a test-only factor and check behaviour only, no elapsed-time assertion; code adds the test-only factor to the hooks. Plan commits 576d792 and 0276bde.
- S17 (multi-choice card port, added on the owner's word, ledger q107): ports the card of #73 to the context commands, with the note field of an answer. Restack fix b72547a keeps skills/idea/LEVELS.md and skills/inbox/SKILL.md on the allow list of check j until S17 ports the card; S17 takes them off.
- Issue emil-jacero/idea-to-code#78 was opened on the owner's word: one command that asks, sends and records a question.

### Leads
1. `context-record add answer --picks` writes picks without checking them against the card's boxes; only `context-record answer --pick` checks. Low: `add answer` is the raw writer; skills and the reader use `answer`.
2. workflow.html still shows run.yaml, questions.yaml and "ledger: settled" (outside the tree check's scan).
3. The site-build test is skipped when markdown_it is missing (seen at S12).
4. `ledger.py claim update` stamps read_at with the HEAD of the working branch; a claim whose source is on another branch (c9, origin/docs/capture-system) stays listed by `claims check` after an update with the same mark.
5. The rename event lacks the old name: the type holds only name, so the text writes the new name and relies on earlier events. Owner's answer: an own follow-up change after this one (run and change naming; see Stops).
6. S6 capture timing flake: PromptReportTest (the prompt hook's 1.0 s budget) still failed now and then under load with RUN_ALONE; it passed in the session's next run.
7. A headless session has no Inbox tool unless `--mcp-config` passes the Inbox server; the inbox skill's chat fallback held (S11 trial).
8. The Verify end report of the trial repeated one note line twice at its tail ("the change holds no design") (S11 trial).
9. S2: a second look is not found for an old mark on an owner-answered question, and for one whose replacing entry became a decision; the second_look replay rule in context_core covers only decisions. On real ledgers: workspace 3 old marks, 0 found; migrate-workflows-to-manifests 6, 3 found; context-core 4, 4 found. The owner should decide whether the replay rule needs widening.
10. S2: `context-record check` takes about 18 s for a 149-record log, so a check of every converted real run was too slow; only config-form, migrate-workflows-to-manifests, context-core and workspace were checked, the rest dry-run only.
11. S2: the folded and placeholder forms had no fixture when the code landed (closed by correction f182b8a, which added fixtures for the forms of the real-ledger dry run).
12. S7: docs/reference/verify.md still described context-print leads, the lead cards, context-output issue and docs/leads.md; left to S12 or S16. The record does not say which slice closed it.
13. S5: step 7 order: the decisions print comes after claims are written in step 5; every later write needs the print again; WRITE.md said so for step 8 only (the repeat round set one rule).
14. S5 and S4: scenarios about the plan-gate text (A plan with two critical behaviours, The owner removes a mark) live in skills/owner-gate/SKILL.md (S6); S4's Delivers lists scenarios whose steps are in the Idea command files (S5).
15. S5: the task text says S5 depends on S15 and names nothing of it, so the start script is not touched in S5.
16. S4: test_skill_links was run only inside the runner; no separate output of the module was inspected.
17. S4: the design-flaw stop found that ledger.py name, thread, part and block (#67) had no port, and four May affect files of S4 were deleted by #64 (handled by the refine; see Stops).
18. S8: maintainer/test_ledger_card.py (#73) runs skills/ledger/ledger.py and was on no removal list (handed back; S9 task 9.3 removes it, commit 11cbfe9).
19. S8: scenario The runbook road holds vacuously because runbook-road is not on main.
20. S12: docs/reference/setup.md names config version 8 for the capture key (S10 confirmed 8); the key tables of CONFIG.md, examples/i2c.yaml and optional-parts.md waited for task 10.4; examples/questions.yaml stayed undocumented until task 9.3 removed it.
21. S11 prep: S11.1 would have written into real run folders of other runs (some parked, some owned by other sessions); only runbook-road and workflow-record hold a ledger in the run folder, 29 hold only run.yaml and their ledgers stand in change folders. Resolved by the owner's answer (skip the conversion).
22. Spec checks: `openspec validate --strict` named two MODIFIED requirements (idea-phase "Program design works through four topics", run-folder "A run keeps its state as a list of step events") that omit scenarios main gained; task 9.1 re-ran the sweep (0 errors).
23. Vague-spec points of S1, S2, S3, S13, S14 and S15 are listed in Assumptions; those marked "not tested" stay open.

Count of leads: 23 numbered entries (items 1 to 8 are the required ones).

## Disputed tests

- S1, test_compaction_hooks.py: the code writer handed back task 1.5's update of maintainer/test_compaction_hooks.py (a test file it may not edit; 9 of its tests fail with the new hook). Ruling by the session: no disputed test and no design flaw; the update is a test correction. Correction commit: 1673481 (Tests-For: S1).
- S2, fold of an agent-answered question into a decision: spec silent on the critical lost-data rule. Session ruling (no owner question): each old field the decision type has no field for goes into reason as its own paragraph after the old reason (Pro of <label>, Con of the pick, Recommended, Predicted, thoughts, background, stakes, stopped, holds_up, the answer's why), except the three the spec drops (predicted_outcome, observed, leads_to); an Inbox line stays last; a question settled by a rule stays a question plus an answer by rule. Correction commit: f182b8a (Tests-For: S2); the committed OldFormTest.test_a_choice_of_the_agent now compares the first paragraph of the reason, and the session accepted it.
- S3, the "one line for each cause" reading: session ruling by the spec (task 3.2): collect-all, so the two red tests hold. No correction commit.
- S4 word tests: S1's test_context_skill_text.py is a word test, which plugin-release forbids since #64 (owner: "No word tests at all"). Ruling by the owner; the file was deleted in S14 (dbeecf7).
- S9, TreeCheckAcceptsTheContextFolderTest in maintainer/test_context_core.py counted 25 skill folders; after S9 there are 24. Ruling: not the code's fault; a test correction by a fresh test writer. Correction commit: a900656 (Tests-For: S9).
- S10, old tests that read a fixed config version: nine current-form fixtures moved to 8 and test_setup_trim fixed through fixture valid. Correction commit: 3f40ef8 (Tests-For: S10).
- S18, budget tests that read the wall clock: owner's answer made them behaviour-only (no elapsed-time assertion). Correction commits: 676c9d8 and be07599 (Tests-For: S18).

## Guard tests

S1:
- maintainer.test_context_compaction_hook.StartTextTest.test_a_worker_loads_its_rules_first
- maintainer.test_context_compaction_hook.StartTextTest.test_the_session_has_a_name
- maintainer.test_context_compaction_hook.StartTextTest.test_the_session_has_no_name

S2 (delivered early, scenarios of old forms already working after S1):
- maintainer.test_context_convert.OldFormTest.test_an_event_of_an_old_step
- OldFormTest.test_a_settled_question
- OldFormTest.test_an_answer_in_the_owners_words
- OldFormTest.test_a_stopped_event_with_its_note
- OldFormTest.test_the_session_of_an_event
- OldFormTest.test_a_run_with_no_autonomy

S3 (delivered early by S1 and S2, break-checked; 17 guards):
- StepRefusedTest.test_an_event_of_a_step_it_cannot_map (a step the converter cannot map)
- SourceAndTimeTest.test_the_old_id_in_the_source, test_the_old_time_in_at (old id and time kept)
- OldFilesTest.test_the_old_files_stay, test_the_inbox_saves_are_left_out
- SecondConversionTest.test_a_second_conversion
- LedgerRefusedTest.test_a_ledger_that_does_not_parse, test_a_record_that_maps_to_no_type
- DryRunTest.test_a_dry_run
- MissingTest.test_no_run_folder, test_a_wrong_call, test_no_ledger
- ChangeFolderLedgerTest.test_a_ledger_in_the_change_folder
- HomePathTest.test_a_path_in_an_old_field, test_every_field_with_a_home_path, test_a_path_outside_the_home_folder_stays
- DoneWhenS3Test.test_done_when_each_refusal_writes_nothing
(all in maintainer.test_context_convert)

S13 (delivered early, break-checked), in maintainer.test_run_tests:
- AFileThatMeasuresTimeRunsAlone.test_the_last_line_counts_three_files
- AFileThatMeasuresTimeRunsAlone.test_the_file_that_runs_alone_has_its_line_in_the_report
- AnUnmarkedFileStillRunsWithTheOthers.test_a_file_with_run_alone_false_runs_at_the_same_time_as_the_others
- AFileThatRunsAloneCountsAsAnyOther.test_a_marked_file_that_fails_prints_its_output_counts_as_failed_and_exits_1

S14:
- maintainer/test_context_convert.py::EveryEntryTest::test_a_block_that_no_type_holds (a run.yaml block that no record type holds is refused by name)

S15:
- maintainer.test_context_record.PartEventTest: test_the_thread_is_recorded_guard, test_the_part_is_recorded_guard, test_the_last_part_is_in_range_guard, test_the_first_part_needs_no_part_before_it_guard, test_a_total_of_two_guard (the part event's accepted forms)
- maintainer.test_context_record.StrategyCriterionTest: test_a_built_in_criterion_beside_a_test_strategy_guard, test_a_repo_with_no_test_strategy_guard
- maintainer.test_departures.ADepartureOfAWriterStandsUnderChangedInTheBuild: test_guard_the_departure_stands_under_changed_in_the_build, test_guard_no_departure_no_section

S7 (maintainer/test_context_leads.py):
- LeadIsAddedTest::test_a_lead_with_no_debt_id_is_still_added (a lead with no --debt is still added)
- LeadWithNoFileIsRefusedTest::test_a_lead_with_no_file_and_no_debt_id_exits_1_and_leaves_the_log
- StatusOnALeadIsRefusedTest::test_the_state_fixed_on_a_type_that_lists_states_is_still_written (a status dropped on a critical is still written)
- ResumeWithNoLeadTest::test_a_run_with_no_lead_prints_no_leads_line

Counts in the record: S14 12 red, 1 guard; S15 43 red, 9 guards; S7 10 red, 4 guards; S1 14 red, 3 guards; S2 21 red, 6 guards then a correction with 7 guards and 2 red; S3 2 red, 17 guards; S13 4 red, 4 guards. S9, S10, S17 and S18 name no guard tests.

## Base and checkout failures

- Set-up, whole suite (runner, 280.9 s): 3 of 60 files failed. Two came from the rebase onto main: test_context_core (the guard of check 9 built empty folders, and main's check 9 now counts folders from files; count 22) and main's test_tree_check_ship (24 folders; with context there are 25). The session fixed both on context-core as 7678b8b (before the final restack; its hash changed in the restack), checked on a scratch clone, and replayed the branches above it. The third, test_context_capture (5 tests: a 2.07 s end event against a 2 s budget, records left for the next stop, a prompt event with no artifact record), ran while a second whole suite and the S1 workflow loaded the machine; it passed alone. Owner's answer on the capture failure at S1: fix it in this change as fix slice S13 (recommended option); the stack was replayed and the three failures passed alone.
- Before the build, the owner chose to rebase the whole stack (changes 1 to 6) onto main; conflicts settled by the session in maintainer/check_tree.py, README.md, maintainer/test_check_config.py and GLOSSARY.md.
- No other base or checkout failure is named in the record.

## Failed checks

- Set-up (whole suite): see Base and checkout failures; the fix was 7678b8b and a run of the capture file alone.
- S1 (g), round 1: the test list (whole suite, parallel at 16 jobs) gave 62 passed, 1 failed: test_context_capture.py (BudgetTest x2, HookEventsDoneWhenTest prompt, PromptReportTest). The file passes alone (34 tests); it failed the same way at Set-up before any S1 code. Cause: the hooks' real-time budgets (prompt 1.0 s, stop 8.0 s) under the load of the parallel runner. The owner was asked and chose fix slice S13.
- S1 break: BudgetTest.test_the_next_stop_event_writes_the_records_that_were_left failed once under the parallel load of the full run and passed twice alone; not touched by S1.
- S6, the text writer's whole-suite run: 62 passed, 1 failed (test_context_capture.py PromptReportTest.test_the_output_holds_one_additional_context_line_that_names_what_was_recorded: no artifact record; passes alone). The session ran the suite again: 63 passed, 0 failed.
- S16 (g), first test-list run: 62 passed, 1 failed (test_workflow_html.py, check d: `agy plugin validate` could not copy openspec/changes/context-core/.ledger.lock, a lock file made and removed by the session's own ledger.py call while the suite ran). The test passes alone; the session ran the list again with no other write.
- After the restack (whole suite, runner test): 63 passed, 1 failed: test_context_capture.py (BudgetTest and two PromptReportTest tests; 80.7 s alone), load average 16 on 16 cores from another session. Second capture failure in three runs since S13. Put to the owner; the owner's answer led to fix slice S18.
- S18 Done when (three runs of test_context_capture.py beside the slice suite): run 1 failed BudgetTest.test_the_next_stop_event_writes_the_records_that_were_left (the follow-on stop event ran under the real 8 s budget and stopped at herd-24 of 30); runs 2 and 3 passed; the slice suite passed 64/64. Road: test correction by a fresh test writer (676c9d8).
- S18 after correction 676c9d8: slice suite 64/64 again; three runs beside it: run 1 failed (HookEventsDoneWhenTest prompt: reaction not recorded in the real 1 s; RealBudgetTest unset: end took 2.08 s, bound 2.0), runs 2 and 3 passed. Both are real-time tests by design. Put to the owner: behaviour-only budget tests (recommended), runs-alone rule, or keep. The owner chose behaviour-only; correction be07599. After it six runs of the capture file passed (3 alone, 3 beside a whole suite).
- Tests locks: clean at S1 to S3, S13, S14, S15, S7, S17; S2 lock clean against the S2 correction commit.
- Check command: python3 -I -B maintainer/check_tree.py passed at each code commit (S1 exit 0; S14 with 11 checks).

## Stops

1. Before the build (2026-12-17): the owner chose to rebase the whole stack (changes 1 to 6) onto main. Conflicts settled by the session (see Base and checkout failures). Resume read: the branch ended in no tests commit, so the build started at S1 (a); the lower Tests-For commits belong to changes 1 to 5 and count for none of this change's slices. Claims check exited 2 with no ledger in the change folder: no claim to check.
2. Set-up, capture failure at S1 (g): the owner was asked (fix slice in change 6, fix in change 4, or --jobs 4). Answer: fix it in this change as fix slice S13 (the owner's answer, recorded as S13 added 2026-12-17).
3. S1 stop on the owner's word (2026-12-17, about 12:50 UTC): the owner wrote "Don't implement anything yet as i have not agreed to anything" while the leads question was open. The session stopped the S1 workflow after its tests commit; the code writer had written nothing. The build resumes at S1 (e) only on the owner's word.
4. Resume (about 13:00 UTC): the owner answered: build S1 to S6; leads stay in the debt list with a note in the run's log (plan edit for S7 and task 8.4 to the owner before S7). The stack was replayed onto 7678b8b; the build resumed at S1 (e).
5. Plan edit approved (about 13:35 UTC): the owner approved plan-leads.patch (S7 rewritten; 53 to 55 tasks) with a note for kept findings and the edit of change 5's two Purpose paragraphs. Ledger: q100 replaces q18, q101 replaces q91, q102 replaces q67; decisions.md printed again. Plan commit c025c4c after the S1 code commit.
6. S4 design-flaw stop (2026-12-17): the S4 test writer handed back that the seam The skill text needs word tests, which plugin-release forbids since #64 (owner: "No word tests at all"); S1's test_context_skill_text.py is one. Also ledger.py name, thread, part and block (#67) had no port, and four May affect files of S4 were deleted by #64. Ledger q104 (opened by q31) and q103 (opened by the idea). Event stopped; refine started at run autonomy; both questions sent to the owner in one Inbox message. Refine plan commit 2f0afcd (Refine-Of: S4), approved at the plan gate with "approve and build" (gate record 2dc0b0e); the build order became S14, S15, S4, S5, S6, S7, S16, S8, S12, S9, S10, S11. The resume after the refine counts as a resume.
7. S4 rename gap (Inbox question to the owner, fix slice or lead): owner's answer 2026-12-17, "As its own change after this one; change 6 ports today's rename as it is". Follow-up change: run and change naming; the run name always equals the thread name so no run folder is renamed; the changes of a cut run are named freely or prefixed (suggested option A: one run folder per thread, each change a part event, a lookup `context-print run --change`); the PR box also names the OpenSpec change it belongs to, if any (owner's note); the rename event's missing old name goes with it. No Board card (the Board was off).
8. Restack onto main (2026-12-18), on the owner's word "Rebase all six onto main now": the 218 commits of the six branches were cherry-picked onto origin/main 91cb192 (#73, #70), messages and trailers unchanged; new tips core deed9ee, inbox c1baecf, artifacts a271124, capture 8bb5d7d, leads 5aa7603, reconcile 3501846. Conflicts: GLOSSARY.md twice (kept #73's ADR and Glossary card entries; S16 still drops change 5's Lead entry), skills/grilling/LEDGER.md (S4's log text kept; #73's card text saved for S17), skills/idea/LEVELS.md (main's batch line with S5's call). #73's card text in LEVELS.md and the inbox SKILL.md still called `ledger.py ask --multi`, so both files went back on check j's allow list (b72547a) until S17.
9. Multi-choice question (ledger q107, answer recorded in 3501846): after the restack, the owner was asked how to treat the #73 multi-choice card; the answer added S17 (the port) to this change.
10. Budget-test question (after the restack failure and the S18 failures): first answer, fix slice S18 with a test-only budget factor (q108, q110; plan commit 576d792); after the second failed check the owner chose behaviour-only budget tests, with a note field on the answer (plan commit 0276bde, q109, q110).
11. S11 conversion question (2026-12-18, ledger q111): converting the real run folders of other runs would write into runs that are parked or owned by other sessions. Owner's answer: "Skip the conversion; run only the live trial in a scratch repo" (note: do not destroy live runs). Plan commit 5159c36 rewrote task 11.1 and the Done when.
12. S11 trial finding: the grill round holds in part, because the owner had not answered the Inbox questions after 4 hours (verdicts in evidence/trial.md).

## Owner decisions in the build

- Budget tests are behaviour-only (no elapsed-time assertion); the real budgets stay unset in the tests.
- The answer field is called `note`; ticks count on a card and the owner's words are kept beside them.
- Leads stay in the debt list with a note in the run's log (S7).
- Skip the conversion of real runs in S11; run only the live trial in a scratch repo.
- A test file that measures time runs alone: fix slice S13 in this change.
- The multi-choice card is ported in this change: S17.
- No word tests at all (decided in #64; the design flaw at S4).
- Rename and change naming: its own follow-up change after this one; change 6 ports today's rename as it is.
- Rebase the whole stack onto main before the build; rebase all six branches onto main on 2026-12-18.
- Issue emil-jacero/idea-to-code#78 (one command that asks, sends and records a question) was opened on the owner's word.

Project rules: i2c.yaml repo.rules.commit, repo.rules.release, AGENTS.md ## Text rules

Check command: python3 -I -B maintainer/check_tree.py, passed at each code commit

## Docs

- 9a464a6 docs(context): name the context log in the glossary and design notes. Files: GLOSSARY.md, docs/design/capture-system.md, docs/design/context-system.md.
- Earlier docs in the build: S12 047f7b1 (reference docs, README.md and docs/design/context-system.md moved to the log; docs/reference/ and README.md off the allow list of check j), S16 6b03212 (verify text), S11 747aab4 (trial record).

## Numbers

| Slice | Scenarios | Tests | Seconds of its test list |
| --- | --- | --- | --- |
| S1 | 39 | 39 | 388.3 |
| S2 | 53 | 41 | 318.4 |
| S3 | 34 | 31 | 232.5 |
| S4 | 22 | 21 | 272.6 |
| S5 | 28 | 19 | 269.8 |
| S6 | 23 | 18 | 233.7 |
| S7 | 22 | 23 | 239.5 |
| S8 | 18 | 15 | 309.2 |
| S9 | 22 | 18 | 275.4 |
| S10 | 25 | 52 | 275.7 |
| S11 | 10 | 11 | - |
| S12 | 0 | 0 | 309.9 |
| S13 | 3 | 8 | 239.4 |
| S14 | 12 | 12 | 257.4 |
| S15 | 53 | 52 | 232.9 |
| S16 | 0 | 0 | 246.2, 235 |
| S17 | 43 | 46 | 310 |
| S18 | 5 | 11 | 296, 305.6, 381.2 |
| verify | 9 | 12 | - |

| Stage | Seconds of the whole suite |
| --- | --- |
| Set-up | 280.9 |
| Code | 292.7 |
| Whole suite and docs | 268.4 |
| Whole suite and docs | 274.5 |

## Fix round

Round 1 of the verify run, after pass 1 (full, 5aa7603..ac9f66f). Base: origin/context-leads.

| Finding | Check | Route | Outcome |
|---|---|---|---|
| F14 | code_review | test-first | fixed in d03fd82: verify's lead note passes `--read-at` |
| F15 | code_review | test-first | fixed in d03fd82: the lead type has `read_at`, printed by `context-print resume` |
| F17 | decisions | docs | fixed in f1ea733: task 11.1 and the Done when of S11 follow the owner's answer |
| F19 | docs | docs | fixed in f1ea733 |
| F20 | docs | docs | fixed in f1ea733 |
| F24 | unasked | owner, then test-first | fixed in d03fd82: a question answered by the agent becomes a question and an answer |
| F25 | openspec | docs | fixed in f1ea733 |
| F26 | openspec | owner, then docs | fixed in f1ea733: the two events not shown are recorded, with the log check |
| F29 | test_lock | owner | answered: keep the deletion |
| F30 to F33 | scenario_line | test-first | fixed in a84fc8f: each test names its scenario |
| F34 | retired_name | docs | fixed in f1ea733 |
| F35 | retired_name | docs | fixed in f1ea733 |

Commits of the round:

- a84fc8f test(context): cover the agent answer and the commit of a lead (Tests-For: verify)
- d03fd82 fix(context): convert an agent answer and name the commit of a lead
- f1ea733 docs(context): correct the stale ledger text and record the trial log

Questions to the owner, all three answered with the recommended option: keep the deletion of the old ledger's tests (q112), follow the spec for a question answered by the agent (q113), record the two hook events not shown and add the log check (q114).

Assumptions of the writers: the commit field of a lead is named `read_at`, as on a claim; a lead with a line and no `read_at` is still accepted, as the scenario "A lead is added" gives; the old `doubt` of a question answered by the agent goes into the answer's note.

Leads: the checks step of Ship reads checks only through `gh`, so with a remote that is not on GitHub it stops on a question (seen in the trial); an open question that carries a `doubt` still drops it at the conversion.

The whole suite passed after the fix commit and after the docs commit: 62 passed, 0 failed. The check passed before each commit: 11 checks, 0 failed.

Project rules: i2c.yaml repo.rules.commit, AGENTS.md ## Text rules
Check command: runner.py run check, passed

### Answers

- Answer: lock | 54fa41f46b7707936c3e7171feaeeb10123c85c9 | keep | maintainer/test_ledger.py, maintainer/test_ledger_card.py, maintainer/test_ledger_inbox.py, maintainer/test_ledger_skill.py | 2026-12-18T09:17Z

## Fix round

Round 2 of the verify run, after pass 2 (full, 5aa7603..5b3edda). Base: origin/context-leads.

| Finding | Check | Route | Outcome |
|---|---|---|---|
| F38 | code_review | owner, then test-first | fixed in e13d908: a lead whose file names a line is refused without `read_at` |
| F39 | docs | docs | fixed in e13d908: the resume table of the reference names `(<file> at <read_at>)` |
| F40 | decisions | owner, then test-first | fixed in e13d908: the doubt of an agent answer goes in the answer's `doubt`, never in `note` |
| F41 | decisions | docs | fixed in 860c64a: the design converts no run at work |
| F43 | openspec | docs | fixed in 43e6c5c and 860c64a: the delta spec and the interface sheet name `read_at` |
| F44 | openspec | docs | fixed in 860c64a: the proposal converts no run at work |
| F46 | unasked | owner, then test-first | fixed in e13d908, with F40 |
| F47 to F50 | scenario_line, fails_when_line | test-first | fixed in 43e6c5c: the two capture tests name their scenario and their wrong behaviour |

Commits of the round:

- 43e6c5c test(context): require the commit of a lead line and an answer doubt (Tests-For: verify; it also carries the spec edits of the owner's answers)
- e13d908 fix(context): refuse a lead line with no commit, keep an answer doubt
- 860c64a docs(context): convert no run at work and name the lead commit field

Questions to the owner, both answered with the recommended option: a lead whose file names a line needs its commit, and the spec example changes (q115); an answer gets an optional `doubt` field, as a decision has (q116).

Spec edits of the answers: context-leads (the refusal, two scenarios and the resume line with the commit), context-convert (the scenario An answer of the agent), context-log (the requirement An answer of the agent keeps its doubt apart from the owner's note).

Assumptions of the writers: a file names a line when it ends in `:<digits>`; the type files gain a key `required_when_matches` for a field that a pattern of another field makes required; the four lead fixtures with a line gained a `read_at`, or lost the line where the scenario prints `(<file>)`.

Leads: D211, D212 and D214 from pass 2; D215 from the trial (the writer of the result-gate guide typed the diff by hand).

The whole suite passed after the fix commit and after the docs commit: 62 passed, 0 failed. The check passed before each commit: 11 checks, 0 failed.

Project rules: i2c.yaml repo.rules.commit, AGENTS.md ## Text rules
Check command: runner.py run check, passed

## Fix round

Round 3 of the verify run, after pass 3 (full, 5aa7603..b59b9ae). Base: origin/context-leads.

| Finding | Check | Route | Outcome |
|---|---|---|---|
| F56 | decisions | test-first | fixed in ba50a49: the decisions print lists a question answered by the agent with a doubt under Least confident, and that doubt meets the refusal of no doubt |
| F57 | docs | docs | fixed in f65ee5c: the status line of the design note converts no run at work |
| F58 | docs | docs | fixed in f65ee5c: the converter part runs once per run at work when it resumes on the released plugin |
| F59 | openspec | test-first | fixed in 15158b0: the test of "A doubt on an answer of the agent" runs the decisions print too |
| F61 | code_review | test-first | fixed in ba50a49: a lead whose file names a range of lines (`:<first>-<last>`, `#L<line>`) needs `read_at` |

Commits of the round:

- 15158b0 test(context): cover a lead line range and the doubt of an agent answer (Tests-For: verify; it also carries the spec edits)
- ba50a49 fix(context): list an agent answer doubt and refuse a lead line range
- f65ee5c docs(context): say change 6 converts no run at work in the design note

No question to the owner: each finding fell under the answers q111, q115 and q116.

Spec edits: context-log (the decisions print lists the doubt of an answer of the agent under Least confident, with a scenario), context-leads (a range of lines needs `read_at`, with a scenario).

Assumptions of the writers: a doubt on an answer of the agent counts for the refusal "agent decisions hold no doubt"; the reason of a pattern rule comes from the type file (`required_reason`), which also closes the lead F52. The docs writer searched every line of the repo that names a run at work, outside the plans of changes 1 to 5, and corrected each one that said this change converted one.

Leads: D216 to D221 from pass 3.

The whole suite passed after the fix commit and after the docs commit: 62 passed, 0 failed. The check passed before each commit: 11 checks, 0 failed.

Project rules: i2c.yaml repo.rules.commit, AGENTS.md ## Text rules
Check command: runner.py run check, passed

## Fix round

Round 4 of the verify run, after pass 4 (full, 5aa7603..faf3c14), on the owner's answers after the third round. Base: origin/context-leads.

| Finding | Check | Route | Outcome |
|---|---|---|---|
| F67, F70 | docs, openspec | docs | fixed in 1289d01: the refusal sentence of the reference names every line form |
| F68 | docs | docs | fixed in 1289d01: LEDGER.md lists the doubt of an answer of the agent under Least confident |
| F69 | docs | docs | fixed in 1289d01: the hooks find the run through the event that names the session |
| F71 | openspec | docs | fixed in 1289d01: the interface sheet names every line form |
| F72 | openspec | owner, then docs | fixed in 1289d01: on the owner's answer, the design lets Least confident list a card that an answer of the agent with a doubt settled |
| F73 | unasked | owner | answered: kept, and written into the context-log spec (a doubt on an answer of the agent meets the refusal of no doubt) |
| F74 to F77 | code_review | docs | fixed in 1289d01: a lead keeps the glossary's meaning, and the note records a debt entry, a lead or a finding the owner kept |
| F78 | decisions | docs | fixed in 1289d01: the verify lead note of the context-skills spec holds `--read-at` when its file names a line |

Commits of the round:

- 1289d01 docs(context): match the lead rule and Least confident text to the code (it also carries the spec edits and the ledger entries of the answers)

Questions to the owner, after the third round, all four answered with the recommended option: fix the six stale places (q117); keep the doubt of an answer of the agent as a doubt for the refusal, in the spec (q118); keep a card with an agent doubt under Least confident, and change the design (q119); keep the glossary's word for a lead and word the note as a record of a debt entry (q120).

The trial record gained the end of run B: Build, Verify and Ship to the archive, with each answer in the Inbox.

Leads: D222 to D224 from pass 4.

The whole suite passed after the docs commit: 62 passed, 0 failed. The check passed before the commit: 11 checks, 0 failed.

Project rules: i2c.yaml repo.rules.commit, AGENTS.md ## Text rules
Check command: runner.py run check, passed

## Fix round

Round 5 of the verify run, after pass 5 (full, 5aa7603..ab9310f), on the owner's answers q121 to q125. Base: origin/context-leads.

| Finding | Check | Route | Outcome |
|---|---|---|---|
| F82 to F86 | code_review, decisions, openspec | docs | fixed in fc14a79: the word lead keeps the glossary's meaning in the context skill, the reference and the intro of change 5's leads spec |
| F88 | docs | docs | fixed in fc14a79: the reference holds a section on `context-convert`, and its list of parts not built yet is gone |
| F89 | docs | docs | fixed in fc14a79: the reference says the check script accepts `global.capture.proposals` under version 8 |
| F90, F91 | docs | docs | fixed in fc14a79: delta specs of setup-command and config-migration raise the current version to 8 |
| F92 | unasked | owner | answered: kept, and written into the context-convert spec (the fields of an old choice with no field in a decision stay as paragraphs of its reason) |
| F93 | unasked | test-first | fixed in b682e7d: a converted critical mark keeps its `criterion_from` |

Commits of the round:

- 78faa64 test(context): convert a critical mark by a criterion of the project (Tests-For: verify; it holds the spec edits and the ledger entries, and, by a slip of the session, not the test: the `git add` named a path that does not exist and staged nothing)
- f526ce4 test(context): add the test and fixture of a project criterion mark (Tests-For: verify; the test and the fixture that 78faa64 should have held)
- b682e7d fix(context): keep the criterion source of a converted critical mark
- fc14a79 docs(context): describe context-convert and raise the specs to version 8 (its title has 72 characters, one over the limit: the session counted it in the same call as the commit)

Failed checks of the round: the first docs pass named the old ledger files in the new converter section, so check j of the tree check and two tests that run it failed (56 passed, 6 failed). The fix was unstaged, a fresh docs writer reworded the section, and the whole suite then passed: 62 passed, 0 failed.

Questions to the owner, after the third round, all five answered with the recommended option: fix the lead wording (q121); fix the reference and the main specs at version 7 (q122); fix the converter bug test first (q123); keep the fold of a choice's fields into its reason, in the spec (q124); let the next pass read only the fix commits, with the mechanical checks in full (q125).

Leads: D225 to D228 from pass 5.

The check passed before each commit of the round: 11 checks, 0 failed.

Project rules: i2c.yaml repo.rules.commit, AGENTS.md ## Text rules
Check command: runner.py run check, passed

## Fix round

Round 6 of the verify run, after pass 6 (5aa7603..47ca456; the readers read only ab9310f..47ca456, as the owner answered in q125, and the mechanical checks ran on the whole change). Base: origin/context-leads.

| Finding | Check | Route | Outcome |
|---|---|---|---|
| F98 | code_review | past-commit | answered: the owner keeps fc14a79 as it is (q126) |
| F99, F102 | openspec, decisions | owner | fixed in a667f9e: the config-migration delta raises the requirement The step to version 7 to version 8 (q127) |

Commits of the round:

- a667f9e docs(context): raise the step to version 7 spec to version 8 (the spec edit and the ledger entries q126 and q127)

Questions to the owner, after the third round, both answered with the recommended option: keep the commit with the 72-character title (q126); fix the step to version 7 in the delta spec (q127).

Leads: D229 to D232 from pass 6.

The check passed before the commit of the round: 11 checks, 0 failed.

### Answers

- Answer: past | fc14a79d2672c4aad8352276d187c1d80582a4b1 | keep | title of 72 characters, over the commit title limit | 2026-12-18T11:25Z

Project rules: i2c.yaml repo.rules.commit, AGENTS.md ## Text rules
Check command: runner.py run check, passed

## Fix round

Round 7, at the stage Archive of Ship, after the push of 7aa82ac. A trial archive on a scratch copy of `openspec/` showed two blockers in this change folder; the owner answered both (q128, q129) and said no more rounds after this one.

| Blocker | Route | Outcome |
|---|---|---|
| The context-leads delta renamed the scenario "A status with a state a lead does not have", which the archive reads as a dropped scenario | owner | fixed in b9f80ac: the scenario stays beside "A status on a lead is refused", with a guard test of its own |
| The ledger-tool delta removes every requirement of its spec, which the archive refuses without a retire flag | owner | fixed in b9f80ac: `retire_capabilities: true` in `.openspec.yaml` |

Commits of the round:

- b9f80ac test(context): keep the drafted status scenario of a lead (Tests-For: verify; the spec edit, the retire flag and the ledger entries q128 and q129)

Questions to the owner, both answered with the recommended option: archive all six changes of the stack, in order, in one archive commit on this branch (q128); make both fixes, then a short verify pass and a review of the new commits (q129).

The leads tests passed after the edit: 23 tests, OK.

Project rules: i2c.yaml repo.rules.commit, AGENTS.md ## Text rules
Check command: runner.py run check, passed
