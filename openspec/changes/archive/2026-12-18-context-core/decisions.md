# Decisions

The ledger tool printed this file from questions.yaml. Do not edit it: the next print writes it again.

## Least confident

### How the proposer and the transcript net reach a model

> A subprocess of claude -p with a small model, named by an environment variable so tests use a stub; with no such command (agy, or claude missing) the proposer records once that it is off

**Doubt:** In agy the proposer is off, so likes and corrections said there are never proposed.

### Which Inbox threads the reader captures

> Only threads that a run has linked with an event of the kind thread; the reader writes each derived record into the log of that run

**Doubt:** A comment you make in a thread that no run linked, such as a general thread, is not captured at all.

### How does this run write several changes?

> This run writes the design once (a design document for the whole system) and one change folder for each of the six changes, each on its own branch stacked on the one before; one plan gate covers all six; the ledger moves into the folder of change 1, and the others name it

**Doubt:** The write stage and the plan gate are made for one change; six folders and a stacked branch chain may strain both, and a refine of change 1 ripples through five branches.

### The record types of the first release

> question, answer, decision, claim, want, like, correction, lead, artifact, interaction (reaction, comment, annotation, verdict), event (started, ended, stopped, autonomy, rename, thread), proposal, confirm, status, critical

**Doubt:** Fifteen types at once may be more than the first release can build and test well.

### The config key for model proposals

> global.capture.proposals with confirm (the default: proposed records wait for the phase-end batch), direct (they count at once, marked as by model) or off (no proposer); it needs the next free config version, 6 or later at the reconcile pass

**Doubt:** The config session may reshape global keys before the reconcile pass, so the key's name and version may move.

## Changed in the build

### When should the live headless trial of the capture hooks run, now that verify of change 4 ran no real model, session or Inbox?

- **Before:** Seam of the capture hooks: Each hook script fed stdin JSON fixtures recorded in the hooks prototype, including message text with shell characters; plus one live headless trial at verify
- **Now:** In change 6's whole live run (its section 11), when the skills write the session event
- **Decided by:** owner

### Where does a lead live after its run ends, now that the Verify change keeps a debt list?

- **Before:** Where does a lead live after its run ends?: In the project log, with a printed list in the repo that the tool updates; a lead can be sent to the tracker as an issue when you choose
- **Now:** The debt list is the one list; every debt entry that Verify makes also gets a note with no status in the run's log; change 6 removes change 5's leads list, lead cards, lead states, issue text and docs/leads.md
- **Decided by:** owner

### Where does the printed list of leads live in the repo, now that the debt list is the one list of leads?

- **Before:** Where the printed list of leads lives in the repo: docs/leads.md, printed by the tool from every run's log of the project: open leads first, each with its run, phase, file and status; the Verify end report lists the leads of its run for the owner to choose
- **Now:** Nowhere: the debt list is the list, shown by the Debt skill; change 6 writes no docs/leads.md and removes change 5's leads print
- **Decided by:** owner

### Who commits the printed list of leads, now that there is none?

- **Before:** Assumption: who commits the leads print: Verify prints and commits docs/leads.md at its end, with its report
- **Now:** No one: Verify commits no list of leads; it writes a note of each debt entry in the run's log
- **Decided by:** owner

### Seam of the skill text

- **Before:** Unit tests that read the skills for the new commands and for no old ledger.py call, plus one live trial of a whole run at the reconcile pass
- **Now:** Not proven by a test: the skill-text slices are text-only slices, checked by verify's reader and the live trial of a whole run; one tree-check rule refuses any kit file that names the old ledger tool or its files, as check i does for the old config keys, tested by running the check on a scratch tree
- **Decided by:** owner

## Product design

| Decision | Decided | By |
| --- | --- | --- |
| What does the new ledger and log system cover? | The whole capture system in this change | owner |
| What is the rebuild for, first, when the two aims pull apart? | Capture more: every comment, reaction and correction you make | owner |
| What happens to the ledgers that exist when the new system lands? | Convert the runs at work, once, at the reconcile pass; archived ledgers stay as they are, as frozen records | owner |
| How does this change live beside the Build change, which edits the old ledger.py? | Build goes ahead as planned on the old tool; this change takes its features into the new design and ports the skills' calls at the reconcile pass | owner |
| What counts as a mention of an artifact, for the metadata log? | Attachments, URLs and paths, plus artifacts named outside the Inbox: commits, pull requests, claude.ai artifact links in session transcripts | owner |
| Which decisions of an agent must be recorded? | Every such choice, plus a hook that finds the decisions an agent did not record, in the transcript | owner |
| Does idea-to-code require Plannotator, with the switch global.plannotator removed? | Keep the switch; the log does not depend on Plannotator: in the chat the agent records the answer, and only reactions and annotations are missing | owner |
| Does a record that a model proposes need your yes before it counts? | It stays proposed until you confirm it in one batch at the end of a phase, where you may change its type or drop it | owner |
| Why record everything? | Recording everything is the prerequisite for a later skill that analyses the records and learns from them, so that future runs improve | owner |
| Does the run folder keep the raw Plannotator thread? | Yes: the whole thread, raw, is kept in the run folder, for the future Analyse and Learn system | owner |

### What does the new ledger and log system cover?

> The whole capture system in this change

**Why:** I am not sure i want one tool for all of it but i want to cover it all. This is called External Context and I rely on it heavily to make sure information is not lost during the sessions.

**Not chosen:**

- The log of the capture system as the core: questions, run events and your Inbox answers, comments and reactions now; hooks, search and outputs later: A bigger change than a cleanup; the form must leave room for record types that are not built yet
- Today's ledger and run log, rebuilt smaller; capture stays a later change: The form is rebuilt twice: once now, again when capture comes

---

### What is the rebuild for, first, when the two aims pull apart?

> Capture more: every comment, reaction and correction you make

**Why:** I also want to redesign the tooling to be more generalized and expandable in the future if possible

**Not chosen:**

- Smaller: fewer fields, fewer commands, fewer words of rules for agents: Capture waits
- A small core that grows by record types, not by fields: A record type is a public contract: adding one needs a spec and tests each time

