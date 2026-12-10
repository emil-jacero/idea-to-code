# Design

## Context

See `proposal.md` for the why. This file holds what shapes the how.

- **The stages today.** `skills/idea/SKILL.md` names two stages, the grill and the write stage. `docs/reference/idea.md` holds eight others: Intake, Facts, Decisions, Test design, Side work, Change design, Open points and records, Checks and gate. A spec holds those eight names, the table `PHASES` of `maintainer/check_tree.py` holds them too, and the stage map `diagrams/idea-stages.svg` draws them.
- **The ledger today.** An entry holds `opened_by`, and `ask` and `replace` take it as an option that may be left out. `choice` cannot take it. `replace` sets the old entry to `replaced` and touches no other entry. A choice holds no reason for an option that was not picked: none of the 79 choices in the six newest archived ledgers holds one. The tool writes no Markdown file. Its scopes are `product`, `architecture`, `program-design` and `flow`.
- **The plan today.** A slice block holds exactly four fields by the rule of `openspec/config.yaml`, which setup copies into each repo from `examples/openspec-config.yaml`. No script parses a slice block. The decisions stand in `design.md`, picked and merged by the agent.
- **What OpenSpec does with a new file.** `openspec validate --strict` passes on a change folder that holds `decisions.md`, and `openspec instructions apply` hands the writers of a build the proposal, the specs, the design and the tasks, and no other file. Both were run on OpenSpec 2.1.1; the findings are in `evidence/01-apply-context-files/` and `evidence/02-validate-with-decisions-file/`.
- **The limits.** When this plan was written, the reference documents had a limit of 19,166 words together and held 19,127; the limit went in the build, by the decision on the reference documents below. The planned change `runbook-road` edits `skills/ledger/ledger.py`, `skills/grilling/LEDGER.md`, `skills/grilling/RUN.md` and `maintainer/check_tree.py`.
- **This plan is in the old form.** The flow of today plans this change, so its slice blocks hold four fields and its decisions stand below, in this file. The block S11 came in the build, after the rule of the repo had changed, and holds the five fields. The first change that is planned after the release gets `decisions.md`.

## Goals / Non-Goals

**Goals:**

- The skill text of the Idea phase, its reference document, the table of the tree check and the stage map name the same eight stages.
- A replaced decision cannot leave a decision that rested on it unseen: the tool holds the write stage back until each one had a second look.
- Every settled decision of a design level stands in one printed file, under its level, and the file cannot differ from the ledger.
- A ledger from before, an archived change and a change that is planned and not built stay valid.

**Non-Goals:**

- No critical marks, no seam map, no interface sheet, no library check, no rule from an answer, no lists for docs. They are the second change of the Idea phase.
- No test list of a slice in the build. The build of today reads no `May affect` field; the change of the Build phase does.
- No conversion of the slice rule of an older repo.
- No command that edits the scope, the parent or the answer of a settled entry.

## Decisions

### The Idea phase goes from the most abstract level to the most concrete

The phase works through a design in four levels: Product design, Architecture design, Program design, then the slices. The owner stated it as a requirement of the review: each level builds on a settled level above it. Not chosen: the one grill of today, in which the levels are mixed and no file says which level a decision belongs to.

### The levels are called Product design, Architecture design and Program design

The stages of the phase and the sections of `decisions.md` carry these three names, with Slices and tests as the fourth level. The owner chose the names at the plan gate. The scopes of the ledger stay `product`, `architecture` and `program-design`, because every ledger of today holds those values, and the tool prints each scope under the section of its level. Not chosen: the short names Product and Architecture, which the first plan used.

### Two changes for the Idea phase, and this is the first

This change holds the stages and the ledger. The second holds the test strategy, Program design and the lists for docs. The owner chose the cut: the first half is what every later change rests on, and two smaller results are two reviews that can be read. Not chosen: one change of about twelve slices, the size of the largest change so far.

### A stop only where a decision is open

The phase stops for the owner where a decision needs the owner, and once at the plan gate. The owner chose it. A level with no open decision passes with no question. Not chosen: an approval after every level, which trains rubber-stamping, and a stop to show the cut before the files are written, which adds a stop to every run also when one cut exists.

### The test work is a part of the stage Slices and tests

The cut, the seam of each part and the tests that a slice may affect are one stage. The owner chose it: the cut and the seam are one decision, and both land in the same slice block. Not chosen: a stage for the tests before the slices, which picks a seam for a slice that does not exist yet, and a stage after them, which finds a slice that no seam can test one stage late.

### The first slice is the tracer bullet

Slice 1 is the thinnest behaviour that runs through every layer on real code, and each later slice adds one capability. The owner chose it, and asked for the rule as a text of its own. The rule states the target (every slice makes a scenario true) and names no cut by layer, so that the banned thing is not put into the attention of the agent. Not chosen: no rule, under which a cut by layer leaves no scenario true before the last slice, and a first slice of mocked parts, whose tests the second slice must replace.

### The ledger links its entries

Each entry names what it rests on, the tool marks what rests on a replaced entry, and the write stage waits until each marked entry had a second look. The owner chose it: the grill knows the link when it asks, and a tool check holds where a written rule gets skipped. Not chosen: the agent judging what a replacement means for the levels below, and a written rule to walk every lower level with no tool check.

### One file for the decisions, with a section for each level

The change folder gets `decisions.md`, with the sections Product design, Architecture design, Program design, and Slices and tests. The owner proposed the file. One file read from top to bottom is the hierarchy. Not chosen: level headings in `design.md` and `proposal.md`, a level line on each decision of the flat list, and a grouping at the plan gate only.

### The ledger tool prints the file

The tool prints every settled decision under its level, in the words of the ledger. It prints nothing into an archived change folder, by the rule that the tool has for an archived ledger; the owner kept this refusal after verify. The owner chose it: the file cannot drift from the ledger. Its price is the length, about 400 lines for a change the size of the last one. Not chosen: the agent as the writer, under which a decision goes missing or lands under another level (17 of 29 decisions of the last change were written out), and a frame by the tool with text by the agent, which needs a lint to hold two writers together.

### The file leaves out a decision that was asked again

A question that the build asks again with `ask` leaves the old entry settled, so the status alone does not say which of the two holds. The file prints the new decision and leaves out each entry that a settled entry replaces. Not chosen: a new status rule, by which the tool sets the old entry to replaced when the new one is settled. It changes what an answer does to another entry, and an older ledger would still print both.

### A table for each level first

Each level opens with a table of the columns Decision, Decided and By, and each decision follows with its answer as a quoted line. The owner chose this form over lines only: the table shows a whole level at a glance, and its last column points at the agent's own choices.

### A least-confident list, shown first at the plan gate

The agent marks the choices of its own that it most wants challenged, and the plan gate shows them first. The owner chose it over an outline of files and signatures: the locked tests at an agreed seam fix the public signatures already, and an outline would fix internal layout that the build finds out better.

### Each slice names the tests it may affect

The owner asked for it in the review: the plan says which existing tests a slice may break, so that the build and verify can run those tests and the whole suite less often. The field is `May affect`, a fifth line of the slice block after `Seam`, with the paths of existing test files or the word `none`. The build knows the new tests of a slice from its tests commit, so the plan names only tests that exist. Not chosen: a part of a `Tests` line after the new test files, which a script reads less easily.

### The rule of the repo decides on the new field

The example config of the kit and the config of this repo get the rule with five fields: this repo plans its next change with the newest rule of the kit, so the field is tried here first. A repo that was set up before keeps four fields until its owner copies the new rule, and the release notes say how. The owner chose it. A slice with no field behaves as today. Not chosen: a conversion of the old rule at the start of a step command, which is about one slice more and is built twice, because the topic of rules as structured data moves the rule again; and a field written in every repo whatever its rule says, which breaks a rule that the repo holds.

### The word idea names the parent of a first entry

`--opened-by idea` stands for an entry that the idea itself opened. The owner decided that the tool refuses an entry with no parent, and a word for the root keeps that rule with no exception. Not chosen: a first question that may leave the parent out, which brings back the case that is hardly filled in today.

### Every new entry needs a parent, and an old entry stays valid

`ask` and `choice` refuse a call with no parent. An entry that replaces another, written by `replace` or by `ask` with `--replaces`, takes the parent of the entry that it replaces, unless another is named. `check` accepts an entry with no parent, because archived ledgers and runs under way hold them. Choices are 79 of the 166 entries of the six newest ledgers, so a link on questions only would leave about half of the tree unlinked. Not chosen: a check that fails on every entry with no parent, which breaks every old ledger; and a parent of its own on a question that is asked again in the build, which a session would look up by hand for no gain. The step of the write stage that asks an open decision and records an open choice names `--opened-by` beside both commands: the second verify pass found that it named neither, so that a session which followed only that step met a refusal, and the owner had it corrected.