---

### What happens to the ledgers that exist when the new system lands?

> Convert the runs at work, once, at the reconcile pass; archived ledgers stay as they are, as frozen records

**Why:** recommendation: Archived ledgers have no reader today; the runs at work are the only ones that must go on.

**Not chosen:**

- Convert every ledger, archived ones too: Rewrites committed history in about 15 archived changes
- The new tool reads both forms for ever: The old form's rules stay in the code and the tests for ever

---

### How does this change live beside the Build change, which edits the old ledger.py?

> Build goes ahead as planned on the old tool; this change takes its features into the new design and ports the skills' calls at the reconcile pass

**Why:** Lets Design and build the ledger change in parallel but then if it finishes before SHIP we will wait. When ship finishes we run a pass to make sure we will not break any future changes and merge this change. This allows us to work in parallel.

**Not chosen:**

- Build's ledger edits move into this change; Build calls the new tool: Reopens a finished grill, and ties Build's release to this change
- This change waits until Build is written, then designs on top: This change stalls for days; you asked for parallel work

---

### What counts as a mention of an artifact, for the metadata log?

> Attachments, URLs and paths, plus artifacts named outside the Inbox: commits, pull requests, claude.ai artifact links in session transcripts

**Why:** I want to keep track of all of them, if it is not to complicated

**Not chosen:**

- Attachments, plus every URL and file path written in a message, by you or an agent: A parse finds false hits (an example path in a code block); each record keeps the message it came from, so it can be checked
- Attachments only: A link you paste is lost

---

### Which decisions of an agent must be recorded?

> Every such choice, plus a hook that finds the decisions an agent did not record, in the transcript

**Why:** recommendation: Skill text alone misses some choices, as the capture design says of likes and corrections; the hook is the net, and its prototype is already planned.

**Not chosen:**

- Every choice between options that a later session or reviewer could need, in every phase, written by the agent through the tool when it makes it: Rests on agents following the rule; the test is what a later session needed and did not find
- Only choices in the Idea phase, as today: Build and Verify choices stay lost

---

### Does idea-to-code require Plannotator, with the switch global.plannotator removed?

> Keep the switch; the log does not depend on Plannotator: in the chat the agent records the answer, and only reactions and annotations are missing

**Why:** Add a card to plannotator so i can remove it later

**Not chosen:**

- Require Plannotator: remove the key; setup checks that Plannotator is installed and the Inbox is on; the chat path leaves the skills: A public plugin needs a third-party tool; a config key is removed (version 6 and a migration step); the agent still records chat answers, so the ledger keeps that path anyway
- Keep the switch for now and decide at the reconcile pass, with the config redesign merged: The design carries both until then

---

### Does a record that a model proposes need your yes before it counts?

> It stays proposed until you confirm it in one batch at the end of a phase, where you may change its type or drop it

**Why:** This should be a config option in i2c.yaml. probably a global config.

**Not chosen:**

- It counts at once, marked as made by a model; you may correct it later: Wrong types and doubles enter the log, and later agents read them as true
- Model proposals are kept only as raw notes, never as records: Unasked likes and corrections are not usable records

---

### Why record everything?

> Recording everything is the prerequisite for a later skill that analyses the records and learns from them, so that future runs improve

**Why:** This overhaul and the fact that i want to record everything is a prerequisite for building a skill to Analyse and Learn so that future runs are improved. So that is Why I want to record all this data.

---

### Does the run folder keep the raw Plannotator thread?

> Yes: the whole thread, raw, is kept in the run folder, for the future Analyse and Learn system

**Why:** I want to store the whole plannotator thread raw in the run folder as well. This will be used by the future Analyse & Learning system.

---

### Critical behaviours

| Behaviour | Criterion | Why | Marked by |
| --- | --- | --- | --- |
| The log keeps every record written | lost-data | A lost or corrupted append loses a decision or an answer that a resumed session needs. | agent |
| The Inbox reader stops on an unknown Plannotator format | lost-data | A reader that guesses on a changed format writes wrong answers into the log without a sign. | agent |
| Artifact and message records keep no private content in the repo | security | The repo is public, and owner messages, transcripts and attachments hold private text and paths. | agent |
| Capture hooks pass message text to a model without running it | security | Hook scripts take text from outside (messages, transcripts) and hand it to a command. | agent |
| The record format and the commands of the tool | public-contract | Every phase skill, other tools and old runs rely on the record fields, the commands and their exit codes. | agent |
| The converter keeps every entry of an old ledger | lost-data | A dropped or changed entry loses an owner decision of a run at work. | agent |

## Architecture design