### A mark on the entries that the replaced entry opened directly

The tool writes the id of the replacing entry to the field `second_look` of each settled entry whose parent is the replaced entry. A decision that is replaced more than once is one decision: the mark also reaches each entry whose parent is an earlier entry of the same chain of replacements. The owner decided this after verify, which found that a replacement with the same answer, followed by one with another answer, left the entries below the first entry with no mark. `settled` lists a marked entry until it is kept or replaced. Each keep stays on record: `kept` is a list with one record for each keep, a new mark leaves the list as it is, and a later keep adds its record. The owner decided this after the second verify pass, which found that a new mark deleted the record of an earlier keep, against the rule of the ledger that nothing is deleted. The printed file shows the reason of the newest keep only, because that reason answers the newest replacement, and the ledger holds the earlier ones. An entry that is kept did not change, so what rests on it needs no look; an entry that is replaced by another answer marks its own children by the same rule. Not chosen: a mark at once on every entry below, at any depth, which asks for a look at entries whose parent stayed as it was; and a status back to `open`, which would take an answer away, and the spec of the tool says that no command changes the answer of a settled entry. A dropped entry gets no mark: it holds no decision.

### A mark only when the answer changes

A replacing entry that is settled with the same choice in the same words marks nothing. An answer of the owner that comes back and is given again changed nothing below it. Not chosen: a mark at every replacement, which would send each answer below back to the owner too, one level after the other. The marks are written in the call that settles the replacing entry, because a replacing question has no answer yet when it is written.

### An answer of the owner comes back to the owner

After a replacement, the agent looks again at its own choices, and an answer of the owner is asked again. The owner chose it: an answer of the owner is never carried over by the agent alone. Not chosen: the agent looking at all of them, and every marked entry going back to the owner, which asks many questions on points that were left to the agent the first time.

The way back is a question that replaces the answer, with the same options and the earlier answer as the recommended choice. It goes through the cards and the pull of the Inbox as every question does. The tool refuses `keep` on an answer of the owner, and settles an entry that replaces an owner's answer only by the owner or as delegated. No archived ledger holds a replacement of an owner's answer by the agent (0 of 21), so the refusal breaks no use of today. Not chosen: a keep command on the owner's word, which needs a new way to ask and to pull.

### A reason for each option that was not picked

`choice` takes `--con` for an option and refuses a call with more than one option when an option that was not picked has none. It also refuses a `--con` for the picked option, because a worry about the pick is a doubt and has its own command, and two `--con` for one option, because a record should lose no text silently. The owner kept both refusals after verify. The printed file shows for each decision what was not chosen and why, and a choice holds no such reason today. A choice that a written rule settles has one option and needs none. Not chosen: a file that prints the other options with no reason.

### A doubt marks a least-confident choice

A new command, `doubt`, writes one sentence on a settled choice of the agent: what could make the choice wrong. A choice with a doubt is on the list. The command stands apart from `choice` because the list is a ranking over all choices, which the agent can make only at the end of Program design, and because a refine of an older change must be able to name its doubts. `decisions` refuses to print when the agent made choices and none holds a doubt: among several choices one is always the least sure, so an empty list means that the ranking was skipped. The print at a later write of the ledger does not refuse, so that an answer in the build is never lost to a missing doubt: the list then says that no choice holds one. Every settled entry that the agent answered counts as a choice of the agent, and takes a doubt too: a replacing entry that the agent settles, and a question that the agent answered itself. The owner widened this after the second verify pass, which found that the tool took a doubt on such a question while the spec named only `choice` and `replace`: for the list it matters who decided, not which command wrote the entry. The text of the stage caps the list at five. Not chosen: a level, low or high, and a rank from 1 to 5, which say that the agent is unsure and not what to challenge.

### A scope for the level Slices and tests

The scope `slices` takes the cut and each seam. The tool sorts an entry by its scope, so with no scope of its own the cut and the seams would print under Program design. Not chosen: the scope `program-design`, which a seam has today.

### The file is printed again at each write