| Decision | Decided | By |
| --- | --- | --- |
| Where does the capture of your Inbox activity read from? | Read Plannotator's own log, through one small reader that checks the record version; and ask Plannotator for a documented feed that later replaces the reader | owner |
| Where do the records live, and what is committed to the repo? | All records in a project log outside the repo (one folder per project, a file per run); the write stage commits only a print of the decisions and the leads | owner |
| What form does the log take on disk? | Append-only JSONL: one line per record, each line with the type and the version of its type; the state is read by replaying the lines | owner |
| How many tools make up the system? | One shared core library (the record form, the log, the checks) and a small command per part, each in its own file | owner |
| Seam of the core library | Its Python API, in unit tests on temporary folders: append, replay, type check, a torn last line, two writers at once | agent |
| Seam of the record command | Its command line on a scratch run folder: each record type, the refusals with exit 1 and 2, the output an agent reads | agent |
| Seam of the Inbox reader | Its command line against fixture copies of Plannotator's JSONL (field names only, made-up text), with a v2 line and a deleted thread; plus the real Inbox in a scratch data folder where Plannotator is installed | agent |
| Seam of the proposer and the transcript net | Their command line with a stub model command named by an environment variable; model quality is an evaluation on the labelled set of the prototype, run by hand, not a test | agent |
| Seam of the artifact extractor | Its command line on fixture Inbox lines, a fixture transcript and a scratch git repo | agent |
| Seam of the search | Its command line on a fixture corpus with known repeat groups, with the stub model for the rerank | agent |
| Seam of the prints | Their command line on fixture logs, compared with expected files: decisions, leads, resume summary, phase-end batch cards; each print checked for no home path and no message text beyond the owner quotes it is meant to show | agent |
| Seam of the outputs | The command line that applies the owner's answers of a phase-end batch to confirmed records and writes the drafts of rule, check, decision record or glossary term into the run folder | agent |
| Seam of the config key | The command line of check_config.py on fixture i2c.yaml files, as the config tests do today | agent |
| Gap: what proves the state of a pull request or issue that an artifact mention stamps? | A stub gh command named by an environment variable in the extractor's tests; the real gh is not reached by any test | agent |
| Which parts make up the capture system? | Core library (record form, type registry, append and replay, checks); record command; Inbox reader; capture hooks; proposer (owner messages and the transcript net); artifact extractor; search; prints (decisions, leads, resume, phase-end batch); outputs (rule, check, decision record, glossary from confirmed records); converter of old ledgers; config key; skill text | agent |
| Seam of the converter | Its command line on copies of the old ledgers of the runs at work at the time of the reconcile pass | agent |
| When should the live headless trial of the capture hooks run, now that verify of change 4 ran no real model, session or Inbox? | In change 6's whole live run (its section 11), when the skills write the session event | owner |
| Where does a lead live after its run ends, now that the Verify change keeps a debt list? | The debt list is the one list; every debt entry that Verify makes also gets a note with no status in the run's log; change 6 removes change 5's leads list, lead cards, lead states, issue text and docs/leads.md | owner |
| Where do the ledger.py commands name, thread, part and block go when the old ledger is removed? | Port them into the context commands: the thread and the part as event records, the name check and the box of the pull request as context commands, with MODIFIED deltas of the four specs and a task in S5 | owner |
| How is the seam of the skill text proven, now that the suite holds no word test? | As a, plus one tree-check rule in check_tree.py that refuses ledger.py, questions.yaml and run.yaml under skills/, hooks/ and docs/reference/ (converter and migration notes allowed), tested by planting a string in a scratch tree | owner |
| Seam of the skill text | Not proven by a test: the skill-text slices are text-only slices, checked by verify's reader and the live trial of a whole run; one tree-check rule refuses any kit file that names the old ledger tool or its files, as check i does for the old config keys, tested by running the check on a scratch tree | owner |

### Where does the capture of your Inbox activity read from?

> Read Plannotator's own log, through one small reader that checks the record version; and ask Plannotator for a documented feed that later replaces the reader

**Why:** QUestion: Because we allow with plannotator and without, we need to support both options in the ledger. Should we remove the option to opt out of plannotator? It seems simpler to focus on one

**Not chosen:**

- Only the documented ways: the thread read and export-decisions: Reactions and file annotations stay out of reach as fields; comments arrive only as text inside your reply
- A wrapper around every Inbox call, writing our own log: It cannot see your side at all: your replies reach the session by another path (research of 7 December)

---

### Where do the records live, and what is committed to the repo?

> All records in a project log outside the repo (one folder per project, a file per run); the write stage commits only a print of the decisions and the leads

**Why:** should be placed in <home>/.i2c/runs/<project>/<run>

**Not chosen:**

- All records committed in the repo, under one folder: Private text in a public repo; every capture is a commit
- As today: each run's ledger committed with its change; everything else outside: Records are split over two places, and the search must read both

---

### What form does the log take on disk?

> Append-only JSONL: one line per record, each line with the type and the version of its type; the state is read by replaying the lines

**Why:** recommendation: Append-only is what lost-data needs and what growth by types needs; the prototypes read Plannotator's JSONL without trouble.

**Not chosen:**

- YAML rewritten by the tool, with the hash, as today: Every write rewrites the file; schema steps break old files
- A SQLite database per project: A binary file; harder to diff, to repair and to read from skill text

---

### How many tools make up the system?

> One shared core library (the record form, the log, the checks) and a small command per part, each in its own file

**Why:** recommendation: It is the general, extensible tooling you asked for, without one file that grows without end.

**Not chosen:**

- One command with a subcommand group per part: Grows into one large file again, as today
- Separate tools, each with its own copy of the record form: The record form drifts between tools

---

### Seam of the core library

> Its Python API, in unit tests on temporary folders: append, replay, type check, a torn last line, two writers at once

**Why:** The lost-data mark needs crash and concurrency cases that no command line can set up; catches a lost or doubled record, misses how a command reports it.

---

### Seam of the record command

> Its command line on a scratch run folder: each record type, the refusals with exit 1 and 2, the output an agent reads

**Why:** The commands and exit codes are a public contract; catches what agents call, misses nothing the core tests do not hold.

---

### Seam of the Inbox reader

> Its command line against fixture copies of Plannotator's JSONL (field names only, made-up text), with a v2 line and a deleted thread; plus the real Inbox in a scratch data folder where Plannotator is installed

**Why:** The owner chose fake and real-where-installed for the Inbox in run-ladder (D11); catches a format change and a wrong record, misses releases newer than the fixtures.

---

### Seam of the proposer and the transcript net

> Their command line with a stub model command named by an environment variable; model quality is an evaluation on the labelled set of the prototype, run by hand, not a test

**Why:** Catches the flow (proposed status, owner quote kept, no double of a ledgered answer), misses the quality of the model, which no test can lock.

---

### Seam of the artifact extractor

> Its command line on fixture Inbox lines, a fixture transcript and a scratch git repo

**Why:** Catches each kind, normalisation and the existence stamp, misses forms not in the fixtures.

---

### Seam of the search

> Its command line on a fixture corpus with known repeat groups, with the stub model for the rerank

**Why:** Catches ranking and the may-repeat output, misses real recall, which the prototype measured.

---

### Seam of the prints

> Their command line on fixture logs, compared with expected files: decisions, leads, resume summary, phase-end batch cards; each print checked for no home path and no message text beyond the owner quotes it is meant to show

**Why:** The prints are what the repo commits and what a resumed session reads; catches content and the privacy mark, misses layout taste.

---

### Seam of the outputs

> The command line that applies the owner's answers of a phase-end batch to confirmed records and writes the drafts of rule, check, decision record or glossary term into the run folder

**Why:** Catches which record becomes which output, misses the quality of the drafted text.

---

### Seam of the config key

> The command line of check_config.py on fixture i2c.yaml files, as the config tests do today

**Why:** Catches an unknown value and the default, misses nothing the key does.

---

### Gap: what proves the state of a pull request or issue that an artifact mention stamps?

> A stub gh command named by an environment variable in the extractor's tests; the real gh is not reached by any test

**Why:** The gap check found that the extractor seam reaches GitHub through gh; a stub stands in for that outside system.

---

### Which parts make up the capture system?

> Core library (record form, type registry, append and replay, checks); record command; Inbox reader; capture hooks; proposer (owner messages and the transcript net); artifact extractor; search; prints (decisions, leads, resume, phase-end batch); outputs (rule, check, decision record, glossary from confirmed records); converter of old ledgers; config key; skill text

**Why:** Each part matches one answer of the owner: the core and one command per part, the Inbox reader, the hooks and the proposer, the artifacts, the leads print, the converter and the config option.

---

### Seam of the converter

> Its command line on copies of the old ledgers of the runs at work at the time of the reconcile pass

**Why:** Catches each old entry form becoming records, misses forms of ledgers that are not at work, which stay frozen by the owner's answer on old ledgers.

---

### When should the live headless trial of the capture hooks run, now that verify of change 4 ran no real model, session or Inbox?

> In change 6's whole live run (its section 11), when the skills write the session event

**Why:** recommendation: only change 6's run gives the hooks a run to write to; a trial now would show only that they write nothing

**Not chosen:**

- Now, before the result gate of change 4: the hooks find no run until change 6, so the trial shows only that they write nothing
- Not at all: drop it from the seam map: harness changes that the fixtures miss stay unseen

---

### Where does a lead live after its run ends, now that the Verify change keeps a debt list?

> The debt list is the one list; every debt entry that Verify makes also gets a note with no status in the run's log; change 6 removes change 5's leads list, lead cards, lead states, issue text and docs/leads.md

**Why:** One list; the owner approved the plan edit plan-leads.patch on 2026-12-17; a finding kept after the third fix round gets a note too

**Not chosen:**

- The debt list is the one list; the run's log notes nothing about leads: A resumed session and the later learning skill do not see what Verify found
- The context log is the one list; the debt list moves into it and the Debt skill is rewritten: Rewrites a skill the owner designed days ago; change 6 grows a lot

---

### Where do the ledger.py commands name, thread, part and block go when the old ledger is removed?

> Port them into the context commands: the thread and the part as event records, the name check and the box of the pull request as context commands, with MODIFIED deltas of the four specs and a task in S5

**Why:** the context system keeps a run's state in one place

**Not chosen:**

- Keep a small tool with only these four commands beside the context commands: Two places for the run's state, which the context system set out to end

---

### How is the seam of the skill text proven, now that the suite holds no word test?

> As a, plus one tree-check rule in check_tree.py that refuses ledger.py, questions.yaml and run.yaml under skills/, hooks/ and docs/reference/ (converter and migration notes allowed), tested by planting a string in a scratch tree

**Why:** keeps the no-word-test rule; the tree-check rule fails a stale old call at every commit, as check i does for the old config keys

**Not chosen:**

- Not proven by a test: the skill-text slices build as text-only slices, S1's word test goes, verify's reader and the live trial of S11 check the rules: About 120 scenarios get no test; a stale ledger.py call is caught only by review
- A MODIFIED delta of plugin-release that exempts the skill text of the context system: Goes against the owner's answer of four days ago and brings back the tests #64 removed

---

### Seam of the skill text

> Not proven by a test: the skill-text slices are text-only slices, checked by verify's reader and the live trial of a whole run; one tree-check rule refuses any kit file that names the old ledger tool or its files, as check i does for the old config keys, tested by running the check on a scratch tree

**Why:** owner's answer to the build's design flaw at S4

## Program design