Once `decisions.md` stands beside the ledger, each command that writes the ledger prints it again in the same call, and `check` fails on a file that differs from the print. The build writes the ledger too, so a print at each write leaves no time in which the file is stale, and the skills of the build need no new rule beyond the commit. Not chosen: a print by its own command only, with a rule of the skills to run it after a write. A ledger with no file beside it gets none, so an older change folder stays as it is.

### One line in the design file

`design.md` keeps its `## Decisions` heading, with one line that names `decisions.md`. Each decision then has one home, and OpenSpec's own template, which writes that heading, is departed from least. Not chosen: the decisions in both files, of which one goes stale, and no heading.

### Both briefs name the decisions file

Where the change folder holds `decisions.md`, the brief of the test writer and the brief of the code writer hold its path, and the brief of the test writer hands on the `May affect` line. OpenSpec hands a writer four kinds of file and no other. Without the path, a code writer would not see the decisions of Architecture design and Program design between this release and the change of the Build phase. Not chosen: leaving the briefs as they are until that change.

### Where the text of the stages lives

- `skills/idea/SKILL.md` holds Intake and Facts, names the eight stages and points at the two files below.
- `skills/idea/LEVELS.md`, a new file, holds the four levels: the order, the parent and the scope of each entry, the second look, side work as a branch, the least-confident marks, and the stage Slices and tests.
- `skills/grilling/CUT.md`, a new file beside `SEAM.md`, holds the rule of the cut.
- `skills/idea/WRITE.md` holds the stages Write, and Checks and gate.

A session reads each file when its stage starts. Not chosen: one file with all eight stages, which holds the write stage in view during the grill and tempts the agent to rush the levels.

### The name of a change is checked at Intake

Before the run folder is made, the session checks the name against the active change folders and the branches. A clash is one question: refine that change, or take a new name. Today the question is asked in the write stage, after the branch is made. Not chosen: the question in the write stage, moved before the branch, which still finds a clash after the whole grill.

### The reference documents take the eight stages, and their word limit goes

`docs/reference/idea.md` gets the stages of the skill, with Side work as a part of the text and no stage. The open note on the test strategy moves to the stage Slices and tests and stays open, because the test strategy comes with the second change. The table of the tree check, the overview, the stage map and the links to the renamed sections follow. The plan first kept the limit of 19,166 words that the tree check held for the reference documents. In the build, the documents with both of their examples did not fit under it, and the owner decided: the reference documents have no word limit. So the tree check counts no words of them, and the limit goes out of the spec. A skill keeps its size limit: the plugin validator refuses a `SKILL.md` whose body holds more than 24,000 bytes. Not chosen: the limit kept, with content cut from the documents; a raised limit of 20,000 words, which is still a hard limit.

### A refine goes on at the level of the replaced decision

A refine after a design flaw replaces the decision that the flaw names, and its grill goes on at the level of that decision. The marks say what must be looked at again, so the refine asks nothing above that level. Not chosen: the start of the grill, as today.

The build gives the entry of a design flaw its parent: the decision of the plan that the flaw puts in question, or the idea when the flaw names none. The refine reads the level from that parent. Not chosen: always the idea, after which the refine finds the decision again from the text of the flaw.

### The release is marked as breaking

`ask` and `choice` refuse a call with no parent, `choice` refuses a call with no reason for an option that was not picked, and the form of a change folder changes. The owner-gate skill counts a command flag and a file format as a public contract. The pull request names the three breaking points.

### Four test seams

- **The ledger tool: its command line,** run on a temporary run folder. The owner chose it: a session meets the tool only there, and the 264 tests of the tool stand there. Not chosen: the functions inside the tool, which miss the parsing of the options, the exit codes and the written file.
- **The skill text: each file, read by a test** that checks that a sentence holds the words of a rule and that one rule stands before another. The owner chose it. It proves that a rule is written, not that it is followed. Not chosen: a run of an agent on a sample repo, which costs tokens, differs from run to run, and has no test in the repo today.
- **The reference documents: the tree check, run on a copy of the repo tree.** The owner chose it: the specs of the documents state every scenario so. Not chosen: the documents read by a test, which misses that the check before a commit fails on a wrong tree.
- **The stage map: the map file, parsed by a test** and compared with its document. The owner chose it: the 7 tests of the stage maps stand there, and one of them changes. Not chosen: a tree check that is taught to parse drawings.

### Eleven slices, by capability