| Decision | Decided | By |
| --- | --- | --- |
| What is the system called in the plugin: the name of its skill and the prefix of its commands? | context: the skill idea-to-code:context, commands context-record, context-inbox, context-search and so on | owner |
| The envelope of a record | One JSON object per line: v (envelope version), id, at, run, phase, type, type_v, by (owner, agent, model, rule or tool), source (kind: chat, inbox, hook, transcript or tool, and a ref), about (ids of related records), and body (the fields of the type) | agent |
| How the record types are defined | One small data file per type (its fields, required ones, allowed values, type version), loaded by the core; a new type is a new file plus its tests | agent |
| How a record changes | Never in place: a later record names the earlier one in about (an answer names its question, a status names its lead, a confirm names its proposal); replay gives the current state | agent |
| How two writers share a log | Each append takes an exclusive lock on a lock file beside the log, writes one whole line and flushes; a reader skips a torn last line and reports it | agent |
| How the proposer and the transcript net reach a model | A subprocess of claude -p with a small model, named by an environment variable so tests use a stub; with no such command (agy, or claude missing) the proposer records once that it is off | agent |
| The libraries | The standard library and PyYAML, which the repo has; the keyword search is own code of about 60 lines; no new library | agent |
| The exit codes of every command | 0 done, 1 refused or a check failed with the files unchanged, 2 a wrong call or a missing file, as ledger.py does today | agent |
| Which Inbox threads the reader captures | Only threads that a run has linked with an event of the kind thread; the reader writes each derived record into the log of that run | agent |
| What a resumed session reads first | A resume print of the run: the idea, the last event, open questions, decisions with their why, proposals that wait, open leads, and the last Inbox seq read | agent |
| Assumption: the command files | Each command is skills/context/<command>.py, run with python3 | agent |
| Assumption: the form of an id | r- and 12 lowercase base32 characters, time first, unique in the project | agent |
| Assumption: the run option | Every command takes the full path of the run folder, found by the lines of RUN.md | agent |
| Assumption: home paths in records | The core rewrites an absolute path under the home folder to <home>/ at write | agent |
| Assumption: the idea of a run | A want with idea true; a new wording is a later want that names the earlier one | agent |
| Assumption: the second look | Computed at replay from opened_by and replaces, never stored; a keep is a status kept | agent |
| Assumption: the fields of a question | Only the ask, the background and the choices are required; predicted_outcome, observed, thoughts and leads_to are dropped; predicted stays optional; a delegated answer is by agent with delegated true | agent |
| Assumption: type versions | A new version of a type only adds a field that is not required, or a value | agent |
| Assumption: the states of a status | The type file of a record lists the states a status may set on it | agent |
| Assumption: the card match | The reader matches a card by its normalized first line; two open questions with the same first line are refused; an answered card that matches no question is a fault and exit 1 | agent |
| Assumption: the idempotency key of a card print | Printed on standard error, one line | agent |
| Assumption: a pick with no why | Recorded, and the question waits as needs a why until a later answer gives it | agent |
| Assumption: part notes | No Inbox, proposer off and a hook fault are status records with a part field and no about | agent |
| Assumption: the hooks of the first release | UserPromptSubmit (a waiting prompt, an async propose), Stop, PreCompact and SessionEnd; no SubagentStop capture | agent |
| Assumption: the stretch the net reads | The session's and its sub-agents' transcripts since the phase's newest started event; no cursor file | agent |
| Assumption: environment variables | CONTEXT_MODEL, CONTEXT_GH and CONTEXT_NOW | agent |
| Assumption: where drafts of outputs go | The run folder's captures/, in the form of the domain-modeling skill | agent |
| Assumption: type files by change | Each change brings the type files it first writes; change 1 holds ten | agent |
| Assumption: the decisions print | Keeps today's sections and the no-doubt refusal; no longer printed again by every write | agent |
| Assumption: one check command | settled, claims check and lint fold into context-record check | agent |
| Assumption: converted runs | Old files stay in place; the converter refuses a run that has a log; Inbox saves are not converted | agent |
| Assumption: the merge after the reconcile pass | The six merge in order; whether one release carries all six is left to the release | agent |
| Assumption: the cards of a batch and of the leads | Their choices are fixed, as the prints section gives them | agent |
| Assumption: a full search sweep | Left out of the first release | agent |
| Assumption: the append | It syncs the line to disk after the flush; the lock file is log.lock | agent |
| Assumption: phase values | idea, build, verify, ship, or none outside a step | agent |
| Assumption: open questions and the proposer | The proposer gets the run's open questions and drops a candidate that answers one | agent |
| A card that answers a question already settled | Recorded as an interaction of kind late-answer; when its pick differs from the settled answer, a status fault names both and the reader exits 1 | agent |
| The cursor after a card fault | It moves past the faulting line, so the fault is recorded once; after a format break it stays | agent |
| The state stamp of a pull request or issue | Never in a waiting hook: the prompt hook records the mention as pending, the stamp runs async or at stop with 5 seconds per gh call, else unknown; with no GitHub remote the mention is recorded with no repo and no stamp | agent |
| The time limits of the hooks | prompt 5 s, stop 10 s, compact 10 s, end 2 s; a hook that runs out writes nothing partial | agent |
| A proposal of unsure type in direct mode | It stays proposed and waits for the batch | agent |
| The times and old steps in a converted ledger | The core append takes an optional at, used only by the converter; explore and propose map to idea; any other unknown step is refused with the list, and that run is not written | agent |
| The states of a lead | No status is open; planned (to fix in a later change), fixed (written by the run that fixes it), sent (an issue in the tracker), kept (accepted as it is) and dropped; each choice of a lead card maps to one state | agent |
| Which evidence files move into the repo at the write stage | Only the notes of each side step (README.md, schema-notes.md, inventory.csv); raw data, prompts, labels, transcripts and the Plannotator clone stay in the run folder | agent |
| The record types of the first release | question, answer, decision, claim, want, like, correction, lead, artifact, interaction (reaction, comment, annotation, verdict), event (started, ended, stopped, autonomy, rename, thread), proposal, confirm, status, critical | agent |
| The files of a run folder | log.jsonl (every record of the run) and inbox-cursor.json (the last Plannotator seq read); evidence, scratch and captures stay as today; no hash file and no questions.yaml for new runs | agent |
| The config key for model proposals | global.capture.proposals with confirm (the default: proposed records wait for the phase-end batch), direct (they count at once, marked as by model) or off (no proposer); it needs the next free config version, 6 or later at the reconcile pass | agent |
| The layout of the files | skills/context/ holds SKILL.md, the core package context_core/ (record form, types/, log, checks), and one command file per part: context-record, context-inbox, context-capture (the hook entry), context-propose, context-artifacts, context-search, context-print, context-output, context-convert; the hooks of the plugin call context-capture with the event name; tests under maintainer/ beside today's ledger tests | agent |
| Where does the check script's acceptance of global.capture.proposals go, now that the repo's version test refuses a new key with no new config version? | Move the check-script part to change 6: context-propose reads the key in change 4, but check_config.py, CONFIG.md, examples/i2c.yaml and the project-config spec take it in change 6 with the next free version | owner |
| Where does the printed list of leads live in the repo, now that the debt list is the one list of leads? | Nowhere: the debt list is the list, shown by the Debt skill; change 6 writes no docs/leads.md and removes change 5's leads print | owner |
| Who commits the printed list of leads, now that there is none? | No one: Verify commits no list of leads; it writes a note of each debt entry in the run's log | owner |
| When the owner ticks boxes on a multi-choice card and also writes words, which counts as the answer? | The ticks count; the words are kept beside them as a note | owner |
| How should the converter write an old question that the agent answered itself? | Follow the spec: a question plus an answer by the agent | owner |
| A lead's commit field: must every lead that names a file line also name the commit? | Required when the file names a line: refuse it without a commit, and change the spec example | owner |
| Where should the converter put the old doubt of a question the agent answered itself? | Add an optional doubt field to the answer type, as on a decision | owner |
| Does a doubt on an agent's answer count for the decisions print's no-doubt refusal? | Keep it, and write it into the spec | owner |
| Should Least confident list a card that the agent answered with a doubt? | Keep it, and change the design line | owner |
| Fix the converter bug that drops criterion_from of a critical mark? | Fix it, test first | owner |
| Should the converter keep folding a choice's extra fields into the decision's reason? | Keep it, and write it into the spec | owner |

### What is the system called in the plugin: the name of its skill and the prefix of its commands?

> context: the skill idea-to-code:context, commands context-record, context-inbox, context-search and so on

**Why:** recommendation: It is your term, and a new name lets the new tool live beside the old ledger until the reconcile pass without a clash.

**Not chosen:**

- ledger: keep the skill name; the commands become ledger-record, ledger-inbox and so on: The name says question ledger, while the system holds much more
- capture: the skill idea-to-code:capture, as in the design of 6 December: Names the act of capturing, not the record that agents read back

---

### The envelope of a record

> One JSON object per line: v (envelope version), id, at, run, phase, type, type_v, by (owner, agent, model, rule or tool), source (kind: chat, inbox, hook, transcript or tool, and a ref), about (ids of related records), and body (the fields of the type)

**Why:** Every reader needs the same few keys to replay, filter and link; the fields of a type live in body, so a new type adds no envelope key.

---

### How the record types are defined

> One small data file per type (its fields, required ones, allowed values, type version), loaded by the core; a new type is a new file plus its tests

**Why:** The owner asked for tooling that can grow; types as data keep the core free of per-type code.

---

### How a record changes

> Never in place: a later record names the earlier one in about (an answer names its question, a status names its lead, a confirm names its proposal); replay gives the current state

**Why:** Append-only is the lost-data mark; the state is always a print of the lines.

---

### How two writers share a log

> Each append takes an exclusive lock on a lock file beside the log, writes one whole line and flushes; a reader skips a torn last line and reports it

**Why:** Hooks, sub-agents and the session can write at once; the core seam tests both cases.

---

### How the proposer and the transcript net reach a model

> A subprocess of claude -p with a small model, named by an environment variable so tests use a stub; with no such command (agy, or claude missing) the proposer records once that it is off

**Why:** The prototypes used exactly this; agy has no documented equivalent.

---

### The libraries

> The standard library and PyYAML, which the repo has; the keyword search is own code of about 60 lines; no new library

**Why:** The topic of libraries prefers what the language gives and what the repo has, and the search prototype needed nothing more.

---

### The exit codes of every command

> 0 done, 1 refused or a check failed with the files unchanged, 2 a wrong call or a missing file, as ledger.py does today

**Why:** Agents and skill text already act on these three; the public-contract mark keeps them.

---

### Which Inbox threads the reader captures

> Only threads that a run has linked with an event of the kind thread; the reader writes each derived record into the log of that run

**Why:** The owner placed the records per run; a thread with no run has no log to go to.

---

### What a resumed session reads first

> A resume print of the run: the idea, the last event, open questions, decisions with their why, proposals that wait, open leads, and the last Inbox seq read

**Why:** The owner's first requirement: a new session a week later finds everything important recorded.

---

### Assumption: the command files

> Each command is skills/context/<command>.py, run with python3

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: the form of an id

> r- and 12 lowercase base32 characters, time first, unique in the project

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: the run option

> Every command takes the full path of the run folder, found by the lines of RUN.md

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: home paths in records

> The core rewrites an absolute path under the home folder to <home>/ at write

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: the idea of a run

> A want with idea true; a new wording is a later want that names the earlier one

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: the second look

> Computed at replay from opened_by and replaces, never stored; a keep is a status kept

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: the fields of a question

> Only the ask, the background and the choices are required; predicted_outcome, observed, thoughts and leads_to are dropped; predicted stays optional; a delegated answer is by agent with delegated true

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: type versions

> A new version of a type only adds a field that is not required, or a value

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: the states of a status

> The type file of a record lists the states a status may set on it

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: the card match

> The reader matches a card by its normalized first line; two open questions with the same first line are refused; an answered card that matches no question is a fault and exit 1

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: the idempotency key of a card print

> Printed on standard error, one line

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: a pick with no why

> Recorded, and the question waits as needs a why until a later answer gives it

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: part notes

> No Inbox, proposer off and a hook fault are status records with a part field and no about

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: the hooks of the first release

> UserPromptSubmit (a waiting prompt, an async propose), Stop, PreCompact and SessionEnd; no SubagentStop capture

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: the stretch the net reads

> The session's and its sub-agents' transcripts since the phase's newest started event; no cursor file

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: environment variables

> CONTEXT_MODEL, CONTEXT_GH and CONTEXT_NOW

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: where drafts of outputs go

> The run folder's captures/, in the form of the domain-modeling skill

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: type files by change

> Each change brings the type files it first writes; change 1 holds ten

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: the decisions print

> Keeps today's sections and the no-doubt refusal; no longer printed again by every write

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: one check command

> settled, claims check and lint fold into context-record check

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: converted runs

> Old files stay in place; the converter refuses a run that has a log; Inbox saves are not converted

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: the merge after the reconcile pass

> The six merge in order; whether one release carries all six is left to the release

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: the cards of a batch and of the leads

> Their choices are fixed, as the prints section gives them

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: a full search sweep

> Left out of the first release

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: the append

> It syncs the line to disk after the flush; the lock file is log.lock

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: phase values

> idea, build, verify, ship, or none outside a step

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### Assumption: open questions and the proposer

> The proposer gets the run's open questions and drops a candidate that answers one

**Why:** No decision settles it; the design document takes it as written, and the plan gate may change it.

---

### A card that answers a question already settled

> Recorded as an interaction of kind late-answer; when its pick differs from the settled answer, a status fault names both and the reader exits 1

**Why:** The owner sometimes answers in the chat first; a late card must neither be lost nor overwrite the answer in silence.

---

### The cursor after a card fault

> It moves past the faulting line, so the fault is recorded once; after a format break it stays

**Why:** A card fault is about one card; a format break is about every line after it.

---

### The state stamp of a pull request or issue

> Never in a waiting hook: the prompt hook records the mention as pending, the stamp runs async or at stop with 5 seconds per gh call, else unknown; with no GitHub remote the mention is recorded with no repo and no stamp

**Why:** The prompt hook waits about a second; the owner wants every mention kept.