Five slices of the ledger tool, four of the skill text and one of the reference documents, as the owner approved the plan. An eleventh came in the build, from an answer of the owner: it takes the word limit of the reference documents out of the tree check. Each makes its own scenarios true at one seam and leaves the tests green. The tool comes first because the text of the skills names its commands, and the documents come last because a spec holds the stage names and the tree check compares the documents with one table. Not chosen: a cut by file, which leaves the example lines of the ledger skill failing between two slices because a test runs them, three slices, one for each seam, which puts about fifty scenarios of the ledger tool into one tests commit; and eight slices, with the print and its checks in one slice and every rule of the levels in another, which gave two slices of about twenty scenarios each.

## Risks / Trade-offs

- [No check guards the size of the reference documents] → The owner reads the documents at the result gate, and a writer of documents is told to add no text that repeats. A skill keeps its limit.
- [A second look reaches only the entries that the replaced entry opened directly] → An entry can rest in substance on an entry two levels up, and the ledger holds one parent for each entry. The step by step marks find such an entry only when the entry between them is replaced too. The plan gate shows this choice among the least sure.
- [A forced doubt can be an empty phrase] → A small change with two plain choices must still name a doubt. The text of the stage asks for what could make the choice wrong, and the plan gate shows the result.
- [The tests of the ledger call `ask` and `choice` with no parent, most of them through two helpers] → The tests commit of the first slice gives the helpers and each direct call a parent. The code commit then makes them pass again.
- [The tree check holds fixed phrases of the skill files] → A slice that rewrites a skill file moves or rewrites the phrases of that file in the tree check in the same commit, so that the check before the commit passes.
- [A session with an older text of a skill in its context gets exit 1] → The message of the refusal names the missing option and its two forms.
- [The field `May affect` is written and not yet read] → A wrong path is found by no check until the change of the Build phase. The write stage names only test files that exist.
- [`runbook-road` edits the same files] → The change that merges second is rebased, and its plan is checked again by its claims.
- [The word tracer bullet stands once more in the kit] → The tdd skill uses it for every slice of work outside a plan. A writer of a build gets its slice from its brief, so the two do not meet.

## Slices

### S1: Every new entry names its parent

Delivers: the ledger-tool scenarios A question with no parent is refused, A first question names the idea, A choice names its parent, A choice with no parent is refused, A parent that is no entry, A replace with no parent named, A replace with a parent of its own, A question asked again takes the parent, A ledger from before still passes the check, A ledger whose first entry names the idea, A parent that no entry holds, A question with both predictions.
Seam: the command line of `skills/ledger/ledger.py`, run on a temporary run folder
Depends on: none
Done when: the twelve scenarios pass, and the example lines of `skills/ledger/SKILL.md` run in order with a parent on each new entry

### S2: A second look after a replacement

Delivers: the ledger-tool scenarios Another answer marks the entries below, Only the entries that the replaced entry opened are marked, The same answer marks nothing, The mark comes with the answer, A marked choice is kept, A keep with no mark, A keep of an answer of the owner, The agent settles the replacement of an owner's answer, The owner answers again, The owner delegates the answer, An entry waits for a second look, A kept entry no longer waits.
Seam: the command line of `skills/ledger/ledger.py`, run on a temporary run folder
Depends on: S1
Done when: the twelve scenarios pass, and `settled` exits 0 again after each marked entry of a ledger is kept or replaced

### S3: A choice with its reasons and its doubt

Delivers: the ledger-tool scenarios A choice with its reasons, A choice with no reason for an option not picked, A choice of one option by a rule, A choice of the agent, A doubt on a choice of the agent, A doubt on an answer of the owner, A doubt on a choice by a rule, A seam with the scope of the slices, An unknown scope.
Seam: the command line of `skills/ledger/ledger.py`, run on a temporary run folder
Depends on: S1
Done when: the nine scenarios pass

### S4: The printed decisions file

Delivers: the ledger-tool scenarios Every settled decision stands in the file, The file names no id, A decision that was asked again, A level opens with its table, A seam stands under Slices and tests, A level with no decision, A decision shows what was not chosen, A choice of the agent shows its reasons, A kept decision shows why it was kept, The least-confident choices come first, Choices with no doubt, A ledger with no choice of the agent, A decision changed in the build, No section for the build in a plan.
Seam: the command line of `skills/ledger/ledger.py`, run on a temporary run folder
Depends on: S2, S3
Done when: the fourteen scenarios pass

### S5: The decisions file follows the ledger