---

### The time limits of the hooks

> prompt 5 s, stop 10 s, compact 10 s, end 2 s; a hook that runs out writes nothing partial

**Why:** The hooks prototype measured the budgets; a whole-or-nothing append keeps the lost-data mark.

---

### A proposal of unsure type in direct mode

> It stays proposed and waits for the batch

**Why:** Direct counts only what the model is sure of; unsure is exactly what the batch is for.

---

### The times and old steps in a converted ledger

> The core append takes an optional at, used only by the converter; explore and propose map to idea; any other unknown step is refused with the list, and that run is not written

**Why:** Old times must survive the conversion, and a guessed step would be a wrong record.

---

### The states of a lead

> No status is open; planned (to fix in a later change), fixed (written by the run that fixes it), sent (an issue in the tracker), kept (accepted as it is) and dropped; each choice of a lead card maps to one state

**Why:** The reviewer found that the earlier states had no state for the owner's choice to fix a lead later.

---

### Which evidence files move into the repo at the write stage

> Only the notes of each side step (README.md, schema-notes.md, inventory.csv); raw data, prompts, labels, transcripts and the Plannotator clone stay in the run folder

**Why:** The repo is public and the raw files hold owner message text; the notes carry every finding the plan cites.

---

### The record types of the first release

> question, answer, decision, claim, want, like, correction, lead, artifact, interaction (reaction, comment, annotation, verdict), event (started, ended, stopped, autonomy, rename, thread), proposal, confirm, status, critical

**Why:** Each comes from an answer: the ledger's own kinds, the five inputs of the capture design, leads, artifacts, Inbox interactions, run events, and the proposed-then-confirmed flow.

---

### The files of a run folder

> log.jsonl (every record of the run) and inbox-cursor.json (the last Plannotator seq read); evidence, scratch and captures stay as today; no hash file and no questions.yaml for new runs

**Why:** The owner placed the log in the run folder, in a note on where records live; one file per run keeps a resume to one read.

---

### The config key for model proposals

> global.capture.proposals with confirm (the default: proposed records wait for the phase-end batch), direct (they count at once, marked as by model) or off (no proposer); it needs the next free config version, 6 or later at the reconcile pass

**Why:** The owner asked for a global config option, in a note on model proposals; the three values cover the answer and its two alternatives.

---

### The layout of the files

> skills/context/ holds SKILL.md, the core package context_core/ (record form, types/, log, checks), and one command file per part: context-record, context-inbox, context-capture (the hook entry), context-propose, context-artifacts, context-search, context-print, context-output, context-convert; the hooks of the plugin call context-capture with the event name; tests under maintainer/ beside today's ledger tests

**Why:** The owner named the system context, with commands context-record and so on; one folder keeps the core beside its commands, and the old skills/ledger/ stays untouched until change 6.

---

### Where does the check script's acceptance of global.capture.proposals go, now that the repo's version test refuses a new key with no new config version?

> Move the check-script part to change 6: context-propose reads the key in change 4, but check_config.py, CONFIG.md, examples/i2c.yaml and the project-config spec take it in change 6 with the next free version

**Why:** recommendation: no skill calls the new commands before change 6, so the check script can learn the key there, with its version

**Not chosen:**

- Raise the version now on this base (4), with a step, a guide section and a record, and renumber it at the reconcile pass: version 4 is taken on main; renumbering a step, a guide section and a fixture at the rebase is error-prone
- Rebase the stack on main now and raise to version 7 in change 4: breaks the merge rule order and rebases three approved changes before the Ship release

---

### Where does the printed list of leads live in the repo, now that the debt list is the one list of leads?

> Nowhere: the debt list is the list, shown by the Debt skill; change 6 writes no docs/leads.md and removes change 5's leads print

**Why:** Part of the plan edit plan-leads.patch that the owner approved on 2026-12-17

---

### Who commits the printed list of leads, now that there is none?

> No one: Verify commits no list of leads; it writes a note of each debt entry in the run's log

**Why:** Part of the plan edit plan-leads.patch that the owner approved on 2026-12-17

---

### When the owner ticks boxes on a multi-choice card and also writes words, which counts as the answer?

> The ticks count; the words are kept beside them as a note

**Why:** Owner: 'In plannotator it is called a note. All questions can have a note from me. Lets call this field note'

**Not chosen:**

- Only the words count; the ticks are dropped: A comment silently drops the picks

---

### How should the converter write an old question that the agent answered itself?

> Follow the spec: a question plus an answer by the agent

**Why:** recommendation: the spec already settled it

**Not chosen:**

- Keep my choice: one decision, and write it into the spec: Changes the spec after the fact

---

### A lead's commit field: must every lead that names a file line also name the commit?

> Required when the file names a line: refuse it without a commit, and change the spec example

**Why:** recommendation: a line number without its commit points at the wrong code once the file changes

**Not chosen:**

- Optional, as now: write into the spec that a lead may leave it out: Breaks the coding standard

---

### Where should the converter put the old doubt of a question the agent answered itself?

> Add an optional doubt field to the answer type, as on a decision

**Why:** recommendation: the same name for the same thing, and only an added optional field

**Not chosen:**

- Add it to the answer's why: Mixes the reason and the doubt
- Drop it: Loses what a reader used

---

### Does a doubt on an agent's answer count for the decisions print's no-doubt refusal?

> Keep it, and write it into the spec

**Why:** recommendation: a doubt of the agent is the same thing on an answer as on a decision

**Not chosen:**

- Undo it: only a decision's doubt counts: A code change and a test

---

### Should Least confident list a card that the agent answered with a doubt?

> Keep it, and change the design line

**Why:** recommendation: it costs no code

**Not chosen:**

- Fix it: leave cards out: A code change and a test

---

### Fix the converter bug that drops criterion_from of a critical mark?

> Fix it, test first

**Why:** recommendation: a run that cannot convert is a real bug

**Not chosen:**

- Keep it: debt log: Such runs cannot convert

---

### Should the converter keep folding a choice's extra fields into the decision's reason?

> Keep it, and write it into the spec

**Why:** recommendation: dropping them loses history

**Not chosen:**

- Drop those fields: Loses history

## Slices and tests

| Decision | Decided | By |
| --- | --- | --- |
| How is the design cut into changes, and in what order? | Six changes in order: (1) core, record command and prints; (2) Inbox reader, interactions and attachment artifacts; (3) artifact extractor for message bodies and transcripts; (4) capture hooks, proposer, transcript net, phase-end batch and the config key; (5) leads, search and outputs; (6) the reconcile change: converter, every skill moved to the new commands, the old ledger removed. Changes 1 to 5 are built beside the old ledger; change 6 runs after Ship | agent |
| How does this run write several changes? | This run writes the design once (a design document for the whole system) and one change folder for each of the six changes, each on its own branch stacked on the one before; one plan gate covers all six; the ledger moves into the folder of change 1, and the others name it | agent |
| How should the scenario 'No GitHub remote' of context-artifacts be split between slices S2 and S4? | Split the scenario into a commit half in S2 and a PR half in S4, keeping the requirement text | owner |
| In what order does the build run the open slices after the refine? | By the line under ## Slices: S14, S15, S4, S5, S6, S7, S16, S8, S12, S9, S10, S11 | agent |
| How is the multi-choice card that #73 added to the old ledger tool ported? | A new slice with tests before S9: the context commands record and print a multi-choice question | owner |
| How should the capture timing tests stop failing on a busy machine? | A fix slice: tests that are not about the budget widen it through a test-only setting; the budget tests keep the real one | owner |
| The tests that count real seconds still fail about 1 run in 3 when the machine is busy. What should they check? | Behaviour only: a slow read is cut short and goes on at the next hook; no test counts seconds | owner |
| When should the runs at work on this machine be converted to the new log? | Skip the conversion; run only the live trial in a scratch repo | owner |
| The trial did not show two of the hook events that task 11.2 names. What should I do? | Record the two as not shown, and add the log check | owner |
| Fix the six stale places in a fourth round? | Fix it: a fourth round corrects the six places | owner |

### How is the design cut into changes, and in what order?

> Six changes in order: (1) core, record command and prints; (2) Inbox reader, interactions and attachment artifacts; (3) artifact extractor for message bodies and transcripts; (4) capture hooks, proposer, transcript net, phase-end batch and the config key; (5) leads, search and outputs; (6) the reconcile change: converter, every skill moved to the new commands, the old ledger removed. Changes 1 to 5 are built beside the old ledger; change 6 runs after Ship

**Why:** Each change rests only on the ones before it, the core is checked by real readers before capture builds on it, and the reconcile change is the pass the owner asked for after Ship.

**Not chosen:**

- Three larger changes: core with Inbox; capture with search and outputs; reconcile: Each review is twice the size, and the Inbox reader would wait on the core in the same branch

---

### How does this run write several changes?

> This run writes the design once (a design document for the whole system) and one change folder for each of the six changes, each on its own branch stacked on the one before; one plan gate covers all six; the ledger moves into the folder of change 1, and the others name it

**Why:** The owner asked for one design from this run; writing all six now lets the plan gate see the whole cut.

**Not chosen:**

- This run writes only change 1; each later change gets a refine run from this ledger when its turn comes: The later changes are not written while the design is fresh, and their plans are not reviewed with the whole

---

### How should the scenario 'No GitHub remote' of context-artifacts be split between slices S2 and S4?

> Split the scenario into a commit half in S2 and a PR half in S4, keeping the requirement text

**Why:** recommendation: the split matches the tasks and keeps the tests of each slice on its own code

**Not chosen:**

- Move the whole scenario to S4: the no-remote commit code of S2 goes untested until S4
- Keep it in S2 and let S2 build the PR matcher for the no-remote case: S2 does part of the work of S4 and tasks 2.2 and 4.2 overlap

---

### In what order does the build run the open slices after the refine?

> By the line under ## Slices: S14, S15, S4, S5, S6, S7, S16, S8, S12, S9, S10, S11

**Why:** The gate of a slice checks only the boxes of the slices it depends on, and a fix slice runs next; the line keeps each Depends on line met and lets S9 end the tree-check rule with no allow list

**Not chosen:**

- By slice number: S4 waits on S14 and S5 on S15, and S9 must end with no allow list, so number order stops at the gate as blocked

---

### How is the multi-choice card that #73 added to the old ledger tool ported?

> A new slice with tests before S9: the context commands record and print a multi-choice question

**Why:** one tool for the run's state

**Not chosen:**

- Keep the old tool alive for this one command until a later change: Two tools for the run's state

---

### How should the capture timing tests stop failing on a busy machine?

> A fix slice: tests that are not about the budget widen it through a test-only setting; the budget tests keep the real one

**Why:** only the budget tests measure real time

**Not chosen:**

- A fix slice: the budget tests use a fake clock: A clock seam through the hook and the reader
- Leave it as a lead; rerun the suite when it fails: A suite that verify cannot trust

---

### The tests that count real seconds still fail about 1 run in 3 when the machine is busy. What should they check?

> Behaviour only: a slow read is cut short and goes on at the next hook; no test counts seconds

**Why:** seconds checks cannot be reliable on a shared machine

**Not chosen:**

- Keep the second-counting tests, required only when the file runs alone: Still flaky beside other work
- Keep as is; rerun on failure: A suite that fails on a correct change

---

### When should the runs at work on this machine be converted to the new log?

> Skip the conversion; run only the live trial in a scratch repo

**Why:** I don't want to destroy live runs

**Not chosen:**

- Now, for real, in each run's own folder: A parked run on the old plugin splits its record
- Now, on copies only; the real folders wait until each run resumes after the release: More work than c

---

### The trial did not show two of the hook events that task 11.2 names. What should I do?

> Record the two as not shown, and add the log check

**Why:** recommendation: the logs already show what each hook wrote

**Not chosen:**

- Run a longer interactive trial for the two missing events: Hours of interactive work

---

### Fix the six stale places in a fourth round?

> Fix it: a fourth round corrects the six places

**Why:** recommendation: the code is right and the text is cheap to fix

**Not chosen:**

- Keep it: each goes to the debt log: Six false sentences ship