Delivers: the ledger-tool scenarios A write prints the file again, A write that leaves no doubt, A hand edit of the decisions file, A ledger with no decisions file, An id in the decisions file.
Seam: the command line of `skills/ledger/ledger.py`, run on a temporary run folder
Depends on: S4
Done when: the five scenarios pass, and `check` exits 0 on a folder right after `decisions` has printed its file

### S6: The eight stages of the Idea phase

Delivers: the idea-phase scenarios The skill names the eight stages, The levels in order, A level with no open decision makes no stop, Research from the level Architecture design, The name is taken by an active change, The name is free, The write stage asks no name question; and the question-ledger scenarios A question that an answer opened, A seam has the scope of the slices.
Seam: the text of `skills/idea/SKILL.md`, `skills/idea/LEVELS.md`, `skills/idea/WRITE.md` and `skills/grilling/SEAM.md`, read by a test
Depends on: S1, S3
Done when: the nine scenarios pass, and the tree check passes on the repo

### S7: The second look, the doubts and the refine

Delivers: the idea-phase scenarios A lower level finds an upper decision wrong, A marked entry holds the write back, The agent made choices of its own, Every decision was the owner's, A design flaw at the level Architecture design; the question-ledger scenarios A choice of the agent is kept, A marked choice holds the write back, An answer of the owner goes back to the owner, The same answer ends the second look; and the slice-build scenarios A flaw in a decision of the plan, A flaw that names no decision.
Seam: the text of `skills/idea/SKILL.md`, `skills/idea/LEVELS.md`, `skills/idea/WRITE.md` and `skills/slice-build/FAILURES.md`, read by a test
Depends on: S2, S3, S6
Done when: the eleven scenarios pass, and the tree check passes on the repo

### S8: The cut and the tests that a slice may affect

Delivers: the idea-phase scenarios The first slice crosses every layer, A slice makes a new scenario true, A change of one slice, The cut, then the seams, A repo whose rule names the field, A repo with the older rule, The example config names the field; and the slice-build scenarios A slice with the field, A slice without the field.
Seam: the text of `skills/grilling/CUT.md`, `skills/idea/LEVELS.md`, `skills/idea/WRITE.md`, `skills/slice-build/SKILL.md`, `skills/slice-build/BRIEFS.md`, `examples/openspec-config.yaml` and `openspec/config.yaml`, read by a test
Depends on: S6
Done when: the nine scenarios pass, and the tree check passes on the repo

### S9: The write stage, the plan gate and the briefs

Delivers: the question-ledger scenarios The plan commit holds the decisions file, An answer in the build changes the file, The design names the decisions file; the idea-phase scenarios A guided review of a plan, A summary in the chat; and the slice-build scenarios A change folder with a decisions file, A change folder from before.
Seam: the text of `skills/idea/WRITE.md`, `skills/owner-gate/SKILL.md`, `skills/slice-build/SKILL.md`, `skills/slice-build/BRIEFS.md` and `skills/grilling/LEDGER.md`, read by a test
Depends on: S5, S6
Done when: the seven scenarios pass, and the tree check passes on the repo

### S10: The reference documents and the stage map

Delivers: the workflow-docs scenarios Each phase document holds its stages in order, A stage list out of order fails check_tree.py, The conditional stages name their condition, Only the conditional stages are dashed, A stage map names every stage in order, The stage Slices and tests holds the Open note, A stage Slices and tests without the Open note fails check_tree.py.
Seam: `maintainer/check_tree.py`, run on a copy of the repo tree; and for the stage map, `diagrams/idea-stages.svg`, parsed by a test and compared with `docs/reference/idea.md`
Depends on: S7, S8, S9
Done when: the seven scenarios pass, and the tree check passes on the repo

### S11: The reference documents have no word limit

Delivers: the workflow-docs scenarios The reference documents link to the owning skill files, A link to a missing skill file fails check_tree.py, A link to a missing heading fails check_tree.py, Reference documents of any size pass check_tree.py.
Seam: `maintainer/check_tree.py`, run on a copy of the repo tree
May affect: `maintainer/test_reference_docs.py` (the test of the documents at the baseline size) and `maintainer/test_reference_set.py` (the count of the words of the real documents)
Depends on: S10
Done when: the four scenarios pass, the tree check passes on the repo, and `maintainer/check_tree.py` counts no words of the reference documents
